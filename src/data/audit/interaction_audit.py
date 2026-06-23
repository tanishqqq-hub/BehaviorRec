"""
Interaction and sparsity analysis on events data.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from src.data.audit.models import InteractionAuditResult
from src.data.loader import read_csv_chunks


def audit_interactions(path: Path, chunksize: int = 200_000) -> InteractionAuditResult:
    """Compute user-item interaction statistics via chunked aggregation."""
    result = InteractionAuditResult()
    event_counts: dict[str, int] = {}
    users: set[int] = set()
    items: set[int] = set()
    user_counts: dict[int, int] = {}
    item_counts: dict[int, int] = {}
    min_ts = np.iinfo(np.int64).max
    max_ts = 0
    total = 0

    for chunk in read_csv_chunks(
        path,
        chunksize=chunksize,
        usecols=["timestamp", "visitorid", "event", "itemid"],
        dtype={"timestamp": "int64", "visitorid": "int64", "itemid": "int64"},
    ):
        total += len(chunk)
        min_ts = min(min_ts, int(chunk["timestamp"].min()))
        max_ts = max(max_ts, int(chunk["timestamp"].max()))

        for event, count in chunk["event"].value_counts().items():
            event_counts[event] = event_counts.get(event, 0) + int(count)

        chunk_users = chunk["visitorid"].unique()
        chunk_items = chunk["itemid"].unique()
        users.update(chunk_users.tolist())
        items.update(chunk_items.tolist())

        for uid, cnt in chunk["visitorid"].value_counts().items():
            user_counts[uid] = user_counts.get(uid, 0) + int(cnt)
        for iid, cnt in chunk["itemid"].value_counts().items():
            item_counts[iid] = item_counts.get(iid, 0) + int(cnt)

    user_freq = list(user_counts.values())
    item_freq = list(item_counts.values())
    n_users = len(users)
    n_items = len(items)

    result.total_events = total
    result.unique_users = n_users
    result.unique_items = n_items
    result.event_counts = event_counts
    result.event_pct = {
        k: round(100.0 * v / max(total, 1), 2) for k, v in event_counts.items()
    }
    result.min_timestamp = int(min_ts) if total > 0 else 0
    result.max_timestamp = int(max_ts) if total > 0 else 0

    if total > 0:
        start = datetime.fromtimestamp(min_ts / 1000, tz=timezone.utc)
        end = datetime.fromtimestamp(max_ts / 1000, tz=timezone.utc)
        result.date_range_days = (end - start).total_seconds() / 86400.0

    result.interactions_per_user_mean = round(float(np.mean(user_freq)), 2) if user_freq else 0.0
    result.interactions_per_user_median = round(float(np.median(user_freq)), 2) if user_freq else 0.0
    result.interactions_per_user_max = max(user_freq) if user_freq else 0
    result.interactions_per_item_mean = round(float(np.mean(item_freq)), 2) if item_freq else 0.0
    result.interactions_per_item_median = round(float(np.median(item_freq)), 2) if item_freq else 0.0

    matrix_cells = n_users * n_items
    if matrix_cells > 0:
        result.matrix_density = round(total / matrix_cells, 8)
        result.sparsity_pct = round(100.0 * (1 - result.matrix_density), 4)

    return result
