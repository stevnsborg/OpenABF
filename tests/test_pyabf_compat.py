"""Cross-check against pyABF (MIT), used only as a test oracle."""

import numpy as np
import pytest

from openabf import ABF

pyabf = pytest.importorskip("pyabf")

ATTRS = [
    "abfID",
    "channelCount",
    "channelList",
    "sweepCount",
    "sweepList",
    "sweepPointCount",
    "sweepLengthSec",
    "sweepIntervalSec",
    "dataRate",
    "dataSecPerPoint",
    "dataPointsPerMs",
    "dataPointCount",
    "dataLengthSec",
    "adcNames",
    "adcUnits",
    "abfFileComment",
    "abfDateTime",
    "abfVersion",
    "nOperationMode",
]


def test_header_matches_pyabf(abf_path):
    ours, theirs = ABF(abf_path), pyabf.ABF(str(abf_path))
    for attr in ATTRS:
        a, b = getattr(ours, attr), getattr(theirs, attr)
        if isinstance(a, float):
            a, b = pytest.approx(a), b
        assert a == b, attr


@pytest.mark.parametrize("abs_time", [False, True])
def test_sweeps_match_pyabf(abf_path, abs_time):
    ours, theirs = ABF(abf_path), pyabf.ABF(str(abf_path))
    for sweep in ours.sweepList:
        for ch in ours.channelList:
            ours.setSweep(sweep, channel=ch, absoluteTime=abs_time)
            theirs.setSweep(sweep, channel=ch, absoluteTime=abs_time)
            np.testing.assert_allclose(ours.sweepX, theirs.sweepX)
            np.testing.assert_array_equal(ours.sweepY, theirs.sweepY)
            assert ours.sweepLabelY == theirs.sweepLabelY
