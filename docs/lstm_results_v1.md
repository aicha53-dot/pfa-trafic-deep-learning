# Resultats LSTM v1

Date : 2026-05-07

## Objectif

Cette etape entraine un premier prototype Deep Learning temporel de type LSTM a partir des sequences preparees dans :

```text
data/processed/lstm_sequences_v1.npz
```

Le but n'est pas encore d'obtenir le modele final, mais de verifier qu'une approche sequentielle est techniquement possible et methodologiquement propre.

## Choix technique

TensorFlow/Keras n'est pas disponible dans l'environnement actuel. Le projet utilise Python `3.13`, version pour laquelle TensorFlow peut poser des problemes de compatibilite sur Windows.

Le prototype LSTM v1 a donc ete entraine avec PyTorch, qui est disponible dans l'environnement :

```text
torch 2.11.0+cpu
```

Cela reste un vrai modele LSTM Deep Learning.

## Donnees utilisees

Fichier de sequences :

```text
data/processed/lstm_sequences_v1.npz
```

Shapes :

```text
X_seq : (720300, 5, 13)
y_seq : (720300,)
```

Chaque sequence contient 5 pas de temps et 13 variables.

## Variables d'entree

- `traveltime`
- `density`
- `occupancy`
- `waitingTime`
- `timeLoss`
- `speed`
- `speedRelative`
- `entered`
- `left`
- `flow`
- `hour_of_day`
- `minute_of_hour`
- `is_peak_hour`

## Cible

La cible predite est :

```text
congestion_level_v2
```

Elle correspond au niveau de congestion a l'instant suivant.

## Architecture du modele

Script :

```text
scripts/modeling/train_lstm_v1.py
```

Architecture :

- 1 couche LSTM
- hidden size : `32`
- dropout : `0.2`
- 1 couche dense cachee de taille `16`
- activation ReLU
- sortie lineaire vers 3 classes
- loss : CrossEntropyLoss
- optimiseur : Adam

## Hyperparametres

- epochs : `5`
- batch size : `2048`
- learning rate : `0.001`
- random state : `42`
- device : CPU

## Split

Les donnees ont ete separees en :

- train : `504210` sequences
- validation : `108045` sequences
- test : `108045` sequences

La separation utilise `stratify=y` pour conserver une repartition de classes coherente.

## Normalisation

La normalisation est faite avec `StandardScaler`.

Precaution importante :

```text
Le scaler est ajuste uniquement sur le train set.
```

Il est ensuite applique au validation set et au test set. Cela evite une fuite d'information depuis les donnees de validation/test.

Scaler sauvegarde :

```text
models/lstm_v1_scaler.pkl
```

## Resultats d'entrainement

Historique :

```text
docs/lstm_v1_history.json
```

Courbes :

```text
docs/figures/lstm_v1_loss.png
docs/figures/lstm_v1_accuracy.png
```

Evolution :

```text
Epoch 1/5 - train_loss=0.8128 train_acc=0.6307 val_loss=0.7144 val_acc=0.6820
Epoch 2/5 - train_loss=0.7132 train_acc=0.6842 val_loss=0.7026 val_acc=0.6898
Epoch 3/5 - train_loss=0.7041 train_acc=0.6885 val_loss=0.6952 val_acc=0.6893
Epoch 4/5 - train_loss=0.6985 train_acc=0.6906 val_loss=0.6891 val_acc=0.6927
Epoch 5/5 - train_loss=0.6936 train_acc=0.6915 val_loss=0.6850 val_acc=0.6934
```

## Performance sur test

Accuracy :

```text
0.6940534036743949
```

Classification report :

```text
              precision    recall  f1-score   support

           0       0.70      0.82      0.76     33976
           1       0.63      0.78      0.69     35958
           2       0.82      0.50      0.62     38111

    accuracy                           0.69    108045
   macro avg       0.71      0.70      0.69    108045
weighted avg       0.72      0.69      0.69    108045
```

Matrice de confusion :

```text
[[27950  2895  3131]
 [ 6940 27943  1075]
 [ 5172 13843 19096]]
```

## Artefacts sauvegardes

Modele :

```text
models/lstm_v1.pt
```

Scaler :

```text
models/lstm_v1_scaler.pkl
```

Metriques :

```text
docs/lstm_v1_metrics.json
```

## Comparaison avec la baseline Random Forest v2

Baseline tabulaire actuelle :

```text
models/best_random_forest_v2.pkl
```

Accuracy Random Forest v2 :

```text
0.7622 environ
```

Accuracy LSTM v1 :

```text
0.6941 environ
```

Le LSTM v1 ne bat pas la baseline Random Forest v2.

## Commentaire honnete

Le LSTM v1 apprend bien quelque chose : les courbes d'entrainement et validation progressent de maniere stable. Cependant, la performance reste inferieure a la Random Forest v2.

Cela peut s'expliquer par plusieurs facteurs :

- la fenetre temporelle de 5 pas est peut-etre trop courte ;
- le modele est volontairement simple ;
- les sequences sont issues de donnees simulees courtes et structurees ;
- la Random Forest exploite tres bien les relations tabulaires directes ;
- le split actuel est stratifie par sequence, mais pas encore par groupe temporel complet.

## Recommandation

Recommandation actuelle :

```text
Garder Random Forest v2 comme meilleur modele actuel.
```

Le LSTM doit rester une piste de recherche Deep Learning. La prochaine amelioration logique serait de tester un GRU ou un LSTM un peu mieux regle, avec :

- fenetre de 10 ou 15 pas ;
- split plus strict par scenario/segment ou par temps ;
- normalisation integree au pipeline ;
- early stopping ;
- comparaison avec GRU.

Pour le projet PFA, il est pertinent de conserver ce prototype comme preuve de demarche Deep Learning, tout en gardant Random Forest v2 comme modele principal pour la performance actuelle.
