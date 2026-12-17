"""LNG fuel tank assembly - shipboard IMO Type C fuel gas tank, cutaway demo model."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step, stl

from lib import tank_parts as tp


@step(out="../STEP/lng_fuel_tank.step")
@stl(out="../STL/lng_fuel_tank.stl")
def lng_fuel_tank():
    return tp.build(cutaway=True)


if __name__ == "__main__":
    lng_fuel_tank()
