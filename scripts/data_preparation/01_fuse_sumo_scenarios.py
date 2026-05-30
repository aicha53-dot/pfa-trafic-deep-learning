from pathlib import Path

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[2]
RAW_RUNS_DIR = ROOT_DIR / "data" / "raw" / "sumo_runs"
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"

SCENARIOS = {
    "faible": RAW_RUNS_DIR / "2026-04-25-09-57-47" / "edgeData_faible.csv",
    "moyen": RAW_RUNS_DIR / "2026-04-25-09-45-29" / "edgeData_moyen.csv",
    "fort": RAW_RUNS_DIR / "2026-04-25-09-15-50" / "edgeData_fort.csv",
}


frames = []
for scenario_type, csv_path in SCENARIOS.items():
    df = pd.read_csv(csv_path)
    df["scenario_type"] = scenario_type
    frames.append(df)

df_final = pd.concat(frames, ignore_index=True)

PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
output_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2.csv"
df_final.to_csv(output_file, index=False, encoding="utf-8")

print("Fichier fusionne cree :", output_file)
print("Nombre total de lignes :", len(df_final))
print(df_final["scenario_type"].value_counts())
