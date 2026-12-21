"""Error raised when an OIS lookup fails."""

from __future__ import annotations

from openabf.errors.openabf_error import OpenABFError


class OISLookupError(OpenABFError, LookupError):
    """Raised when a BFE number is malformed or not found in OIS."""
