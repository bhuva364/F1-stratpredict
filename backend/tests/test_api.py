import json
from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from app.main import app
from app.services import analytics_service, prediction_service, strategy_service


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


def test_saved_model_preserves_pipeline_and_feature_order() -> None:
    model = prediction_service.load_prediction_model()
    assert isinstance(model, Pipeline)
    assert isinstance(model.named_steps["preprocessor"], ColumnTransformer)
    assert isinstance(model.named_steps["model"], HistGradientBoostingRegressor)
    assert list(model.feature_names_in_) == prediction_service.FEATURE_NAMES

    categorical_pipeline = model.named_steps["preprocessor"].named_transformers_["cat"]
    encoder = next(
        step for step in categorical_pipeline.named_steps.values()
        if isinstance(step, OneHotEncoder)
    )
    assert encoder.handle_unknown == "ignore"
    input_data = {
        "tyre_age": 10,
        "compound": "MEDIUM",
        "lap_number": 15,
        "total_laps": 57,
        "race_progress": 0.26,
        "driver": "VER",
        "team": "Red Bull",
        "circuit": "Bahrain",
    }
    frame = pd.DataFrame(
        [{name: input_data[name] for name in prediction_service.FEATURE_NAMES}]
    )
    expected_prediction = float(model.predict(frame)[0])
    actual_prediction = prediction_service.predict_lap_time_change(input_data)["prediction"]
    assert actual_prediction == pytest.approx(expected_prediction)


def test_prediction_route_handles_unseen_categorical_values() -> None:
    response = client.post(
        "/api/predict",
        json={
            "tyre_age": 10,
            "compound": "MEDIUM",
            "lap_number": 15,
            "total_laps": 57,
            "race_progress": 0.26,
            "driver": "UNSEEN_DRIVER",
            "team": "UNSEEN_TEAM",
            "circuit": "UNSEEN_CIRCUIT",
        },
    )
    assert response.status_code == 200
    assert isinstance(response.json()["prediction"], float)


def test_prediction_route_rejects_invalid_categorical_and_numeric_values() -> None:
    valid_input = {
        "tyre_age": 10,
        "compound": "MEDIUM",
        "lap_number": 15,
        "total_laps": 57,
        "race_progress": 0.26,
        "driver": "VER",
        "team": "Red Bull",
        "circuit": "Bahrain",
    }

    invalid_compound = client.post(
        "/api/predict",
        json={**valid_input, "compound": "ULTRA"},
    )
    assert invalid_compound.status_code == 422
    assert invalid_compound.json()["error"] == "validation_error"

    invalid_progress = client.post(
        "/api/predict",
        json={**valid_input, "race_progress": 1.01},
    )
    assert invalid_progress.status_code == 422
    assert invalid_progress.json()["error"] == "validation_error"


def test_prediction_route_returns_service_unavailable_without_model(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(
        prediction_service,
        "MODEL_PATH",
        tmp_path / "missing_model.joblib",
    )
    prediction_service.load_prediction_model.cache_clear()
    try:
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
        assert response.status_code == 503
        assert "missing_model.joblib" in response.json()["error"]
    finally:
        prediction_service.load_prediction_model.cache_clear()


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
        assert candidate["pit_loss"] == pytest.approx(
            candidate["stops"] * payload["pit_loss_per_stop_seconds"]
        )


def test_optimizer_rejects_unsupported_sensitivity() -> None:
    response = client.post(
        "/api/strategy/optimize",
        json={"fuel_sensitivity": 0.02},
    )
    assert response.status_code == 422


def test_dashboard_summary_uses_exported_metrics() -> None:
    response = client.get("/api/dashboard/summary")
    assert response.status_code == 200
    payload = response.json()
    with Path("artifacts/model_metrics.json").open(encoding="utf-8") as metrics_file:
        exported = json.load(metrics_file)
    assert payload["model_name"] == "HistGradientBoostingRegressor"
    assert payload["target_variable"] == "lap_time_change_3"
    assert payload["test_samples"] == 3600
    assert payload["test_metrics"] == {"mae": 1.1656, "rmse": 1.8171, "r2": 0.0857}
    assert payload["dummy_baseline"] == {
        "mae": 1.3248,
        "rmse": 2.015,
        "r2": -0.1243,
    }
    assert payload["mae_improvement_percent"] == 12.02
    assert payload["rmse_improvement_percent"] == 9.82
    assert payload["available_compounds"] == ["HARD", "MEDIUM", "SOFT"]
    assert payload["fuel_sensitivity_scenarios"] == [0, 0.03, 0.05, 0.07]
    assert payload["model_name"] == exported["model"]
    assert payload["target_variable"] == exported["target"]
    assert payload["test_samples"] == exported["test_samples"]
    assert payload["test_metrics"]["mae"] == exported["test_metrics"]["MAE"]
    assert payload["test_metrics"]["rmse"] == exported["test_metrics"]["RMSE"]
    assert payload["test_metrics"]["r2"] == exported["test_metrics"]["R2"]
    assert (
        payload["mae_improvement_percent"]
        == exported["improvement"]["MAE_reduction_percent"]
    )
    assert (
        payload["rmse_improvement_percent"]
        == exported["improvement"]["RMSE_reduction_percent"]
    )
    assert payload["dummy_baseline"]["mae"] == exported["dummy_baseline"]["MAE"]
    assert payload["dummy_baseline"]["rmse"] == exported["dummy_baseline"]["RMSE"]
    assert payload["dummy_baseline"]["r2"] == exported["dummy_baseline"]["R2"]


def test_feature_importance_matches_export_and_is_sorted() -> None:
    response = client.get("/api/analytics/feature-importance")
    assert response.status_code == 200
    expected = pd.read_csv("artifacts/feature_importance.csv")
    actual = response.json()["features"]
    assert len(actual) == len(expected)
    assert actual[0]["feature_name"] == "compound"
    assert actual[0]["importance"] == pytest.approx(0.26295242145942527)
    assert [entry["importance"] for entry in actual] == sorted(
        [entry["importance"] for entry in actual],
        reverse=True,
    )
    exported = dict(zip(expected["Feature"], expected["Importance"]))
    assert {
        item["feature_name"]: item["importance"] for item in actual
    } == pytest.approx(exported)


def test_tyre_curves_match_exported_rows() -> None:
    response = client.get("/api/analytics/tyre-curves")
    assert response.status_code == 200
    actual = response.json()["curves"]
    exported = pd.read_csv("artifacts/tyre_age_curves.csv").set_index(
        ["compound", "tyre_age"]
    )
    assert len(actual) == len(exported)
    for curve in actual:
        row = exported.loc[(curve["compound"], curve["tyre_age"])]
        assert curve["no_correction"] == pytest.approx(row["no_correction"])
        assert curve["fuel_corrected_curves"] == pytest.approx(
            {
                "0.03": row["correction_0.03"],
                "0.05": row["correction_0.05"],
                "0.07": row["correction_0.07"],
            }
        )
        assert curve["observations"] == row["observations"]
        assert curve["observations"] >= 30


def test_actual_comparison_uses_exported_costs_and_computed_strategies() -> None:
    response = client.get("/api/strategy/actual-comparison")
    assert response.status_code == 200
    payload = response.json()
    assert payload["actual_strategy"]["driver"] == "Max Verstappen"
    assert payload["actual_strategy"]["compound_plan"] == ["SOFT", "HARD", "SOFT"]
    assert payload["actual_strategy"]["stint_lengths"] == [17, 20, 20]
    assert payload["actual_strategy"]["stops"] == 2
    assert payload["simulator_curve_observation_threshold"] == 30
    assert payload["actual_curve_observation_threshold"] == 15
    actual = payload["comparisons"]
    exported = pd.read_csv("artifacts/strategy_comparison.csv")
    assert len(actual) == len(exported) == 4
    for row, expected in zip(actual, exported.itertuples(index=False)):
        assert row["fuel_sensitivity"] == expected.fuel_sensitivity
        assert row["simulator_estimated_cost"] == pytest.approx(expected.simulator_cost)
        assert row["actual_estimated_cost"] == pytest.approx(expected.actual_cost)
        assert row["cost_difference"] == pytest.approx(expected.difference)
        assert row["simulator_strategy"]["stops"] >= 1


def test_analytics_missing_artifact_returns_service_unavailable(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(
        analytics_service,
        "FEATURE_IMPORTANCE_PATH",
        tmp_path / "missing.csv",
    )
    response = client.get("/api/analytics/feature-importance")
    assert response.status_code == 503


def test_analytics_invalid_artifact_returns_server_error(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    invalid_file = tmp_path / "feature_importance.csv"
    invalid_file.write_text("Feature,Importance\ncompound,not-a-number\n", encoding="utf-8")
    monkeypatch.setattr(analytics_service, "FEATURE_IMPORTANCE_PATH", invalid_file)
    response = client.get("/api/analytics/feature-importance")
    assert response.status_code == 500


def test_optimizer_returns_service_unavailable_without_curves(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(
        strategy_service,
        "CURVES_PATH",
        tmp_path / "missing_curves.csv",
    )
    strategy_service.load_tyre_curves.cache_clear()
    strategy_service.optimize_strategy.cache_clear()
    try:
        response = client.post("/api/strategy/optimize", json={"fuel_sensitivity": 0.0})
        assert response.status_code == 503
        assert "tyre-age curve artifact is missing" in response.json()["error"]
    finally:
        strategy_service.load_tyre_curves.cache_clear()
        strategy_service.optimize_strategy.cache_clear()


def test_optimizer_rejects_invalid_curve_artifact(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    invalid_file = tmp_path / "invalid_curves.csv"
    invalid_file.write_text("compound,tyre_age\nSOFT,4\n", encoding="utf-8")
    monkeypatch.setattr(strategy_service, "CURVES_PATH", invalid_file)
    strategy_service.load_tyre_curves.cache_clear()
    strategy_service.optimize_strategy.cache_clear()
    try:
        response = client.post("/api/strategy/optimize", json={"fuel_sensitivity": 0.0})
        assert response.status_code == 500
        assert "missing columns" in response.json()["error"]
    finally:
        strategy_service.load_tyre_curves.cache_clear()
        strategy_service.optimize_strategy.cache_clear()


def test_actual_comparison_returns_service_unavailable_without_curves(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(
        strategy_service,
        "CURVES_PATH",
        tmp_path / "missing_curves.csv",
    )
    strategy_service.load_tyre_curves.cache_clear()
    strategy_service.optimize_strategy.cache_clear()
    try:
        response = client.get("/api/strategy/actual-comparison")
        assert response.status_code == 503
        assert "tyre-age curve artifact is missing" in response.json()["error"]
    finally:
        strategy_service.load_tyre_curves.cache_clear()
        strategy_service.optimize_strategy.cache_clear()
