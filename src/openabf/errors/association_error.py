"""Error raised for inconsistent ADC/DAC associations."""

from __future__ import annotations

from openabf.errors.openabf_error import OpenABFError


class AssociationError(OpenABFError, ValueError):
    """Raised when ADC/DAC channel associations are inconsistent."""
