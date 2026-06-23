# Dataset Deep Dictionary

## Dataset Inventory

| Dataset | Status | Role | Rows/columns |
|---|---|---|---|
| `archive/old_data/raw_sumo_runs/` | archived | Raw SUMO runs by scenario/hour | many XML/CSV files |
| `archive/old_data/dataset_traffic_phase2.csv` | archived | fused SUMO dataset | 16 columns |
| `archive/old_data/dataset_traffic_phase2_enriched.csv` | archived | context-enriched dataset | 28 columns |
| `data/processed/dataset_traffic_phase2_v2.csv` | active but should be archived later | target-building dataset | 35 columns |
| `data/processed/dataset_traffic_phase2_v3_lag_clean.csv` | active | application edge-level dataset | 45 columns |
| `data/final/traffic_congestion_model_dataset_v2.csv` | active | final training/testing dataset | 32 columns |
| `data/processed/edge_traffic_management_metrics.csv` | active | dashboard and route metrics | 12 columns |
| `data/processed/intersection_stress_index.csv` | active | TLS/intersection dashboard | 8 columns |
| `data/processed/top_critical_traffic_segments.csv` | active | top critical segments | 12 columns |
| `data/processed/traffic_light_plan_ab_comparison.csv` | active | Plan A/B comparison | 6 columns |
| `archive/old_data/lstm_sequences_v1.npz` | archived | sequence dataset for LSTM | documented shape `(720300, 5, 13)` in older docs; Phase 3 script used sampled sequences |

Large CSV row counts were not recomputed during this audit to avoid loading
multi-GB files. Existing benchmark metadata reports full class counts of
`19,977,300` per class in the final tabular dataset, about `59.9M` rows.

## Raw SUMO Files

**Role:** source traffic simulation outputs.

**Source:** SUMO runs generated from Rabat-Agdal OpenStreetMap network.

**Use:** documentation and reproducibility, now archived except the active
network:

```text
data/raw/sumo_runs/2026-04-25-09-15-50/osm.net.xml.gz
```

## Processed Dataset Roles

### `dataset_traffic_phase2.csv`

Archived in `archive/old_data/`. It is produced by
`01_fuse_sumo_scenarios.py`. It fuses scenarios and adds:

- `scenario_type`
- `planned_hour_of_day`
- `weather_condition`

### `dataset_traffic_phase2_enriched.csv`

Archived in `archive/old_data/`. It is produced by
`02_enrich_context_features.py`. It adds time, weather/calendar and context
columns.

### `dataset_traffic_phase2_v2.csv`

Still active only because Windows locked it during cleanup. It is not used by
the app. It includes normalized target-building columns and
`congestion_level_v2`.

### `dataset_traffic_phase2_v3_lag_clean.csv`

Active and used by the app. It contains:

- SUMO measures;
- context columns;
- target-building trace columns;
- lag features;
- `edge_id`, `scenario_type`, `hour_of_day` needed for edge prediction.

### `traffic_congestion_model_dataset_v2.csv`

Active final training dataset. It removes `edge_id`, `scenario_type` and raw
categorical context. It contains numeric model features and target.

## Important SUMO Columns

| Column | Origin | Type | Meaning | Use |
|---|---|---|---|---|
| `edge_id` | SUMO raw | ID | road segment identifier | joins metrics, routing, app edge prediction |
| `interval_begin` | SUMO raw | numeric | start of measurement interval in seconds | time order, model feature |
| `interval_end` | SUMO raw | numeric | end of interval in seconds | model feature |
| `traveltime` | SUMO raw | numeric | average travel time on edge | prediction, reliability |
| `density` | SUMO raw | numeric | vehicles/km on edge | target, prediction, scoring, ISI |
| `occupancy` | SUMO raw | numeric | road occupation percentage | target and prediction |
| `waitingTime` | SUMO raw | numeric | accumulated waiting time | target, prediction, ISI |
| `timeLoss` | SUMO raw | numeric | delay compared with ideal travel | target, prediction, route scoring, ISI |
| `speed` | SUMO raw | numeric | average speed | target, prediction, route scoring |
| `speedRelative` | SUMO raw | numeric | speed relative to reference/free-flow | prediction, speed drop |
| `entered` | SUMO raw | numeric | vehicles entering edge | traffic volume feature |
| `left` | SUMO raw | numeric | vehicles leaving edge | traffic volume feature |
| `flow` | SUMO raw | numeric | traffic flow | prediction feature |

## Contextual Columns

| Column | Origin | Type | Meaning | Use |
|---|---|---|---|---|
| `scenario_type` | engineered | categorical | `faible`, `moyen`, `fort` | filtering, grouping |
| `weather_condition` | engineered | categorical | `clear`, `rain`, `fog` | context trace |
| `hour_of_day` | engineered | numeric | planned/simulated hour | app context and filtering |
| `minute_of_hour` | engineered | numeric | minute from interval | model feature |
| `hour_sin` | engineered | numeric | cyclic hour encoding | Phase 3/final dataset feature |
| `hour_cos` | engineered | numeric | cyclic hour encoding | Phase 3/final dataset feature |
| `is_peak_hour` | engineered | boolean/int | peak-hour indicator | prediction feature |
| `rush_intensity` | engineered | numeric | peak intensity rule | Phase 3 feature |
| `speed_drop_ratio` | engineered | numeric | `1 - speedRelative`, clipped at 0 | Phase 3 feature |
| `is_weekend` | engineered | boolean/int | weekend flag | context and model feature |
| `is_public_holiday` | engineered | boolean/int | Morocco public-holiday flag | context and model feature |
| `day_type` | engineered | categorical | simplified day type from scenario | display/documentation |

## Target-Related Columns

| Column | Origin | Type | Meaning |
|---|---|---|---|
| `speed_norm` | engineered | numeric | MinMax normalized speed |
| `density_norm` | engineered | numeric | MinMax normalized density |
| `waitingTime_norm` | engineered | numeric | MinMax normalized waiting time |
| `occupancy_norm` | engineered | numeric | MinMax normalized occupancy |
| `timeLoss_norm` | engineered | numeric | MinMax normalized time loss |
| `congestion_score` | engineered | numeric | continuous congestion score |
| `congestion_level_v2` | target | int class | 0 fluid, 1 moderate, 2 strong |

The formula in `03_build_composite_target.py` is:

```text
congestion_score =
  0.35 * (1 - speed_norm)
+ 0.25 * density_norm
+ 0.20 * waitingTime_norm
+ 0.10 * occupancy_norm
+ 0.10 * timeLoss_norm
```

The target is created with `pd.qcut(score_rank, q=3, labels=[0, 1, 2])`.

## Lag Columns

| Column | Meaning |
|---|---|
| `speed_lag1`, `speed_lag2` | previous speed values |
| `density_lag1`, `density_lag2` | previous density values |
| `waitingTime_lag1`, `waitingTime_lag2` | previous waiting-time values |
| `occupancy_lag1`, `occupancy_lag2` | previous occupancy values |
| `timeLoss_lag1`, `timeLoss_lag2` | previous time-loss values |

Lag features are created in `04_add_lag_features.py` by sorting by
`scenario_type`, `edge_id`, `interval_begin`, then shifting within groups:

```text
group_cols = ["scenario_type", "edge_id"]
```

They give tabular models a small memory of recent traffic states. LSTM models do
not need these same lag columns when using explicit time windows, because the
sequence itself already contains temporal memory.

## Dashboard Datasets

### `edge_traffic_management_metrics.csv`

Used by dashboard, route details and segment metrics. Important columns:

- `near_traffic_light`
- `traffic_light_ids`
- `traveltime_mean`
- `travel_time_variability`
- `reliability_score`
- `waitingTime_mean`
- `timeLoss_mean`
- `density_mean`
- `intersection_stress_index`

### `intersection_stress_index.csv`

Used by supervisor dashboard. Aggregates edge stress by traffic-light ID.

### `top_critical_traffic_segments.csv`

Used by supervisor dashboard. Top edges sorted by high
`intersection_stress_index`.

### `traffic_light_plan_ab_comparison.csv`

Used by supervisor dashboard. Compares Plan A and Plan B averages for
`traveltime`, `waitingTime`, `timeLoss`, `density`.
