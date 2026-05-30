from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

from app.config.context_builder import RoutingContext
from app.config.model_features import MODEL_FEATURES


PROJECT_ROOT = Path(__file__).resolve().parents[2]
EDGE_FEATURE_DATASET = (
    PROJECT_ROOT / "data" / "processed" / "dataset_traffic_phase2_v3_lag_clean.csv"
)


@lru_cache(maxsize=32)
def load_edge_feature_table(
    dataset_path: str = str(EDGE_FEATURE_DATASET),
    scenario_type: str | None = None,
    hour_of_day: int | None = None,
) -> pd.DataFrame:
    path = Path(dataset_path)
    if not path.exists():
        return pd.DataFrame(columns=MODEL_FEATURES)

    usecols = ["edge_id", "scenario_type", "hour_of_day", *MODEL_FEATURES]
    df = pd.read_csv(path, usecols=usecols)
    df["edge_id"] = df["edge_id"].astype(str)
    if scenario_type:
        df = df[df["scenario_type"] == scenario_type]
    if hour_of_day is not None:
        df = df[df["hour_of_day"] == int(hour_of_day)]

    if df.empty and scenario_type:
        return load_edge_feature_table(dataset_path, scenario_type, None)
    if df.empty:
        return load_edge_feature_table(dataset_path, None, None)

    df[MODEL_FEATURES] = df[MODEL_FEATURES].fillna(0)
    return df.groupby("edge_id", as_index=True)[MODEL_FEATURES].mean()


class EdgeCongestionPredictor:
    def __init__(self, model: Any):
        self.model = model

    def predict_edge(self, edge_id: str, context: RoutingContext | None = None) -> int | None:
        features = self.get_edge_features(edge_id, context)
        if features is None:
            return None

        frame = pd.DataFrame([features], columns=MODEL_FEATURES)
        return int(self.model.predict(frame)[0])

    def get_edge_features(self, edge_id: str, context: RoutingContext | None = None) -> list[float] | None:
        edge_features = self._get_feature_table(context)
        edge_key = str(edge_id)
        if edge_features.empty or edge_key not in edge_features.index:
            return None
        return edge_features.loc[edge_key, MODEL_FEATURES].astype(float).tolist()

    @staticmethod
    def _get_feature_table(context: RoutingContext | None) -> pd.DataFrame:
        if context is None:
            return load_edge_feature_table()
        return load_edge_feature_table(
            scenario_type=context.scenario_type,
            hour_of_day=context.hour_of_day,
        )
