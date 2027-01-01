"""Score an account session with the locally trained models."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from data import EVENTS, build_feature_vector, encode_events
from models import load_artifacts, lstm_scores
from scenarios import SCENARIOS

ARTIFACTS = Path("artifacts")


def explain_signals(features: dict, events: list[str]) -> list[str]:
    """Return rule-based indicators, not model feature attributions."""
    reasons = []
    if features["sim_changed_72h"]:
        reasons.append("SIM change reported within 72 hours")
    if features["new_device"]:
        reasons.append("Login from a new device")
    if features["distance_km"] > 350:
        reasons.append("Unusual login distance")
    if features["otp_requests"] >= 3:
        reasons.append("Repeated OTP requests")
    if features["night_login"]:
        reasons.append("Night-time login")
    if features["password_changed"]:
        reasons.append("Password changed during session")
    if features["beneficiary_added"]:
        reasons.append("New beneficiary added")
    if features["amount_ratio"] > 1:
        reasons.append("Transaction amount above usual level")
    if features["failed_logins"] >= 2:
        reasons.append("Multiple failed login attempts")
    if "SIM_CHANGE" in events and "NEW_DEVICE" in events:
        reasons.append("SIM-change and new-device events appear in one session")
    return reasons or ["No configured high-risk indicator was triggered"]


def score_session(features: dict, events: list[str]) -> dict:
    if not (ARTIFACTS / "fusion.pkl").exists():
        raise RuntimeError("Trained models not found. Run python train.py first.")

    x = build_feature_vector(features)
    sequence = encode_events(events).reshape(1, -1)
    xgb, lstm, fusion = load_artifacts(ARTIFACTS, len(EVENTS))

    behavioural_score = float(xgb.predict_proba(x)[0, 1])
    sequence_score = float(lstm_scores(lstm, sequence)[0])
    sim_indicator = float(features["sim_changed_72h"])
    fusion_input = np.asarray(
        [[behavioural_score, sequence_score, sim_indicator]], dtype=np.float64
    )
    risk = float(fusion.predict_proba(fusion_input)[0, 1])

    level = "Low" if risk < 0.30 else "Medium" if risk < 0.70 else "High"
    action = {"Low": "Allow", "Medium": "Verify", "High": "Block / Alert"}[level]
    return {
        "risk_score": round(risk, 4),
        "risk_level": level,
        "suggested_action": action,
        "component_scores": {
            "behavioural": round(behavioural_score, 4),
            "sequential": round(sequence_score, 4),
        },
        "indicators": explain_signals(features, events),
    }


def score_scenario(name: str) -> dict:
    if name not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {name}")
    scenario = SCENARIOS[name]
    return {
        "scenario": name,
        "description": scenario["description"],
        **score_session(scenario["features"], scenario["events"]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=sorted(SCENARIOS), default="sim_swap_attack")
    args = parser.parse_args()
    print(score_scenario(args.scenario))


if __name__ == "__main__":
    main()
