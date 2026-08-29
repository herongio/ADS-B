from adsb_check.sbs_parser import parse_sbs_line


def test_parses_position_message():
    line = "MSG,3,1,1,ABC123,1,2026/08/29,12:00:01.000,2026/08/29,12:00:01.000,,35000,,,37.5665,126.9780,,,,,,0"
    fields = parse_sbs_line(line)
    assert fields["icao"] == "ABC123"
    assert fields["altitude"] == 35000
    assert fields["lat"] == 37.5665
    assert fields["lon"] == 126.978
    assert fields["on_ground"] is False


def test_parses_identification_message():
    line = "MSG,1,1,1,ABC123,1,2026/08/29,12:00:00.000,2026/08/29,12:00:00.000,KAL123,,,,,,,,,,,"
    fields = parse_sbs_line(line)
    assert fields["callsign"] == "KAL123"


def test_blank_line_returns_none():
    assert parse_sbs_line("") is None
    assert parse_sbs_line("   \n") is None


def test_non_msg_line_returns_none():
    assert parse_sbs_line("STA,1,1,1,ABC123,1,,,,,,,,,,,,,,,,") is None


def test_missing_icao_returns_none():
    assert parse_sbs_line("MSG,3,1,1,,1,,,,,,,,,,,,,,,,,") is None


def test_malformed_numeric_field_is_dropped_not_fatal():
    line = "MSG,3,1,1,ABC123,1,,,,,,notanumber,,,37.5,126.9,,,,,,0"
    fields = parse_sbs_line(line)
    assert fields["icao"] == "ABC123"
    assert "altitude" not in fields
    assert fields["lat"] == 37.5
