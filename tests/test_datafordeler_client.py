import urllib.error

import pytest

from openabf import ABF, Tenure, UnitType
from openabf.errors import OISLookupError
from openabf.ois import DatafordelerOISClient


def node(code=150, area=72.5, rent="1"):
    return {
        "enh020EnhedensAnvendelse": code,
        "enh026EnhedensSamledeAreal": area,
        "enh031Udlejningsforhold": rent,
    }


def reply(*nodes):
    return {"data": {"BBR_Enhed": {"nodes": list(nodes)}}}


def client(*responses, **kw):
    calls = []
    queue = list(responses)

    def transport(url, payload, timeout):
        calls.append((url, payload))
        r = queue.pop(0)
        if isinstance(r, Exception):
            raise r
        return r

    kw.setdefault("backoff", 0)
    return DatafordelerOISClient("KEY", transport=transport, **kw), calls


def test_lookup_parses_and_sends_key_and_variable():
    c, calls = client(reply(node()))
    rec = c.lookup(1001)
    assert (rec.bfe, rec.usage_code, rec.area_m2, rec.rented) == (1001, 150, 72.5, True)
    url, payload = calls[0]
    assert "apiKey=KEY" in url and payload["variables"] == {"bfe": 1001}


def test_unknown_rent_code_and_missing_area():
    c, _ = client(reply(node(code=321, area=None, rent="9")))
    rec = c.lookup(5)
    assert rec.rented is None and rec.area_m2 is None


def test_not_found_graphql_errors_and_bad_data():
    for resp in (reply(), {"errors": [{"message": "boom"}]}, reply({"x": 1})):
        c, _ = client(resp)
        with pytest.raises(OISLookupError):
            c.lookup(1)


def test_retries_transient_then_succeeds():
    err = urllib.error.HTTPError("u", 503, "x", {}, None)
    c, calls = client(err, urllib.error.URLError("net"), reply(node()))
    assert c.lookup(1).bfe == 1 and len(calls) == 3


def test_gives_up_and_permanent_errors_do_not_retry():
    c, calls = client(*[TimeoutError()] * 4)
    with pytest.raises(OISLookupError):
        c.lookup(1)
    assert len(calls) == 4
    c, calls = client(urllib.error.HTTPError("u", 401, "x", {}, None))
    with pytest.raises(OISLookupError, match="401"):
        c.lookup(1)
    assert len(calls) == 1


def test_requires_api_key(monkeypatch):
    monkeypatch.delenv("DATAFORDELER_API_KEY", raising=False)
    with pytest.raises(OISLookupError):
        DatafordelerOISClient()
    monkeypatch.setenv("DATAFORDELER_API_KEY", "k")
    DatafordelerOISClient()


def test_works_with_from_bfe():
    c, _ = client(reply(node(150, rent="3")), reply(node(321, rent="1")))
    abf = ABF.from_bfe("T", [1, 2], c)
    assert [(u.unit_type, u.tenure) for u in abf] == [
        (UnitType.ANDEL, Tenure.OWNED),
        (UnitType.ERHVERV, Tenure.RENTAL),
    ]
