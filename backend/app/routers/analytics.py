from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


def _not_integrated(name: str) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        content={
            "error": "analytics_not_integrated",
            "detail": f"{name} is not integrated during the backend foundation phase.",
            "status_code": 501,
        },
    )


@router.get("/feature-importance")
async def feature_importance() -> JSONResponse:
    return _not_integrated("Feature importance")


@router.get("/tyre-curves")
async def tyre_curves() -> JSONResponse:
    return _not_integrated("Tyre curves")
