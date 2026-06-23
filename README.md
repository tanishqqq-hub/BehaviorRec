# Intelligent Product Recommendation & Ranking Platform

Production-grade recommendation, retrieval, ranking, and personalization system built on the **RetailRocket** behavioral dataset.

**Pipeline:** `User → Retrieval → Candidate Generation → Ranking → Recommendation`

---

## Status — All Phases Complete

| Phase | Name | Status |
|-------|------|--------|
| 1 | Project Foundation | Done |
| 2 | Dataset Audit | Done |
| 3 | Data Cleaning & Validation | Done |
| 4 | Exploratory Data Analysis | Done |
| 5 | Feature Engineering | Done |
| 6 | Search Intent Simulation | Done |
| 7 | User Profiling | Done |
| 8–10 | Retrieval & Candidate Generation | Done |
| 11–12 | Hybrid Ranking & LTR | Done |
| 13 | Evaluation Framework | Done |
| 14 | End-to-End Pipeline | Done |
| 15 | API & Frontend | Done |
| 16 | Documentation & Polish | Done |
| 17 | Interview Preparation | Done |

---

## Quick Start (Full Stack)

### 1. Backend API

```powershell
cd ad_rcm
.\venv\Scripts\activate
pip install -r requirements-dev.txt
$env:DATASET_CONFIRMED="true"
python scripts/run_api.py
```

- API: http://localhost:8000  
- Swagger: http://localhost:8000/docs

### 2. Frontend Dashboard

```powershell
cd frontend
npm install
npm run dev
```

- Dashboard: http://localhost:3000  
- Pages: Executive Dashboard · User Intelligence · Recommendation Sandbox

Frontend connects via Next.js proxy (`/backend` → `localhost:8000`). See [docs/deployment.md](docs/deployment.md).

### 3. CLI Recommendations

```powershell
python scripts/run_recommend.py --user-id 257597 --top-k 10
```

---

## Training Pipeline (Offline)

```powershell
$env:DATASET_CONFIRMED="true"
python scripts/run_cleaning_pipeline.py          # Phase 3
python scripts/run_feature_engineering.py        # Phase 5
python scripts/run_training_pipeline.py          # Phases 6-13
```

Or run everything (skip cleaning if already done):

```powershell
python scripts/run_master_pipeline.py --skip-cleaning
```

---

## Project Structure

```
ad_rcm/
├── configs/           # YAML configuration
├── data/
│   ├── raw/           # RetailRocket CSVs
│   ├── processed/     # Cleaned parquet
│   ├── features/      # Engineered features
│   └── models/        # Trained retrievers + LTR
├── frontend/          # Next.js + Tailwind dashboard
├── src/
│   ├── api/           # FastAPI service
│   ├── data/          # Audit, cleaning, EDA
│   ├── features/      # Feature engineering
│   ├── profiling/     # Search intent + user profiles
│   ├── retrieval/     # Content, CF, popularity
│   ├── ranking/       # Hybrid + XGBoost LTR
│   ├── evaluation/    # Offline metrics
│   └── pipeline/      # Recommendation engine
├── scripts/           # Runnable pipelines
├── tests/             # Unit + API tests
└── docs/              # Architecture, deployment, interview prep
```

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | System health + uptime |
| POST | `/api/v1/predict/rank` | Ranked recommendations + score breakdown |
| GET | `/api/v1/user/{id}/profile` | User intelligence profile |
| GET | `/api/v1/metrics` | Evaluation metrics + model artifacts |

---

## Tests

```powershell
pytest tests/ -v
```

---

## Documentation

- [Architecture](docs/architecture.md)
- [Data Dictionary](docs/data_dictionary.md)
- [Deployment Guide](docs/deployment.md)
- [Interview Prep](docs/interview_prep.md)
- [Roadmap](docs/roadmap.md)

---

## License

MIT
