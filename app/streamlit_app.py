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

    render_project_overview()
    st.divider()
    render_recommendation_section()
    render_current_limits()


if __name__ == "__main__":
    main()
