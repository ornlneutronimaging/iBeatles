"""Deprecation notice emitted at application start."""

import warnings

import pytest

import ibeatles.__main__ as entry

NOTICE = (
    "iBeatles is deprecated and no longer maintained. "
    "Use iBEAMS at VENUS for Bragg edge analysis; iBeatles 2.0 is in development."
)


@pytest.mark.parametrize("argv", [["ibeatles"], ["ibeatles", "--no-gui", "config.json"]])
def test_start_emits_notice_once(monkeypatch, argv):
    monkeypatch.setattr(entry, "gui_main", lambda *args, **kwargs: None)
    monkeypatch.setattr(entry, "cli_main", lambda *args, **kwargs: None)
    monkeypatch.setattr("sys.argv", argv)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("ignore")
        entry.main()

    notices = [w for w in caught if issubclass(w.category, FutureWarning)]
    assert len(notices) == 1
    assert str(notices[0].message) == NOTICE
