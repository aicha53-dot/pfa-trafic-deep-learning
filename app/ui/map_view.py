from __future__ import annotations

import folium
import streamlit as st
from streamlit_folium import st_folium

from app.config.geo_points import (
    RABAT_AGDAL_CENTER,
    get_location_coordinates,
    get_location_description,
)
from app.domain.route_recommender import RouteEvaluation
from app.ui.styles import (
    CONGESTION_LABELS,
    ROUTE_LINE_STYLES,
    SEGMENT_COLORS,
    format_metric,
    get_route_status,
)


def render_interactive_map(
    start: str,
    destination: str,
    ranked_routes: list[RouteEvaluation] | None = None,
    candidate_routes: list[dict] | None = None,
):
    st.markdown("#### Carte interactive du perimetre")

    traffic_map = folium.Map(
        location=RABAT_AGDAL_CENTER,
        zoom_start=13,
        tiles="CartoDB positron",
        control_scale=True,
    )

    draw_route_lines(traffic_map, ranked_routes or [], candidate_routes or [])
    draw_location_markers(traffic_map, start, destination)
    add_route_legend(traffic_map)

    st_folium(traffic_map, height=460, use_container_width=True)
    if ranked_routes:
        st.caption(
            "Les traces utilisent le reseau SUMO local lorsque c'est possible. "
            "Les segments sont colores selon les metriques trafic disponibles par edge."
        )
    else:
        st.caption(
            "La carte affiche les points selectionnes. Cliquez sur Recommander pour "
            "visualiser les routes candidates."
        )


def draw_location_markers(traffic_map: folium.Map, start: str, destination: str):
    if start == destination:
        folium.Marker(
            location=get_location_coordinates(start),
            popup=f"Point selectionne : {start}",
            tooltip=start,
            icon=folium.Icon(color="blue", icon="info-sign"),
        ).add_to(traffic_map)
        return

    folium.Marker(
        location=get_location_coordinates(start),
        popup=f"Depart : {start}<br>{get_location_description(start)}",
        tooltip=f"Depart : {start}",
        icon=folium.Icon(color="green", icon="play", prefix="fa"),
    ).add_to(traffic_map)

    folium.Marker(
        location=get_location_coordinates(destination),
        popup=f"Arrivee : {destination}<br>{get_location_description(destination)}",
        tooltip=f"Arrivee : {destination}",
        icon=folium.Icon(color="red", icon="flag-checkered", prefix="fa"),
    ).add_to(traffic_map)


def draw_route_lines(
    traffic_map: folium.Map,
    ranked_routes: list[RouteEvaluation],
    candidate_routes: list[dict],
):
    route_geometry = {route["route_id"]: route.get("geometry", []) for route in candidate_routes}
    route_sources = {
        route["route_id"]: route.get("geometry_source", "demo fallback")
        for route in candidate_routes
    }
    route_segments = {route["route_id"]: route.get("sumo_segments", []) for route in candidate_routes}

    for rank, route in enumerate(reversed(ranked_routes), start=1):
        display_rank = len(ranked_routes) - rank + 1
        status = get_route_status(display_rank, len(ranked_routes))
        style = ROUTE_LINE_STYLES[status]
        geometry = route_geometry.get(route.route_id, [])
        if len(geometry) < 2:
            continue

        route_source = route_sources.get(route.route_id, "unknown")
        sumo_segments = route_segments.get(route.route_id, [])
        route_popup = build_route_popup(route, status, route_source)

        folium.PolyLine(
            locations=geometry,
            color=style["color"],
            weight=style["weight"] + 4,
            opacity=0.22,
            tooltip=f"{status} - {route.route_id} | score {route.score:.3f}",
            popup=route_popup,
        ).add_to(traffic_map)

        if sumo_segments:
            draw_colored_sumo_segments(traffic_map, sumo_segments, route, status)
        else:
            folium.PolyLine(
                locations=geometry,
                color=style["color"],
                weight=style["weight"],
                opacity=style["opacity"],
                tooltip=f"{status} - {route.route_id} | score {route.score:.3f}",
                popup=route_popup,
            ).add_to(traffic_map)


def build_route_popup(route: RouteEvaluation, status: str, route_source: str):
    return folium.Popup(
        (
            f"<b>{route.route_id}</b><br>"
            f"Statut : {status}<br>"
            f"Score : {route.score:.3f}<br>"
            f"Distance : {route.total_length_km:.2f} km<br>"
            f"Congestion moyenne : {route.average_congestion_level:.2f}/2<br>"
            f"Source geometrie : {route_source}"
        ),
        max_width=280,
    )


def draw_colored_sumo_segments(
    traffic_map: folium.Map,
    sumo_segments: list[dict],
    route: RouteEvaluation,
    route_status: str,
):
    route_weight = 7 if route_status == "Recommandee" else 5
    predicted_congestion_by_edge = {
        segment.segment_id: segment.predicted_congestion_level
        for segment in route.segments
    }
    for segment in sumo_segments:
        geometry = segment.get("geometry", [])
        if len(geometry) < 2:
            continue

        edge_id = str(segment.get("edge_id", "N/A"))
        congestion_level = int(
            predicted_congestion_by_edge.get(edge_id, segment.get("congestion_level", 1))
        )
        color = SEGMENT_COLORS.get(congestion_level, SEGMENT_COLORS[1])
        popup = folium.Popup(
            (
                f"<b>{route.route_id}</b><br>"
                f"Edge SUMO : {edge_id}<br>"
                f"Congestion : {CONGESTION_LABELS.get(congestion_level, congestion_level)}<br>"
                f"Densite moyenne : {format_metric(segment.get('density'))}<br>"
                f"Vitesse moyenne : {format_metric(segment.get('speed'))}<br>"
                f"TimeLoss moyen : {format_metric(segment.get('time_loss'))}<br>"
                f"Source metriques : {segment.get('metrics_source', 'fallback')}<br>"
                f"Source congestion : Random Forest v2 si features disponibles"
            ),
            max_width=300,
        )

        folium.PolyLine(
            locations=geometry,
            color=color,
            weight=route_weight,
            opacity=0.9,
            tooltip=(
                f"{route.route_id} | "
                f"{CONGESTION_LABELS.get(congestion_level, congestion_level)}"
            ),
            popup=popup,
        ).add_to(traffic_map)


def add_route_legend(traffic_map: folium.Map):
    legend_html = """
    <div style="
        position: fixed;
        bottom: 40px;
        left: 40px;
        z-index: 9999;
        background: white;
        padding: 10px 12px;
        border: 1px solid #d1d5db;
        border-radius: 6px;
        font-size: 13px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.12);">
        <strong>Routes</strong><br>
        <span style="color:#16803c;font-weight:bold;">---</span> Recommandee<br>
        <span style="color:#f59e0b;font-weight:bold;">---</span> Alternative<br>
        <span style="color:#dc2626;font-weight:bold;">---</span> Congestion elevee<br>
        <hr style="margin:6px 0;">
        <strong>Segments</strong><br>
        <span style="color:#16a34a;font-weight:bold;">---</span> Fluide<br>
        <span style="color:#f59e0b;font-weight:bold;">---</span> Modere<br>
        <span style="color:#dc2626;font-weight:bold;">---</span> Fort
    </div>
    """
    traffic_map.get_root().html.add_child(folium.Element(legend_html))
