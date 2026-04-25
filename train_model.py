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
model_file = MODEL_DIR / "traffic_model_random_forest.pkl"

df = pd.read_csv(input_file)

# =========================
# 2) Définir X et y
# =========================
X = df.drop(columns=["congestion_level"])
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
# 4) Créer et entraîner le modèle
# =========================
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

# =========================
# 5) Prédictions
# =========================
y_pred = model.predict(X_test)

# =========================
# 6) Évaluation
# =========================
accuracy = accuracy_score(y_test, y_pred)

print("Accuracy :", accuracy)
print("\nClassification report :")
print(classification_report(y_test, y_pred))

print("\nConfusion matrix :")
print(confusion_matrix(y_test, y_pred))

# =========================
# 7) Sauvegarder le modèle
# =========================
joblib.dump(model, model_file)
print("\nModèle sauvegardé dans :", model_file)
