from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split


ROOT_DIR = Path(__file__).resolve().parents[2]
FINAL_DATA_DIR = ROOT_DIR / "data" / "final"
MODELS_DIR = ROOT_DIR / "models"

input_file = FINAL_DATA_DIR / "traffic_congestion_model_dataset_v2.csv"
model_file = MODELS_DIR / "best_random_forest_v2.pkl"

df = pd.read_csv(input_file)

X = df.drop(columns=["congestion_level_v2"])
y = df["congestion_level_v2"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y,
)

model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print("Accuracy :", accuracy)
print("\nClassification report :")
print(classification_report(y_test, y_pred))
print("\nConfusion matrix :")
print(confusion_matrix(y_test, y_pred))

feature_importances = pd.Series(model.feature_importances_, index=X.columns).sort_values(
    ascending=False
)
print("\nTop 15 variables les plus importantes :")
print(feature_importances.head(15))

MODELS_DIR.mkdir(parents=True, exist_ok=True)
joblib.dump(model, model_file)
print("\nModele sauvegarde dans :", model_file)
