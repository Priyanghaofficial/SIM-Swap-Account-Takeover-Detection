# Adaptive Explainable Risk Scoring for Real-Time Account Recovery Abuse Detection in SIM Swap Driven Account Takeover

**A prototype for scoring suspicious account-recovery and post-authentication activity associated with SIM-swap-driven account takeover.**

An explainable risk-scoring prototype that combines SIM-change context, behavioural signals and ordered account events to assess suspicious account activity.

> **Reconstruction notice:** This repository contains a runnable reference implementation reconstructed from the supplied project report and presentation. It is not the original source code or original trained model files. Metrics copied from the report are labelled separately and are not claimed as reproduced by this repository.

## About

SIM swapping occurs when an attacker gains control of a victim's mobile number and may receive SMS-based one-time passwords (OTPs). As a result, an attacker can sometimes pass traditional authentication even though they are not the legitimate account owner.

This project adds a security layer **after authentication**. It monitors signals such as recent SIM changes, unfamiliar devices, unusual login locations, repeated OTP requests, password changes, beneficiary additions and transaction behaviour. The system combines behavioural and sequential analysis to produce an Account Takeover Risk Score, with rule-based indicator summaries to help explain flagged activity.

The prototype demonstrates risk-based monitoring for SIM-swap-driven account takeover and account-recovery abuse scenarios. It does not connect to real banking or telecom systems or ingest live account-recovery events.

## Features

- **Post-authentication monitoring:** evaluates account activity after a successful login or OTP check.
- **SIM-swap context:** considers whether a SIM change was reported within the previous 72 hours.
- **Behavioural analysis:** uses XGBoost to score tabular indicators such as device, location, login and transaction patterns.
- **Sequential analysis:** uses an LSTM model to analyse the order of account events.
- **Risk-score fusion:** combines the XGBoost score, LSTM score and SIM-change indicator using Logistic Regression.
- **Risk classification:** categorises activity as Low, Medium or High Risk.
- **Decision support:** maps risk bands to Allow, Verify or Block / Alert recommendations.
- **Flask dashboard:** displays scenario scores, risk levels, model scores and rule-based indicators.
- **Synthetic data and tests:** generates sample sessions and includes automated tests for data validation and API routes.

## Requirements

- **Operating System:** Windows 10/11 or Linux (64-bit recommended).
- **Python:** Python 3.10 or newer.
- **Hardware:** CPU-based training; 8 GB RAM recommended.
- **Machine Learning:** XGBoost, PyTorch and scikit-learn.
- **Data handling:** NumPy and pandas.
- **Web framework:** Flask.
- **Testing:** pytest.
- **Development tools:** Git and an IDE such as VS Code or PyCharm.

Install the dependencies:

```bash
pip install -r requirements.txt
```

## System Architecture

The system processes account activity through two parallel analysis paths. XGBoost analyses behavioural features, while LSTM analyses the sequence of events. Logistic Regression combines those scores with the SIM-change indicator and sends the final risk classification to the dashboard.

![Adaptive explainable SIM-swap risk-scoring system architecture](img/system-architecture.svg)

### Processing flow

1. Generate or receive account activity events.
2. Prepare nine behavioural features and an ordered event sequence.
3. Pass behavioural features to XGBoost.
4. Pass event sequences to the LSTM model.
5. Fuse the model scores with the SIM-change indicator.
6. Generate a risk score and classify it into Low, Medium or High.
7. Display the result and contributing indicators in the Flask dashboard.

## Output

The dashboard includes five sample scenarios:

| Scenario | Description |
|---|---|
| Normal login | Routine activity from a familiar device and location |
| New phone | A genuine user signs in from a newly replaced phone |
| Genuine SIM replacement | A legitimate SIM replacement followed by routine activity |
| SIM-swap attack | SIM change followed by a new device, password change and beneficiary activity |
| Early attack detection | Suspicious account-control events appear before a transaction |

Risk bands used by the prototype:

| Risk score | Risk level | Suggested action |
|---|---|---|
| Below 0.30 | Low | Allow |
| 0.30 to below 0.70 | Medium | Verify |
| 0.70 or above | High | Block / Alert |

The dashboard is generated locally after model training; it is a session-scoring demo, not a continuously connected real-time production service. To view it, run `python train.py`, then `python app.py`, and open http://127.0.0.1:5000.

**Important:** The actions are recommendations only. The prototype does not actually block transactions or send alerts.

## Results and Impact

The supplied project report describes an evaluation using **20,000 simulated account sessions**, including **1,553 takeover sessions**. It describes a stratified split of 12,000 training sessions, 4,000 validation sessions and 4,000 test sessions.

The report states the following results for its simulated test set:

| Model | Accuracy | Precision | Recall | F1-score | ROC-AUC | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|
| XGBoost | 0.990 | 0.966 | 0.906 | 0.935 | 0.998 | 0.985 |
| LSTM | 0.992 | 0.960 | 0.935 | 0.948 | 0.998 | 0.986 |
| Fused score | 0.993 | 0.983 | 0.929 | 0.955 | 0.996 | 0.978 |

The report also records that 18 takeover sessions in the test set were classified as Low Risk. These numbers are **reported results from the supplied project report**, not fresh results generated by this reconstructed code. Because the data is synthetic and rule-driven, these figures do not establish real-world banking accuracy.

The project demonstrates how multiple security signals can be combined to detect suspicious activity after authentication, including patterns that may appear before a fraudulent transaction.

## Limitations and Future Work

- The prototype uses simulated data; no real banking, customer or telecom data is included.
- SIM-change information is simulated and would require an authorised telecom signal in a production system.
- The prototype has no persistent database or production analyst authentication.
- Alert generation and actual transaction blocking are not implemented.
- Event time gaps are not yet modelled.
- Future work includes authorised data integration, timestamp-aware sequence modelling, secure persistence, audit logs, notifications and independent evaluation on representative consented data.

## Articles Published / References

1. M. Gao, “Account Takeover Detection on E-Commerce Platforms,” *2022 IEEE International Conference on Smart Computing (SMARTCOMP)*, 2022. DOI: [10.1109/SMARTCOMP55677.2022.00052](https://doi.org/10.1109/SMARTCOMP55677.2022.00052).

## Run the Project

```bash
git clone https://github.com/Priyanghaofficial/Adaptive-Explainable-Risk-Scoring-for-Real-Time-SIM-Swap-Account-Recovery-Abuse-Detection.git
cd Adaptive-Explainable-Risk-Scoring-for-Real-Time-SIM-Swap-Account-Recovery-Abuse-Detection
pip install -r requirements.txt
python train.py
python app.py
```

Run the tests:

```bash
pytest -q
```

For API endpoints and request examples, see [docs/API.md](docs/API.md). For implementation details and reconstruction notes, see [docs/IMPLEMENTATION_NOTES.md](docs/IMPLEMENTATION_NOTES.md).

## Repository Structure

```text
.
├── app.py
├── data.py
├── models.py
├── predict.py
├── scenarios.py
├── train.py
├── run_tests.py
├── docs/
├── img/
│   └── system-architecture.svg
├── static/
├── templates/
├── tests/
├── requirements.txt
└── .github/workflows/
```
