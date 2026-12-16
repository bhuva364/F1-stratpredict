from fastapi import APIRouter, HTTPException

from ..schemas import FeatureImportanceResponse, TyreCurvesResponse
from ..services.analytics_service import (
    AnalyticsDataError,
    get_feature_importance,
    get_tyre_curves,
)

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/feature-importance", response_model=FeatureImportanceResponse)
def feature_importance() -> FeatureImportanceResponse:
    try:
        return FeatureImportanceResponse(**get_feature_importance())
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AnalyticsDataError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/tyre-curves", response_model=TyreCurvesResponse)
def tyre_curves() -> TyreCurvesResponse:
    try:
        return TyreCurvesResponse(**get_tyre_curves())
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AnalyticsDataError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
