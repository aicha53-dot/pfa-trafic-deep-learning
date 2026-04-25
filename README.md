# Prediction et Gestion intelligente du Trafic Routier par Deep Learning

## Description du projet

Ce projet PFA vise a predire le niveau de trafic routier et a preparer une logique de recommandation d'itineraire plus intelligent pour l'utilisateur. Le pipeline s'appuie sur SUMO, OpenStreetMap, la generation de scenarios de circulation, la construction de datasets exploitables et l'entrainement de modeles de machine learning.

L'objectif pratique est de permettre a l'equipe de passer rapidement de donnees de simulation vers un modele capable d'estimer la congestion, puis vers une application capable de proposer un itineraire plus adapte selon l'etat du trafic.

## Membres de l'equipe

- Aicha
- Malak

## Travail deja realise

- Choix d'un perimetre de simulation a partir de donnees OpenStreetMap.
- Generation de scenarios SUMO pour representer plusieurs niveaux de trafic.
- Ajustement du parametre `period=60` pour controler la frequence de generation des vehicules.
- Execution des simulations depuis le terminal.
- Generation des fichiers `edgeData` par scenario.
- Conversion des sorties XML vers CSV.
- Creation de trois scenarios : faible, moyen et fort.
- Fusion des datasets de scenarios dans un dataset commun.
- Enrichissement du dataset avec des variables temporelles et contextuelles.
- Creation de la variable cible `congestion_level`.
- Preparation d'un dataset encode pour le modele.
- Entrainement d'un premier modele Random Forest.
- Identification d'une fuite d'information liee aux colonnes qui revelaient directement le scenario.
- Entrainement d'un modele plus propre, puis d'un modele base uniquement sur les variables trafic.

## Structure du depot

```text
.
├── data/
│   └── processed/                  # CSV finaux partages via Git LFS
├── models/                         # Modeles entraines partages via Git LFS
├── docs/                           # Livrables ou documents du projet si ajoutes
├── fusion_phase2.py                # Fusion des scenarios faible/moyen/fort
├── enrich_phase2.py                # Enrichissement temporel et contextuel
├── target_phase2.py                # Creation de la cible congestion_level
├── prepare_model_data.py           # Nettoyage et encodage pour le ML
├── train_model.py                  # Premier modele avec fuite d'information
├── train_model_clean.py            # Modele nettoye sans scenario_type
├── train_model_traffic_only.py     # Modele base sur variables trafic
├── requirements.txt
└── README.md
```

Les dossiers bruts `2026-...` ne sont pas versionnes automatiquement. Ils contiennent les sorties de simulation SUMO, les fichiers OSM/SUMO, les `edgeData`, les `tripinfos` et les scripts de conversion propres a chaque simulation. Ils sont utiles pour refaire tout le pipeline depuis SUMO, mais ils sont volumineux et regenerables. Les CSV finaux sont fournis pour eviter a Malak de relancer toutes les simulations.

## Datasets inclus

Les datasets finaux sont dans `data/processed/` et sont suivis avec Git LFS :

- `dataset_traffic_phase2.csv` : dataset fusionne des scenarios faible, moyen et fort.
- `dataset_traffic_phase2_enriched.csv` : dataset enrichi avec variables temporelles et contextuelles.
- `dataset_traffic_phase2_ready.csv` : dataset avec la cible `congestion_level`.
- `dataset_traffic_model_ready.csv` : dataset final encode et pret pour l'entrainement ML.

Ces fichiers sont inclus pour que Malak puisse cloner le depot, recuperer les donnees finales et reprendre directement l'analyse ou la modelisation sans refaire les simulations SUMO.

Si Git LFS est utilise, installer Git LFS avant le clone ou lancer ensuite :

```bash
git lfs install
git lfs pull
```

## Modeles inclus

Les modeles entraines sont dans `models/` et suivis avec Git LFS :

- `traffic_model_random_forest.pkl`
- `traffic_model_random_forest_clean.pkl`
- `traffic_model_random_forest_traffic_only.pkl`

Le modele `traffic_model_random_forest_traffic_only.pkl` est volumineux et doit rester en Git LFS.

## Scripts principaux

- `fusion_phase2.py` : lit les CSV bruts des trois simulations et les fusionne en `dataset_traffic_phase2.csv`.
- `enrich_phase2.py` : ajoute les colonnes `hour_of_day`, `minute_of_hour`, `is_peak_hour`, `day_type`, `is_weekend`, `is_holiday` et `weather_condition`.
- `target_phase2.py` : transforme les scenarios en cible numerique `congestion_level` avec faible = 0, moyen = 1, fort = 2.
- `prepare_model_data.py` : remplace les valeurs manquantes numeriques, encode les variables categorielles et cree le dataset pret pour le modele.
- `train_model.py` : entraine un premier Random Forest, mais conserve des colonnes qui revelent le scenario.
- `train_model_clean.py` : supprime les colonnes `scenario_type_*` pour reduire la fuite d'information.
- `train_model_traffic_only.py` : entraine un modele plus rigoureux en gardant uniquement les variables liees au trafic.

## Resultats actuels

Un premier modele a obtenu une accuracy de 100 %, mais ce resultat etait cause par une fuite d'information : certaines colonnes encodees indiquaient directement le scenario de simulation.

Un modele plus rigoureux a ensuite ete entraine en supprimant les colonnes de scenario. Le modele le plus pertinent actuellement est celui base uniquement sur les variables trafic, avec une accuracy realiste autour de 56 %. Ce score est plus credible et sert de base de travail pour les prochaines ameliorations.

## Reproductibilite

Installer les dependances :

```bash
pip install -r requirements.txt
```

Pour reprendre directement le travail sans relancer SUMO :

```bash
python train_model_traffic_only.py
```

Pour relancer le pipeline a partir des CSV bruts SUMO, remettre les dossiers de simulation `2026-...` a la racine du projet, puis executer :

```bash
python fusion_phase2.py
python enrich_phase2.py
python target_phase2.py
python prepare_model_data.py
python train_model_traffic_only.py
```

Pour refaire les simulations depuis zero, regenerer les scenarios SUMO avec les fichiers OpenStreetMap et les configurations SUMO, relancer les simulations, exporter les `edgeData`, convertir les XML en CSV, puis reprendre le pipeline ci-dessus.

## Collaboration

La collaboratrice GitHub a ajouter est `malak-unix`. Elle doit avoir acces au depot et aux fichiers suivis avec Git LFS pour pouvoir travailler directement sur les donnees finales, les scripts et les modeles.

## Ce qu'il reste a faire

- Ameliorer le modele et comparer plusieurs approches.
- Tester XGBoost, LightGBM, Gradient Boosting et d'autres modeles supervises.
- Redefinir une cible plus realiste a partir de `density`, `speed`, `occupancy`, `waitingTime` et `timeLoss`.
- Enrichir davantage le dataset avec de vraies donnees meteo, les week-ends, jours feries et evenements speciaux.
- Integrer la logique de recommandation d'itineraire.
- Proposer plusieurs routes alternatives et les comparer selon temps, congestion, distance et fiabilite.
- Creer des visualisations et cartes de congestion.
- Developper une interface web simple pour tester le systeme.
- Automatiser tout le pipeline de generation, preparation, entrainement et evaluation.
- Documenter clairement les limites du projet et les hypotheses de simulation.
- Preparer les livrables et la soutenance finale.

## Pistes concretes pour exceller

- Integrer une API meteo ou un historique meteo local afin de remplacer la variable `weather_condition` actuellement simplifiee.
- Ajouter les jours feries, week-ends, horaires d'ecole, evenements sportifs ou pics urbains.
- Construire une cible de congestion composite au lieu de dependre uniquement du type de scenario.
- Evaluer XGBoost, LightGBM et Gradient Boosting avec validation croisee.
- Ajouter des matrices de confusion, courbes de performance et analyses d'importance des variables.
- Creer une carte de congestion avec couleurs par niveau de trafic.
- Construire un moteur de recommandation multi-criteres : temps estime, distance, densite, vitesse moyenne, attente et risque de congestion.
- Developper une interface web simple pour charger un point de depart et une destination.
- Automatiser le pipeline avec un script unique ou un notebook de demonstration.
- Mieux expliquer les limites : donnees simulees, cible derivee, absence de vraie meteo et absence de donnees temps reel.
