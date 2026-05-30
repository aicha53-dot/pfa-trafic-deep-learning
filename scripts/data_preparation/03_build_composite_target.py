from pathlib import Path

import pandas as pd
from sklearn.preprocessing import MinMaxScaler


ROOT_DIR = Path(__file__).resolve().parents[2]
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"

input_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2_enriched.csv"
output_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2_v2.csv"

df = pd.read_csv(input_file)

traffic_vars = ["speed", "density", "waitingTime", "occupancy", "timeLoss"]
df[traffic_vars] = df[traffic_vars].fillna(0)

scaler = MinMaxScaler()
df[[f"{col}_norm" for col in traffic_vars]] = scaler.fit_transform(df[traffic_vars])

df["congestion_score"] = (
    0.35 * (1 - df["speed_norm"])
    + 0.25 * df["density_norm"]
    + 0.20 * df["waitingTime_norm"]
    + 0.10 * df["occupancy_norm"]
    + 0.10 * df["timeLoss_norm"]
)

score_rank = df["congestion_score"].rank(method="first")
df["congestion_level_v2"] = pd.qcut(score_rank, q=3, labels=[0, 1, 2]).astype(int)

df.to_csv(output_file, index=False, encoding="utf-8")

print("Fichier cible v2 cree :", output_file)
print("Nombre total de lignes :", len(df))
print("\nRepartition de congestion_level_v2 :")
print(df["congestion_level_v2"].value_counts())
