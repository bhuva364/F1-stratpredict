import logging
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from ..utils.runtime_paths import resolve_runtime_backend_root


logger = logging.getLogger("f1_stratpredict")
MODEL_NAME = "HistGradientBoostingRegressor"
TARGET_VARIABLE = "lap_time_change_3"
FEATURE_NAMES = [
    "tyre_age",
    "compound",
    "lap_number",
    "total_laps",
    "race_progress",
    "driver",
    "team",
    "circuit",
]
BACKEND_ROOT = resolve_runtime_backend_root(__file__)
MODEL_PATH = BACKEND_ROOT / "artifacts" / "f1_stratpredict_model.joblib"


@lru_cache
def load_prediction_model() -> Any:
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(f"Prediction model artifact not found: {MODEL_PATH.name}")

    try:
        model = joblib.load(MODEL_PATH)
    except Exception as exc:
        logger.exception("Failed to load prediction model")
        raise RuntimeError("The saved prediction model could not be loaded.") from exc

    model_features = getattr(model, "feature_names_in_", None)
    if model_features is not None:
        actual_features = [str(feature) for feature in model_features]
        if actual_features != FEATURE_NAMES:
            raise RuntimeError("The prediction model feature schema does not match the API contract.")

    return model


def predict_lap_time_change(input_data: dict[str, Any]) -> dict[str, Any]:
    model = load_prediction_model()
    frame = pd.DataFrame([{feature: input_data[feature] for feature in FEATURE_NAMES}])

    try:
        prediction = float(model.predict(frame)[0])
    except Exception as exc:
        logger.exception("Prediction inference failed")
        raise RuntimeError("The saved model could not generate a prediction.") from exc

    if prediction != prediction:
        raise RuntimeError("The saved model returned an invalid prediction.")

    return {
        "prediction": prediction,
        "target_variable": TARGET_VARIABLE,
        "target_description": (
            "Predicted relative lap-time change compared with the median of the "
            "first three laps of the tyre stint. This is not absolute lap time "
            "or a direct measured tyre-degradation value."
        ),
        "model_name": MODEL_NAME,
        "input_summary": input_data,
    }
