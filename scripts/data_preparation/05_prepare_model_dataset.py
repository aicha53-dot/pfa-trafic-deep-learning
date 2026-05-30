from pathlib import Path

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[2]
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"
FINAL_DATA_DIR = ROOT_DIR / "data" / "final"

input_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2_v3_lag_clean.csv"
output_file = FINAL_DATA_DIR / "traffic_congestion_model_dataset_v2.csv"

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

df = pd.read_csv(input_file)
df[feature_cols] = df[feature_cols].fillna(0)

model_df = df[feature_cols + [target_col]].copy()
FINAL_DATA_DIR.mkdir(parents=True, exist_ok=True)
model_df.to_csv(output_file, index=False, encoding="utf-8")

print("Dataset final modele cree :", output_file)
print("Nombre total de lignes :", len(model_df))
print("\nColonnes utilisees :")
print(model_df.columns.tolist())
print("\nRepartition de la cible :")
print(model_df[target_col].value_counts())
print("\nValeurs manquantes restantes :")
print(model_df.isna().sum().sum())
