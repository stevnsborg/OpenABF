"""Error raised when a unit id is registered twice."""

from __future__ import annotations

from openabf.errors.openabf_error import OpenABFError


class DuplicateUnitError(OpenABFError, ValueError):
    """Raised when an association already contains a unit with the same id."""
