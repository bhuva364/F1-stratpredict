# F1 StratPredict

F1 StratPredict is a React dashboard backed by a FastAPI service. It serves
predictions from the saved tyre-performance model and strategy/analytics
results from the repository's exported data. Predictions and empirical
strategy optimization are separate workflows; strategy cost is a relative
score, not total race time.

## Project layout

```text
.
├── backend/
│   ├── app/                 # FastAPI app, routers, services, schemas
│   ├── artifacts/           # Model and exported analytics data
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/                 # React pages, components, and API client
│   ├── public/
│   ├── package.json
│   └── vercel.json          # Client-side route fallback
├── strategy_optimizer.py    # Existing empirical strategy optimizer
└── render.yaml              # Render service configuration
```

The backend loads the required model and CSV/JSON artifacts from
`backend/artifacts/`. The optimizer remains at the repository root and is
loaded from there. Keep the Render service's root directory at the repository
root so both locations are available at runtime.

## Run locally

### Backend

Python 3.12 is recommended. From the repository root:

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
Set-Location backend
uvicorn app.main:app --reload
```

The API is available at `http://localhost:8000`; Swagger UI is at `/docs` and
the health check is at `/health`.

### Frontend

In another terminal, from the repository root:

```powershell
Copy-Item frontend\.env.example frontend\.env.local
Set-Location frontend
npm ci
npm run dev
```

The frontend runs at `http://localhost:5173`. Its API client reads
`VITE_API_BASE_URL`; the local example points to `http://localhost:8000`.

## Deploy the backend to Render

Deployment is not performed by this repository setup. To deploy:

1. Create a Render **Web Service** from this repository and select the branch
   to deploy.
2. Leave **Root Directory** empty (repository root). The existing optimizer is
   at the repository root, so a `backend` root directory would make its path
   unavailable to the service.
3. Use the settings in [`render.yaml`](./render.yaml), or enter them manually:
   - Runtime: Python
   - Build command: `pip install -r backend/requirements.txt`
   - Start command:
     `uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT`
   - Health check path: `/health`
4. Configure the following environment variables in Render:

   | Variable | Value |
   | --- | --- |
   | `PYTHON_VERSION` | `3.12.10` |
   | `ENVIRONMENT` | `production` |
   | `CORS_ORIGINS` | A JSON array of allowed frontend origins, e.g. `["https://your-app.vercel.app"]` |
   | `PORT` | Provided and managed by Render; do not set it yourself |

   Add each production or custom frontend domain as a separate exact origin in
   `CORS_ORIGINS`. Do not include a trailing slash in an origin. This setting
   is parsed as a JSON list, not a comma-separated string. The Render
   blueprint leaves it for you to set (`sync: false`); no credentials or
   production-specific values are committed here.

The pinned dependencies support Python 3.12. The model and data paths are
resolved relative to the backend package, and the optimizer path is resolved
relative to the repository root; the service does not rely on a developer's
absolute local paths.

## Deploy the frontend to Vercel

1. Import the same repository into Vercel.
2. Set **Root Directory** to `frontend`.
3. Use the Vite build command `npm run build` and output directory `dist`.
   Vercel installs dependencies from `frontend/package-lock.json`.
4. Add `VITE_API_BASE_URL` to the Vercel environment configuration for each
   deployment environment that should call the backend. Set it to the full
   HTTPS Render service URL, for example
   `https://your-api.onrender.com` (no path suffix).
5. Redeploy after changing environment variables. Vite embeds `VITE_*`
   variables at build time; these values are public and must not contain
   secrets.

[`frontend/vercel.json`](./frontend/vercel.json) rewrites client-side routes to
the Vite entry page. The frontend's API requests use the single configured
Axios client; the production build does not fall back to a localhost backend.

## Environment variables

- Frontend: `VITE_API_BASE_URL` (see
  [`frontend/.env.example`](./frontend/.env.example)).
- Backend: `CORS_ORIGINS` and optionally `ENVIRONMENT` (see
  [`backend/.env.example`](./backend/.env.example)).
- Render supplies `PORT`; local Uvicorn uses port 8000 by default.

Never put secrets in frontend variables, `.env.example` files, or this
repository. Local `.env` files are ignored by Git.

## Artifact inventory

These are the current tracked backend runtime artifacts. Sizes are from the
working tree and should be rechecked if an artifact is replaced.

| Artifact | Size (bytes) |
| --- | ---: |
| `f1_stratpredict_model.joblib` | 274,930 |
| `tyre_age_curves.csv` | 9,164 |
| `feature_importance.csv` | 246 |
| `model_metrics.json` | 487 |
| `strategy_comparison.csv` | 192 |

All five are present under `backend/artifacts/` and are committed as ordinary
Git files. None approaches GitHub's 100 MB per-file limit or its 50 MB
large-file warning threshold. Do not remove or replace them with placeholders.

## Verify a deployment

After deploying the backend, open `https://<render-service>.onrender.com/docs`
or check its health endpoint:

```powershell
Invoke-RestMethod https://<render-service>.onrender.com/health
```

Then open the Vercel URL, visit the dashboard and other routes directly, and
exercise prediction and strategy requests. A healthy `/health` response
confirms service startup; the frontend workflows also require the artifacts
and `CORS_ORIGINS` to be configured correctly.

## Troubleshooting

- **CORS errors:** Confirm `CORS_ORIGINS` is valid JSON and includes the exact
  Vercel origin (scheme and hostname, without a trailing slash). Include a
  custom domain separately if used, then redeploy the backend.
- **Frontend cannot reach the API:** Set `VITE_API_BASE_URL` to the Render
  service's HTTPS base URL in Vercel and rebuild/redeploy the frontend.
- **Prediction or analytics returns a missing-artifact error:** Confirm the
  five files remain under `backend/artifacts/` in the deployed revision and
  inspect Render build/start logs.
- **Strategy endpoint cannot load its optimizer:** Ensure Render's Root
  Directory is blank/repository root and that `strategy_optimizer.py` is in
  the deployed revision.
- **Render fails to start or reports a port error:** Confirm the start command
  uses `$PORT`, check the selected Python runtime and build logs, and do not
  hardcode the production port.
- **A direct frontend route returns 404:** Confirm the Vercel project root is
  `frontend`, `frontend/vercel.json` is present, and the deployment was
  rebuilt after configuration changes.
- **Initial backend request is slow:** Some hosting plans may pause idle
  instances; allow the first request to finish and check Render service logs
  before diagnosing it as a frontend failure.

## API overview

- `GET /` and `GET /health`
- `GET /api/dashboard/summary`
- `POST /api/predict`
- `POST /api/strategy/optimize`
- `GET /api/strategy/actual-comparison`
- `GET /api/analytics/feature-importance`
- `GET /api/analytics/tyre-curves`
