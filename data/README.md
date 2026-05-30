# Donnees du projet

Ce dossier contient les donnees actives du projet PFA : sorties SUMO brutes,
datasets transformes, dataset final pour les modeles tabulaires et sequences
LSTM.

## Structure

```text
data/
  raw/          # sorties SUMO et reseaux bruts
  processed/    # datasets transformes encore riches
  final/        # dataset final pret pour les modeles tabulaires
```

## Roles des sous-dossiers

### `raw/`

`raw/` contient les simulations SUMO d'origine. Les fichiers les plus importants
sont les `edgeData_*.csv`, qui contiennent les mesures de trafic par segment
SUMO, et les `osm.net.xml.gz`, qui contiennent le reseau routier SUMO utilise
par l'application pour construire des geometries de routes.

Correspondance des runs :

| Run SUMO | Scenario | Fichier edgeData principal |
|---|---|---|
| `2026-04-25-09-57-47` | trafic faible | `edgeData_faible.csv` |
| `2026-04-25-09-45-29` | trafic moyen | `edgeData_moyen.csv` |
| `2026-04-25-09-15-50` | trafic fort | `edgeData_fort.csv` |

### `processed/`

`processed/` contient les donnees transformees qui gardent encore les cles et
colonnes utiles a l'application.

Fichiers actifs :

- `dataset_traffic_phase2_v3_lag_clean.csv` : dataset edge-level principal de
  l'application. Il conserve `edge_id`, `scenario_type`, `hour_of_day`, les
  variables trafic, la cible `congestion_level_v2` et les colonnes de lag.
- `lstm_sequences_v1.npz` : sequences temporelles utilisees par le prototype
  LSTM v1.

### `final/`

`final/` contient le dataset tabulaire final utilise pour les modeles classiques.

Fichier actif :

- `traffic_congestion_model_dataset_v2.csv` : dataset final pour Random Forest
  v2 et Gradient Boosting v2. Il contient les 25 features numeriques du modele
  et la cible `congestion_level_v2`.

## Quel fichier sert a quoi ?

| Usage | Fichier |
|---|---|
| Modele principal Random Forest v2 | `data/final/traffic_congestion_model_dataset_v2.csv` |
| Modele Gradient Boosting v2 | `data/final/traffic_congestion_model_dataset_v2.csv` |
| Application Streamlit | `data/processed/dataset_traffic_phase2_v3_lag_clean.csv` |
| Prediction par edge SUMO | `data/processed/dataset_traffic_phase2_v3_lag_clean.csv` |
| Metriques et couleurs par segment | `data/processed/dataset_traffic_phase2_v3_lag_clean.csv` |
| LSTM v1 | `data/processed/lstm_sequences_v1.npz` |
| Source brute du pipeline | `data/raw/sumo_runs/*/edgeData_*.csv` |
| Geometries SUMO de l'application | `data/raw/sumo_runs/*/osm.net.xml.gz` |

## Fichiers essentiels

- `data/final/traffic_congestion_model_dataset_v2.csv`
- `data/processed/dataset_traffic_phase2_v3_lag_clean.csv`
- `data/processed/lstm_sequences_v1.npz`
- `data/raw/sumo_runs/*/edgeData_*.csv`
- `data/raw/sumo_runs/*/osm.net.xml.gz`

## Fichiers secondaires

Ces fichiers sont utiles pour la reproductibilite ou la tracabilite, mais ne
sont pas au coeur du lancement courant de l'application :

- `tripinfos.xml`
- `stats.xml`
- `osm_bbox.osm.xml.gz`
- `osm.poly.xml.gz`
- `osm.polycfg`
- `osm.view.xml`
- `osm.netccfg`
- `osm.sumocfg`
- `output.add.xml`
- `build.bat`
- `run.bat`

## Fichiers a archiver plus tard

Ces fichiers peuvent etre deplaces vers une archive externe si le projet doit
etre allege, apres verification que les CSV et les configurations utiles sont
bien conserves :

- `edgeData_*.xml` : sorties XML lourdes, redondantes avec les CSV pour l'usage
  courant.
- copies de `xml_to_csv.py` dans chaque run : meme logique repetee, a
  centraliser plus tard dans `scripts/sumo/`.
- `bloc` : fichier tres petit dont le role doit etre clarifie avant suppression.

## Notes importantes

- Les heures actuellement disponibles dans les datasets actifs sont `00:00` et
  `01:00`.
- Le dataset final modele ne contient plus `edge_id`. C'est normal : il sert a
  entrainer les modeles tabulaires.
- Le dataset processed conserve `edge_id`. C'est lui qui permet de relier les
  predictions et metriques aux segments SUMO affiches dans l'application.
- Les colonnes contextuelles comme `day_type`, `is_weekend`, `is_holiday` et
  `weather_condition` sont actuellement derivees ou constantes. Elles doivent
  etre expliquees comme des variables de contexte simples, pas comme des donnees
  terrain externes.
