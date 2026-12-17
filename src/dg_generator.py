"""Direct-coupled generator: alternator frame, end shields, terminal box, bed.

The alternator is bolted to the engine's flywheel housing through the flexible
coupling, so its shaft centreline is the crank axis (Z = 0).
"""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import srgb, step

from lib.dg import (C_ALU, C_DARK, C_IRON, C_IRON_D, C_STEEL, C_YELLOW,
                    GEN_X0, GEN_X1)
from lib.parts import box, cyl, tube

GEN_R = 520.0
GEN_CX = 0.5 * (GEN_X0 + GEN_X1)


def _frame():
    """Stator frame with cooling ribs and the four mounting feet."""
    body = cyl(GEN_R, GEN_X1 - GEN_X0 - 260.0, (GEN_CX, 0.0, 0.0),
               (0.0, 90.0, 0.0))
    body.label = "alternator_frame"
    body.color = srgb(C_YELLOW)

    ribs = []
    for i in range(11):
        x = GEN_X0 + 150.0 + (GEN_X1 - GEN_X0 - 300.0) * i / 10.0
        r = cyl(GEN_R + 26.0, 34.0, (x, 0.0, 0.0), (0.0, 90.0, 0.0))
        r.color = srgb(C_YELLOW)
        ribs.append(r)

    feet = []
    for s in (-1.0, 1.0):
        for x in (GEN_X0 + 300.0, GEN_X1 - 300.0):
            f = box(240.0, 200.0, 260.0, (x, s * 470.0, -GEN_R + 30.0))
            f.label = "generator_foot"
            f.color = srgb(C_IRON_D)
            feet.append(f)

    return bd.Compound(children=[body] + ribs + feet, label="alternator_frame")


def _end_shields():
    """Drive-end and non-drive-end shields plus the shaft and fan."""
    parts = []

    de = cyl(GEN_R - 30.0, 130.0, (GEN_X0 + 70.0, 0.0, 0.0), (0.0, 90.0, 0.0))
    de.label = "drive_end_shield"
    de.color = srgb(C_IRON)
    parts.append(de)

    nde = cyl(GEN_R - 30.0, 130.0, (GEN_X1 - 70.0, 0.0, 0.0), (0.0, 90.0, 0.0))
    nde.label = "non_drive_end_shield"
    nde.color = srgb(C_IRON)
    parts.append(nde)

    shaft = cyl(88.0, 260.0, (GEN_X0 + 90.0, 0.0, 0.0), (0.0, 90.0, 0.0))
    shaft.label = "generator_shaft"
    shaft.color = srgb(C_STEEL)
    parts.append(shaft)

    for i in range(9):
        a = 40.0 * i
        blade = bd.Pos(GEN_X1 - 190.0, 0.0, 0.0) * bd.Box(
            30.0, 340.0, 60.0).rotate(bd.Axis.X, a)
        blade.color = srgb(C_DARK)
        parts.append(blade)

    return bd.Compound(children=parts, label="end_shields")


def _terminal_box():
    """Main terminal box with cable glands on top of the frame."""
    parts = []

    body = box(520.0, 380.0, 300.0, (GEN_CX + 120.0, -300.0, GEN_R + 60.0))
    body.label = "terminal_box"
    body.color = srgb(C_IRON_D)
    parts.append(body)

    lid = box(540.0, 400.0, 40.0, (GEN_CX + 120.0, -300.0, GEN_R + 230.0))
    lid.color = srgb(C_IRON)
    parts.append(lid)

    for i in range(4):
        g = cyl(38.0, 90.0, (GEN_CX - 60.0 + 90.0 * i, -300.0, GEN_R + 280.0))
        g.color = srgb(C_STEEL)
        parts.append(g)

    return bd.Compound(children=parts, label="terminal_box")


def _cooling():
    """Air-to-water cooler shell on the frame and its water connections."""
    parts = []

    cooler = box(700.0, 300.0, 420.0, (GEN_CX - 260.0, 420.0, GEN_R - 60.0))
    cooler.label = "generator_air_cooler"
    cooler.color = srgb(C_ALU)
    parts.append(cooler)

    for s in (-1.0, 1.0):
        parts.append(tube((GEN_CX - 260.0, 420.0, GEN_R + 150.0),
                          (GEN_CX - 260.0, s * 120.0, GEN_R + 260.0), 66.0))

    return bd.Compound(children=parts, label="generator_cooling")


def _generator_bed():
    """Skid under the alternator feet."""
    parts = []
    for s in (-1.0, 1.0):
        rail = box(GEN_X1 - GEN_X0 - 200.0, 200.0, 120.0,
                   (GEN_CX, s * 470.0, -GEN_R - 70.0))
        rail.color = srgb(C_DARK)
        parts.append(rail)
    for x in (GEN_X0 + 260.0, GEN_CX, GEN_X1 - 260.0):
        parts.append(box(160.0, 1000.0, 90.0, (x, 0.0, -GEN_R - 70.0)))
    return bd.Compound(children=parts, label="generator_bed")


@step(out="../STEP/dg_generator.step")
def dg_generator():
    return bd.Compound(
        children=[_frame(), _end_shields(), _terminal_box(), _cooling(),
                  _generator_bed()],
        label="generator",
    )


if __name__ == "__main__":
    dg_generator()
