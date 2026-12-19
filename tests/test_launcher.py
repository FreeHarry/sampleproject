"""Command line behaviour and exit codes of the launcher."""

import argparse
import subprocess
import sys
from pathlib import Path
from typing import Never

import pytest
from hypothesis import given
from hypothesis import strategies as st

from sampleproject import VERSION, launcher


def test_run_returns_ok() -> None:
    assert launcher.launch([]) == launcher.EXIT_OK


def test_unexpected_error_returns_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(_args: argparse.Namespace) -> Never:
        raise RuntimeError("boom")

    monkeypatch.setattr(launcher, "run", fail)
    assert launcher.launch([]) == launcher.EXIT_ERROR


def test_interrupt_returns_error(monkeypatch: pytest.MonkeyPatch) -> None:
    def interrupt(_args: argparse.Namespace) -> Never:
        raise KeyboardInterrupt

    monkeypatch.setattr(launcher, "run", interrupt)
    assert launcher.launch([]) == launcher.EXIT_ERROR


def test_logs_to_file_without_stderr(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(launcher, "INITDIR", tmp_path)
    monkeypatch.setattr(sys, "stderr", None)
    launcher.init_logging()
    launcher.logger.info("hello")
    log = tmp_path / "sampleproject.log"
    assert "hello" in log.read_text(encoding="utf-8")


def test_unknown_option_exits_with_usage_error() -> None:
    with pytest.raises(SystemExit) as exc:
        launcher.parse_args(["--no-such-option"])
    assert exc.value.code == 2


@given(st.lists(st.text(alphabet="abc-", min_size=1), max_size=3))
def test_parse_args_never_crashes(argv: list[str]) -> None:
    try:
        launcher.parse_args(argv)
        code = 0
    except SystemExit as exc:
        code = exc.code
    assert code in (0, 2)


def test_smoke_version() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "sampleproject", "--version"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert VERSION in result.stdout
