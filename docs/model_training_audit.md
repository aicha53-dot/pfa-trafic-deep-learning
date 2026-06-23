# Model Training Audit

## Sources Audited

- `scripts/modeling/`
- `models/best_model_metadata.json`
- `docs/metrics/`
- `archive/old_models/`

## Target

All models predict:

```text
congestion_level_v2
```

Classes:

- `0`: fluid;
- `1`: moderate congestion;
- `2`: strong congestion.

## Random Forest

**Role:** robust tabular baseline and final active Colab model family.

**How it works:** a Random Forest trains many decision trees on different random
subsamples/features and combines their votes.

**Phase 3 script:** `scripts/modeling/train_tabular_models_phase3.py`.

**Phase 3 parameters:**

- `n_estimators=100`
- `random_state=42`
- `n_jobs=-1`
- stratified sample about `100,000` rows per class
- train/test split `test_size=0.2`

**Phase 3 result:**

- accuracy `0.9158819313655228`
- F1 macro `0.9158611519546845`

**Active Colab model:**

- file: `models/best_model.joblib`
- name: `random_forest_light`
- training rows: `50000`
- accuracy: `0.9996`
- F1 macro: `0.9995452650668546`

**Advantages:** strong on tabular data, stable, interpretable via feature
importance, easy to export with joblib.

**Limitations:** does not model temporal sequence naturally unless lag features
are added. Very high scores should be interpreted carefully because the target is
engineered from SUMO variables.

## Gradient Boosting / HistGradientBoosting

**Role:** tabular benchmark.

**Phase 3 model:** `GradientBoostingClassifier(random_state=42)`.

**Phase 3 result:**

- accuracy `0.9346`
- F1 macro `0.9345`

**Colab metadata also reports:** `hist_gradient_boosting` with accuracy
`0.9993` and F1 macro `0.999204259105892`.

**How it works:** boosting builds trees sequentially; each new tree tries to
correct mistakes from previous trees.

**Advantage:** often very strong for structured/tabular data.

**Limitation:** can be slower or more sensitive to settings than Random Forest.

## LSTM

**Role:** exploratory Deep Learning temporal model.

**Script:** `scripts/modeling/train_sequence_models_phase3.py`.

**Sequence source:** `data/processed/dataset_traffic_phase2_v3_lag_clean.csv`.

**Archived sequence file:** `archive/old_data/lstm_sequences_v1.npz`.

**Window size:** `5`.

**Features used by sequence script:** 19 traffic/context features including
`traveltime`, `density`, `waitingTime`, `timeLoss`, `speed`,
`speedRelative`, `hour_of_day`, `is_public_holiday`, `is_weekend`.

**Result:**

- accuracy `0.8136811680130438`
- F1 macro `0.8103149798057622`

**Why tested:** traffic is temporal. LSTM can learn ordered changes without
manual lag columns.

**Limitation:** in this project, tabular models performed better. The LSTM is a
scientific exploration, not the final operational model.

## BiLSTM + Attention

**Role:** more advanced temporal benchmark.

**How it works:** a bidirectional LSTM reads sequence information in both
directions, and attention learns which time steps matter most.

**Result documented:** accuracy `0.7986`, F1 macro `0.7991`.

**Limitation:** did not outperform tabular models in this version.

## Train/Test Split and Metrics

**Train/test split:** Phase 3 tabular uses stratified `train_test_split` with
`test_size=0.2` and `random_state=42`.

**Accuracy:** percentage of total correct predictions.

**F1 macro:** average F1 across classes, treating all classes equally. It is
important when classes are balanced or when each class matters.

**Classification report:** precision, recall and F1 by class.

**Confusion matrix:** shows which classes are confused with others.

## Checkpoints and Saved Files

Historical artifacts are archived:

```text
archive/old_models/
```

Active artifacts are:

```text
models/best_model.joblib
models/best_model_metadata.json
```

The metadata is essential because it stores:

- active model name;
- model file;
- exact feature order;
- target column;
- metrics;
- training rows;
- comparison results.

## Why the Newest Model Is Not Always Automatically the Best

A newer model can be smaller, easier to integrate or more compatible with the
application, but model choice should depend on validation metrics, stability,
feature compatibility and deployment constraints. In this project, the active
model is selected through `best_model_metadata.json`, not by guessing from file
names.

## Scikit-Learn Version Warning

Observed warning:

```text
Trying to unpickle estimator ... from version 1.6.1 when using version 1.8.0
```

Meaning: the model was trained with scikit-learn `1.6.1` and loaded with
scikit-learn `1.8.0`. It does not currently block the app because
`edge_predictor.py` patches older sklearn objects for inference, but the clean
fix is to use consistent package versions in `requirements.txt` or retrain/export
with the same version used locally.
