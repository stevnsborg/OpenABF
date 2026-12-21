"""Validation helpers for channel definitions."""

from __future__ import annotations

from openabf.errors import InvalidChannelError


def validate_channel_number(number: int) -> int:
    """Return ``number`` if it is a non-negative integer.

    Raises:
        InvalidChannelError: For bools, non-integers and negative numbers.
    """
    if isinstance(number, bool) or not isinstance(number, int):
        raise InvalidChannelError(f"channel number must be an int, got {number!r}")
    if number < 0:
        raise InvalidChannelError(f"channel number must be >= 0, got {number}")
    return number


def validate_channel_name(name: str) -> str:
    """Return ``name`` stripped of surrounding whitespace.

    Raises:
        InvalidChannelError: If ``name`` is not a string.
    """
    if not isinstance(name, str):
        raise InvalidChannelError(f"channel name must be a str, got {name!r}")
    return name.strip()


def find_duplicate_numbers(numbers: list[int]) -> list[int]:
    """Return the sorted channel numbers that occur more than once."""
    seen: set[int] = set()
    duplicates: set[int] = set()
    for number in numbers:
        (duplicates if number in seen else seen).add(number)
    return sorted(duplicates)
