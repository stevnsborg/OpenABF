import pytest

from openabf import ADCChannel, DACChannel, Unit
from openabf.errors import InvalidChannelError


def test_label_and_constructor():
    ch = ADCChannel.from_symbol(0, " Vm ", "mV")
    assert ch.name == "Vm"
    assert ch.label == "ADC 0: Vm [mV]"
    assert DACChannel.from_symbol(1, "", "pA").label == "DAC 1 [pA]"


def test_dac_holding_level_and_copies():
    dac = DACChannel.from_symbol(0, "Cmd", "mV", holding_level=-70.0)
    assert dac.holding_level == -70.0
    renamed = dac.with_name("X").with_unit(Unit.from_symbol("V"))
    assert (renamed.name, renamed.unit.symbol) == ("X", "V")
    assert renamed.holding_level == -70.0
    assert dac.name == "Cmd"


@pytest.mark.parametrize("number", [-1, 1.5, True, "0"])
def test_invalid_number(number):
    with pytest.raises(InvalidChannelError):
        ADCChannel(number, "x", Unit.from_symbol("V"))


def test_invalid_name_and_unit():
    with pytest.raises(InvalidChannelError):
        ADCChannel(0, None, Unit.from_symbol("V"))
    with pytest.raises(TypeError):
        ADCChannel(0, "x", "mV")


def test_adc_and_dac_differ():
    unit = Unit.from_symbol("V")
    assert ADCChannel(0, "a", unit) != DACChannel(0, "a", unit)
