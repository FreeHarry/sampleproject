"""The build script runs its steps in order; all tools are faked."""

import importlib.util
import shutil
import subprocess
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "dev" / "build_dist.py"
PYPROJECT = '[project]\nname = "demo"\nversion = "1.0"\n'
OUTPUT = Path("dist", "demo-1.0")

# ============================================================================ #
# Fixtures


@pytest.fixture
def build_dist(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    """Return a fresh copy of the script for a fictional project."""
    spec = importlib.util.spec_from_file_location("build_dist_script", SCRIPT)
    assert spec
    assert spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "ROOT", tmp_path)
    monkeypatch.setattr(module, "IS_WINNT", False)
    (tmp_path / "pyproject.toml").write_text(PYPROJECT, encoding="utf-8")
    for name in ("CHANGELOG.md", "LICENSE.txt"):
        (tmp_path / name).touch()
    return module


@pytest.fixture
def calls(
    build_dist: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> list[str]:
    """Fake all tools; return the names of those that ran."""
    names: list[str] = []

    def run(command: tuple[str | Path, ...], **_kwargs: object) -> None:
        name = Path(command[0]).name
        if Path(command[1]).name == "make.py":
            name = "clean" if "clean" in command else "docs"
        names.append(name)
        if name == "docs":
            html = tmp_path / "docs" / "build" / "html"
            html.mkdir(parents=True)
            (html / "index.html").touch()
        elif name == "iscc":
            assert "/DMyAppVersion=1.0" in command
            assert (tmp_path / "build" / "docs" / "index.html").exists()
            (tmp_path / "build-setup-x64").mkdir()
            (tmp_path / "build-setup-x64" / "demo-setup-x64.exe").touch()

    def freeze(options: dict[str, dict[str, Any]], **_kwargs: object) -> None:
        names.append("freeze")
        assert Path.cwd() == tmp_path
        Path(options["build_exe"]["build_exe"]).mkdir()

    monkeypatch.setattr(subprocess, "run", run)
    monkeypatch.setattr(
        build_dist.importlib,
        "import_module",
        lambda _name: SimpleNamespace(setup=freeze),
    )
    monkeypatch.setattr(shutil, "which", lambda name: name)
    return names


@pytest.fixture
def app(
    build_dist: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Turn the project into an app with docs and installer, on Windows."""
    monkeypatch.setattr(build_dist, "IS_WINNT", True)
    text = f"{PYPROJECT}[tool.cxfreeze]\n"
    (tmp_path / "pyproject.toml").write_text(text, encoding="utf-8")
    (tmp_path / "setup.iss").touch()
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "make.py").touch()


# ============================================================================ #
# Steps


@pytest.mark.usefixtures("app")
def test_builds_everything_in_order(
    build_dist: ModuleType, calls: list[str], tmp_path: Path
) -> None:
    old = tmp_path / OUTPUT / "old.txt"
    old.parent.mkdir(parents=True)
    old.touch()
    assert build_dist.main([]) == 0
    assert calls == ["clean", "docs", "uv", "freeze", "iscc"]
    assert {path.name for path in (tmp_path / OUTPUT).iterdir()} == {
        "demo-1.0-docs.zip",
        "demo-1.0-winnt.zip",
        "demo-setup-x64.exe",
        "winnt",
    }
    assert (tmp_path / OUTPUT / "winnt" / "docs" / "index.html").exists()
    assert not (tmp_path / "build").exists()
    assert not (tmp_path / "build-setup-x64").exists()


def test_skips_missing_docs_and_app(
    build_dist: ModuleType, calls: list[str]
) -> None:
    assert build_dist.main([]) == 0
    assert calls == ["uv"]


@pytest.mark.usefixtures("app")
def test_skips_the_app_outside_windows(
    build_dist: ModuleType, calls: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(build_dist, "IS_WINNT", False)
    monkeypatch.setattr(shutil, "which", lambda _name: None)
    assert build_dist.main(["app"]) == 0
    assert calls == []


def test_single_step_keeps_other_packages(
    build_dist: ModuleType, calls: list[str], tmp_path: Path
) -> None:
    old = tmp_path / OUTPUT / "old.txt"
    old.parent.mkdir(parents=True)
    old.touch()
    assert build_dist.main(["source"]) == 0
    assert calls == ["uv"]
    assert old.exists()


# ============================================================================ #
# Errors


@pytest.mark.usefixtures("app")
def test_missing_inno_setup_is_found_before_the_build(
    build_dist: ModuleType,
    calls: list[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(shutil, "which", lambda _name: None)
    with pytest.raises(SystemExit) as error:
        build_dist.main([])
    assert error.value.code == 2
    assert calls == []
    assert not (tmp_path / OUTPUT).exists()


def test_unknown_step_is_a_usage_error(build_dist: ModuleType) -> None:
    with pytest.raises(SystemExit) as error:
        build_dist.main(["demo"])
    assert error.value.code == 2


def test_failing_tool_stops_the_build(
    build_dist: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def fail(command: tuple[str, ...], **_kwargs: object) -> None:
        raise subprocess.CalledProcessError(3, command)

    monkeypatch.setattr(subprocess, "run", fail)
    assert build_dist.main([]) == 1
    captured = capsys.readouterr()
    assert "FAILED" in captured.err
    assert "Skip the app" not in captured.out


# ============================================================================ #
# Data files


def test_finds_files_of_packages_and_folders(
    build_dist: ModuleType, tmp_path: Path
) -> None:
    package = tmp_path / "src" / "demo"
    (package / "locale" / "de").mkdir(parents=True)
    mo_file = package / "locale" / "de" / "demo.mo"
    mo_file.touch()
    mo_file.with_suffix(".po").touch()
    table = {".": ["*.md"], "demo": ["locale/**/*.mo"]}
    target = Path("locale", "de", "demo.mo")
    assert build_dist.find_files(table) == [
        (tmp_path / "CHANGELOG.md", Path("CHANGELOG.md")),
        (mo_file, target),
    ]
    zipped = build_dist.find_files({"demo": ["locale/**/*.mo"]}, zipped=True)
    assert zipped == [(mo_file, Path("demo") / target)]


def test_finds_files_of_installed_packages(build_dist: ModuleType) -> None:
    [(source, target)] = build_dist.find_files({"pytest": ["py.typed"]})
    assert source == Path(pytest.__file__).parent / "py.typed"
    assert target == Path("py.typed")


@pytest.mark.parametrize(
    "table", [{"no_such_package": ["*"]}, {"./missing": ["*"]}, {".": ["*.x"]}]
)
def test_missing_data_files_are_an_error(
    build_dist: ModuleType, table: dict[str, list[str]]
) -> None:
    with pytest.raises(FileNotFoundError):
        build_dist.find_files(table)
