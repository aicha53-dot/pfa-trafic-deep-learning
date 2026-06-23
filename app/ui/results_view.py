from __future__ import annotations

import pandas as pd
import streamlit as st

from app.domain.route_recommender import RouteEvaluation
from app.ui.styles import (
    CONGESTION_LABELS,
    STATUS_STYLES,
    get_route_status,
    style_route_rows,
)


def get_ranked_routes(result: dict) -> list[RouteEvaluation]:
    best_route = result["best_route"]
    if best_route is None:
        return []
    return [best_route] + result["alternatives"]


def render_recommendation_result(result: dict):
    best_route = result["best_route"]
    if best_route is None:
        st.warning(result["explanation"])
        return

    all_ranked_routes = get_ranked_routes(result)
    routing_context = result.get("context")

    st.success(f"Itineraire recommande : {best_route.route_id}")
    if routing_context:
        st.caption(f"Contexte applique : {routing_context.label}")
    render_best_route_card(best_route, all_ranked_routes)
    render_automatic_interpretation(all_ranked_routes)
    render_routes_table(all_ranked_routes)
    render_route_details(all_ranked_routes)
    render_score_summary(all_ranked_routes)


def render_best_route_card(best_route: RouteEvaluation, routes: list[RouteEvaluation]):
    worst_route = routes[-1]
    score_gap = worst_route.score - best_route.score if len(routes) > 1 else 0.0

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Itinéraire recommandé", best_route.route_id)
    with col2:
        st.metric("Score global", f"{best_route.score:.3f}")
    with col3:
        st.metric("Congestion moyenne", f"{best_route.average_congestion_level:.2f}/2")
    with col4:
        st.metric("Fiabilite", format_optional_score(best_route.average_reliability_score))
    with col5:
        st.metric("Ecart avec la moins favorable", f"{score_gap:.3f}")


def render_automatic_interpretation(routes: list[RouteEvaluation]):
    best_route = routes[0]
    worst_route = routes[-1]
    second_route = routes[1] if len(routes) > 1 else None

    if second_route:
        delta = second_route.score - best_route.score
        comparison = (
            f"Elle garde un avantage de {delta:.3f} point sur la meilleure alternative."
        )
    else:
        comparison = "Aucune alternative exploitable n'est disponible pour cette selection."

    reliability_text = format_optional_score(best_route.average_reliability_score)
    stress_text = format_optional_score(best_route.average_intersection_stress_index)
    reliability_tradeoff = build_reliability_tradeoff_text(best_route, routes)
    stress_tradeoff = build_stress_tradeoff_text(best_route, routes)

    st.markdown("#### Interpretation automatique")
    st.write(
        f"La route **{best_route.route_id}** est recommandee car elle obtient le score "
        f"le plus faible (**{best_route.score:.3f}**). Son niveau moyen de congestion "
        f"est de **{best_route.average_congestion_level:.2f}/2** sur "
        f"**{best_route.total_length_km:.2f} km**. {comparison} "
        f"Sa fiabilite moyenne est de **{reliability_text}** et son ISI moyen de "
        f"**{stress_text}**. Elle traverse **{best_route.traffic_light_segment_count}** "
        "segment(s) proche(s) d'un feu. "
        f"{reliability_tradeoff} {stress_tradeoff} "
        f"La route la moins favorable dans cette simulation est **{worst_route.route_id}**, "
        f"avec un score de **{worst_route.score:.3f}**."
    )


def render_routes_table(routes: list[RouteEvaluation]):
    st.markdown("#### Classement des itinéraires candidats")
    table = pd.DataFrame(
        [
            {
                "Rang": rank,
                "Statut": get_route_status(rank, len(routes)),
                "Route": route.route_id,
                "Score": round(route.score, 3),
                "Distance (km)": round(route.total_length_km, 2),
                "Congestion moyenne": round(route.average_congestion_level, 2),
                "Fiabilite": format_optional_score(route.average_reliability_score),
                "ISI moyen": format_optional_score(route.average_intersection_stress_index),
                "Segments pres feux": route.traffic_light_segment_count,
                "Segments": route.segment_count,
            }
            for rank, route in enumerate(routes, start=1)
        ]
    )

    styled_table = table.style.apply(style_route_rows, axis=1)
    st.dataframe(styled_table, use_container_width=True, hide_index=True)
    st.caption("Plus le score est faible, plus l'itineraire est favorable.")


def render_route_details(routes: list[RouteEvaluation]):
    st.markdown("#### Detail par route")
    for rank, route in enumerate(routes, start=1):
        status = get_route_status(rank, len(routes))
        with st.expander(f"{rank}. {route.route_id} - {status}"):
            st.write(route.explanation)
            segment_table = pd.DataFrame(
                [
                    {
                        "Segment": segment.segment_id,
                        "Longueur (km)": round(segment.length_km, 2),
                        "Congestion": CONGESTION_LABELS.get(
                            segment.predicted_congestion_level,
                            str(segment.predicted_congestion_level),
                        ),
                        "Score segment": round(segment.segment_score, 3),
                        "Retard": round(segment.time_loss_component, 3),
                        "Densite": round(segment.density_component, 3),
                        "Vitesse": round(segment.speed_component, 3),
                        "Fiabilite": format_optional_score(segment.reliability_score),
                        "ISI": format_optional_score(segment.intersection_stress_index),
                        "Feu proche": "oui" if segment.near_traffic_light else "non",
                    }
                    for segment in route.segments
                ]
            )
            st.dataframe(segment_table, use_container_width=True, hide_index=True)


def render_score_summary(routes: list[RouteEvaluation]):
    st.markdown("#### Visualisation des scores")
    for rank, route in enumerate(routes, start=1):
        status = get_route_status(rank, len(routes))
        style = STATUS_STYLES[status]
        normalized_score = min(max(route.score, 0.0), 1.0)

        st.markdown(
            f"""
            <div style="
                border-left: 6px solid {style['color']};
                background: {style['background']};
                padding: 0.75rem 1rem;
                border-radius: 0.35rem;
                margin-bottom: 0.6rem;">
                <strong>{route.route_id}</strong>
                <span style="float: right;">Score : {route.score:.3f}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(
            normalized_score,
            text=(
                f"{status} | congestion moyenne {route.average_congestion_level:.2f}/2 "
                f"| fiabilite {format_optional_score(route.average_reliability_score)}"
            ),
        )


def format_optional_score(value: float | None) -> str:
    if value is None:
        return "N/A"
    return f"{value:.1f}/100"


def build_reliability_tradeoff_text(
    best_route: RouteEvaluation,
    routes: list[RouteEvaluation],
) -> str:
    comparable_routes = [
        route for route in routes if route.average_reliability_score is not None
    ]
    if not comparable_routes or best_route.average_reliability_score is None:
        return "La fiabilite n'est pas disponible pour comparer toutes les routes."

    most_reliable = max(
        comparable_routes,
        key=lambda route: route.average_reliability_score or -1.0,
    )
    delta = (most_reliable.average_reliability_score or 0.0) - best_route.average_reliability_score
    if most_reliable.route_id != best_route.route_id and delta > 1.0:
        return (
            f"Arbitrage important : **{most_reliable.route_id}** est plus fiable "
            f"(+{delta:.1f} points), mais son score global est moins favorable."
        )
    return "La route recommandee reste competitive sur la fiabilite."


def build_stress_tradeoff_text(
    best_route: RouteEvaluation,
    routes: list[RouteEvaluation],
) -> str:
    comparable_routes = [
        route for route in routes if route.average_intersection_stress_index is not None
    ]
    if not comparable_routes or best_route.average_intersection_stress_index is None:
        return "L'ISI n'est pas disponible pour comparer toutes les routes."

    least_stressed = min(
        comparable_routes,
        key=lambda route: route.average_intersection_stress_index or 101.0,
    )
    delta = best_route.average_intersection_stress_index - (
        least_stressed.average_intersection_stress_index or 0.0
    )
    if least_stressed.route_id != best_route.route_id and delta > 5.0:
        return (
            f"Cote stress, **{least_stressed.route_id}** a un ISI plus faible "
            f"(-{delta:.1f} points), mais le score global privilegie la route recommandee."
        )
    return "Son niveau de stress reste coherent avec le score global."
