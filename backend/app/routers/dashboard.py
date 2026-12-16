from fastapi import APIRouter, HTTPException

from ..schemas import DashboardSummaryResponse
from ..services.analytics_service import (
    AnalyticsDataError,
    get_dashboard_summary,
)

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummaryResponse)
def dashboard_summary() -> DashboardSummaryResponse:
    try:
        return DashboardSummaryResponse(**get_dashboard_summary())
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AnalyticsDataError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
