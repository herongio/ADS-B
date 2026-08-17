from adsb import crc


def test_valid_message_has_zero_remainder():
    assert crc.remainder("8D406B902015A678D4D220AA4BDA") == 0
    assert crc.is_valid("8D406B902015A678D4D220AA4BDA") is True


def test_corrupted_message_is_invalid():
    # Flip one hex digit deep inside the ME field.
    corrupted = "8D406B902115A678D4D220AA4BDA"
    assert crc.is_valid(corrupted) is False
