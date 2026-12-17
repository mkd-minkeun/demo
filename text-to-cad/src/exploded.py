"""Exploded assembly: subsystems separated along the vessel's axes."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step

from compartments import compartments
from deck_equipment import deck_equipment
from hull import hull
from propulsion import propulsion
from superstructure import superstructure


@step(out="../STEP/exploded.step")
def exploded():
    h = hull()
    h.label = "hull"
    h = h.moved(bd.Location((0.0, 0.0, -14000.0)))

    c = compartments()
    c.label = "internal_arrangement"
    c = c.moved(bd.Location((0.0, 0.0, 0.0)))

    s = superstructure()
    s.label = "superstructure"
    s = s.moved(bd.Location((0.0, 0.0, 16000.0)))

    d = deck_equipment()
    d.label = "deck_equipment"
    d = d.moved(bd.Location((0.0, 0.0, 26000.0)))

    p = propulsion()
    p.label = "propulsion"
    p = p.moved(bd.Location((-34000.0, 0.0, -20000.0)))

    return bd.Compound(
        children=[h, c, s, d, p],
        label="exploded_vessel",
    )


if __name__ == "__main__":
    exploded()
