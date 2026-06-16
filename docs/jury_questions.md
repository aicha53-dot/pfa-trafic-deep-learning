# Questions probables du jury

## Donnees

### D'ou viennent les donnees ?

Elles viennent de simulations SUMO construites sur un reseau Rabat-Agdal issu
d'OpenStreetMap. Les sorties principales sont des mesures `edgeData` par segment
de route.

### Pourquoi utiliser SUMO au lieu de donnees reelles ?

SUMO permet de produire un jeu de donnees controle et reproductible. Pour un PFA,
c'est une approche realiste quand on n'a pas acces a des capteurs urbains reels.

### Le projet utilise-t-il des donnees IoT reelles ?

Non. L'IoT est simule conceptuellement par les mesures par edge produites par
SUMO : densite, vitesse, attente, perte de temps et flux.

### Combien d'heures sont disponibles ?

Le dataset final contient six heures distinctes : `07:00`, `08:00`, `12:00`,
`17:00`, `18:00` et `22:00`.

### Quelle meteo est representee ?

La Phase 2 ajoute trois conditions : `clear`, `rain` et `fog`. La meteo est
simulee par des variations coherentes de comportement dans SUMO, notamment via
le `speedFactor`.

## Colonnes et features

### Quelles colonnes sont importantes ?

Les colonnes importantes sont les mesures trafic (`density`, `speed`,
`waitingTime`, `timeLoss`, `traveltime`), les variables temporelles
(`hour_of_day`, `hour_sin`, `hour_cos`), la meteo, le calendrier et les lags.

### Pourquoi ajouter `hour_sin` et `hour_cos` ?

L'heure est cyclique. Ces deux variables evitent de traiter artificiellement
23:00 et 00:00 comme deux valeurs tres eloignees.

### Que represente `speed_drop_ratio` ?

`speed_drop_ratio = 1 - speedRelative`. Il mesure la perte relative de vitesse :
plus il est eleve, plus la circulation est degradee.

### Que represente `rush_intensity` ?

C'est une intensite simple liee aux heures de pointe. Elle donne au modele une
information temporelle interpretable.

## Lags

### Pourquoi ajouter des lags ?

La congestion est temporelle. Les lags permettent au modele de tenir compte de
l'etat recent d'un segment au lieu de predire uniquement a partir d'une ligne
isolee.

### Quels lags sont utilises ?

Des lags sur des variables comme `speed`, `density`, `waitingTime`,
`occupancy` et `timeLoss`.

### Les lags creent-ils une fuite d'information ?

Non, ils sont construits a partir des valeurs passees d'un meme edge/scenario.
Ils ne doivent pas utiliser une valeur future ni la cible finale.

## Cible

### Quelle est la cible du modele ?

La cible est `congestion_level_v2`, avec trois classes : fluide, modere et fort.

### Pourquoi ne pas predire directement une valeur continue ?

La classification est plus lisible pour l'application et pour la soutenance. Le
resultat est directement comprehensible : niveau 0, 1 ou 2.

### Comment eviter la fuite d'information ?

Les colonnes qui revelent directement la cible, comme `congestion_score` ou des
colonnes `_norm`, ne sont pas utilisees comme features du modele.

## Modeles

### Pourquoi Random Forest ?

Random Forest est robuste, rapide a entrainer, interpretable via les importances
de variables et adapte aux donnees tabulaires.

### Pourquoi Gradient Boosting ?

Gradient Boosting permet de comparer une autre famille de modeles tabulaires. Il
obtient le meilleur score en Phase 3.

### Pourquoi garder le LSTM si les modeles tabulaires sont meilleurs ?

Le LSTM montre la demarche Deep Learning temporelle. Il exploite des sequences,
ce qui est coherent avec la nature temporelle du trafic, meme s'il reste
exploratoire dans cette version.

### Pourquoi BiLSTM + Attention ?

Il teste une architecture plus avancee qui lit la sequence dans les deux sens et
apprend a ponderer certains pas de temps. Cela enrichit la comparaison DL.

### Quel est le meilleur modele ?

Sur l'echantillon Phase 3, Gradient Boosting obtient le meilleur score :
accuracy `0.9346` et F1 macro `0.9345`.

### Quel modele faut-il utiliser dans une application ?

Pour une application stable, un modele tabulaire reste le plus pertinent a ce
stade : rapide, explicable et plus performant dans les resultats actuels.

## Recommandation

### Comment la route est-elle recommandee ?

Chaque route candidate est decomposee en segments. Le systeme calcule un score
base sur congestion, retard, densite et vitesse. La route avec le score le plus
faible est recommandee.

### La recommandation est-elle seulement basee sur la distance ?

Non. La distance compte indirectement via les segments, mais la recommandation
utilise surtout l'etat trafic et les metriques de congestion.

### Pourquoi afficher une explication textuelle ?

Pour rendre la decision comprehensible : l'utilisateur voit pourquoi une route a
ete choisie et quels criteres ont pese.

## Gestion du trafic

### Que signifie `near_traffic_light` ?

C'est un indicateur qui vaut 1 si un edge est proche ou connecte a un feu SUMO.
Il sert a relier les segments routiers aux intersections controlees.

### Qu'est-ce que l'ISI ?

L'Intersection Stress Index mesure le stress trafic a partir de l'attente, de la
perte de temps et de la densite. Il est ramene sur une echelle 0-100.

### Que signifie `reliability_score` ?

Il mesure la stabilite du temps de parcours. Une route peut etre rapide en
moyenne mais peu fiable si son temps varie beaucoup.

### Que montre Plan A vs Plan B ?

La comparaison teste un ajustement simple des phases vertes des feux et observe
l'effet sur des metriques comme `timeLoss`. Ce n'est pas une optimisation
complete, mais une preuve de faisabilite.

## Application

### Que montre le dashboard superviseur ?

Il montre les segments critiques, l'ISI, la fiabilite moyenne, les intersections
sous stress et la comparaison Plan A/B.

### Que montre la carte ?

Elle affiche les points, les routes candidates, les segments colores par
congestion et les metriques utiles dans les popups.

### Quelle commande lance l'application ?

```bash
streamlit run app/streamlit_app.py
```

## Limites

### Quelle est la principale limite du projet ?

Les donnees sont simulees. Pour passer a un systeme operationnel, il faudrait
des donnees terrain ou IoT en temps reel.

### Le systeme est-il un vrai GPS ?

Non. C'est une preuve de concept de recommandation basee sur des routes
candidates et des metriques trafic.

### Les poids du score sont-ils optimaux ?

Non. Ils sont explicables et methodologiques, mais devraient etre calibres avec
des donnees terrain.

## Perspectives

### Quelle serait la prochaine etape scientifique ?

Valider le systeme avec des donnees reelles, puis comparer les predictions aux
observations terrain.

### Quelle serait la prochaine etape applicative ?

Connecter des flux IoT/temps reel et rendre la recommandation dynamique.

### Quelle serait la prochaine etape gestion trafic ?

Optimiser automatiquement les plans de feux selon l'ISI et la fiabilite des
segments.
