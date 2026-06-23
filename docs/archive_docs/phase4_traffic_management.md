# Phase 4 - Gestion du trafic

## Donnees et reseau

- Reseau SUMO : `data\raw\sumo_runs\2026-04-25-09-15-50\osm.net.xml.gz`
- Dataset trafic : `data\processed\dataset_traffic_phase2_v3_lag_clean.csv`
- Edges analyses : `2940`
- Edges proches de feux : `205`
- Feux SUMO detectes : `34`

## near_traffic_light

`near_traffic_light` vaut 1 lorsqu un edge est entrant ou sortant d une connexion controlee par un TLS SUMO. La detection utilise `sumolib` sur `osm.net.xml.gz`.

Sortie : `data/processed/edge_traffic_light_features.csv`.

## Intersection Stress Index

Formule :

`ISI = 100 * (0.40 * waitingTime_norm + 0.35 * timeLoss_norm + 0.25 * density_norm)`

Les normalisations utilisent le quantile 95 % estime sur le dataset afin de limiter l effet des valeurs extremes.

Sorties :

- `data/processed/edge_traffic_management_metrics.csv`
- `data/processed/intersection_stress_index.csv`
- `data/processed/top_critical_traffic_segments.csv`

Top 5 edges critiques :

| edge_id | near_traffic_light | ISI | reliability_score |
|---|---:|---:|---:|
| `-1101929290#0` | 0 | 100.000 | 71.603 |
| `99722078#0` | 1 | 100.000 | 88.037 |
| `-1056990347` | 0 | 100.000 | 52.801 |
| `968202460#5` | 0 | 100.000 | 71.310 |
| `968202460#4` | 0 | 100.000 | 86.697 |

## Fiabilite d itineraire

La fiabilite est calculee au niveau edge a partir de la variabilite relative du `traveltime` :

`reliability_score = 100 * (1 - clipped(traveltime_cv / p95_traveltime_cv))`

Un score proche de 100 indique un temps de parcours plus stable. Cette mesure est maintenant exposee dans le payload des segments via `app/data_access/segment_metrics.py`, sans modifier le scoring de l application.

## Plan A vs Plan B des feux

Comparaison executee sur le run representatif `07_faible`.

Plan B : augmentation de 10 % des phases vertes statiques des 34 feux SUMO, phases jaunes et rouges inchangees.

| Metric | Delta Plan B - Plan A |
|---|---:|
| traveltime_mean | -1.678259 |
| waitingTime_mean | -0.168570 |
| timeLoss_mean | -0.179580 |
| density_mean | -0.038405 |

Sorties Plan A/B :

- `data/processed/traffic_light_plan_ab_comparison.csv`
- `docs/metrics/phase4_tls_plan_b_summary.md`

## Statut

Phase 4 validee : les indicateurs de gestion du trafic sont calcules, exportes et prepares pour integration metier sans toucher au dashboard final.
