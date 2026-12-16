from fastapi import APIRouter, HTTPException

from ..schemas import (
    ActualComparisonResponse,
    StrategyInput,
    StrategyOptimizationResponse,
)
from ..services.analytics_service import (
    AnalyticsDataError,
    get_actual_comparison,
)
from ..services.strategy_service import (
    StrategyDataError,
    optimize_strategy,
)

router = APIRouter(prefix="/api/strategy", tags=["Strategy"])


@router.post("/optimize")
def optimize(input_data: StrategyInput) -> StrategyOptimizationResponse:
    try:
        return StrategyOptimizationResponse(
            **optimize_strategy(
                fuel_sensitivity=input_data.fuel_sensitivity,
                race_laps=input_data.race_laps,
            )
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except StrategyDataError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/actual-comparison")
def actual_comparison() -> ActualComparisonResponse:
    try:
        return ActualComparisonResponse(**get_actual_comparison())
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AnalyticsDataError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
