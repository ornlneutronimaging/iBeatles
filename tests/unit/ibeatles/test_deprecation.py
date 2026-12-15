"""Deprecation notice emitted at application start."""

import importlib
import sys
import types
import warnings

import pytest

NOTICE = (
    "iBeatles is deprecated and no longer maintained. "
    "Use iBEAMS at VENUS for Bragg edge analysis; iBeatles 2.0 is in development."
)


@pytest.fixture
def entry(monkeypatch):
    # The GUI module needs a display at import, so a stub stands in for it.
    gui = types.ModuleType("ibeatles.ibeatles")
    gui.main = lambda *args, **kwargs: None
    monkeypatch.setitem(sys.modules, "ibeatles.ibeatles", gui)
    monkeypatch.delitem(sys.modules, "ibeatles.__main__", raising=False)
    module = importlib.import_module("ibeatles.__main__")
    monkeypatch.setattr(module, "cli_main", lambda *args, **kwargs: None)
    yield module
    sys.modules.pop("ibeatles.__main__", None)


@pytest.mark.parametrize("argv", [["ibeatles"], ["ibeatles", "--no-gui", "config.json"]])
def test_start_emits_notice_once(monkeypatch, entry, argv):
    monkeypatch.setattr("sys.argv", argv)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("ignore")
        entry.main()

    notices = [w for w in caught if issubclass(w.category, FutureWarning)]
    assert len(notices) == 1
    assert str(notices[0].message) == NOTICE
