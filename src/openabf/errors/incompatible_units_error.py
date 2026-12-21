"""Error raised when units of different physical types are combined."""

from __future__ import annotations

from openabf.errors.openabf_error import OpenABFError


class IncompatibleUnitsError(OpenABFError, ValueError):
    """Raised when converting between units that measure different quantities."""
