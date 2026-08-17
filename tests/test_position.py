import pytest

from adsb import fields
from adsb.position import nl, resolve_pair

EVEN_MSG = "8D40058B58C901375147EFD09357"
ODD_MSG = "8D40058B58C904A87F402D3B8C59"


def _cpr(msg):
    me = fields.me_payload(msg)
    lat = (me >> 17) & 0x1FFFF
    lon = me & 0x1FFFF
    return lat, lon


def test_nl_known_points():
    assert nl(0.0) == 59
    assert nl(45.0) == 42
    assert nl(80.0) == 10
    assert nl(87.0) == 2
    assert nl(87.5) == 1


def test_resolve_pair_odd_newer():
    elat, elon = _cpr(EVEN_MSG)
    olat, olon = _cpr(ODD_MSG)
    lat, lon = resolve_pair(elat, elon, olat, olon, odd_is_newer=True)
    assert lat == pytest.approx(49.81755, abs=0.001)
    assert lon == pytest.approx(6.08442, abs=0.001)


def test_resolve_pair_even_newer():
    elat, elon = _cpr(EVEN_MSG)
    olat, olon = _cpr(ODD_MSG)
    lat, lon = resolve_pair(elat, elon, olat, olon, odd_is_newer=False)
    assert lat == pytest.approx(49.82410, abs=0.001)
    assert lon == pytest.approx(6.06785, abs=0.001)


def test_zone_mismatch_returns_none():
    # cpr_lat=8192 -> lat~66.38 (NL=23); cpr_lat=114688 -> lat~66.36 (NL=24)
    assert resolve_pair(8192, 0, 114688, 0, odd_is_newer=False) is None
