# Telco Churn Radar

> Predict telecom customer retention and churn risk

Evaluates telecom subscriber contract, billing, and service features using a threshold-tuned Logistic Regression pipeline to predict churn risk. Designed to help retention teams spot at-risk accounts early and prioritize targeted outreach.

## Project Overview

- **Task Type**: `classification`
- **Target Output**: `Customer Churn Risk Verdict`
- **Model / Framework**: scikit-learn / Trained Machine Learning Model
- **Model Artifact**: `telco_churn.joblib` *(placeholder file — replace with your trained model artifact)*
- **Configured Input Features**: 19 (`gender`, `SeniorCitizen`, `Partner`, `Dependents`, `tenure`, `PhoneService`, `MultipleLines`, `InternetService`, `OnlineSecurity`, `OnlineBackup`, `DeviceProtection`, `TechSupport`, `StreamingTV`, `StreamingMovies`, `Contract`, `PaperlessBilling`, `PaymentMethod`, `MonthlyCharges`, `TotalCharges`)
- **Target Classes**: `0` (Retained Customer), `1` (High Churn Risk)

The FastAPI backend (`app.py`) loads `telco_churn.joblib` at startup, serves the web interface (`templates/index.html`) at `/`, validates incoming JSON records with Pydantic against the 19-feature schema, builds a Pandas `DataFrame` (running the configured custom preprocessing hook), and returns structured inference results from `POST /predict` and `POST /predict/batch`. An alternative Streamlit interface is also provided in `app_streamlit.py` for local browser-based predictions.

## Target & File Guide

| File / Path | Purpose |
| :--- | :--- |
| `app.py` | FastAPI server exposing `/`, `/docs`, `/health`, `/schema`, `POST /predict`, and `POST /predict/batch`. |
| `templates/index.html` | Primary multi-page web UI served by `app.py` at `/`. |
| `index.html` | Standalone copy of the web UI at repo root (fallback for `app.py`; calls `http://localhost:8000/predict` if opened directly). |
| `app_streamlit.py` | Alternative Streamlit web app for interactive local inference. |
| `telco_churn.joblib` | Placeholder artifact file — replace with your trained model file before live inference. |
| `sample_request.json` | Example JSON request payload matching the configured input schema. |
| `requirements.txt` | Python dependencies (including `scikit-learn==1.6.1`) for local and cloud environments. |
| `start.py` | Cross-platform launcher (Windows/macOS/Linux): creates `.venv`, installs `requirements.txt` (hash-cached in `.deps_installed`), starts Uvicorn on `127.0.0.1:8000`, and opens the browser. |
| `run.sh` | macOS/Linux bash launcher: creates `.venv`, installs `requirements.txt`, and runs `uvicorn app:app --host 0.0.0.0 --port 8000 --reload`. |
| `Dockerfile` | `python:3.11-slim` container image running `uvicorn app:app` on `${PORT:-8000}` with a `/health` healthcheck. |
| `render.yaml` | Render Blueprint spec pinning `PYTHON_VERSION=3.11.9`, `MODEL_FILENAME=telco_churn.joblib`, and `/health` probe. |
| `.gitignore` | Excludes `.venv/`, `__pycache__/`, `.deps_installed`, `.env`, and OS metadata from Git. |
| `.dockerignore` | Excludes `.git/`, `.venv/`, caches, and local env files from Docker builds. |
| `README.md` | Project documentation and usage guide. |

## Setup & Run Instructions

### Local Setup (Manual)

Requires **Python 3.9+** (Python `3.11.9` recommended to match `render.yaml`).

```bash
python3 -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows (PowerShell)
# .venv\Scripts\Activate.ps1

pip install --upgrade pip
pip install -r requirements.txt
```

Start the FastAPI server:

```bash
uvicorn app:app --host 127.0.0.1 --port 8000
```

- Web UI: `http://localhost:8000`
- API Docs (Swagger UI): `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/health`
- Schema Endpoint: `http://localhost:8000/schema`

### Local Launchers

**Cross-platform (`start.py`)** — creates `.venv`, installs dependencies when `requirements.txt` changes, starts Uvicorn on port `8000`, and opens the browser:

```bash
# Windows (PowerShell / Command Prompt)
py start.py        # or: python start.py

# macOS / Linux
python3 start.py
```

**macOS / Linux shell script (`run.sh`)**:

```bash
chmod +x run.sh
./run.sh
```

### Streamlit Web App

With `.venv` activated and dependencies installed:

```bash
streamlit run app_streamlit.py
```

### Docker

```bash
docker build -t telco-churn-radar .
docker run --rm -p 8000:8000 telco-churn-radar
```

The container honors the `PORT` environment variable (default `8000`) and includes a `/health` healthcheck.

### Cloud Deployment (Render)

Push this repository root to GitHub and create a **Blueprint** in Render. `render.yaml` configures `PYTHON_VERSION=3.11.9`, `MODEL_FILENAME=telco_churn.joblib`, installs `requirements.txt`, starts `uvicorn app:app --host 0.0.0.0 --port $PORT`, and checks `GET /health`.

## API / Input Format

### Input Schema

Send a JSON object containing the configured feature keys. A complete example payload is included in `sample_request.json`:

| Feature Key | Type | Example / Default |
| :--- | :--- | :--- |
| `gender` | `text` | `Female` |
| `SeniorCitizen` | `text` | `0` |
| `Partner` | `text` | `Yes` |
| `Dependents` | `text` | `No` |
| `tenure` | `numeric` | `1` |
| `PhoneService` | `text` | `No` |
| `MultipleLines` | `text` | `No phone service` |
| `InternetService` | `text` | `DSL` |
| `OnlineSecurity` | `text` | `No` |
| `OnlineBackup` | `text` | `Yes` |
| `DeviceProtection` | `text` | `No` |
| `TechSupport` | `text` | `No` |
| `StreamingTV` | `text` | `No` |
| `StreamingMovies` | `text` | `No` |
| `Contract` | `text` | `Month-to-month` |
| `PaperlessBilling` | `text` | `Yes` |
| `PaymentMethod` | `text` | `Electronic check` |
| `MonthlyCharges` | `numeric` | `29.85` |
| `TotalCharges` | `text` | `29.85` |

### `POST /predict`

Evaluates a single record and returns a `PredictionOutput` JSON object.

```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d @sample_request.json
```

Response fields (`PredictionOutput`):

```json
{
  "app_title": "Telco Churn Radar",
  "target_name": "Customer Churn Risk Verdict",
  "prediction": "Retained Customer",
  "raw_prediction": 0,
  "badge_text": "Low Churn Risk",
  "sentiment_color": "emerald",
  "verdict_description": "The subscriber profile indicates a low likelihood of canceling service under the tuned decision threshold.",
  "confidence": 0,
  "probabilities": {
    "0": 0.5,
    "1": 0.5
  },
  "feature_contributions": [],
  "latency_ms": 0,
  "timestamp": 1700000000
}
```

`confidence` and `probabilities` are populated when the loaded estimator exposes `predict_proba` (otherwise `null`).

### `POST /predict/batch`

Evaluates a list of records wrapped in `{"instances": [...]}` (`BatchPredictionInput`) and returns `BatchPredictionOutput`:

```json
{
  "count": 1,
  "predictions": [
    "<PredictionOutput>"
  ],
  "total_latency_ms": 0
}
```

### System Endpoints

- `GET /health`: Returns HTTP `200` with `model_loaded: true` and loaded estimator metadata once the model is ready, or HTTP `503` with `load_error` if loading failed.
- `GET /schema`: Returns the configured feature schema, defaults, and target classes.

## Notes / Limitations

- **Python & Package Versions**: `start.py` requires Python 3.9+. `render.yaml` targets Python `3.11.9` and `requirements.txt` pins `scikit-learn==1.6.1`. Loading pickled/`joblib` models across mismatched major/minor `scikit-learn` or `numpy` versions can fail at startup.
- **Model Artifact Path**: `app.py` resolves the artifact relative to its own directory using `MODEL_FILENAME` (defaulting to `telco_churn.joblib`). If the file is missing or cannot be deserialized, `GET /health` returns HTTP `503` and `POST /predict` returns an explicit HTTP error rather than fabricating predictions.
- **Placeholder Artifact**: The exported `telco_churn.joblib` is a text placeholder because no binary model file was attached at export time. Replace it with your trained model binary before running live inference.
- **Input Handling**: Missing fields in incoming JSON requests fall back to the configured schema defaults in `app.py`, and boolean fields coerce common string/numeric values (`true`/`false`/`1`/`0`/`yes`/`no`). Custom Pandas preprocessing code is executed on the input DataFrame before prediction.
- **Standalone `index.html`**: Opening `index.html` directly via `file://` sends inference requests to `http://localhost:8000/predict`, so the FastAPI server must be running for predictions to work.
- **Production Hardening**: This package does not include authentication, rate limiting, or database persistence. Place it behind a reverse proxy or API gateway if exposing it publicly.
