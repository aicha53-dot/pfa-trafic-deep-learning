from __future__ import annotations

from pathlib import Path
import sys

import streamlit as st


ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from app.ui.recommendation_page import (  # noqa: E402
    render_current_limits,
    render_project_overview,
    render_recommendation_section,
)
from app.ui.supervisor_dashboard import render_supervisor_dashboard  # noqa: E402


def main():
    st.set_page_config(
        page_title="Trafic intelligent - PFA",
        page_icon="🚦",
        layout="wide",
    )

    st.title("Prediction et gestion intelligente du trafic routier")
    st.caption(
        "Projet PFA | Perimetre Rabat-Agdal | Prediction de congestion et recommandation d'itineraire"
    )

    overview_tab, recommendation_tab, supervisor_tab = st.tabs(
        ["Vue generale", "Recommandation", "Tableau de bord superviseur"]
    )

    with overview_tab:
        render_project_overview()
        render_current_limits()

    with recommendation_tab:
        render_recommendation_section()

    with supervisor_tab:
        render_supervisor_dashboard()


if __name__ == "__main__":
    main()
