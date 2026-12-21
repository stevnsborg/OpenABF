"""Conversion helpers operating on :class:`~openabf.units.unit.Unit`."""

from __future__ import annotations

from typing import TYPE_CHECKING, TypeVar

from openabf.errors import IncompatibleUnitsError
from openabf.units.unit_type import UnitType

if TYPE_CHECKING:
    from openabf.units.unit import Unit

T = TypeVar("T")


def are_compatible(source: Unit, target: Unit) -> bool:
    """Return ``True`` if values can be converted between the two units.

    Known units are compatible when they measure the same quantity. Unknown
    units are compatible only when their symbols are identical.
    """
    if source.unit_type is not target.unit_type:
        return False
    if source.unit_type is UnitType.UNKNOWN:
        return source.symbol == target.symbol
    return True


def conversion_factor(source: Unit, target: Unit) -> float:
    """Return the multiplier converting ``source`` values to ``target``.

    Raises:
        IncompatibleUnitsError: If the units are not compatible.
    """
    if not are_compatible(source, target):
        raise IncompatibleUnitsError(
            f"cannot convert {source.symbol!r} ({source.unit_type}) "
            f"to {target.symbol!r} ({target.unit_type})"
        )
    return source.scale / target.scale


def convert_value(value: T, source: Unit, target: Unit) -> T:
    """Convert a scalar or NumPy array from ``source`` to ``target`` units."""
    return value * conversion_factor(source, target)  # type: ignore[operator]
