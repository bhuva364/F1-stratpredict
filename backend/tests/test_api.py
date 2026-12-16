from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_root() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["documentation"] == "/docs"
    assert response.json()["health"] == "/health"


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_docs_available() -> None:
    response = client.get("/docs")
    assert response.status_code == 200


def test_prediction_route_validates_input() -> None:
    response = client.post("/api/predict", json={"tyre_age": 3})
    assert response.status_code == 422
    assert response.json()["error"] == "validation_error"


def test_unimplemented_routes_return_explicit_status() -> None:
    response = client.get("/api/dashboard/summary")
    assert response.status_code == 501
    assert response.json()["error"] == "phase_not_implemented"
