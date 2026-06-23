"""
Data models for dataset audit results.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class FileAuditResult:
    file_key: str
    path: str
    exists: bool
    size_bytes: int = 0
    row_count: int = 0
    columns_found: list[str] = field(default_factory=list)
    columns_expected: list[str] = field(default_factory=list)
    schema_valid: bool = False
    missing_columns: list[str] = field(default_factory=list)
    extra_columns: list[str] = field(default_factory=list)
    dtypes: dict[str, str] = field(default_factory=dict)


@dataclass
class MissingValueResult:
    column: str
    null_count: int
    null_pct: float
    empty_string_count: int = 0


@dataclass
class QualityAuditResult:
    file_key: str
    duplicate_rows: int = 0
    duplicate_pct: float = 0.0
    missing_values: list[MissingValueResult] = field(default_factory=list)
    invalid_event_types: list[str] = field(default_factory=list)
    invalid_event_count: int = 0
    orphan_item_refs: int = 0
    issues: list[str] = field(default_factory=list)


@dataclass
class InteractionAuditResult:
    total_events: int = 0
    unique_users: int = 0
    unique_items: int = 0
    event_counts: dict[str, int] = field(default_factory=dict)
    event_pct: dict[str, float] = field(default_factory=dict)
    min_timestamp: int = 0
    max_timestamp: int = 0
    date_range_days: float = 0.0
    interactions_per_user_mean: float = 0.0
    interactions_per_user_median: float = 0.0
    interactions_per_user_max: int = 0
    interactions_per_item_mean: float = 0.0
    interactions_per_item_median: float = 0.0
    matrix_density: float = 0.0
    sparsity_pct: float = 0.0


@dataclass
class CategoryAuditResult:
    total_categories: int = 0
    root_categories: int = 0
    max_depth: int = 0
    leaf_categories: int = 0
    categories_with_children: int = 0
    orphan_parent_refs: int = 0


@dataclass
class ItemPropertiesAuditResult:
    total_rows: int = 0
    unique_items: int = 0
    unique_properties: int = 0
    top_properties: dict[str, int] = field(default_factory=dict)
    items_with_category: int = 0
    items_with_availability: int = 0
    category_coverage_pct: float = 0.0


@dataclass
class DatasetAuditReport:
    """Complete Phase 2 audit report."""

    dataset_name: str = "retailrocket"
    files: list[FileAuditResult] = field(default_factory=list)
    quality: list[QualityAuditResult] = field(default_factory=list)
    interactions: InteractionAuditResult | None = None
    categories: CategoryAuditResult | None = None
    item_properties: ItemPropertiesAuditResult | None = None
    recommendation_mappings: list[dict[str, Any]] = field(default_factory=list)
    summary: dict[str, Any] = field(default_factory=dict)
    passed: bool = False

    def to_dict(self) -> dict[str, Any]:
        """Serialize report to a JSON-compatible dictionary."""

        def _serialize(obj: Any) -> Any:
            if hasattr(obj, "__dataclass_fields__"):
                return {k: _serialize(v) for k, v in obj.__dict__.items()}
            if isinstance(obj, list):
                return [_serialize(i) for i in obj]
            if isinstance(obj, dict):
                return {k: _serialize(v) for k, v in obj.items()}
            return obj

        return _serialize(self)
