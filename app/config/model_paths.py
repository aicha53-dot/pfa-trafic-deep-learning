from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = BASE_DIR / "models" / "best_model.joblib"
MODEL_METADATA_PATH = BASE_DIR / "models" / "best_model_metadata.json"
