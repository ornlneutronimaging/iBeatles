"""Deprecation notice and dispatch at application start."""

import os
import subprocess
import sys
import types
import warnings
from pathlib import Path

import pytest

import ibeatles
import ibeatles.__main__ as entry

NOTICE = (
    "iBeatles is deprecated and no longer maintained. "
    "Use iBEAMS at VENUS for Bragg edge analysis; iBeatles 2.0 is in development."
)

HEADLESS_START = """
import runpy
import sys

from matplotlib import _c_internal_utils

_c_internal_utils.display_is_valid = lambda: False
sys.argv = ["ibeatles", "--no-gui"]
runpy.run_module("ibeatles", run_name="__main__")
"""


@pytest.fixture
def calls(monkeypatch):
    recorded = []
    # GUI modules need a display at import, so a stub stands in for them.
    gui = types.ModuleType("ibeatles.ibeatles")
    gui.main = lambda *args: recorded.append(("gui", args))
    monkeypatch.setitem(sys.modules, "ibeatles.ibeatles", gui)
    monkeypatch.setattr(ibeatles, "ibeatles", gui, raising=False)
    monkeypatch.setattr(entry, "cli_main", lambda *args: recorded.append(("cli", args)))
    return recorded


def start(monkeypatch, argv):
    monkeypatch.setattr(sys, "argv", argv)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("ignore")
        entry.main()
    return [str(w.message) for w in caught if issubclass(w.category, FutureWarning)]


def test_gui_start_warns_once_and_runs_gui(monkeypatch, calls):
    argv = ["ibeatles"]

    assert start(monkeypatch, argv) == [NOTICE]
    assert calls == [("gui", (argv,))]


def test_cli_start_warns_once_and_runs_cli(monkeypatch, calls):
    argv = ["ibeatles", "--no-gui", "config.json", "--log", "run.log"]

    assert start(monkeypatch, argv) == [NOTICE]
    assert calls == [("cli", ("config.json", Path("run.log")))]


def test_cli_starts_without_display():
    env = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY")}

    result = subprocess.run(
        [sys.executable, "-c", HEADLESS_START],
        capture_output=True,
        text=True,
        env=env,
        timeout=300,
    )

    assert result.returncode == 1
    assert result.stderr.count(NOTICE) == 1
    assert "Error: Configuration file is required for CLI mode." in result.stdout
