# Prediction et Gestion intelligente du Trafic Routier

Projet PFA autour de la prediction de congestion routiere et de la recommandation d'itineraire dans le perimetre Rabat-Agdal.

## Structure

```text
app/                         # Interface, moteur applicatif et donnees demo
data/
  raw/sumo_runs/             # Runs SUMO bruts
  processed/                 # Datasets intermediaires et sequences LSTM
  final/                     # Dataset principal tabulaire
docs/                        # Documentation finale et resultats principaux
models/                      # Modeles entraines
scripts/
  app/                       # Scripts de demonstration applicative
  data_preparation/          # Pipeline donnees
  modeling/                  # Entrainement et preparation modeles
tests/                       # Tests applicatifs
```

## Donnees et modeles principaux

Dataset tabulaire principal :

```text
data/final/traffic_congestion_model_dataset_v2.csv
```

Meilleur modele operationnel actuel :

```text
models/best_random_forest_v2.pkl
```

Baseline actuelle :

```text
Random Forest v2 - accuracy environ 0.7622
```

Prototype Deep Learning :

```text
models/lstm_v1.pt
```

Le LSTM v1 reste une piste exploratoire et ne bat pas encore la Random Forest v2.

## Interface Streamlit

Lancer l'application web :

```bash
streamlit run app/streamlit_app.py
```

L'interface permet de :

- presenter le projet ;
- choisir un point de depart et un point d'arrivee ;
- afficher une carte interactive Folium centree sur Rabat-Agdal ;
- afficher les marqueurs depart/arrivee ;
- tracer les routes candidates avec un code couleur ;
- recommander une route ;
- afficher les alternatives, les scores et l'interpretation automatique.

Documentation principale :

```text
docs/final_project_explanation.md
docs/final_cleanup_report.md
docs/model_comparison_v2.md
docs/lstm_preparation_v1.md
docs/lstm_results_v1.md
docs/route_recommendation_design.md
```

Les anciennes archives du projet ont ete sorties de la version active et conservees
hors du depot actif dans une sauvegarde locale.

## Moteur de recommandation

Module principal :

```text
app/domain/route_recommender.py
```

Demo console :

```bash
python scripts/app/demo_route_recommendation.py
```

Tests :

```bash
python -m unittest discover tests
```

Documentation :

```text
docs/route_recommendation_design.md
```

## Pipeline reproductible

Installer les dependances :

```bash
pip install -r requirements.txt
```

Relancer la preparation des donnees :

```bash
python scripts/data_preparation/01_fuse_sumo_scenarios.py
python scripts/data_preparation/02_enrich_context_features.py
python scripts/data_preparation/03_build_composite_target.py
python scripts/data_preparation/04_add_lag_features.py
python scripts/data_preparation/05_prepare_model_dataset.py
```

Reentrainer la baseline :

```bash
python scripts/modeling/train_best_model.py
```

Entrainer Gradient Boosting v2 :

```bash
python scripts/modeling/train_gradient_boosting_v2.py
```

Le modele Gradient Boosting entraine a ete sorti de la version active, car il ne
remplace pas la baseline.

Preparer les sequences LSTM :

```bash
python scripts/modeling/prepare_lstm_sequences.py
```

Entrainer le prototype LSTM :

```bash
python scripts/modeling/train_lstm_v1.py
```

## Statut actuel

- Random Forest v2 reste le meilleur modele operationnel.
- Gradient Boosting v2 a ete teste mais ne depasse pas la baseline.
- LSTM v1 prouve la demarche Deep Learning temporelle mais reste moins performant.
- Le moteur de recommandation est modulaire et teste.
- L'interface Streamlit est demonstrable avec carte interactive, edges SUMO et scoring de route base sur les segments.
- Le document `docs/final_project_explanation.md` sert de support principal pour comprendre et presenter le projet.

## Limites actuelles

- Certaines routes candidates restent demonstratives quand la couverture SUMO locale est insuffisante.
- La carte peut utiliser des traces calculees depuis le reseau SUMO local, avec coloration individuelle des segments.
- Le score global des routes utilise les edges SUMO et Random Forest v2 lorsque les features sont disponibles.
- La recommandation prend maintenant en compte un contexte utilisateur : scenario de trafic et heure de depart.
- L'interface limite explicitement le choix horaire aux heures vraiment disponibles : 00:00 et 01:00.
- Les routes SUMO trop mal rattachees au reseau local basculent vers un fallback annonce, afin d'eviter des traces peu credibles.
- L'integration complete OSM/SUMO reste la prochaine etape.
- Les poids du score de recommandation devront etre calibres plus finement.

## Prochaines etapes

- Connecter un graphe OSM/SUMO pour generer de vraies alternatives.
- Remplacer les geometries de demonstration par des traces routiers reels.
- Etendre les heures/scenarios disponibles pour rendre la recommandation plus riche.
- Remplacer les derniers fallbacks demonstratifs par des features temps reel ou simulees.
- Ajouter une carte avec couleurs par niveau de congestion.
- Preparer les supports de soutenance et les visualisations finales.
