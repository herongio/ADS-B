import time

from adsb_check.app import create_app
from adsb_check.validator import AircraftTracker


def test_index_serves_dashboard():
    tracker = AircraftTracker()
    client = create_app(tracker).test_client()
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"ADS-B" in resp.data


def test_api_aircraft_empty():
    tracker = AircraftTracker()
    client = create_app(tracker).test_client()
    resp = client.get("/api/aircraft")
    assert resp.status_code == 200
    assert resp.get_json() == {"aircraft": [], "count": 0}


def test_api_aircraft_reflects_tracker_state():
    tracker = AircraftTracker()
    now = time.time()
    tracker.update({"icao": "ABC123", "altitude": 35000, "callsign": "KAL123"}, received_at=now)
    tracker.update({"icao": "ABC123", "altitude": 99999}, received_at=now + 1)

    client = create_app(tracker).test_client()
    data = client.get("/api/aircraft").get_json()

    assert data["count"] == 1
    aircraft = data["aircraft"][0]
    assert aircraft["icao"] == "ABC123"
    assert any(a["code"] == "altitude_out_of_range" for a in aircraft["anomalies"])
