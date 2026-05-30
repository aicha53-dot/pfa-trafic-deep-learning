# Application Streamlit et moteur applicatif

Le dossier `app/` contient la partie executable de demonstration : interface Streamlit,
carte, recommandation d'itineraire, acces aux metriques par edge et prediction de
congestion avec le modele Random Forest v2.

## Lecture rapide

1. `streamlit_app.py` : point d'entree Streamlit.
2. `ui/recommendation_page.py` : orchestration de l'ecran principal.
3. `domain/route_recommender.py` : scoring et classement des routes.
4. `routing/sumo_routes.py` : reseau SUMO, snapping et geometries de routes.
5. `data_access/edge_predictor.py` : prediction par `edge_id`.
6. `data_access/segment_metrics.py` : metriques agregees par segment SUMO.

## Conteneurs

```text
app/
  streamlit_app.py          # point d'entree de l'application
  README.md                 # guide de lecture du dossier
  __init__.py               # package Python
  ui/                       # composants Streamlit et carte Folium
  domain/                   # logique metier de recommandation
  routing/                  # routes candidates et reseau SUMO
  data_access/              # lecture dataset et prediction par edge
  config/                   # contexte, lieux, features modele
```

La racine reste volontairement legere. La logique applicative vit dans les
conteneurs ci-dessous ; les imports doivent pointer directement vers ces modules.

## Responsabilites

- Interface : `streamlit_app.py`, `ui/recommendation_page.py`
- Carte : `ui/map_view.py`
- Affichage resultats : `ui/results_view.py`
- Styles et labels : `ui/styles.py`
- Recommandation : `domain/route_recommender.py`
- Routes de demonstration : `routing/demo_routes.py`
- Reseau SUMO : `routing/sumo_routes.py`
- Metriques segments : `data_access/segment_metrics.py`
- Prediction par edge : `data_access/edge_predictor.py`
- Contexte : `config/context_builder.py`
- Points geographiques : `config/geo_points.py`
- Features modele : `config/model_features.py`

## Lancement

```bash
streamlit run app/streamlit_app.py
```

## Tests utiles

```bash
python -m unittest discover tests
```
