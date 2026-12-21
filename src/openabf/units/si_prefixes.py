"""SI prefix table and helpers."""

from __future__ import annotations

#: Supported SI prefixes mapped to their decimal exponent. ``""`` means none.
SI_PREFIX_EXPONENTS: dict[str, int] = {
    "": 0,
    "p": -12,
    "n": -9,
    "µ": -6,
    "m": -3,
    "k": 3,
    "M": 6,
    "G": 9,
    "T": 12,
}


def is_prefix(prefix: str) -> bool:
    """Return ``True`` if ``prefix`` is a supported SI prefix (or empty)."""
    return prefix in SI_PREFIX_EXPONENTS


def prefix_exponent(prefix: str) -> int:
    """Return the decimal exponent of ``prefix``.

    Raises:
        KeyError: If the prefix is not supported.
    """
    return SI_PREFIX_EXPONENTS[prefix]


def prefix_scale(prefix: str) -> float:
    """Return the multiplicative scale of ``prefix`` (``"m"`` -> ``1e-3``)."""
    return 10.0 ** prefix_exponent(prefix)


def prefix_for_exponent(exponent: int) -> str:
    """Return the prefix whose exponent is ``exponent``.

    Raises:
        KeyError: If no supported prefix has that exponent.
    """
    for prefix, exp in SI_PREFIX_EXPONENTS.items():
        if exp == exponent:
            return prefix
    raise KeyError(exponent)
