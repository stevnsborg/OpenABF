"""Central in-memory model of an ABF recording."""

from __future__ import annotations

from collections.abc import Iterable

from openabf.abf import abf_helpers as helpers
from openabf.associations import AssociationTable
from openabf.channels import ADCChannel, DACChannel
from openabf.errors import InvalidSweepError
from openabf.sweeps import Sweep
from openabf.sweeps.sweep_helpers import validate_sample_rate


class ABF:
    """An ABF recording: channels, their associations and recorded sweeps.

    This class is the in-memory model only; reading it from a ``.abf`` file
    will be added separately.

    Args:
        adc_channels: Recorded channels.
        dac_channels: Command channels.
        sample_rate_hz: Sampling rate in hertz.
        associations: ADC/DAC associations. By default channels with equal
            numbers are paired.
        sweeps: Initial sweeps.
        abf_id: Identifier of the recording (e.g. the file stem).
        protocol: Name of the acquisition protocol.
    """

    def __init__(
        self,
        adc_channels: Iterable[ADCChannel],
        dac_channels: Iterable[DACChannel] = (),
        *,
        sample_rate_hz: float,
        associations: AssociationTable | None = None,
        sweeps: Iterable[Sweep] = (),
        abf_id: str = "",
        protocol: str = "",
    ) -> None:
        self._adcs = tuple(adc_channels)
        self._dacs = tuple(dac_channels)
        helpers.validate_unique_channels(self._adcs, self._dacs)
        self.sample_rate_hz = validate_sample_rate(sample_rate_hz)
        self.abf_id = abf_id
        self.protocol = protocol

        if associations is None:
            associations = AssociationTable.matching_numbers(self._adcs, self._dacs)
        helpers.validate_table_matches_channels(associations, self._adcs, self._dacs)
        self._associations = associations

        self._sweeps: list[Sweep] = []
        for sweep in sweeps:
            self.add_sweep(sweep)

    # -- channels ---------------------------------------------------------

    @property
    def adc_channels(self) -> tuple[ADCChannel, ...]:
        return self._adcs

    @property
    def dac_channels(self) -> tuple[DACChannel, ...]:
        return self._dacs

    @property
    def associations(self) -> AssociationTable:
        return self._associations

    def adc(self, number: int) -> ADCChannel:
        """Return ADC channel ``number``."""
        return helpers.lookup_channel(self._adcs, number, "ADC")

    def dac(self, number: int) -> DACChannel:
        """Return DAC channel ``number``."""
        return helpers.lookup_channel(self._dacs, number, "DAC")

    def dac_for(self, adc_number: int) -> DACChannel | None:
        """Return the DAC channel associated with ADC ``adc_number``."""
        self.adc(adc_number)
        return self._associations.dac_for(adc_number)

    # -- sweeps -----------------------------------------------------------

    @property
    def sweeps(self) -> tuple[Sweep, ...]:
        return tuple(self._sweeps)

    @property
    def sweep_numbers(self) -> list[int]:
        return helpers.distinct_sweep_numbers(self._sweeps)

    @property
    def sweep_count(self) -> int:
        return len(self.sweep_numbers)

    def add_sweep(self, sweep: Sweep) -> None:
        """Add a sweep recorded on one of this file's ADC channels."""
        helpers.validate_sweep_channel(sweep, self._adcs)
        helpers.validate_unique_sweeps([*self._sweeps, sweep])
        self._sweeps.append(sweep)

    def sweeps_for(self, adc_number: int) -> list[Sweep]:
        """Return the sweeps of ADC ``adc_number`` ordered by sweep number."""
        self.adc(adc_number)
        found = [s for s in self._sweeps if s.channel.number == adc_number]
        return sorted(found, key=lambda s: s.number)

    def sweep(self, number: int, adc_number: int = 0) -> Sweep:
        """Return one sweep of one channel."""
        for s in self._sweeps:
            if s.number == number and s.channel.number == adc_number:
                return s
        raise InvalidSweepError(f"no sweep {number} for ADC channel {adc_number}")

    def __repr__(self) -> str:
        return (
            f"ABF(abf_id={self.abf_id!r}, adc={len(self._adcs)}, "
            f"dac={len(self._dacs)}, sweeps={self.sweep_count}, "
            f"sample_rate_hz={self.sample_rate_hz:g})"
        )
