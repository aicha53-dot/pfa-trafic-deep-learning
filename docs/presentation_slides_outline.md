# Canevas de presentation

Ce document donne le contenu des slides. Il peut etre recopie dans PowerPoint,
Canva ou Google Slides.

## Slide 1 - Titre

**Prediction et gestion intelligente du trafic routier**

- Projet PFA
- Perimetre : Rabat-Agdal
- Objectif : predire la congestion et recommander un itineraire

Message oral : presenter le sujet comme une chaine complete, pas seulement comme
un modele ML.

## Slide 2 - Probleme

- En ville, la route la plus courte n'est pas toujours la meilleure.
- La congestion depend de l'heure, du trafic, de la meteo et des intersections.
- Il faut transformer les donnees trafic en decision exploitable.

Message oral : une route peut etre rapide en moyenne mais instable ou stressee.

## Slide 3 - Objectifs

- Simuler le trafic avec SUMO.
- Construire un dataset propre.
- Predire `congestion_level_v2`.
- Comparer ML et DL.
- Calculer ISI et fiabilite.
- Integrer le tout dans Streamlit.

## Slide 4 - Architecture globale

```text
SUMO -> pipeline donnees -> modeles -> gestion trafic -> application
```

Illustrer avec les dossiers :

- `data/`
- `scripts/`
- `models/`
- `app/`
- `docs/`

## Slide 5 - Donnees SUMO

- Reseau : Rabat-Agdal depuis OpenStreetMap.
- Sorties : `edgeData`.
- 18 runs Phase 1.
- 6 heures : 07, 08, 12, 17, 18, 22.
- 3 scenarios : faible, moyen, fort.

## Slide 6 - Enrichissement Phase 2

- Meteo : clear, rain, fog.
- Temps : `hour_sin`, `hour_cos`, `rush_intensity`.
- Degradation vitesse : `speed_drop_ratio`.
- Calendrier : `is_public_holiday`, `is_weekend`.

Message oral : l'enrichissement rend les donnees plus proches d'un contexte reel.

## Slide 7 - Cible et anti-fuite

- Cible : `congestion_level_v2`.
- Classes : fluide, modere, fort.
- Suppression des features qui revelent la cible.
- Pas de `congestion_score` ni de colonnes `_norm` dans les features modele.

## Slide 8 - Benchmark modeles

| Modele | Accuracy | F1 macro |
|---|---:|---:|
| RF v2 | 0.9159 | 0.9159 |
| GB v2 | 0.9346 | 0.9345 |
| LSTM | 0.8137 | 0.8103 |
| BiLSTM + Attention | 0.7986 | 0.7991 |

Message oral : GB gagne, RF reste robuste, DL est exploratoire.

## Slide 9 - Pourquoi Deep Learning ?

- Le trafic est temporel.
- Les sequences permettent d'apprendre des transitions.
- LSTM/BiLSTM montrent une piste scientifique.
- Les resultats actuels confirment que le tabulaire reste plus efficace ici.

## Slide 10 - Gestion trafic Phase 4

- `near_traffic_light`.
- ISI base sur attente, perte de temps et densite.
- Fiabilite basee sur variabilite du temps de parcours.
- Plan A / Plan B des feux.

Message oral : cette phase rend le titre "gestion intelligente" defendable.

## Slide 11 - Application Streamlit

- Onglet vue generale.
- Onglet recommandation.
- Onglet dashboard superviseur.
- Carte Folium.
- Explication automatique.

## Slide 12 - Demo

Parcours :

1. choisir depart/arrivee ;
2. choisir contexte `moyen`, `08:00` ;
3. lancer la recommandation ;
4. montrer score, fiabilite, ISI ;
5. ouvrir le dashboard superviseur.

## Slide 13 - Resultats obtenus

- Dataset final reconstruit.
- Benchmark modeles produit.
- Indicateurs Phase 4 exportes.
- Application finale demonstrable.
- Documentation soutenance preparee.

## Slide 14 - Limites

- Donnees simulees.
- Perimetre local.
- Pas un GPS complet.
- Score de route non calibre terrain.
- DL encore exploratoire.

## Slide 15 - Perspectives

- Donnees IoT reelles.
- Calibration terrain.
- Extension geographique.
- Optimisation dynamique des feux.
- Modele temporel plus avance.

## Slide 16 - Conclusion

- Chaine complete et reproductible.
- Prediction + gestion + recommandation.
- Interface claire pour la demo.
- Limites connues et perspectives solides.
