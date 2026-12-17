"""Complete vessel assembly: hull, superstructure, deck equipment, propulsion, internals."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import srgb, step

from compartments import compartments
from deck_equipment import deck_equipment
from hull import hull
from propulsion import propulsion
from superstructure import superstructure


@step(out="../STEP/warship.step")
def warship():
    h = hull()
    h.label = "hull"
    s = superstructure()
    s.label = "superstructure"
    d = deck_equipment()
    d.label = "deck_equipment"
    p = propulsion()
    p.label = "propulsion"
    c = compartments()
    c.label = "internal_arrangement"
    return bd.Compound(children=[h, s, d, p, c], label="frigate_class_vessel")


if __name__ == "__main__":
    warship()
