# Phase 5 - Application finale Streamlit

## Objectif

La Phase 5 rend visibles les resultats produits par les phases precedentes :

- predictions de congestion ;
- contexte meteo/temporel/calendrier ;
- recommandation d'itineraire ;
- fiabilite ;
- Intersection Stress Index ;
- segments critiques ;
- comparaison Plan A / Plan B des feux.

## Point d'entree

```text
app/streamlit_app.py
```

Commande :

```bash
streamlit run app/streamlit_app.py
```

## Organisation de l'interface

L'application contient trois onglets :

1. **Vue generale** : presentation du projet et rappel des limites.
2. **Recommandation** : choix depart/arrivee, contexte, carte et classement.
3. **Dashboard superviseur** : supervision des segments et intersections critiques.

## Contexte affiche

Le contexte est construit dans :

```text
app/config/context_builder.py
```

Il affiche :

- heure ;
- meteo simulee ;
- type de jour ;
- date representative ;
- heure de pointe ;
- jour ferie ;
- weekend.

Les heures disponibles sont :

```text
07:00, 08:00, 12:00, 17:00, 18:00, 22:00
```

La meteo suit le perimetre Phase 2 :

- `clear` ;
- `rain` ;
- `fog`.

## Recommandation

Le moteur principal est :

```text
app/domain/route_recommender.py
```

Il classe les routes candidates avec un score interpretable base sur :

- congestion predite ;
- perte de temps ;
- densite ;
- vitesse.

La Phase 5 n'a pas change le fond du score. Elle ajoute l'affichage de :

- `reliability_score` ;
- `intersection_stress_index` ;
- nombre de segments proches d'un feu.

## Carte

La carte est geree par :

```text
app/ui/map_view.py
```

Elle affiche :

- depart et arrivee ;
- routes candidates ;
- segments colores par congestion ;
- popups avec densite, vitesse, `timeLoss`, fiabilite, ISI et feu proche.

## Dashboard superviseur

Modules :

```text
app/data_access/traffic_management.py
app/ui/supervisor_dashboard.py
```

Donnees consommees :

```text
data/processed/edge_traffic_management_metrics.csv
data/processed/intersection_stress_index.csv
data/processed/top_critical_traffic_segments.csv
data/processed/traffic_light_plan_ab_comparison.csv
```

Le dashboard affiche :

- nombre de segments proches de feux ;
- ISI maximal ;
- fiabilite moyenne ;
- nombre d'intersections TLS ;
- alertes simples sur les segments a fort ISI ;
- top 5 segments critiques ;
- top intersections sous stress ;
- comparaison Plan A / Plan B.

## Message a donner pendant la demo

L'application montre que le projet ne fait pas seulement une prediction. Il
transforme cette prediction en aide a la decision : choix de route et supervision
des zones critiques.

## Limites a annoncer

- Le moteur n'est pas un GPS complet.
- Certaines geometries restent dependantes de la couverture SUMO locale.
- Les poids du score de route sont explicables mais non calibres terrain.
- Les donnees sont simulees et non issues de capteurs reels.

## Validation Phase 5

La Phase 5 est validee :

- dashboard superviseur present ;
- ISI affiche ;
- segments critiques affiches ;
- fiabilite affichee dans les resultats ;
- explication textuelle generee ;
- contexte visible dans l'interface ;
- application importable et tests du recommender OK.
