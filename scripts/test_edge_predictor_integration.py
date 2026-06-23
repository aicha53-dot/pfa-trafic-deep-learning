from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from app.config.context_builder import build_routing_context  # noqa: E402
from app.data_access.edge_predictor import (  # noqa: E402
    EDGE_FEATURE_DATASET,
    EdgeCongestionPredictor,
)


def main():
    if not EDGE_FEATURE_DATASET.exists():
        raise FileNotFoundError(f"Traffic edge dataset not found: {EDGE_FEATURE_DATASET}")

    sample = pd.read_csv(
        EDGE_FEATURE_DATASET,
        usecols=["edge_id", "scenario_type", "hour_of_day"],
        nrows=1000,
        dtype={"edge_id": str, "scenario_type": str},
    ).dropna().head(1)
    if sample.empty:
        raise ValueError("No sample row found in traffic edge dataset.")

    row = sample.iloc[0]
    edge_id = str(row["edge_id"])
    scenario_type = str(row["scenario_type"])
    hour_of_day = int(row["hour_of_day"])
    context = build_routing_context(scenario_type, hour_of_day)

    predictor = EdgeCongestionPredictor()
    prediction = predictor.predict_edge(edge_id, context)

    print("Selected edge_id:", edge_id)
    print("Selected scenario_type:", scenario_type)
    print("Selected hour_of_day:", hour_of_day)
    print("Context:", context.label)
    print("Predicted congestion class:", prediction)


if __name__ == "__main__":
    main()
