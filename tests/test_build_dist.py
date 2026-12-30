"""The build script runs its steps in order; all tools are faked."""

import importlib.util
import shutil
import subprocess
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "dev/scripts/build_dist.py"
PYPROJECT = '[project]\nname = "demo"\nversion = "1.0"\n'
OUTPUT = Path("dist", "demo-1.0")

# ============================================================================ #
# Fixtures and helpers


def load_script() -> ModuleType:
    """Return a fresh copy of the script as module."""
    spec = importlib.util.spec_from_file_location("build_dist_script", SCRIPT)
    assert spec
    assert spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def build_dist(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    """Return the script, set up for a fictional project."""
    module = load_script()
    monkeypatch.setattr(module, "ROOT", tmp_path)
    monkeypatch.setattr(module, "IS_WINNT", False)
    monkeypatch.setattr(module, "DOCS_SCRIPT", "docs/make.py")
    monkeypatch.setattr(module, "DOCS_HTML", "docs/build/html")
    monkeypatch.setattr(module, "WIN_APP_SCRIPTS", [["dev/fetch.py", "all"]])
    monkeypatch.setattr(module, "FILES", {".": ["*.md"]})
    monkeypatch.setattr(module, "ZIP_FILES", {})
    (tmp_path / "pyproject.toml").write_text(PYPROJECT, encoding="utf-8")
    (tmp_path / "CHANGELOG.md").touch()
    return module


@pytest.fixture
def calls(
    build_dist: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> list[str]:
    """Fake all tools; return the calls of those that ran."""
    names: list[str] = []

    def run(command: tuple[str | Path, ...], **_kwargs: object) -> None:
        program, *args = map(str, command)
        if args[0].endswith(".py"):
            program, *args = args
        if program == "docs/make.py":
            html = tmp_path / "docs" / "build" / "html"
            html.mkdir(parents=True)
            (html / "index.html").touch()
        elif program == "uv":
            assert args[-1] == str(tmp_path / OUTPUT)
            args = args[2:-2]
        elif program == "iscc":
            assert args == [
                "/DMyAppVersion=1.0",
                f"/DMyAppSourceDir={tmp_path / OUTPUT / 'win-app'}",
                f"/O{tmp_path / OUTPUT}",
                "setup.iss",
            ]
            args = []
        names.append(" ".join([program, *args]))

    def freeze(options: dict[str, dict[str, Any]], **_kwargs: object) -> None:
        names.append("freeze")
        assert Path.cwd() == tmp_path
        [(source, target)] = options["build_exe"]["include_files"]
        assert (source.name, target) == ("CHANGELOG.md", Path("CHANGELOG.md"))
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
    assert calls == [
        "docs/make.py",
        "uv",
        "dev/fetch.py all",
        "freeze",
        "iscc",
    ]
    assert {path.name for path in (tmp_path / OUTPUT).iterdir()} == {
        "demo-1.0-docs.zip",
        "demo-1.0-win-app.zip",
        "win-app",
    }
    assert (tmp_path / OUTPUT / "win-app" / "docs" / "index.html").exists()
    assert not (tmp_path / "build").exists()


def test_skips_missing_parts(build_dist: ModuleType, calls: list[str]) -> None:
    assert build_dist.main([]) == 0
    assert calls == ["uv"]


@pytest.mark.usefixtures("app")
def test_skips_app_and_installer_outside_windows(
    build_dist: ModuleType, calls: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(build_dist, "IS_WINNT", False)
    monkeypatch.setattr(shutil, "which", lambda _name: None)
    flags = ["--win-app", "--win-zip", "--win-installer"]
    assert build_dist.main(flags) == 0
    assert calls == []


@pytest.mark.usefixtures("app")
@pytest.mark.parametrize(
    ("flags", "expected"),
    [
        (["--docs"], ["docs/make.py"]),
        (["--sdist"], ["uv --sdist"]),
        (["--wheel"], ["uv --wheel"]),
        (["--wheel", "--sdist"], ["uv"]),
        (["--win-app"], ["docs/make.py", "dev/fetch.py all", "freeze"]),
        (["--win-zip"], []),
        (["--win-installer"], ["iscc"]),
        (["--win-installer", "--no-docs"], ["iscc"]),
    ],
)
def test_flags_run_single_steps(
    build_dist: ModuleType,
    calls: list[str],
    tmp_path: Path,
    flags: list[str],
    expected: list[str],
) -> None:
    old = tmp_path / OUTPUT / "old.txt"
    (tmp_path / OUTPUT / "win-app").mkdir(parents=True)
    old.touch()
    assert build_dist.main(flags) == 0
    assert calls == expected
    assert old.exists()


@pytest.mark.usefixtures("app")
@pytest.mark.parametrize(
    ("flags", "expected"),
    [
        (["--win-app"], {"win-app"}),
        (["--win-app", "--win-zip"], {"win-app", "demo-1.0-win-app.zip"}),
    ],
)
@pytest.mark.usefixtures("calls")
def test_app_is_only_zipped_on_request(
    build_dist: ModuleType,
    tmp_path: Path,
    flags: list[str],
    expected: set[str],
) -> None:
    assert build_dist.main(flags) == 0
    assert {path.name for path in (tmp_path / OUTPUT).iterdir()} == expected


@pytest.mark.usefixtures("app")
def test_negated_flags_leave_steps_out(
    build_dist: ModuleType,
    calls: list[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Inno Setup isn't needed without the installer
    monkeypatch.setattr(shutil, "which", lambda _name: None)
    old = tmp_path / OUTPUT / "old.txt"
    old.parent.mkdir(parents=True)
    old.touch()
    flags = ["--no-docs", "--no-wheel", "--no-win-installer"]
    assert build_dist.main(flags) == 0
    # The app gets its documentation in any case
    assert calls == ["uv --sdist", "docs/make.py", "dev/fetch.py all", "freeze"]
    assert {path.name for path in (tmp_path / OUTPUT).iterdir()} == {
        "demo-1.0-win-app.zip",
        "old.txt",
        "win-app",
    }


def test_removes_old_docs_before_the_build(
    build_dist: ModuleType, calls: list[str], tmp_path: Path
) -> None:
    old = tmp_path / "docs" / "build" / "html" / "old.html"
    old.parent.mkdir(parents=True)
    old.touch()
    (tmp_path / "docs" / "make.py").touch()
    assert build_dist.main(["--docs"]) == 0
    assert calls == ["docs/make.py"]
    assert not old.exists()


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


def test_leaving_out_all_steps_is_a_usage_error(
    build_dist: ModuleType,
) -> None:
    with pytest.raises(SystemExit) as error:
        build_dist.main([f"--no-{name}" for name in build_dist.STEPS])
    assert error.value.code == 2


@pytest.mark.usefixtures("app")
@pytest.mark.parametrize("flag", ["--win-zip", "--win-installer"])
def test_zip_and_installer_need_the_app(
    build_dist: ModuleType,
    calls: list[str],
    capsys: pytest.CaptureFixture[str],
    flag: str,
) -> None:
    assert build_dist.main([flag]) == 1
    assert calls == []
    assert "--win-app" in capsys.readouterr().err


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
