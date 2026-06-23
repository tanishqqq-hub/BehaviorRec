"""
Dataset audit orchestrator — Phase 2 entry point.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src.config.config_manager import ConfigManager
from src.data.audit.category_audit import audit_categories
from src.data.audit.interaction_audit import audit_interactions
from src.data.audit.item_properties_audit import audit_item_properties
from src.data.audit.models import DatasetAuditReport
from src.data.audit.quality_audit import (
    audit_category_tree_quality,
    audit_events_quality,
    audit_item_properties_quality,
)
from src.data.audit.reporter import save_report
from src.data.audit.schema_audit import validate_file_schema
from src.data.schemas import RECOMMENDATION_MAPPINGS
from src.utils.dataset_gate import DatasetGate
from src.utils.logger import get_logger
from src.utils.paths import ProjectPaths

logger = get_logger(__name__)

FILE_KEYS = [
    "events",
    "category_tree",
    "item_properties_part1",
    "item_properties_part2",
]


class DatasetAuditor:
    """
    Runs full Phase 2 dataset audit:
    schema → quality → interactions → categories → item properties.
    """

    def __init__(self, config: ConfigManager) -> None:
        self.config = config
        self.paths = ProjectPaths.from_config(config)
        self.gate = DatasetGate(config)

    def run(
        self,
        skip_item_properties: bool = False,
        output_dir: Path | None = None,
    ) -> DatasetAuditReport:
        """
        Execute complete dataset audit.

        Raises:
            DatasetGateError: If files are missing.
        """
        self.gate.assert_ready()
        logger.info("Starting dataset audit (Phase 2)")

        raw_files = self.paths.raw_dataset_files(self.config)
        report = DatasetAuditReport(dataset_name=self.config.get("data", "dataset", default="retailrocket"))

        # 1. Schema + row counts
        logger.info("Validating schemas and counting rows...")
        for key in FILE_KEYS:
            path = raw_files[key]
            file_result = validate_file_schema(key, path, count_rows=True)
            report.files.append(file_result)
            logger.info(
                "  %s: %s rows, schema_valid=%s",
                key, f"{file_result.row_count:,}", file_result.schema_valid,
            )

        all_schemas_valid = all(f.schema_valid and f.exists for f in report.files)

        # 2. Quality audits
        logger.info("Running quality assessments...")
        report.quality.append(audit_events_quality(raw_files["events"]))
        report.quality.append(audit_category_tree_quality(raw_files["category_tree"]))

        if not skip_item_properties:
            report.quality.append(audit_item_properties_quality([
                raw_files["item_properties_part1"],
                raw_files["item_properties_part2"],
            ]))

        # 3. Interaction analysis
        logger.info("Analyzing interactions (this may take several minutes)...")
        report.interactions = audit_interactions(raw_files["events"])

        # 4. Category analysis
        logger.info("Analyzing category tree...")
        report.categories = audit_categories(raw_files["category_tree"])

        # 5. Item properties analysis
        if not skip_item_properties:
            logger.info("Analyzing item properties (this may take several minutes)...")
            report.item_properties = audit_item_properties([
                raw_files["item_properties_part1"],
                raw_files["item_properties_part2"],
            ])

        # 6. Recommendation mappings
        report.recommendation_mappings = [
            {
                "component": m.component,
                "source_table": m.source_table,
                "fields": m.fields,
                "usage": m.usage,
            }
            for m in RECOMMENDATION_MAPPINGS
        ]

        # 7. Summary
        ix = report.interactions
        report.summary = self._build_summary(report, all_schemas_valid, ix)
        report.passed = all_schemas_valid and self._quality_passed(report)

        if output_dir:
            paths = save_report(report, output_dir)
            logger.info("Audit report saved: %s", paths["markdown"])

        logger.info("Dataset audit complete. Passed=%s", report.passed)
        return report

    def _quality_passed(self, report: DatasetAuditReport) -> bool:
        for q in report.quality:
            if q.invalid_event_count > 0:
                return False
            if q.file_key == "events":
                required_nulls = [mv for mv in q.missing_values if mv.column in (
                    "timestamp", "visitorid", "event", "itemid"
                )]
                if any(mv.null_count > 0 for mv in required_nulls):
                    return False
        return True

    def _build_summary(
        self,
        report: DatasetAuditReport,
        schema_valid: bool,
        ix: Any,
    ) -> dict[str, str]:
        total_rows = sum(f.row_count for f in report.files)
        quality_issues = sum(len(q.issues) for q in report.quality)

        return {
            "Total rows (all files)": f"{total_rows:,}",
            "Schema validation": "PASS" if schema_valid else "FAIL",
            "Unique users": f"{ix.unique_users:,}" if ix else "N/A",
            "Unique items (events)": f"{ix.unique_items:,}" if ix else "N/A",
            "Sparsity": f"{ix.sparsity_pct}%" if ix else "N/A",
            "Quality issues flagged": str(quality_issues),
            "Recommendation readiness": (
                "Ready for Phase 3 (Data Cleaning)"
                if schema_valid and self._quality_passed(report)
                else "Requires remediation before cleaning"
            ),
        }
