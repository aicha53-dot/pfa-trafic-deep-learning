# Moteur de recommandation d'itineraire

Date : 2026-05-07

## Objectif

Le projet ne doit pas seulement predire un niveau de congestion. Il doit aussi utiliser cette prediction pour aider a choisir un itineraire plus pertinent.

Cette etape ajoute un premier moteur de recommandation propre, testable et reutilisable par une future application web.

## Fichiers principaux

Module applicatif :

```text
app/domain/route_recommender.py
```

Script de demonstration :

```text
scripts/app/demo_route_recommendation.py
```

Tests :

```text
tests/test_route_recommender.py
```

## Entrees attendues

Le moteur recoit une liste de routes candidates.

Chaque route est un dictionnaire :

```python
{
    "route_id": "route_A",
    "segments": [
        {
            "segment_id": "A1",
            "length_km": 1.2,
            "density": 5,
            "timeLoss": 8,
            "speed": 14.5
        }
    ]
}
```

Si toutes les variables du modele Random Forest v2 sont disponibles, le moteur peut utiliser :

```text
models/best_random_forest_v2.pkl
```

pour predire `congestion_level_v2` sur chaque segment.

Si les donnees fournies sont minimales, le moteur utilise une logique de demonstration deterministe basee sur `density`, `timeLoss` et `speed`. Cela permet de tester et brancher l'application avant d'avoir une vraie API temps reel.

## Sorties

Le moteur retourne :

- la meilleure route ;
- les routes alternatives triees ;
- le score global de chaque route ;
- une explication courte ;
- le detail des scores par segment.

## Formule de score

Le score d'un segment est compris approximativement entre `0` et `1`.

Plus le score est faible, meilleure est la route.

Formule :

```text
segment_score =
    0.50 * congestion_component
  + 0.25 * time_loss_component
  + 0.15 * density_component
  + 0.10 * speed_component
```

Avec :

```text
congestion_component = predicted_congestion_level / 2
time_loss_component  = min(timeLoss / 120, 1)
density_component    = min(density / 30, 1)
speed_component      = clip(1 - speed / 16.67, 0, 1)
```

Le score d'une route est la moyenne ponderee par la longueur des segments :

```text
route_score = sum(segment_score * length_km) / sum(length_km)
```

## Justification de la formule

La congestion predite a le poids le plus fort (`50 %`) car elle represente la sortie directe du modele de prediction.

`timeLoss` recoit `25 %` car il mesure directement le retard accumule, donc l'impact pratique pour l'utilisateur.

`density` recoit `15 %` car une forte densite indique un risque de ralentissement ou d'instabilite du trafic.

`speed` recoit `10 %` sous forme de penalite lorsque la vitesse est faible. Elle est utile, mais elle est deja partiellement captee par le modele de congestion et par `timeLoss`, donc son poids reste plus modere.

La ponderation par longueur evite qu'un petit segment tres congestionne domine excessivement une route longue, tout en tenant compte de son impact proportionnel.

## Prediction de congestion

Deux modes existent :

1. Mode modele :
   - utilise `models/best_random_forest_v2.pkl` ;
   - exige les 25 features attendues par la Random Forest v2 ;
   - retourne une classe `0`, `1` ou `2`.

2. Mode demonstration :
   - utilise une approximation simple ;
   - utile pour tests, demos et future interface ;
   - ne remplace pas le modele final.

Approximation demonstration :

```text
congestion_proxy =
    0.45 * density_component
  + 0.35 * time_loss_component
  + 0.20 * speed_component
```

Puis :

```text
proxy >= 0.66 -> congestion forte, classe 2
proxy >= 0.33 -> congestion moyenne, classe 1
sinon         -> congestion faible, classe 0
```

## Tests

Les tests valident que :

- une route plus congestionnee obtient un score plus mauvais ;
- deux routes simples sont correctement classees ;
- une route vide ne casse pas le moteur ;
- une entree minimale reste exploitable.

Commande :

```bash
python -m unittest discover tests
```

## Hypotheses actuelles

- Les routes candidates sont deja generees par un futur module de routing.
- Chaque route est une liste de segments.
- Les segments peuvent venir d'une simulation, d'un graphe routier ou d'une future API.
- Les longueurs sont donnees en kilometres.
- La vitesse de reference `16.67 m/s` correspond environ a `60 km/h`.
- Les seuils `timeLoss=120` et `density=30` sont des references simples, ajustables plus tard avec les distributions reelles.

## Limites

- Le moteur ne calcule pas encore lui-meme les routes candidates.
- Il ne lit pas encore un graphe SUMO/OSM.
- Les poids du score sont justifies mais pas encore calibres empiriquement.
- Le mode demonstration est volontairement simplifie.
- La prediction par modele exige que toutes les features tabulaires soient disponibles pour chaque segment.

## Connexion future a une application web

La future application pourra appeler `RouteRecommender.recommend(routes)` depuis une API ou une interface web.

Flux cible :

```text
depart/destination utilisateur
-> generation de routes candidates
-> extraction des features par segment
-> prediction congestion par segment
-> scoring des routes
-> affichage meilleure route + alternatives
```

Le module actuel est donc pret a servir de couche metier entre la prediction ML et l'interface utilisateur.
