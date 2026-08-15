import pytest

from adsb import fields
from adsb.velocity import decode


def _me(msg):
    return fields.me_payload(msg.upper())


def test_subtype1_ground_speed():
    v = decode(_me("8D485020994409940838175B284F"))
    assert v.subtype == 1
    assert v.groundspeed == pytest.approx(159, abs=1)
    assert v.track == pytest.approx(182.88, abs=0.1)
    assert v.vertical_rate == -832
    assert v.vertical_rate_source == "GNSS"
    assert v.geo_minus_baro == 550


def test_subtype3_airspeed_tas():
    v = decode(_me("8DA05F219B06B6AF189400CBC33F"))
    assert v.subtype == 3
    assert v.airspeed == 375
    assert v.airspeed_type == "TAS"
    assert v.heading == pytest.approx(243.98, abs=0.1)
    assert v.vertical_rate == -2304


def test_subtype3_zero_heading_regression():
    v = decode(_me("8D4841409B04000CA04400000000"))
    assert v.airspeed == 100
    assert v.airspeed_type == "IAS"
    assert v.heading == 0.0
    assert v.vertical_rate == 1024
    assert v.vertical_rate_source == "GNSS"


@pytest.mark.parametrize(
    "msg,expected_vr",
    [
        ("8d3461cf9908388930080f948ea1", 64),
        ("8d3461cf9908558e100c1071eb67", 128),
        ("8d3461cf99085a8f10400f80e6ac", 960),
        ("8d394c0f990c4932780838866883", -64),
    ],
)
def test_vertical_rate_corpus(msg, expected_vr):
    assert decode(_me(msg)).vertical_rate == expected_vr
