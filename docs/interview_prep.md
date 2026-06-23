# Interview Preparation — Phase 17

## Resume Bullet Points

- Built an end-to-end **recommendation platform** on 2.7M RetailRocket events using a multi-stage pipeline: retrieval → candidate generation → hybrid ranking → API serving
- Implemented **three retrieval strategies** (TF-IDF content-based, item-item collaborative filtering, time-decayed popularity) merging into a unified 500-candidate pool
- Designed a **hybrid ranker** fusing content, CF, popularity, user affinity, and behavioral signals with explainable score breakdowns
- Trained **XGBoost Learning-to-Rank** (pairwise objective) with offline evaluation: Precision@K, Recall@K, MAP@K, NDCG@K, coverage, diversity
- Shipped **FastAPI** inference service + **Next.js** executive dashboard with user intelligence and recommendation sandbox
- Optimized feature/profiling pipelines from **hours to seconds** via vectorized pandas (eliminated O(users × events) Python loops)

---

## Architecture Explanation (60 seconds)

"We ingest RetailRocket behavioral data through a gated audit and cleaning pipeline, producing parquet artifacts. Offline, we train three retrievers and a hybrid ranker. Online, a FastAPI service loads serialized models, generates candidates per user from their event history, ranks them with weighted fusion, and returns explainable recommendations. A Next.js dashboard proxies to the API for demos."

---

## Design Decisions

| Decision | Rationale |
|----------|-----------|
| Multi-stage retrieval + ranking | Industry standard (Amazon/YouTube); separates recall from precision |
| Item-item CF (not user-user) | Better scalability; 1.4M users makes user-user expensive |
| Hybrid before LTR | Interpretable baseline; LTR adds learned re-ranking |
| Parquet processed layer | Fast columnar reads; typed schema |
| Next.js `/backend` proxy | Avoids CORS issues in local dev |
| Vectorized profiling | Per-user Python loops don't scale on 1.4M users |

---

## Tradeoffs

| Tradeoff | Choice | Alternative |
|----------|--------|-------------|
| CF coverage | Top 5K items only | Full catalog CF (memory/time) |
| Content vectors | TF-IDF on properties | Embeddings / transformers |
| Evaluation | 500-user temporal holdout | Full-catalog offline replay |
| Interaction features | Full 2.7M row materialization | On-the-fly at rank time |

---

## Mock Interview Questions

1. **Why retrieval before ranking?**  
   Can't score every item per request. Retrieval reduces millions of items to hundreds of candidates in milliseconds.

2. **How do you handle cold-start users?**  
   Popularity retriever + category trends; no CF/content seeds until first interactions.

3. **Why is sparsity a problem?**  
   99.999% matrix density means CF similarities are noisy; hybrid with content/popularity stabilizes results.

4. **How would you scale this to production?**  
   ANN index (FAISS), Redis candidate cache, feature store, model server (Triton), A/B testing layer.

5. **How do you evaluate without explicit ratings?**  
   Temporal split; treat add-to-cart/transaction as relevant items; implicit feedback metrics.

---

## System Design Diagram

```
Events → Clean → Features → Train Retrievers → Train Ranker → Evaluate
                                    ↓
                              FastAPI (online)
                                    ↓
                              Next.js Dashboard
```
