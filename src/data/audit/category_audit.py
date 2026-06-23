"""
Category hierarchy analysis.
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import pandas as pd

from src.data.audit.models import CategoryAuditResult


def audit_categories(path: Path) -> CategoryAuditResult:
    """Analyze category tree structure and depth."""
    df = pd.read_csv(path, dtype={"categoryid": "int64"})
    result = CategoryAuditResult(total_categories=len(df))

    children_map: dict[int, list[int]] = defaultdict(list)
    parent_map: dict[int, int | None] = {}

    for _, row in df.iterrows():
        cat_id = int(row["categoryid"])
        parent_id = row["parentid"]
        if pd.isna(parent_id):
            parent_map[cat_id] = None
        else:
            parent_id = int(parent_id)
            parent_map[cat_id] = parent_id
            children_map[parent_id].append(cat_id)

    cat_ids = set(df["categoryid"].tolist())
    result.root_categories = sum(1 for p in parent_map.values() if p is None)
    result.categories_with_children = len(children_map)

    all_children = {c for kids in children_map.values() for c in kids}
    result.leaf_categories = len(cat_ids - all_children)

    parent_ids = {p for p in parent_map.values() if p is not None}
    result.orphan_parent_refs = len(parent_ids - cat_ids)

    def depth(cat_id: int, memo: dict[int, int]) -> int:
        if cat_id in memo:
            return memo[cat_id]
        parent = parent_map.get(cat_id)
        if parent is None:
            memo[cat_id] = 1
        else:
            memo[cat_id] = 1 + depth(parent, memo)
        return memo[cat_id]

    depth_memo: dict[int, int] = {}
    depths = [depth(int(cid), depth_memo) for cid in cat_ids]
    result.max_depth = max(depths) if depths else 0

    return result
