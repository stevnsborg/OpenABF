"""Pure functions supporting :class:`~openabf.abf.abf.ABF`."""

from __future__ import annotations

from collections.abc import Iterable

from openabf.associations import AssociationTable
from openabf.channels import ADCChannel, DACChannel
from openabf.channels.channel_validation import find_duplicate_numbers
from openabf.errors import AssociationError, InvalidChannelError, InvalidSweepError
from openabf.sweeps import Sweep


def validate_unique_channels(
    adcs: Iterable[ADCChannel], dacs: Iterable[DACChannel]
) -> None:
    """Raise if ADC or DAC channel numbers repeat."""
    for kind, channels in (("ADC", adcs), ("DAC", dacs)):
        dups = find_duplicate_numbers([c.number for c in channels])
        if dups:
            raise InvalidChannelError(f"duplicate {kind} channel number(s): {dups}")


def validate_table_matches_channels(
    table: AssociationTable,
    adcs: Iterable[ADCChannel],
    dacs: Iterable[DACChannel],
) -> None:
    """Raise unless every association refers to a channel of the file."""
    adc_set, dac_set = set(adcs), set(dacs)
    for assoc in table:
        if assoc.adc not in adc_set:
            raise AssociationError(f"{assoc.adc.label} is not a channel of this file")
        if assoc.dac is not None and assoc.dac not in dac_set:
            raise AssociationError(f"{assoc.dac.label} is not a channel of this file")


def validate_sweep_channel(sweep: Sweep, adcs: Iterable[ADCChannel]) -> None:
    """Raise unless ``sweep`` was recorded on one of ``adcs``."""
    if sweep.channel not in set(adcs):
        raise InvalidSweepError(f"{sweep.channel.label} is not a channel of this file")


def validate_unique_sweeps(sweeps: Iterable[Sweep]) -> None:
    """Raise if a ``(sweep number, channel number)`` pair repeats."""
    seen: set[tuple[int, int]] = set()
    for sweep in sweeps:
        key = (sweep.number, sweep.channel.number)
        if key in seen:
            raise InvalidSweepError(
                f"duplicate sweep {key[0]} for ADC channel {key[1]}"
            )
        seen.add(key)


def lookup_channel(channels: Iterable, number: int, kind: str):
    """Return the channel with ``number`` or raise :class:`InvalidChannelError`."""
    for channel in channels:
        if channel.number == number:
            return channel
    raise InvalidChannelError(f"no {kind} channel {number}")


def distinct_sweep_numbers(sweeps: Iterable[Sweep]) -> list[int]:
    """Return the sorted distinct sweep numbers."""
    return sorted({s.number for s in sweeps})
