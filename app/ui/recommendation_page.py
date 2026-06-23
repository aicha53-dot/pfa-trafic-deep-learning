from __future__ import annotations

import json

import streamlit as st

from app.config.context_builder import (
    SCENARIO_LABELS,
    SUPPORTED_HOUR_LABELS,
    SUPPORTED_HOURS,
    build_routing_context,
)
from app.config.model_paths import MODEL_METADATA_PATH
from app.domain.route_recommender import RouteRecommender
from app.routing.demo_routes import get_available_locations, get_candidate_routes
from app.routing.sumo_routes import get_snap_diagnostics
from app.ui.map_view import render_interactive_map
from app.ui.results_view import get_ranked_routes, render_recommendation_result


def render_project_overview():
    st.subheader("Vue d'ensemble")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Meilleur modele Phase 3", "Gradient Boosting v2")
        st.caption("Accuracy 0.9346 | F1 macro 0.9345 sur echantillon stratifie.")

    with col2:
        st.metric("Modele actif", get_model_metadata().get("best_model_name", "N/A"))
        st.caption(
            "Modele charge depuis les artefacts entraines dans Google Colab."
        )

    with col3:
        st.metric("Bloc applicatif", "Moteur de recommandation")
        st.caption("Score = congestion + retard + densite + vitesse")

    st.write(
        "Cette interface demontre le fonctionnement global du systeme : le moteur "
        "evalue plusieurs itineraires candidats, calcule un score explicable pour "
        "chaque route, puis recommande l'option la plus favorable."
    )
    render_active_model_info()


@st.cache_data(show_spinner=False)
def get_model_metadata() -> dict:
    if not MODEL_METADATA_PATH.exists():
        return {}
    with MODEL_METADATA_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def render_active_model_info():
    metadata = get_model_metadata()
    if not metadata:
        st.warning(f"Metadonnees du modele introuvables : {MODEL_METADATA_PATH}")
        return

    metrics = metadata.get("metrics", {})
    features = metadata.get("features", [])

    st.markdown("#### Modele actif")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Nom du modele", metadata.get("best_model_name", "N/A"))
        st.caption(f"Fichier : {metadata.get('model_file', 'N/A')}")
    with col2:
        st.metric("Accuracy", format_metric_value(metrics.get("accuracy")))
        st.metric("F1 macro", format_metric_value(metrics.get("f1_macro")))
    with col3:
        st.metric("Nombre de features", len(features))
        st.metric("Lignes d'entrainement", metadata.get("training_rows", "N/A"))
    st.caption("Source : Google Colab training")


def format_metric_value(value) -> str:
    if value is None:
        return "N/A"
    return f"{float(value):.4f}"


def render_recommendation_section():
    st.subheader("Recommandation d'itineraire")

    locations = get_available_locations()
    left, right = st.columns(2)
    with left:
        start = st.selectbox("Point de depart", locations, index=0)
    with right:
        default_destination_index = 3 if len(locations) > 3 else len(locations) - 1
        destination = st.selectbox("Point d'arrivee", locations, index=default_destination_index)

    context = render_context_controls()
    recommender = get_recommender()
    candidate_routes = get_cached_candidate_routes(
        start,
        destination,
        context.scenario_type,
        context.hour_of_day,
    )

    st.caption(f"{len(candidate_routes)} routes candidates disponibles pour cette demonstration.")
    st.info(f"Contexte utilise pour la recommandation : {context.label}")
    render_sumo_matching_status(start, destination, candidate_routes)

    if st.button("Recommander l'itineraire", type="primary"):
        if start == destination:
            st.warning("Le point de depart et le point d'arrivee doivent etre differents.")
            clear_recommendation_state()
        else:
            with st.spinner("Calcul de la recommandation et preparation de la carte..."):
                result = recommender.recommend(candidate_routes, context)
            st.session_state["recommendation_context"] = {
                "start": start,
                "destination": destination,
                "routing_context": context,
                "result": result,
                "candidate_routes": candidate_routes,
            }
            st.toast("Itineraire recommande pret sur la carte.")

    active_context = get_active_recommendation_context(start, destination, context)
    if active_context:
        ranked_routes = get_ranked_routes(active_context["result"])
        st.markdown("### Resultat de recommandation")
        with st.container():
            render_interactive_map(
                start,
                destination,
                ranked_routes,
                active_context["candidate_routes"],
            )
        render_recommendation_result(active_context["result"])
    else:
        render_interactive_map(start, destination)


@st.cache_resource
def get_recommender():
    return RouteRecommender()


@st.cache_data(show_spinner=False)
def get_cached_candidate_routes(
    start: str,
    destination: str,
    scenario_type: str,
    hour_of_day: int,
) -> list[dict]:
    context = build_routing_context(scenario_type, hour_of_day)
    return get_candidate_routes(start, destination, context)


def render_context_controls():
    st.markdown("##### Contexte de circulation")
    scenario_options = list(SCENARIO_LABELS.keys())
    col1, col2 = st.columns(2)
    with col1:
        scenario_type = st.selectbox(
            "Scenario de trafic",
            scenario_options,
            index=1,
            format_func=lambda value: SCENARIO_LABELS[value],
        )
    with col2:
        hour_of_day = st.radio(
            "Heure de depart disponible",
            options=SUPPORTED_HOURS,
            index=0,
            format_func=lambda hour: SUPPORTED_HOUR_LABELS[hour],
            horizontal=True,
        )

    context = build_routing_context(scenario_type, hour_of_day)
    render_context_summary(context)
    st.caption(
        "Heures reellement disponibles dans le dataset actuel : "
        + ", ".join(SUPPORTED_HOUR_LABELS[hour] for hour in SUPPORTED_HOURS)
        + f". Profil trafic associe : {context.calendar_day_label}."
    )
    return context


def render_context_summary(context):
    summary = context.as_display_dict()
    columns = st.columns(4)
    for index, (label, value) in enumerate(summary.items()):
        with columns[index % len(columns)]:
            st.metric(label, value)


def render_sumo_matching_status(start: str, destination: str, candidate_routes: list[dict]):
    if start == destination:
        return

    diagnostics = get_snap_diagnostics(start, destination)
    if diagnostics["is_supported"]:
        st.caption(
            "Rattachement au reseau SUMO : "
            f"depart {diagnostics['start_distance_m']} m, "
            f"arrivee {diagnostics['destination_distance_m']} m "
            f"(seuil {diagnostics['threshold_m']} m)."
        )
        return

    uses_demo_fallback = any(
        route.get("geometry_source") != "SUMO network" for route in candidate_routes
    )
    if uses_demo_fallback:
        st.warning(
            "Un des points selectionnes est hors de la couverture fiable du reseau SUMO "
            f"local (distance maximale {diagnostics['max_distance_m']} m, seuil "
            f"{diagnostics['threshold_m']} m). L'application utilise donc un trace "
            "de demonstration plus lisible au lieu de forcer un itineraire SUMO peu credible."
        )


def clear_recommendation_state():
    st.session_state.pop("recommendation_context", None)


def get_active_recommendation_context(start: str, destination: str, routing_context):
    context = st.session_state.get("recommendation_context")
    if not context:
        return None
    if (
        context["start"] == start
        and context["destination"] == destination
        and context.get("routing_context") == routing_context
    ):
        return context
    return None


def render_current_limits():
    with st.expander("Limites actuelles de cette version"):
        st.markdown(
            """
            - Les scores globaux des routes candidates restent encore demonstratifs.
            - Les segments SUMO sont colores avec les metriques agregees par `edge_id`.
            - Les destinations trop eloignees du reseau SUMO local utilisent un fallback annonce.
            - Les heures disponibles correspondent aux runs multi-heures valides : 07:00, 08:00, 12:00, 17:00, 18:00 et 22:00.
            - Cette version affiche la recommandation, le contexte, la fiabilite, l'ISI et les segments critiques.
            """
        )
