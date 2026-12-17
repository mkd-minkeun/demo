"""Submarine-specific items: resilient mounts, hull penetration, engine room staging.

These are the features that separate a submarine diesel generator set from an
ordinary industrial one: the machine floats on laminated resilient mounts and the
exhaust leaves through a watertight hull penetration.

The acoustic enclosure is a separate, lower-priority item in `dg_enclosure.py`,
and the engine room walkways in `dg_staging` belong to the compartment rather
than to the set.
"""

from __future__ import annotations

import math

from cadgen import build123d as bd
from cadgen import srgb, step

from lib.dg import C_DARK, C_GRATING, C_IRON_D, C_RUBBER, C_STEEL, MOUNT_Z0, MOUNT_Z1
from lib.parts import box, cyl, railing_x

SET_X0 = -300.0
SET_X1 = 4500.0
SET_Y = 950.0

EXH_X = 1500.0
EXH_Z = 1450.0
EXH_Y = -880.0


def _mount(x: float, side: float):
    """Laminated resilient mount: steel plates with a rubber core between them."""
    parts = []

    base = box(300.0, 300.0, 40.0, (x, side * 560.0, MOUNT_Z0 + 20.0))
    base.label = "mount_base_plate"
    base.color = srgb(C_STEEL)
    parts.append(base)

    for i in range(2):
        plate = box(280.0, 280.0, 14.0,
                    (x, side * 560.0, MOUNT_Z0 + 48.0 + 42.0 * i))
        plate.color = srgb(C_STEEL)
        parts.append(plate)

    rubber = box(260.0, 260.0, 70.0, (x, side * 560.0, MOUNT_Z0 + 75.0))
    rubber.label = "resilient_element"
    rubber.color = srgb(C_RUBBER)
    parts.append(rubber)

    cap = box(300.0, 300.0, 30.0, (x, side * 560.0, MOUNT_Z1 - 15.0))
    cap.label = "mount_cap"
    cap.color = srgb(C_STEEL)
    parts.append(cap)

    return bd.Compound(children=parts,
                       label="resilient_mount:"
                             + ("starboard" if side > 0 else "port"))


def _mounts():
    """Eight mounts, four per side, under the engine bed."""
    parts = []
    for side in (-1.0, 1.0):
        for x in (140.0, 900.0, 1660.0, 2380.0):
            parts.append(_mount(x, side))
    return bd.Compound(children=parts, label="anti_vibration_mounts")


def _hull_penetration():
    """Watertight exhaust penetration on the port side with a cofferdam ring."""
    parts = []

    flange = cyl(330.0, 60.0, (EXH_X, EXH_Y + 30.0, EXH_Z), (90.0, 0.0, 0.0))
    flange.label = "hull_penetration_flange"
    flange.color = srgb(C_STEEL)
    parts.append(flange)

    ring = cyl(300.0, 90.0, (EXH_X, EXH_Y + 105.0, EXH_Z), (90.0, 0.0, 0.0))
    ring = ring - cyl(258.0, 110.0, (EXH_X, EXH_Y + 105.0, EXH_Z),
                      (90.0, 0.0, 0.0))
    ring.color = srgb(C_IRON_D)
    parts.append(ring)

    for i in range(8):
        a = math.radians(45.0 * i)
        bolt = cyl(22.0, 40.0,
                   (EXH_X + 300.0 * math.cos(a), EXH_Y + 40.0,
                    EXH_Z + 300.0 * math.sin(a)), (90.0, 0.0, 0.0))
        bolt.color = srgb(C_DARK)
        parts.append(bolt)

    return bd.Compound(children=parts, label="hull_penetration")


def _staging():
    """Engine room walkways along both sides with handrails and legs."""
    parts = []

    for s in (-1.0, 1.0):
        y = s * (SET_Y + 330.0)
        deck = box(SET_X1 - SET_X0, 460.0, 60.0,
                   (0.5 * (SET_X0 + SET_X1), y, -560.0))
        deck.label = "maintenance_platform"
        deck.color = srgb(C_GRATING)
        parts.append(deck)

        for x in (SET_X0 + 120.0, 1150.0, 2600.0, SET_X1 - 120.0):
            leg = box(90.0, 90.0, 300.0, (x, y, -740.0))
            leg.color = srgb(C_DARK)
            parts.append(leg)

        parts.append(railing_x(SET_X0 + 80.0, SET_X1 - 80.0,
                               s * (SET_Y + 540.0), -530.0,
                               height=1000.0, spacing=900.0))

    return bd.Compound(children=parts, label="engine_room_staging")


@step(out="../STEP/dg_mounting.step")
def dg_mounting():
    """Resilient mounts and the watertight exhaust penetration."""
    return bd.Compound(
        children=[_mounts(), _hull_penetration()],
        label="submarine_installation",
    )


@step(out="../STEP/dg_staging.step")
def dg_staging():
    """Engine room walkways and handrails, a room fitting outside the set."""
    return _staging()


if __name__ == "__main__":
    dg_mounting()
    dg_staging()
