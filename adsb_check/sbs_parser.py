"""Parser for dump1090's SBS (BaseStation) feed, normally served on TCP port 30003.

Format reference: https://woodair.net/sbs/article/barebones42_socket_data.htm
Only "MSG" lines carry decoded aircraft data; other message types (STA, ID,
AIR, SEL, CLK) are informational and ignored here.
"""

from datetime import datetime

FIELDS = [
    "message_type",  # 0
    "transmission_type",  # 1
    "session_id",  # 2
    "aircraft_id",  # 3
    "icao",  # 4
    "flight_id",  # 5
    "date_generated",  # 6
    "time_generated",  # 7
    "date_logged",  # 8
    "time_logged",  # 9
    "callsign",  # 10
    "altitude",  # 11
    "ground_speed",  # 12
    "track",  # 13
    "lat",  # 14
    "lon",  # 15
    "vertical_rate",  # 16
    "squawk",  # 17
    "alert",  # 18
    "emergency",  # 19
    "spi",  # 20
    "on_ground",  # 21
]

_INT_FIELDS = {"transmission_type", "altitude", "vertical_rate"}
_FLOAT_FIELDS = {"ground_speed", "track", "lat", "lon"}
_BOOL_FIELDS = {"alert", "emergency", "spi", "on_ground"}


def parse_sbs_line(line):
    """Parse one line of SBS text into a dict of decoded fields.

    Returns None for blank lines, non-MSG message types, or lines that don't
    have enough fields to identify the aircraft — none of those carry the
    measurements this app checks.
    """
    line = line.strip()
    if not line:
        return None

    parts = line.split(",")
    if len(parts) < 5 or parts[0] != "MSG":
        return None

    icao = parts[4].strip().upper()
    if not icao:
        return None

    result = {"icao": icao}
    for name, raw in zip(FIELDS, parts):
        if name in ("message_type", "icao") or raw == "":
            continue
        try:
            if name in _INT_FIELDS:
                result[name] = int(raw)
            elif name in _FLOAT_FIELDS:
                result[name] = float(raw)
            elif name in _BOOL_FIELDS:
                result[name] = raw == "1"
            elif name == "callsign":
                result[name] = raw.strip()
            else:
                result[name] = raw
        except ValueError:
            # A field that fails to parse as its expected type is corrupt —
            # drop just that field rather than the whole message.
            continue

    logged_at = _parse_timestamp(result.get("date_logged"), result.get("time_logged"))
    if logged_at is None:
        logged_at = _parse_timestamp(result.get("date_generated"), result.get("time_generated"))
    if logged_at is not None:
        result["logged_at"] = logged_at

    return result


def _parse_timestamp(date_str, time_str):
    """Combine SBS's date+time fields (e.g. '2026/08/29' + '12:00:01.000')
    into a Unix timestamp, used as the event time for rate-of-change checks
    — this is what lets replayed logs be checked at their *original* pace
    regardless of how fast they're actually replayed."""
    if not date_str or not time_str:
        return None
    try:
        return datetime.strptime(f"{date_str} {time_str}", "%Y/%m/%d %H:%M:%S.%f").timestamp()
    except ValueError:
        return None
