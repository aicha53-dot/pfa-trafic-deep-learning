from pathlib import Path

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[2]
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"

input_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2_v2.csv"
output_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2_v3_lag_clean.csv"

df = pd.read_csv(input_file)
df = df.sort_values(by=["scenario_type", "edge_id", "interval_begin"]).reset_index(drop=True)

zero_when_missing_cols = [
    "density",
    "occupancy",
    "waitingTime",
    "timeLoss",
    "entered",
    "left",
    "flow",
]
for col in zero_when_missing_cols:
    if col in df.columns:
        df[col] = df[col].fillna(0)

if "traveltime" in df.columns:
    df["traveltime"] = df["traveltime"].fillna(
        df.groupby("edge_id")["traveltime"].transform("median")
    )
    df["traveltime"] = df["traveltime"].fillna(df["traveltime"].median())

group_cols = ["scenario_type", "edge_id"]
lag_source_cols = ["speed", "density", "waitingTime", "occupancy", "timeLoss"]

lag_cols = []
for col in lag_source_cols:
    for lag in (1, 2):
        lag_col = f"{col}_lag{lag}"
        df[lag_col] = df.groupby(group_cols)[col].shift(lag)
        lag_cols.append(lag_col)

df[lag_cols] = df[lag_cols].fillna(0)
df.to_csv(output_file, index=False, encoding="utf-8")

print("Fichier avec lags propres cree :", output_file)
print("Nombre total de lignes :", len(df))
print("\nColonnes ajoutees :")
print(lag_cols)
