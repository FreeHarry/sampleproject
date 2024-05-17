# ============================================================================ #
# Author and Copyright © 2018-2024 Harald Hanöfner
# MIT License
# ============================================================================ #

"""
Starts the launcher when the package is running directly (as main program).

You can do this by ...

..  code-block:: shell

    # Ensure you stay at the correct working directory.

    $ python ./pkgdir/src/pkgname
    $ python ./pkgname/__main__.py
    $ python ./pkgname
    $ python -m pkgname
"""

import os
import sys

import ablib.logkit

# Add the base directory of the package to `sys.path` so we can import it
# more tolerant.
if not hasattr(sys, "frozen"):
    pkg_base_dir = os.path.dirname(os.path.dirname(__file__))
    if pkg_base_dir not in sys.path:
        sys.path.insert(0, pkg_base_dir)

# In the case sys.stderr is not existing we will redirect all to a logfile at
# the earliest point of this application run.
if not sys.stderr:
    ablib.logkit.init_sys_stderr_redirecting()

# We must have the following import exactly at this point.
from sampleproject.launcher import launch  # isort: skip # noqa: E402

if __name__ == "__main__":
    launch()
