"""XGBoost behavioural model, LSTM sequence model and score fusion."""
from pathlib import Path
import joblib
import numpy as np
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from torch import nn
from xgboost import XGBClassifier


class EventLSTM(nn.Module):
    def __init__(self, vocab_size: int, embedding_dim: int = 16, hidden_size: int = 32):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)
        self.lstm = nn.LSTM(embedding_dim, hidden_size, batch_first=True)
        self.head = nn.Linear(hidden_size, 1)

    def forward(self, sequence: torch.Tensor) -> torch.Tensor:
        embedded = self.embedding(sequence)
        _, (hidden, _) = self.lstm(embedded)
        return self.head(hidden[-1]).squeeze(-1)


def split_data(features, sequences, labels, seed: int = 42):
    indices = np.arange(len(labels))
    train_idx, remainder_idx = train_test_split(
        indices, test_size=0.4, stratify=labels, random_state=seed)
    val_idx, test_idx = train_test_split(
        remainder_idx, test_size=0.5, stratify=labels[remainder_idx], random_state=seed)
    return (features[train_idx], sequences[train_idx], labels[train_idx],
            features[val_idx], sequences[val_idx], labels[val_idx],
            features[test_idx], sequences[test_idx], labels[test_idx])


def train_xgb(x_train, y_train, seed: int = 42):
    model = XGBClassifier(n_estimators=200, max_depth=4, learning_rate=0.06,
                          subsample=0.9, colsample_bytree=0.9,
                          eval_metric="logloss", random_state=seed, n_jobs=2)
    model.fit(x_train, y_train)
    return model


def train_lstm(s_train, y_train, vocab_size: int, epochs: int = 8, seed: int = 42):
    torch.manual_seed(seed)
    model = EventLSTM(vocab_size)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.003)
    loss_fn = nn.BCEWithLogitsLoss()
    sequences = torch.tensor(s_train, dtype=torch.long)
    labels = torch.tensor(y_train, dtype=torch.float32)
    model.train()
    for _ in range(epochs):
        optimizer.zero_grad()
        loss = loss_fn(model(sequences), labels)
        loss.backward()
        optimizer.step()
    return model


def lstm_scores(model, sequences):
    model.eval()
    with torch.no_grad():
        tensor = torch.as_tensor(sequences, dtype=torch.long)
        return torch.sigmoid(model(tensor)).cpu().numpy()


def metric_report(y_true, scores):
    predicted = (scores >= 0.5).astype(int)
    return {
        "accuracy": float(accuracy_score(y_true, predicted)),
        "precision": float(precision_score(y_true, predicted, zero_division=0)),
        "recall": float(recall_score(y_true, predicted, zero_division=0)),
        "f1": float(f1_score(y_true, predicted, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_true, scores)),
        "pr_auc": float(average_precision_score(y_true, scores)),
    }


def fit_fusion(xgb_val, lstm_val, sim_val, y_val):
    inputs = np.column_stack([xgb_val, lstm_val, sim_val])
    fusion = LogisticRegression(max_iter=1000, class_weight="balanced")
    fusion.fit(inputs, y_val)
    return fusion


def save_artifacts(xgb, lstm, fusion, directory: Path):
    directory.mkdir(parents=True, exist_ok=True)
    xgb.save_model(str(directory / "xgb.json"))
    torch.save(lstm.state_dict(), directory / "lstm.pt")
    joblib.dump(fusion, directory / "fusion.pkl")


def load_artifacts(directory: Path, vocab_size: int):
    xgb = XGBClassifier()
    xgb.load_model(str(directory / "xgb.json"))
    lstm = EventLSTM(vocab_size)
    lstm.load_state_dict(torch.load(directory / "lstm.pt", map_location="cpu", weights_only=True))
    fusion = joblib.load(directory / "fusion.pkl")
    return xgb, lstm, fusion
