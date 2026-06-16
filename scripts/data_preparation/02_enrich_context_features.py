from pathlib import Path

import holidays
import numpy as np
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[2]
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"

input_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2.csv"
output_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2_enriched.csv"

REPRESENTATIVE_DATES = {
    7: "2026-01-11",
    8: "2026-01-12",
    12: "2026-05-01",
    17: "2026-06-16",
    18: "2026-07-30",
    22: "2026-11-18",
}

df = pd.read_csv(input_file)

if "planned_hour_of_day" in df.columns:
    df["hour_of_day"] = df["planned_hour_of_day"].astype(int)
else:
    df["hour_of_day"] = ((df["interval_begin"] // 3600) % 24).astype(int)
df["minute_of_hour"] = ((df["interval_begin"] % 3600) // 60).astype(int)
df["is_peak_hour"] = df["hour_of_day"].apply(
    lambda h: 1 if (8 <= h <= 10) or (17 <= h <= 19) else 0
)
hour_angle = 2 * np.pi * df["hour_of_day"] / 24
df["hour_sin"] = np.sin(hour_angle)
df["hour_cos"] = np.cos(hour_angle)
df["rush_intensity"] = df["hour_of_day"].apply(
    lambda h: 1.0 if (8 <= h <= 9) or (17 <= h <= 18) else (0.5 if h in (7, 10, 16, 19) else 0.0)
)
df["speed_drop_ratio"] = (1 - df["speedRelative"]).clip(lower=0)
df["service_date"] = pd.to_datetime(
    df["hour_of_day"].map(REPRESENTATIVE_DATES), errors="coerce"
)


def assign_day_type(scenario):
    if scenario == "fort":
        return "weekday_peak"
    if scenario == "moyen":
        return "weekday"
    return "weekend_or_lightday"


ma_holidays = holidays.country_holidays("MA", years=sorted(df["service_date"].dt.year.dropna().unique()))


df["day_type"] = df["scenario_type"].apply(assign_day_type)
df["is_weekend"] = df["service_date"].dt.weekday.isin([5, 6]).astype(int)
df["is_public_holiday"] = df["service_date"].dt.date.isin(ma_holidays).astype(int)
df["is_holiday"] = df["is_public_holiday"]
if "weather_condition" not in df.columns:
    df["weather_condition"] = "clear"
df["service_date"] = df["service_date"].dt.strftime("%Y-%m-%d")

df.to_csv(output_file, index=False, encoding="utf-8")

print("Fichier enrichi cree :", output_file)
print("Nombre total de lignes :", len(df))
print("\nColonnes finales :")
print(df.columns.tolist())
print("\nRepartition scenario_type :")
print(df["scenario_type"].value_counts())
print("\nRepartition weather_condition :")
print(df["weather_condition"].value_counts())
print("\nHeures enrichies :")
print(sorted(df["hour_of_day"].unique()))
