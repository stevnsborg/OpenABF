"""Lenient parsing of unit types and tenures from text."""

from __future__ import annotations

from openabf.errors import InvalidUnitError
from openabf.units.tenure import Tenure
from openabf.units.unit_type import UnitType

_TYPE_ALIASES: dict[str, UnitType] = {
    "andel": UnitType.ANDEL,
    "andelsbolig": UnitType.ANDEL,
    "erhverv": UnitType.ERHVERV,
    "commercial": UnitType.ERHVERV,
}

_TENURE_ALIASES: dict[str, Tenure] = {
    "owned": Tenure.OWNED,
    "owner": Tenure.OWNED,
    "ejer": Tenure.OWNED,
    "ejet": Tenure.OWNED,
    "rental": Tenure.RENTAL,
    "rented": Tenure.RENTAL,
    "leje": Tenure.RENTAL,
    "udlejet": Tenure.RENTAL,
}


def parse_unit_type(value: UnitType | str) -> UnitType:
    """Return the :class:`UnitType` for ``value`` (case-insensitive text)."""
    if isinstance(value, UnitType):
        return value
    try:
        return _TYPE_ALIASES[str(value).strip().lower()]
    except KeyError:
        raise InvalidUnitError(f"unknown unit type: {value!r}") from None


def parse_tenure(value: Tenure | str) -> Tenure:
    """Return the :class:`Tenure` for ``value`` (case-insensitive text)."""
    if isinstance(value, Tenure):
        return value
    try:
        return _TENURE_ALIASES[str(value).strip().lower()]
    except KeyError:
        raise InvalidUnitError(f"unknown tenure: {value!r}") from None
