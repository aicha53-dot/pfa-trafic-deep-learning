# Preprocessing Pipeline Audit

## Overview

The preprocessing pipeline lives in:

```text
scripts/data_preparation/
```

It converts raw SUMO outputs into the active edge dataset and final training
dataset.

## `01_fuse_sumo_scenarios.py`

**Objective:** fuse SUMO edgeData CSV files across scenarios, hours and weather.

**Inputs:**

- `data/raw/sumo_runs/*/edgeData_*.csv`

**Output:**

- `data/processed/dataset_traffic_phase2.csv` now archived at
  `archive/old_data/dataset_traffic_phase2.csv`

**Transformations:**

- chooses Phase 2 weather multi-hour files if all exist;
- otherwise Phase 1 multi-hour files;
- otherwise legacy three-run files;
- adds `scenario_type`;
- adds `planned_hour_of_day`;
- adds `weather_condition` when available.

**Risk avoided:** inconsistent scenario naming. The script centralizes scenario
keys and expected file paths.

**Defense explanation:** "This script is the first bridge between simulation and
data science. It fuses many SUMO runs into one table."

## `02_enrich_context_features.py`

**Objective:** add time, calendar and contextual variables.

**Input:** `dataset_traffic_phase2.csv`.

**Output:** `dataset_traffic_phase2_enriched.csv`, archived.

**Columns added:**

- `hour_of_day`
- `minute_of_hour`
- `is_peak_hour`
- `hour_sin`
- `hour_cos`
- `rush_intensity`
- `speed_drop_ratio`
- `service_date`
- `day_type`
- `is_weekend`
- `is_public_holiday`
- `is_holiday`

**Exact formulas/rules:**

```text
hour_of_day = planned_hour_of_day if present else interval_begin // 3600
minute_of_hour = (interval_begin % 3600) // 60
is_peak_hour = 1 if 8 <= hour <= 10 or 17 <= hour <= 19 else 0
hour_angle = 2*pi*hour_of_day/24
hour_sin = sin(hour_angle)
hour_cos = cos(hour_angle)
rush_intensity = 1.0 for 8-9 and 17-18, 0.5 for 7/10/16/19, else 0
speed_drop_ratio = (1 - speedRelative).clip(lower=0)
```

Representative dates:

```text
7 -> 2026-01-11
8 -> 2026-01-12
12 -> 2026-05-01
17 -> 2026-06-16
18 -> 2026-07-30
22 -> 2026-11-18
```

**Risk:** calendar features are representative, not measured real-world dates.

**Defense explanation:** "The simulation had traffic hours; we enriched them
with defendable contextual variables so the model can account for time and
calendar effects."

## `03_build_composite_target.py`

**Objective:** build the congestion target.

**Input:** `dataset_traffic_phase2_enriched.csv`.

**Output:** `dataset_traffic_phase2_v2.csv`.

**Formula found in code:**

```text
congestion_score =
  0.35 * (1 - speed_norm)
+ 0.25 * density_norm
+ 0.20 * waitingTime_norm
+ 0.10 * occupancy_norm
+ 0.10 * timeLoss_norm
```

The script uses `MinMaxScaler` on:

```text
speed, density, waitingTime, occupancy, timeLoss
```

Target creation:

```text
score_rank = congestion_score.rank(method="first")
congestion_level_v2 = pd.qcut(score_rank, q=3, labels=[0, 1, 2])
```

**Meaning:**

- class `0`: fluid;
- class `1`: moderate congestion;
- class `2`: strong congestion.

**Risk:** the target is derived from features, so target-building variables must
not be reused directly as model inputs.

**Defense explanation:** "Because we do not have human labels, we create a
methodological congestion target from SUMO traffic indicators."

## `04_add_lag_features.py`

**Objective:** add temporal memory to tabular models.

**Input:** `dataset_traffic_phase2_v2.csv`.

**Output:** `dataset_traffic_phase2_v3_lag_clean.csv`.

**Operations:**

- sort by `scenario_type`, `edge_id`, `interval_begin`;
- fill missing density/occupancy/waiting/time/flow-like columns with `0`;
- fill missing `traveltime` by edge median, then global median;
- add lag 1 and lag 2 for:
  `speed`, `density`, `waitingTime`, `occupancy`, `timeLoss`.

**Grouping:**

```text
group_cols = ["scenario_type", "edge_id"]
```

**Risk avoided:** mixing temporal history across different edges or scenarios.

**Defense explanation:** "A Random Forest does not naturally know the previous
state of a road segment. Lag features give it short-term memory."

## `05_prepare_model_dataset.py`

**Objective:** produce the final model dataset.

**Input:** `dataset_traffic_phase2_v3_lag_clean.csv`.

**Output:** `data/final/traffic_congestion_model_dataset_v2.csv`.

**Operations:**

- reads data by chunks of `1,000,000` rows;
- selects numeric feature columns and target;
- fills missing values;
- writes the final dataset incrementally.

**Important anti-leakage point:**

The final dataset excludes:

- `edge_id`;
- `scenario_type`;
- `weather_condition`;
- `service_date`;
- `day_type`;
- `congestion_score`;
- `*_norm` columns.

**Note:** this script's final dataset has 31 features plus target. The active
Colab metadata uses 25 features, excluding some contextual features such as
`hour_sin`, `hour_cos`, `rush_intensity`, `speed_drop_ratio`,
`is_public_holiday`, `is_weekend`. The app follows the metadata feature order.

**Defense explanation:** "The final dataset is the clean input for supervised
training. It keeps useful numeric variables and removes columns that would make
the model cheat."
