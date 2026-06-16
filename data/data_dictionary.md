# Dictionnaire des donnees

Ce dictionnaire decrit les colonnes principales presentes dans les datasets du
projet. Il distingue les colonnes issues de SUMO, les colonnes derivees par le
pipeline, les colonnes de contexte et la cible de prediction.

## Datasets concernes

- `data/raw/sumo_runs/*/edgeData_*.csv`
- `data/processed/dataset_traffic_phase2_v3_lag_clean.csv`
- `data/final/traffic_congestion_model_dataset_v2.csv`
- `data/processed/lstm_sequences_v1.npz`

## Colonnes SUMO brutes

| Colonne | Source | Signification | Usage principal |
|---|---|---|---|
| `interval_begin` | SUMO | Debut de l'intervalle de mesure, en secondes | Feature modele, tri temporel |
| `interval_end` | SUMO | Fin de l'intervalle de mesure, en secondes | Feature modele |
| `edge_id` | SUMO | Identifiant du segment routier SUMO | Cle app, metriques par edge, sequences LSTM |
| `traveltime` | SUMO | Temps de parcours moyen sur le segment, en secondes | Feature modele et LSTM |
| `density` | SUMO | Densite de trafic sur le segment, vehicules/km | Feature modele, scoring, cible |
| `occupancy` | SUMO | Taux d'occupation du segment, en pourcentage | Feature modele, cible |
| `waitingTime` | SUMO | Temps d'attente associe au segment, en secondes | Feature modele, cible |
| `timeLoss` | SUMO | Perte de temps due au trafic, en secondes | Feature modele, scoring, cible |
| `speed` | SUMO | Vitesse moyenne sur le segment, en m/s | Feature modele, scoring, cible |
| `speedRelative` | SUMO | Vitesse relative par rapport a une reference SUMO | Feature modele |
| `entered` | SUMO | Nombre de vehicules entres sur le segment | Feature modele |
| `left` | SUMO | Nombre de vehicules sortis du segment | Feature modele |
| `flow` | SUMO | Debit de trafic, vehicules/heure | Feature modele |

Fragilite Phase 1 : certaines colonnes SUMO sont absentes pour les edges sans
observation sur un intervalle. La politique minimale appliquee est :

- `density`, `occupancy`, `waitingTime`, `timeLoss`, `entered`, `left`, `flow` :
  valeur `0`, interpretee comme absence d'activite mesuree sur l'intervalle ;
- `traveltime` : mediane du meme `edge_id`, puis mediane globale si l'edge n'a
  aucune valeur observee. Un `traveltime=0` serait physiquement fragile.

## Colonnes de contexte

| Colonne | Source | Signification | Usage principal |
|---|---|---|---|
| `scenario_type` | Pipeline | Scenario SUMO : `faible`, `moyen`, `fort` | Filtrage app, construction sequences |
| `hour_of_day` | Derivee de `interval_begin` | Heure de la journee | Feature modele, contexte app |
| `minute_of_hour` | Derivee de `interval_begin` | Minute dans l'heure | Feature modele |
| `is_peak_hour` | Regle pipeline | Indicateur heure de pointe theorique | Feature modele |
| `planned_hour_of_day` | Preparation SUMO Phase 1 | Heure nominale du run SUMO multi-heures | Tracabilite processed uniquement |
| `day_type` | Derivee du scenario | Type de jour simplifie | Contexte informatif |
| `is_weekend` | Derivee du scenario | Indicateur week-end simplifie | Informatif |
| `is_holiday` | Constante actuelle | Indicateur jour ferie, actuellement toujours 0 | Informatif |
| `weather_condition` | Constante actuelle | Condition meteo, actuellement `clear` | Informatif |

Remarque : les colonnes `day_type`, `is_weekend`, `is_holiday` et
`weather_condition` ne sont pas des donnees terrain externes dans la version
actuelle. Elles sont derivees ou constantes.

## Colonnes normalisees et score composite

Ces colonnes existent dans le dataset processed et servent a construire la cible.
Elles ne sont pas utilisees comme features dans le dataset final modele.

| Colonne | Source | Signification |
|---|---|---|
| `speed_norm` | Pipeline | `speed` normalisee |
| `density_norm` | Pipeline | `density` normalisee |
| `waitingTime_norm` | Pipeline | `waitingTime` normalisee |
| `occupancy_norm` | Pipeline | `occupancy` normalisee |
| `timeLoss_norm` | Pipeline | `timeLoss` normalisee |
| `congestion_score` | Pipeline | Score composite continu de congestion |

Formule actuelle du score composite :

```text
congestion_score =
    0.35 * (1 - speed_norm)
  + 0.25 * density_norm
  + 0.20 * waitingTime_norm
  + 0.10 * occupancy_norm
  + 0.10 * timeLoss_norm
```

## Cible de prediction

| Colonne | Source | Signification | Usage |
|---|---|---|---|
| `congestion_level_v2` | Pipeline | Classe de congestion en 3 niveaux : 0, 1, 2 | Cible Random Forest, Gradient Boosting, LSTM |

Les classes sont construites a partir de `congestion_score` par quantiles :

- `0` : congestion faible
- `1` : congestion moyenne
- `2` : congestion forte

Cette cible est une cible construite a partir des indicateurs SUMO. Elle doit
etre presentee comme une approximation methodologique, pas comme un label terrain
observe.

## Colonnes de lag

Les colonnes de lag ajoutent une memoire temporelle pour les modeles tabulaires.
Elles sont calculees par groupe `scenario_type + edge_id`, afin de ne pas
melanger plusieurs segments ou plusieurs scenarios.

| Colonne | Signification |
|---|---|
| `speed_lag1`, `speed_lag2` | Vitesse aux pas precedents |
| `density_lag1`, `density_lag2` | Densite aux pas precedents |
| `waitingTime_lag1`, `waitingTime_lag2` | Temps d'attente aux pas precedents |
| `occupancy_lag1`, `occupancy_lag2` | Occupation aux pas precedents |
| `timeLoss_lag1`, `timeLoss_lag2` | Perte de temps aux pas precedents |

## Features du dataset final modele

Le dataset `data/final/traffic_congestion_model_dataset_v2.csv` contient :

- 25 features numeriques ;
- la cible `congestion_level_v2` ;
- aucune colonne `edge_id` ;
- aucune colonne categorielle brute.

Les features sont :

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

## Donnees LSTM

Le fichier `data/processed/lstm_sequences_v1.npz` contient :

| Cle | Signification |
|---|---|
| `X_seq` | Sequences d'entree du LSTM |
| `y_seq` | Cibles associees |
| `feature_names` | Variables utilisees dans les sequences |
| `target_name` | Nom de la cible |
| `group_cols` | Colonnes utilisees pour construire les sequences |
| `time_col` | Colonne temporelle |
| `window_size` | Taille de fenetre temporelle |

Configuration actuelle :

```text
X_seq : (720300, 5, 13)
y_seq : (720300,)
window_size : 5
target : congestion_level_v2
group_cols : scenario_type, edge_id
```

Les colonnes de lag ne sont pas incluses dans `X_seq`, car le LSTM recoit deja
une fenetre temporelle explicite.

## Variables absentes dans la version actuelle

Les variables suivantes ne sont pas presentes dans les datasets actifs :

- `has_traffic_light`
- donnees meteo reelles
- donnees calendrier reelles
- donnees IoT/capteurs reels

Elles pourront etre ajoutees plus tard uniquement si une source fiable est
disponible et reliee aux segments `edge_id`.
