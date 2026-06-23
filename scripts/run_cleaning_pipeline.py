#!/usr/bin/env python3
"""Run Phase 3 data cleaning pipeline."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config.config_manager import ConfigManager
from src.data.cleaning.pipeline import DataCleaningPipeline
from src.utils.logger import configure_root_logging, get_logger


def main() -> int:
    config = ConfigManager()
    configure_root_logging(config.get("logging", default={}))
    logger = get_logger(__name__)

    pipeline = DataCleaningPipeline(config)
    report = pipeline.run()

    logger.info("Output files:")
    for name, path in report.output_files.items():
        logger.info("  %s: %s (%s rows)", name, path, f"{report.output_rows.get(name, 0):,}")

    return 0 if report.passed else 1


if __name__ == "__main__":
    sys.exit(main())
