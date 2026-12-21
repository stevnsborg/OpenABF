"""Association between a recorded channel and its command channel."""

from __future__ import annotations

from dataclasses import dataclass

from openabf.channels import ADCChannel, DACChannel


@dataclass(frozen=True)
class ChannelAssociation:
    """Links a recorded :class:`ADCChannel` to the :class:`DACChannel` that
    drives the stimulus for it, if any.

    Attributes:
        adc: The recorded channel.
        dac: The associated command channel, or ``None`` if unpaired.
    """

    adc: ADCChannel
    dac: DACChannel | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.adc, ADCChannel):
            raise TypeError(f"adc must be an ADCChannel, got {self.adc!r}")
        if self.dac is not None and not isinstance(self.dac, DACChannel):
            raise TypeError(f"dac must be a DACChannel or None, got {self.dac!r}")

    @classmethod
    def unpaired(cls, adc: ADCChannel) -> ChannelAssociation:
        """Association for a recorded channel without a command channel."""
        return cls(adc, None)

    @property
    def is_paired(self) -> bool:
        """``True`` if a DAC channel is associated."""
        return self.dac is not None

    @property
    def numbers(self) -> tuple[int, int | None]:
        """``(adc_number, dac_number_or_None)``."""
        return self.adc.number, None if self.dac is None else self.dac.number

    def with_dac(self, dac: DACChannel | None) -> ChannelAssociation:
        """Return a copy associated with ``dac`` instead."""
        return ChannelAssociation(self.adc, dac)

    def __str__(self) -> str:
        right = self.dac.label if self.dac is not None else "(none)"
        return f"{self.adc.label} <-> {right}"
