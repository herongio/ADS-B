import pytest

from adsb import fields
from adsb.altitude import from_barometric


@pytest.mark.parametrize(
    "msg,expected_ft",
    [
        ("8D40058B58C901375147EFD09357", 39000),
        ("8d484fde5803b647ecec4fcdd74f", -325),
        ("8d4845575803c647bcec2a980abc", -300),
        ("8d3424d25803d64c18ee03351f89", -275),
        ("8d4401e458058645a8ea90496290", 0),
        ("8d346355580596459cea86756acc", 25),
        ("8d346355580b064116e70a269f97", 1000),
        ("8d343386581f06318ad4fecab734", 5000),
    ],
)
def test_barometric_altitude_from_real_messages(msg, expected_ft):
    me = fields.me_payload(msg.upper())
    ac = (me >> 36) & 0xFFF
    assert from_barometric(ac) == expected_ft


def test_q_zero_is_unsupported():
    # Q bit (position 7 of 12) cleared -> Gillham encoding, not decoded.
    assert from_barometric(0b000000000000) is None
