"""The physical quantity a unit measures."""

from __future__ import annotations

from enum import Enum


class UnitType(Enum):
    """Physical quantity measured by a :class:`~openabf.units.unit.Unit`.

    The enum value is a short human readable name. Reference (SI) symbols and
    parsing rules live in :mod:`openabf.units.unit_catalog`.
    """

    VOLTAGE = "voltage"
    CURRENT = "current"
    RESISTANCE = "resistance"
    CONDUCTANCE = "conductance"
    CAPACITANCE = "capacitance"
    TIME = "time"
    FREQUENCY = "frequency"
    PRESSURE = "pressure"
    DIMENSIONLESS = "dimensionless"
    UNKNOWN = "unknown"

    @property
    def is_known(self) -> bool:
        """``True`` unless this is :attr:`UNKNOWN`."""
        return self is not UnitType.UNKNOWN

    def __str__(self) -> str:
        return self.value
