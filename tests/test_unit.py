import numpy as np
import pytest

from openabf.errors import IncompatibleUnitsError
from openabf.units import Unit, UnitType


def test_from_symbol_parses_prefix_and_type():
    unit = Unit.from_symbol("mV")
    assert unit.unit_type is UnitType.VOLTAGE
    assert (unit.base_symbol, unit.prefix) == ("V", "m")
    assert unit.scale == pytest.approx(1e-3)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("uA", "\u00b5A"),
        ("\u03bcA", "\u00b5A"),
        (" pA ", "pA"),
        ("ohm", "\u03a9"),
        ("MOhm", "M\u03a9"),
        ("sec", "s"),
    ],
)
def test_normalisation(text, expected):
    assert Unit.from_symbol(text).symbol == expected


def test_exact_match_beats_prefix():
    assert Unit.from_symbol("min").unit_type is UnitType.TIME
    assert Unit.from_symbol("Pa").unit_type is UnitType.PRESSURE
    assert Unit.from_symbol("mmHg").unit_type is UnitType.PRESSURE


def test_unknown_unit():
    unit = Unit.from_symbol("widgets")
    assert not unit.is_known and unit.scale == 1.0
    assert unit.is_compatible_with(Unit.from_symbol("widgets"))
    assert not unit.is_compatible_with(Unit.from_symbol("gadgets"))


def test_convert_scalar_and_array():
    mv, v = Unit.from_symbol("mV"), Unit.from_symbol("V")
    assert mv.convert(50.0, v) == pytest.approx(0.05)
    np.testing.assert_allclose(v.convert(np.array([1.0, 2.0]), mv), [1000, 2000])


def test_incompatible_conversion_raises():
    with pytest.raises(IncompatibleUnitsError):
        Unit.from_symbol("mV").convert(1.0, Unit.from_symbol("pA"))


def test_reference_and_reference_conversion():
    assert Unit.reference(UnitType.CURRENT).symbol == "A"
    pa = Unit.from_symbol("pA")
    assert pa.to_reference(1.0) == pytest.approx(1e-12)
    assert pa.from_reference(1e-12) == pytest.approx(1.0)
    with pytest.raises(KeyError):
        Unit.reference(UnitType.UNKNOWN)


def test_invalid_construction():
    with pytest.raises(ValueError):
        Unit("", UnitType.VOLTAGE)
    with pytest.raises(ValueError):
        Unit("V", UnitType.VOLTAGE, scale=0)
    with pytest.raises(ValueError):
        Unit.from_symbol("  ")


def test_frozen_and_hashable():
    assert Unit.from_symbol("mV") == Unit.from_symbol("mV")
    assert len({Unit.from_symbol("mV"), Unit.from_symbol("mV")}) == 1
    assert str(Unit.from_symbol("mV")) == "mV"
