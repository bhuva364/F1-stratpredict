import importlib.util
import logging
import math
import sys
from functools import lru_cache
from pathlib import Path
from types import ModuleType
from typing import Any

import pandas as pd

from ..utils.runtime_paths import (
    REQUIRED_BACKEND_ARTIFACTS,
    resolve_runtime_roots,
    runtime_backend_root_candidates,
    runtime_project_root_candidates,
)


logger = logging.getLogger("f1_stratpredict")
EXPECTED_COLUMNS = {
    "compound",
    "tyre_age",
    "no_correction",
    "observations",
    "correction_0.03",
    "correction_0.05",
    "correction_0.07",
}
EXPECTED_COMPOUNDS = {"SOFT", "MEDIUM", "HARD"}
CIRCUIT = "Bahrain International Circuit"
RACE_LAPS = 57
MIN_STINT_LENGTH = 5
PIT_LOSS_SECONDS = 23.115
FUEL_BURN_KG_PER_LAP = 1.5
PROJECT_ROOT_CANDIDATES = runtime_project_root_candidates(__file__)
BACKEND_ROOT_CANDIDATES = runtime_backend_root_candidates(__file__)
PROJECT_ROOT, BACKEND_ROOT = resolve_runtime_roots(__file__)
ARTIFACTS_DIR = BACKEND_ROOT / "artifacts"
OPTIMIZER_PATH = PROJECT_ROOT / "strategy_optimizer.py"
CURVES_PATH = ARTIFACTS_DIR / "tyre_age_curves.csv"
REQUIRED_ARTIFACTS = REQUIRED_BACKEND_ARTIFACTS

for candidate in PROJECT_ROOT_CANDIDATES:
    optimizer_candidate = candidate / "strategy_optimizer.py"
    logger.info(
        "Runtime project-root candidate: root=%s optimizer_path=%s optimizer_exists=%s",
        candidate,
        optimizer_candidate,
        optimizer_candidate.is_file(),
    )
for candidate in BACKEND_ROOT_CANDIDATES:
    artifact_candidate = candidate / "artifacts"
    logger.info(
        "Runtime backend-root candidate: root=%s artifact_dir=%s artifact_dir_exists=%s",
        candidate,
        artifact_candidate,
        artifact_candidate.is_dir(),
    )
    for artifact_name in REQUIRED_ARTIFACTS:
        artifact_path = artifact_candidate / artifact_name
        logger.info(
            "Runtime artifact candidate: path=%s exists=%s",
            artifact_path,
            artifact_path.is_file(),
        )
logger.info("Runtime project root resolved to %s", PROJECT_ROOT)
logger.info("Runtime backend root resolved to %s", BACKEND_ROOT)
logger.info(
    "Strategy optimizer check: path=%s exists=%s",
    OPTIMIZER_PATH,
    OPTIMIZER_PATH.is_file(),
)
logger.info(
    "Backend artifact directory check: path=%s exists=%s",
    ARTIFACTS_DIR,
    ARTIFACTS_DIR.is_dir(),
)
for artifact_name in REQUIRED_ARTIFACTS:
    artifact_path = ARTIFACTS_DIR / artifact_name
    logger.info(
        "Backend artifact check: path=%s exists=%s",
        artifact_path,
        artifact_path.is_file(),
    )


class StrategyDataError(RuntimeError):
    """Raised when the empirical strategy data is missing or invalid."""


@lru_cache
def _load_optimizer() -> ModuleType:
    if not OPTIMIZER_PATH.is_file():
        logger.error(
            "Strategy optimizer check failed: path=%s exists=False",
            OPTIMIZER_PATH,
        )
        raise FileNotFoundError(
            f"The existing strategy optimizer file is missing: {OPTIMIZER_PATH}"
        )

    spec = importlib.util.spec_from_file_location(
        "f1_stratpredict_existing_strategy_optimizer",
        OPTIMIZER_PATH,
    )
    if spec is None or spec.loader is None:
        raise StrategyDataError("The existing strategy optimizer could not be imported.")

    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    write_bytecode = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(module)
    except Exception as exc:
        sys.modules.pop(spec.name, None)
        logger.exception("Failed to import existing strategy optimizer")
        raise StrategyDataError("The existing strategy optimizer could not be loaded.") from exc
    finally:
        sys.dont_write_bytecode = write_bytecode
    return module


@lru_cache
def load_tyre_curves() -> pd.DataFrame:
    if not CURVES_PATH.is_file():
        raise FileNotFoundError("The tyre-age curve artifact is missing.")

    try:
        curves = pd.read_csv(CURVES_PATH)
    except (OSError, pd.errors.ParserError, UnicodeDecodeError) as exc:
        logger.exception("Failed to read tyre-age curves")
        raise StrategyDataError("The tyre-age curve artifact could not be read.") from exc

    missing_columns = EXPECTED_COLUMNS.difference(curves.columns)
    if missing_columns:
        raise StrategyDataError(
            f"The tyre-age curve artifact is missing columns: {sorted(missing_columns)}"
        )
    if curves.empty:
        raise StrategyDataError("The tyre-age curve artifact contains no rows.")
    if curves[list(EXPECTED_COLUMNS)].isna().any().any():
        raise StrategyDataError("The tyre-age curve artifact contains missing values.")

    try:
        curves["tyre_age"] = pd.to_numeric(curves["tyre_age"], errors="raise")
        curves["observations"] = pd.to_numeric(curves["observations"], errors="raise")
        for column in EXPECTED_COLUMNS - {"compound", "tyre_age", "observations"}:
            curves[column] = pd.to_numeric(curves[column], errors="raise")
    except (TypeError, ValueError) as exc:
        raise StrategyDataError("The tyre-age curve artifact contains non-numeric curve data.") from exc

    numeric_columns = EXPECTED_COLUMNS - {"compound"}
    if not all(
        math.isfinite(float(value))
        for column in numeric_columns
        for value in curves[column]
    ):
        raise StrategyDataError("The tyre-age curve artifact contains non-finite values.")
    if (curves["observations"] <= 0).any():
        raise StrategyDataError("Curve observations must be positive.")
    if (curves["tyre_age"] < 4).any() or (curves["tyre_age"] % 1 != 0).any():
        raise StrategyDataError("Curve tyre ages must be integer values of at least four.")
    if curves.duplicated(subset=["compound", "tyre_age"]).any():
        raise StrategyDataError("The tyre-age curve artifact has duplicate compound-age rows.")

    available_compounds = set(curves["compound"].astype(str).str.upper())
    if not EXPECTED_COMPOUNDS.issubset(available_compounds):
        raise StrategyDataError("The tyre-age curve artifact is missing a required dry compound.")

    return curves


@lru_cache(maxsize=4)
def optimize_strategy(fuel_sensitivity: float, race_laps: int = RACE_LAPS) -> dict[str, Any]:
    if race_laps != RACE_LAPS:
        raise ValueError(f"This optimizer configuration supports {RACE_LAPS} race laps.")

    optimizer = _load_optimizer()
    curves = load_tyre_curves()
    try:
        result = optimizer.optimize_strategies(
            curves,
            race_laps=RACE_LAPS,
            compounds=["SOFT", "MEDIUM", "HARD"],
            fuel_sensitivities=[fuel_sensitivity],
            pit_loss=PIT_LOSS_SECONDS,
        )
    except (ValueError, KeyError) as exc:
        logger.exception("Strategy optimization failed")
        raise StrategyDataError("The optimizer could not process the available tyre curves.") from exc

    best = optimizer.get_best_strategy(result, fuel_sensitivity)
    if best is None:
        raise StrategyDataError(
            f"No coverage-valid strategies were found for fuel sensitivity {fuel_sensitivity:.2f}."
        )

    candidates_frame = result["best_strategies"]
    candidates = candidates_frame.to_dict(orient="records")
    audit_frame = result["audit"]
    audit = audit_frame.iloc[0].to_dict()

    return {
        "best_strategy": _serialize_candidate(best),
        "top_candidates": [_serialize_candidate(candidate) for candidate in candidates],
        "audit": {key: _native_number(value) for key, value in audit.items()},
        "circuit": CIRCUIT,
        "race_laps": RACE_LAPS,
        "fuel_sensitivity": fuel_sensitivity,
        "fuel_burn_kg_per_lap": FUEL_BURN_KG_PER_LAP,
        "available_compounds": ["SOFT", "MEDIUM", "HARD"],
        "minimum_stint_length": MIN_STINT_LENGTH,
        "pit_loss_per_stop_seconds": PIT_LOSS_SECONDS,
        "estimated_cost_explanation": (
            "Estimated cost is a relative score calculated from empirical tyre-age curves "
            "and assumed pit loss; it is not total race time in seconds. Fuel sensitivity "
            "is an assumed correction, not measured telemetry."
        ),
    }


def _serialize_candidate(candidate: dict[str, Any]) -> dict[str, Any]:
    stint_plan = candidate["stint_plan"]
    return {
        "fuel_sensitivity": float(candidate["fuel_sensitivity"]),
        "stops": int(candidate["stops"]),
        "compound_plan": str(candidate["compound_plan"]),
        "stint_plan": str(stint_plan),
        "stint_lengths": [
            int(length) for length in candidate.get("stint_lengths", stint_plan.split(" → "))
        ],
        "tyre_cost": float(candidate["tyre_cost"]),
        "pit_loss": float(candidate["pit_loss"]),
        "estimated_cost": float(candidate["estimated_cost"]),
    }


def _native_number(value: Any) -> Any:
    if hasattr(value, "item"):
        return value.item()
    return value
