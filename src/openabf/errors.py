"""Exceptions raised by OpenABF."""


class AbfError(Exception):
    """Base class for all OpenABF errors."""


class AbfFormatError(AbfError):
    """The file is not a valid ABF file, or it is truncated or corrupt."""


class UnsupportedAbfError(AbfError):
    """The file is a valid ABF file that OpenABF cannot read yet."""
