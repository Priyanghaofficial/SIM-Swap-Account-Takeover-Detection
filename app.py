"""Flask dashboard and JSON API for the adaptive SIM-swap risk-scoring prototype."""
from flask import Flask, jsonify, render_template, request

from predict import score_scenario, score_session
from scenarios import SCENARIOS

app = Flask(__name__)


@app.get("/")
def index():
    outputs = {}
    for name in SCENARIOS:
        try:
            outputs[name] = score_scenario(name)
        except RuntimeError:
            outputs[name] = None
    return render_template("index.html", scenarios=SCENARIOS, outputs=outputs)


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "service": "adaptive-explainable-risk-scoring-demo"})


@app.get("/api/scenarios")
def api_scenarios():
    results = {}
    try:
        for name in SCENARIOS:
            results[name] = score_scenario(name)
    except RuntimeError as exc:
        return jsonify({"error": str(exc)}), 503
    return jsonify(results)


@app.post("/api/score")
def api_score():
    payload = request.get_json(silent=True) or {}
    try:
        return jsonify(
            score_session(payload.get("features", {}), payload.get("events", []))
        )
    except (ValueError, KeyError) as exc:
        return jsonify({"error": str(exc)}), 400
    except RuntimeError as exc:
        return jsonify({"error": str(exc)}), 503


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
