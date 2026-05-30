# Modeles du projet

Ce dossier contient uniquement les artefacts modeles actifs du projet. Les
anciens modeles et les modeles non retenus ont ete sortis de la version active
et conserves dans une sauvegarde locale externe.

## Structure actuelle

```text
models/
  best_random_forest_v2.pkl   # modele principal operationnel
  lstm_v1.pt                  # prototype Deep Learning temporel
  lstm_v1_scaler.pkl          # normalisation associee au LSTM
```

## Modele principal actif

### `best_random_forest_v2.pkl`

Type : `RandomForestClassifier` scikit-learn.

Role :

- modele principal du projet ;
- modele utilise par l'application Streamlit ;
- baseline operationnelle actuelle ;
- prediction du niveau de congestion `congestion_level_v2`.

Script d'entrainement :

```text
scripts/modeling/train_best_model.py
```

Dataset utilise :

```text
data/final/traffic_congestion_model_dataset_v2.csv
```

Sortie predite :

```text
congestion_level_v2
```

Classes :

```text
0 = congestion faible
1 = congestion moyenne
2 = congestion forte
```

Resultat principal documente :

```text
accuracy ~= 0.7622
```

Features utilisees :

```text
interval_begin
interval_end
traveltime
density
occupancy
waitingTime
timeLoss
speed
speedRelative
entered
left
flow
hour_of_day
minute_of_hour
is_peak_hour
speed_lag1
speed_lag2
density_lag1
density_lag2
waitingTime_lag1
waitingTime_lag2
occupancy_lag1
occupancy_lag2
timeLoss_lag1
timeLoss_lag2
```

Utilisation dans l'application :

```text
app/domain/route_recommender.py
app/data_access/edge_predictor.py
```

Flux simplifie :

```text
edge_id
-> features agregees depuis data/processed/dataset_traffic_phase2_v3_lag_clean.csv
-> Random Forest v2
-> classe de congestion 0/1/2
-> score de route
```

## Modele Deep Learning exploratoire

### `lstm_v1.pt`

Type : checkpoint PyTorch LSTM.

Role :

- prototype Deep Learning temporel ;
- preuve que le projet explore une approche sequentielle ;
- prediction de `congestion_level_v2` a partir de sequences temporelles.

Script d'entrainement :

```text
scripts/modeling/train_lstm_v1.py
```

Dataset utilise :

```text
data/processed/lstm_sequences_v1.npz
```

Configuration principale :

```text
window_size = 5
input_size = 13
hidden_size = 32
num_classes = 3
dropout = 0.2
```

Features utilisees :

```text
traveltime
density
occupancy
waitingTime
timeLoss
speed
speedRelative
entered
left
flow
hour_of_day
minute_of_hour
is_peak_hour
```

Resultat principal documente :

```text
accuracy ~= 0.6941
```

Interpretation :

Le LSTM v1 ne bat pas Random Forest v2. Il doit etre presente comme un prototype
Deep Learning exploratoire, pas comme le modele operationnel principal.

## Scaler associe au LSTM

### `lstm_v1_scaler.pkl`

Type : `StandardScaler` scikit-learn.

Role :

- normaliser les 13 features du LSTM ;
- appliquer au validation/test la normalisation apprise sur le train ;
- accompagner `lstm_v1.pt` si le prototype LSTM est recharge plus tard.

Ce fichier est petit mais important pour la reproductibilite du LSTM.

## Resultats et metriques

Les fichiers de resultats ne sont pas stockes dans `models/`, mais dans `docs/`.

| Fichier | Role |
|---|---|
| `docs/model_comparison_v2.md` | comparaison Random Forest v2 / Gradient Boosting v2 |
| `docs/lstm_results_v1.md` | resultats et interpretation du LSTM v1 |
| `docs/lstm_v1_metrics.json` | metriques detaillees du LSTM |
| `docs/lstm_v1_history.json` | historique entrainement/validation du LSTM |
| `docs/figures/lstm_v1_loss.png` | courbe de loss LSTM |
| `docs/figures/lstm_v1_accuracy.png` | courbe d'accuracy LSTM |

## Fichiers essentiels

- `best_random_forest_v2.pkl` : modele principal, utilise par l'application.
- `lstm_v1.pt` : prototype Deep Learning temporel.
- `lstm_v1_scaler.pkl` : scaler necessaire pour recharger correctement le LSTM.

## Fichiers secondaires

Dans ce dossier, aucun fichier n'est vraiment inutile. Le LSTM et son scaler sont
secondaires par rapport au Random Forest v2, mais ils restent utiles pour la
partie Deep Learning du PFA.

## Fichiers historiques deja archives ailleurs

Les anciens modeles sont conserves dans une sauvegarde locale externe non
versionnee.

Ils incluent notamment :

- `gradient_boosting_v2.pkl` : modele comparatif non retenu ;
- `traffic_model_random_forest.pkl` : ancienne Random Forest ;
- `traffic_model_random_forest_clean.pkl` : ancienne version corrigee ;
- `traffic_model_random_forest_traffic_only.pkl` : ancienne version traffic-only.

Ces fichiers ne sont pas utilises par l'application actuelle.

## Message simple pour le jury

Le modele operationnel du projet est Random Forest v2, car il donne la meilleure
performance actuelle et il est integre dans l'application. Le LSTM v1 montre une
demarche Deep Learning temporelle, mais il reste exploratoire car sa performance
est inferieure a la Random Forest.
