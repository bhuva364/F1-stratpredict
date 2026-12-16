from fastapi import APIRouter, HTTPException

from ..schemas import PredictionInput, PredictionOutput
from ..services.prediction_service import predict_lap_time_change

router = APIRouter(prefix="/api/predict", tags=["Prediction"])


@router.post("", response_model=PredictionOutput)
async def predict(input_data: PredictionInput) -> PredictionOutput:
    try:
        result = predict_lap_time_change(input_data.model_dump())
        return PredictionOutput(**result)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
