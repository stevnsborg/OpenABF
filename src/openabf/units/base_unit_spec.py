"""Specification of one base unit in the unit catalog."""

from __future__ import annotations

from typing import NamedTuple

from openabf.units.unit_type import UnitType


class BaseUnitSpec(NamedTuple):
    """A catalogued base unit.

    Attributes:
        symbol: Canonical symbol, e.g. ``"V"``.
        unit_type: Quantity the unit measures.
        factor: Multiplier converting a value in this unit to the reference
            unit of its type (``1.0`` for the reference unit itself).
        prefixable: Whether SI prefixes (``m``, ``µ``, ...) may be applied.
    """

    symbol: str
    unit_type: UnitType
    factor: float = 1.0
    prefixable: bool = True
