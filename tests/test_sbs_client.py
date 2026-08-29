import os

from adsb_check.sbs_client import SBSClient
from adsb_check.validator import AircraftTracker

SAMPLE_LOG = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "sample_data", "sample_sbs.log"
)


def test_replay_sample_log_flags_expected_anomalies():
    tracker = AircraftTracker()
    seen_anomalies = {}

    def on_update(aircraft, anomalies):
        for a in anomalies:
            seen_anomalies.setdefault(aircraft["icao"], set()).add(a["code"])

    client = SBSClient(tracker, on_update=on_update)
    client.replay_file(SAMPLE_LOG, delay_s=0.01, repeat=False)

    # DEF456's sample data has a corrupted altitude reading and a garbled squawk.
    assert "altitude_rate_implausible" in seen_anomalies.get("DEF456", set())
    assert "squawk_invalid" in seen_anomalies.get("DEF456", set())

    # GHI789's sample data has a position that teleports across the globe.
    assert "position_jump_implausible" in seen_anomalies.get("GHI789", set())

    # ABC123 and XYZ999 fly a normal, gradual profile throughout.
    assert seen_anomalies.get("ABC123", set()) == set()
    assert seen_anomalies.get("XYZ999", set()) == set()

    snapshot = {a["icao"]: a for a in tracker.snapshot()}
    assert snapshot["DEF456"]["callsign"] == "AAR456"
