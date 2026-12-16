# Phase 8 — Complete Testing Report

Date: 2026-12-16

## Summary

- Backend regression suite: **24 passed**.
- Frontend lint and production build: **passed**.
- Python syntax, imports, and dependency checks: **passed**.
- Live API, saved-model, optimizer, artifact-consistency, and browser checks: **passed**.
- One missing-artifact status-code issue was fixed and covered by a regression test.
- No unresolved application defects were found.

## Backend and API

Verified FastAPI startup, Swagger, JSON response types, and status codes for:

- `GET /`
- `GET /health`
- `GET /api/dashboard/summary`
- `POST /api/predict`
- `POST /api/strategy/optimize`
- `GET /api/strategy/actual-comparison`
- `GET /api/analytics/feature-importance`
- `GET /api/analytics/tyre-curves`

All valid live requests returned HTTP 200; `/docs` returned HTTP 200 HTML. Invalid prediction compounds, numeric ranges, lap ordering, and unsupported fuel sensitivities returned HTTP 422. Missing model and tyre-curve artifacts returned HTTP 503; malformed artifacts returned HTTP 500 with error responses. Follow-up requests succeeded after validation and artifact-error checks; the server remained responsive.

The full backend suite was run with:

```text
backend\.venv\Scripts\python.exe -m pytest -q
24 passed, 2 warnings in 57.03s
```

Targeted model and missing-artifact regressions also passed: **5 passed**.

## Model and artifacts

- Confirmed the saved artifact loads as a scikit-learn `Pipeline` containing a `ColumnTransformer` and `HistGradientBoostingRegressor`.
- Verified the exact ordered input features: `tyre_age`, `compound`, `lap_number`, `total_laps`, `race_progress`, `driver`, `team`, `circuit`.
- Verified the categorical `OneHotEncoder` preserves unknown-category handling (`handle_unknown="ignore"`).
- Compared the API response with a direct prediction from the saved pipeline; both produced `-0.055052331576` for the tested input.
- Verified exported dashboard metrics, feature-importance rows, tyre-curve rows, and strategy-comparison rows against their source files.

## Strategy optimizer

Live tests covered sensitivities `0.00`, `0.03`, `0.05`, and `0.07`. For each scenario, the best plan and all returned top candidates were checked for:

- 57 total race laps and minimum 5-lap stints.
- At least two distinct compounds and complete tyre-age curve coverage.
- Unique strategies.
- Pit-loss and estimated-cost arithmetic.
- Valid exported curve values.

The expected best plans matched the existing experiment. The optimizer remained separate from ML prediction.

## Frontend, integration, and responsiveness

- `npm run lint`: passed.
- `npm run build`: passed.
- `npm ls --depth=0`: no missing or invalid dependencies.
- Tested Home, Dashboard, Prediction, Strategy, Comparison, Analytics, and About at **375, 390, 768, 1366, 1440, and 1920 px** (42 route/viewport combinations). No horizontal page overflow or out-of-bounds form controls were found.
- Confirmed charts rendered with backend data; the strategy table remained in its horizontal-scroll region on small screens.
- Exercised a real prediction, invalid-form feedback, all four simulator sensitivities, actual-comparison scenario selection, and analytics compound selection.
- Verified mobile navigation and keyboard Escape behavior in the browser.
- Forced a dashboard API failure: the error state appeared and retry recovered when the API was restored.
- Healthy browser checks reported no console or page errors. The app uses inline SVG icons and has no external image elements.

## Bugs fixed

`GET /api/strategy/actual-comparison` previously wrapped a missing tyre-curve file as a generic analytics error, returning HTTP 500. The service now preserves `FileNotFoundError` so the route returns HTTP 503. A regression test covers this case.

## Failed attempts and caveats

- An initial live assertion script used a Unicode stint arrow directly in a Windows PowerShell-piped Python script; the console encoding replaced it, causing a test-harness assertion failure. The check was corrected to construct the separator by code point and then passed.
- A controlled browser delay probe stalled while attempting to continue the intercepted request. The loading state was observed, normal live requests completed successfully, and the network-failure/error/retry path passed. This was a browser interception limitation; it did not reproduce as an application failure.
- Pytest emitted two environment/dependency warnings: a Starlette/AnyIO deprecation and Joblib's Windows physical-core detection fallback to logical cores. Neither affected test results.

## Remaining known issues

No unresolved application issues were identified. The warnings and test-harness caveats above are environment/tooling related.
