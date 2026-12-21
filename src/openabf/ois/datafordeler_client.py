"""A live :class:`~openabf.ois.OISClient` backed by Datafordeler's BBR GraphQL.

.. warning::
   The transport, authentication, retry and error handling are generic, but
   ``QUERY`` and ``parse_enhed`` encode BBR field names and filters that have
   **not yet been verified against a live call** (the sandbox this was written
   in cannot reach datafordeler.dk). Check them against the BBR GraphQL schema
   before relying on the client; they are deliberately isolated for that.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from typing import Any

from openabf.errors import OISLookupError
from openabf.ois.ois_record import OISRecord

ENDPOINT = "https://graphql.datafordeler.dk/BBR/v3"
API_KEY_ENV = "DATAFORDELER_API_KEY"
_TRANSIENT = {429, 500, 502, 503, 504}

# UNVERIFIED: filter and field names, see the module warning.
QUERY = """
query ($bfe: Int!) {
  BBR_Enhed(first: 10, where: {ejendomsrelation: {bfeNummer: {eq: $bfe}}}) {
    nodes {
      enh020EnhedensAnvendelse
      enh026EnhedensSamledeAreal
      enh031Udlejningsforhold
    }
  }
}
"""

# UNVERIFIED code meaning: 1 = rented out, 3 = used by the owner.
_RENTED = {"1": True, "3": False}

Transport = Callable[[str, dict[str, Any], float], dict[str, Any]]


def urllib_transport(
    url: str, payload: dict[str, Any], timeout: float
) -> dict[str, Any]:
    """POST ``payload`` as JSON and return the decoded JSON body."""
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
        return json.loads(resp.read().decode())


def parse_enhed(bfe: int, node: dict[str, Any]) -> OISRecord:
    """Convert one BBR ``Enhed`` node into an :class:`OISRecord`."""
    area = node.get("enh026EnhedensSamledeAreal")
    return OISRecord(
        bfe=bfe,
        usage_code=int(node["enh020EnhedensAnvendelse"]),
        area_m2=float(area) if area else None,
        rented=_RENTED.get(str(node.get("enh031Udlejningsforhold"))),
    )


class DatafordelerOISClient:
    """Look BFE numbers up in Datafordeler BBR over GraphQL.

    Args:
        api_key: Datafordeler API key; defaults to ``$DATAFORDELER_API_KEY``.
        endpoint: GraphQL endpoint.
        timeout: Per-request timeout in seconds.
        retries: Extra attempts on transient failures (429/5xx/network).
        backoff: Base for exponential backoff between attempts, in seconds.
        transport: Replaceable HTTP function, mainly for tests.
    """

    def __init__(
        self,
        api_key: str | None = None,
        endpoint: str = ENDPOINT,
        timeout: float = 30.0,
        retries: int = 3,
        backoff: float = 1.0,
        transport: Transport = urllib_transport,
    ) -> None:
        self._api_key = api_key or os.environ.get(API_KEY_ENV, "")
        if not self._api_key:
            raise OISLookupError(f"no Datafordeler API key (set ${API_KEY_ENV})")
        self._url = f"{endpoint}?{urllib.parse.urlencode({'apiKey': self._api_key})}"
        self.timeout, self.retries, self.backoff = timeout, retries, backoff
        self._transport = transport

    def lookup(self, bfe: int) -> OISRecord:
        body = self._post({"query": QUERY, "variables": {"bfe": bfe}})
        if body.get("errors"):
            msg = "; ".join(str(e.get("message", e)) for e in body["errors"])
            raise OISLookupError(f"OIS error for BFE {bfe}: {msg}")
        nodes = ((body.get("data") or {}).get("BBR_Enhed") or {}).get("nodes") or []
        if not nodes:
            raise OISLookupError(f"BFE {bfe} not found in OIS")
        try:
            return parse_enhed(bfe, nodes[0])
        except (KeyError, TypeError, ValueError) as exc:
            raise OISLookupError(f"unexpected OIS data for BFE {bfe}: {exc}") from exc

    def _post(self, payload: dict[str, Any]) -> dict[str, Any]:
        for attempt in range(self.retries + 1):
            try:
                return self._transport(self._url, payload, self.timeout)
            except urllib.error.HTTPError as exc:
                if exc.code not in _TRANSIENT:
                    msg = f"OIS request failed: HTTP {exc.code}"
                    raise OISLookupError(msg) from exc
                err: Exception = exc
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
                err = exc
            if attempt == self.retries:
                raise OISLookupError(f"OIS request failed: {err}") from err
            time.sleep(self.backoff * 2**attempt)
        raise AssertionError("unreachable")  # pragma: no cover
