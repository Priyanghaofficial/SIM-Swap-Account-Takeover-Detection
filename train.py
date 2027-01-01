"""Train the synthetic SIM-swap ATO detection pipeline."""
from pathlib import Path
import json
import numpy as np
from data import EVENTS, FEATURES, generate_dataset
from models import (fit_fusion, lstm_scores, metric_report, save_artifacts,
                    split_data, train_lstm, train_xgb)

ARTIFACTS = Path("artifacts")


def main():
    data = generate_dataset()
    (x_train, seq_train, y_train, x_val, seq_val, y_val,
     x_test, seq_test, y_test) = split_data(data.features, data.sequences, data.labels)
    xgb = train_xgb(x_train, y_train)
    lstm = train_lstm(seq_train, y_train, vocab_size=len(EVENTS))
    xgb_val = xgb.predict_proba(x_val)[:, 1]
    lstm_val = lstm_scores(lstm, seq_val)
    sim_index = FEATURES.index("sim_changed_72h")
    fusion = fit_fusion(xgb_val, lstm_val, x_val[:, sim_index], y_val)

    xgb_test = xgb.predict_proba(x_test)[:, 1]
    lstm_test = lstm_scores(lstm, seq_test)
    fused_input = np.column_stack([xgb_test, lstm_test, x_test[:, sim_index]])
    fused_test = fusion.predict_proba(fused_input)[:, 1]
    results = {
        "dataset": {"sessions": int(len(data.labels)),
                    "takeover_sessions": int(data.labels.sum()),
                    "train": int(len(y_train)), "validation": int(len(y_val)),
                    "test": int(len(y_test))},
        "metrics": {"xgboost": metric_report(y_test, xgb_test),
                    "lstm": metric_report(y_test, lstm_test),
                    "fusion": metric_report(y_test, fused_test)},
        "note": "Metrics are from this reconstructed synthetic demo, not real-world performance."
    }
    save_artifacts(xgb, lstm, fusion, ARTIFACTS)
    (ARTIFACTS / "metrics.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
