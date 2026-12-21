import numpy as np
import pytest

from openabf import ADCChannel, Sweep
from openabf.errors import IncompatibleUnitsError, InvalidSweepError
from openabf.sweeps import sweep_helpers as helpers

CH = ADCChannel.from_symbol(0, "Vm", "mV")


def make(data=(0.0, 10.0, 20.0, 30.0), **kw):
    return Sweep(0, CH, data, kw.pop("sample_rate_hz", 10.0), **kw)


def test_basic_properties():
    s = make(start_time_s=1.0)
    assert (s.n_samples, len(s)) == (4, 4)
    assert s.duration_s == pytest.approx(0.4)
    assert s.end_time_s == pytest.approx(1.4)
    assert s.sample_interval_s == pytest.approx(0.1)
    np.testing.assert_allclose(s.times, [1.0, 1.1, 1.2, 1.3])
    assert s.unit.symbol == "mV"


def test_data_is_copied_and_read_only():
    raw = np.array([1.0, 2.0])
    s = make(raw)
    raw[0] = 99
    assert s.data[0] == 1.0
    with pytest.raises(ValueError):
        s.data[0] = 5


def test_values_in():
    np.testing.assert_allclose(make().values_in("V"), [0, 0.01, 0.02, 0.03])
    with pytest.raises(IncompatibleUnitsError):
        make().values_in("pA")


def test_window_and_with_data():
    w = make().window(0.1, 0.3)
    np.testing.assert_allclose(w.data, [10, 20])
    assert w.start_time_s == pytest.approx(0.1)
    assert make().window(-5, 99).n_samples == 4
    assert make().window(5, 6).n_samples == 0
    assert make().with_data([1, 2, 3]).n_samples == 3
    with pytest.raises(InvalidSweepError):
        make().window(0.3, 0.1)


def test_summary():
    s = make().summary()
    assert s == {"mean": 15.0, "min": 0.0, "max": 30.0, "peak_to_peak": 30.0}
    assert np.isnan(make([]).summary()["mean"])


@pytest.mark.parametrize("rate", [0, -1, float("inf"), float("nan")])
def test_bad_rate(rate):
    with pytest.raises(InvalidSweepError):
        make(sample_rate_hz=rate)


def test_bad_inputs():
    with pytest.raises(InvalidSweepError):
        make([[1, 2], [3, 4]])
    with pytest.raises(InvalidSweepError):
        Sweep(-1, CH, [1.0], 1.0)
    with pytest.raises(TypeError):
        Sweep(0, "ch", [1.0], 1.0)


def test_group_by_channel_number():
    a, b = Sweep(1, CH, [1.0], 1.0), Sweep(0, CH, [1.0], 1.0)
    assert helpers.group_by_channel_number([a, b]) == {0: [b, a]}
