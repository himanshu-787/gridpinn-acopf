"""
Integration tests for FastAPI REST API endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "GridPINN Platform"


def test_predict_endpoint_standard_load():
    response = client.post("/api/v1/predict", json={"scaling_factor": 1.0})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "prediction" in data
    pred = data["prediction"]
    assert len(pred["generators_p_mw"]) == 4
    assert pred["total_cost_eur"] > 7000.0
    assert pred["solve_time_ms"] < 50.0  # sub-50ms total execution


def test_compare_endpoint_solvers():
    response = client.post("/api/v1/compare", json={"scaling_factor": 1.05})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    results = data["results"]
    assert "pinn" in results
    assert "ac_opf" in results
    assert "dc_opf" in results
    assert "speedup_vs_acopf" in data


def test_runs_history_endpoint():
    # Ensure at least one prediction run exists in database
    client.post("/api/v1/predict", json={"scaling_factor": 1.0})
    response = client.get("/api/v1/runs?limit=5")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
