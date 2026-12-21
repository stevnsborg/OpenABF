"""Digital-to-analog (command) channel."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from openabf.channels.channel import Channel


@dataclass(frozen=True)
class DACChannel(Channel):
    """A command output channel that drives a stimulus.

    Attributes:
        holding_level: Level held between epochs, expressed in :attr:`unit`.
    """

    kind: ClassVar[str] = "DAC"

    holding_level: float = 0.0
