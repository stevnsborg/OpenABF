"""OpenABF: read Axon Binary Format (ABF) electrophysiology files.

OpenABF is an open-source library that implements a subset of the
functionality of `pyABF <https://github.com/swharden/pyABF>`_.
"""

from openabf.abf import ABF
from openabf.associations import AssociationTable, ChannelAssociation
from openabf.channels import ADCChannel, Channel, DACChannel
from openabf.sweeps import Sweep
from openabf.units import Unit, UnitType

__version__ = "0.1.0.dev0"

__all__ = [
    "ABF",
    "ADCChannel",
    "AssociationTable",
    "Channel",
    "ChannelAssociation",
    "DACChannel",
    "Sweep",
    "Unit",
    "UnitType",
    "__version__",
]
