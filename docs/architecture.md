# Architecture

## System Context

The Intelligent Product Recommendation & Ranking Platform is a modular, offline-trained / online-served recommendation system inspired by production architectures at large-scale e-commerce and content platforms.

### Design Principles

| Principle | Implementation |
|-----------|----------------|
| Separation of concerns | Distinct packages per pipeline stage |
| Config-driven behavior | YAML + environment overrides |
| Fail-fast validation | Dataset gate, schema checks, typed exceptions |
| Offline/online split | Batch training → artifact persistence → API inference |
| Explainability | Score breakdown per recommendation component |
| Testability | Unit tests per core module; offline evaluation framework |

---

## High-Level Data Flow

```mermaid
flowchart LR
    subgraph Input
        E[events.csv]
        IP[item_properties]
        CT[category_tree.csv]
    end

    subgraph Offline["Offline Pipeline"]
        DC[Data Cleaning]
        FE[Feature Engineering]
        UP[User Profiling]
        RT[Retrieval Models]
        RK[Ranking Model]
        EV[Evaluation]
    end

    subgraph Online["Online Serving"]
        API[FastAPI]
        FE2[Frontend Dashboard]
    end

    E --> DC
    IP --> DC
    CT --> DC
    DC --> FE --> UP
    FE --> RT --> RK
    RK --> EV
    RT --> API
    RK --> API
    UP --> API
    API --> FE2
```

---

## Module Architecture

### Layer 1 — Foundation (Phase 1)

| Module | Responsibility |
|--------|----------------|
| `src/config/` | YAML loading, env overrides, singleton access |
| `src/utils/logger.py` | Structured logging, rotation |
| `src/utils/paths.py` | Centralized path resolution |
| `src/utils/dataset_gate.py` | Manual confirmation + file presence checks |
| `src/utils/exceptions.py` | Typed error hierarchy |

### Layer 2 — Data (Phases 2–4)

| Module | Responsibility |
|--------|----------------|
| `src/data/` | Ingestion, cleaning, validation, EDA helpers |
| `data/processed/` | Validated, typed parquet/CSV outputs |
| `data/interim/` | Joins, aggregations, intermediate tables |

### Layer 3 — Features & Profiling (Phases 5–7)

| Module | Responsibility |
|--------|----------------|
| `src/features/` | User, product, interaction feature builders |
| `src/profiling/` | User profiles, category affinity, search intent simulation |

### Layer 4 — Retrieval (Phases 8–10)

| Strategy | Method | Output |
|----------|--------|--------|
| Content-based | TF-IDF + cosine similarity | Top-K similar items |
| Collaborative | User-user / item-item CF on sparse matrix | Top-K co-occurrence items |
| Popularity | Time-decayed event counts | Top-K trending items |
| Merger | Union + dedup + source tagging | Candidate pool (~500) |

### Layer 5 — Ranking (Phases 11–12)

**Hybrid Ranker (rule-based baseline):**

```
score = w_content * S_content
      + w_cf * S_collaborative
      + w_pop * S_popularity
      + w_affinity * S_user_affinity
      + w_behavior * S_behavioral
```

**Learning-to-Rank (XGBoost):**

- Objective: `rank:pairwise`
- Features: retrieval scores, user/item features, interaction signals
- Labels: purchase > add-to-cart > view (implicit feedback)

### Layer 6 — Evaluation (Phase 13)

| Metric | Purpose |
|--------|---------|
| Precision@K | Relevance of top recommendations |
| Recall@K | Coverage of relevant items |
| MAP@K | Ranking quality (binary relevance) |
| NDCG@K | Graded relevance ranking quality |
| Coverage | Catalog exploration |
| Diversity | Category spread in recommendations |

### Layer 7 — Serving (Phases 14–15)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v1/predict/rank` | POST | Ranked recommendations |
| `/api/v1/user/{id}/profile` | GET | User intelligence |
| `/api/v1/metrics` | GET | System health + offline metrics |

---

## Configuration Architecture

```
config.yaml (base)
    └── config.{APP_ENV}.yaml (override)
            └── .env / environment variables (selected keys)
```

Resolution is deep-merge: environment overrides win on conflict.

---

## Logging Architecture

```
Logger (per module)
├── ConsoleHandler (stdout, INFO+)
└── RotatingFileHandler (logs/app.log, configurable size/backup)
```

Format: `TIMESTAMP | LEVEL | MODULE | MESSAGE`

---

## Error Handling Strategy

All application errors inherit from `ADRCMError`:

```
ADRCMError
├── ConfigurationError
├── DatasetGateError
│   ├── DatasetNotConfirmedError
│   └── DatasetFileMissingError
├── DataValidationError
├── PipelineError
├── ModelNotLoadedError
├── RetrievalError
└── RankingError
```

---

## Scalability Considerations (Production Notes)

| Concern | Current Design | Production Extension |
|---------|---------------|---------------------|
| Retrieval latency | In-memory similarity | ANN index (FAISS, ScaNN) |
| CF at scale | Sparse matrix in memory | Distributed ALS (Spark) |
| Feature store | Parquet files | Redis / Feast |
| Model serving | Loaded joblib in API | Triton, SageMaker endpoints |
| Candidate cache | Per-request computation | Redis candidate cache |
| A/B testing | Not in scope | Experiment assignment service |

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.11+ |
| Data | Pandas, NumPy, SciPy |
| ML | scikit-learn, XGBoost |
| API | FastAPI, Pydantic, Uvicorn |
| Frontend | Next.js, Tailwind CSS |
| Config | YAML, python-dotenv |
| Testing | pytest, pytest-cov |
| Linting | ruff, mypy |
