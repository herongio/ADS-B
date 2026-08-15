"""Emitter category (ADS-B Type Code 1-4): what kind of thing is broadcasting.

The 3-bit category field is only meaningful alongside its Type Code
-- the same category number means something different under TC=2, 3,
or 4. Category 0 always means "no information". Set per DO-260B Table
A-2-8 / ICAO Doc 9871.
"""

from __future__ import annotations

_CATEGORIES: dict[tuple[int, int], str] = {
    # TC=4: fixed-wing aircraft, by weight/performance class
    (4, 1): "light aircraft",
    (4, 2): "medium aircraft",
    (4, 3): "medium-heavy aircraft",
    (4, 4): "high-vortex aircraft",
    (4, 5): "heavy aircraft",
    (4, 6): "high-performance aircraft",
    (4, 7): "rotorcraft",
    # TC=3: gliders, balloons, drones, and other unpowered/uncrewed craft
    (3, 1): "glider or sailplane",
    (3, 2): "lighter-than-air",
    (3, 3): "parachutist or skydiver",
    (3, 4): "ultralight or hang-glider",
    (3, 6): "unmanned aerial vehicle",
    (3, 7): "space or trans-atmospheric vehicle",
    # TC=2: ground vehicles and fixed obstacles
    (2, 1): "surface emergency vehicle",
    (2, 3): "surface service vehicle",
    (2, 4): "ground obstruction",
    (2, 5): "ground obstruction",
    (2, 6): "ground obstruction",
    (2, 7): "ground obstruction",
}


def describe(type_code: int, category: int) -> str:
    """Human-readable label for a (type_code, category) pair."""
    if category == 0:
        return "no category information"
    return _CATEGORIES.get((type_code, category), "reserved")
