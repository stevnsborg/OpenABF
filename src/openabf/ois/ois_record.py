"""A property record as returned by an OIS lookup."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class OISRecord:
    """The OIS facts about one property that OpenABF needs.

    Attributes:
        bfe: BFE number (Bestemt Fast Ejendom) identifying the property.
        usage_code: BBR ``enhedsanvendelse`` code. Codes 110-199 are
            residential; everything else is treated as commercial.
        area_m2: Floor area in square metres, if known.
        address: Address text.
        rented: ``True`` if let out, ``False`` if used by its owner,
            ``None`` if OIS does not say.
    """

    bfe: int
    usage_code: int
    area_m2: float | None = None
    address: str = ""
    rented: bool | None = None
