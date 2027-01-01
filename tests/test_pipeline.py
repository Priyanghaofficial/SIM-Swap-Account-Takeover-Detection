import pytest

from app import app
from data import encode_events, generate_dataset
from scenarios import SCENARIOS


def test_generated_dataset_dimensions_and_labels():
    dataset = generate_dataset(n_sessions=200, takeover_count=16, seed=7)
    assert dataset.features.shape == (200, 9)
    assert dataset.sequences.shape == (200, 12)
    assert int(dataset.labels.sum()) == 16


def test_event_encoder_validation():
    assert encode_events(["LOGIN", "LOGOUT"]).shape == (12,)
    with pytest.raises(ValueError, match="At least one event"):
        encode_events([])
    with pytest.raises(ValueError, match="Unknown event: HACK"):
        encode_events(["HACK"])


def test_sample_scenarios_exist():
    assert "sim_swap_attack" in SCENARIOS
    assert "early_attack" in SCENARIOS


def test_health_endpoint():
    client = app.test_client()
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_score_endpoint_rejects_incomplete_payload():
    client = app.test_client()
    response = client.post("/api/score", json={"features": {}, "events": []})
    assert response.status_code == 400
    assert "Missing feature" in response.get_json()["error"]
