# Comparaison de modeles v2

Date : 2026-05-07

## Dataset utilise

Dataset principal :

```text
data/final/traffic_congestion_model_dataset_v2.csv
```

Nombre de lignes : `764400`

Nombre de variables explicatives : `25`

## Cible utilisee

La cible est :

```text
congestion_level_v2
```

Elle correspond a une cible composite en 3 classes construite a partir de variables trafic :

- `speed`
- `density`
- `waitingTime`
- `occupancy`
- `timeLoss`

Les classes sont equilibrees par quantiles :

- classe `0` : congestion faible
- classe `1` : congestion moyenne
- classe `2` : congestion forte

## Random Forest v2

Script :

```text
scripts/modeling/train_best_model.py
```

Modele sauvegarde :

```text
models/best_random_forest_v2.pkl
```

Performance mesuree avec `test_size=0.2`, `random_state=42` et `stratify=y` :

- accuracy : `0.7622121925693355`
- macro avg precision : `0.80`
- macro avg recall : `0.76`
- macro avg f1-score : `0.76`
- weighted avg f1-score : `0.76`

Matrice de confusion :

```text
[[45786  4557   617]
 [ 4408 44867  1685]
 [ 3221 21865 25874]]
```

Variables les plus importantes :

- `speedRelative`
- `speed`
- `interval_end`
- `interval_begin`
- `traveltime`
- `density`
- `occupancy`
- `flow`

## Gradient Boosting v2

Script :

```text
scripts/modeling/train_gradient_boosting_v2.py
```

Modele sauvegarde :

```text
Sauvegarde locale externe non versionnee.
```

Performance mesuree avec `test_size=0.2`, `random_state=42` et `stratify=y` :

- accuracy : `0.7618066457352172`
- macro avg precision : `0.80`
- macro avg recall : `0.76`
- macro avg f1-score : `0.75`
- weighted avg f1-score : `0.75`

Matrice de confusion :

```text
[[46273  4208   479]
 [ 4778 44069  2113]
 [ 3744 21093 26123]]
```

Variables les plus importantes :

- `speedRelative`
- `interval_end`
- `speed`
- `occupancy`
- `timeLoss`
- `interval_begin`
- `density`
- `timeLoss_lag2`

## Analyse comparative

Les deux modeles ont des performances tres proches. Le Gradient Boosting obtient une accuracy de `0.7618`, legerement inferieure a la Random Forest v2 qui obtient `0.7622`.

Le Gradient Boosting reconnait un peu mieux la classe `0` en recall (`0.91` contre `0.90`) et garde une performance comparable sur la classe `2`, mais son f1-score macro est legerement plus faible (`0.75` contre `0.76`). La classe `1` reste la classe la plus difficile pour les deux modeles, ce qui est logique car elle represente une zone intermediaire entre trafic faible et trafic fort.

Sur ce test, la Random Forest v2 reste legerement plus stable et plus interessante comme baseline principale. Elle est aussi plus rapide a entrainer dans ce projet grace au parallelisme `n_jobs=-1`, alors que le Gradient Boosting est plus couteux en temps d'entrainement.

## Recommandation

Recommandation actuelle :

```text
Conserver Random Forest v2 comme baseline principale.
```

Le Gradient Boosting v2 doit etre conserve comme modele de comparaison, mais il ne remplace pas la baseline actuelle.

Prochaine etape recommandee : tester XGBoost ou LightGBM, car ces variantes de boosting sont souvent plus performantes et plus rapides que `GradientBoostingClassifier` sur des datasets tabulaires de cette taille. Le passage a LSTM/GRU pourra venir ensuite si l'objectif devient explicitement temporel/sequentiel avec des sequences par segment routier.
