"""One recorded sweep of one ADC channel."""

from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np
from numpy.typing import ArrayLike, NDArray

from openabf.channels import ADCChannel
from openabf.sweeps import sweep_helpers as helpers
from openabf.units import Unit


@dataclass(frozen=True, eq=False)
class Sweep:
    """Samples of one ADC channel during one sweep.

    Attributes:
        number: Zero-based sweep index.
        channel: The recorded channel.
        data: Samples in ``channel.unit`` (stored as a read-only copy).
        sample_rate_hz: Sampling rate in hertz.
        start_time_s: Time of the first sample, in seconds.
    """

    number: int
    channel: ADCChannel
    data: NDArray[np.float64] = field(repr=False)
    sample_rate_hz: float
    start_time_s: float = 0.0

    def __post_init__(self) -> None:
        helpers.validate_sweep_number(self.number)
        if not isinstance(self.channel, ADCChannel):
            raise TypeError(f"channel must be an ADCChannel, got {self.channel!r}")
        object.__setattr__(self, "data", helpers.as_sample_array(self.data))
        object.__setattr__(
            self, "sample_rate_hz", helpers.validate_sample_rate(self.sample_rate_hz)
        )
        object.__setattr__(self, "start_time_s", float(self.start_time_s))

    # -- basic properties -------------------------------------------------

    @property
    def unit(self) -> Unit:
        return self.channel.unit

    @property
    def n_samples(self) -> int:
        return int(self.data.size)

    @property
    def sample_interval_s(self) -> float:
        return 1.0 / self.sample_rate_hz

    @property
    def duration_s(self) -> float:
        return self.n_samples / self.sample_rate_hz

    @property
    def end_time_s(self) -> float:
        return self.start_time_s + self.duration_s

    @property
    def times(self) -> NDArray[np.float64]:
        """Sample times in seconds."""
        return helpers.build_time_axis(
            self.n_samples, self.sample_rate_hz, self.start_time_s
        )

    # -- derived data -----------------------------------------------------

    def values_in(self, unit: Unit | str) -> NDArray[np.float64]:
        """Return the samples converted to ``unit`` (a :class:`Unit` or symbol)."""
        target = Unit.from_symbol(unit) if isinstance(unit, str) else unit
        return self.channel.unit.convert(self.data, target)

    def window(self, t0_s: float, t1_s: float) -> Sweep:
        """Return the part of the sweep within ``[t0_s, t1_s)`` (absolute time)."""
        i0, i1 = helpers.window_indices(
            self.n_samples, self.sample_rate_hz, self.start_time_s, t0_s, t1_s
        )
        return replace(
            self,
            data=self.data[i0:i1],
            start_time_s=self.start_time_s + i0 / self.sample_rate_hz,
        )

    def with_data(self, data: ArrayLike) -> Sweep:
        """Return a copy with different samples."""
        return replace(self, data=data)

    def summary(self) -> dict[str, float]:
        """Mean, min, max and peak-to-peak of the samples."""
        return helpers.summarize(self.data)

    def __len__(self) -> int:
        return self.n_samples

    def __repr__(self) -> str:
        return (
            f"Sweep(number={self.number}, channel={self.channel.label!r}, "
            f"n_samples={self.n_samples}, sample_rate_hz={self.sample_rate_hz:g})"
        )
