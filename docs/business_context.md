# Business Context

## Domain

**Retail e-commerce recommendation** using real user behavioral data from the RetailRocket dataset.

## Dataset Overview

| File | Description | Key Fields |
|------|-------------|------------|
| `events.csv` | User-item interactions | timestamp, visitorid, event, itemid, transactionid |
| `item_properties_part1.csv` | Product attributes (part 1) | timestamp, itemid, property, value |
| `item_properties_part2.csv` | Product attributes (part 2) | timestamp, itemid, property, value |
| `category_tree.csv` | Category hierarchy | categoryid, parentid |

## Event Types

| Event | Business Meaning | Implicit Signal Strength |
|-------|-----------------|-------------------------|
| `view` | Product page view | Weak positive |
| `addtocart` | Added to shopping cart | Strong positive |
| `transaction` | Purchase completed | Strongest positive |

## Business Objectives

1. **Increase conversion** — Surface products users are likely to purchase
2. **Improve engagement** — Recommend relevant items based on browsing history
3. **Catalog discovery** — Balance popularity with long-tail item exposure
4. **Personalization** — Tailor recommendations per user profile and intent

## Recommendation Scenarios

| Scenario | Input | Output |
|----------|-------|--------|
| Homepage | User ID | Top-K personalized products |
| Product page | User ID + item context | Similar / complementary items |
| Search simulation | User ID + query | Intent-matched ranked products |
| Cold start (new user) | Popularity + category trends | Trending products |
| Cold start (new item) | Content features (category, properties) | Category-based recommendations |

## Key Business Metrics (Offline Proxy)

| Metric | Business Interpretation |
|--------|------------------------|
| Precision@K | % of recommended items that user would interact with |
| Recall@K | % of user's relevant items captured in recommendations |
| NDCG@K | Quality of ranking order |
| Coverage | % of catalog represented in recommendations |
| Diversity | Category spread — avoids filter bubbles |

## Constraints

- **No search queries in dataset** — Search intent must be simulated (Phase 6)
- **Implicit feedback only** — No explicit ratings; purchase is strongest signal
- **High sparsity** — Typical e-commerce user-item matrix; CF must handle cold start
- **Temporal dynamics** — User preferences shift; recency features are critical

## Stakeholders

| Stakeholder | Interest |
|-------------|----------|
| Product team | Conversion lift, engagement |
| Engineering | Latency, scalability, maintainability |
| Data science | Model quality, evaluation rigor |
| Interviewers / reviewers | Architecture clarity, explainability, demo UX |
