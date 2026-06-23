# Data Dictionary — RetailRocket Dataset

## Overview

The RetailRocket e-commerce dataset contains anonymous user behavioral events, product properties in EAV format, and a category hierarchy. This dictionary documents every field and its role in the recommendation platform.

---

## events.csv

User-item interaction log. Primary source for collaborative filtering, ranking labels, and behavioral features.

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| `timestamp` | int64 | No | Unix epoch milliseconds when the event occurred |
| `visitorid` | int64 | No | Anonymous visitor (user) identifier |
| `event` | string | No | Interaction type: `view`, `addtocart`, `transaction` |
| `itemid` | int64 | No | Product identifier |
| `transactionid` | string | Yes | Purchase transaction ID; populated only for `transaction` events |

### Event Semantics

| Event | Business Meaning | Implicit Weight |
|-------|-----------------|-----------------|
| `view` | Product page view | 1.0 |
| `addtocart` | Added to cart | 3.0 |
| `transaction` | Purchase completed | 5.0 |

---

## category_tree.csv

Hierarchical product category structure.

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| `categoryid` | int64 | No | Unique category identifier |
| `parentid` | int64 | Yes | Parent category ID; empty/null for root categories |

---

## item_properties_part1.csv / item_properties_part2.csv

Entity-Attribute-Value (EAV) product metadata. Both files share identical schema and are concatenated for analysis.

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| `timestamp` | int64 | No | When the property value was recorded (epoch ms) |
| `itemid` | int64 | No | Product identifier |
| `property` | string | No | Property name (e.g. `categoryid`, `available`) or numeric ID |
| `value` | string | No | Property value; may encode multiple IDs or numeric values |

### Key Properties

| Property | Purpose |
|----------|---------|
| `categoryid` | Links item to category tree |
| `available` | Stock availability flag (0/1) |
| Numeric IDs | Opaque attribute keys (e.g. price, brand references) |

---

## Entity Relationships

```
visitorid ──< events >── itemid ──< item_properties
                                      │
                                      └── property=categoryid ──> category_tree
```

---

## Recommendation System Mapping

| Platform Component | Dataset Source | Key Fields |
|-------------------|----------------|------------|
| User profiling | events | visitorid, event, timestamp |
| Item catalog | events, item_properties | itemid, property, value |
| Implicit feedback matrix | events | visitorid, itemid, event |
| Ranking labels | events | event (transaction > addtocart > view) |
| Content features | item_properties | property, value |
| Category affinity | category_tree + item_properties | categoryid, parentid |
| Popularity / trending | events | timestamp, event |
| Availability filter | item_properties | available |

---

## Known Data Characteristics

- **No search queries** — search intent must be simulated (Phase 6)
- **High sparsity** — user-item matrix is >99.99% sparse
- **Implicit feedback only** — no explicit ratings
- **EAV properties** — requires pivoting/feature extraction for content-based retrieval
- **Temporal data** — supports time-based splits and recency features
