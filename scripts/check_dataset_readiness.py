#!/usr/bin/env python3
"""
Check dataset file presence and confirmation status.

This script does NOT load, parse, or validate dataset contents.
Full schema validation is performed in Phase 2 (Dataset Audit).

Usage:
    python scripts/check_dataset_readiness.py
    DATASET_CONFIRMED=true python scripts/check_dataset_readiness.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# Allow running from project root without installation
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config.config_manager import ConfigManager
from src.utils.dataset_gate import DatasetGate


def main() -> int:
    config = ConfigManager()
    gate = DatasetGate(config)
    report = gate.check_files()

    print(report.summary())
    print()
    print(DatasetGate.required_files_description())

    if report.present_files:
        print("\nFile sizes:")
        for key in report.present_files:
            size = report.file_sizes_bytes.get(key, 0)
            print(f"  {key}: {size:,} bytes")

    if not report.is_ready:
        print("\nStatus: NOT READY — pipeline remains locked.")
        return 1

    print("\nStatus: READY — awaiting Phase 2 reviewer approval.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
