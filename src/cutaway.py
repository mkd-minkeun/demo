"""Cutaway: the vessel with the starboard shell and superstructure opened up."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step

from compartments import compartments
from deck_equipment import deck_equipment
from hull import hull
from propulsion import propulsion
from superstructure import superstructure

CUT_Y = 0.0


def _clip(shape: bd.Shape, keep_positive_y: bool = True) -> bd.Shape:
    """Keep one half of each solid in `shape`, cut on the centreline plane.

    A compound cannot be subtracted from directly, so each solid is clipped on
    its own and the survivors are regrouped.
    """
    big = 400000.0
    sign = -1.0 if keep_positive_y else 1.0
    tool = bd.Pos(0.0, sign * big / 2.0, 0.0) * bd.Box(500000.0, big, 300000.0)
    kept = []
    for solid in shape.solids():
        try:
            piece = solid - tool
        except Exception:
            continue
        if piece is not None and getattr(piece, "volume", 0.0) > 1.0:
            kept.append(piece)
    return bd.Compound(children=kept, label="clipped")


@step(out="../STEP/cutaway.step")
def cutaway():
    h = hull()
    h.label = "hull_half"
    s = superstructure()
    s.label = "superstructure_half"
    d = deck_equipment()
    d.label = "deck_equipment"
    p = propulsion()
    p.label = "propulsion"
    c = compartments()
    c.label = "internal_arrangement"

    cut_h = _clip(h)
    cut_h.label = "hull_cutaway"
    cut_s = _clip(s)
    cut_s.label = "superstructure_cutaway"

    return bd.Compound(
        children=[cut_h, cut_s, d, p, c],
        label="cutaway_vessel",
    )


if __name__ == "__main__":
    cutaway()
