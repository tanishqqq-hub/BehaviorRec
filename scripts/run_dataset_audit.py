#!/usr/bin/env python3
"""
Run Phase 2 dataset audit on RetailRocket files in data/raw/.

Usage:
    DATASET_CONFIRMED=true python scripts/run_dataset_audit.py
    DATASET_CONFIRMED=true python scripts/run_dataset_audit.py --skip-item-properties
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config.config_manager import ConfigManager
from src.data.audit.auditor import DatasetAuditor
from src.utils.dataset_gate import DatasetGate
from src.utils.logger import configure_root_logging, get_logger
from src.utils.paths import ProjectPaths


def main() -> int:
    parser = argparse.ArgumentParser(description="Run RetailRocket dataset audit (Phase 2)")
    parser.add_argument(
        "--skip-item-properties",
        action="store_true",
        help="Skip item properties analysis (faster, less complete)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help="Output directory for audit reports (default: artifacts/audit)",
    )
    args = parser.parse_args()

    config = ConfigManager()
    configure_root_logging(config.get("logging", default={}))
    logger = get_logger(__name__)

    paths = ProjectPaths.from_config(config)
    output_dir = Path(args.output_dir) if args.output_dir else paths.artifacts / "audit"

    gate = DatasetGate(config)
    readiness = gate.check_files()
    print(readiness.summary())

    if not readiness.all_files_present:
        print("\nCannot run audit: missing dataset files.")
        return 1

    if not readiness.confirmed:
        print(
            f"\nSet {gate.confirmation_env_var}=true to run audit "
            "(reviewer approval required)."
        )
        return 1

    auditor = DatasetAuditor(config)
    report = auditor.run(
        skip_item_properties=args.skip_item_properties,
        output_dir=output_dir,
    )

    print(f"\nAudit complete. Passed: {report.passed}")
    print(f"Reports saved to: {output_dir}")
    for key, value in report.summary.items():
        print(f"  {key}: {value}")

    return 0 if report.passed else 1


if __name__ == "__main__":
    sys.exit(main())
