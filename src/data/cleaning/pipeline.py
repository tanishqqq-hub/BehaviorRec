"""
Data cleaning pipeline orchestrator — Phase 3.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from src.config.config_manager import ConfigManager
from src.data.cleaning.category_cleaner import clean_category_tree
from src.data.cleaning.events_cleaner import clean_events
from src.data.cleaning.item_properties_cleaner import (
    build_items_master,
    clean_item_properties,
)
from src.data.validation.rules import (
    ValidationReport,
    assert_validation_passed,
    validate_category_tree,
    validate_events,
    validate_items,
)
from src.utils.dataset_gate import DatasetGate
from src.utils.logger import get_logger
from src.utils.paths import ProjectPaths

logger = get_logger(__name__)


@dataclass
class CleaningReport:
    started_at: str = ""
    completed_at: str = ""
    input_rows: dict[str, int] = field(default_factory=dict)
    output_rows: dict[str, int] = field(default_factory=dict)
    rows_removed: dict[str, int] = field(default_factory=dict)
    validation: dict[str, bool] = field(default_factory=dict)
    output_files: dict[str, str] = field(default_factory=dict)
    passed: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "input_rows": self.input_rows,
            "output_rows": self.output_rows,
            "rows_removed": self.rows_removed,
            "validation": self.validation,
            "output_files": self.output_files,
            "passed": self.passed,
        }


class DataCleaningPipeline:
    """End-to-end data cleaning and validation pipeline."""

    def __init__(self, config: ConfigManager) -> None:
        self.config = config
        self.paths = ProjectPaths.from_config(config)
        self.gate = DatasetGate(config)
        self.clean_cfg = config.get("cleaning", default={})

    def run(self) -> CleaningReport:
        self.gate.assert_ready()
        report = CleaningReport(started_at=datetime.now(tz=timezone.utc).isoformat())

        raw = self.paths.raw_dataset_files(self.config)
        out_cfg = self.clean_cfg.get("processed_files", {})
        output_dir = self.paths.data_processed
        output_dir.mkdir(parents=True, exist_ok=True)

        # --- Events ---
        logger.info("Cleaning events...")
        events_raw_count = sum(1 for _ in open(raw["events"], encoding="utf-8")) - 1
        report.input_rows["events"] = events_raw_count

        events_df = clean_events(
            raw["events"],
            remove_duplicates=self.clean_cfg.get("remove_duplicate_events", True),
        )
        events_val = validate_events(events_df)
        assert_validation_passed(events_val)
        report.validation["events"] = events_val.passed
        report.output_rows["events"] = len(events_df)
        report.rows_removed["events"] = events_raw_count - len(events_df)

        events_path = output_dir / out_cfg.get("events", "events.parquet")
        events_df.to_parquet(events_path, index=False)
        report.output_files["events"] = str(events_path)

        # --- Category tree ---
        logger.info("Cleaning category tree...")
        cat_df = clean_category_tree(raw["category_tree"])
        report.input_rows["category_tree"] = len(cat_df) + 0  # small file
        cat_val = validate_category_tree(cat_df)
        assert_validation_passed(cat_val)
        report.validation["category_tree"] = cat_val.passed
        report.output_rows["category_tree"] = len(cat_df)

        cat_path = output_dir / out_cfg.get("category_tree", "category_tree.parquet")
        cat_df.to_parquet(cat_path, index=False)
        report.output_files["category_tree"] = str(cat_path)

        # --- Item properties ---
        logger.info("Cleaning item properties (may take several minutes)...")
        props_df = clean_item_properties(
            [raw["item_properties_part1"], raw["item_properties_part2"]],
            dedup_strategy=self.clean_cfg.get("item_properties_dedup_strategy", "latest_timestamp"),
        )
        report.input_rows["item_properties"] = len(props_df)
        report.output_rows["item_properties"] = len(props_df)

        props_path = output_dir / out_cfg.get("item_properties", "item_properties.parquet")
        props_df.to_parquet(props_path, index=False)
        report.output_files["item_properties"] = str(props_path)

        # --- Items master ---
        logger.info("Building items master table...")
        event_item_ids = set(events_df["itemid"].unique().tolist())
        items_df = build_items_master(props_df, event_item_ids=event_item_ids)

        if self.clean_cfg.get("filter_unavailable_items", False):
            before = len(items_df)
            items_df = items_df[items_df["available"] == 1]
            logger.info("Filtered unavailable items: %s -> %s", before, len(items_df))

        items_val = validate_items(items_df)
        assert_validation_passed(items_val)
        report.validation["items"] = items_val.passed
        report.output_rows["items"] = len(items_df)

        items_path = output_dir / out_cfg.get("items", "items.parquet")
        items_df.to_parquet(items_path, index=False)
        report.output_files["items"] = str(items_path)

        report.completed_at = datetime.now(tz=timezone.utc).isoformat()
        report.passed = all(report.validation.values())

        report_path = output_dir / "cleaning_report.json"
        with report_path.open("w", encoding="utf-8") as handle:
            json.dump(report.to_dict(), handle, indent=2)

        logger.info("Cleaning pipeline complete. Passed=%s", report.passed)
        return report
