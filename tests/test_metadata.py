"""Metadata has a single source: ``pyproject.toml``."""

import importlib.metadata
import tomllib
from pathlib import Path

import pytest

from sampleproject import PKG_INFO, VERSION, read_version

PYPROJECT = Path(__file__).resolve().parent.parent / "pyproject.toml"


def test_version_comes_from_pyproject():
    with PYPROJECT.open("rb") as f:
        project = tomllib.load(f)["project"]
    assert project["version"] == VERSION
    assert project["name"] == PKG_INFO["name"]


def test_pkg_info_is_complete():
    assert all(PKG_INFO[key] for key in ("name", "title", "version"))


def test_read_version_prefers_pyproject(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nversion = "9.8.7"\n', encoding="utf-8"
    )
    assert read_version(tmp_path) == "9.8.7"


def test_read_version_falls_back_to_metadata(tmp_path):
    assert read_version(tmp_path) == VERSION


def test_read_version_without_any_source(tmp_path, monkeypatch):
    def missing(_name):
        raise importlib.metadata.PackageNotFoundError

    monkeypatch.setattr(importlib.metadata, "version", missing)
    with pytest.raises(LookupError):
        read_version(tmp_path)
