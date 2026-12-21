"""Exception hierarchy used throughout OpenABF (one class per module)."""

from openabf.errors.association_error import AssociationError
from openabf.errors.incompatible_units_error import IncompatibleUnitsError
from openabf.errors.invalid_channel_error import InvalidChannelError
from openabf.errors.invalid_sweep_error import InvalidSweepError
from openabf.errors.openabf_error import OpenABFError

__all__ = [
    "AssociationError",
    "IncompatibleUnitsError",
    "InvalidChannelError",
    "InvalidSweepError",
    "OpenABFError",
]
