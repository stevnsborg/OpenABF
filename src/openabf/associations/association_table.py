"""Collection of ADC/DAC associations with lookups."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping

from openabf.associations import association_helpers as helpers
from openabf.associations.channel_association import ChannelAssociation
from openabf.channels import ADCChannel, DACChannel
from openabf.errors import AssociationError


class AssociationTable:
    """Immutable, validated set of :class:`ChannelAssociation` objects."""

    __slots__ = ("_items", "_by_adc", "_by_dac")

    def __init__(self, associations: Iterable[ChannelAssociation] = ()) -> None:
        items = tuple(associations)
        helpers.validate_associations(items)
        self._items = items
        self._by_adc = helpers.index_by_adc(items)
        self._by_dac = helpers.index_by_dac(items)

    # -- constructors -----------------------------------------------------

    @classmethod
    def matching_numbers(
        cls, adcs: Iterable[ADCChannel], dacs: Iterable[DACChannel]
    ) -> AssociationTable:
        """Pair channels that share the same number."""
        return cls(helpers.pair_by_number(adcs, dacs))

    @classmethod
    def from_pairs(
        cls,
        adcs: Iterable[ADCChannel],
        dacs: Iterable[DACChannel],
        pairs: Mapping[int, int | None],
    ) -> AssociationTable:
        """Build from an explicit ``{adc_number: dac_number}`` mapping."""
        return cls(helpers.build_associations(adcs, dacs, pairs))

    # -- container protocol ----------------------------------------------

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[ChannelAssociation]:
        return iter(self._items)

    def __contains__(self, adc_number: object) -> bool:
        return adc_number in self._by_adc

    def __getitem__(self, adc_number: int) -> ChannelAssociation:
        try:
            return self._by_adc[adc_number]
        except KeyError:
            raise AssociationError(f"no association for ADC {adc_number}") from None

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, AssociationTable):
            return NotImplemented
        return self._items == other._items

    def __hash__(self) -> int:
        return hash(self._items)

    def __repr__(self) -> str:
        return f"AssociationTable({list(self._items)!r})"

    # -- queries ----------------------------------------------------------

    @property
    def adc_channels(self) -> tuple[ADCChannel, ...]:
        return tuple(a.adc for a in self._items)

    @property
    def dac_channels(self) -> tuple[DACChannel, ...]:
        return tuple(a.dac for a in self._items if a.dac is not None)

    @property
    def paired(self) -> tuple[ChannelAssociation, ...]:
        return tuple(a for a in self._items if a.is_paired)

    @property
    def unpaired(self) -> tuple[ChannelAssociation, ...]:
        return tuple(a for a in self._items if not a.is_paired)

    def dac_for(self, adc_number: int) -> DACChannel | None:
        """DAC channel driving ``adc_number`` (``None`` if unpaired)."""
        return self[adc_number].dac

    def adc_for(self, dac_number: int) -> ADCChannel | None:
        """ADC channel paired with ``dac_number`` (``None`` if none)."""
        assoc = self._by_dac.get(dac_number)
        return None if assoc is None else assoc.adc

    # -- updates (return new tables) -------------------------------------

    def with_association(self, association: ChannelAssociation) -> AssociationTable:
        """Return a table with ``association`` added or replacing its ADC's."""
        kept = [a for a in self._items if a.adc.number != association.adc.number]
        return AssociationTable([*kept, association])
