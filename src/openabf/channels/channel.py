"""Common base for ADC and DAC channels."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import ClassVar, TypeVar

from openabf.channels.channel_formatting import format_channel_label
from openabf.channels.channel_validation import (
    validate_channel_name,
    validate_channel_number,
)
from openabf.units import Unit

C = TypeVar("C", bound="Channel")


@dataclass(frozen=True)
class Channel:
    """A numbered, named channel carrying values in a given unit.

    Do not instantiate directly; use :class:`~openabf.channels.adc_channel.ADCChannel`
    or :class:`~openabf.channels.dac_channel.DACChannel`.
    """

    kind: ClassVar[str] = "CH"

    number: int
    name: str
    unit: Unit

    def __post_init__(self) -> None:
        validate_channel_number(self.number)
        object.__setattr__(self, "name", validate_channel_name(self.name))
        if not isinstance(self.unit, Unit):
            raise TypeError(f"unit must be a Unit, got {self.unit!r}")

    @classmethod
    def from_symbol(cls: type[C], number: int, name: str, unit_symbol: str, **kw) -> C:
        """Build a channel, parsing ``unit_symbol`` into a :class:`Unit`."""
        return cls(number, name, Unit.from_symbol(unit_symbol), **kw)

    @property
    def label(self) -> str:
        """Human readable label such as ``"ADC 0: Vm [mV]"``."""
        return format_channel_label(self.kind, self.number, self.name, self.unit.symbol)

    def with_name(self: C, name: str) -> C:
        """Return a copy with a different name."""
        return replace(self, name=name)

    def with_unit(self: C, unit: Unit) -> C:
        """Return a copy with a different unit (values are not converted)."""
        return replace(self, unit=unit)

    def __str__(self) -> str:
        return self.label
