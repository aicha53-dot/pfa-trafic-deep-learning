# Architecture finale

## Vue d'ensemble

```text
SUMO / OSM
  -> edgeData XML/CSV
  -> pipeline data_preparation
  -> dataset final tabulaire
  -> modeles ML / DL
  -> indicateurs gestion trafic
  -> application Streamlit
```

Le projet suit une logique reproductible : chaque phase produit des fichiers
intermediaires clairement identifies, puis l'application consomme les sorties
validees.

## Entrees SUMO

Runs principaux :

```text
data/raw/sumo_runs/phase1_*_*
data/raw/sumo_runs/phase2_*_*_*
```

Reseau SUMO exploite :

```text
data/raw/sumo_runs/2026-04-25-09-15-50/osm.net.xml.gz
```

## Pipeline donnees

Scripts :

```text
scripts/data_preparation/01_fuse_sumo_scenarios.py
scripts/data_preparation/02_enrich_context_features.py
scripts/data_preparation/03_build_composite_target.py
scripts/data_preparation/04_add_lag_features.py
scripts/data_preparation/05_prepare_model_dataset.py
scripts/modeling/prepare_lstm_sequences.py
```

Sorties :

```text
data/processed/dataset_traffic_phase2.csv
data/processed/dataset_traffic_phase2_enriched.csv
data/processed/dataset_traffic_phase2_v2.csv
data/processed/dataset_traffic_phase2_v3_lag_clean.csv
data/final/traffic_congestion_model_dataset_v2.csv
data/processed/lstm_sequences_v1.npz
```

## Enrichissement Phase 2

Variables ajoutees :

- `weather_condition` ;
- `hour_sin` ;
- `hour_cos` ;
- `rush_intensity` ;
- `speed_drop_ratio` ;
- `is_public_holiday` ;
- `is_weekend`.

Le calendrier est adapte au Maroc. Ramadan n'est pas ajoute comme variable
artificielle afin de conserver une logique documentaire defendable.

## Modelisation Phase 3

Scripts :

```text
scripts/modeling/train_tabular_models_phase3.py
scripts/modeling/train_sequence_models_phase3.py
```

Artefacts :

```text
models/random_forest_v2_phase3.pkl
models/gradient_boosting_v2_phase3.pkl
models/lstm_v1_phase3.pt
models/bilstm_attention_phase3.pt
```

Metriques et figures :

```text
docs/benchmark_models.md
docs/*_phase3_metrics.json
docs/figures/
```

## Gestion trafic Phase 4

Scripts :

```text
scripts/traffic_management/build_phase4_traffic_management_features.py
scripts/traffic_management/compare_tls_plan_ab.py
```

Sorties :

```text
data/processed/edge_traffic_light_features.csv
data/processed/edge_traffic_management_metrics.csv
data/processed/intersection_stress_index.csv
data/processed/top_critical_traffic_segments.csv
data/processed/traffic_light_plan_ab_comparison.csv
```

## Application Phase 5

Point d'entree :

```text
app/streamlit_app.py
```

Modules principaux :

```text
app/config/context_builder.py
app/domain/route_recommender.py
app/data_access/segment_metrics.py
app/data_access/traffic_management.py
app/routing/sumo_routes.py
app/ui/recommendation_page.py
app/ui/results_view.py
app/ui/map_view.py
app/ui/supervisor_dashboard.py
```

Responsabilites :

- `context_builder.py` : contexte heure/meteo/calendrier ;
- `route_recommender.py` : scoring et classement des routes ;
- `segment_metrics.py` : metriques edge-level pour la carte et les routes ;
- `traffic_management.py` : lecture des sorties Phase 4 ;
- `supervisor_dashboard.py` : dashboard superviseur ;
- `map_view.py` : carte Folium.

## Commandes utiles

Installer :

```bash
pip install -r requirements.txt
```

Lancer l'application :

```bash
streamlit run app/streamlit_app.py
```

Tester le moteur de recommandation :

```bash
python -m unittest tests.test_route_recommender
```

Rejouer le pipeline complet, si necessaire :

```bash
python scripts/data_preparation/01_fuse_sumo_scenarios.py
python scripts/data_preparation/02_enrich_context_features.py
python scripts/data_preparation/03_build_composite_target.py
python scripts/data_preparation/04_add_lag_features.py
python scripts/data_preparation/05_prepare_model_dataset.py
python scripts/modeling/prepare_lstm_sequences.py
```
