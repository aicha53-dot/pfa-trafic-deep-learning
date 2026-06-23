# Congestion Score and Prediction

## Congestion Score Formula

The exact formula is in:

```text
scripts/data_preparation/03_build_composite_target.py
```

```text
congestion_score =
  0.35 * (1 - speed_norm)
+ 0.25 * density_norm
+ 0.20 * waitingTime_norm
+ 0.10 * occupancy_norm
+ 0.10 * timeLoss_norm
```

## Meaning of Terms

- `speed_norm`: normalized speed. Congestion increases when speed decreases, so
  the formula uses `1 - speed_norm`.
- `density_norm`: normalized vehicle density. More density usually means more
  congestion.
- `waitingTime_norm`: normalized waiting time. More waiting indicates queues and
  stops.
- `occupancy_norm`: normalized road occupancy. High occupancy means the segment
  is more saturated.
- `timeLoss_norm`: normalized time lost compared with ideal travel.

## Conversion to Classes

The score is ranked and split into 3 quantile classes:

```python
score_rank = df["congestion_score"].rank(method="first")
df["congestion_level_v2"] = pd.qcut(score_rank, q=3, labels=[0, 1, 2]).astype(int)
```

Classes:

- `0`: fluid traffic;
- `1`: moderate congestion;
- `2`: strong congestion.

## Anti-Leakage

Columns used to build the target should not be given directly to the model as
target traces:

- `congestion_score`
- `speed_norm`
- `density_norm`
- `waitingTime_norm`
- `occupancy_norm`
- `timeLoss_norm`

The final app prediction uses the feature order stored in:

```text
models/best_model_metadata.json
```

Active features:

```text
interval_begin, interval_end, traveltime, density, occupancy, waitingTime,
timeLoss, speed, speedRelative, entered, left, flow, hour_of_day,
minute_of_hour, is_peak_hour, speed_lag1, speed_lag2, density_lag1,
density_lag2, waitingTime_lag1, waitingTime_lag2, occupancy_lag1,
occupancy_lag2, timeLoss_lag1, timeLoss_lag2
```

## How `edge_predictor.py` Predicts

File:

```text
app/data_access/edge_predictor.py
```

Steps:

1. Load `models/best_model_metadata.json`.
2. Read `metadata["features"]`.
3. Load `models/best_model.joblib`.
4. Look for a row in
   `data/processed/dataset_traffic_phase2_v3_lag_clean.csv`.
5. Filter by `edge_id`, `scenario_type` and `hour_of_day`.
6. If no exact context exists, fallback to same scenario without hour.
7. If still absent, fallback to global edge data.
8. Build a one-row `pandas.DataFrame` with exact metadata feature order.
9. Call `model.predict(frame)`.
10. Return an integer class `0`, `1` or `2`.

## How Prediction Is Used Later

The predicted class becomes the congestion component of route scoring in:

```text
app/domain/route_recommender.py
```

For each SUMO segment, the route recommender uses:

- predicted congestion level;
- time loss;
- density;
- speed;
- reliability and ISI as additional displayed indicators.
