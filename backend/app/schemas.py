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
    fuel_sensitivity: Literal[0.0, 0.03, 0.05, 0.07] = 0.0
    race_laps: Literal[57] = 57


class StrategyCandidate(BaseModel):
    fuel_sensitivity: float
    stops: int
    compound_plan: str
    stint_plan: str
    stint_lengths: list[int]
    tyre_cost: float
    pit_loss: float
    estimated_cost: float


class StrategyAudit(BaseModel):
    fuel_sensitivity: float
    theoretical_candidates: int
    compound_compliant_candidates: int
    coverage_valid_strategies: int
    excluded_by_coverage: int


class StrategyOptimizationResponse(BaseModel):
    best_strategy: StrategyCandidate
    top_candidates: list[StrategyCandidate]
    audit: StrategyAudit
    circuit: str
    race_laps: int
    fuel_sensitivity: float
    fuel_burn_kg_per_lap: float
    available_compounds: list[str]
    minimum_stint_length: int
    pit_loss_per_stop_seconds: float
    estimated_cost_explanation: str


class DashboardMetricValues(BaseModel):
    mae: float
    rmse: float
    r2: float


class DashboardSummaryResponse(BaseModel):
    model_name: str
    target_variable: str
    test_metrics: DashboardMetricValues
    dummy_baseline: DashboardMetricValues
    mae_improvement_percent: float
    rmse_improvement_percent: float
    test_samples: int
    available_compounds: list[str]
    fuel_sensitivity_scenarios: list[float]


class FeatureImportanceEntry(BaseModel):
    feature_name: str
    importance: float


class FeatureImportanceResponse(BaseModel):
    features: list[FeatureImportanceEntry]


class TyreCurvePoint(BaseModel):
    compound: str
    tyre_age: int
    no_correction: float
    fuel_corrected_curves: dict[str, float]
    observations: int


class TyreCurvesResponse(BaseModel):
    curves: list[TyreCurvePoint]
    fuel_sensitivities: list[float]


class ActualStrategyMetadata(BaseModel):
    driver: str
    season: int
    circuit: str
    compound_plan: list[str]
    stint_lengths: list[int]
    stops: int


class SimulatorStrategyMetadata(BaseModel):
    compound_plan: list[str]
    stint_lengths: list[int]
    stops: int


class StrategyComparisonEntry(BaseModel):
    fuel_sensitivity: float
    simulator_strategy: SimulatorStrategyMetadata
    simulator_estimated_cost: float
    actual_estimated_cost: float
    cost_difference: float
    actual_stops: int


class ActualComparisonResponse(BaseModel):
    actual_strategy: ActualStrategyMetadata
    comparisons: list[StrategyComparisonEntry]
    simulator_curve_observation_threshold: int
    actual_curve_observation_threshold: int
    estimated_cost_explanation: str


class PhaseNotImplementedResponse(BaseModel):
    detail: str
    status: str = "not_implemented"


class DataResponse(BaseModel):
    data: Any
