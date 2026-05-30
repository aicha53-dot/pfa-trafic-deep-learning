from pathlib import Path

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[2]
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"

input_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2.csv"
output_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2_enriched.csv"

df = pd.read_csv(input_file)

df["hour_of_day"] = ((df["interval_begin"] // 3600) % 24).astype(int)
df["minute_of_hour"] = ((df["interval_begin"] % 3600) // 60).astype(int)
df["is_peak_hour"] = df["hour_of_day"].apply(
    lambda h: 1 if (8 <= h <= 10) or (17 <= h <= 19) else 0
)


def assign_day_type(scenario):
    if scenario == "fort":
        return "weekday_peak"
    if scenario == "moyen":
        return "weekday"
    return "weekend_or_lightday"


def assign_is_weekend(scenario):
    return 1 if scenario == "faible" else 0


df["day_type"] = df["scenario_type"].apply(assign_day_type)
df["is_weekend"] = df["scenario_type"].apply(assign_is_weekend)
df["is_holiday"] = 0
df["weather_condition"] = "clear"

df.to_csv(output_file, index=False, encoding="utf-8")

print("Fichier enrichi cree :", output_file)
print("Nombre total de lignes :", len(df))
print("\nColonnes finales :")
print(df.columns.tolist())
print("\nRepartition scenario_type :")
print(df["scenario_type"].value_counts())
