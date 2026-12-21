"""Whether a unit is owned or rented out."""

from __future__ import annotations

from enum import Enum


class Tenure(Enum):
    """Ownership form of a unit."""

    OWNED = "owned"
    RENTAL = "rental"

    def __str__(self) -> str:
        return self.value
