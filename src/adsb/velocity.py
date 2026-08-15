"""Airborne velocity decoding (ADS-B Type Code 19).

All four subtypes share a common header and trailer; subtypes 1/2
report ground speed as N/S + E/W vector components, subtypes 3/4
report heading and air speed directly. Subtypes 2 and 4 are the
supersonic variants of 1 and 3 -- same fields, 4x scale.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class Velocity:
    subtype: int
    groundspeed: float | None = None
    track: float | None = None
    heading: float | None = None
    airspeed: int | None = None
    airspeed_type: str | None = None  # "IAS" or "TAS"
    vertical_rate: int | None = None
    vertical_rate_source: str | None = None  # "GNSS" or "BARO"
    geo_minus_baro: int | None = None


def decode(me: int) -> Velocity:
    """Decode a 56-bit velocity ME payload (Type Code 19)."""
    subtype = (me >> 48) & 0x7  # ME bits 5-7

    v = Velocity(subtype=subtype)
    if subtype in (1, 2):
        v.groundspeed, v.track = _ground_speed(me, subtype)
    elif subtype in (3, 4):
        v.heading, v.airspeed, v.airspeed_type = _air_speed(me, subtype)

    v.vertical_rate, v.vertical_rate_source = _vertical_rate(me)
    v.geo_minus_baro = _geo_minus_baro(me)
    return v


def _ground_speed(me: int, subtype: int) -> tuple[float, float] | tuple[None, None]:
    ew_sign = (me >> 42) & 0x1  # ME bit 13
    ew_mag = (me >> 32) & 0x3FF  # ME bits 14-23
    ns_sign = (me >> 31) & 0x1  # ME bit 24
    ns_mag = (me >> 21) & 0x3FF  # ME bits 25-34
    if ew_mag == 0 or ns_mag == 0:
        return None, None

    scale = 4 if subtype == 2 else 1
    v_east = (ew_mag - 1) * scale * (-1 if ew_sign else 1)
    v_north = (ns_mag - 1) * scale * (-1 if ns_sign else 1)

    speed = math.hypot(v_east, v_north)
    track = math.degrees(math.atan2(v_east, v_north)) % 360
    return speed, track


def _air_speed(me: int, subtype: int) -> tuple[float | None, int | None, str]:
    hdg_valid = (me >> 42) & 0x1  # ME bit 13
    hdg_raw = (me >> 32) & 0x3FF  # ME bits 14-23
    as_type = (me >> 31) & 0x1  # ME bit 24
    as_mag = (me >> 21) & 0x3FF  # ME bits 25-34

    heading = (hdg_raw / 1024) * 360.0 if hdg_valid else None
    airspeed = None if as_mag == 0 else (as_mag - 1) * (4 if subtype == 4 else 1)
    return heading, airspeed, ("TAS" if as_type else "IAS")


def _vertical_rate(me: int) -> tuple[int | None, str | None]:
    source = (me >> 20) & 0x1  # ME bit 35
    sign = (me >> 19) & 0x1  # ME bit 36
    magnitude = (me >> 10) & 0x1FF  # ME bits 37-45
    if magnitude == 0:
        return None, None
    rate = (magnitude - 1) * 64 * (-1 if sign else 1)
    return rate, ("BARO" if source else "GNSS")


def _geo_minus_baro(me: int) -> int | None:
    sign = (me >> 7) & 0x1  # ME bit 48
    magnitude = me & 0x7F  # ME bits 49-55
    if magnitude in (0, 127):
        return None
    return (magnitude - 1) * 25 * (-1 if sign else 1)
