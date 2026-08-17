"""Top-level decoder: a hex string in, a decoded Message out.

Scope is deliberately narrow: DF17/18 extended squitters carrying
aircraft identification (TC 1-4), airborne position (TC 9-18 and
20-22), and airborne velocity (TC 19). Other downlink formats and
type codes are recognized but not decoded further.
"""

from __future__ import annotations

from dataclasses import dataclass

from . import altitude, callsign, category, crc, fields, position, velocity

_IDENTIFICATION = range(1, 5)
_BAROMETRIC_POSITION = range(9, 19)
_GNSS_POSITION = range(20, 23)
_VELOCITY = 19


@dataclass
class Message:
    raw: str
    df: int
    valid: bool
    icao: str | None = None
    capability: int | None = None
    type_code: int | None = None
    category: str | None = None
    callsign: str | None = None
    altitude_ft: int | None = None
    cpr_format: int | None = None  # 0 = even, 1 = odd
    cpr_lat: int | None = None
    cpr_lon: int | None = None
    velocity: velocity.Velocity | None = None
    note: str | None = None


def decode(msg: str) -> Message:
    """Decode one hex-encoded Mode S message.

    Raises ValueError if `msg` isn't a 112-bit (28 hex-character)
    message -- the length of a DF17/18 extended squitter, the only
    frame size this package reads.
    """
    msg = msg.strip().replace(" ", "").upper()
    if len(msg) != 28:
        raise ValueError(
            f"expected a 28-character (112-bit) extended squitter, got {len(msg)} characters"
        )
    int(msg, 16)  # raises ValueError on non-hex input

    dfv = fields.df(msg)
    valid = crc.is_valid(msg)
    result = Message(raw=msg, df=dfv, valid=valid)

    if dfv not in (17, 18):
        result.note = f"DF{dfv} is not an extended squitter; only DF17/18 are decoded"
        return result

    result.icao = fields.icao_address(msg)
    result.capability = fields.capability(msg)

    if not valid:
        result.note = "failed CRC parity check -- fields below may be corrupted"
        return result

    tc = fields.type_code(msg)
    result.type_code = tc
    me = fields.me_payload(msg)

    if tc in _IDENTIFICATION:
        cat = (me >> 48) & 0x7  # ME bits 5-7
        result.category = category.describe(tc, cat)
        result.callsign = callsign.decode(me & ((1 << 48) - 1))
    elif tc in _BAROMETRIC_POSITION or tc in _GNSS_POSITION:
        _decode_position(result, me, tc)
    elif tc == _VELOCITY:
        result.velocity = velocity.decode(me)
    else:
        result.note = f"type code {tc} is recognized but not decoded by this package"

    return result


def _decode_position(result: Message, me: int, tc: int) -> None:
    ac = (me >> 36) & 0xFFF  # ME bits 8-19
    result.cpr_format = (me >> 34) & 0x1  # ME bit 21
    result.cpr_lat = (me >> 17) & 0x1FFFF  # ME bits 22-38
    result.cpr_lon = me & 0x1FFFF  # ME bits 39-55
    result.altitude_ft = (
        altitude.from_barometric(ac) if tc in _BAROMETRIC_POSITION else altitude.from_gnss(ac)
    )


def resolve_position(first_msg: str, second_msg: str) -> tuple[float, float] | None:
    """Resolve absolute (lat, lon) from two airborne position messages
    from the same aircraft, given in the order they were received --
    one must be an even CPR frame and the other odd, in either role.
    `second_msg` is treated as the more recent of the two.

    See :func:`adsb.position.resolve_pair` for what a None result means.
    """
    first, second = decode(first_msg), decode(second_msg)
    if {first.cpr_format, second.cpr_format} != {0, 1}:
        raise ValueError("need one even-frame and one odd-frame position message")
    even, odd = (first, second) if first.cpr_format == 0 else (second, first)
    return position.resolve_pair(
        even.cpr_lat, even.cpr_lon, odd.cpr_lat, odd.cpr_lon, odd_is_newer=(odd is second)
    )
