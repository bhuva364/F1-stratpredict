import pandas as pd
import pytest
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


def test_prediction_route_validates_lap_order() -> None:
    response = client.post(
        "/api/predict",
        json={
            "tyre_age": 10,
            "compound": "MEDIUM",
            "lap_number": 58,
            "total_laps": 57,
            "race_progress": 0.26,
            "driver": "VER",
            "team": "Red Bull",
            "circuit": "Bahrain",
        },
    )
    assert response.status_code == 422
    assert response.json()["error"] == "validation_error"


def test_prediction_route_returns_saved_model_prediction() -> None:
    response = client.post(
        "/api/predict",
        json={
            "tyre_age": 10,
            "compound": "MEDIUM",
            "lap_number": 15,
            "total_laps": 57,
            "race_progress": 0.26,
            "driver": "VER",
            "team": "Red Bull",
            "circuit": "Bahrain",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["model_name"] == "HistGradientBoostingRegressor"
    assert payload["target_variable"] == "lap_time_change_3"
    assert isinstance(payload["prediction"], float)


@pytest.mark.parametrize(
    ("sensitivity", "expected_compounds", "expected_stints"),
    [
        (0.00, ["MEDIUM", "HARD"], [14, 43]),
        (0.03, ["HARD", "MEDIUM"], [25, 32]),
        (0.05, ["MEDIUM", "HARD"], [32, 25]),
        (0.07, ["HARD", "MEDIUM"], [25, 32]),
    ],
)
def test_optimizer_returns_valid_top_candidates(
    sensitivity: float,
    expected_compounds: list[str],
    expected_stints: list[int],
) -> None:
    response = client.post(
        "/api/strategy/optimize",
        json={"fuel_sensitivity": sensitivity},
    )
    assert response.status_code == 200
    payload = response.json()
    best = payload["best_strategy"]
    assert best["compound_plan"].split(" → ") == expected_compounds
    assert best["stint_lengths"] == expected_stints
    assert best["stops"] == 1
    assert payload["fuel_sensitivity"] == sensitivity
    assert payload["circuit"] == "Bahrain International Circuit"
    assert payload["fuel_burn_kg_per_lap"] == 1.5
    assert payload["available_compounds"] == ["SOFT", "MEDIUM", "HARD"]
    assert payload["race_laps"] == 57
    assert "not total race time" in payload["estimated_cost_explanation"]
    assert payload["audit"]["coverage_valid_strategies"] > 0

    curves = pd.read_csv("artifacts/tyre_age_curves.csv").set_index(
        ["compound", "tyre_age"]
    )
    curve_column = "no_correction" if sensitivity == 0 else f"correction_{sensitivity:.2f}"
    seen = set()
    for candidate in payload["top_candidates"]:
        compounds = candidate["compound_plan"].split(" → ")
        lengths = candidate["stint_lengths"]
        assert len(compounds) == candidate["stops"] + 1
        assert len(set(compounds)) >= 2
        assert all(length >= 5 for length in lengths)
        assert sum(lengths) == 57
        plan_key = (
            candidate["stops"],
            candidate["compound_plan"],
            candidate["stint_plan"],
        )
        assert plan_key not in seen
        seen.add(plan_key)
        for compound, length in zip(compounds, lengths):
            for age in range(4, length + 1):
                assert (compound, age) in curves.index
                assert pd.notna(curves.loc[(compound, age), curve_column])
        assert candidate["estimated_cost"] == pytest.approx(
            candidate["tyre_cost"] + candidate["pit_loss"]
        )


def test_optimizer_rejects_unsupported_sensitivity() -> None:
    response = client.post(
        "/api/strategy/optimize",
        json={"fuel_sensitivity": 0.02},
    )
    assert response.status_code == 422
