"""
Validation rules for cleaned datasets.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from src.utils.constants import EVENT_TYPES, EVENT_WEIGHTS
from src.utils.exceptions import DataValidationError


@dataclass
class ValidationResult:
    rule_name: str
    passed: bool
    message: str
    rows_affected: int = 0


@dataclass
class ValidationReport:
    dataset: str
    results: list[ValidationResult] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(r.passed for r in self.results)

    def add(self, rule_name: str, passed: bool, message: str, rows_affected: int = 0) -> None:
        self.results.append(ValidationResult(rule_name, passed, message, rows_affected))


def validate_events(df: pd.DataFrame) -> ValidationReport:
    """Run post-cleaning validation on events DataFrame."""
    report = ValidationReport(dataset="events")
    required = ["timestamp", "visitorid", "event", "itemid"]

    for col in required:
        null_count = int(df[col].isna().sum())
        report.add(
            f"no_null_{col}",
            null_count == 0,
            f"Null {col}: {null_count}",
            null_count,
        )

    invalid_events = ~df["event"].isin(EVENT_TYPES)
    invalid_count = int(invalid_events.sum())
    report.add(
        "valid_event_types",
        invalid_count == 0,
        f"Invalid event types: {invalid_count}",
        invalid_count,
    )

    dup_count = int(df.duplicated().sum())
    report.add(
        "no_duplicates",
        dup_count == 0,
        f"Duplicate rows: {dup_count}",
        dup_count,
    )

    neg_ts = int((df["timestamp"] <= 0).sum())
    report.add("positive_timestamps", neg_ts == 0, f"Non-positive timestamps: {neg_ts}", neg_ts)

    neg_users = int((df["visitorid"] <= 0).sum())
    report.add("positive_visitorids", neg_users == 0, f"Non-positive visitorids: {neg_users}", neg_users)

    neg_items = int((df["itemid"] <= 0).sum())
    report.add("positive_itemids", neg_items == 0, f"Non-positive itemids: {neg_items}", neg_items)

    if "event_weight" in df.columns:
        weight_map = df.groupby("event")["event_weight"].first().to_dict()
        weights_ok = all(weight_map.get(e) == EVENT_WEIGHTS[e] for e in EVENT_TYPES if e in weight_map)
        report.add("event_weights_mapped", weights_ok, f"Event weights: {weight_map}")

    return report


def validate_category_tree(df: pd.DataFrame) -> ValidationReport:
    """Run post-cleaning validation on category tree."""
    report = ValidationReport(dataset="category_tree")

    dup_count = int(df.duplicated(subset=["categoryid"]).sum())
    report.add("unique_categoryids", dup_count == 0, f"Duplicate categoryids: {dup_count}", dup_count)

    cat_ids = set(df["categoryid"].tolist())
    parent_ids = set(df["parentid"].dropna().astype(int).tolist())
    orphans = parent_ids - cat_ids
    report.add(
        "valid_parent_refs",
        len(orphans) == 0,
        f"Orphan parent references: {len(orphans)}",
        len(orphans),
    )

    return report


def validate_items(df: pd.DataFrame) -> ValidationReport:
    """Run post-cleaning validation on items master table."""
    report = ValidationReport(dataset="items")

    dup_count = int(df.duplicated(subset=["itemid"]).sum())
    report.add("unique_itemids", dup_count == 0, f"Duplicate itemids: {dup_count}", dup_count)

    if "categoryid" in df.columns:
        null_cat = int(df["categoryid"].isna().sum())
        report.add("category_coverage", null_cat == 0, f"Items missing category: {null_cat}", null_cat)

    return report


def assert_validation_passed(report: ValidationReport) -> None:
    """Raise if any validation rule failed."""
    if not report.passed:
        failures = [r for r in report.results if not r.passed]
        messages = "\n".join(f"  - {r.rule_name}: {r.message}" for r in failures)
        raise DataValidationError(f"Validation failed for {report.dataset}:\n{messages}")
