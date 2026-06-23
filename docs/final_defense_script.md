# Script Oral Final de Soutenance

## Introduction

Bonjour, nous allons presenter notre projet PFA intitule **prediction et gestion
intelligente du trafic routier**. L'objectif general est de partir d'une
simulation de trafic urbain, de transformer les donnees en un dataset exploitable
par des modeles de machine learning, puis d'utiliser ces predictions dans une
application Streamlit de recommandation d'itineraire et de supervision du trafic.

## Probleme

Le probleme de depart est qu'un itineraire court n'est pas toujours le meilleur.
Une route peut etre courte mais tres congestionnee, instable, proche de feux
critiques ou associee a beaucoup de temps perdu. Nous avons donc cherche a
recommander une route en tenant compte de la congestion, du retard, de la densite
et de la fiabilite.

## Source des donnees et SUMO

Nous avons travaille sur le perimetre Rabat-Agdal. Comme nous n'avions pas de
capteurs reels, nous avons utilise SUMO avec un reseau issu d'OpenStreetMap.
SUMO nous donne des mesures par segment routier, comme la vitesse, la densite,
le temps d'attente, le temps perdu et le debit.

Ces donnees brutes sont produites par scenario et par heure. Les scenarios sont
`faible`, `moyen` et `fort`, et les heures principales sont 07h, 08h, 12h, 17h,
18h et 22h.

## Preprocessing

La premiere etape consiste a fusionner les sorties SUMO dans un dataset unique.
Ensuite, nous enrichissons les donnees avec des variables temporelles et
contextuelles : heure, minute, heure de pointe, meteo simulee, weekend et jour
ferie.

Nous avons aussi ajoute des variables cycliques comme `hour_sin` et `hour_cos`
pour representer l'heure de facon plus adaptee aux modeles.

## Construction de la cible

Comme nous n'avons pas de labels reels de congestion, nous avons construit une
cible methodologique appelee `congestion_level_v2`. Elle est basee sur un score
composite :

```text
0.35*(1-speed_norm) + 0.25*density_norm + 0.20*waitingTime_norm
+ 0.10*occupancy_norm + 0.10*timeLoss_norm
```

L'idee est simple : plus la vitesse est faible, plus la congestion augmente. Et
plus la densite, le temps d'attente, l'occupation et le temps perdu augmentent,
plus la congestion augmente.

Ce score est ensuite transforme en trois classes : 0 pour trafic fluide, 1 pour
congestion moderee et 2 pour congestion forte.

## Feature Engineering et Lags

Nous avons ajoute des variables de retard, par exemple `speed_lag1`,
`density_lag1`, `waitingTime_lag1`, etc. Elles sont calculees par groupe
`scenario_type + edge_id`, donc on ne melange jamais deux routes ou deux
scenarios.

Ces lags donnent une memoire courte aux modeles tabulaires comme Random Forest
ou Gradient Boosting.

## Entrainement des modeles

Nous avons teste plusieurs modeles : Random Forest, Gradient Boosting, LSTM et
BiLSTM avec attention. Les modeles tabulaires ont ete meilleurs dans cette
version. Le Deep Learning reste interessant pour montrer une piste temporelle,
mais il n'est pas le choix operationnel final.

Le dernier modele actif a ete entraine dans Google Colab. Il est exporte dans
`models/best_model.joblib`, avec ses metadonnees dans
`models/best_model_metadata.json`.

## Workflow Colab

Colab a ete utilise pour entrainer le modele final dans un environnement plus
adapte. Ensuite, nous avons importe le modele dans VS Code. Le fichier metadata
est important car il contient l'ordre exact des features. L'application utilise
cet ordre pour eviter toute erreur au moment de la prediction.

## Integration dans l'application

L'application Streamlit se lance avec :

```bash
streamlit run app/streamlit_app.py
```

Elle contient trois onglets : une vue generale, une recommandation d'itineraire
et un tableau de bord superviseur.

## Moteur de recommandation

L'utilisateur choisit un depart, une arrivee, un scenario de trafic et une
heure. L'application construit un contexte, genere des routes candidates, puis
evalue chaque segment.

Pour chaque segment, le modele predit une classe de congestion. Ensuite, un
score est calcule avec quatre composantes : congestion, temps perdu, densite et
vitesse. Le score global de route est une moyenne ponderee par la longueur des
segments. Plus le score est faible, meilleure est la route.

## Tableau de bord superviseur

Le dashboard sert a superviser le reseau. Il affiche les segments proches des
feux, l'indice de stress ISI, la fiabilite moyenne, les intersections sous
stress et une comparaison Plan A / Plan B des feux.

L'ISI combine le temps d'attente, le temps perdu et la densite. La fiabilite
mesure la stabilite du temps de parcours.

## Resultats

L'application montre la route recommandee, le score global, la congestion
moyenne, la fiabilite, l'ISI moyen, le nombre de segments proches des feux et le
classement des alternatives. Elle explique aussi automatiquement pourquoi une
route est recommandee.

## Limites

Les donnees sont simulees, pas issues de capteurs reels. Le perimetre est limite
a Rabat-Agdal. L'application est une preuve de concept et non un GPS industriel.
Enfin, les scores tres eleves du modele doivent etre interpretes avec prudence,
car la cible est construite a partir de variables SUMO.

## Perspectives

Les perspectives sont d'ajouter des donnees reelles, calibrer SUMO avec des
observations terrain, et optimiser dynamiquement les plans de feux.

## Conclusion

Ce projet montre une chaine complete : simulation, preprocessing, prediction,
gestion intelligente du trafic et application interactive. Sa valeur principale
est de transformer des donnees de trafic en aide a la decision.
