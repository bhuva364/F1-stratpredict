import json
import logging
import math
from pathlib import Path
from typing import Any

import pandas as pd

from .strategy_service import StrategyDataError, optimize_strategy
from ..utils.runtime_paths import resolve_runtime_backend_root


logger = logging.getLogger("f1_stratpredict")
BACKEND_ROOT = resolve_runtime_backend_root(__file__)
ARTIFACTS_DIR = BACKEND_ROOT / "artifacts"
MODEL_METRICS_PATH = ARTIFACTS_DIR / "model_metrics.json"
FEATURE_IMPORTANCE_PATH = ARTIFACTS_DIR / "feature_importance.csv"
TYRE_CURVES_PATH = ARTIFACTS_DIR / "tyre_age_curves.csv"
STRATEGY_COMPARISON_PATH = ARTIFACTS_DIR / "strategy_comparison.csv"
FUEL_SENSITIVITIES = [0.00, 0.03, 0.05, 0.07]
DRY_COMPOUNDS = {"SOFT", "MEDIUM", "HARD"}
SIMULATOR_OBSERVATION_THRESHOLD = 30
ACTUAL_OBSERVATION_THRESHOLD = 15
ACTUAL_STRATEGY_METADATA = {
    "driver": "Max Verstappen",
    "season": 2024,
    "circuit": "Bahrain International Circuit",
    "compound_plan": ["SOFT", "HARD", "SOFT"],
    "stint_lengths": [17, 20, 20],
    "stops": 2,
}


class AnalyticsDataError(RuntimeError):
    """Raised when an exported analytics artifact is invalid."""


def get_dashboard_summary() -> dict[str, Any]:
    metrics = _load_model_metrics(MODEL_METRICS_PATH)
    curves = _load_tyre_curves(TYRE_CURVES_PATH)
    comparison = _load_strategy_comparison(STRATEGY_COMPARISON_PATH)

    return {
        "model_name": metrics["model"],
        "target_variable": metrics["target"],
        "test_metrics": {
            "mae": metrics["test_metrics"]["MAE"],
            "rmse": metrics["test_metrics"]["RMSE"],
            "r2": metrics["test_metrics"]["R2"],
        },
        "dummy_baseline": {
            "mae": metrics["dummy_baseline"]["MAE"],
            "rmse": metrics["dummy_baseline"]["RMSE"],
            "r2": metrics["dummy_baseline"]["R2"],
        },
        "mae_improvement_percent": metrics["improvement"]["MAE_reduction_percent"],
        "rmse_improvement_percent": metrics["improvement"]["RMSE_reduction_percent"],
        "test_samples": metrics["test_samples"],
        "available_compounds": sorted(
            set(curves["compound"].str.upper()).intersection(DRY_COMPOUNDS)
        ),
        "fuel_sensitivity_scenarios": comparison["fuel_sensitivity"].tolist(),
    }


def get_feature_importance() -> dict[str, Any]:
    frame = _read_csv(
        FEATURE_IMPORTANCE_PATH,
        required_columns={"Feature", "Importance"},
        artifact_name="feature_importance.csv",
    )
    if frame.empty:
        raise AnalyticsDataError("feature_importance.csv contains no feature rows.")
    if frame["Feature"].isna().any() or frame["Feature"].astype(str).str.strip().eq("").any():
        raise AnalyticsDataError("feature_importance.csv contains an empty feature name.")
    if frame["Feature"].duplicated().any():
        raise AnalyticsDataError("feature_importance.csv contains duplicate feature names.")

    frame["Importance"] = _numeric_column(frame, "Importance", "feature_importance.csv")
    frame = frame.sort_values("Importance", ascending=False, kind="stable")
    features = [
        {"feature_name": str(row.Feature), "importance": float(row.Importance)}
        for row in frame.itertuples(index=False)
    ]
    return {"features": features}


def get_tyre_curves() -> dict[str, Any]:
    frame = _load_tyre_curves(TYRE_CURVES_PATH)
    curves = []
    for row in frame.sort_values(["compound", "tyre_age"]).itertuples(index=False):
        curves.append(
            {
                "compound": str(row.compound),
                "tyre_age": int(row.tyre_age),
                "no_correction": float(row.no_correction),
                "fuel_corrected_curves": {
                    "0.03": float(row.correction_0_03),
                    "0.05": float(row.correction_0_05),
                    "0.07": float(row.correction_0_07),
                },
                "observations": int(row.observations),
            }
        )
    return {
        "curves": curves,
        "fuel_sensitivities": FUEL_SENSITIVITIES[1:],
    }


def get_actual_comparison() -> dict[str, Any]:
    comparison = _load_strategy_comparison(STRATEGY_COMPARISON_PATH)
    comparisons = []

    for row in comparison.itertuples(index=False):
        sensitivity = float(row.fuel_sensitivity)
        try:
            optimizer_result = optimize_strategy(
                fuel_sensitivity=sensitivity,
                race_laps=57,
            )
        except FileNotFoundError:
            logger.exception(
                "Required strategy artifact is missing for sensitivity %.2f",
                sensitivity,
            )
            raise
        except (StrategyDataError, ValueError) as exc:
            logger.exception(
                "Unable to compute simulator strategy for sensitivity %.2f",
                sensitivity,
            )
            raise AnalyticsDataError(
                f"Unable to calculate the simulator strategy for fuel sensitivity {sensitivity:.2f}."
            ) from exc

        simulator = optimizer_result["best_strategy"]
        if not math.isclose(
            simulator["estimated_cost"],
            float(row.simulator_cost),
            rel_tol=0,
            abs_tol=0.00001,
        ):
            raise AnalyticsDataError(
                "The simulator cost in strategy_comparison.csv does not match the optimizer output."
            )

        comparisons.append(
            {
                "fuel_sensitivity": sensitivity,
                "simulator_strategy": {
                    "compound_plan": simulator["compound_plan"].split(" → "),
                    "stint_lengths": simulator["stint_lengths"],
                    "stops": simulator["stops"],
                },
                "simulator_estimated_cost": float(row.simulator_cost),
                "actual_estimated_cost": float(row.actual_cost),
                "cost_difference": float(row.difference),
                "actual_stops": ACTUAL_STRATEGY_METADATA["stops"],
            }
        )

    return {
        "actual_strategy": ACTUAL_STRATEGY_METADATA,
        "comparisons": comparisons,
        "simulator_curve_observation_threshold": SIMULATOR_OBSERVATION_THRESHOLD,
        "actual_curve_observation_threshold": ACTUAL_OBSERVATION_THRESHOLD,
        "estimated_cost_explanation": (
            "Costs are relative estimated strategy scores, not total race time. "
            "Fuel sensitivity is an assumption, not measured telemetry."
        ),
    }


def _load_model_metrics(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Required analytics artifact is missing: {path.name}")
    try:
        with path.open("r", encoding="utf-8") as metrics_file:
            metrics = json.load(metrics_file)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        logger.exception("Unable to read model metrics artifact")
        raise AnalyticsDataError("model_metrics.json is not valid JSON.") from exc
    if not isinstance(metrics, dict):
        raise AnalyticsDataError("model_metrics.json must contain a JSON object.")

    required_keys = {"model", "target", "test_samples", "test_metrics", "dummy_baseline", "improvement"}
    missing = required_keys.difference(metrics)
    if missing:
        raise AnalyticsDataError(f"model_metrics.json is missing keys: {sorted(missing)}")
    for section in ("test_metrics", "dummy_baseline"):
        if not isinstance(metrics[section], dict) or not {"MAE", "RMSE", "R2"}.issubset(metrics[section]):
            raise AnalyticsDataError(f"model_metrics.json has invalid {section} metrics.")
        for key in ("MAE", "RMSE", "R2"):
            metrics[section][key] = _finite_number(metrics[section][key], f"{section}.{key}")
    if not isinstance(metrics["improvement"], dict):
        raise AnalyticsDataError("model_metrics.json has invalid improvement metrics.")
    for key in ("MAE_reduction_percent", "RMSE_reduction_percent"):
        if key not in metrics["improvement"]:
            raise AnalyticsDataError(f"model_metrics.json is missing improvement value {key}.")
        metrics["improvement"][key] = _finite_number(
            metrics["improvement"][key],
            f"improvement.{key}",
        )
    if not isinstance(metrics["test_samples"], int) or metrics["test_samples"] <= 0:
        raise AnalyticsDataError("model_metrics.json has invalid test_samples.")
    if not isinstance(metrics["model"], str) or not metrics["model"].strip():
        raise AnalyticsDataError("model_metrics.json has an invalid model name.")
    if not isinstance(metrics["target"], str) or not metrics["target"].strip():
        raise AnalyticsDataError("model_metrics.json has an invalid target name.")
    return metrics


def _load_tyre_curves(path: Path) -> pd.DataFrame:
    required_columns = {
        "compound",
        "tyre_age",
        "no_correction",
        "observations",
        "correction_0.03",
        "correction_0.05",
        "correction_0.07",
    }
    frame = _read_csv(path, required_columns, "tyre_age_curves.csv")
    if frame.empty:
        raise AnalyticsDataError("tyre_age_curves.csv contains no curve rows.")
    if frame[list(required_columns)].isna().any().any():
        raise AnalyticsDataError("tyre_age_curves.csv contains missing values.")
    if frame["compound"].astype(str).str.strip().eq("").any():
        raise AnalyticsDataError("tyre_age_curves.csv contains an empty compound.")
    for column in required_columns - {"compound"}:
        frame[column] = _numeric_column(frame, column, "tyre_age_curves.csv")
    if (frame["tyre_age"] < 4).any() or (frame["tyre_age"] % 1 != 0).any():
        raise AnalyticsDataError("tyre_age_curves.csv contains an invalid tyre age.")
    if (frame["observations"] <= 0).any() or (frame["observations"] % 1 != 0).any():
        raise AnalyticsDataError("tyre_age_curves.csv contains invalid observation counts.")
    if (frame["observations"] < SIMULATOR_OBSERVATION_THRESHOLD).any():
        raise AnalyticsDataError(
            "tyre_age_curves.csv contains rows below the simulator's 30-observation threshold."
        )
    if frame.duplicated(subset=["compound", "tyre_age"]).any():
        raise AnalyticsDataError("tyre_age_curves.csv contains duplicate compound-age rows.")
    available = set(frame["compound"].astype(str).str.upper())
    if not DRY_COMPOUNDS.issubset(available):
        raise AnalyticsDataError("tyre_age_curves.csv is missing one or more dry compounds.")
    return frame.rename(
        columns={
            "correction_0.03": "correction_0_03",
            "correction_0.05": "correction_0_05",
            "correction_0.07": "correction_0_07",
        }
    )


def _load_strategy_comparison(path: Path) -> pd.DataFrame:
    required_columns = {"fuel_sensitivity", "simulator_cost", "actual_cost", "difference"}
    frame = _read_csv(path, required_columns, "strategy_comparison.csv")
    if frame.empty:
        raise AnalyticsDataError("strategy_comparison.csv contains no comparison rows.")
    for column in required_columns:
        frame[column] = _numeric_column(frame, column, "strategy_comparison.csv")

    sensitivities = frame["fuel_sensitivity"].tolist()
    if sorted(sensitivities) != FUEL_SENSITIVITIES:
        raise AnalyticsDataError(
            "strategy_comparison.csv must contain each supported fuel sensitivity exactly once."
        )
    if frame["fuel_sensitivity"].duplicated().any():
        raise AnalyticsDataError("strategy_comparison.csv contains duplicate fuel scenarios.")
    if not all(
        math.isclose(row.difference, row.actual_cost - row.simulator_cost, abs_tol=0.00001)
        for row in frame.itertuples(index=False)
    ):
        raise AnalyticsDataError("strategy_comparison.csv contains inconsistent cost differences.")
    return frame.sort_values("fuel_sensitivity").reset_index(drop=True)


def _read_csv(path: Path, required_columns: set[str], artifact_name: str) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(f"Required analytics artifact is missing: {artifact_name}")
    try:
        frame = pd.read_csv(path)
    except (OSError, pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError) as exc:
        logger.exception("Unable to read %s", artifact_name)
        raise AnalyticsDataError(f"{artifact_name} could not be read as a valid CSV.") from exc
    missing = required_columns.difference(frame.columns)
    if missing:
        raise AnalyticsDataError(
            f"{artifact_name} is missing columns: {sorted(missing)}"
        )
    return frame


def _numeric_column(frame: pd.DataFrame, column: str, artifact_name: str) -> pd.Series:
    try:
        values = pd.to_numeric(frame[column], errors="raise")
    except (TypeError, ValueError) as exc:
        raise AnalyticsDataError(f"{artifact_name} contains invalid values in {column}.") from exc
    if not values.map(lambda value: math.isfinite(float(value))).all():
        raise AnalyticsDataError(f"{artifact_name} contains non-finite values in {column}.")
    return values


def _finite_number(value: Any, field: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise AnalyticsDataError(f"model_metrics.json contains an invalid value for {field}.") from exc
    if not math.isfinite(number):
        raise AnalyticsDataError(f"model_metrics.json contains a non-finite value for {field}.")
    return number
