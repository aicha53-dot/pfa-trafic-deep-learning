from pathlib import Path

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[2]
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"
FINAL_DATA_DIR = ROOT_DIR / "data" / "final"

input_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2_v3_lag_clean.csv"
output_file = FINAL_DATA_DIR / "traffic_congestion_model_dataset_v2.csv"
CHUNK_SIZE = 1_000_000

feature_cols = [
    "interval_begin",
    "interval_end",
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
    "speed_lag1",
    "speed_lag2",
    "density_lag1",
    "density_lag2",
    "waitingTime_lag1",
    "waitingTime_lag2",
    "occupancy_lag1",
    "occupancy_lag2",
    "timeLoss_lag1",
    "timeLoss_lag2",
]
target_col = "congestion_level_v2"

traveltime_median = pd.read_csv(input_file, usecols=["traveltime"])["traveltime"].median()
zero_when_missing_cols = [
    "density",
    "occupancy",
    "waitingTime",
    "timeLoss",
    "entered",
    "left",
    "flow",
    "speed_lag1",
    "speed_lag2",
    "density_lag1",
    "density_lag2",
    "waitingTime_lag1",
    "waitingTime_lag2",
    "occupancy_lag1",
    "occupancy_lag2",
    "timeLoss_lag1",
    "timeLoss_lag2",
]
FINAL_DATA_DIR.mkdir(parents=True, exist_ok=True)

columns_to_read = feature_cols + [target_col]
rows_written = 0
missing_values = 0
target_counts = pd.Series(dtype="int64")

for index, chunk in enumerate(pd.read_csv(input_file, usecols=columns_to_read, chunksize=CHUNK_SIZE)):
    chunk[zero_when_missing_cols] = chunk[zero_when_missing_cols].fillna(0)
    chunk["traveltime"] = chunk["traveltime"].fillna(traveltime_median)
    chunk[feature_cols] = chunk[feature_cols].fillna(0)

    chunk.to_csv(
        output_file,
        index=False,
        encoding="utf-8",
        mode="w" if index == 0 else "a",
        header=index == 0,
    )
    rows_written += len(chunk)
    missing_values += int(chunk.isna().sum().sum())
    target_counts = target_counts.add(chunk[target_col].value_counts(), fill_value=0)

print("Dataset final modele cree :", output_file)
print("Nombre total de lignes :", rows_written)
print("\nColonnes utilisees :")
print(columns_to_read)
print("\nRepartition de la cible :")
print(target_counts.astype(int).sort_index())
print("\nValeurs manquantes restantes :")
print(missing_values)
