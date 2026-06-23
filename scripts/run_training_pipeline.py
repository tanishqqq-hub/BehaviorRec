#!/usr/bin/env python3
"""Run phases 6-13 (profiling through evaluation)."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.config.config_manager import ConfigManager
from src.evaluation.pipeline import EvaluationPipeline
from src.profiling.pipeline import ProfilingPipeline
from src.ranking.pipeline import RankingTrainingPipeline
from src.retrieval.pipeline import RetrievalTrainingPipeline
from src.utils.dataset_gate import DatasetGate
from src.utils.logger import configure_root_logging, get_logger

logger = get_logger(__name__)


def main() -> int:
    config = ConfigManager()
    configure_root_logging(config.get("logging", default={}))
    DatasetGate(config).assert_ready()

    logger.info("=== Phases 6-7: Profiling ===")
    ProfilingPipeline(config).run()

    logger.info("=== Phases 8-10: Retrieval Training ===")
    RetrievalTrainingPipeline(config).run()

    logger.info("=== Phases 11-12: Ranking Training ===")
    RankingTrainingPipeline(config).run()

    logger.info("=== Phase 13: Evaluation ===")
    EvaluationPipeline(config).run()

    logger.info("=== Training pipeline complete ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
