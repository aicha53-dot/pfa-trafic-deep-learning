# Data Workflow Trace

## 1. Donnees brutes SUMO

Les donnees brutes ont ete generees avec SUMO a partir du reseau Rabat-Agdal.
Les runs ont ete produits separement par scenario et par heure :

- scenarios : `faible`, `moyen`, `fort` ;
- heures : `07:00`, `08:00`, `12:00`, `17:00`, `18:00`, `22:00` ;
- sorties principales : fichiers `edgeData` par segment SUMO.

Ces fichiers bruts sont volumineux. Ils sont conserves en archive locale pour ne
pas alourdir l'architecture active du projet.

## 2. Preprocessing

Les scripts de `scripts/data_preparation/` transforment les sorties SUMO en
datasets exploitables :

```text
01_fuse_sumo_scenarios.py
02_enrich_context_features.py
03_build_composite_target.py
04_add_lag_features.py
05_prepare_model_dataset.py
```

Le pipeline effectue :

- fusion des runs SUMO ;
- enrichissement temporel, meteo et calendrier ;
- construction de la cible `congestion_level_v2` ;
- ajout de variables de lag ;
- preparation du dataset final sans fuite d'information.

## 3. Dataset final

Le dataset final utilise pour l'entrainement est :

```text
data/final/traffic_congestion_model_dataset_v2.csv
```

Le dataset edge-level utilise par l'application est :

```text
data/processed/dataset_traffic_phase2_v3_lag_clean.csv
```

## 4. Entrainement Google Colab

Le dernier modele a ete entraine dans Google Colab, puis exporte dans :

```text
models/best_model.joblib
models/best_model_metadata.json
```

Le fichier metadata contient :

- nom du modele actif ;
- fichier modele ;
- metriques ;
- liste exacte des features ;
- cible ;
- nombre de lignes d'entrainement.

## 5. Application VS Code / Streamlit

L'application locale Streamlit utilise le modele exporte depuis Colab et les
datasets processed/final conserves localement.

Commande :

```bash
streamlit run app/streamlit_app.py
```

Le flux actif est donc :

```text
SUMO archive -> processed datasets -> Colab best model -> Streamlit app
```
