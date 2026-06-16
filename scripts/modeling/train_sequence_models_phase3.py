from pathlib import Path
import json

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from torch import nn
from torch.utils.data import DataLoader, TensorDataset


ROOT_DIR = Path(__file__).resolve().parents[2]
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"
MODELS_DIR = ROOT_DIR / "models"
DOCS_DIR = ROOT_DIR / "docs"
FIGURES_DIR = DOCS_DIR / "figures"

SOURCE_FILE = PROCESSED_DATA_DIR / "dataset_traffic_phase2_v3_lag_clean.csv"
SEQUENCES_FILE = PROCESSED_DATA_DIR / "lstm_sequences_v1.npz"
TARGET_COL = "congestion_level_v2"
GROUP_COLS = ["scenario_type", "edge_id"]
TIME_COL = "interval_begin"
WINDOW_SIZE = 5
CHUNK_SIZE = 1_000_000
SAMPLE_PER_CLASS = 30_000
RANDOM_STATE = 42
TEST_SIZE = 0.15
VAL_SIZE = 0.15
BATCH_SIZE = 2048
EPOCHS = 3
LEARNING_RATE = 1e-3
HIDDEN_SIZE = 32
DROPOUT = 0.2

FEATURE_COLS = [
    "traveltime",
    "density",
    "occupancy",
    "waitingTime",
    "timeLoss",
    "speed",
    "speedRelative",
    "entered",
    "left",
    "flow",
    "hour_of_day",
    "minute_of_hour",
    "is_peak_hour",
    "hour_sin",
    "hour_cos",
    "rush_intensity",
    "speed_drop_ratio",
    "is_public_holiday",
    "is_weekend",
]


class LSTMClassifier(nn.Module):
    def __init__(self, input_size, hidden_size, num_classes, dropout):
        super().__init__()
        self.lstm = nn.LSTM(input_size=input_size, hidden_size=hidden_size, batch_first=True)
        self.dropout = nn.Dropout(dropout)
        self.hidden = nn.Linear(hidden_size, 16)
        self.relu = nn.ReLU()
        self.output = nn.Linear(16, num_classes)

    def forward(self, x):
        lstm_out, _ = self.lstm(x)
        last_step = lstm_out[:, -1, :]
        x = self.dropout(last_step)
        x = self.relu(self.hidden(x))
        return self.output(x)


class BiLSTMAttentionClassifier(nn.Module):
    def __init__(self, input_size, hidden_size, num_classes, dropout):
        super().__init__()
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            batch_first=True,
            bidirectional=True,
        )
        self.attention = nn.Linear(hidden_size * 2, 1)
        self.dropout = nn.Dropout(dropout)
        self.hidden = nn.Linear(hidden_size * 2, 32)
        self.relu = nn.ReLU()
        self.output = nn.Linear(32, num_classes)

    def forward(self, x):
        lstm_out, _ = self.lstm(x)
        attention_scores = self.attention(lstm_out).squeeze(-1)
        attention_weights = torch.softmax(attention_scores, dim=1).unsqueeze(-1)
        context = (lstm_out * attention_weights).sum(dim=1)
        x = self.dropout(context)
        x = self.relu(self.hidden(x))
        return self.output(x)


def validate_source():
    required = set(GROUP_COLS + [TIME_COL, TARGET_COL] + FEATURE_COLS)
    columns = set(pd.read_csv(SOURCE_FILE, nrows=0).columns)
    missing = sorted(required - columns)
    if missing:
        raise ValueError(f"Colonnes manquantes : {missing}")
    if not SEQUENCES_FILE.exists():
        raise FileNotFoundError(f"Sequences Phase 2 introuvables : {SEQUENCES_FILE}")


def iter_completed_groups():
    required_cols = GROUP_COLS + [TIME_COL, TARGET_COL] + FEATURE_COLS
    pending = None
    reader = pd.read_csv(
        SOURCE_FILE,
        usecols=required_cols,
        chunksize=CHUNK_SIZE,
        dtype={"scenario_type": "string", "edge_id": "string"},
    )

    for chunk in reader:
        if pending is not None:
            chunk = pd.concat([pending, chunk], ignore_index=True)
        last_key = tuple(chunk.iloc[-1][GROUP_COLS])
        is_last_group = (
            (chunk[GROUP_COLS[0]] == last_key[0])
            & (chunk[GROUP_COLS[1]] == last_key[1])
        )
        ready = chunk.loc[~is_last_group]
        pending = chunk.loc[is_last_group].copy()
        if ready.empty:
            continue
        for _, group in ready.groupby(GROUP_COLS, sort=False):
            yield group

    if pending is not None and not pending.empty:
        for _, group in pending.groupby(GROUP_COLS, sort=False):
            yield group


def clean_group(group):
    group = group.copy()
    zero_cols = [
        "density",
        "occupancy",
        "waitingTime",
        "timeLoss",
        "entered",
        "left",
        "flow",
        "speed_drop_ratio",
    ]
    group[zero_cols] = group[zero_cols].fillna(0)
    group["traveltime"] = group["traveltime"].fillna(group["traveltime"].median())
    group[FEATURE_COLS] = group[FEATURE_COLS].fillna(0)
    return group


def count_sequence_classes():
    counts = pd.Series(dtype="int64")
    skipped = 0
    for group in iter_completed_groups():
        if len(group) <= WINDOW_SIZE:
            skipped += 1
            continue
        targets = group[TARGET_COL].to_numpy(dtype=np.int64)[WINDOW_SIZE:]
        counts = counts.add(pd.Series(targets).value_counts(), fill_value=0)
    return counts.astype(int).sort_index(), skipped


def sample_sequences(class_counts):
    rng = np.random.default_rng(RANDOM_STATE)
    probabilities = {
        int(label): min(1.0, SAMPLE_PER_CLASS / count)
        for label, count in class_counts.items()
    }
    x_parts = []
    y_parts = []

    for group in iter_completed_groups():
        if len(group) <= WINDOW_SIZE:
            continue
        group = clean_group(group)
        values = group[FEATURE_COLS].to_numpy(dtype=np.float32)
        targets = group[TARGET_COL].to_numpy(dtype=np.int64)
        target_windows = targets[WINDOW_SIZE:]
        if len(target_windows) == 0:
            continue

        keep = np.zeros(len(target_windows), dtype=bool)
        random_values = rng.random(len(target_windows))
        for label, probability in probabilities.items():
            label_mask = target_windows == label
            keep |= label_mask & (random_values < probability)
        if not keep.any():
            continue

        kept_positions = np.flatnonzero(keep)
        window_index = kept_positions[:, None] + np.arange(WINDOW_SIZE)[None, :]
        x_parts.append(values[window_index])
        y_parts.append(target_windows[kept_positions])

    x = np.concatenate(x_parts, axis=0)
    y = np.concatenate(y_parts, axis=0)

    balanced_x = []
    balanced_y = []
    for label in sorted(np.unique(y)):
        idx = np.flatnonzero(y == label)
        if len(idx) > SAMPLE_PER_CLASS:
            idx = rng.choice(idx, size=SAMPLE_PER_CLASS, replace=False)
        balanced_x.append(x[idx])
        balanced_y.append(y[idx])

    x = np.concatenate(balanced_x, axis=0)
    y = np.concatenate(balanced_y, axis=0)
    order = rng.permutation(len(y))
    return x[order], y[order]


def split_data(x, y):
    indices = np.arange(len(y))
    train_idx, temp_idx, y_train, y_temp = train_test_split(
        indices,
        y,
        test_size=TEST_SIZE + VAL_SIZE,
        random_state=RANDOM_STATE,
        stratify=y,
    )
    relative_test_size = TEST_SIZE / (TEST_SIZE + VAL_SIZE)
    val_idx, test_idx = train_test_split(
        temp_idx,
        test_size=relative_test_size,
        random_state=RANDOM_STATE,
        stratify=y_temp,
    )
    return train_idx, val_idx, test_idx


def scale_sequences(x_train, x_val, x_test):
    scaler = StandardScaler()
    n_steps = x_train.shape[1]
    n_features = x_train.shape[2]
    scaler.fit(x_train.reshape(-1, n_features))

    def transform(x):
        return scaler.transform(x.reshape(-1, n_features)).reshape(-1, n_steps, n_features).astype(np.float32)

    return transform(x_train), transform(x_val), transform(x_test), scaler


def make_loader(x, y, shuffle):
    dataset = TensorDataset(torch.from_numpy(x), torch.from_numpy(y.astype(np.int64)))
    return DataLoader(dataset, batch_size=BATCH_SIZE, shuffle=shuffle)


def run_epoch(model, loader, criterion, device, optimizer=None):
    is_train = optimizer is not None
    model.train(is_train)
    total_loss = 0.0
    correct = 0
    total = 0
    for batch_x, batch_y in loader:
        batch_x = batch_x.to(device)
        batch_y = batch_y.to(device)
        if is_train:
            optimizer.zero_grad()
        with torch.set_grad_enabled(is_train):
            logits = model(batch_x)
            loss = criterion(logits, batch_y)
            if is_train:
                loss.backward()
                optimizer.step()
        total_loss += loss.item() * batch_y.size(0)
        predictions = logits.argmax(dim=1)
        correct += (predictions == batch_y).sum().item()
        total += batch_y.size(0)
    return total_loss / total, correct / total


def predict(model, loader, device):
    model.eval()
    preds = []
    targets = []
    with torch.no_grad():
        for batch_x, batch_y in loader:
            logits = model(batch_x.to(device))
            preds.append(logits.argmax(dim=1).cpu().numpy())
            targets.append(batch_y.numpy())
    return np.concatenate(targets), np.concatenate(preds)


def save_history_figures(history, slug):
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    epochs = range(1, len(history["train_loss"]) + 1)
    loss_file = FIGURES_DIR / f"{slug}_loss.png"
    acc_file = FIGURES_DIR / f"{slug}_accuracy.png"

    plt.figure(figsize=(8, 5))
    plt.plot(epochs, history["train_loss"], label="train")
    plt.plot(epochs, history["val_loss"], label="validation")
    plt.xlabel("Epoch")
    plt.ylabel("Loss")
    plt.title(f"{slug} - Loss")
    plt.legend()
    plt.tight_layout()
    plt.savefig(loss_file, dpi=150)
    plt.close()

    plt.figure(figsize=(8, 5))
    plt.plot(epochs, history["train_accuracy"], label="train")
    plt.plot(epochs, history["val_accuracy"], label="validation")
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy")
    plt.title(f"{slug} - Accuracy")
    plt.legend()
    plt.tight_layout()
    plt.savefig(acc_file, dpi=150)
    plt.close()
    return loss_file, acc_file


def train_model(slug, model, x, y, class_counts, skipped_groups):
    train_idx, val_idx, test_idx = split_data(x, y)
    x_train, y_train = x[train_idx], y[train_idx]
    x_val, y_val = x[val_idx], y[val_idx]
    x_test, y_test = x[test_idx], y[test_idx]
    x_train, x_val, x_test, scaler = scale_sequences(x_train, x_val, x_test)

    train_loader = make_loader(x_train, y_train, shuffle=True)
    val_loader = make_loader(x_val, y_val, shuffle=False)
    test_loader = make_loader(x_test, y_test, shuffle=False)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)
    history = {"train_loss": [], "train_accuracy": [], "val_loss": [], "val_accuracy": []}

    best_val_loss = float("inf")
    best_state = None
    for epoch in range(1, EPOCHS + 1):
        train_loss, train_acc = run_epoch(model, train_loader, criterion, device, optimizer)
        val_loss, val_acc = run_epoch(model, val_loader, criterion, device)
        history["train_loss"].append(train_loss)
        history["train_accuracy"].append(train_acc)
        history["val_loss"].append(val_loss)
        history["val_accuracy"].append(val_acc)
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_state = {key: value.cpu().clone() for key, value in model.state_dict().items()}
        print(
            f"{slug} epoch {epoch}/{EPOCHS} - "
            f"train_loss={train_loss:.4f} train_acc={train_acc:.4f} "
            f"val_loss={val_loss:.4f} val_acc={val_acc:.4f}"
        )

    if best_state is not None:
        model.load_state_dict(best_state)
    y_true, y_pred = predict(model, test_loader, device)
    accuracy = accuracy_score(y_true, y_pred)
    f1_macro = f1_score(y_true, y_pred, average="macro")
    report = classification_report(y_true, y_pred, output_dict=True)
    report_text = classification_report(y_true, y_pred)
    matrix = confusion_matrix(y_true, y_pred)

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    model_file = MODELS_DIR / f"{slug}.pt"
    scaler_file = MODELS_DIR / f"{slug}_scaler.pkl"
    metrics_file = DOCS_DIR / f"{slug}_metrics.json"
    history_file = DOCS_DIR / f"{slug}_history.json"
    loss_file, acc_file = save_history_figures(history, slug)

    torch.save(
        {
            "model_state_dict": model.state_dict(),
            "model_slug": slug,
            "input_size": x.shape[2],
            "hidden_size": HIDDEN_SIZE,
            "num_classes": int(len(np.unique(y))),
            "dropout": DROPOUT,
            "feature_names": FEATURE_COLS,
            "window_size": WINDOW_SIZE,
        },
        model_file,
    )
    joblib.dump(scaler, scaler_file)

    metrics = {
        "model_slug": slug,
        "dataset": str(SOURCE_FILE.relative_to(ROOT_DIR)),
        "sequences_reference": str(SEQUENCES_FILE.relative_to(ROOT_DIR)),
        "sample_per_class": SAMPLE_PER_CLASS,
        "full_sequence_class_counts": {str(k): int(v) for k, v in class_counts.items()},
        "sample_rows": int(len(y)),
        "train_rows": int(len(y_train)),
        "validation_rows": int(len(y_val)),
        "test_rows": int(len(y_test)),
        "skipped_groups": int(skipped_groups),
        "accuracy": float(accuracy),
        "f1_macro": float(f1_macro),
        "classification_report": report,
        "confusion_matrix": matrix.tolist(),
        "history": history,
        "model_file": str(model_file.relative_to(ROOT_DIR)),
        "scaler_file": str(scaler_file.relative_to(ROOT_DIR)),
        "loss_figure": str(loss_file.relative_to(ROOT_DIR)),
        "accuracy_figure": str(acc_file.relative_to(ROOT_DIR)),
        "feature_names": FEATURE_COLS,
    }
    metrics_file.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    history_file.write_text(json.dumps(history, indent=2), encoding="utf-8")

    print(f"\n{slug} test")
    print("Accuracy :", accuracy)
    print("F1 macro :", f1_macro)
    print(report_text)
    print(matrix)
    return metrics


def main():
    torch.manual_seed(RANDOM_STATE)
    np.random.seed(RANDOM_STATE)
    validate_source()
    class_counts, skipped_groups = count_sequence_classes()
    print("Class counts sequences complets :")
    print(class_counts)
    x, y = sample_sequences(class_counts)
    print("Echantillon sequences :")
    print(pd.Series(y).value_counts().sort_index())

    lstm_metrics = train_model(
        "lstm_v1_phase3",
        LSTMClassifier(
            input_size=x.shape[2],
            hidden_size=HIDDEN_SIZE,
            num_classes=len(np.unique(y)),
            dropout=DROPOUT,
        ),
        x,
        y,
        class_counts,
        skipped_groups,
    )

    bilstm_metrics = train_model(
        "bilstm_attention_phase3",
        BiLSTMAttentionClassifier(
            input_size=x.shape[2],
            hidden_size=HIDDEN_SIZE,
            num_classes=len(np.unique(y)),
            dropout=DROPOUT,
        ),
        x,
        y,
        class_counts,
        skipped_groups,
    )

    benchmark_file = DOCS_DIR / "phase3_sequence_benchmark.json"
    benchmark_file.write_text(
        json.dumps({"models": [lstm_metrics, bilstm_metrics]}, indent=2),
        encoding="utf-8",
    )
    print("\nBenchmark sequences sauvegarde :", benchmark_file)


if __name__ == "__main__":
    main()
