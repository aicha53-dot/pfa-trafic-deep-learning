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
model_file = MODEL_DIR / "traffic_model_random_forest_clean.pkl"

df = pd.read_csv(input_file)

# =========================
# 2) Supprimer les colonnes qui causent la fuite
# =========================
leakage_cols = [
    "scenario_type_faible",
    "scenario_type_moyen",
    "scenario_type_fort"
]

df = df.drop(columns=leakage_cols, errors="ignore")

# =========================
# 3) Définir X et y
# =========================
X = df.drop(columns=["congestion_level"])
y = df["congestion_level"]

# =========================
# 4) Train / Test split
# =========================
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# =========================
# 5) Créer et entraîner le modèle
# =========================
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

# =========================
# 6) Prédictions
# =========================
y_pred = model.predict(X_test)

# =========================
# 7) Évaluation
# =========================
accuracy = accuracy_score(y_test, y_pred)

print("Accuracy :", accuracy)
print("\nClassification report :")
print(classification_report(y_test, y_pred))

print("\nConfusion matrix :")
print(confusion_matrix(y_test, y_pred))

# =========================
# 8) Importance des variables
# =========================
feature_importances = pd.Series(
    model.feature_importances_,
    index=X.columns
).sort_values(ascending=False)

print("\nTop 15 variables les plus importantes :")
print(feature_importances.head(15))

# =========================
# 9) Sauvegarder le modèle
# =========================
joblib.dump(model, model_file)
print("\nModèle sauvegardé dans :", model_file)
