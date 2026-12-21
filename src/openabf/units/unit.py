"""A unit of measurement."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import TypeVar

from openabf.units import unit_conversion
from openabf.units.unit_catalog import reference_symbol
from openabf.units.unit_parsing import parse_unit
from openabf.units.unit_type import UnitType

T = TypeVar("T")


@dataclass(frozen=True)
class Unit:
    """A (possibly SI-prefixed) unit such as ``mV`` or ``pA``.

    Prefer the :meth:`from_symbol` constructor over calling the class
    directly; it fills in all fields from the unit catalogue.

    Attributes:
        symbol: Full symbol, e.g. ``"mV"``.
        unit_type: Physical quantity measured.
        base_symbol: Symbol without prefix, e.g. ``"V"``.
        prefix: SI prefix, e.g. ``"m"`` (empty if none).
        scale: Multiplier converting a value in this unit to the reference
            unit of its type (``mV`` -> ``1e-3``).
    """

    symbol: str
    unit_type: UnitType
    base_symbol: str = ""
    prefix: str = ""
    scale: float = 1.0

    def __post_init__(self) -> None:
        if not isinstance(self.symbol, str) or not self.symbol:
            raise ValueError("unit symbol must be a non-empty string")
        if not (math.isfinite(self.scale) and self.scale > 0):
            raise ValueError(f"unit scale must be positive and finite: {self.scale}")
        if not self.base_symbol:
            object.__setattr__(self, "base_symbol", self.symbol[len(self.prefix) :])

    # -- constructors -----------------------------------------------------

    @classmethod
    def from_symbol(cls, symbol: str) -> Unit:
        """Parse ``symbol`` (e.g. ``"mV"``, ``"uA"``, ``"ohm"``) into a unit.

        Unrecognised symbols yield a unit of type ``UNKNOWN``.
        """
        text, unit_type, base, prefix, scale = parse_unit(symbol)
        return cls(text, unit_type, base, prefix, scale)

    @classmethod
    def reference(cls, unit_type: UnitType) -> Unit:
        """Return the unprefixed reference unit of ``unit_type`` (e.g. ``V``).

        Raises:
            KeyError: If ``unit_type`` has no reference unit.
        """
        return cls.from_symbol(reference_symbol(unit_type))

    # -- queries ----------------------------------------------------------

    @property
    def is_known(self) -> bool:
        """``True`` if the unit was found in the catalogue."""
        return self.unit_type.is_known

    def is_compatible_with(self, other: Unit) -> bool:
        """Whether values can be converted between this unit and ``other``."""
        return unit_conversion.are_compatible(self, other)

    # -- conversion -------------------------------------------------------

    def factor_to(self, target: Unit) -> float:
        """Multiplier converting values in this unit into ``target``."""
        return unit_conversion.conversion_factor(self, target)

    def convert(self, value: T, target: Unit) -> T:
        """Convert a scalar or array from this unit to ``target``."""
        return unit_conversion.convert_value(value, self, target)

    def to_reference(self, value: T) -> T:
        """Convert ``value`` to the reference unit of this unit's type."""
        return value * self.scale  # type: ignore[operator]

    def from_reference(self, value: T) -> T:
        """Convert ``value`` from the reference unit into this unit."""
        return value / self.scale  # type: ignore[operator]

    def __str__(self) -> str:
        return self.symbol
