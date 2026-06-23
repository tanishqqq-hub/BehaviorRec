"""Tests for dataset audit modules."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.data.audit.category_audit import audit_categories
from src.data.audit.interaction_audit import audit_interactions
from src.data.audit.item_properties_audit import audit_item_properties
from src.data.audit.quality_audit import (
    audit_category_tree_quality,
    audit_events_quality,
)
from src.data.audit.schema_audit import validate_file_schema


@pytest.fixture
def fixtures_dir() -> Path:
    return Path(__file__).parent / "fixtures"


class TestSchemaAudit:
    def test_validates_events_schema(self, fixtures_dir: Path) -> None:
        result = validate_file_schema("events", fixtures_dir / "events.csv", count_rows=True)
        assert result.schema_valid is True
        assert result.row_count == 5
        assert result.missing_columns == []

    def test_validates_category_schema(self, fixtures_dir: Path) -> None:
        result = validate_file_schema(
            "category_tree", fixtures_dir / "category_tree.csv", count_rows=True
        )
        assert result.schema_valid is True
        assert result.row_count == 4


class TestQualityAudit:
    def test_events_quality(self, fixtures_dir: Path) -> None:
        result = audit_events_quality(fixtures_dir / "events.csv", chunksize=10)
        assert result.invalid_event_count == 0
        assert result.file_key == "events"

    def test_category_quality(self, fixtures_dir: Path) -> None:
        result = audit_category_tree_quality(fixtures_dir / "category_tree.csv")
        assert result.file_key == "category_tree"


class TestInteractionAudit:
    def test_interaction_stats(self, fixtures_dir: Path) -> None:
        result = audit_interactions(fixtures_dir / "events.csv", chunksize=10)
        assert result.total_events == 5
        assert result.unique_users == 2
        assert result.unique_items == 3
        assert result.event_counts["view"] == 3
        assert result.event_counts["transaction"] == 1


class TestCategoryAudit:
    def test_category_depth(self, fixtures_dir: Path) -> None:
        result = audit_categories(fixtures_dir / "category_tree.csv")
        assert result.total_categories == 4
        assert result.root_categories == 1
        assert result.max_depth >= 2


class TestItemPropertiesAudit:
    def test_item_properties(self, fixtures_dir: Path) -> None:
        result = audit_item_properties([fixtures_dir / "item_properties_part1.csv"])
        assert result.unique_items == 2
        assert result.items_with_category == 2
        assert "categoryid" in result.top_properties
