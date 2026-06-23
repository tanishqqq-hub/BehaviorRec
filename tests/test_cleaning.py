"""Tests for data cleaning pipeline."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.data.cleaning.category_cleaner import clean_category_tree
from src.data.cleaning.events_cleaner import clean_events
from src.data.cleaning.item_properties_cleaner import build_items_master, clean_item_properties
from src.data.validation.rules import validate_events, validate_category_tree, validate_items


@pytest.fixture
def fixtures_dir() -> Path:
    return Path(__file__).parent / "fixtures"


class TestEventsCleaner:
    def test_clean_events(self, fixtures_dir: Path) -> None:
        df = clean_events(fixtures_dir / "events.csv", chunksize=10)
        assert len(df) == 5
        assert "event_weight" in df.columns
        assert "event_datetime" in df.columns
        report = validate_events(df)
        assert report.passed


class TestCategoryCleaner:
    def test_clean_categories(self, fixtures_dir: Path) -> None:
        df = clean_category_tree(fixtures_dir / "category_tree.csv")
        assert len(df) == 4
        assert "is_root" in df.columns
        report = validate_category_tree(df)
        assert report.passed


class TestItemPropertiesCleaner:
    def test_clean_and_build_items(self, fixtures_dir: Path) -> None:
        props = clean_item_properties([fixtures_dir / "item_properties_part1.csv"], chunksize=10)
        items = build_items_master(props, event_item_ids={1, 2, 3})
        assert len(items) == 2
        report = validate_items(items)
        assert report.passed
