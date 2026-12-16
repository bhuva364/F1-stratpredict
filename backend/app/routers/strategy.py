from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from ..schemas import StrategyInput

router = APIRouter(prefix="/api/strategy", tags=["Strategy"])


@router.post("/optimize")
async def optimize(_: StrategyInput) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        content={
            "error": "optimizer_not_integrated",
            "detail": "The empirical strategy optimizer is not integrated during the backend foundation phase.",
            "status_code": 501,
        },
    )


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
