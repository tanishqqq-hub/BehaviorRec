"""
Data quality assessment: missing values, duplicates, consistency.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.data.audit.models import MissingValueResult, QualityAuditResult
from src.data.loader import read_csv_chunks
from src.utils.constants import EVENT_TYPES


def audit_events_quality(path: Path, chunksize: int = 200_000) -> QualityAuditResult:
    """Assess events data quality via chunked scan."""
    result = QualityAuditResult(file_key="events")
    total_rows = 0
    duplicate_count = 0
    invalid_event_count = 0
    invalid_types: set[str] = set()
    null_counts: dict[str, int] = {c: 0 for c in [
        "timestamp", "visitorid", "event", "itemid", "transactionid"
    ]}
    empty_txn = 0

    for chunk in read_csv_chunks(path, chunksize=chunksize):
        total_rows += len(chunk)
        duplicate_count += chunk.duplicated().sum()

        for col in ["timestamp", "visitorid", "event", "itemid"]:
            null_counts[col] += int(chunk[col].isna().sum())

        txn_null = chunk["transactionid"].isna().sum()
        txn_empty = (chunk["transactionid"].astype(str).str.strip() == "").sum()
        null_counts["transactionid"] += int(txn_null)
        empty_txn += int(txn_empty)

        invalid_mask = ~chunk["event"].isin(EVENT_TYPES)
        invalid_event_count += int(invalid_mask.sum())
        if invalid_mask.any():
            invalid_types.update(chunk.loc[invalid_mask, "event"].unique().tolist())

    result.duplicate_rows = int(duplicate_count)
    result.duplicate_pct = round(100.0 * duplicate_count / max(total_rows, 1), 4)
    result.invalid_event_count = invalid_event_count
    result.invalid_event_types = sorted(invalid_types)

    for col, count in null_counts.items():
        empty = empty_txn if col == "transactionid" else 0
        result.missing_values.append(MissingValueResult(
            column=col,
            null_count=count,
            null_pct=round(100.0 * count / max(total_rows, 1), 4),
            empty_string_count=empty,
        ))

    if result.duplicate_pct > 1.0:
        result.issues.append(f"High duplicate rate: {result.duplicate_pct}%")
    if invalid_event_count > 0:
        result.issues.append(f"Invalid event types found: {invalid_types}")
    if null_counts["timestamp"] > 0 or null_counts["visitorid"] > 0:
        result.issues.append("Null values in required event fields")

    return result


def audit_category_tree_quality(path: Path) -> QualityAuditResult:
    """Assess category tree quality."""
    df = pd.read_csv(path, dtype={"categoryid": "int64"})
    result = QualityAuditResult(file_key="category_tree")
    total = len(df)

    result.duplicate_rows = int(df.duplicated().sum())
    result.duplicate_pct = round(100.0 * result.duplicate_rows / max(total, 1), 4)

    cat_ids = set(df["categoryid"].tolist())
    parent_ids = set(df["parentid"].dropna().astype(int).tolist())
    orphan_parents = parent_ids - cat_ids
    result.orphan_item_refs = len(orphan_parents)

    for col in ["categoryid", "parentid"]:
        null_count = int(df[col].isna().sum())
        result.missing_values.append(MissingValueResult(
            column=col,
            null_count=null_count,
            null_pct=round(100.0 * null_count / max(total, 1), 4),
        ))

    if result.duplicate_rows > 0:
        result.issues.append(f"Duplicate category rows: {result.duplicate_rows}")
    if orphan_parents:
        result.issues.append(f"Orphan parent references: {len(orphan_parents)}")

    return result


def audit_item_properties_quality(
    paths: list[Path],
    chunksize: int = 500_000,
) -> QualityAuditResult:
    """Assess item properties quality across both parts."""
    result = QualityAuditResult(file_key="item_properties")
    total_rows = 0
    duplicate_count = 0
    null_counts: dict[str, int] = {
        "timestamp": 0, "itemid": 0, "property": 0, "value": 0
    }

    for path in paths:
        for chunk in read_csv_chunks(path, chunksize=chunksize):
            total_rows += len(chunk)
            duplicate_count += int(chunk.duplicated().sum())
            for col in null_counts:
                null_counts[col] += int(chunk[col].isna().sum())

    result.duplicate_rows = duplicate_count
    result.duplicate_pct = round(100.0 * duplicate_count / max(total_rows, 1), 4)

    for col, count in null_counts.items():
        result.missing_values.append(MissingValueResult(
            column=col,
            null_count=count,
            null_pct=round(100.0 * count / max(total_rows, 1), 4),
        ))

    if null_counts["itemid"] > 0 or null_counts["property"] > 0:
        result.issues.append("Null values in required item property fields")

    return result
