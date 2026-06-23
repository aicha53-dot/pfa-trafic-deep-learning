# Phase 4 - Comparaison Plan A / Plan B des feux

Comparaison exploratoire executee sur le run leger `phase1_07_faible`.

Plan B : les phases vertes statiques des 34 feux SUMO sont allongees de 10 %, les phases jaunes/rouges restent inchangees.

Cette comparaison est volontairement limitee : elle prouve la faisabilite technique sans relancer toute la campagne SUMO.

## Resultats moyens

| plan | rows | traveltime_mean | waitingTime_mean | timeLoss_mean | density_mean |
| --- | --- | --- | --- | --- | --- |
| Plan A - actuel | 1517040 | 5.945659 | 0.749381 | 1.115716 | 0.676953 |
| Plan B - green +10% | 1452360 | 4.267401 | 0.580811 | 0.936136 | 0.638548 |

## Delta Plan B - Plan A

| metric | 0 |
| --- | --- |
| traveltime_mean | -1.678259 |
| waitingTime_mean | -0.168570 |
| timeLoss_mean | -0.179580 |
| density_mean | -0.038405 |

Un delta negatif sur `timeLoss_mean` ou `waitingTime_mean` indiquerait une amelioration moyenne sur ce run representatif.
