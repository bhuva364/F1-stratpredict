# 🏎️ F1 StratPredict

\<p align="center">
&#x20; \<img src="docs/assets/f1-stratpredict-logo.svg" alt="F1 StratPredict Logo" width="170" />
\</p>

\<h3 align="center">Predict Tyre Performance. Optimize Pit Stops. Race Smarter.\</h3>

\<p align="center">
&#x20; An end-to-end Machine Learning application for Formula 1 tyre degradation analysis and pit-stop strategy optimization.
\</p>

\<p align="center">   \<a href="[https://f1-stratpredict-frontend.vercel.app/](https://f1-stratpredict-frontend.vercel.app/)">     \<img src="[https://img.shields.io/badge/🏁\_LIVE_DEMO-Visit_Project-e10600?style=for-the-badge](https://img.shields.io/badge/🏁_LIVE_DEMO-Visit_Project-e10600?style=for-the-badge)" alt="Live Demo" />   \</a>   \<a href="[https://github.com/bhuva364/F1-stratpredict](https://github.com/bhuva364/F1-stratpredict)">     \<img src="[https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github](https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge\&logo=github)" alt="GitHub Repository" />   \</a> \</p>

\<p align="center">   \<img src="[https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white](https://img.shields.io/badge/Python-3.12-3776AB?logo=python\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/Machine_Learning-Scikit--learn-F7931E?logo=scikitlearn&logoColor=white](https://img.shields.io/badge/Machine_Learning-Scikit--learn-F7931E?logo=scikitlearn\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi&logoColor=white](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/Frontend-React-61DAFB?logo=react&logoColor=black](https://img.shields.io/badge/Frontend-React-61DAFB?logo=react\&logoColor=black)" />   \<img src="[https://img.shields.io/badge/Deployment-Vercel-black?logo=vercel](https://img.shields.io/badge/Deployment-Vercel-black?logo=vercel)" /> \</p>

---

## 🏁 About The Project

In Formula 1, choosing the right moment to change tyres can make a major difference to race performance.

**F1 StratPredict** is a web-based application that analyzes historical Formula 1 data to help explore tyre performance and identify promising pit-stop strategies.

The project combines Machine Learning, data analysis, and strategy simulation in one interactive dashboard.

### 🎯 The Main Goal

**Find promising tyre-change timings and pit-stop strategies that could help reduce estimated race time.**

---

## ✨ Key Features

### 📊 1. Tyre Performance Prediction

Uses a trained **HistGradientBoosting Regression model** to predict relative lap-time changes.

- Analyzes tyre compound and tyre age.
- Considers race and track conditions.
- Predicts whether a lap is expected to be faster or slower than the stint's initial pace.
- Displays model predictions through the dashboard.

**Example prediction:**

| Prediction | Meaning                            |
| ---------- | ---------------------------------- |
| `-0.0551`  | Approximately 0.055 seconds faster |
| `+0.5000`  | Approximately 0.5 seconds slower   |
| `0.0000`   | Approximately the same pace        |

The prediction target is `lap_time_change_3`, measured relative to the median lap time of the first three laps of a tyre stint. It is not an absolute lap-time prediction.

### 🛞 2. Pit-Stop Strategy Optimization

Explores different tyre combinations and stint lengths to identify promising race strategies.

- Evaluates Soft, Medium, and Hard tyre combinations.
- Simulates one-stop, two-stop, and three-stop strategies.
- Checks tyre-age curve coverage.
- Compares estimated strategy costs under different fuel-sensitivity assumptions.
- Identifies the best compliant strategy in each scenario.

### 🏆 3. Real Race Strategy Comparison

Compares simulated strategies with a real Formula 1 race strategy.

Example: **Max Verstappen – 2024 Bahrain Grand Prix**

- Actual strategy: Soft → Hard → Soft
- Actual stint lengths: 17 → 20 → 20 laps
- Pit stops: 2

The dashboard compares this actual strategy with the simulator's best strategy under different assumptions.

### 📈 4. Interactive Analytics Dashboard

Explore the project through visualizations and analytics, including:

- Tyre-age performance curves.
- Feature importance.
- Model evaluation metrics.
- Strategy comparisons.
- Prediction results.

---

## 🧠 How It Works

```mermaid
flowchart TD
    A["2024 Formula 1 Lap Data"] --> B["Data Cleaning & Preprocessing"]
    B --> C["Exploratory Data Analysis"]
    C --> D["Feature Engineering"]
    D --> E["HistGradientBoosting Model"]
    E --> F["Relative Lap-Time Prediction"]

    B --> G["Empirical Tyre-Age Curves"]
    G --> H["Pit-Stop Strategy Simulator"]
    H --> I["Strategy Cost Comparison"]

    F --> J["FastAPI Backend"]
    I --> J
    J --> K["React Dashboard"]
    K --> L["Interactive Results"]
```

**Important:** The prediction model and strategy optimizer are separate components. The optimizer uses empirical tyre-age performance curves, not predictions generated by the Machine Learning model.

---

## 🛠️ Technology Stack

| Category           | Technologies                  |
| ------------------ | ----------------------------- |
| Programming        | Python                        |
| Data Processing    | Pandas, NumPy                 |
| Machine Learning   | Scikit-learn                  |
| ML Model           | HistGradientBoostingRegressor |
| Backend            | FastAPI                       |
| Frontend           | React                         |
| API Communication  | REST API                      |
| Data Visualization | Interactive dashboard charts  |
| Model Storage      | Joblib                        |
| Deployment         | Vercel                        |
| Version Control    | Git, GitHub                   |

---

## 📂 Project Structure

```text
F1-stratpredict/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── routers/
│   │   ├── services/
│   │   ├── schemas/
│   │   └── strategy_optimizer.py
│   │
│   ├── artifacts/
│   │   ├── f1_stratpredict_model.joblib
│   │   ├── tyre_age_curves.csv
│   │   ├── feature_importance.csv
│   │   ├── model_metrics.json
│   │   └── strategy_comparison.csv
│   │
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vercel.json
│
├── docs/
│   └── assets/
│       └── f1-stratpredict-logo.svg
│
├── pyproject.toml
├── requirements.txt
├── .python-version
└── README.md
```

---

## 📊 Model Information

| Item              | Details                       |
| ----------------- | ----------------------------- |
| Model             | HistGradientBoostingRegressor |
| Problem Type      | Regression                    |
| Prediction Target | `lap_time_change_3`           |
| Dataset           | 2024 Formula 1 lap data       |
| Prediction        | Relative lap-time change      |

### Model Evaluation

| Metric | Test Result |
| ------ | ----------: |
| MAE    |      1.1656 |
| RMSE   |      1.8171 |
| R²     |      0.0857 |

These are held-out test results. The model is an experimental tyre-performance predictor, not a race-winning guarantee.

---

## ⚙️ Run Locally

### Prerequisites

- Python 3.12
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/bhuva364/F1-stratpredict.git
cd F1-stratpredict
```

### 2. Start the backend

Create and activate a virtual environment:

**Windows PowerShell**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create `backend/.env` using `backend/.env.example` as a reference and configure your local CORS origin.

Start FastAPI:

```bash
uvicorn backend.app.main:app --reload
```

Backend:

`http://localhost:8000`

API documentation:

`http://localhost:8000/docs`

### 3. Start the frontend

Open another terminal:

```bash
cd frontend
npm ci
```

Create `frontend/.env.local`:

```env
VITE_API_BASE_URL=http://localhost:8000
```

Start React:

```bash
npm run dev
```

Frontend:

`http://localhost:5173`

---

## 🌐 Live Deployment

The application is deployed using two separate Vercel projects.

| Service           | Live URL                                                            |
| ----------------- | ------------------------------------------------------------------- |
| Frontend          | [F1 StratPredict](https://f1-stratpredict-frontend.vercel.app/)     |
| Backend           | [FastAPI Backend](https://f1-stratpredict-backend-one.vercel.app/)  |
| API Documentation | [Swagger UI](https://f1-stratpredict-backend-one.vercel.app/docs)   |
| Health Check      | [API Health](https://f1-stratpredict-backend-one.vercel.app/health) |

---

## 🔌 API Endpoints

| Method | Endpoint                            | Purpose                                 |
| ------ | ----------------------------------- | --------------------------------------- |
| GET    | `/health`                           | Backend health check                    |
| GET    | `/api/dashboard/summary`            | Dashboard summary                       |
| POST   | `/api/predict`                      | Generate ML prediction                  |
| POST   | `/api/strategy/optimize`            | Optimize pit-stop strategies            |
| GET    | `/api/strategy/actual-comparison`   | Compare actual and simulated strategies |
| GET    | `/api/analytics/feature-importance` | Feature importance                      |
| GET    | `/api/analytics/tyre-curves`        | Tyre degradation curves                 |

Interactive API documentation is available at `/docs`.

---

## ⚠️ Important Notes & Limitations

- Strategy optimization uses empirical tyre-age curves, independently of the ML prediction model.
- Fuel sensitivity values are assumptions, not directly measured telemetry.
- Pit-loss values are assumptions based on the project dataset.
- Estimated strategy costs are relative scores, not total race times or guaranteed time savings.
- Results depend on available historical data and tyre-age curve coverage.
- The project is an educational and analytical tool, not an official Formula 1 strategy system.

---

## 🚀 Future Improvements

- Incorporate more seasons of Formula 1 data.
- Improve model generalization across circuits and race conditions.
- Explore race-specific strategy optimization.
- Add more advanced uncertainty estimation.
- Investigate real-time race data integration.

---

## 👨‍💻 Author

**Raj Bhuva**

B.Tech Computer Science Engineering – AI Specialization

Interested in Machine Learning, Artificial Intelligence, and building real-world applications.

\<p>   \<a href="[https://github.com/bhuva364](https://github.com/bhuva364)">GitHub\</a> ·   \<a href="[https://www.linkedin.com/in/raj-bhuva-38878533a/](https://www.linkedin.com/in/raj-bhuva-38878533a/)">LinkedIn\</a> \</p>

---

\<p align="center">   \<b>Built with Python, Machine Learning, and a passion for Formula 1. 🏎️\</b> \</p>

\<p align="center">   ⭐ If you find this project interesting, consider giving the repository a star! \</p>
