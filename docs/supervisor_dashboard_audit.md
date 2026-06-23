# Supervisor Dashboard Audit

## Purpose

The supervisor dashboard is designed for a traffic operator. It does not choose
a single route; it helps identify stressed segments, stressed traffic-light
intersections and the effect of a simple traffic-light plan change.

## Files Inspected

- `app/ui/supervisor_dashboard.py`
- `app/data_access/traffic_management.py`
- `data/processed/edge_traffic_management_metrics.csv`
- `data/processed/intersection_stress_index.csv`
- `data/processed/top_critical_traffic_segments.csv`
- `data/processed/traffic_light_plan_ab_comparison.csv`

## Data Loading

`app/data_access/traffic_management.py` loads CSV files with Streamlit cache:

- `load_edge_management_metrics()`
- `load_intersection_stress_index()`
- `load_top_critical_segments(limit=5)`
- `load_plan_ab_comparison()`

If `edge_traffic_management_metrics.csv` is missing, the dashboard shows a
warning.

## KPIs

### Segments near traffic lights

Calculated as:

```python
near_tls_count = int(edge_metrics["near_traffic_light"].fillna(0).sum())
```

Meaning: number of road edges connected to traffic lights.

### ISI max

Maximum value of `intersection_stress_index` over all edge metrics. High value
means at least one very stressed segment.

### ISI median

Median `intersection_stress_index`. It gives a network-level central tendency.

### Average reliability

Mean of `reliability_score`. Higher is better; closer to 100 means more stable
travel time.

### TLS intersections

Number of rows in `intersection_stress_index.csv`, i.e. detected traffic-light
intersections.

## How `near_traffic_light` Is Calculated

Script:

```text
scripts/traffic_management/build_phase4_traffic_management_features.py
```

SUMO network is read with `sumolib.net.readNet(..., withPrograms=True,
withConnections=True)`. For each traffic light, incoming and outgoing lanes are
mapped to edge IDs. An edge receives `near_traffic_light = 1` if it is connected
to a TLS.

Documented values:

- edge count: `2940`;
- edges near traffic lights: `205`;
- traffic lights: `34`.

## Intersection Stress Index

Formula from code:

```text
ISI = 100 * (0.40*waitingTime_norm + 0.35*timeLoss_norm + 0.25*density_norm)
```

Normalization uses the 95th percentile scale from sampled data:

- `waitingTime`: `1.0`
- `timeLoss`: `5.71`
- `density`: `6.23`

Interpretation: high waiting, high time loss and high density increase stress.

## Reliability Score

The script computes:

```text
traveltime_cv = traveltime_std / traveltime_mean
reliability_score = 100 * (1 - clipped(traveltime_cv / p95_traveltime_cv))
```

High reliability means travel time is stable.

## Top Critical Segments

`top_critical_traffic_segments.csv` is produced by sorting edges by
`intersection_stress_index` descending and keeping the top 25. The dashboard
shows the first 5.

Visible columns:

- `edge_id`
- `near_traffic_light`
- `intersection_stress_index`
- `reliability_score`
- `timeLoss_mean`
- `waitingTime_mean`
- `density_mean`

## Stressed Intersections

Traffic-light rows are built by exploding `traffic_light_ids` from edge-level
metrics, then grouping by `traffic_light_id`. The dashboard sorts by
`intersection_stress_index` descending and shows the top 5.

## Plan A / Plan B Comparison

Script:

```text
scripts/traffic_management/compare_tls_plan_ab.py
```

Plan A is the current plan from the representative run
`phase1_07_faible`. Plan B increases green phases by 10% for static traffic
lights; yellow/red phases are unchanged.

The dashboard shows:

- `traveltime_mean`
- `waitingTime_mean`
- `timeLoss_mean`
- `density_mean`

It computes:

```text
delta = Plan B timeLoss_mean - Plan A timeLoss_mean
```

A negative delta means Plan B reduced average time loss in that test.

## Limitations

- Plan B is exploratory and tested on one representative run.
- It is not a full adaptive traffic-light optimization.
- Metrics are from simulated data, not real sensors.
