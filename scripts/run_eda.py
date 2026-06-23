#!/usr/bin/env python3
"""Run Phase 4 EDA."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.config.config_manager import ConfigManager
from src.data.eda.analyzer import EDAAnalyzer
from src.utils.logger import configure_root_logging


def main() -> int:
    config = ConfigManager()
    configure_root_logging(config.get("logging", default={}))
    EDAAnalyzer(config).run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
