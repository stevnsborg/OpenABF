"""The interface OpenABF uses to talk to OIS."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Protocol, runtime_checkable

from openabf.errors import OISLookupError
from openabf.ois.ois_record import OISRecord


@runtime_checkable
class OISClient(Protocol):
    """Anything that can resolve a BFE number to an :class:`OISRecord`.

    Implement ``lookup`` on top of Datafordeleren/BBR (or any other source)
    and pass the object to :meth:`openabf.ABF.from_bfe`. It must raise
    :class:`~openabf.errors.OISLookupError` for unknown BFE numbers.
    """

    def lookup(self, bfe: int) -> OISRecord: ...


class InMemoryOISClient:
    """An :class:`OISClient` backed by a dict; useful for tests and offline use."""

    def __init__(self, records: Mapping[int, OISRecord] | list[OISRecord]) -> None:
        if not isinstance(records, Mapping):
            records = {r.bfe: r for r in records}
        self._records = dict(records)

    def lookup(self, bfe: int) -> OISRecord:
        try:
            return self._records[bfe]
        except KeyError:
            raise OISLookupError(f"BFE {bfe} not found in OIS") from None
