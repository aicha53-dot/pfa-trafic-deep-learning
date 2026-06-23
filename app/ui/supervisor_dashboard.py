from __future__ import annotations

import pandas as pd
import streamlit as st

from app.data_access.traffic_management import (
    load_edge_management_metrics,
    load_intersection_stress_index,
    load_plan_ab_comparison,
    load_top_critical_segments,
)


def render_supervisor_dashboard():
    st.subheader("Tableau de bord superviseur")

    edge_metrics = load_edge_management_metrics()
    intersections = load_intersection_stress_index()
    critical_segments = load_top_critical_segments(limit=5)
    plan_ab = load_plan_ab_comparison()

    if edge_metrics.empty:
        st.warning(
            "Les sorties Phase 4 ne sont pas disponibles. "
            "Lancez d'abord le script de gestion trafic Phase 4."
        )
        return

    render_management_summary(edge_metrics, intersections)
    render_supervisor_alerts(edge_metrics)
    render_critical_segments(critical_segments)
    render_intersection_stress(intersections)
    render_plan_ab_summary(plan_ab)


def render_management_summary(edge_metrics: pd.DataFrame, intersections: pd.DataFrame):
    near_tls_count = int(edge_metrics["near_traffic_light"].fillna(0).sum())
    max_isi = float(edge_metrics["intersection_stress_index"].max())
    median_isi = float(edge_metrics["intersection_stress_index"].median())
    avg_reliability = float(edge_metrics["reliability_score"].mean())
    intersection_count = len(intersections)

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Segments pres de feux", near_tls_count)
    with col2:
        st.metric("ISI max", f"{max_isi:.1f}/100")
    with col3:
        st.metric("ISI median", f"{median_isi:.1f}/100")
    with col4:
        st.metric("Fiabilite moyenne", f"{avg_reliability:.1f}/100")
    with col5:
        st.metric("Intersections TLS", intersection_count)


def render_supervisor_alerts(edge_metrics: pd.DataFrame):
    elevated_stress = edge_metrics[edge_metrics["intersection_stress_index"] >= 80]
    critical_stress = edge_metrics[edge_metrics["intersection_stress_index"] >= 95]
    low_reliability = edge_metrics[edge_metrics["reliability_score"] < 70]

    if not critical_stress.empty:
        st.info(
            f"{len(critical_stress)} segments atteignent un ISI tres eleve (>= 95). "
            "Comme l'indicateur est borne a 100, le tableau Top 5 sert a prioriser "
            "les segments les plus critiques pour la demo."
        )
    else:
        st.success("Aucun segment avec ISI tres eleve dans les sorties Phase 4.")

    st.caption(
        f"{len(elevated_stress)} segments ont un ISI >= 80. Ce volume reflete une "
        "normalisation volontairement conservative ; l'alerte visuelle privilegie donc "
        "le seuil >= 95 et le Top 5 critique."
    )

    if not low_reliability.empty:
        st.info(
            f"{len(low_reliability)} segments ont une fiabilite inferieure a 70/100."
        )


def render_critical_segments(critical_segments: pd.DataFrame):
    st.markdown("#### Top 5 des segments critiques")
    if critical_segments.empty:
        st.caption("Aucun fichier de segments critiques disponible.")
        return

    display_columns = [
        "edge_id",
        "near_traffic_light",
        "intersection_stress_index",
        "reliability_score",
        "timeLoss_mean",
        "waitingTime_mean",
        "density_mean",
    ]
    st.dataframe(
        _rounded_view(critical_segments, display_columns),
        use_container_width=True,
        hide_index=True,
    )


def render_intersection_stress(intersections: pd.DataFrame):
    st.markdown("#### Intersections sous stress")
    if intersections.empty:
        st.caption("Aucun fichier ISI par intersection disponible.")
        return

    display_columns = [
        "traffic_light_id",
        "connected_edge_count",
        "intersection_stress_index",
        "reliability_score",
        "timeLoss_mean",
    ]
    top_intersections = intersections.sort_values(
        "intersection_stress_index",
        ascending=False,
    ).head(5)
    st.dataframe(
        _rounded_view(top_intersections, display_columns),
        use_container_width=True,
        hide_index=True,
    )


def render_plan_ab_summary(plan_ab: pd.DataFrame):
    st.markdown("#### Comparaison Plan A / Plan B")
    if plan_ab.empty:
        st.caption("Comparaison Plan A / Plan B non disponible.")
        return

    st.dataframe(_rounded_view(plan_ab, list(plan_ab.columns)), use_container_width=True, hide_index=True)
    if {"plan", "timeLoss_mean"}.issubset(plan_ab.columns) and len(plan_ab) >= 2:
        plan_a = float(plan_ab.iloc[0]["timeLoss_mean"])
        plan_b = float(plan_ab.iloc[1]["timeLoss_mean"])
        delta = plan_b - plan_a
        st.caption(
            f"Delta timeLoss moyen Plan B - Plan A : {delta:.3f}. "
            "Une valeur negative indique une amelioration dans ce test representatif."
        )


def _rounded_view(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    available_columns = [column for column in columns if column in df.columns]
    view = df[available_columns].copy()
    numeric_columns = view.select_dtypes(include="number").columns
    view[numeric_columns] = view[numeric_columns].round(3)
    return view
