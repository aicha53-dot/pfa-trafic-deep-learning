import pandas as pd
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"

# Fichiers
input_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2_ready.csv"
output_file = PROCESSED_DATA_DIR / "dataset_traffic_model_ready.csv"

# Lire les données
df = pd.read_csv(input_file)

# Colonnes numériques utiles
numeric_cols = [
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
    "is_weekend",
    "is_holiday",
]

# Remplacer les NaN numériques par 0
df[numeric_cols] = df[numeric_cols].fillna(0)

# Colonnes catégorielles
categorical_cols = ["scenario_type", "day_type", "weather_condition"]

# Encodage one-hot
df = pd.get_dummies(df, columns=categorical_cols, drop_first=False)

# Supprimer edge_id pour le premier modèle
if "edge_id" in df.columns:
    df = df.drop(columns=["edge_id"])

# Sauvegarder
df.to_csv(output_file, index=False, encoding="utf-8")

print("Fichier prêt pour le modèle créé :", output_file)
print("Nombre total de lignes :", len(df))
print("\nColonnes finales :")
print(df.columns.tolist())
print("\nValeurs manquantes restantes :")
print(df.isna().sum().sum())
print("\nAperçu :")
print(df.head(10))
