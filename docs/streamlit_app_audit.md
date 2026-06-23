# Streamlit App Audit

## Entry Point

```text
app/streamlit_app.py
```

Run:

```bash
streamlit run app/streamlit_app.py
```

## Tabs

The app has three tabs:

1. `Vue generale`
2. `Recommandation`
3. `Tableau de bord superviseur`

## Vue Generale

Rendered by `render_project_overview()` in
`app/ui/recommendation_page.py`.

It displays:

- best historical Phase 3 model;
- active model from `best_model_metadata.json`;
- model file;
- accuracy;
- F1 macro;
- number of features;
- training rows;
- source: Google Colab training.

## Context Builder

File:

```text
app/config/context_builder.py
```

The context includes:

- `scenario_type`
- `hour_of_day`
- `weather_condition`
- `service_date`
- `is_peak_hour`
- `is_public_holiday`
- `is_weekend`
- display label: `Jour ferie`, `Week-end`, or `Jour ouvrable`

Supported hours:

```text
07:00, 08:00, 12:00, 17:00, 18:00, 22:00
```

## User Inputs

In the recommendation tab, the user selects:

- departure;
- arrival;
- traffic scenario;
- departure hour.

Available locations are defined in `app/routing/demo_routes.py`.

## What Happens on "Recommander l'itineraire"

1. If departure and arrival are identical, a warning is shown.
2. Candidate routes are loaded from `get_candidate_routes()`.
3. `RouteRecommender.recommend()` evaluates routes.
4. Result is stored in `st.session_state`.
5. Map and recommendation results are rendered.

## Recommendation Flow

```text
User selects departure/arrival/scenario/hour
-> RoutingContext is built
-> Candidate routes are generated
-> SUMO snapping is attempted
-> Segment metrics are loaded
-> Model predicts congestion class
-> Segment scores are calculated
-> Route scores are aggregated
-> Best route is selected
-> Map/table/explanation are displayed
```

## Map Rendering

File:

```text
app/ui/map_view.py
```

Uses Folium and Streamlit-Folium. It draws:

- start marker;
- destination marker;
- route lines;
- colored SUMO segments;
- legend;
- popups.

## Results Rendering

File:

```text
app/ui/results_view.py
```

Displays:

- recommended route;
- score global;
- average congestion;
- reliability;
- gap to worst route;
- automatic interpretation;
- route ranking table;
- segment details;
- score visualization.

## Supervisor Dashboard

File:

```text
app/ui/supervisor_dashboard.py
```

Displays:

- management KPIs;
- alerts;
- top 5 critical segments;
- stressed intersections;
- Plan A/B comparison.

## Error Handling and Fallbacks

- Missing Phase 4 outputs: dashboard warning.
- Same departure/destination: recommendation warning.
- Unsupported SUMO snapping: demo fallback route.
- Missing model/metadata: `FileNotFoundError` from predictor.
- Missing required features: `ValueError` with missing names.

## Important Limitation

The app is a decision-support demonstrator, not a complete production GPS. It
uses simulated traffic data and selected demo locations.
