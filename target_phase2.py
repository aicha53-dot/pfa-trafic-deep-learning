import pandas as pd
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"

# Fichiers
input_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2_enriched.csv"
output_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2_ready.csv"

# Lire le dataset enrichi
df = pd.read_csv(input_file)

# Créer la variable cible
mapping = {
    "faible": 0,
    "moyen": 1,
    "fort": 2
}

df["congestion_level"] = df["scenario_type"].map(mapping)

# Sauvegarder
df.to_csv(output_file, index=False, encoding="utf-8")

print("Fichier final prêt créé :", output_file)
print("Nombre total de lignes :", len(df))

print("\nRépartition scenario_type :")
print(df["scenario_type"].value_counts())

print("\nRépartition congestion_level :")
print(df["congestion_level"].value_counts())

print("\nAperçu :")
print(df[[
    "scenario_type",
    "congestion_level",
    "density",
    "occupancy",
    "waitingTime",
    "timeLoss",
    "speed",
    "flow"
]].head(10))
