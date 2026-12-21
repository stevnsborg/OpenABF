import datetime

import numpy as np
import pytest

from openabf import ABF, write_abf


def lsb(data):
    """Worst-case int16 quantisation error for each channel."""
    return np.abs(data).max(axis=(0, 2)) / 32767.0


def test_episodic_roundtrip(abf_path, episodic_data):
    abf = ABF(abf_path)
    assert abf.abfID == "episodic"
    assert abf.channelCount == 2
    assert abf.channelList == [0, 1]
    assert abf.sweepCount == 6
    assert abf.sweepList == list(range(6))
    assert abf.sweepPointCount == 800
    assert abf.dataRate == pytest.approx(20000)
    assert abf.dataSecPerPoint == pytest.approx(1 / 20000)
    assert abf.dataPointsPerMs == 20
    assert abf.sweepLengthSec == pytest.approx(0.04)
    assert abf.sweepIntervalSec == pytest.approx(2.0)
    assert abf.adcNames == ["Clamp", "Membrane"]
    assert abf.adcUnits == ["pA", "mV"]
    assert abf.abfFileComment == "test file"
    assert abf.creator.startswith("OpenABF")
    assert abf.abfVersion["major"] == 2
    assert abf.data.shape == (2, 6 * 800)
    assert abf.data.dtype == np.float32

    tol = lsb(episodic_data)
    for sweep in range(6):
        for ch in range(2):
            abf.setSweep(sweep, channel=ch)
            err = np.abs(abf.sweepY - episodic_data[sweep, ch]).max()
            assert err <= tol[ch]


def test_float32_roundtrip_is_exact_to_float32(tmp_path, episodic_data):
    path = tmp_path / "f.abf"
    write_abf(path, episodic_data, 10000, dtype="float32")
    abf = ABF(path)
    abf.setSweep(2, 1)
    np.testing.assert_allclose(abf.sweepY, episodic_data[2, 1], rtol=1e-6, atol=1e-6)


def test_gap_free(tmp_path):
    t = np.arange(10000) / 10000
    sig = np.stack([np.sin(2 * np.pi * 5 * t), np.cos(2 * np.pi * 5 * t)]) * 3
    path = tmp_path / "gf.abf"
    write_abf(path, sig[None], 10000, units="mV", gap_free=True)
    abf = ABF(path)
    assert abf.nOperationMode == 3
    assert abf.sweepCount == 1
    assert abf.sweepPointCount == 10000
    assert abf.sweepLengthSec == pytest.approx(1.0)
    abf.setSweep(0, channel=1)
    assert np.abs(abf.sweepY - sig[1]).max() < 3 / 32767


def test_one_dimensional_and_two_dimensional_inputs(tmp_path):
    y = np.linspace(-1, 1, 500)
    p1, p2 = tmp_path / "a.abf", tmp_path / "b.abf"
    write_abf(p1, y, 5000)
    write_abf(p2, np.stack([y, 2 * y, 3 * y]), 5000)
    a, b = ABF(p1), ABF(p2)
    assert (a.sweepCount, a.channelCount) == (1, 1)
    assert (b.sweepCount, b.channelCount) == (3, 1)
    b.setSweep(2)
    assert np.abs(b.sweepY - 3 * y).max() < 3 / 32767


def test_all_zero_data(tmp_path):
    path = tmp_path / "zero.abf"
    write_abf(path, np.zeros((2, 100)), 1000)
    abf = ABF(path)
    abf.setSweep(1)
    assert not abf.sweepY.any()


def test_start_time_and_defaults(tmp_path):
    when = datetime.datetime(2024, 3, 9, 13, 45, 12, 250000)
    path = tmp_path / "t.abf"
    write_abf(path, np.zeros(10) + 1, 1000, start_time=when)
    abf = ABF(path)
    assert abf.abfDateTime == when
    assert abf.abfDateTimeString == "2024-03-09T13:45:12.250"
    assert abf.adcNames == ["IN 0"]
    assert abf.adcUnits == ["pA"]
    assert abf.abfFileComment == ""


def test_set_sweep_options(abf_path, episodic_data):
    abf = ABF(abf_path)
    abf.setSweep(3, absoluteTime=True)
    assert abf.sweepX[0] == pytest.approx(6.0)
    assert abf.sweepUnitsX == "sec"
    assert abf.sweepUnitsY == "pA"
    assert abf.sweepLabelY == "Clamp Current (pA)"
    abf.setSweep(3)
    assert abf.sweepX[0] == 0
    assert abf.sweepX[-1] == pytest.approx(799 / 20000)
    abf.setSweep(3, baseline=[0.0, 0.01])
    assert np.mean(abf.sweepY[:200]) == pytest.approx(0, abs=1e-4)


def test_set_sweep_validation(abf_path):
    abf = ABF(abf_path)
    with pytest.raises(ValueError, match="Sweep 6"):
        abf.setSweep(6)
    with pytest.raises(ValueError, match="Channel 2"):
        abf.setSweep(0, channel=2)
    with pytest.raises(ValueError, match="baseline"):
        abf.setSweep(0, baseline=[1])


def test_lazy_data_loading(abf_path, episodic_data):
    abf = ABF(abf_path, loadData=False)
    assert not hasattr(abf, "data")
    assert abf.sweepCount == 6
    abf.setSweep(0)
    assert abf.sweepY.shape == (800,)


def test_accepts_str_path(abf_path):
    assert ABF(str(abf_path)).sweepCount == 6


@pytest.mark.parametrize(
    "kwargs, match",
    [
        ({"data": np.zeros((2, 2, 2, 2))}, "1, 2 or 3 dimensions"),
        ({"data": np.zeros((0, 10))}, "empty"),
        ({"data": np.array([1.0, np.nan])}, "finite"),
        ({"data": np.ones(5), "sample_rate": 0}, "sample_rate"),
        ({"data": np.ones((2, 5)), "gap_free": True}, "exactly one sweep"),
        ({"data": np.ones(5), "dtype": "int8"}, "dtype"),
        ({"data": np.ones((1, 2, 5)), "units": ["pA"]}, "one entry per channel"),
        ({"data": np.ones(5), "comment": "a\x00b"}, "null"),
    ],
)
def test_writer_validation(tmp_path, kwargs, match):
    kwargs = {"sample_rate": 1000, **kwargs}
    with pytest.raises(ValueError, match=match):
        write_abf(tmp_path / "x.abf", **kwargs)
