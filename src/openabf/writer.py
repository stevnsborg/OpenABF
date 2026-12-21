"""Generate ABF2 files from NumPy arrays."""

from __future__ import annotations

import datetime
import os
import struct
import uuid
from collections.abc import Sequence

import numpy as np

from . import _layout as L
from .abf import PathLike

__all__ = ["write_abf"]

_ADC_RANGE_VOLTS = 10.0
_ADC_RESOLUTION = 2**15
_FORMAT_VERSION = (2, 6, 0, 0)  # (major, minor, bugfix, build)
_CREATOR_VERSION = (0, 1, 0, 0)


def _blocks(nbytes: int) -> int:
    return -(-nbytes // L.BLOCK_SIZE)


def _version_bytes(v: tuple) -> bytes:
    major, minor, bugfix, build = v
    return bytes((build, bugfix, minor, major))


def write_abf(
    path: PathLike,
    data: np.ndarray,
    sample_rate: float,
    *,
    units: str | Sequence[str] = "pA",
    channel_names: Sequence[str] | None = None,
    gap_free: bool = False,
    sweep_interval: float | None = None,
    dtype: str = "int16",
    start_time: datetime.datetime | None = None,
    comment: str = "",
    creator: str = "OpenABF",
) -> None:
    """Write an ABF2 file that OpenABF, pyABF and ClampFit-style readers can open.

    Parameters
    ----------
    path : str or path-like
        Output file path. An existing file is overwritten.
    data : numpy.ndarray
        Samples in physical units. Accepted shapes:

        * ``(points,)``: one sweep, one channel
        * ``(sweeps, points)``: one channel
        * ``(sweeps, channels, points)``
    sample_rate : float
        Sample rate per channel in Hz.
    units : str or sequence of str, default "pA"
        Units of each channel (a single string applies to every channel).
    channel_names : sequence of str, optional
        Channel names. Defaults to ``"IN 0"``, ``"IN 1"``, ...
    gap_free : bool, default False
        Write a continuous gap-free recording instead of episodic sweeps.
        Requires exactly one sweep.
    sweep_interval : float, optional
        Seconds from the start of one sweep to the start of the next.
        Defaults to the sweep length.
    dtype : {"int16", "float32"}, default "int16"
        ``"int16"`` is what acquisition software writes: values are quantised
        with a per-channel gain chosen to span the 16-bit range, so the
        round-trip error is at most half a step (peak / 32767 / 2).
        ``"float32"`` stores values as-is.
    start_time : datetime.datetime, optional
        Recording start time. Defaults to now.
    comment : str, optional
        File comment.
    creator : str, default "OpenABF"
        Creator name stored in the header.

    Raises
    ------
    ValueError
        For invalid shapes, non-finite data or inconsistent arguments.
    """
    arr = np.asarray(data, dtype=np.float64)
    if arr.ndim == 1:
        arr = arr[None, None, :]
    elif arr.ndim == 2:
        arr = arr[:, None, :]
    elif arr.ndim != 3:
        raise ValueError("data must have 1, 2 or 3 dimensions.")
    n_sweeps, n_ch, n_pts = arr.shape
    if min(arr.shape) == 0:
        raise ValueError("data must not be empty.")
    if not np.all(np.isfinite(arr)):
        raise ValueError("data must contain only finite values.")
    if not sample_rate > 0:
        raise ValueError("sample_rate must be positive.")
    if gap_free and n_sweeps != 1:
        raise ValueError("gap_free files must have exactly one sweep.")
    if dtype not in ("int16", "float32"):
        raise ValueError("dtype must be 'int16' or 'float32'.")

    unit_list = [units] * n_ch if isinstance(units, str) else list(units)
    names = (
        list(channel_names)
        if channel_names is not None
        else [f"IN {i}" for i in range(n_ch)]
    )
    if len(unit_list) != n_ch or len(names) != n_ch:
        raise ValueError("units and channel_names must have one entry per channel.")

    # --- strings. The block starts with a double-null marker and index 0 is
    # the empty string, so empty strings are never stored (a double-null
    # inside the block would break the readers' start-of-strings search).
    strings: list = []

    def add_string(text: str) -> int:
        if not text:
            return 0
        if "\x00" in text:
            raise ValueError("strings must not contain null characters.")
        strings.append(text)
        return len(strings)  # index 0 is the implicit empty string

    idx_creator = add_string(creator)
    idx_protocol = 0
    idx_comment = add_string(comment)
    name_idx = [add_string(nm) for nm in names]
    unit_idx = [add_string(un) for un in unit_list]
    strings_blob = (
        b"\x00\x00" + b"\x00".join(t.encode("latin-1") for t in strings) + b"\x00"
    )

    # --- scaling
    gains = np.ones(n_ch)
    if dtype == "int16":
        peaks = np.abs(arr).max(axis=(0, 2))
        gains = np.where(peaks > 0, peaks / 32767.0, 1.0)  # physical units / count
        # Stored via fSignalGain: gain = range/resolution / signal_gain.
        base = _ADC_RANGE_VOLTS / _ADC_RESOLUTION
        signal_gains = np.float32(base / gains)
        # Re-derive the gain from the float32 value actually stored.
        gains = base / signal_gains.astype(np.float64)
        raw = np.rint(arr / gains[None, :, None])
        raw = np.clip(raw, -32768, 32767).astype("<i2")
        fmt, itemsize = L.DATA_INT16, 2
    else:
        signal_gains = np.ones(n_ch, dtype=np.float32)
        # Float data is not scaled by the reader.
        raw = arr.astype("<f4")
        fmt, itemsize = L.DATA_FLOAT32, 4
    # interleave channels: for each sweep, sample-major then channel
    payload = np.ascontiguousarray(raw.transpose(0, 2, 1)).tobytes()

    # --- sections
    seq_interval_us = 1e6 / sample_rate
    proto = bytearray(L.PROTOCOL_ENTRY_SIZE)
    struct.pack_into(
        "<h",
        proto,
        L.P_OPERATION_MODE,
        L.MODE_GAP_FREE if gap_free else L.MODE_EPISODIC,
    )
    struct.pack_into("<f", proto, L.P_ADC_SEQUENCE_INTERVAL, seq_interval_us)
    struct.pack_into("<i", proto, L.P_SAMPLES_PER_EPISODE, n_pts * n_ch)
    struct.pack_into("<i", proto, L.P_EPISODES_PER_RUN, n_sweeps)
    struct.pack_into(
        "<f",
        proto,
        L.P_EPISODE_START_TO_START,
        0.0 if gap_free or sweep_interval is None else float(sweep_interval),
    )
    struct.pack_into("<f", proto, L.P_SYNCH_TIME_UNIT, seq_interval_us / n_ch)
    struct.pack_into("<f", proto, L.P_ADC_RANGE, _ADC_RANGE_VOLTS)
    struct.pack_into("<f", proto, L.P_DAC_RANGE, _ADC_RANGE_VOLTS)
    struct.pack_into("<i", proto, L.P_ADC_RESOLUTION, _ADC_RESOLUTION)
    struct.pack_into("<i", proto, L.P_DAC_RESOLUTION, _ADC_RESOLUTION)
    struct.pack_into("<i", proto, L.P_FILE_COMMENT_INDEX, idx_comment)

    adc = bytearray(L.ADC_ENTRY_SIZE * n_ch)
    for i in range(n_ch):
        b = i * L.ADC_ENTRY_SIZE
        struct.pack_into("<h", adc, b + L.A_NUM, i)
        struct.pack_into("<h", adc, b + L.A_PTOL_CHANNEL_MAP, i)
        struct.pack_into("<h", adc, b + L.A_SAMPLING_SEQ, i)
        struct.pack_into("<f", adc, b + L.A_TELEGRAPH_ADDIT_GAIN, 1.0)
        struct.pack_into("<f", adc, b + L.A_PROGRAMMABLE_GAIN, 1.0)
        struct.pack_into("<f", adc, b + L.A_DISPLAY_AMPLIFICATION, 1.0)
        struct.pack_into("<f", adc, b + L.A_INSTRUMENT_SCALE_FACTOR, 1.0)
        struct.pack_into("<f", adc, b + L.A_SIGNAL_GAIN, float(signal_gains[i]))
        struct.pack_into("<i", adc, b + L.A_NAME_INDEX, name_idx[i])
        struct.pack_into("<i", adc, b + L.A_UNITS_INDEX, unit_idx[i])

    dac = bytearray(L.DAC_ENTRY_SIZE)
    struct.pack_into("<f", dac, L.D_SCALE_FACTOR, 20.0)
    struct.pack_into("<i", dac, L.D_NAME_INDEX, 0)
    struct.pack_into("<i", dac, L.D_UNITS_INDEX, 0)

    # Synch array: start (in multiplexed samples) and length of each sweep.
    synch = b""
    if not gap_free:
        step = round((sweep_interval or n_pts / sample_rate) * sample_rate) * n_ch
        synch = b"".join(
            struct.pack("<ii", i * step, n_pts * n_ch) for i in range(n_sweeps)
        )

    # --- layout: header block, then each section block-aligned
    body = [
        ("protocol", bytes(proto), L.PROTOCOL_ENTRY_SIZE, 1),
        ("adc", bytes(adc), L.ADC_ENTRY_SIZE, n_ch),
        ("dac", bytes(dac), L.DAC_ENTRY_SIZE, 1),
        ("strings", strings_blob, len(strings_blob), 1),
        ("data", payload, itemsize, n_sweeps * n_ch * n_pts),
    ]
    if synch:
        body.append(("synch_array", synch, 8, n_sweeps))
    section_map = {name: (0, 0, 0) for name in L.SECTION_ORDER}
    chunks, block = [], 1
    for name, blob, entry_size, count in body:
        section_map[name] = (block, entry_size, count)
        padded = blob + b"\x00" * (_blocks(len(blob)) * L.BLOCK_SIZE - len(blob))
        chunks.append(padded)
        block += len(padded) // L.BLOCK_SIZE

    header = bytearray(L.BLOCK_SIZE)
    header[0:4] = L.SIGNATURE_ABF2
    header[4:8] = _version_bytes(_FORMAT_VERSION)
    struct.pack_into("<I", header, 8, L.BLOCK_SIZE)  # uFileInfoSize
    struct.pack_into("<I", header, L.OFF_ACTUAL_EPISODES, 0 if gap_free else n_sweeps)
    when = start_time or datetime.datetime.now()
    midnight = when.replace(hour=0, minute=0, second=0, microsecond=0)
    struct.pack_into("<I", header, L.OFF_START_DATE, int(when.strftime("%Y%m%d")))
    struct.pack_into(
        "<I", header, L.OFF_START_TIME_MS, int((when - midnight).total_seconds() * 1000)
    )
    struct.pack_into("<H", header, 28, 1)  # nFileType: ABF
    struct.pack_into("<H", header, L.OFF_DATA_FORMAT, fmt)
    header[L.OFF_GUID : L.OFF_GUID + 16] = uuid.uuid4().bytes_le
    header[L.OFF_CREATOR_VERSION : L.OFF_CREATOR_VERSION + 4] = _version_bytes(
        _CREATOR_VERSION
    )
    struct.pack_into("<I", header, L.OFF_CREATOR_NAME_INDEX, idx_creator)
    struct.pack_into("<I", header, L.OFF_PROTOCOL_PATH_INDEX, idx_protocol)
    for i, name in enumerate(L.SECTION_ORDER):
        L.SECTION_ENTRY.pack_into(
            header, L.SECTION_MAP_OFFSET + i * L.SECTION_ENTRY.size, *section_map[name]
        )

    with open(os.fspath(path), "wb") as fb:
        fb.write(header)
        for chunk in chunks:
            fb.write(chunk)
