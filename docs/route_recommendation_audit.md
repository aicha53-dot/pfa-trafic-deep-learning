# Route Recommendation Audit

## Files Inspected

- `app/domain/route_recommender.py`
- `app/routing/sumo_routes.py`
- `app/routing/demo_routes.py`
- `app/config/geo_points.py`
- `app/data_access/edge_predictor.py`
- `app/data_access/segment_metrics.py`
- `app/ui/map_view.py`
- `app/ui/results_view.py`

## Departure and Arrival Points

Available demo locations are defined in `app/routing/demo_routes.py` and
coordinates are defined in `app/config/geo_points.py`:

- Gare Rabat-Agdal
- Avenue de France
- Universite Mohammed V
- Arribat Center
- Hay Riad

## Snapping to SUMO Network

`app/routing/sumo_routes.py` loads:

```text
data/raw/sumo_runs/2026-04-25-09-15-50/osm.net.xml.gz
```

It builds a NetworkX graph from SUMO edges. Points are converted to SUMO
coordinate space and snapped to the nearest graph node.

```text
MAX_SNAP_DISTANCE_M = 600.0
```

If a point is farther than 600 meters from the local SUMO network, the app does
not force an unreliable route. It falls back to demo geometry.

## Candidate Routes

SUMO candidates are generated with:

```python
nx.shortest_simple_paths(graph, start_node, destination_node, weight="weight")
```

The app keeps up to 3 routes, avoids near-duplicate lengths, and rejects routes
too long compared with the shortest route.

## Fallback Demo Routes

`app/routing/demo_routes.py` contains manual route examples. They are used when:

- selected pair has predefined demo routes;
- SUMO snapping is not reliable;
- no SUMO path is found.

The UI warns the user when fallback geometry is used.

## Segment Metrics

`app/data_access/segment_metrics.py` loads:

- `data/processed/edge_traffic_management_metrics.csv`
- fallback from `dataset_traffic_phase2_v3_lag_clean.csv` if needed.

Each segment can include:

- `congestion_level`
- `density`
- `speed`
- `time_loss`
- `near_traffic_light`
- `intersection_stress_index`
- `reliability_score`

## Segment Score Formula

From `RouteScoreConfig`:

```text
congestion_weight = 0.50
time_loss_weight = 0.25
density_weight = 0.15
speed_weight = 0.10
reference_time_loss = 120.0
reference_density = 30.0
reference_speed = 16.67
```

Per segment:

```text
congestion_component = predicted_congestion_level / 2.0
time_loss_component = min(time_loss / 120, 1)
density_component = min(density / 30, 1)
speed_component = 1 - speed / 16.67, clipped to [0, 1]

segment_score =
  0.50 * congestion_component
+ 0.25 * time_loss_component
+ 0.15 * density_component
+ 0.10 * speed_component
```

The global route score is a length-weighted average of segment scores:

```text
route_score = sum(segment_score * length_km) / total_length_km
```

Lower score is better.

## Best Route and Alternatives

`RouteRecommender.recommend()` evaluates all routes, removes empty routes, sorts
by ascending score, and returns:

- `best_route`: lowest score;
- `alternatives`: all other valid routes;
- `routes`: all evaluations;
- explanation text.

## Map Colors and Popups

`app/ui/map_view.py` uses:

- green for recommended/fluid;
- orange for alternative/moderate;
- red for high congestion.

Popups show:

- route ID;
- score;
- distance;
- average congestion;
- geometry source;
- edge ID;
- density;
- speed;
- time loss;
- metrics source.

## Visible Numbers in Recommendation Page

- **Score global:** length-weighted route score. Lower is better.
- **Congestion moyenne:** length-weighted average predicted class from 0 to 2.
- **Fiabilite:** weighted average `reliability_score`, displayed `/100`.
- **Ecart avec la moins favorable:** worst route score minus best route score.
- **Distance:** total route length in km.
- **ISI moyen:** weighted average `intersection_stress_index`.
- **Segments pres feux:** count of route segments with `near_traffic_light = 1`.
- **Segments:** number of SUMO/demo segments evaluated.
- **Ranking table:** all routes ordered by score.
- **Interpretation text:** generated explanation comparing best route,
  alternatives, reliability and stress tradeoffs.
