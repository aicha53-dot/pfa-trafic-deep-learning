from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from app.config.model_paths import MODEL_METADATA_PATH, MODEL_PATH  # noqa: E402
from app.data_access.edge_predictor import patch_sklearn_model_compatibility  # noqa: E402


DATASET_PATH = ROOT_DIR / "data" / "final" / "traffic_congestion_model_dataset_v2.csv"


def main():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")
    if not MODEL_METADATA_PATH.exists():
        raise FileNotFoundError(f"Model metadata file not found: {MODEL_METADATA_PATH}")
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Model dataset not found: {DATASET_PATH}")

    model = patch_sklearn_model_compatibility(joblib.load(MODEL_PATH))
    with MODEL_METADATA_PATH.open("r", encoding="utf-8") as file:
        metadata = json.load(file)

    features = metadata["features"]
    target = metadata["target"]
    required_columns = [*features, target]

    available_columns = pd.read_csv(DATASET_PATH, nrows=0).columns.tolist()
    missing_columns = [
        column for column in required_columns if column not in available_columns
    ]
    if missing_columns:
        raise ValueError(
            "Missing required columns in model dataset: " + ", ".join(missing_columns)
        )

    sample = pd.read_csv(DATASET_PATH, usecols=required_columns, nrows=20)
    predictions = model.predict(sample[features])

    print("Model name:", metadata.get("best_model_name", "N/A"))
    print("Metrics:", metadata.get("metrics", {}))
    print("Number of features:", len(features))
    print("Sample predictions:", [int(value) for value in predictions])
    if target in sample.columns:
        print("True labels:", [int(value) for value in sample[target].tolist()])


if __name__ == "__main__":
    main()
