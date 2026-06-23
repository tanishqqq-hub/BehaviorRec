"""Tests for project path resolution."""

from __future__ import annotations

from pathlib import Path

from src.utils.paths import ProjectPaths


class TestProjectPaths:
    def test_from_config_resolves_paths(self, config) -> None:
        paths = ProjectPaths.from_config(config)
        assert paths.root.is_dir()
        assert paths.data_raw.name == "raw"
        assert "data" in str(paths.data_raw)

    def test_ensure_directories_creates_missing(self, config, tmp_path: Path) -> None:
        config.config["paths"]["data"]["interim"] = str(tmp_path / "new_interim")
        paths = ProjectPaths.from_config(config)
        paths.ensure_directories()
        assert (tmp_path / "new_interim").exists()

    def test_raw_dataset_files_mapping(self, config) -> None:
        paths = ProjectPaths.from_config(config)
        files = paths.raw_dataset_files(config)
        assert "events" in files
        assert files["events"].name == "events.csv"
        assert files["events"].parent == paths.data_raw
