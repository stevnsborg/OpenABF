"""Validation helpers for housing units."""

from __future__ import annotations

import math

from openabf.errors import InvalidUnitError


def validate_unit_id(unit_id: str) -> str:
    """Return ``unit_id`` stripped; it must be a non-empty string."""
    if not isinstance(unit_id, str) or not unit_id.strip():
        raise InvalidUnitError(f"unit id must be a non-empty string, got {unit_id!r}")
    return unit_id.strip()


def validate_area(area_m2: float | None) -> float | None:
    """Return the area as float (or ``None``); it must be positive and finite."""
    if area_m2 is None:
        return None
    area = float(area_m2)
    if not (math.isfinite(area) and area > 0):
        raise InvalidUnitError(f"area must be positive and finite, got {area_m2!r}")
    return area
