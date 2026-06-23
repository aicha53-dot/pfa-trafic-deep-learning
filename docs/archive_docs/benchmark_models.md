# Benchmark modeles - Phase 3

Date : 2026-06-16

## Donnees

Les modeles sont compares apres validation de la Phase 2, sur les donnees enrichies avec meteo simulee, features temporelles et calendrier Maroc.

- Dataset tabulaire : `data/final/traffic_congestion_model_dataset_v2.csv`
- Dataset sequence source : `data/processed/dataset_traffic_phase2_v3_lag_clean.csv`
- Sequences reference : `data/processed/lstm_sequences_v1.npz`
- Cible : `congestion_level_v2`

Les donnees completes contiennent environ 59,9 millions de lignes. Pour rester executable sur la machine locale, les entrainements Phase 3 utilisent des echantillons stratifies reproductibles :

- modeles tabulaires : environ 100 000 lignes par classe ;
- modeles sequentiels : environ 30 000 sequences par classe ;
- `random_state = 42`.

## Resultats

| Modele | Accuracy | F1 macro | F1 classe 0 | F1 classe 1 | F1 classe 2 | Echantillon | Artefact |
|---|---:|---:|---:|---:|---:|---:|---|
| Random Forest v2 | 0.9159 | 0.9159 | 0.9600 | 0.8750 | 0.9126 | 299995 | `models\random_forest_v2_phase3.pkl` |
| Gradient Boosting v2 | 0.9346 | 0.9345 | 0.9684 | 0.9059 | 0.9291 | 299995 | `models\gradient_boosting_v2_phase3.pkl` |
| LSTM v1 | 0.8137 | 0.8103 | 0.8524 | 0.7520 | 0.8266 | 89947 | `models\lstm_v1_phase3.pt` |
| BiLSTM + Attention | 0.7986 | 0.7991 | 0.8082 | 0.7582 | 0.8310 | 89947 | `models\bilstm_attention_phase3.pt` |

## Lecture des resultats

Le meilleur modele en accuracy est **Gradient Boosting v2** avec `0.9346`.
Le meilleur modele en F1 macro est **Gradient Boosting v2** avec `0.9345`.

Random Forest et Gradient Boosting restent les plus pertinents pour une utilisation operationnelle tabulaire : ils sont rapides en inference, interpretables via les importances de variables et faciles a integrer.

Le LSTM et le BiLSTM + Attention sont pertinents pour justifier la piste Deep Learning temporelle : ils utilisent des fenetres ordonnees par `scenario_type + edge_id`, apprennent des transitions temporelles et produisent des courbes d apprentissage. Dans cette execution, ils ne depassent pas les modeles tabulaires, ce qui confirme que le modele operationnel doit rester tabulaire a ce stade.

## Figures et metriques

- RF : `docs/metrics/random_forest_v2_phase3_metrics.json`, `docs/figures/random_forest_v2_phase3_confusion_matrix.png`, `docs/figures/random_forest_v2_phase3_feature_importances.png`
- GB : `docs/metrics/gradient_boosting_v2_phase3_metrics.json`, `docs/figures/gradient_boosting_v2_phase3_confusion_matrix.png`, `docs/figures/gradient_boosting_v2_phase3_feature_importances.png`
- LSTM : `docs/metrics/lstm_v1_phase3_metrics.json`, `docs/figures/lstm_v1_phase3_loss.png`, `docs/figures/lstm_v1_phase3_accuracy.png`
- BiLSTM + Attention : `docs/metrics/bilstm_attention_phase3_metrics.json`, `docs/figures/bilstm_attention_phase3_loss.png`, `docs/figures/bilstm_attention_phase3_accuracy.png`

## Conclusion Phase 3

La Phase 3 valide la comparaison entre modeles tabulaires et modeles sequentiels sur le dataset enrichi. Le Gradient Boosting obtient le meilleur score sur cet echantillon Phase 3, tandis que Random Forest reste une baseline robuste et interpretable. Les modeles LSTM/BiLSTM montrent une progression nette mais restent exploratoires pour le projet actuel.
