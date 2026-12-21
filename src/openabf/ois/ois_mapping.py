"""Pure functions turning BFE numbers and OIS records into units."""

from __future__ import annotations

from collections.abc import Iterable

from openabf.errors import OISLookupError
from openabf.ois.ois_record import OISRecord
from openabf.units import Tenure, Unit, UnitType

_RESIDENTIAL_CODES = range(110, 200)


def parse_bfe(value: int | str) -> int:
    """Return ``value`` as a positive BFE number (digits only, text allowed)."""
    if isinstance(value, bool):
        raise OISLookupError(f"invalid BFE number: {value!r}")
    if isinstance(value, str) and value.strip().isdigit():
        value = int(value.strip())
    if not isinstance(value, int) or value <= 0:
        raise OISLookupError(f"invalid BFE number: {value!r}")
    return value


def unit_type_for(record: OISRecord) -> UnitType:
    """Residential usage codes are andel; all others are erhverv."""
    if record.usage_code in _RESIDENTIAL_CODES:
        return UnitType.ANDEL
    return UnitType.ERHVERV


def tenure_for(record: OISRecord, default: Tenure) -> Tenure:
    """Rental if OIS says it is let out, owned if not; ``default`` if unknown."""
    if record.rented is None:
        return default
    return Tenure.RENTAL if record.rented else Tenure.OWNED


def unit_from_record(record: OISRecord, default_tenure: Tenure) -> Unit:
    """Build a :class:`Unit` (id = BFE number) from an OIS record."""
    return Unit(
        str(record.bfe),
        unit_type_for(record),
        tenure_for(record, default_tenure),
        area_m2=record.area_m2,
        address=record.address,
        bfe=record.bfe,
    )


def normalize_bfes(bfes: Iterable[int | str]) -> list[int]:
    """Parse every BFE number, keeping order (duplicates are kept)."""
    return [parse_bfe(b) for b in bfes]
