# Explication finale du projet PFA

## 1. Vision generale

Le projet **Prediction et gestion intelligente du trafic routier** construit une
chaine complete autour du trafic urbain dans Rabat-Agdal :

1. simulation SUMO/OpenStreetMap ;
2. generation de donnees multi-heures ;
3. enrichissement meteo, temporel et calendrier ;
4. prediction de congestion ;
5. analyse de gestion trafic ;
6. recommandation d'itineraire ;
7. application Streamlit demonstrable.

L'objectif n'est pas seulement de predire une classe de congestion. Le but est
de transformer cette prediction en aide a la decision : choisir une route et
surveiller les segments critiques.

## 2. Phase 1 - Base SUMO multi-heures

La Phase 1 a valide une base de trafic construite a partir de simulations SUMO.

Perimetre :

```text
Rabat-Agdal
```

Runs valides :

- 18 sorties `edgeData` ;
- 3 scenarios : `faible`, `moyen`, `fort` ;
- 6 heures : `07:00`, `08:00`, `12:00`, `17:00`, `18:00`, `22:00`.

La Phase 1 a aussi valide :

- anti-fuite ;
- politique NaN ;
- dictionnaire de donnees ;
- reconstruction du pipeline ;
- dataset final avec six valeurs distinctes de `hour_of_day`.

## 3. Phase 2 - Enrichissement des donnees

La Phase 2 ajoute de la variabilite contextuelle.

Meteo simulee :

- `clear` ;
- `rain` ;
- `fog`.

Features temporelles :

- `hour_sin` ;
- `hour_cos` ;
- `rush_intensity` ;
- `speed_drop_ratio`.

Calendrier :

- `is_public_holiday` ;
- `is_weekend`.

Le calendrier est adapte au Maroc. La variable Ramadan n'a pas ete ajoutee
artificiellement, afin de conserver une base defendable.

## 4. Phase 3 - Modeles

La cible est :

```text
congestion_level_v2
```

Classes :

- `0` : fluide ;
- `1` : congestion moderee ;
- `2` : congestion forte.

La comparaison Phase 3 porte sur quatre modeles :

| Modele | Accuracy | F1 macro | Role |
|---|---:|---:|---|
| Random Forest v2 | 0.9159 | 0.9159 | baseline robuste |
| Gradient Boosting v2 | 0.9346 | 0.9345 | meilleur score Phase 3 |
| LSTM v1 | 0.8137 | 0.8103 | Deep Learning temporel |
| BiLSTM + Attention | 0.7986 | 0.7991 | DL avance exploratoire |

Message a donner : les modeles tabulaires sont les plus performants dans cette
version. Le Deep Learning reste pertinent pour montrer une demarche temporelle,
mais il n'est pas le choix operationnel principal a ce stade.

## 5. Phase 4 - Gestion du trafic

La Phase 4 renforce la dimension "gestion intelligente".

Indicateurs ajoutes :

- `near_traffic_light` ;
- `intersection_stress_index` ;
- `reliability_score`.

L'ISI est base sur :

- `waitingTime` ;
- `timeLoss` ;
- `density`.

La fiabilite est basee sur la variabilite du `traveltime`. Elle permet
d'expliquer qu'une route rapide en moyenne peut etre moins interessante si elle
est instable.

Une comparaison Plan A / Plan B des feux a ete executee sur un run
representatif. Elle montre comment le projet peut evaluer l'effet d'un changement
de plan de feux sur des metriques comme `timeLoss`.

## 6. Phase 5 - Application Streamlit

Point d'entree :

```text
app/streamlit_app.py
```

L'application contient :

- une vue generale ;
- une page de recommandation ;
- un dashboard superviseur.

La recommandation affiche :

- route conseillee ;
- score global ;
- congestion moyenne ;
- fiabilite ;
- ISI ;
- detail par segment ;
- explication automatique.

Le dashboard superviseur affiche :

- segments critiques ;
- intersections sous stress ;
- ISI ;
- fiabilite ;
- comparaison Plan A / Plan B.

Le contexte est visible :

- heure ;
- meteo ;
- date ;
- heure de pointe ;
- jour ferie ;
- weekend.

## 7. Architecture finale

```text
app/                  application Streamlit
data/final/           dataset principal modele
data/processed/       datasets intermediaires, sequences, sorties gestion trafic
data/raw/sumo_runs/   runs SUMO et reseau
models/               modeles entraines
scripts/              pipeline, modelisation, gestion trafic
docs/                 documentation finale
tests/                tests applicatifs
```

Fichiers essentiels :

```text
data/final/traffic_congestion_model_dataset_v2.csv
data/processed/dataset_traffic_phase2_v3_lag_clean.csv
data/processed/lstm_sequences_v1.npz
data/processed/edge_traffic_management_metrics.csv
models/gradient_boosting_v2_phase3.pkl
models/random_forest_v2_phase3.pkl
models/lstm_v1_phase3.pt
models/bilstm_attention_phase3.pt
app/streamlit_app.py
app/domain/route_recommender.py
```

## 8. Forces du projet

- Chaine complete de donnees a application.
- Simulations SUMO exploitables.
- Dataset enrichi et anti-fuite.
- Benchmark ML/DL clair.
- Indicateurs de gestion trafic.
- Application interactive.
- Documentation soutenance.

## 9. Limites

- Donnees simulees et non capteurs reels.
- Perimetre limite a Rabat-Agdal.
- Recommandation pas equivalente a un GPS complet.
- Poids du score de route non calibres terrain.
- DL encore exploratoire.

## 10. Conclusion

Le projet est presentable comme une preuve de concept complete : il simule,
prepare, predit, compare, analyse, recommande et visualise. La valeur principale
est la coherence de la chaine technique et la capacite a expliquer les decisions
produites par l'application.
