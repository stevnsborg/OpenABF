"""A housing unit in the association."""

from __future__ import annotations

from dataclasses import dataclass, replace

from openabf.units import unit_helpers
from openabf.units.tenure import Tenure
from openabf.units.unit_parsing import parse_tenure, parse_unit_type
from openabf.units.unit_type import UnitType


@dataclass(frozen=True)
class Unit:
    """One unit: an andel or erhverv unit that is owned or rented out.

    Attributes:
        unit_id: Identifier unique within the association.
        unit_type: :class:`UnitType` (andel or erhverv).
        tenure: :class:`Tenure` (owned or rental).
        area_m2: Floor area in square metres, if known.
        address: Free-text address.
        bfe: BFE number of the property, if known.
    """

    unit_id: str
    unit_type: UnitType
    tenure: Tenure
    area_m2: float | None = None
    address: str = ""
    bfe: int | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "unit_id", unit_helpers.validate_unit_id(self.unit_id))
        object.__setattr__(self, "unit_type", parse_unit_type(self.unit_type))
        object.__setattr__(self, "tenure", parse_tenure(self.tenure))
        object.__setattr__(self, "area_m2", unit_helpers.validate_area(self.area_m2))

    @classmethod
    def andel(cls, unit_id: str, tenure: Tenure | str, **kw) -> Unit:
        """Create an andel unit."""
        return cls(unit_id, UnitType.ANDEL, tenure, **kw)

    @classmethod
    def erhverv(cls, unit_id: str, tenure: Tenure | str, **kw) -> Unit:
        """Create an erhverv unit."""
        return cls(unit_id, UnitType.ERHVERV, tenure, **kw)

    @property
    def is_owned(self) -> bool:
        return self.tenure is Tenure.OWNED

    @property
    def is_rental(self) -> bool:
        return self.tenure is Tenure.RENTAL

    def with_tenure(self, tenure: Tenure | str) -> Unit:
        """Return a copy with a different tenure."""
        return replace(self, tenure=tenure)

    def with_type(self, unit_type: UnitType | str) -> Unit:
        """Return a copy with a different unit type."""
        return replace(self, unit_type=unit_type)

    def __str__(self) -> str:
        return f"{self.unit_id} ({self.unit_type}, {self.tenure})"
