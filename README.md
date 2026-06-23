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
