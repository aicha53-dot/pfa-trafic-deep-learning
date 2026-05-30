from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

from app.config.context_builder import RoutingContext

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TRAFFIC_DATASET = PROJECT_ROOT / "data" / "processed" / "dataset_traffic_phase2_v3_lag_clean.csv"


@dataclass(frozen=True)
class SegmentMetrics:
    edge_id: str
    congestion_level: int
    density: float
    speed: float
    time_loss: float


@lru_cache(maxsize=32)
def load_segment_metrics(
    dataset_path: str = str(TRAFFIC_DATASET),
    scenario_type: str | None = None,
    hour_of_day: int | None = None,
) -> dict[str, SegmentMetrics]:
    path = Path(dataset_path)
    if not path.exists():
        return {}

    usecols = [
        "edge_id",
        "scenario_type",
        "hour_of_day",
        "density",
        "speed",
        "timeLoss",
        "congestion_level_v2",
    ]
    df = pd.read_csv(path, usecols=usecols)
    df["edge_id"] = df["edge_id"].astype(str)
    if scenario_type:
        df = df[df["scenario_type"] == scenario_type]
    if hour_of_day is not None:
        df = df[df["hour_of_day"] == int(hour_of_day)]

    if df.empty and scenario_type:
        return load_segment_metrics(dataset_path, scenario_type, None)
    if df.empty:
        return load_segment_metrics(dataset_path, None, None)

    df[["density", "speed", "timeLoss", "congestion_level_v2"]] = df[
        ["density", "speed", "timeLoss", "congestion_level_v2"]
    ].fillna(0)

    aggregated = (
        df.groupby("edge_id", as_index=False)
        .agg(
            density=("density", "mean"),
            speed=("speed", "mean"),
            time_loss=("timeLoss", "mean"),
            congestion_level=("congestion_level_v2", "mean"),
        )
    )
    aggregated["congestion_level"] = aggregated["congestion_level"].round().clip(0, 2).astype(int)

    return {
        row.edge_id: SegmentMetrics(
            edge_id=row.edge_id,
            congestion_level=int(row.congestion_level),
            density=float(row.density),
            speed=float(row.speed),
            time_loss=float(row.time_loss),
        )
        for row in aggregated.itertuples(index=False)
    }


def load_segment_metrics_for_context(context: RoutingContext | None = None) -> dict[str, SegmentMetrics]:
    if context is None:
        return load_segment_metrics()
    return load_segment_metrics(
        scenario_type=context.scenario_type,
        hour_of_day=context.hour_of_day,
    )


def get_segment_metrics(edge_id: str, metrics_by_edge: dict[str, SegmentMetrics] | None = None) -> SegmentMetrics | None:
    metrics = metrics_by_edge if metrics_by_edge is not None else load_segment_metrics()
    return metrics.get(str(edge_id))


def metrics_to_dict(metrics: SegmentMetrics | None) -> dict[str, Any]:
    if metrics is None:
        return {
            "congestion_level": 1,
            "density": None,
            "speed": None,
            "time_loss": None,
            "metrics_source": "fallback",
        }

    return {
        "congestion_level": metrics.congestion_level,
        "density": round(metrics.density, 3),
        "speed": round(metrics.speed, 3),
        "time_loss": round(metrics.time_loss, 3),
        "metrics_source": "dataset_traffic_phase2_v3_lag_clean.csv",
    }
