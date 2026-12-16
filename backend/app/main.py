import logging

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .exceptions import (
    http_exception_handler,
    validation_exception_handler,
)
from .routers import analytics, dashboard, health, prediction, strategy
from .schemas import RootResponse


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("f1_stratpredict")
settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Formula 1 tyre degradation and pit-stop strategy analytics API",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(Exception, http_exception_handler)

app.include_router(health.router)
app.include_router(dashboard.router)
app.include_router(prediction.router)
app.include_router(strategy.router)
app.include_router(analytics.router)


@app.get("/", response_model=RootResponse, tags=["General"])
async def root() -> RootResponse:
    return RootResponse(
        name=settings.app_name,
        description="Formula 1 tyre degradation and pit-stop strategy analytics",
        documentation="/docs",
        health="/health",
    )


logger.info("%s initialized", settings.app_name)
