# Application Streamlit et moteur applicatif

Le dossier `app/` contient l'application de demonstration finale : interface
Streamlit, carte, recommandation d'itineraire, dashboard superviseur, acces aux
metriques par edge et prediction de congestion.

## Lecture rapide

1. `streamlit_app.py` : point d'entree Streamlit.
2. `ui/recommendation_page.py` : choix depart/arrivee et contexte.
3. `ui/results_view.py` : affichage du classement, score, fiabilite et ISI.
4. `ui/map_view.py` : carte Folium et popups segment.
5. `ui/supervisor_dashboard.py` : dashboard superviseur Phase 5.
6. `domain/route_recommender.py` : scoring et classement des routes.
7. `routing/sumo_routes.py` : reseau SUMO, snapping et geometries.
8. `data_access/segment_metrics.py` : metriques agregees par edge.
9. `data_access/traffic_management.py` : lecture des sorties Phase 4.
10. `config/context_builder.py` : contexte heure, meteo et calendrier.

## Conteneurs

```text
app/
  streamlit_app.py          # point d'entree de l'application
  ui/                       # composants Streamlit, resultats, carte, dashboard
  domain/                   # logique metier de recommandation
  routing/                  # routes candidates et reseau SUMO
  data_access/              # lecture dataset, prediction et gestion trafic
  config/                   # contexte, lieux, features modele
```

## Onglets de l'application

- **Vue generale** : synthese du projet.
- **Recommandation** : choix depart/arrivee, contexte, carte et resultats.
- **Dashboard superviseur** : ISI, fiabilite, segments critiques et Plan A/B.

## Donnees utilisees

```text
data/processed/dataset_traffic_phase2_v3_lag_clean.csv
data/processed/edge_traffic_management_metrics.csv
data/processed/intersection_stress_index.csv
data/processed/top_critical_traffic_segments.csv
data/processed/traffic_light_plan_ab_comparison.csv
```

## Lancement

```bash
streamlit run app/streamlit_app.py
```

## Tests utiles

```bash
python -m unittest tests.test_route_recommender
```

## Notes de demo

Pour une demo courte :

1. ouvrir l'onglet `Recommandation` ;
2. choisir deux points differents ;
3. choisir un contexte, par exemple `moyen` et `08:00` ;
4. lancer la recommandation ;
5. commenter score, fiabilite, ISI et explication ;
6. ouvrir `Dashboard superviseur` et montrer les segments critiques.
