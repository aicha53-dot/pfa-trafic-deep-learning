# Prediction et gestion intelligente du trafic routier

Projet PFA de prediction de congestion routiere et d'aide a la gestion intelligente du trafic dans un contexte urbain simule avec SUMO.

**Auteurs :** Aicha El Bekali et Malak Achari

## Objectif

Le projet construit une chaine complete allant de la simulation de trafic a la visualisation dans une application Streamlit :

```text
SUMO -> datasets de trafic -> modeles ML/DL -> indicateurs de gestion -> application Streamlit
```

L'objectif est d'estimer le niveau de congestion, d'analyser les segments critiques et de proposer une aide a la recommandation d'itineraire selon le contexte de circulation.

## Architecture globale

- `SUMO` genere des donnees de trafic sur plusieurs scenarios.
- Les scripts de preparation fusionnent, enrichissent et structurent les donnees.
- Les modeles comparent des approches tabulaires et sequentielles.
- L'application Streamlit expose une interface de demonstration avec carte, recommandation et dashboard superviseur.

## Modeles utilises

Le projet documente et compare plusieurs familles de modeles :

- Random Forest
- Gradient Boosting
- LSTM
- BiLSTM avec attention

Le modele actif de demonstration est reference par :

```text
models/best_model.joblib
models/best_model_metadata.json
```

## Application Streamlit

L'application contient :

- une page de recommandation d'itineraire ;
- une carte Folium integree ;
- un dashboard superviseur ;
- des indicateurs de congestion, fiabilite et stress d'intersection ;
- l'affichage du contexte utilise par la prediction.

## Installation

Créer un environnement Python puis installer les dependances :

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Sur macOS/Linux :

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Lancement

```bash
python -m streamlit run app/streamlit_app.py
```

## Structure des dossiers

```text
app/                 Application Streamlit et logique metier
scripts/             Pipelines de preparation, entrainement et gestion trafic
docs/                Documentation, audits, resultats et notes de soutenance
tests/               Tests unitaires et tests d'integration
models/              Petit modele actif et metadata de demonstration
data/                Documentation et petits fichiers support seulement
```

Les gros fichiers de donnees generes localement ne sont pas versionnes dans GitHub.

## Donnees et reproductibilite

Les dossiers suivants sont exclus du depot car ils peuvent contenir des fichiers tres lourds ou regenerables :

- `data/raw/`
- `data/final/`
- gros fichiers `data/processed/*.csv`, `*.parquet`, `*.npz`
- `archive/`
- checkpoints et modeles lourds

Les scripts dans `scripts/` documentent la reconstruction de la chaine de donnees et d'entrainement lorsque les donnees locales sont disponibles.

## Limites

- Les donnees de trafic sont issues de simulations SUMO.
- La cible de congestion est construite a partir d'indicateurs derives.
- Le modele t+1 est prepare/documente mais n'est pas integre comme modele actif dans l'application.
- Certains tableaux de bord dependent de petits fichiers CSV support generes par le pipeline Phase 4.

## Tests

```bash
python -m unittest discover tests
```
