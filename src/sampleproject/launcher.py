"""Launch this project: parse arguments, run, map errors to exit codes."""

import argparse
import logging
import sys

from sampleproject import INITDIR, PKGNAME, TITLE, VERSION

logger = logging.getLogger(__name__)

EXIT_OK = 0
EXIT_ERROR = 1

# ============================================================================ #
# Entry point


def launch(argv: list[str] | None = None) -> int:
    """Run the application and return its exit code.

    Unexpected errors are logged with traceback and end with `EXIT_ERROR`.

    :param argv: Command line arguments; `None` means ``sys.argv[1:]``.
    """
    args = parse_args(argv)
    init_logging(args.verbose)
    try:
        run(args)
    except KeyboardInterrupt:
        logger.warning("Interrupted by user.")
        return EXIT_ERROR
    except Exception:
        logger.exception("Unexpected error.")
        return EXIT_ERROR
    return EXIT_OK


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse the command line arguments."""
    parser = argparse.ArgumentParser(prog=PKGNAME, description=TITLE)
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {VERSION}"
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true", help="log debug messages"
    )
    return parser.parse_args(argv)


def init_logging(verbose: bool = False) -> None:
    """Log to stderr, or to a logfile if there is none.

    Frozen builds have no console, so the logfile is the fallback.
    """
    if sys.stderr:
        handler = logging.StreamHandler()
    else:
        logfile = INITDIR / f"{PKGNAME}.log"
        handler = logging.FileHandler(logfile, encoding="utf-8")
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[handler],
        force=True,
    )


def run(args: argparse.Namespace) -> None:
    """Do the actual work. Replace this with the application logic."""
    logger.debug("Arguments: %s", args)
