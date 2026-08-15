"""Altitude decoding for ADS-B airborne position messages (TC 9-22).

Two unrelated encodings share the same 12-bit AC field depending on
Type Code:

- TC 9-18 (barometric): laid out as ``C1 A1 C2 A2 C4 A4 B1 Q B2 D2 B4
  D4``. When Q=1 (virtually always, on modern transponders) the other
  11 bits are a plain binary count of 25-foot steps. Q=0 selects a
  legacy Gillham/Gray-code 100-foot encoding that this module does
  not decode.
- TC 20-22 (GNSS height): a plain 12-bit integer in metres, converted
  to feet.
"""

from __future__ import annotations

_METRES_TO_FEET = 3.28084


def from_barometric(ac12: int) -> int | None:
    """Feet from the 12-bit barometric AC field, or None if Q=0 (unsupported)."""
    q = (ac12 >> 4) & 0x1  # bit position 7 of 12, 0-indexed MSB-first
    if not q:
        return None
    n = ((ac12 >> 5) << 4) | (ac12 & 0xF)  # the 11 non-Q bits, MSB-first
    return n * 25 - 1000


def from_gnss(alt12: int) -> int:
    """Feet from the 12-bit GNSS-height field (already plain binary metres)."""
    return round(alt12 * _METRES_TO_FEET)
