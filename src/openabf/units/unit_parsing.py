"""Parsing a unit string into prefix, base unit, type and scale."""

from __future__ import annotations

from openabf.units.si_prefixes import SI_PREFIX_EXPONENTS, prefix_scale
from openabf.units.unit_catalog import get_base_unit
from openabf.units.unit_normalization import normalize_symbol
from openabf.units.unit_type import UnitType

#: ``(symbol, unit_type, base_symbol, prefix, scale)`` describing a unit.
ParsedUnit = tuple[str, UnitType, str, str, float]


def parse_unit(symbol: str) -> ParsedUnit:
    """Parse ``symbol`` into its components.

    An exact catalogue match is tried first (so ``"min"`` is minutes, not
    milli-"in"), then ``<prefix><base>``. Anything else becomes an
    ``UNKNOWN`` unit that keeps its symbol and has scale ``1.0``.

    Returns:
        ``(symbol, unit_type, base_symbol, prefix, scale)`` where ``scale``
        converts a value to the reference unit of ``unit_type``.

    Raises:
        ValueError: If ``symbol`` is empty after normalisation.
    """
    text = normalize_symbol(symbol)
    if not text:
        raise ValueError("unit symbol must not be empty")

    spec = get_base_unit(text)
    if spec is not None:
        return text, spec.unit_type, spec.symbol, "", spec.factor

    if len(text) > 1 and text[0] in SI_PREFIX_EXPONENTS:
        spec = get_base_unit(text[1:])
        if spec is not None and spec.prefixable:
            prefix = text[0]
            return (
                text,
                spec.unit_type,
                spec.symbol,
                prefix,
                prefix_scale(prefix) * spec.factor,
            )

    return text, UnitType.UNKNOWN, text, "", 1.0


def infer_unit_type(symbol: str) -> UnitType:
    """Return the :class:`UnitType` implied by ``symbol``."""
    return parse_unit(symbol)[1]
