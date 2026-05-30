# Documentation du projet

Ce dossier contient la documentation active du projet PFA : explication globale,
comparaison des modeles, documentation LSTM, design de recommandation, resultats
et figures.

## Lire en premier

Pour comprendre rapidement le projet, lire dans cet ordre :

1. `final_project_explanation.md` : vision globale et histoire complete du projet.
2. `model_comparison_v2.md` : comparaison Random Forest v2 / Gradient Boosting v2.
3. `route_recommendation_design.md` : logique du moteur de recommandation.
4. `lstm_results_v1.md` : resultats du prototype Deep Learning.
5. `lstm_preparation_v1.md` : preparation des sequences LSTM.

## Documents essentiels

| Document | Role |
|---|---|
| `final_project_explanation.md` | Document principal pour comprendre et presenter le projet |
| `model_comparison_v2.md` | Justifie le choix de Random Forest v2 comme modele principal |
| `route_recommendation_design.md` | Explique le scoring et la recommandation d'itineraire |
| `lstm_results_v1.md` | Explique les resultats du LSTM v1 |
| `lstm_preparation_v1.md` | Explique la construction des sequences temporelles |

## Documents techniques

| Document | Role |
|---|---|
| `lstm_v1_metrics.json` | Metriques detaillees du LSTM v1 |
| `lstm_v1_history.json` | Historique train/validation du LSTM v1 |
| `figures/lstm_v1_loss.png` | Courbe de loss du LSTM |
| `figures/lstm_v1_accuracy.png` | Courbe d'accuracy du LSTM |

## Documents secondaires

| Document | Role |
|---|---|
| `final_cleanup_report.md` | Rapport de nettoyage et d'organisation du projet |

Ce document est utile pour comprendre l'organisation, mais il n'est pas le
support principal de soutenance.

## Documents historiques

Les documents d'evolution ancienne ont ete sortis de la version active du projet.
Ils sont conserves dans une sauvegarde locale externe non versionnee.

Ils servent a conserver la trace des versions successives de l'application et
des corrections :

- `audit_reorganisation.md`
- `streamlit_app_v1.md`
- `streamlit_map_v1.md`
- `streamlit_routes_map_v2.md`
- `realistic_routes_v2.md`
- `segment_coloring_v3.md`
- `route_scoring_v4.md`
- `contextual_routing_v5.md`
- `coherence_fix_v6.md`

Ils ne sont pas necessaires pour lancer ou comprendre la version active, mais
ils sont utiles pour retracer l'evolution du travail.

## Note sur la structure actuelle de `app/`

Apres nettoyage, la logique applicative est organisee par conteneurs :

```text
app/config/       # contexte, points geographiques, features modele
app/data_access/  # acces dataset et prediction par edge
app/domain/       # scoring et recommandation
app/routing/      # routes candidates et reseau SUMO
app/ui/           # interface Streamlit et carte
```

Le point d'entree de l'application reste :

```text
app/streamlit_app.py
```

## Suggestion future

Un document court `docs/soutenance_summary.md` pourrait etre ajoute plus tard
pour preparer l'oral : probleme, pipeline, modeles, resultats, demonstration,
limites et messages cles.
