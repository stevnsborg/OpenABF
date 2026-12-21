"""Pure functions supporting :class:`~openabf.sweeps.sweep.Sweep`."""

from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np
from numpy.typing import ArrayLike, NDArray

from openabf.errors import InvalidSweepError


def validate_sample_rate(sample_rate_hz: float) -> float:
    """Return ``sample_rate_hz`` as float if positive and finite."""
    rate = float(sample_rate_hz)
    if not (math.isfinite(rate) and rate > 0):
        raise InvalidSweepError(f"sample rate must be positive and finite: {rate}")
    return rate


def validate_sweep_number(number: int) -> int:
    """Return ``number`` if it is a non-negative integer."""
    if isinstance(number, bool) or not isinstance(number, int) or number < 0:
        raise InvalidSweepError(f"sweep number must be an int >= 0, got {number!r}")
    return number


def as_sample_array(data: ArrayLike) -> NDArray[np.float64]:
    """Return a read-only 1-D float64 copy of ``data``.

    Raises:
        InvalidSweepError: If ``data`` is not one-dimensional.
    """
    array = np.array(data, dtype=np.float64, copy=True)
    if array.ndim != 1:
        raise InvalidSweepError(f"sweep data must be 1-D, got shape {array.shape}")
    array.flags.writeable = False
    return array


def build_time_axis(
    n_samples: int, sample_rate_hz: float, start_time_s: float = 0.0
) -> NDArray[np.float64]:
    """Return sample times in seconds."""
    return start_time_s + np.arange(n_samples, dtype=np.float64) / sample_rate_hz


def window_indices(
    n_samples: int,
    sample_rate_hz: float,
    start_time_s: float,
    t0_s: float,
    t1_s: float,
) -> tuple[int, int]:
    """Return ``(i0, i1)`` such that ``data[i0:i1]`` covers ``[t0_s, t1_s)``.

    Times are absolute (same origin as ``start_time_s``) and clipped to the
    sweep.

    Raises:
        InvalidSweepError: If ``t1_s < t0_s``.
    """
    if t1_s < t0_s:
        raise InvalidSweepError(f"window end {t1_s} precedes start {t0_s}")
    eps = 1e-9
    i0 = math.ceil((t0_s - start_time_s) * sample_rate_hz - eps)
    i1 = math.ceil((t1_s - start_time_s) * sample_rate_hz - eps)
    return max(0, min(i0, n_samples)), max(0, min(i1, n_samples))


def summarize(data: NDArray[np.float64]) -> dict[str, float]:
    """Return ``mean``, ``min``, ``max`` and ``peak_to_peak`` of ``data``."""
    if data.size == 0:
        nan = float("nan")
        return {"mean": nan, "min": nan, "max": nan, "peak_to_peak": nan}
    lo, hi = float(data.min()), float(data.max())
    return {"mean": float(data.mean()), "min": lo, "max": hi, "peak_to_peak": hi - lo}


def group_by_channel_number(sweeps: Sequence) -> dict[int, list]:
    """Group sweeps by their ADC channel number, ordered by sweep number."""
    groups: dict[int, list] = {}
    for sweep in sweeps:
        groups.setdefault(sweep.channel.number, []).append(sweep)
    for group in groups.values():
        group.sort(key=lambda s: s.number)
    return groups
