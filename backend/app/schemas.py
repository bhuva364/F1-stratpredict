from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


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
    compound: Literal["SOFT", "MEDIUM", "HARD"]
    lap_number: int = Field(ge=1)
    total_laps: int = Field(ge=1)
    race_progress: float = Field(ge=0, le=1)
    driver: str = Field(min_length=1)
    team: str = Field(min_length=1)
    circuit: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_lap_numbers(self) -> "PredictionInput":
        if self.lap_number > self.total_laps:
            raise ValueError("lap_number cannot exceed total_laps")
        return self


class PredictionOutput(BaseModel):
    prediction: float
    target_variable: str
    target_description: str
    model_name: str
    input_summary: dict[str, Any]


class StrategyInput(BaseModel):
    fuel_sensitivity: float = Field(default=0.0)
    race_laps: int = Field(default=57, ge=1)


class PhaseNotImplementedResponse(BaseModel):
    detail: str
    status: str = "not_implemented"


class DataResponse(BaseModel):
    data: Any
