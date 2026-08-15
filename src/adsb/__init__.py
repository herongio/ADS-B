"""Tools for decoding ADS-B (1090ES) extended squitter messages.

The entry point is :func:`adsb.message.decode`, which takes a 28
hex-character (112-bit) Mode S message and returns a
:class:`~adsb.message.Message` with whatever fields that message
type carries -- identification, position, or velocity.
"""

from .message import Message, decode

__all__ = ["Message", "decode"]
