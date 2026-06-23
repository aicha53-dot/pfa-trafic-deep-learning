# Resume final du projet PFA

## Sujet

**Prediction et gestion intelligente du trafic routier** dans le perimetre
Rabat-Agdal.

Le projet construit une chaine complete :

1. simulation SUMO/OpenStreetMap ;
2. preparation et enrichissement des donnees ;
3. prediction du niveau de congestion ;
4. indicateurs de gestion trafic ;
5. recommandation d'itineraire ;
6. application Streamlit demonstrable.

## Probleme traite

Une route courte n'est pas toujours la meilleure. Elle peut traverser des
segments congestionnes, instables ou proches d'intersections critiques. Le projet
cherche donc a recommander une route en tenant compte de la congestion, du retard,
de la densite, de la vitesse, de la fiabilite et du stress trafic.

## Donnees

Les donnees proviennent de simulations SUMO sur un reseau Rabat-Agdal derive
d'OpenStreetMap.

La Phase 1 a valide 18 runs multi-heures :

- heures : `07:00`, `08:00`, `12:00`, `17:00`, `18:00`, `22:00` ;
- scenarios : `faible`, `moyen`, `fort`.

La Phase 2 a ajoute :

- meteo simulee : `clear`, `rain`, `fog` ;
- features temporelles : `hour_sin`, `hour_cos`, `rush_intensity`,
  `speed_drop_ratio` ;
- calendrier Maroc : `is_public_holiday`, `is_weekend`.

Dataset final :

```text
data/final/traffic_congestion_model_dataset_v2.csv
```

## Cible

La cible principale est :

```text
congestion_level_v2
```

Elle comporte trois classes :

- `0` : trafic fluide ;
- `1` : congestion moderee ;
- `2` : congestion forte.

La construction du dataset evite les fuites d'information : la colonne
`congestion_score` et les colonnes normalisees `_norm` ne sont pas utilisees
comme features modele.

## Modeles

| Modele | Accuracy | F1 macro | Role |
|---|---:|---:|---|
| Random Forest v2 | 0.9159 | 0.9159 | baseline robuste et interpretable |
| Gradient Boosting v2 | 0.9346 | 0.9345 | meilleur score Phase 3 |
| LSTM v1 | 0.8137 | 0.8103 | prototype Deep Learning temporel |
| BiLSTM + Attention | 0.7986 | 0.7991 | extension DL avancee |

Le Gradient Boosting est le meilleur modele sur l'echantillon Phase 3. Les
modeles DL justifient la dimension temporelle et ouvrent des perspectives, meme
s'ils ne depassent pas encore les modeles tabulaires.

## Gestion du trafic

La Phase 4 ajoute trois apports importants :

- `near_traffic_light` : identification des edges proches ou lies a un feu SUMO ;
- `intersection_stress_index` : indicateur de stress base sur `waitingTime`,
  `timeLoss` et `density` ;
- `reliability_score` : stabilite du temps de parcours basee sur la variabilite
  de `traveltime`.

Une comparaison simple Plan A / Plan B des feux a aussi ete preparee et executee
sur un run representatif.

## Application

L'application Streamlit se lance avec :

```bash
streamlit run app/streamlit_app.py
```

Elle contient :

- une vue generale du projet ;
- une page de recommandation d'itineraire ;
- une carte interactive Folium ;
- un contexte visible : heure, meteo, jour ferie, weekend, heure de pointe ;
- la fiabilite et l'ISI dans les resultats ;
- un dashboard superviseur avec segments critiques, intersections et Plan A/B.

## Message cle pour la soutenance

Le projet ne se limite pas a entrainer un modele. Il transforme des simulations
trafic en une decision exploitable : recommander un itineraire et superviser les
zones critiques du reseau.

## Limites honnetes

- Les donnees sont issues de simulations, pas de capteurs reels.
- Le perimetre reste Rabat-Agdal.
- Le moteur de recommandation n'est pas un GPS complet.
- Les poids du score de route sont explicables, mais pas encore calibres par une
  validation terrain.
- Les modeles DL restent exploratoires.

## Perspectives

- Connecter des donnees IoT ou temps reel.
- Calibrer les poids du score avec des trajets observes.
- Etendre le reseau a d'autres quartiers.
- Tester des architectures temporelles plus avancees.
- Optimiser dynamiquement les plans de feux.
