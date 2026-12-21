import pytest

from openabf import ABF, Tenure, UnitType
from openabf.errors import DuplicateUnitError, OISLookupError
from openabf.ois import InMemoryOISClient, OISClient, OISRecord

CLIENT = InMemoryOISClient(
    [
        OISRecord(1001, 150, area_m2=72, address="Vej 1, 1.th", rented=False),
        OISRecord(1002, 150, area_m2=55, rented=True),
        OISRecord(2001, 321, area_m2=110, rented=True),
        OISRecord(2002, 321),
    ]
)


def test_from_bfe_builds_units():
    abf = ABF.from_bfe("Test", [1001, "1002", 2001, 2002], CLIENT)
    assert [u.unit_id for u in abf] == ["1001", "1002", "2001", "2002"]
    a, b, c, d = abf.units
    assert (a.unit_type, a.tenure, a.bfe) == (UnitType.ANDEL, Tenure.OWNED, 1001)
    assert (a.area_m2, a.address) == (72.0, "Vej 1, 1.th")
    assert b.tenure is Tenure.RENTAL
    assert c.unit_type is UnitType.ERHVERV and c.tenure is Tenure.RENTAL
    assert d.tenure is Tenure.OWNED  # default when OIS is silent


def test_default_tenure_applies_only_when_unknown():
    abf = ABF.from_bfe("T", [1001, 2002], CLIENT, default_tenure="leje")
    assert [u.tenure for u in abf] == [Tenure.OWNED, Tenure.RENTAL]


def test_unknown_bfe():
    with pytest.raises(OISLookupError):
        ABF.from_bfe("T", [1001, 9999], CLIENT)


@pytest.mark.parametrize("bad", [0, -5, "abc", "", 1.5, True, None])
def test_invalid_bfe_rejected_before_lookup(bad):
    class Boom:
        def lookup(self, bfe):
            raise AssertionError("should not be called")

    with pytest.raises(OISLookupError):
        ABF.from_bfe("T", [1001, bad], Boom())


def test_duplicate_bfe():
    with pytest.raises(DuplicateUnitError):
        ABF.from_bfe("T", [1001, "1001"], CLIENT)


def test_empty_list_and_protocol():
    assert len(ABF.from_bfe("T", [], CLIENT)) == 0
    assert isinstance(CLIENT, OISClient)


def test_in_memory_client_accepts_mapping():
    rec = OISRecord(7, 120)
    assert InMemoryOISClient({7: rec}).lookup(7) is rec
