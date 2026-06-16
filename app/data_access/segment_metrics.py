from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from app.config.context_builder import RoutingContext

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TRAFFIC_DATASET = PROJECT_ROOT / "data" / "processed" / "dataset_traffic_phase2_v3_lag_clean.csv"
TRAFFIC_MANAGEMENT_DATASET = (
    PROJECT_ROOT / "data" / "processed" / "edge_traffic_management_metrics.csv"
)


@dataclass(frozen=True)
class SegmentMetrics:
    edge_id: str
    congestion_level: int
    density: float
    speed: float
    time_loss: float
    near_traffic_light: int = 0
    intersection_stress_index: float | None = None
    reliability_score: float | None = None


@lru_cache(maxsize=32)
def load_segment_metrics(
    dataset_path: str = str(TRAFFIC_DATASET),
    scenario_type: str | None = None,
    hour_of_day: int | None = None,
) -> dict[str, SegmentMetrics]:
    lightweight_metrics = load_lightweight_segment_metrics()
    if lightweight_metrics:
        return lightweight_metrics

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

    if TRAFFIC_MANAGEMENT_DATASET.exists():
        management = pd.read_csv(
            TRAFFIC_MANAGEMENT_DATASET,
            usecols=[
                "edge_id",
                "near_traffic_light",
                "intersection_stress_index",
                "reliability_score",
            ],
        )
        management["edge_id"] = management["edge_id"].astype(str)
        aggregated = aggregated.merge(management, on="edge_id", how="left")
    else:
        aggregated["near_traffic_light"] = 0
        aggregated["intersection_stress_index"] = None
        aggregated["reliability_score"] = None

    aggregated["near_traffic_light"] = aggregated["near_traffic_light"].fillna(0).astype(int)

    return {
        row.edge_id: SegmentMetrics(
            edge_id=row.edge_id,
            congestion_level=int(row.congestion_level),
            density=float(row.density),
            speed=float(row.speed),
            time_loss=float(row.time_loss),
            near_traffic_light=int(row.near_traffic_light),
            intersection_stress_index=(
                None
                if pd.isna(row.intersection_stress_index)
                else float(row.intersection_stress_index)
            ),
            reliability_score=(
                None if pd.isna(row.reliability_score) else float(row.reliability_score)
            ),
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
            "near_traffic_light": 0,
            "intersection_stress_index": None,
            "reliability_score": None,
            "metrics_source": "fallback",
        }

    return {
        "congestion_level": metrics.congestion_level,
        "density": round(metrics.density, 3),
        "speed": None if metrics.speed <= 0 else round(metrics.speed, 3),
        "time_loss": round(metrics.time_loss, 3),
        "near_traffic_light": metrics.near_traffic_light,
        "intersection_stress_index": (
            None
            if metrics.intersection_stress_index is None
            else round(metrics.intersection_stress_index, 3)
        ),
        "reliability_score": (
            None if metrics.reliability_score is None else round(metrics.reliability_score, 3)
        ),
        "metrics_source": "edge_traffic_management_metrics.csv",
    }


@lru_cache(maxsize=1)
def load_lightweight_segment_metrics(
    dataset_path: str = str(TRAFFIC_MANAGEMENT_DATASET),
) -> dict[str, SegmentMetrics]:
    path = Path(dataset_path)
    if not path.exists():
        return {}

    usecols = [
        "edge_id",
        "near_traffic_light",
        "reliability_score",
        "timeLoss_mean",
        "density_mean",
        "intersection_stress_index",
    ]
    df = pd.read_csv(path, usecols=usecols)
    if df.empty:
        return {}

    df["edge_id"] = df["edge_id"].astype(str)
    df["near_traffic_light"] = df["near_traffic_light"].fillna(0).astype(int)
    df[["density_mean", "timeLoss_mean", "intersection_stress_index"]] = df[
        ["density_mean", "timeLoss_mean", "intersection_stress_index"]
    ].fillna(0.0)

    return {
        row.edge_id: SegmentMetrics(
            edge_id=row.edge_id,
            congestion_level=_congestion_level_from_stress(row.intersection_stress_index),
            density=float(row.density_mean),
            speed=0.0,
            time_loss=float(row.timeLoss_mean),
            near_traffic_light=int(row.near_traffic_light),
            intersection_stress_index=(
                None
                if pd.isna(row.intersection_stress_index)
                else float(row.intersection_stress_index)
            ),
            reliability_score=(
                None if pd.isna(row.reliability_score) else float(row.reliability_score)
            ),
        )
        for row in df.itertuples(index=False)
    }


def _congestion_level_from_stress(intersection_stress_index: Any) -> int:
    stress = float(np.nan_to_num(intersection_stress_index, nan=0.0))
    if stress >= 66.0:
        return 2
    if stress >= 33.0:
        return 1
    return 0
