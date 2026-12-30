#!/usr/bin/env -S uv run
"""Build all packages into ``dist/<name>-<version>``.

Run ``uv run dev/build_dist.py [docs|source|app ...]``; without a step, all of
them run. The app is only built on Windows; missing parts are skipped. Stops at
the first error. Exit code 0 = no error. Options of the tools are in
``pyproject.toml``.
"""

import argparse
import contextlib
import functools
import importlib
import importlib.util
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
IS_WINNT = os.name == "nt"
INNO_SETUP_EXE = "iscc"

# Data files of the app: {package or folder: patterns}. Folders start with '.'.
# Beside the executable, relative to the package or folder:
FILES = {".": ["CHANGELOG.md", "LICENSE.txt"]}
# In library.zip, below the package name:
ZIP_FILES: dict[str, list[str]] = {}

# ============================================================================ #
# Helpers


@functools.cache
def read_pyproject() -> dict[str, Any]:
    """Return the content of ``pyproject.toml``."""
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    return tomllib.loads(text)


def output_path(suffix: str = "") -> Path:
    """Return the output folder or, with ``suffix``, a package in it."""
    project = read_pyproject()["project"]
    name = f"{project['name']}-{project['version']}"
    folder = ROOT / "dist" / name
    return folder / f"{name}{suffix}" if suffix else folder


def run(*command: str | Path) -> None:
    """Run the command in the project; a failure raises an error."""
    print(f"$ {' '.join(map(str, command))}", flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def remove(*folders: Path) -> None:
    """Remove the folders, if they exist."""
    for folder in folders:
        if folder.exists():
            shutil.rmtree(folder)


def zip_folder(folder: Path, suffix: str) -> None:
    """Zip the content of ``folder`` into the output folder."""
    shutil.make_archive(str(output_path(suffix)), "zip", folder)


def find_files(
    table: dict[str, list[str]], *, zipped: bool = False
) -> list[tuple[Path, Path]]:
    """Return the data files as (source, destination).

    Raise :exc:`FileNotFoundError` if a package, a folder or files are missing.
    """
    found = []
    for name, patterns in table.items():
        folder = ROOT / name if name.startswith(".") else ROOT / "src" / name
        if not folder.is_dir():
            spec = (
                importlib.util.find_spec(name) if name.isidentifier() else None
            )
            if spec is None or not spec.submodule_search_locations:
                raise FileNotFoundError(f"No package or folder '{name}'!")
            folder = Path(spec.submodule_search_locations[0])
        for pattern in patterns:
            files = [path for path in folder.glob(pattern) if path.is_file()]
            if not files:
                raise FileNotFoundError(f"No files '{pattern}' in '{name}'!")
            for path in sorted(files):
                target = path.relative_to(folder)
                found.append((path, Path(name, target) if zipped else target))
    return found


# ============================================================================ #
# Documentation, sdist and wheel


@functools.cache
def make_docs() -> Path | None:
    """Build the documentation once; return its folder, `None` without docs."""
    script = ROOT / "docs" / "make.py"
    if not script.exists():
        return None
    run(sys.executable, script, "clean")
    run(sys.executable, script)
    return ROOT / "docs" / "build" / "html"


def build_docs() -> None:
    """Zip the documentation."""
    html = make_docs()
    if html is None:
        print("Skip the documentation: no 'docs/make.py'.")
        return
    zip_folder(html, "-docs")


def build_source() -> None:
    """Build sdist and wheel."""
    run("uv", "build", "--no-create-gitignore", "--out-dir", output_path())


# ============================================================================ #
# Windows app


def has_app() -> bool:
    """Return `True` if the app can be built here."""
    return IS_WINNT and "cxfreeze" in read_pyproject().get("tool", {})


def has_installer() -> bool:
    """Return `True` if the app gets an installer."""
    return has_app() and (ROOT / "setup.iss").exists()


def freeze(target: Path) -> None:
    """Freeze the app into ``target``; ``[tool.cxfreeze]`` has the options."""
    # Imported dynamically, as it is only installed on Windows
    cx_freeze = importlib.import_module("cx_Freeze")
    options = {
        "build_exe": str(target),
        "path": ["src", *sys.path],
        "include_files": find_files(FILES),
        "zip_includes": find_files(ZIP_FILES, zipped=True),
    }
    with contextlib.chdir(ROOT):
        cx_freeze.setup(script_args=["build"], options={"build_exe": options})


def build_app() -> None:
    """Build the Windows app, its zip file and the installer."""
    if not has_app():
        print("Skip the app: not on Windows or no [tool.cxfreeze].")
        return
    # Both folders are fixed in 'setup.iss'
    app, installer = ROOT / "build", ROOT / "build-setup-x64"
    remove(app, installer)
    html = make_docs()
    freeze(app)
    if html:
        shutil.copytree(html, app / "docs")
    if has_installer():
        version = read_pyproject()["project"]["version"]
        run(INNO_SETUP_EXE, f"/DMyAppVersion={version}", "setup.iss")
        for path in installer.iterdir():
            path.replace(output_path() / path.name)
        remove(installer)
    target = output_path() / "winnt"
    remove(target)
    shutil.move(app, target)
    zip_folder(target, "-winnt")


# ============================================================================ #
# Entry point

STEPS = {"docs": build_docs, "source": build_source, "app": build_app}


def main(argv: list[str] | None = None) -> int:
    """Run the steps in their fixed order; return the exit code."""
    parser = argparse.ArgumentParser(description="Build all packages.")
    parser.add_argument(
        "steps", nargs="*", metavar="STEP", help=", ".join(STEPS)
    )
    chosen = parser.parse_args(argv).steps
    if unknown := set(chosen) - set(STEPS):
        parser.error(f"unknown step: {', '.join(sorted(unknown))}")
    builds_app = not chosen or "app" in chosen
    if builds_app and has_installer() and not shutil.which(INNO_SETUP_EXE):
        parser.error(f"Inno Setup ({INNO_SETUP_EXE}) is not on $PATH")
    try:
        if not chosen:
            remove(output_path())
        output_path().mkdir(parents=True, exist_ok=True)
        for name, step in STEPS.items():
            if not chosen or name in chosen:
                step()
    except (OSError, subprocess.CalledProcessError) as err:
        print(f"FAILED: {err}", file=sys.stderr)
        return 1
    print(f"OK: the packages are in {output_path()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
