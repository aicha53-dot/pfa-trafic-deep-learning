# Preparation des sequences LSTM/GRU v1

Date : 2026-05-07

## Objectif

Cette etape prepare les donnees pour un futur modele Deep Learning temporel de type LSTM ou GRU.

Un modele LSTM/GRU ne travaille pas comme un modele tabulaire classique. Au lieu de recevoir une seule ligne independante, il recoit une sequence ordonnee de plusieurs pas de temps. Cela permet au modele d'apprendre l'evolution du trafic avant de predire l'etat suivant.

## Dataset de reference

Dataset tabulaire principal du projet :

```text
data/final/traffic_congestion_model_dataset_v2.csv
```

Ce dataset reste la reference pour la modelisation tabulaire. Cependant, il ne contient plus les colonnes `edge_id` et `scenario_type`, qui sont indispensables pour construire des sequences temporelles propres sans melanger les segments routiers.

Pour la construction des sequences, le script utilise donc le dataset intermediaire propre de meme lignee :

```text
data/processed/dataset_traffic_phase2_v3_lag_clean.csv
```

Ce fichier conserve :

- `edge_id`
- `scenario_type`
- `interval_begin`
- `congestion_level_v2`

## Script

Script de preparation :

```text
scripts/modeling/prepare_lstm_sequences.py
```

## Fichier genere

Les sequences sont sauvegardees au format `.npz` :

```text
data/processed/lstm_sequences_v1.npz
```

Le fichier contient :

- `X_seq`
- `y_seq`
- `feature_names`
- `target_name`
- `group_cols`
- `time_col`
- `window_size`
- `sequence_source_file`
- `final_tabular_dataset`

## Variables utilisees

Les variables utilisees comme entrees du modele sequentiel sont :

- `traveltime`
- `density`
- `occupancy`
- `waitingTime`
- `timeLoss`
- `speed`
- `speedRelative`
- `entered`
- `left`
- `flow`
- `hour_of_day`
- `minute_of_hour`
- `is_peak_hour`

Les colonnes de lag pre-calculees ne sont pas utilisees dans `X_seq`, car le LSTM/GRU recoit deja une fenetre temporelle explicite. Les inclure en plus risquerait de rendre l'entree redondante.

## Fenetre temporelle

Fenetre choisie :

```text
window_size = 5
```

Chaque sequence contient donc les 5 pas de temps precedents.

La cible associee est :

```text
congestion_level_v2
```

Elle est predite a l'instant suivant, c'est-a-dire juste apres la fenetre de 5 observations.

## Methode de construction

Les donnees sont triees par :

```text
scenario_type, edge_id, interval_begin
```

Les sequences sont construites separement pour chaque couple :

```text
scenario_type + edge_id
```

Cela evite :

- de melanger deux segments routiers differents ;
- de melanger deux scenarios SUMO differents ;
- de creer une continuite temporelle artificielle entre deux simulations ;
- d'utiliser des informations futures dans les entrees.

## Resultats

Nombre total de sequences generees :

```text
720300
```

Shape finale de `X_seq` :

```text
(720300, 5, 13)
```

Shape finale de `y_seq` :

```text
(720300,)
```

Repartition des classes :

```text
0    226505
1    239718
2    254077
```

Aucun groupe n'a ete ignore pour longueur insuffisante.

## Precautions methodologiques

- Les observations sont triees chronologiquement avec `interval_begin`.
- Les sequences sont construites par `edge_id` et par `scenario_type`.
- La cible est l'instant suivant, pas une valeur deja incluse dans la fenetre d'entree.
- Les colonnes de lag pre-calculees ne sont pas reutilisees.
- Les valeurs manquantes des variables d'entree sont remplacees par `0`, comme dans la preparation tabulaire actuelle.
- Les features ne sont pas encore normalisees dans ce fichier afin d'eviter de figer une normalisation avant la separation train/validation/test du futur modele Deep Learning.

## Recommandation

La preparation est suffisante pour entrainer un premier LSTM/GRU prototype.

Avant l'entrainement final, il faudra ajouter dans le script de training :

- une separation train/validation/test propre ;
- une normalisation des features calculee uniquement sur l'ensemble d'entrainement ;
- une sauvegarde du scaler ;
- une evaluation comparable a la baseline Random Forest v2.
