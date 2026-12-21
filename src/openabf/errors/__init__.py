"""Exception hierarchy used throughout OpenABF (one class per module)."""

from openabf.errors.duplicate_unit_error import DuplicateUnitError
from openabf.errors.invalid_unit_error import InvalidUnitError
from openabf.errors.ois_lookup_error import OISLookupError
from openabf.errors.openabf_error import OpenABFError

__all__ = [
    "DuplicateUnitError",
    "InvalidUnitError",
    "OISLookupError",
    "OpenABFError",
]
