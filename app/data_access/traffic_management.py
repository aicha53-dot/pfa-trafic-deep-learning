from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

EDGE_MANAGEMENT_PATH = PROCESSED_DIR / "edge_traffic_management_metrics.csv"
INTERSECTION_STRESS_PATH = PROCESSED_DIR / "intersection_stress_index.csv"
CRITICAL_SEGMENTS_PATH = PROCESSED_DIR / "top_critical_traffic_segments.csv"
PLAN_AB_PATH = PROCESSED_DIR / "traffic_light_plan_ab_comparison.csv"


@st.cache_data(show_spinner=False)
def _read_csv_cached(path_value: str) -> pd.DataFrame:
    path = Path(path_value)
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def _read_csv_if_exists(path: Path) -> pd.DataFrame:
    return _read_csv_cached(str(path))


def load_edge_management_metrics() -> pd.DataFrame:
    return _read_csv_if_exists(EDGE_MANAGEMENT_PATH)


def load_intersection_stress_index() -> pd.DataFrame:
    return _read_csv_if_exists(INTERSECTION_STRESS_PATH)


def load_top_critical_segments(limit: int = 5) -> pd.DataFrame:
    df = _read_csv_if_exists(CRITICAL_SEGMENTS_PATH)
    if df.empty:
        return df
    return df.head(limit)


def load_plan_ab_comparison() -> pd.DataFrame:
    return _read_csv_if_exists(PLAN_AB_PATH)
