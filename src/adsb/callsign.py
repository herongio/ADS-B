"""Aircraft identification (ADS-B Type Code 1-4): the flight's callsign.

The 48-bit callsign payload packs 8 characters at 6 bits each. The
alphabet is simply the low 6 bits of each character's ASCII code --
that's why 'A' (0x41) decodes from slot value 1, '0' (0x30) from slot
value 48, and space (0x20) from slot value 32.
"""

from __future__ import annotations


def _char(value: int) -> str:
    if 1 <= value <= 26:
        return chr(ord("A") + value - 1)
    if value == 32 or 48 <= value <= 57:
        return chr(value)
    return "?"


def decode(payload48: int) -> str:
    """Decode the 8-character callsign from its 48-bit payload."""
    chars = (_char((payload48 >> (42 - 6 * i)) & 0x3F) for i in range(8))
    return "".join(chars).strip()
