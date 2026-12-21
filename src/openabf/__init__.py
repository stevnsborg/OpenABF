"""OpenABF: read and write Axon Binary Format (ABF) electrophysiology files.

OpenABF is an open-source library that implements a subset of the
functionality of `pyABF <https://github.com/swharden/pyABF>`_.

>>> from openabf import ABF, write_abf
"""

from .abf import ABF
from .errors import AbfError, AbfFormatError, UnsupportedAbfError
from .writer import write_abf

__version__ = "0.1.0.dev0"

__all__ = [
    "ABF",
    "write_abf",
    "AbfError",
    "AbfFormatError",
    "UnsupportedAbfError",
    "__version__",
]
