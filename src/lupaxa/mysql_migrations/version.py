"""Package version metadata."""

from __future__ import annotations

__version__ = "0.1.0-rc1"


def get_version() -> str:
    """Return the installed package version."""
    return __version__
