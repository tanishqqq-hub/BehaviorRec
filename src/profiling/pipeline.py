"""
Profiling pipeline — Phases 6 & 7.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from src.config.config_manager import ConfigManager
from src.profiling.search_intent import build_intent_dataset
from src.profiling.user_profile import build_all_profiles
from src.utils.logger import get_logger
from src.utils.paths import ProjectPaths

logger = get_logger(__name__)


@dataclass
class ProfilingReport:
    generated_at: str = ""
    output_files: dict[str, str] = field(default_factory=dict)
    row_counts: dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "generated_at": self.generated_at,
            "output_files": self.output_files,
            "row_counts": self.row_counts,
        }


class ProfilingPipeline:
    def __init__(self, config: ConfigManager) -> None:
        self.config = config
        self.paths = ProjectPaths.from_config(config)

    def run(self) -> ProfilingReport:
        import pandas as pd

        report = ProfilingReport(generated_at=datetime.now(tz=timezone.utc).isoformat())
        out_dir = self.paths.data_features
        out_dir.mkdir(parents=True, exist_ok=True)

        events = pd.read_parquet(self.paths.data_processed / "events.parquet")
        items = pd.read_parquet(self.paths.data_processed / "items.parquet")
        categories = pd.read_parquet(self.paths.data_processed / "category_tree.parquet")
        user_features = pd.read_parquet(out_dir / "user_features.parquet")

        t0 = time.perf_counter()
        logger.info("Building search intent dataset...")
        intents = build_intent_dataset(
            events, items, categories, user_features=user_features
        )
        intent_path = out_dir / "search_intents.parquet"
        intents.to_parquet(intent_path, index=False)
        report.output_files["search_intents"] = str(intent_path)
        report.row_counts["search_intents"] = len(intents)
        logger.info("Search intents done in %.1fs", time.perf_counter() - t0)

        t0 = time.perf_counter()
        logger.info("Building user profiles...")
        profiles = build_all_profiles(user_features, events, items)
        profile_path = out_dir / "user_profiles.parquet"
        profiles.to_parquet(profile_path, index=False)
        report.output_files["user_profiles"] = str(profile_path)
        report.row_counts["user_profiles"] = len(profiles)
        logger.info("User profiles done in %.1fs", time.perf_counter() - t0)

        report_path = out_dir / "profiling_report.json"
        with report_path.open("w", encoding="utf-8") as handle:
            json.dump(report.to_dict(), handle, indent=2)

        logger.info("Profiling complete.")
        return report
