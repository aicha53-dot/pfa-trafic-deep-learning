from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[1]
METADATA_PATH = ROOT_DIR / "models" / "best_model_metadata.json"
INPUT_PATH = ROOT_DIR / "data" / "processed" / "dataset_traffic_phase2_v3_lag_clean.csv"
OUTPUT_PATH = ROOT_DIR / "data" / "final" / "robust_tplus1_sample_50000.csv.gz"

NROWS = 100_000
SAMPLE_SIZE = 50_000
RANDOM_STATE = 42
GROUP_COLUMNS = ["scenario_type", "edge_id"]
CONTEXT_COLUMNS = ["edge_id", "scenario_type", "hour_of_day", "interval_begin"]
FUTURE_TARGET = "congestion_level_t_plus_1"


def dedupe_preserve_order(columns: list[str]) -> list[str]:
    seen: set[str] = set()
    unique_columns: list[str] = []
    for column in columns:
        if column not in seen:
            unique_columns.append(column)
            seen.add(column)
    return unique_columns


def load_metadata() -> tuple[list[str], str]:
    with METADATA_PATH.open("r", encoding="utf-8") as metadata_file:
        metadata = json.load(metadata_file)

    features = metadata.get("features")
    target = metadata.get("target")

    if not isinstance(features, list) or not all(isinstance(item, str) for item in features):
        raise ValueError(f"Invalid or missing feature list in {METADATA_PATH}")
    if not isinstance(target, str):
        raise ValueError(f"Invalid or missing target in {METADATA_PATH}")

    return features, target


def build_dtype_map(columns: list[str], features: list[str], target: str) -> dict[str, str]:
    dtype_map: dict[str, str] = {}

    for column in columns:
        if column in features or column in {"hour_of_day", "interval_begin"}:
            dtype_map[column] = "float32"

    dtype_map[target] = "int8"
    dtype_map["edge_id"] = "string"
    dtype_map["scenario_type"] = "string"

    return dtype_map


def main() -> None:
    features, target = load_metadata()
    read_columns = dedupe_preserve_order(CONTEXT_COLUMNS + features + [target])

    available_columns = set(pd.read_csv(INPUT_PATH, nrows=0).columns)
    missing_columns = [column for column in read_columns if column not in available_columns]
    if missing_columns:
        raise ValueError(f"Missing required columns in {INPUT_PATH}: {missing_columns}")

    dtype_map = build_dtype_map(read_columns, features, target)
    df = pd.read_csv(
        INPUT_PATH,
        usecols=read_columns,
        dtype=dtype_map,
        nrows=NROWS,
    )

    df = df.sort_values(["scenario_type", "edge_id", "interval_begin"])
    df[FUTURE_TARGET] = df.groupby(GROUP_COLUMNS, sort=False)[target].shift(-1)
    df = df.dropna(subset=[FUTURE_TARGET]).copy()
    df[FUTURE_TARGET] = df[FUTURE_TARGET].astype("int8")

    output_columns = dedupe_preserve_order(features + CONTEXT_COLUMNS + [FUTURE_TARGET])
    df = df[output_columns]

    if len(df) > SAMPLE_SIZE:
        df = df.sample(n=SAMPLE_SIZE, random_state=RANDOM_STATE)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False, compression="gzip")

    file_size_mb = OUTPUT_PATH.stat().st_size / (1024 * 1024)

    print(f"Output path: {OUTPUT_PATH}")
    print(f"Shape: {df.shape}")
    print(f"File size MB: {file_size_mb:.2f}")
    print("Target distribution for congestion_level_t_plus_1:")
    print(df[FUTURE_TARGET].value_counts(dropna=False).sort_index())
    print(f"Unique edge_id: {df['edge_id'].nunique()}")
    print("scenario_type counts:")
    print(df["scenario_type"].value_counts(dropna=False))
    print("hour_of_day counts:")
    print(df["hour_of_day"].value_counts(dropna=False).sort_index())
    print("Columns:")
    print(df.columns.tolist())


if __name__ == "__main__":
    main()
