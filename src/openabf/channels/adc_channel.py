"""Analog-to-digital (recorded) channel."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from openabf.channels.channel import Channel


@dataclass(frozen=True)
class ADCChannel(Channel):
    """A recorded input channel (e.g. membrane potential or current)."""

    kind: ClassVar[str] = "ADC"
