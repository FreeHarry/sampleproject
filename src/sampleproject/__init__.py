# ============================================================================ #
# Author and Copyright © 2018-2024 Harald Hanöfner
# MIT License
# ============================================================================ #

"""
Initialize this package/project.
"""

import sys
from pathlib import Path

from sampleproject.__metadata__ import *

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

try:
    BUILD = str(int(INITFILE.stat().st_mtime))
except (OSError, ValueError):
    BUILD = ""

# Combine metadata in one single map and provide it project wide.
PKG_INFO.update(
    build=BUILD,
    initfile=INITFILE,
    initdir=INITDIR,
    pkgdir=PKGDIR,
    projdir=PROJDIR,
)
