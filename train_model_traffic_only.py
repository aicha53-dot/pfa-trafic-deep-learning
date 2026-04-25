import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib

ROOT_DIR = Path(__file__).resolve().parent
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"
MODEL_DIR = ROOT_DIR / "models"

# =========================
# 1) Charger les données
# =========================
input_file = PROCESSED_DATA_DIR / "dataset_traffic_model_ready.csv"
MODEL_DIR.mkdir(parents=True, exist_ok=True)
model_file = MODEL_DIR / "traffic_model_random_forest_traffic_only.pkl"

df = pd.read_csv(input_file)

# =========================
# 2) Enlever toutes les colonnes qui révèlent le scénario
# =========================
drop_cols = [
    "congestion_level",
    "scenario_type_faible",
    "scenario_type_moyen",
    "scenario_type_fort",
    "day_type_weekday",
    "day_type_weekday_peak",
    "day_type_weekend_or_lightday",
    "is_weekend",
    "is_holiday",
    "weather_condition_clear"
]

feature_cols = [c for c in df.columns if c not in drop_cols]

X = df[feature_cols]
y = df["congestion_level"]

# =========================
# 3) Train / Test split
# =========================
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# =========================
# 4) Modèle
# =========================
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

# =========================
# 5) Évaluation
# =========================
y_pred = model.predict(X_test)

print("Features utilisées :")
print(feature_cols)

print("\nAccuracy :", accuracy_score(y_test, y_pred))
print("\nClassification report :")
print(classification_report(y_test, y_pred))

print("\nConfusion matrix :")
print(confusion_matrix(y_test, y_pred))

feature_importances = pd.Series(
    model.feature_importances_,
    index=X.columns
).sort_values(ascending=False)

print("\nTop 15 variables les plus importantes :")
print(feature_importances.head(15))

joblib.dump(model, model_file)
print("\nModèle sauvegardé dans :", model_file)
