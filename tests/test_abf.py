import pytest

from openabf import ABF, ADCChannel, AssociationTable, DACChannel, Sweep
from openabf.errors import AssociationError, InvalidChannelError, InvalidSweepError

ADC = [ADCChannel.from_symbol(n, f"in{n}", "mV") for n in range(2)]
DAC = [DACChannel.from_symbol(0, "cmd", "pA")]


def make(**kw):
    return ABF(ADC, DAC, sample_rate_hz=20000, abf_id="demo", **kw)


def test_defaults_pair_by_number():
    abf = make()
    assert abf.dac_for(0) == DAC[0] and abf.dac_for(1) is None
    assert abf.adc(1) == ADC[1] and abf.dac(0) == DAC[0]
    assert "demo" in repr(abf)


def test_sweeps():
    abf = make()
    for n in range(3):
        abf.add_sweep(Sweep(n, ADC[0], [0.0, 1.0], 20000))
    abf.add_sweep(Sweep(0, ADC[1], [0.0], 20000))
    assert abf.sweep_count == 3 and abf.sweep_numbers == [0, 1, 2]
    assert [s.number for s in abf.sweeps_for(0)] == [0, 1, 2]
    assert abf.sweep(1).channel == ADC[0]
    assert abf.sweep(0, 1).n_samples == 1
    assert len(abf.sweeps) == 4


def test_sweep_errors():
    abf = make(sweeps=[Sweep(0, ADC[0], [0.0], 1.0)])
    with pytest.raises(InvalidSweepError):
        abf.add_sweep(Sweep(0, ADC[0], [0.0], 1.0))
    with pytest.raises(InvalidSweepError):
        abf.add_sweep(Sweep(0, ADCChannel.from_symbol(5, "x", "mV"), [0.0], 1.0))
    with pytest.raises(InvalidSweepError):
        abf.sweep(9)
    assert len(abf.sweeps) == 1


def test_lookup_errors():
    abf = make()
    for call in (abf.adc, abf.dac, abf.dac_for, abf.sweeps_for):
        with pytest.raises(InvalidChannelError):
            call(9)


def test_duplicate_channels_rejected():
    with pytest.raises(InvalidChannelError):
        ABF([ADC[0], ADC[0]], sample_rate_hz=1)


def test_foreign_association_rejected():
    other = ADCChannel.from_symbol(0, "other", "V")
    table = AssociationTable.matching_numbers([other], [])
    with pytest.raises(AssociationError):
        make(associations=table)


def test_custom_association_and_rate():
    table = AssociationTable.from_pairs(ADC, DAC, {1: 0})
    abf = make(associations=table)
    assert abf.dac_for(1) == DAC[0] and abf.dac_for(0) is None
    with pytest.raises(InvalidSweepError):
        ABF(ADC, sample_rate_hz=0)
