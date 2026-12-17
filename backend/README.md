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

For local CORS configuration, copy `.env.example` to `.env`. `CORS_ORIGINS`
must be a JSON array, for example:

```dotenv
CORS_ORIGINS=["http://localhost:5173","http://127.0.0.1:5173"]
```

## Vercel deployment

Create a Vercel project for this repository and set **Root Directory** to `.`
(the repository root). The root `pyproject.toml` sets the FastAPI entrypoint
to `backend.app.main:app`, and the root `vercel.json` includes the required
artifacts. The strategy optimizer is imported as part of the FastAPI package.

Set `ENVIRONMENT=production` and set `CORS_ORIGINS` to a JSON array containing
the exact deployed frontend origins. Vercel runs the ASGI application directly;
no Uvicorn start command or port setting is required. See the repository
[deployment guide](../README.md) for the frontend project setup and
verification instructions.

## Strategy optimizer

`POST /api/strategy/optimize` runs the packaged
`app/strategy_optimizer.py` module against `artifacts/tyre_age_curves.csv`.
The repository-root `strategy_optimizer.py` remains a compatibility shim for
existing scripts and notebooks; both import paths use the same implementation.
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
