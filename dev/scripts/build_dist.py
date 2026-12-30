#!/usr/bin/env -S uv run
"""Build all packages into ``dist/<name>-<version>``.

Run ``uv run dev/scripts/build_dist.py``; flags such as ``--docs`` run only
these steps, ``--no-docs`` etc. leave steps out, ``--help`` lists all flags.
Missing parts are skipped, the Windows ones also on other platforms. Stops at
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
from collections.abc import Sequence
from pathlib import Path
from typing import Any

# Settings of this project; the code below is the same in all projects.
# Script that builds the documentation, and the folder of its HTML output:
DOCS_SCRIPT = "docs/make.py"
DOCS_HTML = "docs/build/html"
# Scripts to run before freezing the app, with arguments:
WIN_APP_SCRIPTS: list[list[str]] = []
# Data files of the app: {package or folder: patterns}. Folders start with '.'.
# Beside the executable, relative to the package or folder:
FILES: dict[str, list[str]] = {".": ["CHANGELOG.md", "LICENSE.txt"]}
# In library.zip, below the package name:
ZIP_FILES: dict[str, list[str]] = {}

# ============================================================================ #
# Constants

ROOT = Path(__file__).resolve().parent.parent.parent
IS_WINNT = os.name == "nt"
INNO_SETUP_EXE = "iscc"
STEPS = {
    "docs": "zip the documentation",
    "sdist": "build the source distribution",
    "wheel": "build the wheel",
    "win-app": "build the folder of the Windows app with cx_Freeze",
    "win-zip": "zip the app built last",
    "win-installer": "build the installer from the app built last",
}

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
    if not (ROOT / DOCS_SCRIPT).exists():
        return None
    html = ROOT / DOCS_HTML
    remove(html)
    run(sys.executable, DOCS_SCRIPT)
    return html


def build_docs() -> None:
    """Zip the documentation."""
    html = make_docs()
    if html is None:
        print(f"Skip the documentation: no '{DOCS_SCRIPT}'.")
        return
    zip_folder(html, "-docs")


def build_source(kinds: Sequence[str]) -> None:
    """Build sdist, wheel or both; both means the wheel from the sdist."""
    flags = [f"--{kinds[0]}"] if len(kinds) == 1 else []
    command = ["uv", "build", "--no-create-gitignore", *flags]
    run(*command, "--out-dir", output_path())


# ============================================================================ #
# Windows app


def has_win_app() -> bool:
    """Return `True` if the app can be built here."""
    return IS_WINNT and "cxfreeze" in read_pyproject().get("tool", {})


def has_win_installer() -> bool:
    """Return `True` if the installer can be built here."""
    return has_win_app() and (ROOT / "setup.iss").exists()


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


def build_win_app() -> None:
    """Build the folder of the Windows app with its documentation."""
    if not has_win_app():
        print("Skip the Windows app: not on Windows or no [tool.cxfreeze].")
        return
    build, app = ROOT / "build", output_path() / "win-app"
    remove(build, app)
    html = make_docs()
    for script in WIN_APP_SCRIPTS:
        run(sys.executable, *script)
    freeze(build)
    if html:
        shutil.copytree(html, build / "docs")
    shutil.move(build, app)


def find_win_app() -> Path:
    """Return the folder of the app built last.

    Raise :exc:`FileNotFoundError` if the app isn't built yet.
    """
    app = output_path() / "win-app"
    if not app.is_dir():
        raise FileNotFoundError(f"No app in {app}, build it with --win-app!")
    return app


def build_win_zip() -> None:
    """Zip the app built last."""
    if not has_win_app():
        print("Skip the zip file of the Windows app: no Windows app.")
        return
    zip_folder(find_win_app(), "-win-app")


def build_win_installer() -> None:
    """Build the installer from the app built last."""
    if not has_win_installer():
        print("Skip the Windows installer: no Windows app or no 'setup.iss'.")
        return
    app = find_win_app()
    version = read_pyproject()["project"]["version"]
    run(
        INNO_SETUP_EXE,
        f"/DMyAppVersion={version}",
        f"/DMyAppSourceDir={app}",
        f"/O{output_path()}",
        "setup.iss",
    )


# ============================================================================ #
# Entry point


def main(argv: list[str] | None = None) -> int:
    """Run the chosen steps in their fixed order; return the exit code."""
    parser = argparse.ArgumentParser(
        description="Build all packages or the chosen ones; --no-... omits one."
    )
    for name, text in STEPS.items():
        parser.add_argument(
            f"--{name}",
            dest=name,
            action=argparse.BooleanOptionalAction,
            help=text,
        )
    flags = vars(parser.parse_args(argv))
    steps = [name for name in STEPS if flags[name]]
    if not steps:
        steps = [name for name in STEPS if flags[name] is None]
    if not steps:
        parser.error("nothing to build")
    if (
        "win-installer" in steps
        and has_win_installer()
        and not shutil.which(INNO_SETUP_EXE)
    ):
        parser.error(f"Inno Setup ({INNO_SETUP_EXE}) is not on $PATH")
    try:
        if len(steps) == len(STEPS):
            remove(output_path())
        output_path().mkdir(parents=True, exist_ok=True)
        if "docs" in steps:
            build_docs()
        if kinds := [name for name in ("sdist", "wheel") if name in steps]:
            build_source(kinds)
        if "win-app" in steps:
            build_win_app()
        if "win-zip" in steps:
            build_win_zip()
        if "win-installer" in steps:
            build_win_installer()
    except (OSError, subprocess.CalledProcessError) as err:
        print(f"FAILED: {err}", file=sys.stderr)
        return 1
    print(f"OK: the packages are in {output_path()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
