from pathlib import Path

import numpy as np
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[2]
FINAL_DATA_DIR = ROOT_DIR / "data" / "final"
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"

FINAL_TABULAR_DATASET = FINAL_DATA_DIR / "traffic_congestion_model_dataset_v2.csv"
SEQUENCE_SOURCE_FILE = PROCESSED_DATA_DIR / "dataset_traffic_phase2_v3_lag_clean.csv"
OUTPUT_FILE = PROCESSED_DATA_DIR / "lstm_sequences_v1.npz"

WINDOW_SIZE = 5
GROUP_COLS = ["scenario_type", "edge_id"]
TIME_COL = "interval_begin"
TARGET_COL = "congestion_level_v2"

FEATURE_COLS = [
    "traveltime",
    "density",
    "occupancy",
    "waitingTime",
    "timeLoss",
    "speed",
    "speedRelative",
    "entered",
    "left",
    "flow",
    "hour_of_day",
    "minute_of_hour",
    "is_peak_hour",
]


def validate_inputs(df):
    required_cols = set(GROUP_COLS + [TIME_COL, TARGET_COL] + FEATURE_COLS)
    missing_cols = sorted(required_cols - set(df.columns))
    if missing_cols:
        raise ValueError(f"Colonnes manquantes dans le dataset source : {missing_cols}")


def build_sequences(df):
    df = df.sort_values(GROUP_COLS + [TIME_COL]).reset_index(drop=True)
    df[FEATURE_COLS] = df[FEATURE_COLS].fillna(0)

    x_parts = []
    y_parts = []
    skipped_groups = 0

    for _, group in df.groupby(GROUP_COLS, sort=False):
        if len(group) <= WINDOW_SIZE:
            skipped_groups += 1
            continue

        values = group[FEATURE_COLS].to_numpy(dtype=np.float32)
        targets = group[TARGET_COL].to_numpy(dtype=np.int64)

        window_index = (
            np.arange(len(group) - WINDOW_SIZE)[:, None]
            + np.arange(WINDOW_SIZE)[None, :]
        )
        x_parts.append(values[window_index])
        y_parts.append(targets[WINDOW_SIZE:])

    if not x_parts:
        raise ValueError("Aucune sequence n'a pu etre construite.")

    x_seq = np.concatenate(x_parts, axis=0)
    y_seq = np.concatenate(y_parts, axis=0)
    return x_seq, y_seq, skipped_groups


def main():
    if not FINAL_TABULAR_DATASET.exists():
        raise FileNotFoundError(f"Dataset final introuvable : {FINAL_TABULAR_DATASET}")
    if not SEQUENCE_SOURCE_FILE.exists():
        raise FileNotFoundError(f"Dataset source sequence introuvable : {SEQUENCE_SOURCE_FILE}")

    df = pd.read_csv(SEQUENCE_SOURCE_FILE)
    validate_inputs(df)

    x_seq, y_seq, skipped_groups = build_sequences(df)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        OUTPUT_FILE,
        X_seq=x_seq,
        y_seq=y_seq,
        feature_names=np.array(FEATURE_COLS),
        target_name=np.array(TARGET_COL),
        group_cols=np.array(GROUP_COLS),
        time_col=np.array(TIME_COL),
        window_size=np.array(WINDOW_SIZE),
        sequence_source_file=np.array(str(SEQUENCE_SOURCE_FILE.relative_to(ROOT_DIR))),
        final_tabular_dataset=np.array(str(FINAL_TABULAR_DATASET.relative_to(ROOT_DIR))),
    )

    class_counts = pd.Series(y_seq).value_counts().sort_index()

    print("Preparation des sequences LSTM/GRU terminee")
    print("Dataset tabulaire de reference :", FINAL_TABULAR_DATASET)
    print("Dataset source avec cles temporelles :", SEQUENCE_SOURCE_FILE)
    print("Fichier sauvegarde :", OUTPUT_FILE)
    print("Window size :", WINDOW_SIZE)
    print("Nombre total de sequences :", len(y_seq))
    print("Shape X_seq :", x_seq.shape)
    print("Shape y_seq :", y_seq.shape)
    print("Groupes ignores car trop courts :", skipped_groups)
    print("\nVariables utilisees :")
    print(FEATURE_COLS)
    print("\nRepartition des classes :")
    print(class_counts)


if __name__ == "__main__":
    main()
