from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.impute import SimpleImputer

from app.config.context_builder import RoutingContext
from app.config.model_paths import MODEL_METADATA_PATH, MODEL_PATH


PROJECT_ROOT = Path(__file__).resolve().parents[2]
EDGE_FEATURE_DATASET = (
    PROJECT_ROOT / "data" / "processed" / "dataset_traffic_phase2_v3_lag_clean.csv"
)


@lru_cache(maxsize=1)
def load_model_metadata(metadata_path: str = str(MODEL_METADATA_PATH)) -> dict[str, Any]:
    path = Path(metadata_path)
    if not path.exists():
        raise FileNotFoundError(f"Model metadata file not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        metadata = json.load(file)

    features = metadata.get("features")
    if not isinstance(features, list) or not features:
        raise ValueError(
            f"Model metadata must contain a non-empty 'features' list: {path}"
        )
    return metadata


def get_model_feature_order() -> list[str]:
    return [str(feature) for feature in load_model_metadata()["features"]]


@lru_cache(maxsize=1)
def load_prediction_model(model_path: str = str(MODEL_PATH)):
    path = Path(model_path)
    if not path.exists():
        raise FileNotFoundError(f"Model file not found: {path}")
    return patch_sklearn_model_compatibility(joblib.load(path))


def patch_sklearn_model_compatibility(model: Any) -> Any:
    """Patch older sklearn objects loaded in newer sklearn runtimes."""
    for estimator in _iter_estimators(model):
        if (
            isinstance(estimator, SimpleImputer)
            and not hasattr(estimator, "_fill_dtype")
            and hasattr(estimator, "_fit_dtype")
        ):
            estimator._fill_dtype = estimator._fit_dtype
        if hasattr(estimator, "n_jobs"):
            estimator.n_jobs = 1
    return model


def _iter_estimators(estimator: Any):
    yield estimator

    if hasattr(estimator, "steps"):
        for _, step in estimator.steps:
            yield from _iter_estimators(step)

    if hasattr(estimator, "estimators_"):
        for child in estimator.estimators_:
            yield from _iter_estimators(child)


@lru_cache(maxsize=32)
def load_edge_feature_table(
    dataset_path: str = str(EDGE_FEATURE_DATASET),
    scenario_type: str | None = None,
    hour_of_day: int | None = None,
) -> pd.DataFrame:
    model_features = get_model_feature_order()
    path = Path(dataset_path)
    if not path.exists():
        return pd.DataFrame(columns=model_features)

    required_columns = ["edge_id", "scenario_type", "hour_of_day", *model_features]
    available_columns = pd.read_csv(path, nrows=0).columns.tolist()
    missing_features = [
        feature for feature in required_columns if feature not in available_columns
    ]
    if missing_features:
        raise ValueError(
            "Missing required feature columns in selected traffic dataset: "
            + ", ".join(missing_features)
        )

    usecols = required_columns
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

    df[model_features] = df[model_features].fillna(0)
    return df.groupby("edge_id", as_index=True)[model_features].mean()


@lru_cache(maxsize=2048)
def load_edge_feature_row(
    edge_id: str,
    dataset_path: str = str(EDGE_FEATURE_DATASET),
    scenario_type: str | None = None,
    hour_of_day: int | None = None,
) -> pd.Series | None:
    model_features = get_model_feature_order()
    path = Path(dataset_path)
    if not path.exists():
        return None

    required_columns = ["edge_id", "scenario_type", "hour_of_day", *model_features]
    available_columns = pd.read_csv(path, nrows=0).columns.tolist()
    missing_features = [
        feature for feature in required_columns if feature not in available_columns
    ]
    if missing_features:
        raise ValueError(
            "Missing required feature columns in selected traffic dataset: "
            + ", ".join(missing_features)
        )

    attempts = []
    if scenario_type is not None and hour_of_day is not None:
        attempts.append((scenario_type, int(hour_of_day)))
    if scenario_type is not None:
        attempts.append((scenario_type, None))
    attempts.append((None, None))

    for scenario_filter, hour_filter in attempts:
        row = _find_first_matching_edge_row(
            path=path,
            usecols=required_columns,
            edge_id=str(edge_id),
            scenario_type=scenario_filter,
            hour_of_day=hour_filter,
        )
        if row is not None:
            return row[model_features].fillna(0)

    return None


def _find_first_matching_edge_row(
    path: Path,
    usecols: list[str],
    edge_id: str,
    scenario_type: str | None,
    hour_of_day: int | None,
) -> pd.Series | None:
    chunks = pd.read_csv(
        path,
        usecols=usecols,
        chunksize=100_000,
        dtype={"edge_id": str, "scenario_type": str},
    )
    for chunk in chunks:
        mask = chunk["edge_id"].astype(str).eq(edge_id)
        if scenario_type is not None:
            mask &= chunk["scenario_type"].eq(scenario_type)
        if hour_of_day is not None:
            mask &= pd.to_numeric(chunk["hour_of_day"], errors="coerce").eq(hour_of_day)

        matches = chunk.loc[mask]
        if not matches.empty:
            return matches.iloc[0]
    return None


class EdgeCongestionPredictor:
    def __init__(self, model: Any | None = None, metadata: dict[str, Any] | None = None):
        self.metadata = metadata or load_model_metadata()
        self.feature_order = [str(feature) for feature in self.metadata["features"]]
        self.model = (
            patch_sklearn_model_compatibility(model)
            if model is not None
            else load_prediction_model()
        )

    def predict_edge(self, edge_id: str, context: RoutingContext | None = None) -> int | None:
        features = self.get_edge_features(edge_id, context)
        if features is None:
            return None

        frame = pd.DataFrame([features], columns=self.feature_order)
        return int(self.model.predict(frame)[0])

    def get_edge_features(self, edge_id: str, context: RoutingContext | None = None) -> list[float] | None:
        if context is None:
            row = load_edge_feature_row(str(edge_id))
        else:
            row = load_edge_feature_row(
                str(edge_id),
                scenario_type=context.scenario_type,
                hour_of_day=context.hour_of_day,
            )

        if row is None:
            return None

        missing_features = [
            feature for feature in self.feature_order if feature not in row.index
        ]
        if missing_features:
            raise ValueError(
                "Missing required feature columns for edge prediction: "
                + ", ".join(missing_features)
            )

        return row[self.feature_order].astype(float).tolist()

    @staticmethod
    def _get_feature_table(context: RoutingContext | None) -> pd.DataFrame:
        if context is None:
            return load_edge_feature_table()
        return load_edge_feature_table(
            scenario_type=context.scenario_type,
            hour_of_day=context.hour_of_day,
        )
