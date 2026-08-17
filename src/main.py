#!/usr/bin/env python3
"""Decode ADS-B extended squitter messages from the command line.

Usage:
    python src/main.py 8D406B902015A678D4D220AA4BDA ...
    cat messages.txt | python src/main.py
    python src/main.py            # no input -> decodes a few sample messages

Each line of input is one 28-character hex message; blank lines and
lines starting with '#' are ignored. When two airborne-position
messages from the same aircraft are decoded in one run -- one even
CPR frame, one odd -- their resolved lat/lon is printed at the end.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from adsb import decode
from adsb.message import Message, resolve_position

SAMPLE_MESSAGES = [
    "8D406B902015A678D4D220AA4BDA",  # identification: EZY85MH
    "8D40058B58C901375147EFD09357",  # airborne position, even frame
    "8D40058B58C904A87F402D3B8C59",  # airborne position, odd frame
    "8D485020994409940838175B284F",  # airborne velocity
]


def _read_messages() -> list[str]:
    if len(sys.argv) > 1:
        return sys.argv[1:]
    if not sys.stdin.isatty():
        lines = (line.strip() for line in sys.stdin)
        messages = [line for line in lines if line and not line.startswith("#")]
        if messages:
            return messages
    print("(no input given -- decoding a few sample messages)\n")
    return SAMPLE_MESSAGES


def _format(result: Message) -> str:
    parts = [f"DF{result.df}"]
    if result.icao:
        parts.append(f"ICAO {result.icao}")
    if not result.valid:
        parts.append("INVALID CRC")
    if result.callsign:
        parts.append(f"callsign {result.callsign!r}")
        if result.category:
            parts.append(result.category)
    if result.altitude_ft is not None:
        parts.append(f"altitude {result.altitude_ft} ft")
    elif result.cpr_format is not None:
        parts.append("altitude unknown (Q=0, unsupported)")
    if result.cpr_format is not None:
        parts.append(f"cpr {'odd' if result.cpr_format else 'even'} frame")
    v = result.velocity
    if v is not None:
        if v.groundspeed is not None:
            parts.append(f"groundspeed {v.groundspeed:.0f} kt")
            parts.append(f"track {v.track:.1f}\N{DEGREE SIGN}")
        if v.airspeed is not None:
            parts.append(f"{v.airspeed_type} {v.airspeed} kt")
        if v.heading is not None:
            parts.append(f"heading {v.heading:.1f}\N{DEGREE SIGN}")
        if v.vertical_rate is not None:
            parts.append(f"vertical rate {v.vertical_rate:+d} ft/min ({v.vertical_rate_source})")
    if result.note:
        parts.append(result.note)
    return "  ".join(parts)


def main() -> None:
    messages = _read_messages()
    position_frames: dict[str, dict[int, str]] = {}

    for raw in messages:
        try:
            result = decode(raw)
        except ValueError as exc:
            print(f"{raw}  ERROR: {exc}")
            continue

        print(f"{result.raw}  {_format(result)}")
        if result.icao and result.cpr_format is not None:
            position_frames.setdefault(result.icao, {})[result.cpr_format] = raw

    for icao, frames in position_frames.items():
        if 0 in frames and 1 in frames:
            resolved = resolve_position(frames[0], frames[1])
            if resolved:
                lat, lon = resolved
                print(f"\n{icao}  resolved position: {lat:.5f}, {lon:.5f}")


if __name__ == "__main__":
    main()
