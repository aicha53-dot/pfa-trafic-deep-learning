# Prediction et gestion intelligente du trafic routier

Projet PFA autour de la prediction de congestion routiere, de la gestion du trafic
et de la recommandation d'itineraire dans le perimetre Rabat-Agdal.

## Etat final

Les six phases du projet sont validees :

1. base SUMO multi-heures et pipeline anti-fuite ;
2. enrichissement meteo, temporel et calendrier ;
3. comparaison RF, GB, LSTM et BiLSTM + Attention ;
4. indicateurs de gestion trafic : `near_traffic_light`, ISI, fiabilite, Plan A/B ;
5. application Streamlit avec recommandation, contexte et dashboard superviseur ;
6. documentation finale et preparation soutenance.

## Structure

```text
app/                         # Interface Streamlit et moteur applicatif
data/
  raw/sumo_runs/             # Runs SUMO bruts
  processed/                 # Datasets intermediaires, sequences LSTM, sorties Phase 4
  final/                     # Dataset principal tabulaire
docs/                        # Documentation finale, metriques, figures et soutenance
models/                      # Modeles entraines
scripts/
  data_preparation/          # Pipeline donnees
  modeling/                  # Entrainement et preparation modeles
  traffic_management/        # Indicateurs de gestion trafic
tests/                       # Tests applicatifs
```

## Donnees principales

Dataset modele :

```text
data/final/traffic_congestion_model_dataset_v2.csv
```

Dataset edge-level pour l'application :

```text
data/processed/dataset_traffic_phase2_v3_lag_clean.csv
```

Sequences temporelles :

```text
data/processed/lstm_sequences_v1.npz
```

Le dataset final contient les heures validees :

```text
07:00, 08:00, 12:00, 17:00, 18:00, 22:00
```

et les conditions meteo simulees :

```text
clear, rain, fog
```

## Modeles Phase 3

| Modele | Accuracy | F1 macro | Artefact |
|---|---:|---:|---|
| Random Forest v2 | 0.9159 | 0.9159 | `models/random_forest_v2_phase3.pkl` |
| Gradient Boosting v2 | 0.9346 | 0.9345 | `models/gradient_boosting_v2_phase3.pkl` |
| LSTM v1 | 0.8137 | 0.8103 | `models/lstm_v1_phase3.pt` |
| BiLSTM + Attention | 0.7986 | 0.7991 | `models/bilstm_attention_phase3.pt` |

Le Gradient Boosting obtient le meilleur score sur l'echantillon Phase 3.
Random Forest reste une baseline robuste et interpretable. Les modeles
sequentiels justifient la piste Deep Learning temporelle, mais restent
exploratoires pour cette version.

## Gestion du trafic Phase 4

Sorties principales :

```text
data/processed/edge_traffic_light_features.csv
data/processed/edge_traffic_management_metrics.csv
data/processed/intersection_stress_index.csv
data/processed/top_critical_traffic_segments.csv
data/processed/traffic_light_plan_ab_comparison.csv
```

Indicateurs :

- `near_traffic_light` : edge proche ou connecte a un feu SUMO ;
- `intersection_stress_index` : stress base sur attente, perte de temps et densite ;
- `reliability_score` : stabilite du temps de parcours ;
- comparaison Plan A / Plan B des feux sur un run representatif.

## Application Streamlit

Lancer l'application :

```bash
streamlit run app/streamlit_app.py
```

L'interface contient :

- une vue generale ;
- une page de recommandation d'itineraire ;
- un dashboard superviseur ;
- une carte Folium ;
- l'affichage du contexte utilise : heure, meteo, jour ferie, weekend, heure de pointe ;
- la fiabilite, l'ISI et les segments critiques.

## Pipeline utile

Relancer la preparation des donnees :

```bash
python scripts/data_preparation/01_fuse_sumo_scenarios.py
python scripts/data_preparation/02_enrich_context_features.py
python scripts/data_preparation/03_build_composite_target.py
python scripts/data_preparation/04_add_lag_features.py
python scripts/data_preparation/05_prepare_model_dataset.py
python scripts/modeling/prepare_lstm_sequences.py
```

Relancer les modeles Phase 3 :

```bash
python scripts/modeling/train_tabular_models_phase3.py
python scripts/modeling/train_sequence_models_phase3.py
```

Relancer les indicateurs Phase 4 :

```bash
python scripts/traffic_management/build_phase4_traffic_management_features.py
python scripts/traffic_management/compare_tls_plan_ab.py
```

Tests applicatifs :

```bash
python -m unittest tests.test_route_recommender
```

## Documentation finale

Lire dans cet ordre :

1. `docs/final_project_summary.md`
2. `docs/final_architecture.md`
3. `docs/benchmark_models.md`
4. `docs/phase4_traffic_management.md`
5. `docs/phase5_application.md`
6. `docs/soutenance_summary.md`
7. `docs/jury_questions.md`

## Statut soutenance

Le projet est pret pour une demonstration PFA : la chaine simulation, donnees,
modeles, gestion trafic, recommandation et interface est complete et documentee.
