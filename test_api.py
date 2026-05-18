import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"


@pytest.mark.parametrize("fmt", ["json", "toml", "yaml", "toon"])
def test_convert(fmt):
    payload = {"context": "name: Alice\nage: 28\ncity: Paris", "format": fmt, "pretty": True}
    r = client.post("/convert/", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert data["format"] == fmt
    assert len(data["output"]) > 0
    assert data["tokens_estimate"] > 0


def test_convert_all():
    r = client.post("/convert/all", params={"context": "key: value", "pretty": True})
    assert r.status_code == 200
    data = r.json()
    for fmt in ["json", "toml", "yaml", "toon"]:
        assert fmt in data


def test_analyze():
    r = client.post("/analyze/", json={"context": "role: assistant\ntask: summarize documents"})
    assert r.status_code == 200
    data = r.json()
    assert "best_format" in data
    assert len(data["scores"]) == 4
    assert data["recommendation"]


def test_analyze_scores_ordered():
    r = client.post("/analyze/", json={"context": "a: 1\nb: 2\nc: 3"})
    scores = r.json()["scores"]
    vals = [s["score"] for s in scores]
    assert vals == sorted(vals, reverse=True), "Scores should be descending"
