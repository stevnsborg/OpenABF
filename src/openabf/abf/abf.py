"""The ABF housing association and its units."""

from __future__ import annotations

from collections.abc import Iterable, Iterator

from openabf.abf import abf_helpers as helpers
from openabf.ois import OISClient
from openabf.ois import ois_mapping as ois
from openabf.units import Tenure, Unit, UnitType
from openabf.units.unit_parsing import parse_tenure, parse_unit_type


class ABF:
    """A housing association owning a collection of :class:`Unit` objects.

    Args:
        name: Name of the association.
        units: Initial units; ids must be unique.
    """

    def __init__(self, name: str, units: Iterable[Unit] = ()) -> None:
        self.name = name
        self._units: dict[str, Unit] = {}
        for unit in units:
            self.add_unit(unit)

    @classmethod
    def from_bfe(
        cls,
        name: str,
        bfe_numbers: Iterable[int | str],
        client: OISClient,
        default_tenure: Tenure | str = Tenure.OWNED,
    ) -> ABF:
        """Build an association from BFE numbers by looking each up in OIS.

        Each BFE becomes one unit whose id is the BFE number. Residential
        usage codes give andel units, all others erhverv. Tenure is rental
        if OIS marks the property as let out, owned if not, and
        ``default_tenure`` when OIS is silent.

        Raises:
            OISLookupError: If a BFE number is malformed or unknown.
            DuplicateUnitError: If a BFE number is listed twice.
        """
        fallback = parse_tenure(default_tenure)
        bfes = ois.normalize_bfes(bfe_numbers)  # validate all before any lookup
        return cls(
            name,
            (ois.unit_from_record(client.lookup(b), fallback) for b in bfes),
        )

    # -- mutation ---------------------------------------------------------

    def add_unit(self, unit: Unit) -> None:
        """Register ``unit``.

        Raises:
            DuplicateUnitError: If its id is already in use.
        """
        helpers.check_not_registered(self._units, unit)
        self._units[unit.unit_id] = unit

    def remove_unit(self, unit_id: str) -> Unit:
        """Remove and return the unit with ``unit_id``."""
        unit = helpers.lookup_unit(self._units, unit_id)
        del self._units[unit.unit_id]
        return unit

    # -- queries ----------------------------------------------------------

    @property
    def units(self) -> tuple[Unit, ...]:
        return tuple(self._units.values())

    def unit(self, unit_id: str) -> Unit:
        """Return the unit with ``unit_id``."""
        return helpers.lookup_unit(self._units, unit_id)

    def find(
        self,
        unit_type: UnitType | str | None = None,
        tenure: Tenure | str | None = None,
    ) -> list[Unit]:
        """Return units matching ``unit_type`` and/or ``tenure``."""
        return helpers.filter_units(
            self._units.values(),
            None if unit_type is None else parse_unit_type(unit_type),
            None if tenure is None else parse_tenure(tenure),
        )

    def counts(self) -> dict[tuple[UnitType, Tenure], int]:
        """Number of units per ``(unit_type, tenure)`` combination."""
        return helpers.count_by_category(self._units.values())

    def total_area_m2(self, unit_type: UnitType | str | None = None) -> float:
        """Total known floor area, optionally for one unit type."""
        return helpers.total_area(self.find(unit_type))

    # -- container protocol ----------------------------------------------

    def __len__(self) -> int:
        return len(self._units)

    def __iter__(self) -> Iterator[Unit]:
        return iter(self._units.values())

    def __contains__(self, unit_id: object) -> bool:
        return unit_id in self._units

    def __repr__(self) -> str:
        return f"ABF(name={self.name!r}, units={len(self)})"
