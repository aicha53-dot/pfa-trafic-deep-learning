# App Numbers Explanation

## Active Model Metrics

Displayed in `Vue generale` from `models/best_model_metadata.json`.

- **Model name:** `best_model_name`, currently `random_forest_light`.
- **Model file:** `best_model.joblib`.
- **Accuracy:** percentage of correct predictions on the metadata test set.
- **F1 macro:** average F1 score across classes 0, 1 and 2.
- **Number of features:** `len(metadata["features"])`, currently 25.
- **Training rows:** `training_rows`, currently 50000.

## Recommendation Numbers

### Number of candidates

Displayed before recommendation. Comes from `len(candidate_routes)` in
`app/ui/recommendation_page.py`.

### Context labels

Built by `RoutingContext`:

- traffic scenario;
- hour;
- weather;
- calendar label: `Jour ferie`, `Week-end`, or `Jour ouvrable`.

### Score global

Calculated in `app/domain/route_recommender.py`.

```text
route_score = weighted average of segment_score by segment length
```

Lower is better.

### Congestion moyenne

Length-weighted average of predicted congestion class:

- 0 fluid;
- 1 moderate;
- 2 strong.

### Fiabilite

Weighted route average of `reliability_score`. It is displayed `/100`. Higher
means more stable travel time.

### Distance

Total route length in kilometers, from SUMO edge lengths or demo segment
lengths.

### ISI moyen

Weighted average of `intersection_stress_index`. Higher means more stress from
waiting time, time loss and density.

### Segments pres feux

Count of evaluated segments where `near_traffic_light = 1`.

### Ecart avec la moins favorable

```text
worst_route.score - best_route.score
```

It shows how much better the recommended route is compared with the least
favorable route.

### Ranking table

Routes sorted by ascending score. The first row is the recommended route.

## Dashboard KPIs

### Segments near traffic lights

Sum of `near_traffic_light` over all edge metrics.

### ISI max

Maximum `intersection_stress_index` in
`edge_traffic_management_metrics.csv`.

### Median ISI

Median of `intersection_stress_index`. Shows the central stress level.

### Average reliability

Mean of `reliability_score`. Higher is better.

### TLS intersections

Number of traffic-light intersections in `intersection_stress_index.csv`.

## Top Critical Segments

Comes from `top_critical_traffic_segments.csv`. Segments are selected by highest
`intersection_stress_index`.

## Plan A / Plan B Values

Comes from `traffic_light_plan_ab_comparison.csv`.

Plan A is the current plan. Plan B is green phases +10%.

### Delta timeLoss

Calculated in the dashboard:

```text
Plan B timeLoss_mean - Plan A timeLoss_mean
```

Negative value means Plan B reduced average time loss.

## Map Legend

Route/segment colors:

- green: recommended or fluid;
- orange: alternative or moderate;
- red: high congestion.

Colors help the jury visually understand the route decision.
