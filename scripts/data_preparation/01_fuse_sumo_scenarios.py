from pathlib import Path

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[2]
RAW_RUNS_DIR = ROOT_DIR / "data" / "raw" / "sumo_runs"
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"

HOURS = (7, 8, 12, 17, 18, 22)
SCENARIO_TYPES = ("faible", "moyen", "fort")
WEATHER_TYPES = ("clear", "rain", "fog")
WEATHER_BY_HOUR = {
    7: "clear",
    8: "rain",
    12: "clear",
    17: "fog",
    18: "rain",
    22: "fog",
}

LEGACY_SCENARIOS = {
    "faible": RAW_RUNS_DIR / "2026-04-25-09-57-47" / "edgeData_faible.csv",
    "moyen": RAW_RUNS_DIR / "2026-04-25-09-45-29" / "edgeData_moyen.csv",
    "fort": RAW_RUNS_DIR / "2026-04-25-09-15-50" / "edgeData_fort.csv",
}

PHASE1_SCENARIOS = {
    (scenario, hour): RAW_RUNS_DIR
    / f"phase1_{hour:02d}_{scenario}"
    / f"edgeData_{scenario}_{hour:02d}.csv"
    for hour in HOURS
    for scenario in SCENARIO_TYPES
}

PHASE2_WEATHER_SCENARIOS = {}
for hour in HOURS:
    for scenario in SCENARIO_TYPES:
        weather = WEATHER_BY_HOUR[hour]
        if weather == "clear":
            PHASE2_WEATHER_SCENARIOS[(scenario, hour, weather)] = (
                RAW_RUNS_DIR
                / f"phase1_{hour:02d}_{scenario}"
                / f"edgeData_{scenario}_{hour:02d}.csv"
            )
        else:
            PHASE2_WEATHER_SCENARIOS[(scenario, hour, weather)] = (
                RAW_RUNS_DIR
                / f"phase2_{hour:02d}_{scenario}_{weather}"
                / f"edgeData_{scenario}_{hour:02d}_{weather}.csv"
            )


def get_input_files():
    if all(path.exists() for path in PHASE2_WEATHER_SCENARIOS.values()):
        return PHASE2_WEATHER_SCENARIOS.items(), "phase2_weather_multi_hour"
    if all(path.exists() for path in PHASE1_SCENARIOS.values()):
        return PHASE1_SCENARIOS.items(), "phase1_multi_hour"
    return LEGACY_SCENARIOS.items(), "legacy_three_runs"


frames = []
input_files, source_mode = get_input_files()
for key, csv_path in input_files:
    if isinstance(key, tuple) and len(key) == 3:
        scenario_type, planned_hour, weather_condition = key
    elif isinstance(key, tuple):
        scenario_type, planned_hour = key
        weather_condition = None
    else:
        scenario_type, planned_hour = key, None
        weather_condition = None

    df = pd.read_csv(csv_path)
    df["scenario_type"] = scenario_type
    if planned_hour is not None:
        df["planned_hour_of_day"] = planned_hour
    if weather_condition is not None:
        df["weather_condition"] = weather_condition
    frames.append(df)

df_final = pd.concat(frames, ignore_index=True)

PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
output_file = PROCESSED_DATA_DIR / "dataset_traffic_phase2.csv"
df_final.to_csv(output_file, index=False, encoding="utf-8")

print("Fichier fusionne cree :", output_file)
print("Mode source :", source_mode)
print("Nombre total de lignes :", len(df_final))
print(df_final["scenario_type"].value_counts())
if "planned_hour_of_day" in df_final.columns:
    print("Heures planifiees :", sorted(df_final["planned_hour_of_day"].unique()))
if "weather_condition" in df_final.columns:
    print("Conditions meteo :", sorted(df_final["weather_condition"].unique()))
