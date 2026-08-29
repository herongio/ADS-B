"""Plausibility checks for decoded ADS-B measurements.

This does not re-decode Mode S messages — it takes already-decoded fields
(from dump1090's SBS feed) and flags values that are either physically
impossible outright (range checks) or imply an impossible rate of change
compared to the aircraft's previous report (rate checks). The latter is
what catches most real-world decode glitches: a single corrupted message
can leave the *shape* of a value (a number in a plausible range) while its
*value* is nonsense for that aircraft's recent trajectory.
"""

import math
import time

ALTITUDE_RANGE_FT = (-1000, 60000)
GROUND_SPEED_RANGE_KT = (0, 700)
VERTICAL_RATE_RANGE_FPM = (-6000, 6000)
LAT_RANGE_DEG = (-90, 90)
LON_RANGE_DEG = (-180, 180)

MAX_CLIMB_RATE_FPM = 8000
MAX_IMPLIED_GROUND_SPEED_KT = 1200
MAX_ACCELERATION_KT_PER_S = 50

# Beyond this gap, two reports are treated as unrelated (e.g. the aircraft
# was briefly out of range, or this process just started) rather than
# compared for an implausible rate of change.
MAX_RATE_CHECK_GAP_S = 120

KT_TO_KMH = 1.852
EARTH_RADIUS_KM = 6371.0


def haversine_km(lat1, lon1, lat2, lon2):
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))


def _anomaly(code, message, severity="warning"):
    return {"code": code, "message": message, "severity": severity}


def _check_range(field, value, low, high, label, unit=""):
    if value is None or low <= value <= high:
        return None
    return _anomaly(
        f"{field}_out_of_range",
        f"{label} {value}{unit} is outside the plausible range [{low}, {high}]{unit}",
        severity="error",
    )


def _check_squawk(squawk):
    if squawk is None:
        return None
    if len(squawk) == 4 and all(c in "01234567" for c in squawk):
        return None
    return _anomaly(
        "squawk_invalid",
        f"Squawk '{squawk}' is not a valid 4-digit octal code",
        severity="error",
    )


class AircraftTracker:
    """Tracks per-aircraft state and flags implausible measurement updates."""

    def __init__(self, rate_check_gap_s=MAX_RATE_CHECK_GAP_S):
        self._rate_check_gap_s = rate_check_gap_s
        self._aircraft = {}

    def update(self, fields, received_at=None):
        """Merge one decoded message into aircraft state.

        Returns (state, anomalies) where `state` is the aircraft's full
        current snapshot and `anomalies` is the list of issues raised by
        *this* update specifically.
        """
        if received_at is None:
            received_at = time.time()

        icao = fields["icao"]
        aircraft = self._aircraft.setdefault(
            icao,
            {
                "icao": icao,
                "first_seen": received_at,
                "_field_ts": {},
            },
        )

        anomalies = []
        anomalies += self._check_ranges(fields)
        anomalies += self._check_rates(aircraft, fields, received_at)

        for key, value in fields.items():
            if key == "icao":
                continue
            aircraft[key] = value
        for key in ("altitude", "ground_speed", "lat", "lon"):
            if key in fields:
                aircraft["_field_ts"][key] = received_at

        aircraft["last_seen"] = received_at
        aircraft["anomalies"] = anomalies
        return aircraft, anomalies

    def _check_ranges(self, fields):
        checks = [
            _check_range(
                "altitude", fields.get("altitude"), *ALTITUDE_RANGE_FT, "Altitude", " ft"
            ),
            _check_range(
                "ground_speed",
                fields.get("ground_speed"),
                *GROUND_SPEED_RANGE_KT,
                "Ground speed",
                " kt",
            ),
            _check_range(
                "vertical_rate",
                fields.get("vertical_rate"),
                *VERTICAL_RATE_RANGE_FPM,
                "Vertical rate",
                " ft/min",
            ),
            _check_range("lat", fields.get("lat"), *LAT_RANGE_DEG, "Latitude", "°"),
            _check_range("lon", fields.get("lon"), *LON_RANGE_DEG, "Longitude", "°"),
            _check_squawk(fields.get("squawk")),
        ]
        return [c for c in checks if c]

    def _check_rates(self, aircraft, fields, received_at):
        anomalies = []
        field_ts = aircraft["_field_ts"]

        if "altitude" in fields and "altitude" in aircraft:
            dt = received_at - field_ts.get("altitude", received_at)
            if 0 < dt <= self._rate_check_gap_s:
                rate = abs(fields["altitude"] - aircraft["altitude"]) / (dt / 60)
                if rate > MAX_CLIMB_RATE_FPM:
                    anomalies.append(
                        _anomaly(
                            "altitude_rate_implausible",
                            f"Altitude changed {rate:.0f} ft/min, exceeding the "
                            f"{MAX_CLIMB_RATE_FPM} ft/min plausibility limit",
                        )
                    )

        if "ground_speed" in fields and "ground_speed" in aircraft:
            dt = received_at - field_ts.get("ground_speed", received_at)
            if 0 < dt <= self._rate_check_gap_s:
                accel = abs(fields["ground_speed"] - aircraft["ground_speed"]) / dt
                if accel > MAX_ACCELERATION_KT_PER_S:
                    anomalies.append(
                        _anomaly(
                            "speed_rate_implausible",
                            f"Ground speed changed {accel:.1f} kt/s, exceeding the "
                            f"{MAX_ACCELERATION_KT_PER_S} kt/s plausibility limit",
                        )
                    )

        if "lat" in fields and "lon" in fields and "lat" in aircraft and "lon" in aircraft:
            dt = received_at - field_ts.get("lat", received_at)
            if 0 < dt <= self._rate_check_gap_s:
                dist_km = haversine_km(
                    aircraft["lat"], aircraft["lon"], fields["lat"], fields["lon"]
                )
                implied_kmh = dist_km / (dt / 3600)
                if implied_kmh > MAX_IMPLIED_GROUND_SPEED_KT * KT_TO_KMH:
                    anomalies.append(
                        _anomaly(
                            "position_jump_implausible",
                            f"Position implies {implied_kmh / KT_TO_KMH:.0f} kt ground "
                            f"speed, exceeding the {MAX_IMPLIED_GROUND_SPEED_KT} kt "
                            "plausibility limit",
                        )
                    )

        return anomalies

    def snapshot(self):
        return [
            {k: v for k, v in aircraft.items() if not k.startswith("_")}
            for aircraft in self._aircraft.values()
        ]

    def prune(self, now=None, max_age_s=300):
        if now is None:
            now = time.time()
        stale = [
            icao
            for icao, aircraft in self._aircraft.items()
            if now - aircraft["last_seen"] > max_age_s
        ]
        for icao in stale:
            del self._aircraft[icao]
        return stale
