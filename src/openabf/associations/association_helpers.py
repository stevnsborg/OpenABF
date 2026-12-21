"""Pure functions for building and checking channel associations."""

from __future__ import annotations

from collections.abc import Iterable, Mapping

from openabf.associations.channel_association import ChannelAssociation
from openabf.channels import ADCChannel, DACChannel
from openabf.channels.channel_validation import find_duplicate_numbers
from openabf.errors import AssociationError


def pair_by_number(
    adcs: Iterable[ADCChannel], dacs: Iterable[DACChannel]
) -> list[ChannelAssociation]:
    """Pair each ADC with the DAC that has the same number, if one exists."""
    dac_by_number = {dac.number: dac for dac in dacs}
    return [ChannelAssociation(adc, dac_by_number.get(adc.number)) for adc in adcs]


def build_associations(
    adcs: Iterable[ADCChannel],
    dacs: Iterable[DACChannel],
    pairs: Mapping[int, int | None],
) -> list[ChannelAssociation]:
    """Build associations from an explicit ``{adc_number: dac_number}`` map.

    ADC channels missing from ``pairs`` are left unpaired.

    Raises:
        AssociationError: If ``pairs`` names a channel that does not exist.
    """
    adc_by_number = {adc.number: adc for adc in adcs}
    dac_by_number = {dac.number: dac for dac in dacs}
    unknown_adcs = sorted(set(pairs) - set(adc_by_number))
    if unknown_adcs:
        raise AssociationError(f"unknown ADC channel(s): {unknown_adcs}")
    result = []
    for number, adc in adc_by_number.items():
        dac_number = pairs.get(number)
        if dac_number is not None and dac_number not in dac_by_number:
            raise AssociationError(f"unknown DAC channel: {dac_number}")
        dac = None if dac_number is None else dac_by_number[dac_number]
        result.append(ChannelAssociation(adc, dac))
    return result


def validate_associations(associations: Iterable[ChannelAssociation]) -> None:
    """Check that each ADC appears once and each DAC is used at most once.

    Raises:
        AssociationError: On any duplicate.
    """
    items = list(associations)
    dup_adcs = find_duplicate_numbers([a.adc.number for a in items])
    if dup_adcs:
        raise AssociationError(f"ADC channel(s) associated more than once: {dup_adcs}")
    dup_dacs = find_duplicate_numbers(
        [a.dac.number for a in items if a.dac is not None]
    )
    if dup_dacs:
        raise AssociationError(f"DAC channel(s) associated more than once: {dup_dacs}")


def index_by_adc(
    associations: Iterable[ChannelAssociation],
) -> dict[int, ChannelAssociation]:
    """Index associations by ADC channel number."""
    return {a.adc.number: a for a in associations}


def index_by_dac(
    associations: Iterable[ChannelAssociation],
) -> dict[int, ChannelAssociation]:
    """Index paired associations by DAC channel number."""
    return {a.dac.number: a for a in associations if a.dac is not None}
