# ADS-B

A Python project for working with ADS-B (Automatic Dependent Surveillance–Broadcast) data — the signals aircraft broadcast with their position, altitude, and identity.

## Overview

This repository decodes ADS-B 1090ES extended squitter messages (Mode S Downlink Format 17/18): aircraft identification, airborne position, and airborne velocity, plus the CRC parity check that flags a corrupted message. Receiving messages from actual radio hardware isn't wired up yet — for now, decoding works on raw hex messages, whether typed in by hand or captured elsewhere (e.g. from a dump1090-style receiver).

## Getting Started

### Prerequisites

- Python 3.9+
- [pytest](https://pytest.org) to run the test suite (`pip install pytest`)

### Usage

```bash
# decode messages given directly on the command line
python src/main.py 8D406B902015A678D4D220AA4BDA 8D485020994409940838175B284F

# or pipe in one hex message per line
cat messages.txt | python src/main.py

# with no input at all, it decodes a few sample messages
python src/main.py
```

Each line of output shows what was recognized in that message — callsign, altitude, ground speed, and so on. When two airborne-position messages from the same aircraft are decoded in one run (one even CPR frame, one odd), their resolved latitude/longitude is printed at the end.

You can also use it as a library:

```python
from adsb import decode

msg = decode("8D406B902015A678D4D220AA4BDA")
print(msg.icao, msg.callsign)  # 406B90 EZY85MH
```

### Running the tests

```bash
pip install pytest
pytest
```

### What's decoded

| Type Code | Report | Fields |
| --- | --- | --- |
| 1–4 | Aircraft identification | callsign, emitter category |
| 9–18 | Airborne position (barometric) | altitude, raw CPR lat/lon |
| 20–22 | Airborne position (GNSS) | altitude, raw CPR lat/lon |
| 19 | Airborne velocity | ground speed & track, or airspeed & heading; vertical rate |

Not yet covered: surface position (TC 5–8), aircraft/operational status (TC 28, 31), and the legacy 100-ft Gillham altitude encoding (Q=0) — all reasonable next steps as this grows.
