"""
Ranking training pipeline — Phases 11-12.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from src.config.config_manager import ConfigManager
from src.ranking.hybrid_ranker import HybridRanker
from src.ranking.ltr_model import LearningToRankModel, build_ltr_training_data
from src.utils.logger import get_logger
from src.utils.paths import ProjectPaths

logger = get_logger(__name__)


@dataclass
class RankingReport:
    generated_at: str = ""
    model_paths: dict[str, str] = field(default_factory=dict)
    feature_importance: dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "generated_at": self.generated_at,
            "model_paths": self.model_paths,
            "feature_importance": self.feature_importance,
        }


class RankingTrainingPipeline:
    def __init__(self, config: ConfigManager) -> None:
        self.config = config
        self.paths = ProjectPaths.from_config(config)
        weights = config.get("recommendation", "ranking", "hybrid_weights", default={})
        self.hybrid = HybridRanker(weights=weights)
        self.ltr = LearningToRankModel()

    def run(self) -> RankingReport:
        import pandas as pd

        report = RankingReport(generated_at=datetime.now(tz=timezone.utc).isoformat())
        model_dir = self.paths.data_models
        model_dir.mkdir(parents=True, exist_ok=True)

        events = pd.read_parquet(self.paths.data_processed / "events.parquet")

        logger.info("Training LTR model...")
        features, labels, groups = build_ltr_training_data(events)
        self.ltr.fit(features, labels, groups)

        ltr_path = model_dir / "ltr_model.json"
        self.ltr.save(ltr_path)
        report.model_paths["ltr"] = str(ltr_path)
        report.feature_importance = self.ltr.feature_importance()

        report_path = model_dir / "ranking_report.json"
        with report_path.open("w", encoding="utf-8") as handle:
            json.dump(report.to_dict(), handle, indent=2)

        logger.info("Ranking training complete.")
        return report
