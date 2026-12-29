"""Run the launcher when the package is started directly.

..  code-block:: shell

    $ uv run sampleproject
    $ uv run -m sampleproject
"""

import sys

from sampleproject.launcher import launch

if __name__ == "__main__":
    sys.exit(launch())
