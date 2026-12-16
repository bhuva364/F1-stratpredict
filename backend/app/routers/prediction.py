from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from ..schemas import PredictionInput

router = APIRouter(prefix="/api/predict", tags=["Prediction"])


@router.post("")
async def predict(_: PredictionInput) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        content={
            "error": "model_not_integrated",
            "detail": "The trained model is not integrated during the backend foundation phase.",
            "status_code": 501,
        },
    )
