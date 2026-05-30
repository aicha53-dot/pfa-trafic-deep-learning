# Scripts du projet

Ce dossier contient les scripts reproductibles du projet : preparation des
donnees, entrainement des modeles et demonstrations applicatives en console.

## Structure

```text
scripts/
  data_preparation/   # pipeline de construction des datasets
  modeling/           # entrainement et preparation des modeles
  app/                # scripts de demonstration applicative
```

Les anciens scripts ne sont pas dans ce dossier. Ils ont ete sortis de la
version active et conserves dans une sauvegarde locale externe non versionnee.

## Ordre exact du pipeline principal

Le pipeline de donnees principal s'execute dans cet ordre :

```bash
python scripts/data_preparation/01_fuse_sumo_scenarios.py
python scripts/data_preparation/02_enrich_context_features.py
python scripts/data_preparation/03_build_composite_target.py
python scripts/data_preparation/04_add_lag_features.py
python scripts/data_preparation/05_prepare_model_dataset.py
```

Ensuite, le modele principal peut etre entraine avec :

```bash
python scripts/modeling/train_best_model.py
```

La partie LSTM s'execute en deux etapes :

```bash
python scripts/modeling/prepare_lstm_sequences.py
python scripts/modeling/train_lstm_v1.py
```

## `data_preparation/`

Ce dossier construit les datasets a partir des sorties SUMO.

| Script | Entree principale | Sortie principale | Role |
|---|---|---|---|
| `01_fuse_sumo_scenarios.py` | `data/raw/sumo_runs/*/edgeData_*.csv` | `data/processed/dataset_traffic_phase2.csv` | Fusionne les scenarios faible, moyen, fort |
| `02_enrich_context_features.py` | `dataset_traffic_phase2.csv` | `dataset_traffic_phase2_enriched.csv` | Ajoute heure, minute, type de jour, contexte |
| `03_build_composite_target.py` | `dataset_traffic_phase2_enriched.csv` | `dataset_traffic_phase2_v2.csv` | Construit `congestion_score` et `congestion_level_v2` |
| `04_add_lag_features.py` | `dataset_traffic_phase2_v2.csv` | `dataset_traffic_phase2_v3_lag_clean.csv` | Ajoute les variables temporelles de lag |
| `05_prepare_model_dataset.py` | `dataset_traffic_phase2_v3_lag_clean.csv` | `data/final/traffic_congestion_model_dataset_v2.csv` | Produit le dataset final modele |

Scripts essentiels :

- `01_fuse_sumo_scenarios.py`
- `02_enrich_context_features.py`
- `03_build_composite_target.py`
- `04_add_lag_features.py`
- `05_prepare_model_dataset.py`

Ce sont les scripts a maitriser pour expliquer comment les donnees SUMO deviennent
un dataset exploitable par le modele.

## `modeling/`

Ce dossier contient les scripts d'entrainement et de preparation des modeles.

| Script | Entree principale | Sortie principale | Role |
|---|---|---|---|
| `train_best_model.py` | `data/final/traffic_congestion_model_dataset_v2.csv` | `models/best_random_forest_v2.pkl` | Entraine le modele principal Random Forest v2 |
| `train_gradient_boosting_v2.py` | `data/final/traffic_congestion_model_dataset_v2.csv` | `models/gradient_boosting_v2.pkl` | Entraine un modele comparatif non retenu |
| `prepare_lstm_sequences.py` | `data/processed/dataset_traffic_phase2_v3_lag_clean.csv` | `data/processed/lstm_sequences_v1.npz` | Prepare les sequences temporelles LSTM |
| `train_lstm_v1.py` | `data/processed/lstm_sequences_v1.npz` | `models/lstm_v1.pt`, `models/lstm_v1_scaler.pkl` | Entraine le prototype LSTM v1 |

Le script le plus important de ce dossier est :

```text
train_best_model.py
```

Il produit le modele operationnel actuel utilise par l'application.

## `app/`

Ce dossier contient les scripts de demonstration applicative en console.

| Script | Role |
|---|---|
| `demo_route_recommendation.py` | Teste le moteur de recommandation sans Streamlit, avec routes de demonstration |

Commande :

```bash
python scripts/app/demo_route_recommendation.py
```

Ce script est utile pour le debug et la demonstration technique du scoring, mais
il n'est pas le point d'entree principal de l'application. Le point d'entree web
reste :

```bash
streamlit run app/streamlit_app.py
```

## Scripts coeur du projet

Les scripts coeur sont ceux qui permettent de reconstruire les donnees et le
modele principal :

```text
scripts/data_preparation/01_fuse_sumo_scenarios.py
scripts/data_preparation/02_enrich_context_features.py
scripts/data_preparation/03_build_composite_target.py
scripts/data_preparation/04_add_lag_features.py
scripts/data_preparation/05_prepare_model_dataset.py
scripts/modeling/train_best_model.py
```

## Scripts de comparaison

```text
scripts/modeling/train_gradient_boosting_v2.py
```

Ce script montre qu'un autre modele tabulaire a ete teste. Le Gradient Boosting
v2 reste legerement inferieur a Random Forest v2 et ne remplace pas le modele
principal.

## Scripts Deep Learning

```text
scripts/modeling/prepare_lstm_sequences.py
scripts/modeling/train_lstm_v1.py
```

Ces scripts servent a la partie Deep Learning temporelle. Le LSTM v1 est
exploratoire : il prouve la demarche sequentielle, mais ne bat pas la Random
Forest v2.

## Scripts de demonstration

```text
scripts/app/demo_route_recommendation.py
```

Ce script appelle le moteur `RouteRecommender` avec des routes simples codees en
dur et affiche le classement en JSON.

## Scripts historiques

Les scripts historiques sont conserves dans une sauvegarde locale externe non
versionnee.

Ils incluent notamment :

- `target_phase2.py`
- `prepare_model_data.py`
- `add_lag_features.py`
- `train_model.py`
- `train_model_clean.py`
- `train_model_traffic_only.py`

Ces scripts ne sont plus utilises par la version active du projet. Ils restent
utiles uniquement pour comprendre l'evolution du travail.

## Message simple pour le jury

Les scripts montrent une chaine reproductible :

```text
donnees SUMO
-> fusion des scenarios
-> enrichissement temporel et contextuel
-> cible de congestion
-> lags temporels
-> dataset final
-> entrainement Random Forest v2
-> prototype LSTM
```

Le pipeline principal est donc lisible, ordonne et reproductible.
