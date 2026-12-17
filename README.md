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
│   ├── app/                 # FastAPI app, optimizer, routers, services, schemas
│   ├── artifacts/           # Model and exported analytics data
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/                 # React pages, components, and API client
│   ├── public/
│   ├── package.json
│   └── vercel.json          # Client-side route fallback
├── strategy_optimizer.py    # Compatibility shim for existing notebooks/scripts
├── vercel.json              # Backend function file inclusion
├── pyproject.toml           # Vercel FastAPI entrypoint
└── requirements.txt         # Vercel backend dependencies
```

The backend loads the required model and CSV/JSON artifacts from
`backend/artifacts/`. Its optimizer implementation is packaged in
`backend/app/strategy_optimizer.py`; the repository-root module re-exports
that implementation for existing notebooks and scripts.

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

## Deploy both services to Vercel

Create two Vercel projects connected to this repository. This keeps the
frontend and API on their own domains, so the existing FastAPI routes,
including `GET /`, remain unchanged.

### Backend project

1. Import the repository as a Vercel project.
2. Set **Root Directory** to `.` (the repository root). Do not select
   `backend`: the root project configuration defines the Python entrypoint,
   dependency set, and function artifact inclusion rules.
3. Let Vercel detect the Python/FastAPI app. The root
   [`pyproject.toml`](./pyproject.toml) selects
   `backend.app.main:app`; root [`requirements.txt`](./requirements.txt)
   lists the pinned backend dependencies and is included by
   `backend/requirements.txt` so local installs use the same set. No custom
   build command or start command is needed. Python 3.12 is selected by
   [`.python-version`](./.python-version).
4. Configure these Vercel environment variables:

   | Variable | Value |
   | --- | --- |
   | `ENVIRONMENT` | `production` |
   | `CORS_ORIGINS` | A JSON array of exact frontend origins, e.g. `["https://your-frontend.vercel.app"]` |

   Include every frontend production, preview, or custom-domain origin that
   should call the API. Do not add a trailing slash. This must be a JSON list,
   not a comma-separated string.

### Frontend project

1. Create another Vercel project from the same repository.
2. Set **Root Directory** to `frontend`.
3. Use the Vite build command `npm run build` and output directory `dist`.
   Vercel installs the locked dependencies from `frontend/package-lock.json`.
4. Set `VITE_API_BASE_URL` to the backend project's HTTPS URL, for example
   `https://your-api.vercel.app` (no path suffix), for each deployment
   environment. Redeploy after changing it.

[`frontend/vercel.json`](./frontend/vercel.json) handles direct navigation to
client-side routes such as `/analytics`. The frontend's API requests use the
single configured Axios client. Vite embeds `VITE_*` values into the public
client bundle; do not put secrets in them.

Root [`vercel.json`](./vercel.json) explicitly bundles the five required
`backend/artifacts/` files with the backend function. The optimizer is a
statically imported module inside the FastAPI package, so Python packaging
includes it without relying on a dynamic root-level file lookup. Keep the
backend Vercel project's root directory at the repository root.

## Environment variables

- Frontend: `VITE_API_BASE_URL` (see
  [`frontend/.env.example`](./frontend/.env.example)).
- Backend: `CORS_ORIGINS` and optionally `ENVIRONMENT` (see
  [`backend/.env.example`](./backend/.env.example)).
- Local Uvicorn uses port 8000 by default. Vercel invokes the FastAPI
  application directly; no local server port setting is needed there.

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

After deploying the backend, open `https://<backend-project>.vercel.app/docs`
or check its health endpoint:

```powershell
Invoke-RestMethod https://<backend-project>.vercel.app/health
```

Then open the Vercel URL, visit the dashboard and other routes directly, and
exercise prediction and strategy requests. A healthy `/health` response
confirms service startup; the frontend workflows also require the artifacts
and `CORS_ORIGINS` to be configured correctly.

## Troubleshooting

- **CORS errors:** Confirm `CORS_ORIGINS` is valid JSON and includes the exact
  frontend origin (scheme and hostname, without a trailing slash). Include
  each preview or custom domain that should call the API, then redeploy the
  backend.
- **Frontend cannot reach the API:** Set `VITE_API_BASE_URL` to the backend
  project's HTTPS base URL in Vercel and rebuild/redeploy the frontend.
- **Prediction or analytics returns a missing-artifact error:** Confirm the
  five files remain under `backend/artifacts/` in the deployed revision and
  inspect the backend project's build and runtime logs.
- **Strategy endpoint cannot load its optimizer:** Ensure the backend
  project's root directory is the repository root and that
  `backend/app/strategy_optimizer.py` is in the deployed revision. The
  repository-root `strategy_optimizer.py` is only a compatibility shim.
- **A direct frontend route returns 404:** Confirm the frontend Vercel project
  root is `frontend`, `frontend/vercel.json` is present, and the deployment
  was rebuilt after configuration changes.
- **Initial backend request is slow:** Check the backend project's runtime
  logs and Vercel function limits before diagnosing it as a frontend failure.

## API overview

- `GET /` and `GET /health`
- `GET /api/dashboard/summary`
- `POST /api/predict`
- `POST /api/strategy/optimize`
- `GET /api/strategy/actual-comparison`
- `GET /api/analytics/feature-importance`
- `GET /api/analytics/tyre-curves`
