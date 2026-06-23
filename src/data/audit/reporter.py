"""
Audit report generation (JSON + Markdown).
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.data.audit.models import DatasetAuditReport


def _fmt_ts(epoch_ms: int) -> str:
    if epoch_ms <= 0:
        return "N/A"
    return datetime.fromtimestamp(epoch_ms / 1000, tz=timezone.utc).strftime(
        "%Y-%m-%d %H:%M:%S UTC"
    )


def _fmt_bytes(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.2f} {unit}" if unit != "B" else f"{n} {unit}"
        n /= 1024
    return f"{n:.2f} TB"


def generate_markdown_report(report: DatasetAuditReport) -> str:
    """Render audit report as Markdown."""
    lines: list[str] = [
        "# Dataset Audit Report — RetailRocket",
        "",
        f"**Generated:** {datetime.now(tz=timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        f"**Status:** {'PASSED' if report.passed else 'FAILED'}",
        "",
        "---",
        "",
        "## 1. File Inventory",
        "",
        "| File | Exists | Rows | Size | Schema Valid |",
        "|------|--------|------|------|--------------|",
    ]

    for f in report.files:
        lines.append(
            f"| {f.file_key} | {'Yes' if f.exists else 'No'} | "
            f"{f.row_count:,} | {_fmt_bytes(f.size_bytes)} | "
            f"{'Yes' if f.schema_valid else 'No'} |"
        )

    lines.extend(["", "## 2. Schema Validation", ""])
    for f in report.files:
        lines.append(f"### {f.file_key}")
        lines.append(f"- **Columns found:** `{', '.join(f.columns_found)}`")
        lines.append(f"- **Expected:** `{', '.join(f.columns_expected)}`")
        if f.missing_columns:
            lines.append(f"- **Missing:** `{', '.join(f.missing_columns)}`")
        if f.extra_columns:
            lines.append(f"- **Extra:** `{', '.join(f.extra_columns)}`")
        lines.append("")

    lines.extend(["## 3. Data Quality", ""])
    for q in report.quality:
        lines.append(f"### {q.file_key}")
        lines.append(f"- Duplicates: {q.duplicate_rows:,} ({q.duplicate_pct}%)")
        if q.invalid_event_count:
            lines.append(f"- Invalid events: {q.invalid_event_count:,}")
        if q.invalid_event_types:
            lines.append(f"- Invalid types: `{q.invalid_event_types}`")
        lines.append("")
        lines.append("| Column | Null Count | Null % | Empty Strings |")
        lines.append("|--------|------------|--------|---------------|")
        for mv in q.missing_values:
            lines.append(
                f"| {mv.column} | {mv.null_count:,} | {mv.null_pct}% | "
                f"{mv.empty_string_count:,} |"
            )
        if q.issues:
            lines.append("")
            lines.append("**Issues:**")
            for issue in q.issues:
                lines.append(f"- {issue}")
        lines.append("")

    if report.interactions:
        ix = report.interactions
        lines.extend([
            "## 4. Interaction Analysis",
            "",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Total events | {ix.total_events:,} |",
            f"| Unique users (visitors) | {ix.unique_users:,} |",
            f"| Unique items | {ix.unique_items:,} |",
            f"| Date range | {_fmt_ts(ix.min_timestamp)} → {_fmt_ts(ix.max_timestamp)} |",
            f"| Span (days) | {ix.date_range_days:.1f} |",
            f"| Interactions/user (mean) | {ix.interactions_per_user_mean} |",
            f"| Interactions/user (median) | {ix.interactions_per_user_median} |",
            f"| Interactions/user (max) | {ix.interactions_per_user_max:,} |",
            f"| Interactions/item (mean) | {ix.interactions_per_item_mean} |",
            f"| Interactions/item (median) | {ix.interactions_per_item_median} |",
            f"| Matrix density | {ix.matrix_density} |",
            f"| Sparsity | {ix.sparsity_pct}% |",
            "",
            "### Event Distribution",
            "",
            "| Event | Count | % |",
            "|-------|-------|---|",
        ])
        for event, count in sorted(ix.event_counts.items(), key=lambda x: -x[1]):
            pct = ix.event_pct.get(event, 0)
            lines.append(f"| {event} | {count:,} | {pct}% |")
        lines.append("")

    if report.categories:
        cat = report.categories
        lines.extend([
            "## 5. Category Tree Analysis",
            "",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Total categories | {cat.total_categories:,} |",
            f"| Root categories | {cat.root_categories:,} |",
            f"| Leaf categories | {cat.leaf_categories:,} |",
            f"| Categories with children | {cat.categories_with_children:,} |",
            f"| Max depth | {cat.max_depth} |",
            f"| Orphan parent refs | {cat.orphan_parent_refs} |",
            "",
        ])

    if report.item_properties:
        ip = report.item_properties
        lines.extend([
            "## 6. Item Properties Analysis",
            "",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Total property rows | {ip.total_rows:,} |",
            f"| Unique items | {ip.unique_items:,} |",
            f"| Unique property keys | {ip.unique_properties:,} |",
            f"| Items with categoryid | {ip.items_with_category:,} |",
            f"| Items with availability | {ip.items_with_availability:,} |",
            f"| Category coverage | {ip.category_coverage_pct}% |",
            "",
            "### Top Property Keys",
            "",
            "| Property | Count |",
            "|----------|-------|",
        ])
        for prop, count in ip.top_properties.items():
            lines.append(f"| {prop} | {count:,} |")
        lines.append("")

    lines.extend([
        "## 7. Recommendation System Mapping",
        "",
        "| Component | Source | Fields | Usage |",
        "|-----------|--------|--------|-------|",
    ])
    for m in report.recommendation_mappings:
        lines.append(
            f"| {m['component']} | {m['source_table']} | "
            f"`{', '.join(m['fields'])}` | {m['usage']} |"
        )

    lines.extend(["", "## 8. Summary", ""])
    for key, value in report.summary.items():
        lines.append(f"- **{key}:** {value}")

    lines.append("")
    return "\n".join(lines)


def save_report(
    report: DatasetAuditReport,
    output_dir: Path,
) -> dict[str, Path]:
    """Persist audit report as JSON and Markdown."""
    output_dir.mkdir(parents=True, exist_ok=True)

    json_path = output_dir / "dataset_audit_report.json"
    md_path = output_dir / "dataset_audit_report.md"

    with json_path.open("w", encoding="utf-8") as handle:
        json.dump(report.to_dict(), handle, indent=2, default=str)

    md_path.write_text(generate_markdown_report(report), encoding="utf-8")

    return {"json": json_path, "markdown": md_path}
