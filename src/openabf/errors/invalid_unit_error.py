"""Error raised for malformed housing units."""

from __future__ import annotations

from openabf.errors.openabf_error import OpenABFError


class InvalidUnitError(OpenABFError, ValueError):
    """Raised when a unit's id, type, tenure or area is invalid or not found."""
