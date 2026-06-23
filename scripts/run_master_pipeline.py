#!/usr/bin/env python3
"""Run full offline training pipeline (Phases 3-13)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.config.config_manager import ConfigManager
from src.pipeline.master_pipeline import MasterPipeline


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-cleaning", action="store_true")
    parser.add_argument("--skip-eda", action="store_true")
    parser.add_argument("--skip-evaluation", action="store_true")
    args = parser.parse_args()

    MasterPipeline(ConfigManager()).run(
        skip_cleaning=args.skip_cleaning,
        skip_eda=args.skip_eda,
        skip_evaluation=args.skip_evaluation,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
