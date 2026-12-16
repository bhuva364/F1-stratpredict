# F1 StratPredict Backend

FastAPI foundation for the F1 StratPredict application.

## Run locally

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

API documentation:
- Swagger UI: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

## Strategy optimizer

`POST /api/strategy/optimize` runs the existing repository-level
`strategy_optimizer.py` against `backend/artifacts/tyre_age_curves.csv`.
Supported fuel sensitivities are `0.00`, `0.03`, `0.05`, and `0.07`; this
foundation currently supports the 57-lap Bahrain configuration. The ML
prediction model is not used by the strategy optimizer.

The returned estimated cost is a relative score based on empirical
tyre-age curves and assumed pit loss, not total race time. Fuel sensitivity
is an assumption, not measured telemetry.

## Analytics and comparison APIs

- `GET /api/dashboard/summary` reads model metrics, available dry compounds,
  and fuel scenarios from the exported artifacts.
- `GET /api/analytics/feature-importance` reads and sorts the exported
  permutation-importance values.
- `GET /api/analytics/tyre-curves` returns the empirical curve rows and
  observation counts.
- `GET /api/strategy/actual-comparison` combines exported comparison costs
  with strategy plans computed by the existing optimizer.

The actual Verstappen Bahrain 2024 compound/stint plan is project-provided
race metadata; its comparison costs are read from
`artifacts/strategy_comparison.csv`. Simulator curves use a 30-observation
threshold, while the actual-strategy evaluation uses 15 observations.
