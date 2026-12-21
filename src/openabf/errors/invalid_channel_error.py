"""Error raised for malformed channel definitions."""

from __future__ import annotations

from openabf.errors.openabf_error import OpenABFError


class InvalidChannelError(OpenABFError, ValueError):
    """Raised when a channel number, name or lookup is invalid."""
