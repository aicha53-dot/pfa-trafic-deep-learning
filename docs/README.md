# Documentation du projet

Ce dossier contient la documentation finale du projet PFA : resume global,
architecture, benchmark des modeles, gestion trafic, application Streamlit,
preparation soutenance et questions jury.

## Lire en premier

1. `final_project_summary.md` : resume final du projet et messages essentiels.
2. `final_architecture.md` : architecture finale, fichiers et flux de donnees.
3. `benchmark_models.md` : comparaison RF, GB, LSTM et BiLSTM + Attention.
4. `phase4_traffic_management.md` : ISI, fiabilite, feux et Plan A/B.
5. `phase5_application.md` : application Streamlit et dashboard superviseur.
6. `soutenance_summary.md` : plan oral, ordre des slides et demo.
7. `jury_questions.md` : questions probables et reponses courtes.

## Documents finaux

| Document | Role |
|---|---|
| `final_project_summary.md` | Synthese finale du projet valide |
| `final_architecture.md` | Architecture finale et pipeline reproductible |
| `benchmark_models.md` | Resultats Phase 3 et justification ML/DL |
| `phase4_traffic_management.md` | Gestion trafic, ISI, fiabilite, Plan A/B |
| `phase5_application.md` | Interface finale et parcours de demonstration |
| `soutenance_summary.md` | Structure de presentation et demo orale |
| `jury_questions.md` | Preparation aux questions du jury |

## Documents techniques utiles

| Document | Role |
|---|---|
| `random_forest_v2_phase3_metrics.json` | Metriques detaillees RF Phase 3 |
| `gradient_boosting_v2_phase3_metrics.json` | Metriques detaillees GB Phase 3 |
| `lstm_v1_phase3_metrics.json` | Metriques detaillees LSTM Phase 3 |
| `bilstm_attention_phase3_metrics.json` | Metriques detaillees BiLSTM + Attention |
| `phase4_traffic_management_summary.json` | Resume machine-readable de la Phase 4 |
| `phase4_tls_plan_b_summary.md` | Resume comparaison Plan A / Plan B |

## Figures principales

Les figures utiles pour les slides sont dans `docs/figures/` :

- matrices de confusion RF et GB ;
- importances de variables RF et GB ;
- courbes loss/accuracy LSTM ;
- courbes loss/accuracy BiLSTM + Attention.

## Documents historiques conserves

Certains documents restent utiles pour la tracabilite :

- `final_project_explanation.md`
- `model_comparison_v2.md`
- `lstm_preparation_v1.md`
- `lstm_results_v1.md`
- `route_recommendation_design.md`
- `final_cleanup_report.md`

Ils ne sont plus le support principal de soutenance, mais ils expliquent
l'evolution du projet.
