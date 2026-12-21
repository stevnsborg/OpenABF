"""Catalog of known base units and per-type reference units."""

from __future__ import annotations

from openabf.units.base_unit_spec import BaseUnitSpec
from openabf.units.unit_type import UnitType

_SPECS: tuple[BaseUnitSpec, ...] = (
    BaseUnitSpec("V", UnitType.VOLTAGE),
    BaseUnitSpec("A", UnitType.CURRENT),
    BaseUnitSpec("Ω", UnitType.RESISTANCE),
    BaseUnitSpec("S", UnitType.CONDUCTANCE),
    BaseUnitSpec("F", UnitType.CAPACITANCE),
    BaseUnitSpec("s", UnitType.TIME),
    BaseUnitSpec("min", UnitType.TIME, 60.0, prefixable=False),
    BaseUnitSpec("Hz", UnitType.FREQUENCY),
    BaseUnitSpec("Pa", UnitType.PRESSURE),
    BaseUnitSpec("mmHg", UnitType.PRESSURE, 133.322387415, prefixable=False),
    BaseUnitSpec("%", UnitType.DIMENSIONLESS, 1.0, prefixable=False),
)

#: Base units keyed by canonical symbol.
BASE_UNITS: dict[str, BaseUnitSpec] = {spec.symbol: spec for spec in _SPECS}

#: Reference (factor ``1.0``, unprefixed) symbol of each known unit type.
REFERENCE_SYMBOLS: dict[UnitType, str] = {
    spec.unit_type: spec.symbol for spec in _SPECS if spec.factor == 1.0
}


def get_base_unit(symbol: str) -> BaseUnitSpec | None:
    """Return the catalogued base unit for ``symbol`` or ``None``."""
    return BASE_UNITS.get(symbol)


def reference_symbol(unit_type: UnitType) -> str:
    """Return the reference symbol of ``unit_type``.

    Raises:
        KeyError: If the type has no reference unit (e.g. ``UNKNOWN``).
    """
    return REFERENCE_SYMBOLS[unit_type]


def known_symbols() -> list[str]:
    """Return all catalogued base-unit symbols, sorted."""
    return sorted(BASE_UNITS)
