"""CPR (Compact Position Reporting) decoding for ADS-B airborne position.

Every position report encodes latitude and longitude relative to one
of two overlapping grids -- an "even" and an "odd" frame -- rather
than as an absolute value. Resolving an unambiguous lat/lon needs one
frame of each kind, broadcast within a few seconds of each other. See
DO-260B Appendix A.1.7 for the full derivation; this module
implements the global (no-reference) decoding algorithm from there.
"""

from __future__ import annotations

import math

_ZONES = 15  # latitude zones between the equator and a pole
_CPR_SCALE = 2**17


def nl(lat: float) -> int:
    """Number of longitude zones at latitude `lat` (DO-260B A.1.7.2)."""
    if lat == 0:
        return 59
    abs_lat = abs(lat)
    if abs_lat > 87.0:
        return 1
    if abs_lat == 87.0:
        return 2
    a = 1 - math.cos(math.pi / (2 * _ZONES))
    b = math.cos(math.radians(lat)) ** 2
    return math.floor(2 * math.pi / math.acos(1 - a / b))


def resolve_pair(
    even_lat_raw: int,
    even_lon_raw: int,
    odd_lat_raw: int,
    odd_lon_raw: int,
    *,
    odd_is_newer: bool,
) -> tuple[float, float] | None:
    """Resolve absolute (lat, lon) in degrees from a matched CPR pair.

    Returns None if the two frames fall in different latitude zones
    and can't be reconciled -- most often because they're too far
    apart in time, or the aircraft crossed a zone boundary between them.
    """
    lat_e = even_lat_raw / _CPR_SCALE
    lon_e = even_lon_raw / _CPR_SCALE
    lat_o = odd_lat_raw / _CPR_SCALE
    lon_o = odd_lon_raw / _CPR_SCALE

    j = math.floor(59 * lat_e - 60 * lat_o + 0.5)
    latitude_even = (360.0 / 60) * ((j % 60) + lat_e)
    latitude_odd = (360.0 / 59) * ((j % 59) + lat_o)
    if latitude_even >= 270:
        latitude_even -= 360
    if latitude_odd >= 270:
        latitude_odd -= 360

    if nl(latitude_even) != nl(latitude_odd):
        return None

    latitude = latitude_odd if odd_is_newer else latitude_even
    zones = nl(latitude)
    n_lon = max((zones - 1 if odd_is_newer else zones), 1)

    m = math.floor(lon_e * (zones - 1) - lon_o * zones + 0.5)
    ref_lon = lon_o if odd_is_newer else lon_e
    longitude = (360.0 / n_lon) * ((m % n_lon) + ref_lon)
    if longitude > 180:
        longitude -= 360

    if abs(latitude) > 90 or abs(longitude) > 180:
        return None
    return latitude, longitude
