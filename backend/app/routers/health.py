from fastapi import APIRouter, Depends

from ..config import Settings
from ..dependencies import settings_dependency
from ..schemas import HealthResponse

router = APIRouter(tags=["General"])


@router.get("/health", response_model=HealthResponse)
async def health(settings: Settings = Depends(settings_dependency)) -> HealthResponse:
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        version=settings.app_version,
    )
