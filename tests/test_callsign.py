from adsb import fields
from adsb.callsign import decode


def test_decode_from_known_message():
    msg = "8D406B902015A678D4D220AA4BDA"
    payload = fields.me_payload(msg) & ((1 << 48) - 1)
    assert decode(payload) == "EZY85MH"


def test_trailing_spaces_are_stripped():
    # 'A' 'B' ' ' ' ' ' ' ' ' ' ' ' ' packed 6 bits each, MSB-first.
    values = [1, 2, 32, 32, 32, 32, 32, 32]
    payload = 0
    for v in values:
        payload = (payload << 6) | v
    assert decode(payload) == "AB"
