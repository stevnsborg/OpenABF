"""Normalisation of free-form unit strings found in ABF headers."""

from __future__ import annotations

_OHM = "\u03a9"  # Greek capital omega (canonical)
_OHM_VARIANTS = ("\u2126",)  # ohm sign
_ASCII_MICRO_BASES = frozenset({"V", "A", "S", "F", "s", "Hz", "Pa", _OHM})

_ALIASES: dict[str, str] = {
    "ohm": _OHM,
    "ohms": _OHM,
    "Ohm": _OHM,
    "Ohms": _OHM,
    "sec": "s",
    "seconds": "s",
    "volt": "V",
    "volts": "V",
    "amp": "A",
    "amps": "A",
}


def normalize_symbol(symbol: str) -> str:
    """Return a canonical spelling of a unit string.

    Strips whitespace, unifies the micro sign / Greek mu and omega variants,
    accepts an ASCII leading ``u`` as micro when followed by a known base
    (``"uV"``) and maps spelled-out names (``"ohm"``) to symbols.
    """
    text = symbol.strip().replace("\u03bc", "\u00b5")
    for variant in _OHM_VARIANTS:
        text = text.replace(variant, _OHM)
    if text in _ALIASES:
        return _ALIASES[text]
    for name in ("ohms", "ohm", "Ohms", "Ohm"):
        if text.endswith(name) and len(text) > len(name):
            text = text[: -len(name)] + _OHM
            break
    if text.startswith("u") and text[1:] in _ASCII_MICRO_BASES:
        text = "\u00b5" + text[1:]
    return text
