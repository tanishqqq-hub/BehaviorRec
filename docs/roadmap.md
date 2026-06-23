# Development Roadmap

## Phase Overview

| Phase | Name | Deliverables | Dependencies |
|-------|------|--------------|--------------|
| **1** | **Project Foundation** | Structure, config, logging, docs, tests | — |
| 2 | Dataset Audit | EDA, schema validation, data dictionary, quality report | Dataset confirmed |
| 3 | Data Cleaning & Validation | Cleaning pipeline, validation rules, processed data | Phase 2 |
| 4 | Exploratory Data Analysis | User/product/interaction analysis, visualizations | Phase 3 |
| 5 | Feature Engineering | User, product, interaction features | Phase 4 |
| 6 | Search Intent Simulation | Query generation, category prediction, intent scoring | Phase 5 |
| 7 | User Profiling | Interest vectors, category affinity, behavioral patterns | Phase 5 |
| 8 | Content-Based Retrieval | TF-IDF, product vectors, cosine similarity | Phase 5 |
| 9 | Collaborative Filtering | User-user, item-item CF, sparse matrices | Phase 5 |
| 10 | Candidate Generation | Multi-source retrieval merge, unified pool | Phases 8–9 |
| 11 | Hybrid Ranking Engine | Weighted score fusion, component breakdown | Phase 10 |
| 12 | Learning To Rank | XGBoost ranker, feature importance | Phase 11 |
| 13 | Evaluation Framework | P@K, R@K, MAP@K, NDCG@K, coverage, diversity | Phase 12 |
| 14 | End-to-End Pipeline | Integrated retrieval → rank → recommend | Phase 13 |
| 15 | Production API & Frontend | FastAPI + Next.js dashboards | Phase 14 |
| 16 | Project Polish | Refactoring, diagrams, README, cleanup | Phase 15 |
| 17 | Resume & Interview Prep | Bullets, design docs, mock interview Q&A | Phase 16 |

---

## Phase 1 — Completed Deliverables

- [x] Business understanding documented
- [x] Architecture design (`docs/architecture.md`)
- [x] Folder structure scaffolded for all phases
- [x] Configuration system (YAML + env overrides + dotenv)
- [x] Logging system (console + rotating file)
- [x] Path management (`ProjectPaths`)
- [x] Exception hierarchy
- [x] Dataset gate (confirmation + file presence)
- [x] Unit tests (config, logger, paths, dataset gate)
- [x] `pyproject.toml`, requirements, `.gitignore`
- [x] README and documentation

---

## Phase 2 — Completed Deliverables

- [x] File existence, schema, column, and row count verification
- [x] Data dictionary (`docs/data_dictionary.md`)
- [x] Recommendation system mapping
- [x] Data quality assessment (missing values, duplicates)
- [x] Interaction and sparsity analysis
- [x] Category tree and item properties analysis
- [x] Audit report (`artifacts/audit/dataset_audit_report.md`)
- [x] Unit tests with fixtures (`tests/test_dataset_audit.py`)

---

## Phase 2 — Dataset Audit (Next)

**Prerequisites:**
1. All four CSV files in `data/raw/`
2. Reviewer approval to proceed
3. `DATASET_CONFIRMED=true`

**Tasks:**
- Verify file existence, schema, columns, row counts
- Build data dictionary
- Map fields to recommendation system components
- Assess data quality (missing values, duplicates, consistency)
- Analyze interaction sparsity and event distribution
- Produce audit report

**STOP after audit report — await reviewer approval before Phase 3.**

---

## Critical Path

```
Phase 1 → [Dataset Gate] → Phase 2 → Phase 3 → Phase 4 → Phase 5
                                                              │
                    ┌─────────────────────────────────────────┤
                    ▼                     ▼                   ▼
               Phase 6              Phase 7            Phase 8–9
            (Search Intent)      (User Profiling)      (Retrieval)
                    │                     │                   │
                    └─────────────────────┴───────────────────┘
                                          │
                                          ▼
                                    Phase 10 (Candidates)
                                          │
                                          ▼
                                    Phase 11–12 (Ranking)
                                          │
                                          ▼
                                    Phase 13 (Evaluation)
                                          │
                                          ▼
                                    Phase 14 (Pipeline)
                                          │
                                          ▼
                                    Phase 15 (API + UI)
                                          │
                                          ▼
                                    Phase 16–17 (Polish)
```

---

## Risk Register

| Risk | Mitigation |
|------|-----------|
| Dataset not provided | Dataset gate blocks pipeline; clear instructions |
| High sparsity hurts CF | Hybrid retrieval + popularity fallback |
| No search data | Simulated query generation from user behavior |
| Cold start users/items | Content-based + popularity strategies |
| Overfitting LTR model | Temporal train/test split, regularization |

---

## Definition of Done (Per Phase)

1. Complete implementation (no placeholders)
2. Unit tests where applicable
3. Documentation updated
4. Expected output demonstrated
5. Production notes documented
6. **STOP — await reviewer approval**
