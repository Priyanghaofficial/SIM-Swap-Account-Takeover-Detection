# Adaptive Explainable Risk Scoring for Real-Time Account Recovery Abuse Detection in SIM Swap Driven Account Takeover

## API reference

Start the server after training the models:

```bash
python train.py
python app.py
```

Base URL: `http://127.0.0.1:5000`

## Health check

`GET /api/health`

Example response:

```json
{
  "status": "ok",
  "service": "adaptive-explainable-risk-scoring-demo"
}
```

## List sample scenarios

`GET /api/scenarios`

Returns a JSON object keyed by scenario name. Each result contains a risk score, risk band, suggested action, two component scores and rule-based indicators. Returns HTTP 503 until the model artifacts have been trained.

## Score a session

`POST /api/score`

Content type: `application/json`

Example request:

```json
{
  "features": {
    "sim_changed_72h": 1,
    "new_device": 1,
    "distance_km": 890,
    "otp_requests": 4,
    "night_login": 1,
    "password_changed": 1,
    "beneficiary_added": 1,
    "amount_ratio": 0.2,
    "failed_logins": 3
  },
  "events": [
    "LOGIN",
    "SIM_CHANGE",
    "NEW_DEVICE",
    "OTP_REQUEST",
    "PASSWORD_CHANGE",
    "ADD_BENEFICIARY",
    "LOGOUT"
  ]
}
```

The response contains `risk_score` (0 to 1), `risk_level`, `suggested_action`, `component_scores`, and `indicators`.

Possible errors:
- HTTP 400: missing, non-numeric or invalid features; empty event list; unknown event name.
- HTTP 503: model artifacts are not present. Run `python train.py`.

This API is a local demonstration only. Do not connect it to real customer accounts or transaction systems.
