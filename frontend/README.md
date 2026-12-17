# F1 StratPredict Frontend

React, Vite, Tailwind CSS, and Recharts user interface for F1 StratPredict.
The application uses the FastAPI backend for predictions, strategy
optimization, dashboard metrics, and analytics.

## Local development

From the repository root, create a local environment file and install the
locked dependencies:

```powershell
Copy-Item frontend\.env.example frontend\.env.local
Set-Location frontend
npm ci
npm run dev
```

The Vite development server runs at `http://localhost:5173`. Configure the
backend base URL in `frontend/.env.local`:

```dotenv
VITE_API_BASE_URL=http://localhost:8000
```

The same value can be supplied directly by the environment. The API client
uses `VITE_API_BASE_URL` for every request and only uses its localhost default
in Vite development mode.

## Build and lint

```powershell
npm run lint
npm run build
npm run preview
```

The production build is written to `dist/`.

## Deploy to Vercel

1. Import the repository in Vercel and set **Root Directory** to `frontend`.
2. Use `npm run build` as the build command and `dist` as the output
   directory.
3. Set `VITE_API_BASE_URL` to the deployed FastAPI base URL, for example
   `https://your-api.vercel.app`. Set it for each Vercel deployment
   environment that needs an API connection, then redeploy.
4. Configure the backend's `CORS_ORIGINS` to include the exact Vercel site
   origin and any custom domain.

`vercel.json` contains the single-page-app route rewrite so URLs such as
`/analytics` can be loaded directly. Vite embeds `VITE_*` values into the
client bundle. They are public; do not put credentials in frontend
environment variables.

Create the backend as a separate Vercel project from the same repository, with
its root directory set to `.` (the repository root). For full deployment steps,
environment variable details, artifact inventory, health checks, and
troubleshooting, see the repository [deployment guide](../README.md).
