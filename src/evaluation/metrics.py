"""
Offline evaluation metrics — Phase 13.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np


@dataclass
class EvaluationMetrics:
    precision_at_k: dict[int, float] = field(default_factory=dict)
    recall_at_k: dict[int, float] = field(default_factory=dict)
    map_at_k: dict[int, float] = field(default_factory=dict)
    ndcg_at_k: dict[int, float] = field(default_factory=dict)
    coverage: float = 0.0
    diversity: float = 0.0
    num_users_evaluated: int = 0


def precision_at_k(recommended: list[int], relevant: set[int], k: int) -> float:
    if k == 0:
        return 0.0
    hits = sum(1 for item in recommended[:k] if item in relevant)
    return hits / k


def recall_at_k(recommended: list[int], relevant: set[int], k: int) -> float:
    if not relevant:
        return 0.0
    hits = sum(1 for item in recommended[:k] if item in relevant)
    return hits / len(relevant)


def average_precision(recommended: list[int], relevant: set[int], k: int) -> float:
    if not relevant:
        return 0.0
    score, hits = 0.0, 0
    for i, item in enumerate(recommended[:k], 1):
        if item in relevant:
            hits += 1
            score += hits / i
    return score / min(len(relevant), k)


def ndcg_at_k(recommended: list[int], relevant: set[int], k: int) -> float:
    dcg = sum(
        1.0 / math.log2(i + 2)
        for i, item in enumerate(recommended[:k])
        if item in relevant
    )
    ideal_hits = min(len(relevant), k)
    idcg = sum(1.0 / math.log2(i + 2) for i in range(ideal_hits))
    return dcg / idcg if idcg > 0 else 0.0


def catalog_coverage(all_recommended: list[list[int]], catalog_size: int) -> float:
    if catalog_size == 0:
        return 0.0
    unique = set(item for recs in all_recommended for item in recs)
    return len(unique) / catalog_size


def category_diversity(
    recommended: list[int],
    item_categories: dict[int, int],
) -> float:
    if not recommended:
        return 0.0
    cats = [item_categories[i] for i in recommended if i in item_categories]
    if not cats:
        return 0.0
    return len(set(cats)) / len(cats)


def evaluate_recommendations(
    user_recommendations: dict[int, list[int]],
    user_relevant: dict[int, set[int]],
    item_categories: dict[int, int],
    catalog_size: int,
    k_values: list[int] | None = None,
) -> EvaluationMetrics:
    k_values = k_values or [5, 10, 20]
    metrics = EvaluationMetrics(num_users_evaluated=len(user_recommendations))

    precisions = {k: [] for k in k_values}
    recalls = {k: [] for k in k_values}
    maps = {k: [] for k in k_values}
    ndcgs = {k: [] for k in k_values}
    diversities: list[float] = []

    all_recs: list[list[int]] = []
    for user_id, recs in user_recommendations.items():
        relevant = user_relevant.get(user_id, set())
        if not relevant:
            continue
        all_recs.append(recs)
        diversities.append(category_diversity(recs, item_categories))
        for k in k_values:
            precisions[k].append(precision_at_k(recs, relevant, k))
            recalls[k].append(recall_at_k(recs, relevant, k))
            maps[k].append(average_precision(recs, relevant, k))
            ndcgs[k].append(ndcg_at_k(recs, relevant, k))

    for k in k_values:
        metrics.precision_at_k[k] = round(float(np.mean(precisions[k])), 4) if precisions[k] else 0.0
        metrics.recall_at_k[k] = round(float(np.mean(recalls[k])), 4) if recalls[k] else 0.0
        metrics.map_at_k[k] = round(float(np.mean(maps[k])), 4) if maps[k] else 0.0
        metrics.ndcg_at_k[k] = round(float(np.mean(ndcgs[k])), 4) if ndcgs[k] else 0.0

    metrics.coverage = round(catalog_coverage(all_recs, catalog_size), 4)
    metrics.diversity = round(float(np.mean(diversities)), 4) if diversities else 0.0
    return metrics
