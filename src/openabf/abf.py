"""Read ABF2 files, with an API modelled on :class:`pyabf.ABF`."""

from __future__ import annotations

import datetime
import os
import struct
from pathlib import Path
from typing import Union

import numpy as np

from . import _layout as L
from .errors import AbfFormatError, UnsupportedAbfError

PathLike = Union[str, "os.PathLike[str]"]


class _Section:
    """Location of one section in the file."""

    __slots__ = ("block", "entry_size", "entry_count")

    def __init__(self, block: int, entry_size: int, entry_count: int):
        self.block = block
        self.entry_size = entry_size
        self.entry_count = entry_count

    @property
    def offset(self) -> int:
        return self.block * L.BLOCK_SIZE

    @property
    def nbytes(self) -> int:
        return self.entry_size * max(self.entry_count, 0)


def _unpack(fmt: str, buf: bytes, offset: int):
    try:
        return struct.unpack_from("<" + fmt, buf, offset)[0]
    except struct.error as exc:
        raise AbfFormatError("File is truncated or corrupt.") from exc


def _version_dict(raw: bytes) -> dict:
    # Stored little-endian as (build, bugfix, minor, major).
    build, bugfix, minor, major = raw
    return {"major": major, "minor": minor, "bugfix": bugfix, "build": build}


def _version_string(v: dict) -> str:
    return f"{v['major']}.{v['minor']}.{v['bugfix']}.{v['build']}"


class ABF:
    """An ABF2 electrophysiology recording.

    The attribute and method names follow pyABF, so most code written
    against :class:`pyabf.ABF` works unchanged.

    Parameters
    ----------
    abfFilePath : str or path-like
        Path to the ``.abf`` file.
    loadData : bool, default True
        Read the sample data immediately. Pass ``False`` to inspect only the
        header (the data is then loaded on the first call to
        :meth:`setSweep`).

    Attributes
    ----------
    abfID : str
        File name without folder or extension.
    abfVersion : dict
        ``{"major", "minor", "bugfix", "build"}`` of the file format.
    channelCount, channelList : int, list of int
        Number of recorded channels and their indexes.
    adcNames, adcUnits : list of str
        Name and units of each channel.
    dataRate : float
        Sample rate per channel in Hz.
    sweepCount, sweepPointCount, sweepLengthSec
        Number of sweeps, samples per sweep per channel, and seconds per sweep.
    data : numpy.ndarray
        Scaled samples as ``float32`` with shape ``(channelCount, points)``,
        where ``points`` is the number of samples per channel in the file.
    sweepX, sweepY : numpy.ndarray
        Time and signal of the sweep selected with :meth:`setSweep`.

    Raises
    ------
    AbfFormatError
        If the file is not a valid ABF file.
    UnsupportedAbfError
        If the file is valid but uses a feature OpenABF cannot read yet
        (ABF1 files, variable-length event-driven mode).
    """

    def __init__(self, abfFilePath: PathLike, loadData: bool = True):
        path = Path(abfFilePath)
        if path.is_dir():
            raise ValueError("path must be a path to a file, not a folder.")
        if not path.exists():
            raise FileNotFoundError(f"ABF file not found: {path}")

        self.abfFilePath = str(path.resolve())
        self.abfID = path.stem
        self._read_header()
        self._preLoadData = loadData
        if loadData:
            self._load_data()
        self._reset_sweep_state()

    def __repr__(self) -> str:
        return (
            f"ABF(abfID={self.abfID!r}, channels={self.channelCount}, "
            f"sweeps={self.sweepCount}, dataRate={self.dataRate:g} Hz)"
        )

    # ------------------------------------------------------------------ header

    def _read_header(self) -> None:
        with open(self.abfFilePath, "rb") as fb:
            head = fb.read(L.BLOCK_SIZE)
            if len(head) < L.BLOCK_SIZE:
                raise AbfFormatError("File is too short to be an ABF file.")
            if head[:4] == L.SIGNATURE_ABF1:
                raise UnsupportedAbfError(
                    "ABF1 files are not supported yet; only ABF2 can be read."
                )
            if head[:4] != L.SIGNATURE_ABF2:
                raise AbfFormatError(
                    f"Not an ABF file (signature {head[:4]!r}, expected b'ABF2')."
                )

            sections = {}
            for i, name in enumerate(L.SECTION_ORDER):
                block, size, count = L.SECTION_ENTRY.unpack_from(
                    head, L.SECTION_MAP_OFFSET + i * L.SECTION_ENTRY.size
                )
                sections[name] = _Section(block, size, count)
            self._sections = sections

            def read(name: str) -> bytes:
                sec = sections[name]
                fb.seek(sec.offset)
                buf = fb.read(sec.nbytes)
                if len(buf) < sec.nbytes:
                    raise AbfFormatError(f"The {name} section is truncated.")
                return buf

            proto = read("protocol") if sections["protocol"].entry_count else b""
            adc = read("adc") if sections["adc"].entry_count else b""
            dac = read("dac") if sections["dac"].entry_count else b""
            strings = read("strings") if sections["strings"].entry_count else b""

        if not proto or not adc:
            raise AbfFormatError("File has no protocol or ADC section.")

        # --- file-level fields
        self.abfVersion = _version_dict(head[L.OFF_VERSION : L.OFF_VERSION + 4])
        self.abfVersionString = _version_string(self.abfVersion)
        self.creatorVersion = _version_dict(
            head[L.OFF_CREATOR_VERSION : L.OFF_CREATOR_VERSION + 4]
        )
        self.creatorVersionString = _version_string(self.creatorVersion)
        self._sweepCountHeader = _unpack("I", head, L.OFF_ACTUAL_EPISODES)
        self._nDataFormat = _unpack("H", head, L.OFF_DATA_FORMAT)
        guid = uuid_from_bytes_le(head[L.OFF_GUID : L.OFF_GUID + 16])
        self._fileGUID = str(guid).upper()

        date = _unpack("I", head, L.OFF_START_DATE)
        ms = _unpack("I", head, L.OFF_START_TIME_MS)
        try:
            self.abfDateTime = datetime.datetime.strptime(
                str(date), "%Y%m%d"
            ) + datetime.timedelta(milliseconds=ms)
        except ValueError:
            self.abfDateTime = datetime.datetime(1, 1, 1)
        self.abfDateTimeString = self.abfDateTime.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3]

        # --- strings
        self._indexedStrings = _indexed_strings(strings)

        def string(index: int) -> str:
            if 0 <= index < len(self._indexedStrings):
                return self._indexedStrings[index]
            return ""

        self.creator = (
            f"{string(_unpack('I', head, L.OFF_CREATOR_NAME_INDEX))} "
            f"{self.creatorVersionString}"
        ).strip()
        self.protocolPath = string(_unpack("I", head, L.OFF_PROTOCOL_PATH_INDEX))
        self.abfFileComment = string(_unpack("i", proto, L.P_FILE_COMMENT_INDEX))

        # --- protocol
        self.nOperationMode = _unpack("h", proto, L.P_OPERATION_MODE)
        if self.nOperationMode == L.MODE_VARIABLE_LENGTH_EVENT:
            raise UnsupportedAbfError(
                "Variable-length event-driven ABF files are not supported yet."
            )
        interval_us = _unpack("f", proto, L.P_ADC_SEQUENCE_INTERVAL)
        if not interval_us > 0:
            raise AbfFormatError("Invalid sample interval in protocol section.")
        self.dataRate = 1e6 / interval_us
        self.dataSecPerPoint = 1.0 / self.dataRate
        self.dataPointsPerMs = int(self.dataRate / 1000)
        adc_range = _unpack("f", proto, L.P_ADC_RANGE)
        adc_resolution = _unpack("i", proto, L.P_ADC_RESOLUTION)
        episode_interval = _unpack("f", proto, L.P_EPISODE_START_TO_START)

        # --- ADC channels
        n_adc = self._sections["adc"].entry_count
        size = self._sections["adc"].entry_size
        if size < L.A_UNITS_INDEX + 4:
            raise AbfFormatError("ADC section entries are too small.")
        self.channelCount = n_adc
        self.channelList = list(range(n_adc))
        self.adcNames, self.adcUnits = [], []
        self._dataGain, self._dataOffset = [], []
        for i in range(n_adc):
            base = i * size

            def f(fmt, off, base=base):
                return _unpack(fmt, adc, base + off)

            self.adcNames.append(string(f("i", L.A_NAME_INDEX)) or "?")
            self.adcUnits.append(string(f("i", L.A_UNITS_INDEX)) or "?")
            gain = 1.0
            gain /= f("f", L.A_INSTRUMENT_SCALE_FACTOR)
            gain /= f("f", L.A_SIGNAL_GAIN)
            gain /= f("f", L.A_PROGRAMMABLE_GAIN)
            if f("h", L.A_TELEGRAPH_ENABLE) == 1:
                gain /= f("f", L.A_TELEGRAPH_ADDIT_GAIN)
            gain *= adc_range
            gain /= adc_resolution
            self._dataGain.append(gain)
            self._dataOffset.append(
                f("f", L.A_INSTRUMENT_OFFSET) - f("f", L.A_SIGNAL_OFFSET)
            )

        # --- DAC (names/units for the command waveform)
        self.dacNames, self.dacUnits = [], []
        dsize = self._sections["dac"].entry_size
        for i in range(min(self._sections["dac"].entry_count, n_adc)):
            if dsize >= L.D_UNITS_INDEX + 4:
                self.dacNames.append(
                    string(_unpack("i", dac, i * dsize + L.D_NAME_INDEX))
                )
                self.dacUnits.append(
                    string(_unpack("i", dac, i * dsize + L.D_UNITS_INDEX))
                )
        while len(self.dacNames) < n_adc:
            self.dacNames.append("?")
            self.dacUnits.append("?")

        # --- data dimensions
        data_sec = self._sections["data"]
        if self._nDataFormat == L.DATA_INT16:
            self._dtype = np.dtype("<i2")
        elif self._nDataFormat == L.DATA_FLOAT32:
            self._dtype = np.dtype("<f4")
        else:
            raise UnsupportedAbfError(f"Unknown data format {self._nDataFormat}.")
        if data_sec.entry_size != self._dtype.itemsize:
            raise AbfFormatError("Data section entry size does not match data format.")
        self.dataByteStart = data_sec.offset
        self.dataPointCount = data_sec.entry_count  # total samples, all channels
        if self.dataPointCount < 0 or self.dataPointCount % n_adc:
            raise AbfFormatError("Data point count is not a multiple of channel count.")

        sweep_count = self._sweepCountHeader
        if self.nOperationMode == L.MODE_GAP_FREE or sweep_count == 0:
            sweep_count = 1
        self.sweepCount = sweep_count
        self.sweepList = list(range(sweep_count))
        points_per_channel = self.dataPointCount // n_adc
        if points_per_channel % sweep_count:
            raise UnsupportedAbfError("Sweeps of unequal length are not supported yet.")
        self.sweepPointCount = points_per_channel // sweep_count
        self.sweepLengthSec = self.sweepPointCount / self.dataRate
        self.sweepIntervalSec = episode_interval or self.sweepLengthSec
        self.dataLengthSec = self.sweepIntervalSec * self.sweepCount
        if self.sweepCount > 1:
            self.dataLengthSec += self.sweepLengthSec
        self.dataLengthMin = self.dataLengthSec / 60.0

    # -------------------------------------------------------------------- data

    def _load_data(self) -> None:
        n = self.channelCount
        with open(self.abfFilePath, "rb") as fb:
            fb.seek(self.dataByteStart)
            raw = np.fromfile(fb, dtype=self._dtype, count=self.dataPointCount)
        if raw.size != self.dataPointCount:
            raise AbfFormatError("Data section is truncated.")
        raw = raw.reshape(-1, n).T  # samples are interleaved by channel
        data = raw.astype(np.float32)
        if self._nDataFormat == L.DATA_INT16:
            for i in range(n):
                data[i] = data[i] * np.float32(self._dataGain[i]) + np.float32(
                    self._dataOffset[i]
                )
        self.data = np.ascontiguousarray(data)

    def _reset_sweep_state(self) -> None:
        self.sweepNumber = -1
        self.sweepChannel = -1
        self.sweepX = np.array([])
        self.sweepY = np.array([])
        self.sweepUnitsX = ""
        self.sweepUnitsY = ""
        self.sweepLabelX = ""
        self.sweepLabelY = ""

    def setSweep(
        self,
        sweepNumber: int,
        channel: int = 0,
        absoluteTime: bool = False,
        baseline: tuple | list = (None, None),
    ) -> None:
        """Select a sweep and channel, populating :attr:`sweepX` and :attr:`sweepY`.

        Parameters
        ----------
        sweepNumber : int
            Sweep to load, counting from 0.
        channel : int, default 0
            Channel to load, counting from 0.
        absoluteTime : bool, default False
            If True, :attr:`sweepX` is time since the start of the recording
            instead of since the start of the sweep.
        baseline : (float, float), default (None, None)
            If two times in seconds are given, the mean of :attr:`sweepY`
            between them is subtracted from the sweep.

        Raises
        ------
        ValueError
            If the sweep or channel does not exist.
        """
        if sweepNumber not in self.sweepList:
            raise ValueError(
                f"Sweep {sweepNumber} not available (must be 0 - {self.sweepCount - 1})"
            )
        if channel not in self.channelList:
            raise ValueError(
                f"Channel {channel} not available (must be 0 - {self.channelCount - 1})"
            )
        baseline = list(baseline)
        if len(baseline) != 2:
            raise ValueError("baseline must be two times in seconds, or (None, None).")

        if not hasattr(self, "data"):
            self._load_data()

        start = self.sweepPointCount * sweepNumber
        stop = start + self.sweepPointCount
        self.sweepNumber = sweepNumber
        self.sweepChannel = channel
        self.sweepY = self.data[channel, start:stop]
        self.sweepX = np.arange(self.sweepPointCount) * self.dataSecPerPoint
        if absoluteTime:
            self.sweepX = self.sweepX + sweepNumber * self.sweepIntervalSec

        if None not in baseline:
            p1, p2 = (int(t * self.dataRate) for t in baseline)
            self.sweepY = self.sweepY - np.mean(self.sweepY[p1:p2])

        self.sweepUnitsX = "sec"
        self.sweepUnitsY = self.adcUnits[channel]
        self.sweepLabelX = "Time (seconds)"
        self.sweepLabelY = f"{self.adcNames[channel]} ({self.adcUnits[channel]})"
        # Like pyABF, use descriptive labels for the two common clamp units.
        if self.sweepUnitsY == "pA":
            self.sweepLabelY = "Clamp Current (pA)"
        elif self.sweepUnitsY == "mV":
            self.sweepLabelY = "Membrane Potential (mV)"


def uuid_from_bytes_le(raw: bytes):
    import uuid

    return uuid.UUID(bytes_le=bytes(raw))


def _indexed_strings(block: bytes) -> list[str]:
    """Split the strings section into the list that ``*Index`` fields refer to.

    The section holds several null-separated strings. The indexed strings
    (creator, protocol path, channel names, units, ...) start after the last
    double-null in the block; index 0 is an empty placeholder.
    """
    if not block:
        return [""]
    start = block.rfind(b"\x00\x00")
    parts = block[start:].split(b"\x00")[1:] if start >= 0 else block.split(b"\x00")
    return [p.decode("latin-1").strip() for p in parts]
