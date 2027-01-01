"""Synthetic session generation and preprocessing for the SIM-swap ATO demo."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable
import numpy as np

FEATURES = [
    "sim_changed_72h", "new_device", "distance_km", "otp_requests",
    "night_login", "password_changed", "beneficiary_added",
    "amount_ratio", "failed_logins",
]
EVENTS = [
    "PAD", "LOGIN", "SIM_CHANGE", "NEW_DEVICE", "NEW_LOCATION",
    "OTP_REQUEST", "PASSWORD_CHANGE", "ADD_BENEFICIARY",
    "TRANSACTION", "BALANCE_CHECK", "LOGOUT",
]
EVENT_TO_ID = {name: index for index, name in enumerate(EVENTS)}
SEQ_LENGTH = 12


@dataclass
class Dataset:
    features: np.ndarray
    sequences: np.ndarray
    labels: np.ndarray


def _events_for_row(row: dict) -> list[str]:
    events = ["LOGIN"]
    if row["sim_changed_72h"]:
        events.append("SIM_CHANGE")
    if row["new_device"]:
        events.append("NEW_DEVICE")
    if row["distance_km"] > 350:
        events.append("NEW_LOCATION")
    events.extend(["OTP_REQUEST"] * min(int(row["otp_requests"]), 3))
    if row["password_changed"]:
        events.append("PASSWORD_CHANGE")
    if row["beneficiary_added"]:
        events.append("ADD_BENEFICIARY")
    events.append("TRANSACTION" if row["amount_ratio"] > 0.7 else "BALANCE_CHECK")
    events.append("LOGOUT")
    return events[:SEQ_LENGTH]


def generate_dataset(n_sessions: int = 20_000, takeover_count: int = 1_553,
                     seed: int = 42) -> Dataset:
    """Create deterministic synthetic sessions, never real incident records."""
    if n_sessions < 10 or not 0 < takeover_count < n_sessions:
        raise ValueError("Use at least 10 sessions and takeover_count between 1 and n_sessions-1.")
    rng = np.random.default_rng(seed)
    labels = np.zeros(n_sessions, dtype=np.int64)
    labels[:takeover_count] = 1
    rng.shuffle(labels)
    rows, sequences = [], []

    for label in labels:
        takeover = bool(label)
        sim = int(rng.random() < (0.68 if takeover else 0.035))
        device = int(rng.random() < (0.83 if takeover else 0.075))
        distance = float(rng.gamma(3.5, 210) if takeover else rng.gamma(1.5, 35))
        otp = int(rng.poisson(3.2 if takeover else 0.65))
        night = int(rng.random() < (0.68 if takeover else 0.17))
        password = int(rng.random() < (0.58 if takeover else 0.045))
        beneficiary = int(rng.random() < (0.63 if takeover else 0.025))
        amount = float(np.clip(rng.lognormal(0.55 if takeover else -1.0, 0.65), 0, 8))
        failed = int(rng.poisson(2.4 if takeover else 0.25))
        row = dict(zip(FEATURES, [sim, device, distance, otp, night, password,
                                 beneficiary, amount, failed]))
        rows.append(row)
        if takeover and rng.random() < 0.75:
            events = ["LOGIN", "SIM_CHANGE", "NEW_DEVICE", "OTP_REQUEST",
                      "PASSWORD_CHANGE", "ADD_BENEFICIARY", "TRANSACTION", "LOGOUT"]
        else:
            events = _events_for_row(row)
        ids = [EVENT_TO_ID[event] for event in events[:SEQ_LENGTH]]
        ids += [EVENT_TO_ID["PAD"]] * (SEQ_LENGTH - len(ids))
        sequences.append(ids)

    matrix = np.asarray([[row[key] for key in FEATURES] for row in rows], dtype=np.float32)
    return Dataset(matrix, np.asarray(sequences, dtype=np.int64), labels)


def encode_events(events: Iterable[str], max_length: int = SEQ_LENGTH) -> np.ndarray:
    values = list(events)
    if not values:
        raise ValueError("At least one event is required")
    unknown = [event for event in values if event not in EVENT_TO_ID]
    if unknown:
        raise ValueError(f"Unknown event: {unknown[0]}")
    ids = [EVENT_TO_ID[event] for event in values[:max_length]]
    ids += [EVENT_TO_ID["PAD"]] * (max_length - len(ids))
    return np.asarray(ids, dtype=np.int64)


def build_feature_vector(values: dict) -> np.ndarray:
    missing = [key for key in FEATURES if key not in values]
    if missing:
        raise ValueError(f"Missing feature: {missing[0]}")
    try:
        vector = np.asarray([[float(values[key]) for key in FEATURES]], dtype=np.float32)
    except (TypeError, ValueError) as exc:
        raise ValueError("All feature values must be numeric") from exc
    if not np.isfinite(vector).all():
        raise ValueError("Features must be finite numbers")
    if np.any(vector < 0):
        raise ValueError("Feature values cannot be negative")
    return vector
