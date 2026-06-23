"""
Schema validation for RetailRocket CSV files.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.data.audit.models import FileAuditResult
from src.data.loader import count_csv_rows, read_csv_head
from src.data.schemas import ALL_SCHEMAS, DatasetSchema


def validate_file_schema(
    file_key: str,
    path: Path,
    count_rows: bool = True,
) -> FileAuditResult:
    """Validate column presence and infer dtypes from a CSV file."""
    schema: DatasetSchema = ALL_SCHEMAS[file_key]
    result = FileAuditResult(
        file_key=file_key,
        path=str(path),
        exists=path.exists(),
        columns_expected=schema.column_names,
    )

    if not path.exists():
        return result

    result.size_bytes = path.stat().st_size
    sample = read_csv_head(path, nrows=1000)
    result.columns_found = list(sample.columns)
    result.dtypes = {col: str(sample[col].dtype) for col in sample.columns}

    expected_set = set(schema.column_names)
    found_set = set(result.columns_found)
    result.missing_columns = sorted(expected_set - found_set)
    result.extra_columns = sorted(found_set - expected_set)
    result.schema_valid = len(result.missing_columns) == 0

    if count_rows:
        result.row_count = count_csv_rows(path)

    return result
