import pytest

from openabf import Tenure, Unit, UnitType
from openabf.errors import InvalidUnitError
from openabf.units.unit_parsing import parse_tenure, parse_unit_type


def test_constructors_and_flags():
    a = Unit.andel(" A1 ", "rental", area_m2=70)
    assert a.unit_id == "A1" and a.unit_type is UnitType.ANDEL
    assert a.is_rental and not a.is_owned and a.area_m2 == 70.0
    e = Unit.erhverv("E1", Tenure.OWNED)
    assert e.is_owned and e.unit_type.is_commercial
    assert UnitType.ANDEL.is_residential


def test_string_coercion_danish_aliases():
    unit = Unit("X", "Erhverv", "LEJE")
    assert unit.unit_type is UnitType.ERHVERV and unit.tenure is Tenure.RENTAL
    assert parse_unit_type("andel") is UnitType.ANDEL
    assert parse_tenure("ejer") is Tenure.OWNED


def test_copies_are_new_objects():
    unit = Unit.andel("A1", "owned")
    assert unit.with_tenure("rental").is_rental and unit.is_owned
    assert unit.with_type("erhverv").unit_type is UnitType.ERHVERV
    assert str(unit) == "A1 (andel, owned)"


@pytest.mark.parametrize("bad", ["", "  ", None, 5])
def test_invalid_id(bad):
    with pytest.raises(InvalidUnitError):
        Unit(bad, UnitType.ANDEL, Tenure.OWNED)


@pytest.mark.parametrize("area", [0, -3, float("nan"), float("inf")])
def test_invalid_area(area):
    with pytest.raises(InvalidUnitError):
        Unit.andel("A", "owned", area_m2=area)


def test_unknown_type_or_tenure():
    with pytest.raises(InvalidUnitError):
        Unit("A", "villa", "owned")
    with pytest.raises(InvalidUnitError):
        Unit("A", "andel", "lease")


def test_equality_hash():
    assert Unit.andel("A", "owned") == Unit.andel("A", "owned")
    assert len({Unit.andel("A", "owned"), Unit.andel("A", "owned")}) == 1
