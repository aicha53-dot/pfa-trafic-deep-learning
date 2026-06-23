# Cleanup Architecture Report

## Objectif

Nettoyer l'architecture locale sans supprimer definitivement les artefacts. Le
projet doit garder une chaine lisible pour la presentation :

```text
SUMO/raw data -> preprocessing -> Google Colab training -> best model -> VS Code Streamlit app
```

Les fichiers non necessaires a l'application courante sont deplaces vers
`archive/` au lieu d'etre supprimes.

## References inspectees

Audit effectue sur `app/`, `scripts/`, `tests/`, `docs/` et `README.md` avec les
motifs suivants :

- `pd.read_csv`
- `np.load`
- `joblib.load`
- `pickle.load`
- `torch.load`
- `open()`
- chemins contenant `data/` ou `models/`

## Fichiers requis pour lancer Streamlit

Modele actif :

- `models/best_model.joblib`
- `models/best_model_metadata.json`

Donnees applicatives :

- `data/processed/dataset_traffic_phase2_v3_lag_clean.csv`
- `data/processed/edge_traffic_management_metrics.csv`
- `data/processed/intersection_stress_index.csv`
- `data/processed/top_critical_traffic_segments.csv`
- `data/processed/traffic_light_plan_ab_comparison.csv`

Reseau SUMO necessaire a la carte :

- `data/raw/sumo_runs/2026-04-25-09-15-50/osm.net.xml.gz`

Ce fichier reste actif car `app/routing/sumo_routes.py` l'utilise pour construire
le graphe SUMO, rattacher les points depart/arrivee et dessiner les geometries
de routes.

Code applicatif :

- `app/streamlit_app.py`
- `app/config/model_paths.py`
- `app/config/context_builder.py`
- `app/data_access/edge_predictor.py`
- `app/data_access/segment_metrics.py`
- `app/data_access/traffic_management.py`
- `app/domain/route_recommender.py`
- `app/routing/`
- `app/ui/`

## Fichiers requis pour le workflow Colab / entrainement

Dataset final d'entrainement :

- `data/final/traffic_congestion_model_dataset_v2.csv`

Trace du modele exporte depuis Colab :

- `models/best_model_metadata.json`
- `models/best_model.joblib`
- `scripts/test_best_model.py`
- `scripts/test_edge_predictor_integration.py`

Scripts de reconstruction utiles :

- `scripts/data_preparation/01_fuse_sumo_scenarios.py`
- `scripts/data_preparation/02_enrich_context_features.py`
- `scripts/data_preparation/03_build_composite_target.py`
- `scripts/data_preparation/04_add_lag_features.py`
- `scripts/data_preparation/05_prepare_model_dataset.py`
- `scripts/modeling/train_tabular_models_phase3.py`
- `scripts/modeling/train_sequence_models_phase3.py`
- `scripts/modeling/prepare_lstm_sequences.py`

Ces scripts restent actifs comme preuve de workflow. Les donnees brutes lourdes
peuvent etre archivees localement, car la presentation s'appuie sur les datasets
processed/final et la documentation.

## Fichiers utiles pour documentation ou presentation

- `README.md`
- `data/data_dictionary.md`
- `data/README.md`
- `docs/`
- `docs/figures/`
- `docs/metrics/`
- `docs/soutenance_summary.md`
- `docs/jury_questions.md`
- `docs/data_workflow_trace.md`

Les anciennes metriques Phase 3 restent utiles dans `docs/metrics/` pour montrer
la comparaison historique RF / GB / LSTM / BiLSTM, meme si les anciens modeles
sont archives.

## Fichiers inutiles ou dupliques pour l'application courante

Anciens modeles non charges par l'application :

- `models/best_random_forest_v2.pkl`
- `models/random_forest_v2_phase3.pkl`
- `models/gradient_boosting_v2_phase3.pkl`
- `models/lstm_v1.pt`
- `models/lstm_v1_scaler.pkl`
- `models/lstm_v1_phase3.pt`
- `models/lstm_v1_phase3_scaler.pkl`
- `models/bilstm_attention_phase3.pt`
- `models/bilstm_attention_phase3_scaler.pkl`

Donnees intermediaires ou exploratoires :

- `data/processed/dataset_traffic_phase2.csv` : trace utile mais trop volumineuse
  pour rester active localement.
- `data/processed/dataset_traffic_phase2_enriched.csv`
- `data/processed/dataset_traffic_phase2_v2.csv`
- `data/processed/lstm_sequences_v1.npz`
- `data/processed/edge_traffic_light_features.csv`

Donnees SUMO brutes lourdes :

- `data/raw/sumo_runs/*`, sauf
  `data/raw/sumo_runs/2026-04-25-09-15-50/osm.net.xml.gz`.

## Fichiers a archiver au lieu de supprimer

Destination modeles :

```text
archive/old_models/
```

Destination donnees :

```text
archive/old_data/
```

Les fichiers archives ne sont pas supprimes. Ils peuvent etre recuperes si une
reconstruction complete locale est necessaire.

## Fichiers a garder locaux mais a ne pas uploader sur Google Drive

- `data/processed/dataset_traffic_phase2_v3_lag_clean.csv`
- `data/final/traffic_congestion_model_dataset_v2.csv`
- `archive/`
- anciens modeles archives
- anciennes donnees raw/intermediaires archivees
- environnements locaux : `.venv/`, `venv/`
- caches Python : `__pycache__/`

Pour Google Drive / Colab, il suffit de garder le dataset final d'entrainement,
le notebook/script Colab le cas echeant, `best_model.joblib` et
`best_model_metadata.json`.

## Decision finale

Garder actifs :

- fichiers necessaires a Streamlit ;
- dataset final d'entrainement ;
- documentation ;
- scripts de test du nouveau modele ;
- un seul fichier reseau SUMO pour les geometries.

Archiver :

- anciens modeles ;
- anciens datasets intermediaires lourds ;
- sequences LSTM ;
- sorties raw SUMO lourdes, en conservant seulement le reseau SUMO necessaire a
  l'application.

## Etat apres nettoyage local

Deplacements effectues :

- anciens modeles deplaces dans `archive/old_models/` ;
- `data/processed/dataset_traffic_phase2.csv` deplace dans `archive/old_data/` ;
- `data/processed/dataset_traffic_phase2_enriched.csv` deplace dans `archive/old_data/` ;
- `data/processed/lstm_sequences_v1.npz` deplace dans `archive/old_data/` ;
- `data/processed/edge_traffic_light_features.csv` deplace dans `archive/old_data/` ;
- `data/raw/sumo_runs/` deplace dans `archive/old_data/raw_sumo_runs/` ;
- `data/raw/sumo_runs/2026-04-25-09-15-50/osm.net.xml.gz` restaure dans
  l'emplacement actif pour ne pas casser la carte Streamlit.

Fichier restant a archiver plus tard :

- `data/processed/dataset_traffic_phase2_v2.csv`

Ce fichier a ete confirme comme non requis par l'application courante, mais le
deplacement a ete bloque par Windows avec le message "utilise par un autre
processus". Il doit etre deplace vers `archive/old_data/` apres fermeture du
processus qui le verrouille.
