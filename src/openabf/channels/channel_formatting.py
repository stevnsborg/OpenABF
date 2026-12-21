"""Text formatting helpers for channels."""

from __future__ import annotations


def format_channel_label(kind: str, number: int, name: str, unit_symbol: str) -> str:
    """Return e.g. ``"ADC 0: Vm [mV]"`` (name and unit omitted when empty)."""
    label = f"{kind} {number}"
    if name:
        label += f": {name}"
    if unit_symbol:
        label += f" [{unit_symbol}]"
    return label
