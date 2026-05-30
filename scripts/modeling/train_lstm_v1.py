from pathlib import Path
import json

import joblib
import matplotlib.pyplot as plt
import numpy as np
import torch
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from torch import nn
from torch.utils.data import DataLoader, TensorDataset


ROOT_DIR = Path(__file__).resolve().parents[2]
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"
MODELS_DIR = ROOT_DIR / "models"
DOCS_DIR = ROOT_DIR / "docs"
FIGURES_DIR = DOCS_DIR / "figures"

SEQUENCES_FILE = PROCESSED_DATA_DIR / "lstm_sequences_v1.npz"
MODEL_FILE = MODELS_DIR / "lstm_v1.pt"
SCALER_FILE = MODELS_DIR / "lstm_v1_scaler.pkl"
HISTORY_FILE = DOCS_DIR / "lstm_v1_history.json"
METRICS_FILE = DOCS_DIR / "lstm_v1_metrics.json"
LOSS_FIGURE = FIGURES_DIR / "lstm_v1_loss.png"
ACCURACY_FIGURE = FIGURES_DIR / "lstm_v1_accuracy.png"

RANDOM_STATE = 42
TEST_SIZE = 0.15
VAL_SIZE = 0.15
BATCH_SIZE = 2048
EPOCHS = 5
LEARNING_RATE = 1e-3
HIDDEN_SIZE = 32
DROPOUT = 0.2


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


def load_sequences():
    data = np.load(SEQUENCES_FILE)
    x_seq = data["X_seq"].astype(np.float32)
    y_seq = data["y_seq"].astype(np.int64)
    feature_names = data["feature_names"].tolist()
    return x_seq, y_seq, feature_names


def split_data(x_seq, y_seq):
    indices = np.arange(len(y_seq))
    train_idx, temp_idx, y_train, y_temp = train_test_split(
        indices,
        y_seq,
        test_size=TEST_SIZE + VAL_SIZE,
        random_state=RANDOM_STATE,
        stratify=y_seq,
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

    x_train_2d = x_train.reshape(-1, n_features)
    scaler.fit(x_train_2d)

    def transform(x):
        return scaler.transform(x.reshape(-1, n_features)).reshape(-1, n_steps, n_features)

    return (
        transform(x_train).astype(np.float32),
        transform(x_val).astype(np.float32),
        transform(x_test).astype(np.float32),
        scaler,
    )


def make_loader(x, y, shuffle):
    dataset = TensorDataset(torch.from_numpy(x), torch.from_numpy(y))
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
    predictions = []
    targets = []

    with torch.no_grad():
        for batch_x, batch_y in loader:
            logits = model(batch_x.to(device))
            predictions.append(logits.argmax(dim=1).cpu().numpy())
            targets.append(batch_y.numpy())

    return np.concatenate(targets), np.concatenate(predictions)


def save_history_figures(history):
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    epochs = range(1, len(history["train_loss"]) + 1)

    plt.figure(figsize=(8, 5))
    plt.plot(epochs, history["train_loss"], label="train")
    plt.plot(epochs, history["val_loss"], label="validation")
    plt.xlabel("Epoch")
    plt.ylabel("Loss")
    plt.title("LSTM v1 - Loss")
    plt.legend()
    plt.tight_layout()
    plt.savefig(LOSS_FIGURE, dpi=150)
    plt.close()

    plt.figure(figsize=(8, 5))
    plt.plot(epochs, history["train_accuracy"], label="train")
    plt.plot(epochs, history["val_accuracy"], label="validation")
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy")
    plt.title("LSTM v1 - Accuracy")
    plt.legend()
    plt.tight_layout()
    plt.savefig(ACCURACY_FIGURE, dpi=150)
    plt.close()


def main():
    torch.manual_seed(RANDOM_STATE)
    np.random.seed(RANDOM_STATE)

    x_seq, y_seq, feature_names = load_sequences()
    train_idx, val_idx, test_idx = split_data(x_seq, y_seq)

    x_train, y_train = x_seq[train_idx], y_seq[train_idx]
    x_val, y_val = x_seq[val_idx], y_seq[val_idx]
    x_test, y_test = x_seq[test_idx], y_seq[test_idx]

    x_train, x_val, x_test, scaler = scale_sequences(x_train, x_val, x_test)

    train_loader = make_loader(x_train, y_train, shuffle=True)
    val_loader = make_loader(x_val, y_val, shuffle=False)
    test_loader = make_loader(x_test, y_test, shuffle=False)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = LSTMClassifier(
        input_size=x_train.shape[2],
        hidden_size=HIDDEN_SIZE,
        num_classes=len(np.unique(y_seq)),
        dropout=DROPOUT,
    ).to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)

    history = {
        "train_loss": [],
        "train_accuracy": [],
        "val_loss": [],
        "val_accuracy": [],
    }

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
            f"Epoch {epoch}/{EPOCHS} - "
            f"train_loss={train_loss:.4f} train_acc={train_acc:.4f} "
            f"val_loss={val_loss:.4f} val_acc={val_acc:.4f}"
        )

    if best_state is not None:
        model.load_state_dict(best_state)

    y_true, y_pred = predict(model, test_loader, device)
    accuracy = accuracy_score(y_true, y_pred)
    report = classification_report(y_true, y_pred, output_dict=True)
    report_text = classification_report(y_true, y_pred)
    matrix = confusion_matrix(y_true, y_pred)

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    torch.save(
        {
            "model_state_dict": model.state_dict(),
            "input_size": x_train.shape[2],
            "hidden_size": HIDDEN_SIZE,
            "num_classes": len(np.unique(y_seq)),
            "dropout": DROPOUT,
            "feature_names": feature_names,
            "window_size": x_train.shape[1],
        },
        MODEL_FILE,
    )
    joblib.dump(scaler, SCALER_FILE)

    metrics = {
        "accuracy": float(accuracy),
        "classification_report": report,
        "confusion_matrix": matrix.tolist(),
        "train_size": int(len(train_idx)),
        "validation_size": int(len(val_idx)),
        "test_size": int(len(test_idx)),
        "x_shape": list(x_seq.shape),
        "y_shape": list(y_seq.shape),
        "feature_names": feature_names,
        "model_file": str(MODEL_FILE.relative_to(ROOT_DIR)),
        "scaler_file": str(SCALER_FILE.relative_to(ROOT_DIR)),
    }

    HISTORY_FILE.write_text(json.dumps(history, indent=2), encoding="utf-8")
    METRICS_FILE.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    save_history_figures(history)

    print("\nEvaluation test")
    print("Accuracy :", accuracy)
    print("\nClassification report :")
    print(report_text)
    print("\nConfusion matrix :")
    print(matrix)
    print("\nModele sauvegarde :", MODEL_FILE)
    print("Scaler sauvegarde :", SCALER_FILE)
    print("Historique sauvegarde :", HISTORY_FILE)
    print("Metriques sauvegardees :", METRICS_FILE)
    print("Figures :", LOSS_FIGURE, ACCURACY_FIGURE)


if __name__ == "__main__":
    main()
