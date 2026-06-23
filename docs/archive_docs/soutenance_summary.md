# Synthese soutenance

## Objectif de l'oral

Montrer que le projet est une chaine complete de prediction et de gestion du
trafic :

```text
simulation -> donnees -> enrichissement -> modeles -> gestion trafic -> application
```

Le message principal : le projet transforme des donnees SUMO en recommandations
et en indicateurs exploitables pour un superviseur trafic.

## Plan oral recommande

### 1. Introduction

- Probleme : la route la plus courte n'est pas toujours la plus fluide.
- Objectif : predire la congestion et aider au choix d'itineraire.
- Perimetre : Rabat-Agdal.

### 2. Donnees et simulation

- OpenStreetMap pour le reseau.
- SUMO pour simuler le trafic.
- Sorties `edgeData` par segment.
- 18 runs Phase 1 multi-heures valides.

### 3. Enrichissement

- Meteo simulee : clear, rain, fog.
- Features temporelles : heure cyclique, rush intensity, speed drop.
- Calendrier Maroc : jour ferie et weekend.

### 4. Cible et anti-fuite

- Cible : `congestion_level_v2`.
- Trois classes : fluide, modere, fort.
- Expliquer que `congestion_score` et `_norm` ne sont pas utilises comme features.

### 5. Modeles

- RF et GB pour modeles tabulaires.
- LSTM et BiLSTM + Attention pour Deep Learning temporel.
- Resultat cle : GB meilleur score, RF robuste et interpretable, DL exploratoire.

### 6. Gestion trafic

- `near_traffic_light`.
- ISI : stress intersection/segment.
- Fiabilite : stabilite du temps de parcours.
- Comparaison Plan A / Plan B.

### 7. Application

- Montrer l'interface Streamlit.
- Choisir depart, arrivee, contexte.
- Montrer carte, recommandation, explication.
- Montrer dashboard superviseur.

### 8. Limites et perspectives

- Simulation plutot que capteurs reels.
- Perimetre limite.
- Pas un GPS complet.
- Perspectives : temps reel IoT, calibration terrain, optimisation dynamique.

## Ordre recommande des slides

1. Titre et contexte.
2. Probleme et objectifs.
3. Architecture globale.
4. Generation des donnees SUMO.
5. Enrichissement Phase 2.
6. Cible et prevention des fuites.
7. Benchmark modeles.
8. Lecture des resultats ML/DL.
9. Gestion trafic : ISI et fiabilite.
10. Application Streamlit.
11. Demo.
12. Limites.
13. Perspectives.
14. Conclusion.

## Demo simple et convaincante

### Scenario 1 : recommandation lisible

1. Lancer l'application.
2. Ouvrir l'onglet **Recommandation**.
3. Choisir deux points differents.
4. Choisir un contexte `moyen`, `08:00`.
5. Commenter la meteo `rain`, l'heure de pointe et le calendrier.
6. Cliquer sur **Recommander l'itineraire**.
7. Montrer le classement, le score, la fiabilite et l'ISI.
8. Ouvrir un detail route pour montrer les segments.

### Scenario 2 : supervision trafic

1. Aller dans **Dashboard superviseur**.
2. Montrer les KPI : segments pres de feux, ISI max, fiabilite moyenne.
3. Montrer le Top 5 segments critiques.
4. Montrer les intersections sous stress.
5. Montrer Plan A / Plan B et commenter le delta `timeLoss`.

## Ce qu'il faut dire pendant la demo

- "Ici, l'application ne montre pas seulement une prediction, elle explique la
  recommandation."
- "La fiabilite permet de distinguer une route rapide mais instable d'une route
  legerement moins rapide mais plus reguliere."
- "L'ISI donne une lecture superviseur : quels segments ou intersections sont a
  surveiller."
- "Le contexte utilise par le modele est visible : heure, meteo et calendrier."

## Ce qu'il faut eviter

- Ne pas presenter l'application comme un GPS industriel complet.
- Ne pas dire que les donnees viennent de capteurs reels.
- Ne pas promettre une optimisation temps reel des feux.
- Ne pas cacher que les modeles DL restent exploratoires.

## Conclusion orale courte

Le projet valide une chaine complete : simulation SUMO, dataset enrichi,
prediction ML/DL, indicateurs de gestion trafic et application interactive. Il
est realiste pour un PFA car il est demonstrable, explicable et honnete sur ses
limites.
