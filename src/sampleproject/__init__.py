"""Package constants; ``pyproject.toml`` is the single metadata source."""

import importlib.metadata
import sys
import tomllib
from pathlib import Path

PKGNAME = "sampleproject"
TITLE = "SampleProject"
BRAND = "HCodeXX"

if hasattr(sys, "frozen"):
    INITFILE = Path(sys.executable).resolve()
    INITDIR = INITFILE.parent
    PKGDIR = INITDIR
    PROJDIR = INITDIR
else:
    INITFILE = Path(__file__).resolve()
    INITDIR = INITFILE.parent
    PKGDIR = INITDIR.parent
    PROJDIR = PKGDIR.parent

# ============================================================================ #
# Version


def read_version(projdir: Path) -> str:
    """Return the version from ``pyproject.toml`` or the metadata.

    :param projdir: Directory that may contain ``pyproject.toml``.
    :raises LookupError: If neither source provides a version.
    """
    pyproject = projdir / "pyproject.toml"
    if pyproject.is_file(follow_symlinks=False):
        with pyproject.open("rb") as f:
            version = tomllib.load(f).get("project", {}).get("version")
        if version:
            return version
    try:
        version = importlib.metadata.version(PKGNAME)
    except importlib.metadata.PackageNotFoundError:
        version = None
    if not version:  # metadata can return `None` if ill-defined
        raise LookupError(f"No version found for {PKGNAME}.")
    return version


VERSION = read_version(PROJDIR)
BUILD = str(int(INITFILE.stat().st_mtime))

# All metadata in one map, e.g. for about dialogs.
PKG_INFO = {
    "name": PKGNAME,
    "title": TITLE,
    "version": VERSION,
    "brand": BRAND,
    "build": BUILD,
    "initfile": INITFILE,
    "initdir": INITDIR,
    "pkgdir": PKGDIR,
    "projdir": PROJDIR,
}
