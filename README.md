# SIM-Swap-Driven Account Takeover Detection

A post-authentication security prototype combining SIM-change context, account behaviour and ordered event patterns to estimate the risk of SIM-swap-driven account takeover (ATO).

> **Reconstruction notice:** This is a clean reference implementation reconstructed from the supplied project report and presentation. It is not the original source code or original trained model files. The report's performance numbers are documented separately below and are not claimed as reproduced by this repository.

## Why this project?

A SIM-swap attacker may gain control of a victim's mobile number and receive SMS OTPs. A successful OTP check therefore does not guarantee that subsequent account activity is legitimate. This prototype adds a risk-analysis layer after authentication.

## Pipeline

1. Generate synthetic genuine and takeover sessions.
2. Extract behavioural indicators and encode ordered account events.
3. Train an XGBoost model on tabular behaviour.
4. Train an LSTM model on event sequences.
5. Fuse both model scores and the recent SIM-change indicator with logistic regression.
6. Map the risk score to Low / Medium / High and display it in a Flask dashboard.

## Architecture

```text
Synthetic account events
        |
        v
Feature engineering + ordered event sequence
        |                         |
        v                         v
  Behavioural model           Sequence model
     XGBoost                      LSTM
        |                         |
        +-----------+-------------+
                    |
           Risk-score fusion
           Logistic Regression
                    |
                    v
       Account Takeover Risk Score
                    |
          Low / Medium / High
                    |
                    v
             Flask dashboard
```

## Behaviour features

The nine tabular indicators are `sim_changed_72h`, `new_device`, `distance_km`, `otp_requests`, `night_login`, `password_changed`, `beneficiary_added`, `amount_ratio`, and `failed_logins`.

The event vocabulary includes `PAD`, `LOGIN`, `SIM_CHANGE`, `NEW_DEVICE`, `NEW_LOCATION`, `OTP_REQUEST`, `PASSWORD_CHANGE`, `ADD_BENEFICIARY`, `TRANSACTION`, `BALANCE_CHECK`, and `LOGOUT`. Sequences are padded to 12 positions.

## Risk bands

| Score | Risk level | Suggested action |
|---|---|---|
| < 0.30 | Low | Allow |
| 0.30 to < 0.70 | Medium | Verify |
| >= 0.70 | High | Block / alert |

Actions are decision-support recommendations only. The demo does not connect to a bank or telecom operator and does not block real transactions.

## Quick start

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python train.py
python app.py
```

Open http://127.0.0.1:5000. Training creates model files in `artifacts/`.

Run tests with `pytest -q` or `python run_tests.py`.

Score a scenario from the command line:

```bash
python predict.py --scenario sim_swap_attack
```

Available scenarios: `normal_login`, `new_phone`, `genuine_sim_replacement`, `sim_swap_attack`, and `early_attack`.

## Project structure

```text
.
├── app.py
├── data.py
├── models.py
├── predict.py
├── scenarios.py
├── train.py
├── run_tests.py
├── tests/
│   └── test_pipeline.py
├── templates/
│   └── index.html
├── static/
│   └── style.css
├── artifacts/       # generated locally; excluded from Git
├── requirements.txt
└── .gitignore
```

## Results stated in the supplied project report

The report describes 20,000 simulated sessions (1,553 takeover sessions) split into 12,000 training, 4,000 validation and 4,000 test sessions. It reports these metrics on its simulated test set:

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|
| XGBoost | 0.990 | 0.966 | 0.906 | 0.935 | 0.998 | 0.985 |
| LSTM | 0.992 | 0.960 | 0.935 | 0.948 | 0.998 | 0.986 |
| Fused score | 0.993 | 0.983 | 0.929 | 0.955 | 0.996 | 0.978 |

These are transcribed from the report, not produced by or independently verified against this reconstructed repository. The report also states that 18 takeover sessions in the test set fell into the Low risk band. As the data is synthetic and rule-driven, these figures do not establish real-world banking accuracy.

## Limitations and responsible use

- Synthetic data only; no real customer, bank or telecom data is included.
- SIM-change indicators are simulated.
- The dashboard is a demonstration, not an authentication gateway or transaction-control system.
- Allow / Verify / Block are recommendations only; no actual blocking or alert delivery is implemented.
- The documented prototype used in-memory session handling; this reconstruction also does not provide a persistent production database or analyst authentication.
- Displayed indicators are rule-based summaries, not a faithful mathematical explanation of model outputs.
- Real deployment requires authorised telecom signals, service-provider event data, consent and privacy controls, security review, monitoring and independent evaluation.

## Future work

Integrate approved SIM-change and account-event feeds; model timestamps and event time gaps; add secured persistence, analyst authentication, audit logs and notifications; and evaluate on representative, consented data.

## License

No license has been selected. All rights reserved by default unless a license is added.
