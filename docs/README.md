# Prediction et gestion intelligente du trafic routier

## Vue d'ensemble

Ce dossier est le point d'entree principal de la documentation finale du PFA. Le
projet construit une chaine complete pour le perimetre Rabat-Agdal : simulation
SUMO/OpenStreetMap, preprocessing, construction d'une cible de congestion,
entrainement ML/DL, export du meilleur modele depuis Google Colab, integration
dans une application Streamlit, recommandation d'itineraire et tableau de bord
superviseur.

## Workflow actif final

```text
SUMO/OpenStreetMap
-> preprocessing
-> congestion target
-> ML/DL training
-> Colab best model
-> Streamlit recommendation
-> supervisor dashboard
```

## Modele actif

```text
models/best_model.joblib
models/best_model_metadata.json
```

Le fichier metadata contient le nom du modele actif, les metriques, la cible et
l'ordre exact des features utilisees par l'application.

## Donnees actives de l'application

```text
data/processed/dataset_traffic_phase2_v3_lag_clean.csv
data/processed/edge_traffic_management_metrics.csv
data/processed/intersection_stress_index.csv
data/processed/top_critical_traffic_segments.csv
data/processed/traffic_light_plan_ab_comparison.csv
data/raw/sumo_runs/2026-04-25-09-15-50/osm.net.xml.gz
```

Le fichier `osm.net.xml.gz` reste actif car il est utilise pour la geometrie des
routes SUMO dans la carte Streamlit.

## Lire en premier

1. `project_full_understanding.md` : explication complete du projet, phase par phase.
2. `dataset_deep_dictionary.md` : dictionnaire detaille des datasets et colonnes.
3. `congestion_score_and_prediction.md` : formule de congestion, cible et prediction.
4. `route_recommendation_audit.md` : moteur de recommandation et score de route.
5. `supervisor_dashboard_audit.md` : indicateurs superviseur, ISI, fiabilite et Plan A/B.
6. `app_numbers_explanation.md` : explication de tous les nombres visibles dans l'app.
7. `final_defense_script.md` : script oral en francais pour la soutenance.
8. `defense_questions_and_answers_deep.md` : questions probables du jury et reponses.

## Documents actifs

```text
project_full_understanding.md
dataset_deep_dictionary.md
preprocessing_pipeline_audit.md
model_training_audit.md
congestion_score_and_prediction.md
route_recommendation_audit.md
supervisor_dashboard_audit.md
streamlit_app_audit.md
defense_questions_and_answers_deep.md
final_defense_script.md
app_numbers_explanation.md
file_to_phase_mapping.md
cleanup_architecture_report.md
data_workflow_trace.md
```

Les dossiers `figures/` et `metrics/` restent actifs pour conserver les courbes,
matrices de confusion, metriques historiques et traces Phase 4.

## Commandes utiles

Tester le modele exporte :

```bash
python scripts/test_best_model.py
```

Tester l'integration du predicteur edge-level :

```bash
python scripts/test_edge_predictor_integration.py
```

Lancer l'application :

```bash
streamlit run app/streamlit_app.py
```

## Notes d'architecture

- Les anciens documents sont conserves dans `docs/archive_docs/`.
- Les anciens modeles et donnees lourdes sont conserves dans `archive/`.
- Le dossier `.agents` a ete detecte vide. Une suppression a ete tentee ; si le
  dossier reste present, c'est uniquement a cause d'une permission/verrou Windows.
