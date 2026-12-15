"""Deprecation notice shown at application start."""

import warnings

DEPRECATION_MESSAGE = (
    "iBeatles is deprecated and no longer maintained. "
    "Use iBEAMS at VENUS for Bragg edge analysis; iBeatles 2.0 is in development."
)


def warn_deprecated() -> None:
    """Emit the deprecation notice as a FutureWarning."""
    with warnings.catch_warnings():
        # GUI modules install a blanket "ignore" filter at import.
        warnings.simplefilter("always", FutureWarning)
        warnings.warn(DEPRECATION_MESSAGE, FutureWarning, stacklevel=2)
