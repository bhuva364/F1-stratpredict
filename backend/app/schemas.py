from typing import Any

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str


class RootResponse(BaseModel):
    name: str
    description: str
    documentation: str
    health: str


class ErrorResponse(BaseModel):
    error: str
    detail: str
    status_code: int


class PredictionInput(BaseModel):
    tyre_age: int = Field(ge=4, le=50)
    compound: str = Field(min_length=1)
    lap_number: int = Field(ge=1)
    total_laps: int = Field(ge=1)
    race_progress: float = Field(ge=0, le=1)
    driver: str = Field(min_length=1)
    team: str = Field(min_length=1)
    circuit: str = Field(min_length=1)


class StrategyInput(BaseModel):
    fuel_sensitivity: float = Field(default=0.0)
    race_laps: int = Field(default=57, ge=1)


class PhaseNotImplementedResponse(BaseModel):
    detail: str
    status: str = "not_implemented"


class DataResponse(BaseModel):
    data: Any
