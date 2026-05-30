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

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Meilleure route", best_route.route_id)
    with col2:
        st.metric("Score global", f"{best_route.score:.3f}")
    with col3:
        st.metric("Congestion moyenne", f"{best_route.average_congestion_level:.2f}/2")
    with col4:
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

    st.markdown("#### Interpretation automatique")
    st.write(
        f"La route **{best_route.route_id}** est recommandee car elle obtient le score "
        f"le plus faible (**{best_route.score:.3f}**). Son niveau moyen de congestion "
        f"est de **{best_route.average_congestion_level:.2f}/2** sur "
        f"**{best_route.total_length_km:.2f} km**. {comparison} "
        f"La route la moins favorable dans cette simulation est **{worst_route.route_id}**, "
        f"avec un score de **{worst_route.score:.3f}**."
    )


def render_routes_table(routes: list[RouteEvaluation]):
    st.markdown("#### Classement des routes candidates")
    table = pd.DataFrame(
        [
            {
                "Rang": rank,
                "Statut": get_route_status(rank, len(routes)),
                "Route": route.route_id,
                "Score": round(route.score, 3),
                "Distance (km)": round(route.total_length_km, 2),
                "Congestion moyenne": round(route.average_congestion_level, 2),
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
            text=f"{status} | congestion moyenne {route.average_congestion_level:.2f}/2",
        )
