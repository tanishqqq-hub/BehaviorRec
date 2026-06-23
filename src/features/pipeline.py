"""
Feature engineering pipeline — Phase 5.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config.config_manager import ConfigManager
from src.features.interaction_features import build_interaction_features
from src.features.item_features import build_item_features
from src.features.user_features import build_user_features
from src.utils.logger import get_logger
from src.utils.paths import ProjectPaths

logger = get_logger(__name__)


@dataclass
class FeatureReport:
    generated_at: str = ""
    output_files: dict[str, str] = field(default_factory=dict)
    row_counts: dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "generated_at": self.generated_at,
            "output_files": self.output_files,
            "row_counts": self.row_counts,
        }


class FeatureEngineeringPipeline:
    """Build and persist user, item, and interaction features."""

    def __init__(self, config: ConfigManager) -> None:
        self.config = config
        self.paths = ProjectPaths.from_config(config)

    def run(self) -> FeatureReport:
        import pandas as pd

        report = FeatureReport(generated_at=datetime.now(tz=timezone.utc).isoformat())
        out_dir = self.paths.data_features
        out_dir.mkdir(parents=True, exist_ok=True)

        events = pd.read_parquet(self.paths.data_processed / "events.parquet")
        items = pd.read_parquet(self.paths.data_processed / "items.parquet")

        t0 = time.perf_counter()
        logger.info("Building user features...")
        user_feat = build_user_features(events, items)
        user_path = out_dir / "user_features.parquet"
        user_feat.to_parquet(user_path, index=False)
        report.output_files["user_features"] = str(user_path)
        report.row_counts["user_features"] = len(user_feat)
        logger.info("User features done in %.1fs", time.perf_counter() - t0)

        t0 = time.perf_counter()
        logger.info("Building item features...")
        item_feat = build_item_features(events, items)
        item_path = out_dir / "item_features.parquet"
        item_feat.to_parquet(item_path, index=False)
        report.output_files["item_features"] = str(item_path)
        report.row_counts["item_features"] = len(item_feat)
        logger.info("Item features done in %.1fs", time.perf_counter() - t0)

        t0 = time.perf_counter()
        logger.info("Building interaction features...")
        interaction_feat = build_interaction_features(events)
        int_path = out_dir / "interaction_features.parquet"
        interaction_feat.to_parquet(int_path, index=False)
        report.output_files["interaction_features"] = str(int_path)
        report.row_counts["interaction_features"] = len(interaction_feat)
        logger.info("Interaction features done in %.1fs", time.perf_counter() - t0)

        report_path = out_dir / "feature_report.json"
        with report_path.open("w", encoding="utf-8") as handle:
            json.dump(report.to_dict(), handle, indent=2)

        logger.info("Feature engineering complete.")
        return report
