from pathlib import Path
import shutil
import tempfile

import numpy as np
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[2]
FINAL_DATA_DIR = ROOT_DIR / "data" / "final"
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"

FINAL_TABULAR_DATASET = FINAL_DATA_DIR / "traffic_congestion_model_dataset_v2.csv"
SEQUENCE_SOURCE_FILE = PROCESSED_DATA_DIR / "dataset_traffic_phase2_v3_lag_clean.csv"
OUTPUT_FILE = PROCESSED_DATA_DIR / "lstm_sequences_v1.npz"

WINDOW_SIZE = 5
CHUNK_SIZE = 1_000_000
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
    "hour_sin",
    "hour_cos",
    "rush_intensity",
    "speed_drop_ratio",
    "is_public_holiday",
    "is_weekend",
]


def validate_inputs(df):
    required_cols = set(GROUP_COLS + [TIME_COL, TARGET_COL] + FEATURE_COLS)
    missing_cols = sorted(required_cols - set(df.columns))
    if missing_cols:
        raise ValueError(f"Colonnes manquantes dans le dataset source : {missing_cols}")


def iter_completed_groups():
    required_cols = GROUP_COLS + [TIME_COL, TARGET_COL] + FEATURE_COLS
    pending = None

    reader = pd.read_csv(
        SEQUENCE_SOURCE_FILE,
        usecols=required_cols,
        chunksize=CHUNK_SIZE,
        dtype={"scenario_type": "string", "edge_id": "string"},
    )

    for chunk in reader:
        validate_inputs(chunk)
        if pending is not None:
            chunk = pd.concat([pending, chunk], ignore_index=True)

        last_key = tuple(chunk.iloc[-1][GROUP_COLS])
        is_last_group = (
            (chunk[GROUP_COLS[0]] == last_key[0])
            & (chunk[GROUP_COLS[1]] == last_key[1])
        )
        ready = chunk.loc[~is_last_group]
        pending = chunk.loc[is_last_group].copy()

        if ready.empty:
            continue

        for _, group in ready.groupby(GROUP_COLS, sort=False):
            yield group

    if pending is not None and not pending.empty:
        for _, group in pending.groupby(GROUP_COLS, sort=False):
            yield group


def clean_group(group):
    zero_when_missing_cols = [
        "density",
        "occupancy",
        "waitingTime",
        "timeLoss",
        "entered",
        "left",
        "flow",
    ]
    group = group.copy()
    group[zero_when_missing_cols] = group[zero_when_missing_cols].fillna(0)
    group["traveltime"] = group["traveltime"].fillna(group["traveltime"].median())
    group[FEATURE_COLS] = group[FEATURE_COLS].fillna(0)
    return group


def count_sequences():
    sequence_count = 0
    skipped_groups = 0

    for group in iter_completed_groups():
        if len(group) <= WINDOW_SIZE:
            skipped_groups += 1
            continue
        sequence_count += len(group) - WINDOW_SIZE

    if sequence_count == 0:
        raise ValueError("Aucune sequence n'a pu etre construite.")
    return sequence_count, skipped_groups


def write_sequences(x_seq, y_seq):
    offset = 0
    for group in iter_completed_groups():
        if len(group) <= WINDOW_SIZE:
            continue

        group = clean_group(group)
        values = group[FEATURE_COLS].to_numpy(dtype=np.float32)
        targets = group[TARGET_COL].to_numpy(dtype=np.int64)
        window_index = (
            np.arange(len(group) - WINDOW_SIZE)[:, None]
            + np.arange(WINDOW_SIZE)[None, :]
        )
        n_sequences = len(group) - WINDOW_SIZE
        x_seq[offset : offset + n_sequences] = values[window_index]
        y_seq[offset : offset + n_sequences] = targets[WINDOW_SIZE:]
        offset += n_sequences
    return offset


def main():
    if not FINAL_TABULAR_DATASET.exists():
        raise FileNotFoundError(f"Dataset final introuvable : {FINAL_TABULAR_DATASET}")
    if not SEQUENCE_SOURCE_FILE.exists():
        raise FileNotFoundError(f"Dataset source sequence introuvable : {SEQUENCE_SOURCE_FILE}")

    sequence_count, skipped_groups = count_sequences()

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    temp_dir = Path(tempfile.mkdtemp(prefix="lstm_sequences_", dir=OUTPUT_FILE.parent))
    try:
        x_seq = np.lib.format.open_memmap(
            temp_dir / "X_seq.npy",
            mode="w+",
            dtype=np.float32,
            shape=(sequence_count, WINDOW_SIZE, len(FEATURE_COLS)),
        )
        y_seq = np.lib.format.open_memmap(
            temp_dir / "y_seq.npy",
            mode="w+",
            dtype=np.int64,
            shape=(sequence_count,),
        )
        written_count = write_sequences(x_seq, y_seq)
        if written_count != sequence_count:
            raise ValueError(
                f"Nombre de sequences ecrites inattendu : {written_count} au lieu de {sequence_count}"
            )

        x_seq.flush()
        y_seq.flush()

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
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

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
