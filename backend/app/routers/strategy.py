from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from ..schemas import StrategyInput, StrategyOptimizationResponse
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
async def actual_comparison() -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        content={
            "error": "comparison_not_integrated",
            "detail": "Actual strategy comparison data is not integrated during the backend foundation phase.",
            "status_code": 501,
        },
    )
