"""
Item properties analysis across part1 and part2 files.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from src.data.audit.models import ItemPropertiesAuditResult
from src.data.loader import read_csv_chunks


def audit_item_properties(
    paths: list[Path],
    chunksize: int = 500_000,
    top_n: int = 20,
) -> ItemPropertiesAuditResult:
    """Analyze item properties via chunked aggregation."""
    result = ItemPropertiesAuditResult()
    property_counter: Counter[str] = Counter()
    items: set[int] = set()
    items_with_category: set[int] = set()
    items_with_availability: set[int] = set()
    total = 0

    for path in paths:
        for chunk in read_csv_chunks(
            path,
            chunksize=chunksize,
            usecols=["itemid", "property"],
            dtype={"itemid": "int64", "property": "str"},
        ):
            total += len(chunk)
            items.update(chunk["itemid"].unique().tolist())

            prop_counts = chunk["property"].value_counts()
            for prop, cnt in prop_counts.items():
                property_counter[str(prop)] += int(cnt)

            cat_mask = chunk["property"] == "categoryid"
            if cat_mask.any():
                items_with_category.update(
                    chunk.loc[cat_mask, "itemid"].unique().tolist()
                )

            avail_mask = chunk["property"] == "available"
            if avail_mask.any():
                items_with_availability.update(
                    chunk.loc[avail_mask, "itemid"].unique().tolist()
                )

    result.total_rows = total
    result.unique_items = len(items)
    result.unique_properties = len(property_counter)
    result.top_properties = dict(property_counter.most_common(top_n))
    result.items_with_category = len(items_with_category)
    result.items_with_availability = len(items_with_availability)

    if result.unique_items > 0:
        result.category_coverage_pct = round(
            100.0 * len(items_with_category) / result.unique_items, 2
        )

    return result
