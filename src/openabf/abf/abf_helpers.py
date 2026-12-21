"""Pure functions supporting :class:`~openabf.abf.abf.ABF`."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable

from openabf.errors import DuplicateUnitError, InvalidUnitError
from openabf.units import Tenure, Unit, UnitType


def check_not_registered(units: dict[str, Unit], unit: Unit) -> None:
    """Raise :class:`DuplicateUnitError` if ``unit.unit_id`` is taken."""
    if unit.unit_id in units:
        raise DuplicateUnitError(f"unit {unit.unit_id!r} already exists")


def lookup_unit(units: dict[str, Unit], unit_id: str) -> Unit:
    """Return the unit with ``unit_id`` or raise :class:`InvalidUnitError`."""
    try:
        return units[unit_id.strip()]
    except KeyError:
        raise InvalidUnitError(f"no unit {unit_id!r}") from None


def filter_units(
    units: Iterable[Unit],
    unit_type: UnitType | None = None,
    tenure: Tenure | None = None,
) -> list[Unit]:
    """Return the units matching the given type and/or tenure."""
    return [
        u
        for u in units
        if (unit_type is None or u.unit_type is unit_type)
        and (tenure is None or u.tenure is tenure)
    ]


def count_by_category(units: Iterable[Unit]) -> dict[tuple[UnitType, Tenure], int]:
    """Count units per ``(unit_type, tenure)`` combination (all four keys)."""
    counts = Counter((u.unit_type, u.tenure) for u in units)
    return {(t, n): counts[(t, n)] for t in UnitType for n in Tenure}


def total_area(units: Iterable[Unit]) -> float:
    """Sum the known areas in square metres (unknown areas count as 0)."""
    return sum(u.area_m2 or 0.0 for u in units)
