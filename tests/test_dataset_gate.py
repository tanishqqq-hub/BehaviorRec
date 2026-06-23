"""Tests for dataset readiness gate."""

from __future__ import annotations

import os
from unittest.mock import patch

import pytest

from src.utils.dataset_gate import DatasetGate
from src.utils.exceptions import DatasetFileMissingError, DatasetNotConfirmedError


class TestDatasetGate:
    def test_not_confirmed_by_default(self, config) -> None:
        gate = DatasetGate(config)
        with patch.dict(os.environ, {"DATASET_CONFIRMED": ""}, clear=False):
            os.environ.pop("DATASET_CONFIRMED", None)
            assert gate.is_confirmed() is False

    def test_confirmed_with_env_var(self, config) -> None:
        gate = DatasetGate(config)
        with patch.dict(os.environ, {"DATASET_CONFIRMED": "true"}):
            assert gate.is_confirmed() is True

    def test_check_files_reports_present(self, config) -> None:
        gate = DatasetGate(config)
        report = gate.check_files()
        # Files may or may not exist depending on reviewer setup;
        # test structure only
        assert hasattr(report, "present_files")
        assert hasattr(report, "missing_files")
        assert isinstance(report.summary(), str)

    def test_assert_ready_raises_when_not_confirmed(self, config) -> None:
        gate = DatasetGate(config)
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("DATASET_CONFIRMED", None)
            with pytest.raises(DatasetNotConfirmedError):
                gate.assert_ready()

    def test_assert_ready_raises_when_files_missing(self, config, tmp_path) -> None:
        config.config["paths"]["data"]["raw"] = str(tmp_path / "empty_raw")
        gate = DatasetGate(config)
        with patch.dict(os.environ, {"DATASET_CONFIRMED": "true"}):
            with pytest.raises(DatasetFileMissingError, match="missing"):
                gate.assert_ready()

    def test_is_ready_property(self) -> None:
        from src.utils.dataset_gate import DatasetReadinessReport

        ready = DatasetReadinessReport(confirmed=True, all_files_present=True)
        not_ready = DatasetReadinessReport(confirmed=False, all_files_present=True)
        assert ready.is_ready is True
        assert not_ready.is_ready is False
