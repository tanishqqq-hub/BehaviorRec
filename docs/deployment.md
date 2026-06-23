# Start Backend + Frontend

## Prerequisites

- Python 3.11+ with venv activated
- Node.js 18+
- Trained models in `data/models/` (run training pipeline first)
- Processed data in `data/processed/`

## 1. Start Backend (Terminal 1)

```powershell
cd ad_rcm
.\venv\Scripts\activate
$env:DATASET_CONFIRMED="true"
python scripts/run_api.py
```

API: http://localhost:8000  
Docs: http://localhost:8000/docs

> First startup loads ~300MB content model — allow 1–2 minutes.

## 2. Start Frontend (Terminal 2)

```powershell
cd ad_rcm\frontend
npm install
npm run dev
```

Dashboard: http://localhost:3000

## Connection

The frontend proxies API calls through Next.js:

```
Browser → http://localhost:3000/backend/* → http://localhost:8000/*
```

Configured in `frontend/.env.local`:

```
NEXT_PUBLIC_API_URL=/backend
API_URL=http://localhost:8000
```

Restart `npm run dev` after changing `.env.local` or `next.config.js`.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | System health |
| POST | `/api/v1/predict/rank` | Ranked recommendations |
| GET | `/api/v1/user/{id}/profile` | User profile |
| GET | `/api/v1/metrics` | Evaluation metrics + artifacts |

## CLI Recommendation (Phase 14)

```powershell
python scripts/run_recommend.py --user-id 257597 --top-k 10
python scripts/run_recommend.py --user-id 257597 --query "category_123" --json
```

## Sample User IDs

- `257597` — active user from dataset
- `992329`, `111016`, `483717` — other sample users
