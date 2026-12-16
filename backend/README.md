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
