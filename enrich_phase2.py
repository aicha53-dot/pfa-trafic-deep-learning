import pandas as pd
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"

# Chemins
input_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2.csv"
output_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2_enriched.csv"

# Lire le dataset fusionné
df = pd.read_csv(input_file)

# =========================
# 1) Colonnes temporelles
# =========================
# interval_begin est en secondes
df["hour_of_day"] = ((df["interval_begin"] // 3600) % 24).astype(int)
df["minute_of_hour"] = ((df["interval_begin"] % 3600) // 60).astype(int)

# Heure de pointe simple : 8-10 et 17-19
df["is_peak_hour"] = df["hour_of_day"].apply(
    lambda h: 1 if (8 <= h <= 10) or (17 <= h <= 19) else 0
)

# =========================
# 2) Colonnes contextuelles
# =========================
# On enrichit selon le type de scénario
def assign_day_type(scenario):
    if scenario == "fort":
        return "weekday_peak"
    elif scenario == "moyen":
        return "weekday"
    else:
        return "weekend_or_lightday"

def assign_is_weekend(scenario):
    if scenario == "faible":
        return 1
    return 0

def assign_is_holiday(scenario):
    return 0

def assign_weather(scenario):
    if scenario == "fort":
        return "clear"
    elif scenario == "moyen":
        return "clear"
    else:
        return "clear"

df["day_type"] = df["scenario_type"].apply(assign_day_type)
df["is_weekend"] = df["scenario_type"].apply(assign_is_weekend)
df["is_holiday"] = df["scenario_type"].apply(assign_is_holiday)
df["weather_condition"] = df["scenario_type"].apply(assign_weather)

# =========================
# 3) Aperçu et sauvegarde
# =========================
df.to_csv(output_file, index=False, encoding="utf-8")

print("Fichier enrichi créé :", output_file)
print("Nombre total de lignes :", len(df))
print("\nColonnes finales :")
print(df.columns.tolist())

print("\nRépartition scenario_type :")
print(df["scenario_type"].value_counts())

print("\nAperçu :")
print(df[[
    "interval_begin",
    "interval_end",
    "scenario_type",
    "hour_of_day",
    "minute_of_hour",
    "is_peak_hour",
    "day_type",
    "is_weekend",
    "is_holiday",
    "weather_condition"
]].head(10))
