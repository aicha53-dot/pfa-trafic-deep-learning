from pathlib import Path
import json

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split


ROOT_DIR = Path(__file__).resolve().parents[2]
FINAL_DATA_DIR = ROOT_DIR / "data" / "final"
MODELS_DIR = ROOT_DIR / "models"
DOCS_DIR = ROOT_DIR / "docs"
FIGURES_DIR = DOCS_DIR / "figures"

INPUT_FILE = FINAL_DATA_DIR / "traffic_congestion_model_dataset_v2.csv"
TARGET_COL = "congestion_level_v2"
RANDOM_STATE = 42
CHUNK_SIZE = 1_000_000
SAMPLE_PER_CLASS = 100_000
TEST_SIZE = 0.2


def get_columns():
    columns = pd.read_csv(INPUT_FILE, nrows=0).columns.tolist()
    if TARGET_COL not in columns:
        raise ValueError(f"Colonne cible absente : {TARGET_COL}")
    return columns


def count_classes():
    counts = pd.Series(dtype="int64")
    for chunk in pd.read_csv(INPUT_FILE, usecols=[TARGET_COL], chunksize=CHUNK_SIZE):
        counts = counts.add(chunk[TARGET_COL].value_counts(), fill_value=0)
    return counts.astype(int).sort_index()


def load_stratified_sample(columns, class_counts):
    rng = np.random.default_rng(RANDOM_STATE)
    sampled = []
    sample_probability = {
        int(label): min(1.0, SAMPLE_PER_CLASS / count)
        for label, count in class_counts.items()
    }

    for chunk in pd.read_csv(INPUT_FILE, usecols=columns, chunksize=CHUNK_SIZE):
        parts = []
        for label, probability in sample_probability.items():
            group = chunk[chunk[TARGET_COL] == label]
            if group.empty:
                continue
            keep_count = int(round(len(group) * probability))
            if keep_count <= 0:
                continue
            keep_count = min(keep_count, len(group))
            positions = rng.choice(len(group), size=keep_count, replace=False)
            parts.append(group.iloc[positions])
        if parts:
            sampled.append(pd.concat(parts, ignore_index=True))

    sample = pd.concat(sampled, ignore_index=True)
    balanced = []
    for label in sorted(sample[TARGET_COL].unique()):
        group = sample[sample[TARGET_COL] == label]
        if len(group) > SAMPLE_PER_CLASS:
            group = group.sample(n=SAMPLE_PER_CLASS, random_state=RANDOM_STATE)
        balanced.append(group)
    sample = pd.concat(balanced, ignore_index=True)
    return sample.sample(frac=1.0, random_state=RANDOM_STATE).reset_index(drop=True)


def save_confusion_matrix_figure(matrix, labels, output_file, title):
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(6, 5))
    plt.imshow(matrix, interpolation="nearest", cmap="Blues")
    plt.title(title)
    plt.colorbar()
    ticks = np.arange(len(labels))
    plt.xticks(ticks, labels)
    plt.yticks(ticks, labels)
    plt.xlabel("Predicted")
    plt.ylabel("True")

    threshold = matrix.max() / 2
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            plt.text(
                j,
                i,
                str(matrix[i, j]),
                ha="center",
                va="center",
                color="white" if matrix[i, j] > threshold else "black",
            )
    plt.tight_layout()
    plt.savefig(output_file, dpi=150)
    plt.close()


def save_feature_importances(model, feature_names, model_slug):
    importances = pd.Series(model.feature_importances_, index=feature_names).sort_values(
        ascending=False
    )
    csv_file = DOCS_DIR / f"{model_slug}_feature_importances.csv"
    figure_file = FIGURES_DIR / f"{model_slug}_feature_importances.png"
    importances.to_csv(csv_file, header=["importance"])

    top = importances.head(15).sort_values()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(8, 6))
    top.plot(kind="barh")
    plt.xlabel("Importance")
    plt.title(f"{model_slug} - top feature importances")
    plt.tight_layout()
    plt.savefig(figure_file, dpi=150)
    plt.close()
    return csv_file, figure_file, importances.head(15).to_dict()


def evaluate_model(name, slug, model, x_train, x_test, y_train, y_test, feature_names, sample_rows, class_counts):
    model.fit(x_train, y_train)
    y_pred = model.predict(x_test)

    accuracy = accuracy_score(y_test, y_pred)
    f1_macro = f1_score(y_test, y_pred, average="macro")
    report = classification_report(y_test, y_pred, output_dict=True)
    report_text = classification_report(y_test, y_pred)
    matrix = confusion_matrix(y_test, y_pred)

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    model_file = MODELS_DIR / f"{slug}.pkl"
    metrics_file = DOCS_DIR / f"{slug}_metrics.json"
    matrix_figure = FIGURES_DIR / f"{slug}_confusion_matrix.png"
    joblib.dump(model, model_file)
    save_confusion_matrix_figure(matrix, labels=[0, 1, 2], output_file=matrix_figure, title=name)
    importance_csv, importance_figure, top_importances = save_feature_importances(
        model, feature_names, slug
    )

    metrics = {
        "model_name": name,
        "model_file": str(model_file.relative_to(ROOT_DIR)),
        "dataset": str(INPUT_FILE.relative_to(ROOT_DIR)),
        "full_class_counts": {str(k): int(v) for k, v in class_counts.items()},
        "sample_rows": int(sample_rows),
        "train_rows": int(len(y_train)),
        "test_rows": int(len(y_test)),
        "test_size": TEST_SIZE,
        "random_state": RANDOM_STATE,
        "accuracy": float(accuracy),
        "f1_macro": float(f1_macro),
        "classification_report": report,
        "confusion_matrix": matrix.tolist(),
        "feature_count": int(len(feature_names)),
        "feature_names": feature_names,
        "top_feature_importances": top_importances,
        "confusion_matrix_figure": str(matrix_figure.relative_to(ROOT_DIR)),
        "feature_importances_csv": str(importance_csv.relative_to(ROOT_DIR)),
        "feature_importances_figure": str(importance_figure.relative_to(ROOT_DIR)),
    }
    metrics_file.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print(f"\n{name}")
    print("Accuracy :", accuracy)
    print("F1 macro :", f1_macro)
    print("\nClassification report:")
    print(report_text)
    print("\nConfusion matrix:")
    print(matrix)
    print("Modele sauvegarde :", model_file)
    print("Metriques :", metrics_file)
    return metrics


def main():
    columns = get_columns()
    class_counts = count_classes()
    print("Class counts complets :")
    print(class_counts)

    sample = load_stratified_sample(columns, class_counts)
    feature_names = [col for col in columns if col != TARGET_COL]
    x = sample[feature_names]
    y = sample[TARGET_COL]
    print("Echantillon utilise :")
    print(y.value_counts().sort_index())

    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y,
    )

    rf_metrics = evaluate_model(
        name="Random Forest v2 Phase 3",
        slug="random_forest_v2_phase3",
        model=RandomForestClassifier(n_estimators=100, random_state=RANDOM_STATE, n_jobs=-1),
        x_train=x_train,
        x_test=x_test,
        y_train=y_train,
        y_test=y_test,
        feature_names=feature_names,
        sample_rows=len(sample),
        class_counts=class_counts,
    )

    gb_metrics = evaluate_model(
        name="Gradient Boosting v2 Phase 3",
        slug="gradient_boosting_v2_phase3",
        model=GradientBoostingClassifier(random_state=RANDOM_STATE),
        x_train=x_train,
        x_test=x_test,
        y_train=y_train,
        y_test=y_test,
        feature_names=feature_names,
        sample_rows=len(sample),
        class_counts=class_counts,
    )

    benchmark_file = DOCS_DIR / "phase3_tabular_benchmark.json"
    benchmark_file.write_text(
        json.dumps(
            {
                "dataset": str(INPUT_FILE.relative_to(ROOT_DIR)),
                "sample_per_class": SAMPLE_PER_CLASS,
                "models": [rf_metrics, gb_metrics],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print("\nBenchmark tabulaire sauvegarde :", benchmark_file)


if __name__ == "__main__":
    main()
