import pandas as pd
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"

base_faible = ROOT_DIR / "2026-04-25-09-57-47" / "edgeData_faible.csv"
base_moyen = ROOT_DIR / "2026-04-25-09-45-29" / "edgeData_moyen.csv"
base_fort = ROOT_DIR / "2026-04-25-09-15-50" / "edgeData_fort.csv"

df_faible = pd.read_csv(base_faible)
df_moyen = pd.read_csv(base_moyen)
df_fort = pd.read_csv(base_fort)

df_faible["scenario_type"] = "faible"
df_moyen["scenario_type"] = "moyen"
df_fort["scenario_type"] = "fort"

df_final = pd.concat([df_faible, df_moyen, df_fort], ignore_index=True)

PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
output_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2.csv"
df_final.to_csv(output_file, index=False, encoding="utf-8")

print("Fichier final créé :", output_file)
print("Nombre total de lignes :", len(df_final))
print(df_final["scenario_type"].value_counts())
