"""Superstructure: multi-level deckhouse, panoramic bridge, integrated mast, funnel."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import srgb, step

from lib.params import (C_DARK, C_GLASS, C_HAZE, C_HAZE_D, C_STEEL, C_WHITE)
from lib.parts import (box, cyl, dome, ladder, panel, railing_x, railing_y,
                       ring_platform, stair, taper_box, tube, vent)

DECK_BASE = 6550.0

# Deckhouse levels (x extents, half breadth, z range)
DH1 = dict(x1=32000.0, x2=-22000.0, hw1=6900.0, hw2=6600.0,
           z0=DECK_BASE, z1=11600.0)
DH2 = dict(x1=30500.0, x2=-7000.0, hw1=6150.0, hw2=5900.0,
           z0=11600.0, z1=14900.0)
BR = dict(x1=29500.0, x2=4500.0, hw1=5450.0, hw2=5200.0,
          z0=14900.0, z1=18300.0)
HANGAR = dict(x1=-24000.0, x2=-47500.0, hw1=6300.0, hw2=6100.0,
              z0=DECK_BASE, z1=12300.0)

MAST_X = 14500.0
MAST_Z0 = 18300.0
MAST_Z1 = 28500.0
FUNNEL_X = 1500.0


def _level(d, label, color):
    cx = 0.5 * (d["x1"] + d["x2"])
    length = abs(d["x1"] - d["x2"])
    body = taper_box(length, 2.0 * d["hw1"], length, 2.0 * d["hw2"],
                     d["z1"] - d["z0"], at=(cx, 0.0, d["z0"]))
    body.label = label
    body.color = srgb(color)
    return body


def _bridge_windows():
    """Panoramic glazing: raked front screen plus side bands."""
    parts = []
    front = box(120.0, 9800.0, 1250.0, (BR["x1"] - 30.0, 0.0, 17150.0))
    front.label = "bridge_window:forward"
    front.color = srgb(C_GLASS)
    parts.append(front)
    for s in (-1.0, 1.0):
        side = box(21500.0, 120.0, 1150.0,
                   (0.5 * (BR["x1"] + BR["x2"]) + 1200.0, s * (BR["hw1"] - 40.0),
                    17100.0))
        side.label = f"bridge_window:{'starboard' if s > 0 else 'port'}"
        side.color = srgb(C_GLASS)
        parts.append(side)
    for x in (26000.0, 20000.0, 14000.0, 8000.0):
        mull = box(180.0, 160.0, 1350.0, (x, 0.0, 17150.0))
        mull.color = srgb(C_HAZE_D)
        parts.append(mull)
    return bd.Compound(children=parts, label="bridge_glazing")


def _bridge_wings():
    parts = []
    for s in (-1.0, 1.0):
        w = box(19000.0, 2400.0, 260.0,
                (18500.0, s * 6500.0, BR["z0"] + 130.0))
        w.label = f"bridge_wing:{'starboard' if s > 0 else 'port'}"
        w.color = srgb(C_HAZE_D)
        parts.append(w)
        parts.append(railing_y(s * 5400.0, s * 7600.0, 28000.0, BR["z0"] + 260.0,
                               1000.0))
        parts.append(railing_y(s * 5400.0, s * 7600.0, 9000.0, BR["z0"] + 260.0,
                               1000.0))
        parts.append(railing_x(9000.0, 28000.0, s * 7600.0, BR["z0"] + 260.0,
                               1000.0))
    return bd.Compound(children=parts, label="bridge_wings")


def _mast():
    """Integrated mast: tapered tower, AESA panels, nav radar, domes, yardarms."""
    parts = []

    tower = taper_box(3400.0, 2800.0, 1500.0, 1300.0, MAST_Z1 - MAST_Z0,
                      at=(MAST_X, 0.0, MAST_Z0))
    tower.label = "integrated_mast"
    tower.color = srgb(C_HAZE)
    parts.append(tower)

    # Four fixed AESA faces around the mast head
    for i, (dx, dy, rz) in enumerate(((1500.0, 0.0, 90.0), (-1500.0, 0.0, 90.0),
                                      (0.0, 1150.0, 0.0), (0.0, -1150.0, 0.0))):
        p = panel(3400.0, 120.0, 2600.0,
                  (MAST_X + dx, dy, 24800.0), (0.0, 0.0, rz))
        p.label = f"aesa_panel:{i + 1}"
        p.color = srgb(C_DARK)
        parts.append(p)
        frame = panel(3600.0, 90.0, 2800.0,
                      (MAST_X + dx * 0.96, dy * 0.96, 24800.0), (0.0, 0.0, rz))
        frame.color = srgb(C_HAZE_D)
        parts.append(frame)

    # Platforms and railings
    for z in (21300.0, 24000.0):
        plat = ring_platform((MAST_X, 0.0, z), 3000.0, 1200.0, 110.0)
        plat.color = srgb(C_HAZE_D)
        parts.append(plat)

    # Navigation radar: open array on a pedestal
    parts.append(cyl(360.0, 900.0, (MAST_X, 0.0, MAST_Z1 + 450.0)))
    nav = panel(2600.0, 140.0, 420.0, (MAST_X, 0.0, MAST_Z1 + 1150.0),
                (0.0, 0.0, 90.0))
    nav.label = "navigation_radar"
    nav.color = srgb(C_WHITE)
    parts.append(nav)

    # Yardarms with whip antennas
    for z, span in ((22400.0, 5200.0), (25600.0, 4200.0)):
        arm = box(180.0, span, 180.0, (MAST_X, 0.0, z))
        arm.color = srgb(C_STEEL)
        parts.append(arm)
        for s in (-1.0, 1.0):
            parts.append(tube((MAST_X, s * span / 2.0, z),
                              (MAST_X, s * span / 2.0, z + 1900.0), 70.0))

    # Satcom domes on the mast head
    for s in (-1.0, 1.0):
        d = dome((MAST_X, s * 700.0, MAST_Z1 - 900.0), 620.0, 260.0)
        d.label = f"satcom:{'starboard' if s > 0 else 'port'}"
        d.color = srgb(C_WHITE)
        parts.append(d)

    # Electronic sensor housings
    for s in (-1.0, 1.0):
        h = box(900.0, 700.0, 1100.0, (MAST_X + 900.0, s * 900.0, 20500.0))
        h.color = srgb(C_DARK)
        parts.append(h)

    return bd.Compound(children=parts, label="mast_systems")


def _funnel():
    """Twin-uptake funnel with raked casing and exhaust caps."""
    parts = []
    body = taper_box(6200.0, 7400.0, 5000.0, 6000.0, 5800.0,
                     at=(FUNNEL_X, 0.0, DH1["z1"]))
    body.label = "funnel_casing"
    body.color = srgb(C_HAZE)
    parts.append(body)

    for s in (-1.0, 1.0):
        up = taper_box(2200.0, 1900.0, 2000.0, 1700.0, 1500.0,
                       at=(FUNNEL_X - 200.0, s * 1500.0, DH1["z1"] + 5800.0))
        up.color = srgb(C_DARK)
        parts.append(up)
        cap = box(2100.0, 1800.0, 160.0,
                  (FUNNEL_X - 200.0, s * 1500.0, DH1["z1"] + 7380.0))
        cap.color = srgb(C_DARK)
        parts.append(cap)

    # Exhaust uptakes visible above the casing
    for s in (-1.0, 1.0):
        parts.append(cyl(420.0, 900.0, (FUNNEL_X + 2200.0, s * 1200.0,
                                        DH1["z1"] + 6100.0)))

    # Intake grilles on the casing sides
    for s in (-1.0, 1.0):
        g = box(3800.0, 120.0, 2200.0, (FUNNEL_X, s * 3650.0, DH1["z1"] + 2600.0))
        g.color = srgb(C_DARK)
        parts.append(g)

    parts.append(ring_platform((FUNNEL_X, 0.0, DH1["z1"] + 4300.0), 3900.0,
                               2700.0, 100.0))
    return bd.Compound(children=parts, label="funnel")


def _hangar():
    parts = []
    door = box(120.0, 9200.0, 4600.0, (HANGAR["x2"] + 60.0, 0.0, 9400.0))
    door.label = "hangar_door"
    door.color = srgb(C_HAZE_D)
    parts.append(door)
    for i in range(-2, 3):
        parts.append(box(90.0, 90.0, 4600.0,
                         (HANGAR["x2"] + 20.0, i * 1900.0, 9400.0)))
    parts.append(box(2600.0, 9800.0, 260.0,
                     (HANGAR["x2"] - 1200.0, 0.0, HANGAR["z1"] + 130.0)))
    return bd.Compound(children=parts, label="hangar_details")


def _deck_access():
    """Ladders and stairs linking the deckhouse levels."""
    parts = []
    for s in (-1.0, 1.0):
        parts.append(ladder((26000.0, s * 7000.0, DECK_BASE), 5050.0, 700.0,
                            (0.0, 0.0, 0.0)))
        parts.append(stair((18000.0, s * 6200.0, DH1["z1"]), 3400.0, 3300.0,
                           1000.0))
        parts.append(stair((9000.0, s * 5500.0, DH2["z1"]), 3000.0, 3400.0,
                           1000.0))
    for s in (-1.0, 1.0):
        parts.append(railing_x(-21000.0, 31000.0, s * 6850.0, DH1["z1"] + 60.0,
                               1000.0, 4200.0))
    return bd.Compound(children=parts, label="deck_access")


@step(out="../STEP/superstructure.step")
def superstructure():
    levels = [
        _level(DH1, "deckhouse_level_1", C_HAZE),
        _level(DH2, "deckhouse_level_2", C_HAZE),
        _level(BR, "bridge_structure", C_HAZE),
        _level(HANGAR, "hangar", C_HAZE),
    ]
    return bd.Compound(
        children=levels + [
            _bridge_windows(),
            _bridge_wings(),
            _mast(),
            _funnel(),
            _hangar(),
            _deck_access(),
        ],
        label="superstructure",
    )


if __name__ == "__main__":
    superstructure()
