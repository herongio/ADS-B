"""Mode S 24-bit CRC used as the ADS-B parity/checksum field.

The generator is a fixed 24-bit polynomial (0xFFF409, ICAO Annex 10
Vol IV). An unsolicited extended squitter (DF17/18) carries no
interrogator identity, so its 24-bit parity field is exactly the CRC
remainder of the 88 bits before it -- a genuine, uncorrupted message
always has a combined remainder of 0.
"""

from __future__ import annotations

_GENERATOR = 0xFFF409


def remainder(msg: str) -> int:
    """24-bit CRC remainder of the full message.

    0 means the message is internally consistent (as a DF17/18
    squitter); any other value means either transmission noise
    corrupted it, or it's a DF that XORs an interrogator ID into
    parity, which is outside this package's scope.
    """
    length = len(msg) * 4
    poly = (_GENERATOR | 0x1000000) << (length - 25)
    reg = int(msg, 16)
    for i in range(length - 24):
        if reg & (1 << (length - 1 - i)):
            reg ^= poly >> i
    return reg & 0xFFFFFF


def is_valid(msg: str) -> bool:
    """True if `msg` passes the Mode S parity check (DF17/18)."""
    return remainder(msg) == 0
