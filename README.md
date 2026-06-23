# BehaviorRec
### Intelligent Product Recommendation & Ranking Platform

A production-grade e-commerce recommendation system built on 4.5 million real user interactions.
Implements the industry-standard four-stage pipeline used by Amazon, Netflix, and Spotify.

---

## What It Does

Given a user and an optional search query, BehaviorRec retrieves thousands of candidate products,
scores and ranks them using a trained ML model, and returns a personalized ranked list — with
full score decomposition showing exactly why each product was ranked where it was.

---

## Pipeline Architecture

User Request
     ↓
[RETRIEVAL] — Content-Based + Collaborative Filtering + Popularity (3 sources in parallel)
     ↓
[CANDIDATE GENERATION] — Merge, deduplicate, score candidates from all sources
     ↓
[RANKING] — XGBoost Learning-to-Rank scores every candidate
     ↓
[RECOMMENDATION] — Top K products returned with full score breakdown

---

## Dataset

RetailRocket Dataset — real behavioral data from a real e-commerce platform.

- 4.5 million events across view, addtocart, transaction
- 1.4 million unique users
- 235,000 unique items
- Item properties with timestamp versioning
- Hierarchical category tree

No ratings. No explicit feedback. Pure implicit behavioral signal — exactly like production.

---

## Tech Stack

Backend
- Python 3.10
- FastAPI — REST API serving
- XGBoost — Learning-to-Rank model
- Scikit-learn — TF-IDF, similarity computation
- Scipy — sparse matrix operations for collaborative filtering
- Pandas / NumPy — data pipeline
- PyYAML — configuration management

Frontend
- Next.js 14
- Tailwind CSS
- REST API integration with live backend

---

## Project Structure

ad_rcm/
├── README.md
├── main.py
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
├── .env.example
├── .gitignore
├── LICENSE
├── artifacts/
│   ├── evaluation_report.json
│   └── audit/
│       ├── dataset_audit_report.json
│       └── dataset_audit_report.md
├── configs/
│   ├── config.yaml
│   ├── config.dev.yaml
│   └── config.prod.yaml
├── data/
│   ├── raw/
│   │   ├── category_tree.csv
│   │   ├── events.csv
│   │   ├── item_properties_part1.csv
│   │   └── item_properties_part2.csv
│   ├── interim/
│   ├── models/
│   │   ├── cf_retriever.joblib
│   │   ├── content_retriever.joblib
│   │   ├── ltr_model.json
│   │   ├── popularity_retriever.joblib
│   │   ├── ranking_report.json
│   │   └── retrieval_report.json
│   ├── processed/
│   │   └── cleaning_report.json
│   └── features/
│       ├── feature_report.json
│       └── profiling_report.json
├── docs/
│   ├── architecture.md
│   ├── business_context.md
│   ├── data_dictionary.md
│   ├── deployment.md
│   ├── interview_prep.md
│   └── roadmap.md
├── frontend/
│   ├── package.json
│   ├── package-lock.json
│   ├── next.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── tsconfig.json
│   ├── next-env.d.ts
│   ├── .env.local.example
│   ├── app/
│   │   ├── globals.css
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   ├── sandbox/
│   │   └── users/
│   ├── components/
│   │   └── ApiStatus.tsx
│   └── lib/
│       └── api.ts
├── logs/
│   └── .gitkeep
├── notebooks/
├── scripts/
│   ├── check_dataset_readiness.py
│   ├── run_api.py
│   ├── run_cleaning_pipeline.py
│   ├── run_dataset_audit.py
│   ├── run_eda.py
│   ├── run_feature_engineering.py
│   ├── run_master_pipeline.py
│   ├── run_recommend.py
│   └── run_training_pipeline.py
├── src/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── app.py
│   │   └── schemas.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── config_manager.py
│   ├── data/
│   │   ├── __init__.py
│   │   ├── loader.py
│   │   ├── schemas.py
│   │   ├── audit/
│   │   ├── cleaning/
│   │   ├── eda/
│   │   └── validation/
│   ├── evaluation/
│   │   ├── __init__.py
│   │   ├── metrics.py
│   │   └── pipeline.py
│   ├── features/
│   │   ├── __init__.py
│   │   ├── interaction_features.py
│   │   ├── item_features.py
│   │   ├── pipeline.py
│   │   └── user_features.py
│   ├── models/
│   │   └── __init__.py
│   ├── pipeline/
│   │   ├── __init__.py
│   │   ├── master_pipeline.py
│   │   └── recommendation_engine.py
│   ├── profiling/
│   │   ├── __init__.py
│   │   ├── pipeline.py
│   │   ├── search_intent.py
│   │   └── user_profile.py
│   ├── ranking/
│   │   ├── __init__.py
│   │   ├── hybrid_ranker.py
│   │   ├── ltr_model.py
│   │   └── pipeline.py
│   ├── retrieval/
│   │   ├── __init__.py
│   │   ├── candidate_generator.py
│   │   ├── collaborative.py
│   │   ├── content_based.py
│   │   ├── pipeline.py
│   │   └── popularity.py
│   └── utils/
│       ├── __init__.py
│       ├── constants.py
│       ├── dataset_gate.py
│       ├── exceptions.py
│       ├── logger.py
│       └── paths.py
└── tests/
   ├── __init__.py
   ├── conftest.py
   ├── fixtures/
   ├── test_api.py
   ├── test_cleaning.py
   ├── test_config_manager.py
   ├── test_dataset_audit.py
   ├── test_dataset_gate.py
   ├── test_logger.py
   └── test_paths.py

---

## Features

Recommendation Pipeline
- Multi-source retrieval running in parallel
- Candidate pool merging with deduplication
- XGBoost LTR trained on behavioral features
- Hybrid scoring: content + collaborative + popularity + user affinity

User Profiling
- Activity level classification
- Category affinity scoring
- Preferred event type detection
- Interest extraction from interaction history

Search Intent Simulation
- Query generation from category hierarchy
- Intent type detection (browse / search)
- Confidence scoring

Evaluation Framework
- Precision@K
- Recall@K
- MAP@K
- NDCG@K
- Catalog coverage
- Recommendation diversity

---

## Dashboard

Three views served through a Next.js frontend connected to the FastAPI backend.

Executive Dashboard
- System health and API uptime
- Live evaluation metrics (Precision, Recall, MAP, NDCG)
- Model artifact registry
- Catalog coverage and diversity scores

User Intelligence
- User profile summary (interactions, activity level, preferred events)
- Category affinity visualization
- Interest tags extracted from behavior history

Recommendation Sandbox
- Input any User ID and optional search query
- Returns ranked product list in real time
- Per-item score breakdown: Content / CF / Popularity / Affinity / Sources
- Retrieval candidate pool display (top 20)

---

## Quickstart

1. Clone the repository

   git clone https://github.com/tanishqqq-hub/BehaviorRec
   

2. Install dependencies

   pip install -r requirements.txt

3. Add the RetailRocket dataset

   Place events.csv, item_properties.csv, category_tree.csv into data/raw/

4. Run the pipeline

   python run.py

5. Start the API

   uvicorn src.api.main:app --reload --port 8000

6. Start the frontend

   cd frontend
   npm install
   npm run dev

   Open http://localhost:3000

---

## API Endpoints

GET  /api/v1/health                        System health and uptime
GET  /api/v1/user/{user_id}/profile        Full user profile and category affinity
POST /api/v1/predict/rank                  Get ranked recommendations for a user
GET  /api/v1/metrics                       Evaluation metrics and model stats

---

## Engineering Decisions

Configuration-Driven Design
Every parameter — paths, model hyperparameters, thresholds, K values — lives in config.yaml.
No hardcoded values anywhere in source code.

Modular Pipeline
Each stage is independently testable and replaceable. Swap XGBoost for a neural ranker
without touching retrieval. Replace TF-IDF with embeddings without touching ranking.

Four-Stage Architecture
Retrieval narrows 235,000 items to ~500 candidates cheaply.
Ranking scores those 500 carefully using a trained model.
This mirrors how Amazon, YouTube, and TikTok handle scale.

Implicit Feedback Only
No ratings used. All signal derived from view, addtocart, and transaction events with
differential weighting (view=1, addtocart=3, transaction=5).

---

## Evaluation Notes

Metrics are intentionally low due to the extreme sparsity of the RetailRocket dataset
(>99.9% sparse interaction matrix) and the cold-start nature of most users (median
interactions per user is very low). These numbers are expected and consistent with
published results on this dataset. Improving them is a known direction:
- Embedding-based retrieval (two-tower model) over TF-IDF
- Session-based modeling for cold-start users
- Matrix factorization with implicit feedback (ALS)

---

## Acknowledgements

Dataset: RetailRocket — https://www.kaggle.com/datasets/retailrocket/ecommerce-dataset
Architecture inspired by: YouTube DNN (2016), Amazon DSSTNE, Netflix Personalization Research

---

## Author

Tanishq
