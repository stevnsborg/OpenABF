"""What kind of unit a housing unit is."""

from __future__ import annotations

from enum import Enum


class UnitType(Enum):
    """Kind of housing unit in the association."""

    ANDEL = "andel"
    ERHVERV = "erhverv"

    @property
    def is_residential(self) -> bool:
        """``True`` for andel (co-operative housing) units."""
        return self is UnitType.ANDEL

    @property
    def is_commercial(self) -> bool:
        """``True`` for erhverv (commercial) units."""
        return self is UnitType.ERHVERV

    def __str__(self) -> str:
        return self.value
