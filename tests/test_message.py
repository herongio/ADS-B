import pytest

from adsb import decode
from adsb.message import resolve_position


def test_identification_message():
    m = decode("8D406B902015A678D4D220AA4BDA")
    assert m.df == 17
    assert m.valid is True
    assert m.icao == "406B90"
    assert m.type_code == 4
    assert m.callsign == "EZY85MH"


def test_airborne_position_message():
    m = decode("8D40058B58C901375147EFD09357")
    assert m.icao == "40058B"
    assert m.altitude_ft == 39000
    assert m.cpr_format == 0
    assert m.cpr_lat is not None and m.cpr_lon is not None


def test_airborne_velocity_message():
    m = decode("8D485020994409940838175B284F")
    assert m.type_code == 19
    assert m.velocity is not None
    assert m.velocity.groundspeed == pytest.approx(159, abs=1)


def test_invalid_crc_is_flagged():
    m = decode("8D406B902115A678D4D220AA4BDA")
    assert m.valid is False
    assert m.icao == "406B90"  # still extracted -- only parity failed
    assert m.callsign is None  # not decoded past the CRC failure


def test_short_message_is_rejected():
    # 14 hex chars = 56-bit short message; only 112-bit squitters are read.
    with pytest.raises(ValueError):
        decode("5D3C6672A1E09C")


def test_resolve_position_from_pair():
    even = "8D40058B58C901375147EFD09357"
    odd = "8D40058B58C904A87F402D3B8C59"
    lat, lon = resolve_position(even, odd)
    assert lat == pytest.approx(49.81755, abs=0.001)
    assert lon == pytest.approx(6.08442, abs=0.001)


def test_resolve_position_rejects_two_of_the_same_frame():
    with pytest.raises(ValueError):
        resolve_position(
            "8D40058B58C901375147EFD09357", "8D40058B58C901375147EFD09357"
        )
