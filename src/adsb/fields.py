"""Bit-level access into a Mode S / ADS-B hex message.

Every message is a fixed-width bitstring transmitted MSB first; hex
digits are just the natural way to write it down. All bit positions
elsewhere in this package are 0-indexed from that leading bit.
"""

from __future__ import annotations


def bitlen(msg: str) -> int:
    """Message length in bits (4 bits per hex digit)."""
    return len(msg) * 4


def bits(msg: str, start: int, count: int) -> int:
    """Extract `count` bits starting at 0-indexed bit `start` (MSB-first)."""
    shift = bitlen(msg) - start - count
    return (int(msg, 16) >> shift) & ((1 << count) - 1)


def df(msg: str) -> int:
    """Downlink Format (bits 0-4): identifies the message's shape."""
    return bits(msg, 0, 5)


def capability(msg: str) -> int:
    """CA field (bits 5-7): transponder capability, DF17/18 only."""
    return bits(msg, 5, 3)


def icao_address(msg: str) -> str:
    """24-bit ICAO aircraft address (bits 8-31), as an uppercase hex string."""
    return format(bits(msg, 8, 24), "06X")


def me_payload(msg: str) -> int:
    """56-bit ME data field (bits 32-87): the message's actual content."""
    return bits(msg, 32, 56)


def type_code(msg: str) -> int:
    """Type Code (ME bits 0-4): which report the ME field carries."""
    return bits(msg, 32, 5)


def parity_field(msg: str) -> int:
    """24-bit PI/parity field (bits 88-111)."""
    return bits(msg, 88, 24)
