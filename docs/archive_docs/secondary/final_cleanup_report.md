# Rapport de nettoyage final

## Fichiers actifs a conserver

### Application

```text
app/streamlit_app.py
app/domain/route_recommender.py
app/routing/sumo_routes.py
app/data_access/segment_metrics.py
app/data_access/edge_predictor.py
app/config/context_builder.py
app/routing/demo_routes.py
app/config/geo_points.py
app/config/model_features.py
```

### Donnees

```text
data/final/traffic_congestion_model_dataset_v2.csv
data/processed/dataset_traffic_phase2_v3_lag_clean.csv
data/processed/lstm_sequences_v1.npz
data/raw/sumo_runs/
```

### Modeles

```text
models/best_random_forest_v2.pkl
models/lstm_v1.pt
models/lstm_v1_scaler.pkl
```

### Scripts

```text
scripts/data_preparation/
scripts/modeling/
scripts/app/demo_route_recommendation.py
```

### Documentation active

```text
docs/final_project_explanation.md
docs/final_cleanup_report.md
docs/model_comparison_v2.md
docs/lstm_preparation_v1.md
docs/lstm_results_v1.md
docs/route_recommendation_design.md
docs/figures/
```

### Tests

```text
tests/
```

## Fichiers sortis de la version active pendant le nettoyage final

### Datasets intermediaires

Ces fichiers ont ete conserves dans une sauvegarde locale externe non versionnee.

Ces fichiers sont utiles pour la tracabilite du pipeline, mais ne sont pas necessaires pour lancer l'application finale.

### Modele non retenu

Ce fichier a ete conserve dans une sauvegarde locale externe non versionnee.

Gradient Boosting v2 a ete teste mais ne bat pas Random Forest v2.

### Documentation historique

Ces documents ont ete conserves dans une sauvegarde locale externe non versionnee.

Ces documents gardent l'historique des evolutions, mais le support principal est maintenant `docs/final_project_explanation.md`.

## Fichiers supprimes

```text
app/__pycache__/
tests/__pycache__/
docs/.gitkeep
```

Ces fichiers sont des caches ou marqueurs inutiles dans la structure finale. Ils sont regenerables ou sans valeur fonctionnelle.

## Fichiers deja sortis de la version active avant ce nettoyage

Ces fichiers ont ete conserves dans une sauvegarde locale externe non versionnee.

Ils conservent les anciennes versions pour tracabilite.

## Decision finale

La structure active conserve uniquement ce qui sert a :

- lancer l'application Streamlit ;
- expliquer le pipeline ;
- reproduire les modeles principaux ;
- montrer les resultats ;
- executer les tests ;
- soutenir le projet devant un jury.

Le projet est maintenant plus lisible. Les anciennes versions restent disponibles
dans une sauvegarde locale externe, sans encombrer la version active.
