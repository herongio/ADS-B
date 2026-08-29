from adsb_check.validator import AircraftTracker


def test_altitude_out_of_range_is_flagged():
    tracker = AircraftTracker()
    _, anomalies = tracker.update({"icao": "ABC123", "altitude": 90000}, received_at=0)
    codes = [a["code"] for a in anomalies]
    assert "altitude_out_of_range" in codes


def test_plausible_altitude_is_not_flagged():
    tracker = AircraftTracker()
    _, anomalies = tracker.update({"icao": "ABC123", "altitude": 35000}, received_at=0)
    assert anomalies == []


def test_invalid_squawk_is_flagged():
    tracker = AircraftTracker()
    _, anomalies = tracker.update({"icao": "ABC123", "squawk": "89A1"}, received_at=0)
    codes = [a["code"] for a in anomalies]
    assert "squawk_invalid" in codes


def test_valid_squawk_is_not_flagged():
    tracker = AircraftTracker()
    _, anomalies = tracker.update({"icao": "ABC123", "squawk": "1200"}, received_at=0)
    assert anomalies == []


def test_gradual_climb_is_not_flagged():
    tracker = AircraftTracker()
    tracker.update({"icao": "ABC123", "altitude": 10000}, received_at=0)
    # 800 ft over 4 seconds -> 12,000 ft/min... too fast; use a realistic climb instead.
    _, anomalies = tracker.update({"icao": "ABC123", "altitude": 10080}, received_at=4)
    codes = [a["code"] for a in anomalies]
    assert "altitude_rate_implausible" not in codes


def test_sudden_altitude_jump_is_flagged():
    tracker = AircraftTracker()
    tracker.update({"icao": "ABC123", "altitude": 10000}, received_at=0)
    # 45,000 ft change in 2 seconds is not physically possible.
    _, anomalies = tracker.update({"icao": "ABC123", "altitude": 55000}, received_at=2)
    codes = [a["code"] for a in anomalies]
    assert "altitude_rate_implausible" in codes


def test_altitude_rate_check_skipped_after_long_gap():
    tracker = AircraftTracker(rate_check_gap_s=120)
    tracker.update({"icao": "ABC123", "altitude": 10000}, received_at=0)
    _, anomalies = tracker.update({"icao": "ABC123", "altitude": 55000}, received_at=500)
    codes = [a["code"] for a in anomalies]
    assert "altitude_rate_implausible" not in codes


def test_position_jump_is_flagged():
    tracker = AircraftTracker()
    tracker.update({"icao": "ABC123", "lat": 37.5665, "lon": 126.9780}, received_at=0)
    # Seoul -> Paris in 2 seconds.
    _, anomalies = tracker.update({"icao": "ABC123", "lat": 48.8566, "lon": 2.3522}, received_at=2)
    codes = [a["code"] for a in anomalies]
    assert "position_jump_implausible" in codes


def test_small_position_change_is_not_flagged():
    tracker = AircraftTracker()
    tracker.update({"icao": "ABC123", "lat": 37.5665, "lon": 126.9780}, received_at=0)
    _, anomalies = tracker.update({"icao": "ABC123", "lat": 37.5700, "lon": 126.9830}, received_at=3)
    codes = [a["code"] for a in anomalies]
    assert "position_jump_implausible" not in codes


def test_speed_acceleration_is_flagged():
    tracker = AircraftTracker()
    tracker.update({"icao": "ABC123", "ground_speed": 250}, received_at=0)
    _, anomalies = tracker.update({"icao": "ABC123", "ground_speed": 500}, received_at=1)
    codes = [a["code"] for a in anomalies]
    assert "speed_rate_implausible" in codes


def test_snapshot_includes_updated_aircraft():
    tracker = AircraftTracker()
    tracker.update({"icao": "ABC123", "altitude": 35000, "callsign": "KAL123"}, received_at=0)
    snapshot = tracker.snapshot()
    assert len(snapshot) == 1
    assert snapshot[0]["icao"] == "ABC123"
    assert snapshot[0]["callsign"] == "KAL123"
    assert "_field_ts" not in snapshot[0]


def test_prune_removes_stale_aircraft():
    tracker = AircraftTracker()
    tracker.update({"icao": "ABC123", "altitude": 35000}, received_at=0)
    removed = tracker.prune(now=1000, max_age_s=300)
    assert removed == ["ABC123"]
    assert tracker.snapshot() == []
