# Explication finale du projet PFA

## 1. Vision generale du projet

Le projet s'intitule **Prediction et Gestion intelligente du Trafic Routier par Deep Learning**.

L'objectif est de construire un systeme capable de :

- simuler ou exploiter des donnees de circulation routiere ;
- transformer ces donnees en dataset exploitable ;
- predire un niveau de congestion ;
- utiliser cette prediction pour aider au choix d'un itineraire ;
- presenter le resultat dans une application web claire.

Le probleme traite est simple a expliquer : en ville, deux routes peuvent avoir une distance proche, mais ne pas avoir le meme niveau de fluidite. Une route courte peut etre mauvaise si elle traverse des segments congestionnes. Le projet cherche donc a recommander une route en tenant compte de l'etat du trafic, pas seulement de la distance.

L'idee globale du systeme est la suivante :

1. on construit une base de trafic avec SUMO et OpenStreetMap ;
2. on extrait des mesures par segment de route ;
3. on entraine des modeles de prediction de congestion ;
4. on calcule un score pour chaque route candidate ;
5. on recommande la route ayant le score le plus favorable ;
6. on visualise le resultat dans Streamlit avec une carte interactive.

Ce sujet est interessant parce qu'il depasse un simple modele de classification. Il combine simulation urbaine, traitement de donnees, machine learning, deep learning exploratoire, graphe routier, scoring multi-criteres et interface applicative.

## 2. Phase 1 - Construction de la base trafic

La premiere phase a consiste a construire une base de donnees de circulation.

Le perimetre retenu est Rabat-Agdal. Ce choix est logique pour un PFA : c'est une zone urbaine identifiable, assez dense pour avoir un interet trafic, mais encore raisonnable pour etre simulee et presentee.

Les outils utilises sont :

- **OpenStreetMap**, pour recuperer une representation du reseau routier ;
- **SUMO**, pour simuler la circulation et generer des mesures trafic ;
- des fichiers `edgeData`, qui donnent des informations agregees par segment de route.

Trois scenarios de circulation ont ete produits :

- trafic faible ;
- trafic moyen ;
- trafic fort.

Chaque scenario correspond a une intensite differente de circulation. Les simulations produisent des fichiers XML puis CSV contenant des mesures comme :

- `edge_id` : identifiant du segment SUMO ;
- `interval_begin` : instant de mesure ;
- `density` : densite du trafic ;
- `speed` : vitesse moyenne ;
- `timeLoss` : retard ou perte de temps ;
- autres mesures de circulation selon les sorties SUMO.

Le but de cette phase etait d'obtenir une base trafic exploitable par les etapes de machine learning.

## 3. Phase 2 - Construction du dataset

Apres les simulations, les fichiers issus des scenarios ont ete fusionnes.

Le pipeline de preparation actuel se trouve dans :

```text
scripts/data_preparation/
```

Les grandes etapes sont :

1. fusionner les scenarios SUMO ;
2. enrichir les donnees avec des variables temporelles et contextuelles ;
3. construire une cible de congestion plus propre ;
4. ajouter des features temporelles de type lag ;
5. preparer le dataset final pour les modeles.

Les colonnes contextuelles ajoutees permettent de mieux decrire la situation :

- `scenario_type` ;
- `hour_of_day` ;
- `day_type` ;
- `is_weekend` ;
- autres indicateurs derives.

La version finale du dataset tabulaire est :

```text
data/final/traffic_congestion_model_dataset_v2.csv
```

Ce fichier est le dataset principal pour les modeles tabulaires.

Un autre fichier reste important pour l'application :

```text
data/processed/dataset_traffic_phase2_v3_lag_clean.csv
```

Il conserve `edge_id`, `scenario_type` et les mesures par segment. L'application l'utilise pour associer des metriques aux edges SUMO traces sur la carte.

Les anciens datasets intermediaires ont une valeur de tracabilite, mais ne sont plus necessaires pour lancer l'application finale.

## 4. Phase 3 - Modelisation

La modelisation a evolue progressivement.

Au debut, une premiere logique de prediction avait ete construite, mais certains resultats etaient trop optimistes car des colonnes pouvaient reveler directement le scenario. Cette situation a ete identifiee comme une fuite d'information. Le projet a donc ete corrige avec une logique v2 plus rigoureuse.

La cible actuelle est :

```text
congestion_level_v2
```

Elle represente un niveau de congestion :

- `0` : fluide ;
- `1` : congestion moderee ;
- `2` : congestion forte.

Des variables de lag ont ete ajoutees pour introduire une dimension temporelle : le modele peut tenir compte de l'etat recent d'un segment au lieu de regarder uniquement une ligne isolee.

### Random Forest v2

Le modele operationnel principal est :

```text
models/best_random_forest_v2.pkl
```

Son score de reference est :

```text
accuracy environ 0.7622
```

Il est actuellement le meilleur modele operationnel parce qu'il combine :

- bonnes performances ;
- stabilite ;
- compatibilite avec le dataset tabulaire ;
- integration possible dans le moteur de recommandation ;
- interpretation simple devant un jury.

### Gradient Boosting v2

Un second modele a ete teste :

```text
GradientBoostingClassifier
```

Il a ete entraine pour comparer une autre famille de modeles supervises avec la baseline. Il n'a pas depasse Random Forest v2. Il reste utile pour montrer qu'une comparaison de modeles a ete faite, mais il n'est pas le modele operationnel principal.

### LSTM v1

Le projet a aussi prepare des sequences temporelles pour un modele Deep Learning.

Fichier de sequences :

```text
data/processed/lstm_sequences_v1.npz
```

Modele prototype :

```text
models/lstm_v1.pt
```

Le LSTM v1 ne bat pas Random Forest v2, mais il est important pour le projet car :

- il montre une vraie demarche Deep Learning temporelle ;
- il exploite des sequences de plusieurs pas de temps ;
- il ouvre la voie a des modeles GRU/LSTM plus avances ;
- il est coherent avec le titre du PFA.

Le message a donner au jury est clair : Random Forest v2 est le meilleur modele operationnel actuel, tandis que LSTM v1 est une piste Deep Learning prometteuse mais encore exploratoire.

## 5. Phase 4 - Recommandation d'itineraire

Le projet ne s'arrete pas a la prediction. Une prediction de congestion est utile seulement si elle aide a prendre une decision. C'est pour cela qu'un moteur de recommandation d'itineraire a ete ajoute.

Le module principal est :

```text
app/domain/route_recommender.py
```

Le moteur prend plusieurs routes candidates. Chaque route est composee de segments. Pour chaque segment, le systeme cherche a obtenir :

- une longueur ;
- une densite ;
- une vitesse ;
- un retard `timeLoss` ;
- un niveau de congestion predit ou estime.

Le score d'une route combine plusieurs elements :

- congestion predite ;
- retard ;
- densite ;
- vitesse ;
- longueur.

L'idee est volontairement explicable : une bonne route doit avoir peu de congestion, peu de retard, une densite raisonnable et une vitesse correcte. Le moteur classe les routes par score croissant. La route avec le score le plus faible est recommandee.

Dans les versions recentes, le scoring est devenu plus coherent avec les edges SUMO reels. Quand les features sont disponibles, le modele Random Forest v2 est utilise pour predire la congestion d'un edge. Sinon, le systeme utilise un fallback base sur les metriques disponibles, en le documentant clairement.

## 6. Phase 5 - Application web

Une interface Streamlit a ete creee pour rendre le projet demonstrable.

Fichier principal :

```text
app/streamlit_app.py
```

L'application permet de :

- presenter le projet ;
- afficher le meilleur modele actuel ;
- rappeler le prototype LSTM ;
- choisir un point de depart et un point d'arrivee ;
- choisir un contexte de circulation ;
- recommander une route ;
- afficher les alternatives ;
- afficher une carte interactive ;
- colorer les routes et les segments ;
- expliquer automatiquement pourquoi une route est recommandee.

La carte utilise Folium et `streamlit-folium`. Elle est centree sur Rabat-Agdal. Les points de depart et d'arrivee sont definis dans :

```text
app/config/geo_points.py
```

Les geometries SUMO sont construites dans :

```text
app/routing/sumo_routes.py
```

Les segments sont colores selon leur congestion :

- vert : fluide ;
- orange : modere ;
- rouge : fort.

L'application a evolue progressivement :

1. affichage simple ;
2. carte interactive ;
3. routes candidates tracees ;
4. geometries plus realistes basees sur le reseau SUMO ;
5. coloration individuelle des segments ;
6. score global base sur les edges ;
7. contexte scenario + heure ;
8. correction de coherence pour eviter les traces SUMO peu credibles.

## 7. Phase 6 - Version actuelle

Aujourd'hui, le projet contient une architecture coherente :

```text
app/                  application Streamlit et moteur metier
data/final/           dataset principal
data/processed/       dataset edge-level actif et sequences LSTM
data/raw/sumo_runs/   reseau SUMO et donnees brutes utiles
models/               modeles principaux
scripts/              pipeline reproductible
docs/                 documentation finale et resultats
tests/                tests applicatifs
```

Les elements essentiels actuels sont :

- dataset principal : `data/final/traffic_congestion_model_dataset_v2.csv` ;
- dataset edge-level pour l'application : `data/processed/dataset_traffic_phase2_v3_lag_clean.csv` ;
- sequences LSTM : `data/processed/lstm_sequences_v1.npz` ;
- meilleur modele : `models/best_random_forest_v2.pkl` ;
- prototype LSTM : `models/lstm_v1.pt` ;
- application : `app/streamlit_app.py` ;
- moteur de recommandation : `app/domain/route_recommender.py`.

Le contexte utilisateur est pris en compte par :

- `scenario_type` : faible, moyen, fort ;
- `hour_of_day` : actuellement `00:00` ou `01:00`, seules heures vraiment disponibles dans les donnees.

L'application affiche clairement cette limite pour ne pas donner une fausse impression de prediction pour toute la journee.

## 8. Forces actuelles du projet

Le projet est serieux pour plusieurs raisons :

- il part de donnees de simulation routiere, pas seulement d'un CSV artificiel ;
- il construit une cible de congestion ;
- il compare plusieurs modeles ;
- il integre un prototype Deep Learning temporel ;
- il transforme la prediction en decision avec un moteur de recommandation ;
- il visualise les resultats dans une interface web ;
- il utilise progressivement le reseau SUMO local ;
- il documente les limites au lieu de les cacher ;
- il contient des tests.

Ce qui peut impressionner un jury, c'est la chaine complete : simulation, donnees, prediction, recommandation, carte, explication. Le projet ressemble a un vrai systeme applicatif, pas seulement a un notebook de machine learning.

## 9. Limites actuelles

Les limites a expliquer honnetement sont :

- les donnees viennent principalement de simulations SUMO ;
- les heures disponibles sont encore limitees a `00:00` et `01:00` ;
- certaines routes restent demonstratives si le point choisi est trop loin du reseau SUMO exploitable ;
- le moteur n'est pas encore un GPS complet ;
- les poids du score de route sont methodologiques mais pas encore calibres sur des donnees terrain ;
- le LSTM v1 est un prototype qui ne bat pas encore Random Forest v2 ;
- l'integration temps reel n'est pas encore en place.

Ces limites ne diminuent pas la valeur du projet. Elles montrent plutot que le systeme est a un stade PFA realiste : une preuve de concept solide, avec une architecture prete a evoluer.

## 10. Comment expliquer le projet simplement

### Explication simple

Le projet simule le trafic dans Rabat-Agdal, apprend a reconnaitre les niveaux de congestion, puis utilise ces predictions pour recommander la route la plus favorable entre deux points.

### Explication plus technique

Nous avons utilise SUMO et OpenStreetMap pour generer des donnees par segment routier. Ces donnees ont ete enrichies avec des variables temporelles et contextuelles. Nous avons construit une cible `congestion_level_v2`, entraine plusieurs modeles de classification, puis integre le meilleur modele dans un moteur de recommandation qui score chaque route candidate a partir de ses segments. L'application Streamlit permet de visualiser les routes, les segments, les scores et la recommandation finale.

### Explication tres courte pour l'oral

Mon projet transforme des donnees de trafic SUMO en predictions de congestion, puis utilise ces predictions pour recommander l'itineraire le plus fluide dans une interface web interactive.

### Messages cles a retenir

- Random Forest v2 est le meilleur modele operationnel actuel.
- LSTM v1 montre la piste Deep Learning temporelle.
- Le moteur de recommandation transforme la prediction en decision.
- La carte rend le resultat comprehensible visuellement.
- Les limites sont connues et documentees.

## 11. Resume final

Le projet actuel est une preuve de concept complete pour la prediction et la gestion intelligente du trafic routier.

Pour une demonstration, il faut montrer :

1. le dataset principal et la cible de congestion ;
2. la comparaison des modeles ;
3. Random Forest v2 comme modele principal ;
4. LSTM v1 comme prototype Deep Learning ;
5. l'application Streamlit ;
6. la carte avec routes et segments colores ;
7. la recommandation d'itineraire selon le contexte.

Les composants essentiels a connaitre sont :

```text
data/final/traffic_congestion_model_dataset_v2.csv
data/processed/dataset_traffic_phase2_v3_lag_clean.csv
models/best_random_forest_v2.pkl
models/lstm_v1.pt
app/streamlit_app.py
app/domain/route_recommender.py
app/routing/sumo_routes.py
app/data_access/segment_metrics.py
app/data_access/edge_predictor.py
scripts/data_preparation/
scripts/modeling/
tests/
```

La version actuelle est presentable devant un jury. Elle est techniquement riche, organisee, explicable, testee, et honnete sur ses limites.
