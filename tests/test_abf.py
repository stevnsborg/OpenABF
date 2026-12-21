import pytest

from openabf import ABF, Tenure, Unit, UnitType
from openabf.errors import DuplicateUnitError, InvalidUnitError


def make():
    return ABF(
        "Test ABF",
        [
            Unit.andel("A1", "owned", area_m2=60),
            Unit.andel("A2", "rental", area_m2=80),
            Unit.erhverv("E1", "rental", area_m2=100),
            Unit.erhverv("E2", "owned"),
        ],
    )


def test_container_and_lookup():
    abf = make()
    assert len(abf) == 4 and "A1" in abf and "Z" not in abf
    assert abf.unit("E1").unit_type is UnitType.ERHVERV
    assert [u.unit_id for u in abf] == ["A1", "A2", "E1", "E2"]
    assert "Test ABF" in repr(abf)
    with pytest.raises(InvalidUnitError):
        abf.unit("Z")


def test_duplicates_rejected():
    abf = make()
    with pytest.raises(DuplicateUnitError):
        abf.add_unit(Unit.andel("A1", "rental"))
    assert len(abf) == 4


def test_find_filters():
    abf = make()
    assert [u.unit_id for u in abf.find("andel")] == ["A1", "A2"]
    assert [u.unit_id for u in abf.find(tenure="rental")] == ["A2", "E1"]
    assert [u.unit_id for u in abf.find("erhverv", Tenure.OWNED)] == ["E2"]
    assert len(abf.find()) == 4


def test_counts_and_area():
    abf = make()
    counts = abf.counts()
    assert counts[(UnitType.ANDEL, Tenure.OWNED)] == 1
    assert sum(counts.values()) == 4 and len(counts) == 4
    assert abf.total_area_m2() == 240.0
    assert abf.total_area_m2("andel") == 140.0


def test_remove_unit():
    abf = make()
    assert abf.remove_unit("A1").unit_id == "A1"
    assert len(abf) == 3
    with pytest.raises(InvalidUnitError):
        abf.remove_unit("A1")
