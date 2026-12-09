"""Run the launcher when the package is started directly.

..  code-block:: shell

    $ python -m sampleproject
    $ python ./src/sampleproject
"""

import sys
from pathlib import Path

# Make `python ./src/sampleproject` work like `python -m sampleproject`.
if not hasattr(sys, "frozen"):
    pkg_base_dir = str(Path(__file__).resolve().parent.parent)
    if pkg_base_dir not in sys.path:
        sys.path.insert(0, pkg_base_dir)

# Import only after `sys.path` is set.
from sampleproject.launcher import launch

if __name__ == "__main__":
    sys.exit(launch())
