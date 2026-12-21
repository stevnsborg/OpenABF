"""Error raised for malformed sweeps."""

from __future__ import annotations

from openabf.errors.openabf_error import OpenABFError


class InvalidSweepError(OpenABFError, ValueError):
    """Raised when sweep data, timing or lookups are invalid."""
