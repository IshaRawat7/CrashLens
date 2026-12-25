
import pytest
from fastapi.testclient import TestClient

from api.main import app
from database import db_manager


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test_crashlens.db"
    monkeypatch.setattr(db_manager, "DB_PATH", test_db)

    db_manager.initialize_database()

    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_overview_endpoint(client):
    response = client.get("/api/overview")

    assert response.status_code == 200

    data = response.json()
    assert data["total_events"] == 0
    assert data["total_alerts"] == 0
    assert data["severity_counts"] == {}
    assert data["current_risk"] is None


def test_events_endpoint(client):
    response = client.get("/api/events")

    assert response.status_code == 200
    assert response.json()["events"] == []
    assert response.json()["count"] == 0


def test_alerts_endpoint(client):
    response = client.get("/api/alerts")

    assert response.status_code == 200
    assert response.json()["alerts"] == []
    assert response.json()["count"] == 0


def test_risk_history_endpoint(client):
    response = client.get("/api/risk-history")

    assert response.status_code == 200
    assert response.json()["risk_history"] == []
    assert response.json()["count"] == 0


@pytest.mark.parametrize("limit", [0, -1, 501])
def test_events_reject_invalid_limit(client, limit):
    response = client.get(f"/api/events?limit={limit}")

    assert response.status_code == 422


def test_events_respect_limit(client):
    for number in range(3):
        db_manager.save_event({
            "timestamp": f"2026-12-25 12:0{number}:00",
            "level": "ERROR",
            "service": "test-service",
            "message": f"Test event {number}",
            "source": "test",
        })

    response = client.get("/api/events?limit=2")

    assert response.status_code == 200
    assert response.json()["count"] == 2
    assert len(response.json()["events"]) == 2


def test_incidents_group_repeated_events(client):
    for number in range(3):
        db_manager.save_event({
            "timestamp": f"2026-12-25 13:0{number}:00",
            "level": "ERROR",
            "service": "payment-service",
            "message": f"Request {number + 100} failed",
            "source": "test",
        })

    response = client.get("/api/incidents")

    assert response.status_code == 200
    data = response.json()

    assert data["count"] == 1
    assert data["incidents"][0]["count"] == 3
    assert data["incidents"][0]["severity"] == "High"


def test_incidents_classify_critical_event(client):
    db_manager.save_event({
        "timestamp": "2026-12-25 13:15:00",
        "level": "CRITICAL",
        "service": "database-service",
        "message": "Database unavailable",
        "source": "test",
    })

    response = client.get("/api/incidents")

    assert response.status_code == 200
    data = response.json()

    assert data["count"] == 1
    assert data["incidents"][0]["severity"] == "High"
