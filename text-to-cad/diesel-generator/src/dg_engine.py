"""Engine core: cylinder block, crankcase, oil pan, heads, crank train, valve train.

One V16 medium-speed diesel: two banks at 60 degrees, eight cylinders per bank,
bore 200 mm, stroke 260 mm.  All geometry is bank-local and placed through the
helpers in lib.dg, so the crank axis stays at Z = 0.
"""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import srgb, step

from lib.dg import (BANK_HW, BLOCK_Z0, BORE, BORE_PITCH, COVER_Z1, CRANK_R,
                    CRANKCASE_X0, CRANKCASE_X1, CRANKCASE_Z0, CRANKCASE_Z1,
                    CROWN_Z, CX, CYL_X0, C_ALU, C_CRANK, C_DARK, C_IRON,
                    C_IRON_D, C_STEEL, DAMPER_X0, DECK_Z, HEAD_Z1, N_CYL,
                    N_MAIN, PAN_Z0, PIN_Z, ROD_L, SKID_Z0, SKID_Z1,
                    THROW_ANGLES, bank_box, bank_cyl, bank_point, cyl_x,
                    main_x, pin_global, piston_pin_z)
from lib.parts import box, cyl, tube

BLOCK_X0 = 30.0
BLOCK_X1 = 2490.0
BLOCK_L = BLOCK_X1 - BLOCK_X0


# ------------------------------------------------------------------ the block
def _bank_block(side: float):
    """Cylinder block of one bank: skirt, water jackets, deck flange."""
    body = bank_box(side, BLOCK_L, 2.0 * BANK_HW, DECK_Z - BLOCK_Z0,
                    CX, 0.0, 0.5 * (BLOCK_Z0 + DECK_Z))
    body = body - bank_box(side, BLOCK_L - 60.0, 2.0 * BANK_HW - 90.0,
                           120.0, CX, 0.0, BLOCK_Z0 + 55.0)

    for i in range(N_CYL):
        x = cyl_x(i)
        bore = bank_cyl(side, BORE / 2.0, 720.0, x, 0.0, 580.0)
        jacket = (bank_cyl(side, 134.0, 400.0, x, 0.0, 620.0)
                  - bank_cyl(side, 114.0, 400.0, x, 0.0, 620.0))
        body = body - bore - jacket

    body.label = "cylinder_block:" + ("starboard" if side > 0 else "port")
    body.color = srgb(C_IRON)

    flange = bank_box(side, BLOCK_L + 40.0, 2.0 * BANK_HW + 40.0, 46.0,
                      CX, 0.0, DECK_Z - 23.0)
    flange.label = "deck_flange"
    flange.color = srgb(C_IRON_D)

    ribs = []
    for i in range(N_CYL + 1):
        x = BLOCK_X0 + 20.0 + (BLOCK_L - 40.0) * i / N_CYL
        r = bank_box(side, 26.0, 2.0 * BANK_HW + 26.0, 300.0,
                     x, 0.0, BLOCK_Z0 + 170.0)
        r.color = srgb(C_IRON_D)
        ribs.append(r)

    return bd.Compound(children=[body, flange] + ribs,
                       label="cylinder_block:" + ("starboard" if side > 0 else "port"))


def _crankcase():
    """Crankcase: bearing saddles, side walls, inspection doors."""
    body = box(CRANKCASE_X1 - CRANKCASE_X0, 1160.0,
               CRANKCASE_Z1 - CRANKCASE_Z0,
               (CX, 0.0, 0.5 * (CRANKCASE_Z0 + CRANKCASE_Z1)))
    body = body - box(CRANKCASE_X1 - CRANKCASE_X0 - 90.0, 900.0,
                      CRANKCASE_Z1 - CRANKCASE_Z0 - 90.0,
                      (CX, 0.0, 0.5 * (CRANKCASE_Z0 + CRANKCASE_Z1) + 20.0))
    body.label = "crankcase"
    body.color = srgb(C_IRON)

    saddles = []
    for i in range(N_MAIN):
        x = main_x(i)
        s = box(120.0, 900.0, 150.0, (x, 0.0, 210.0))
        s = s - cyl(112.0, 140.0, (x, 0.0, 0.0), (0.0, 90.0, 0.0))
        s.color = srgb(C_IRON_D)
        saddles.append(s)

    doors = []
    for x in (420.0, 1260.0, 2100.0):
        for s in (-1.0, 1.0):
            d = box(420.0, 40.0, 300.0, (x, s * 570.0, 40.0))
            d.color = srgb(C_IRON_D)
            doors.append(d)

    cover = box(60.0, 1080.0, 640.0, (-30.0, 0.0, 60.0))
    cover.label = "front_gear_cover"
    cover.color = srgb(C_IRON)

    return bd.Compound(children=[body, cover] + saddles + doors, label="crankcase")


def _oil_pan():
    """Wet sump with a deep well under the rear throws."""
    pan = box(2300.0, 980.0, CRANKCASE_Z0 - PAN_Z0,
              (CX, 0.0, 0.5 * (CRANKCASE_Z0 + PAN_Z0)))
    pan = pan - box(2180.0, 860.0, 300.0, (CX, 0.0, CRANKCASE_Z0 - 190.0))
    pan.label = "oil_pan"
    pan.color = srgb(C_IRON_D)

    well = box(900.0, 700.0, 160.0, (1750.0, 0.0, PAN_Z0 - 40.0))
    well.label = "sump_well"
    well.color = srgb(C_IRON_D)

    plug = cyl(60.0, 70.0, (1750.0, 0.0, PAN_Z0 - 140.0))
    plug.color = srgb(C_STEEL)
    return bd.Compound(children=[pan, well, plug], label="oil_pan")


def _bed_frame():
    """Engine bed: longitudinal rails and cross members under the mounts."""
    parts = []
    for s in (-1.0, 1.0):
        rail = box(2700.0, 220.0, SKID_Z1 - SKID_Z0,
                   (CX - 20.0, s * 560.0, 0.5 * (SKID_Z0 + SKID_Z1)))
        rail.label = "bed_rail:" + ("starboard" if s > 0 else "port")
        rail.color = srgb(C_DARK)
        parts.append(rail)
    for i in range(6):
        x = 120.0 + 480.0 * i
        c = box(180.0, 1120.0, 70.0, (x, 0.0, SKID_Z0 + 35.0))
        c.color = srgb(C_DARK)
        parts.append(c)
    return bd.Compound(children=parts, label="bed_frame")


# ------------------------------------------------------------- heads and covers
def _head(side: float, i: int):
    x = cyl_x(i)
    h = bank_box(side, 286.0, 430.0, HEAD_Z1 - DECK_Z, x, 0.0,
                 0.5 * (DECK_Z + HEAD_Z1))
    for dx in (-72.0, 72.0):
        h = h - bank_box(side, 56.0, 470.0, 56.0, x + dx, 0.0, DECK_Z + 92.0)
    h = h - bank_cyl(side, 20.0, 260.0, x, 0.0, DECK_Z + 90.0)
    h.label = f"cylinder_head:{i + 1}"
    h.color = srgb(C_IRON)

    cover = bank_box(side, 250.0, 380.0, COVER_Z1 - HEAD_Z1, x, 0.0,
                     0.5 * (HEAD_Z1 + COVER_Z1))
    cover = cover - bank_box(side, 210.0, 340.0, 40.0, x, 0.0, COVER_Z1 - 20.0)
    cover.label = f"valve_cover:{i + 1}"
    cover.color = srgb(C_ALU)

    breather = bank_cyl(side, 34.0, 90.0, x - 90.0, 0.0, COVER_Z1 + 40.0)
    breather.color = srgb(C_DARK)
    return bd.Compound(children=[h, cover, breather],
                       label=f"head_assembly:{i + 1}:"
                             + ("starboard" if side > 0 else "port"))


# ---------------------------------------------------------------- crank train
def _crankshaft():
    """Nine main journals, eight crank pins, disc webs, front damper."""
    parts = []
    for i in range(N_MAIN):
        j = cyl(96.0, 118.0, (main_x(i), 0.0, 0.0), (0.0, 90.0, 0.0))
        j.label = f"main_journal:{i + 1}"
        j.color = srgb(C_CRANK)
        parts.append(j)

    for i in range(N_CYL):
        x = cyl_x(i)
        px, py, pz = pin_global(x, THROW_ANGLES[i])
        p = cyl(82.0, 112.0, (px, py, pz), (0.0, 90.0, 0.0))
        p.label = f"crank_pin:{i + 1}"
        p.color = srgb(C_CRANK)
        parts.append(p)

        for s in (-1.0, 1.0):
            w = cyl(206.0, 44.0, (x + s * 76.0, 0.0, 0.0), (0.0, 90.0, 0.0))
            w.label = f"crank_web:{i + 1}"
            w.color = srgb(C_CRANK)
            parts.append(w)

    damper = cyl(232.0, 118.0, (DAMPER_X0 + 60.0, 0.0, 0.0), (0.0, 90.0, 0.0))
    damper.label = "torsional_damper"
    damper.color = srgb(C_DARK)
    parts.append(damper)

    hub = cyl(78.0, 150.0, (DAMPER_X0 + 190.0, 0.0, 0.0), (0.0, 90.0, 0.0))
    hub.color = srgb(C_STEEL)
    parts.append(hub)

    return bd.Compound(children=parts, label="crankshaft")


def _rod(side: float, i: int):
    """Connecting rod: big end, shank, small end."""
    x = cyl_x(i)
    theta = THROW_ANGLES[i]
    pin = pin_global(x, theta)
    pin_z = piston_pin_z(side, theta)
    small = bank_point(side, x, 0.0, pin_z)

    big = cyl(118.0, 116.0, pin, (0.0, 90.0, 0.0))
    big.label = "big_end"
    big.color = srgb(C_STEEL)

    shank = tube(pin, small, 104.0)
    shank.color = srgb(C_STEEL)

    small_end = cyl(74.0, 96.0, small, (0.0, 90.0, 0.0))
    small_end.label = "small_end"
    small_end.color = srgb(C_STEEL)

    return bd.Compound(children=[big, shank, small_end],
                       label=f"connecting_rod:{i + 1}:"
                             + ("starboard" if side > 0 else "port"))


def _piston(side: float, i: int):
    """Piston: crown, ring belt, skirt."""
    x = cyl_x(i)
    theta = THROW_ANGLES[i]
    pin_z = piston_pin_z(side, theta)
    crown_top = pin_z + 115.0

    crown = bank_cyl(side, 99.0, 72.0, x, 0.0, crown_top - 36.0)
    crown.label = "piston_crown"
    crown.color = srgb(C_ALU)

    belt = bank_cyl(side, 97.0, 54.0, x, 0.0, crown_top - 99.0)
    belt.color = srgb(C_DARK)

    skirt = bank_cyl(side, 94.0, 96.0, x, 0.0, crown_top - 174.0)
    skirt.label = "piston_skirt"
    skirt.color = srgb(C_ALU)

    pin_boss = bank_cyl(side, 40.0, 150.0, x, 0.0, pin_z)
    pin_boss.color = srgb(C_STEEL)

    return bd.Compound(children=[crown, belt, skirt, pin_boss],
                       label=f"piston:{i + 1}:"
                             + ("starboard" if side > 0 else "port"))


# --------------------------------------------------------------- valve train
def _valve_train(side: float):
    """Camshaft with eight lobes, pushrods, rocker shaft and rockers."""
    parts = []
    cam_y, cam_z = 196.0, 402.0

    shaft = bank_cyl(side, 44.0, BLOCK_L - 40.0, CX, cam_y, cam_z)
    shaft = bank_at_x(side, CX, cam_y, cam_z) * bd.Cylinder(44.0, BLOCK_L - 40.0,
                                                            rotation=(0.0, 90.0, 0.0))
    shaft.label = "camshaft"
    shaft.color = srgb(C_CRANK)
    parts.append(shaft)

    for i in range(N_CYL):
        x = cyl_x(i)
        lobe = bank_at_x(side, x, cam_y, cam_z) * bd.Cylinder(66.0, 34.0,
                                                              rotation=(0.0, 90.0, 0.0))
        lobe.label = f"cam_lobe:{i + 1}"
        lobe.color = srgb(C_CRANK)
        parts.append(lobe)

        for k, dy in enumerate((-58.0, 58.0)):
            p1 = bank_point(side, x + dy * 0.55, 150.0, 470.0)
            p2 = bank_point(side, x + dy, 44.0, 1044.0)
            pr = tube(p1, p2, 30.0)
            pr.color = srgb(C_STEEL)
            parts.append(pr)

        rocker = bank_at_x(side, x, 0.0, 1078.0) * bd.Box(210.0, 300.0, 34.0)
        rocker.label = f"rocker_arm:{i + 1}"
        rocker.color = srgb(C_STEEL)
        parts.append(rocker)

    rocker_shaft = bank_at_x(side, CX, 0.0, 1078.0) * bd.Cylinder(
        26.0, BLOCK_L - 60.0, rotation=(0.0, 90.0, 0.0))
    rocker_shaft.label = "rocker_shaft"
    rocker_shaft.color = srgb(C_STEEL)
    parts.append(rocker_shaft)

    return bd.Compound(children=parts,
                       label="valve_train:" + ("starboard" if side > 0 else "port"))


def bank_at_x(side: float, x: float, y: float, z: float) -> bd.Location:
    """Bank-local location with the local X axis kept along the crank axis."""
    from lib.dg import bank_at
    return bank_at(side, x, y, z)


# ------------------------------------------------- flywheel housing and coupling
def _flywheel_train():
    parts = []

    housing = cyl(486.0, 150.0, (2595.0, 0.0, 0.0), (0.0, 90.0, 0.0))
    housing = housing - cyl(430.0, 170.0, (2595.0, 0.0, 0.0), (0.0, 90.0, 0.0))
    housing.label = "flywheel_housing"
    housing.color = srgb(C_IRON)
    parts.append(housing)

    plate = cyl(500.0, 26.0, (2528.0, 0.0, 0.0), (0.0, 90.0, 0.0))
    plate.color = srgb(C_IRON_D)
    parts.append(plate)

    flywheel = cyl(420.0, 62.0, (2726.0, 0.0, 0.0), (0.0, 90.0, 0.0))
    flywheel.label = "flywheel"
    flywheel.color = srgb(C_CRANK)
    parts.append(flywheel)

    ring_gear = cyl(436.0, 44.0, (2700.0, 0.0, 0.0), (0.0, 90.0, 0.0))
    ring_gear = ring_gear - cyl(400.0, 60.0, (2700.0, 0.0, 0.0), (0.0, 90.0, 0.0))
    ring_gear.label = "ring_gear"
    ring_gear.color = srgb(C_DARK)
    parts.append(ring_gear)

    hub = cyl(150.0, 120.0, (2860.0, 0.0, 0.0), (0.0, 90.0, 0.0))
    hub.color = srgb(C_STEEL)
    parts.append(hub)

    coupling = cyl(196.0, 108.0, (2952.0, 0.0, 0.0), (0.0, 90.0, 0.0))
    coupling = coupling - cyl(60.0, 120.0, (2952.0, 0.0, 0.0), (0.0, 90.0, 0.0))
    coupling.label = "coupling"
    coupling.color = srgb(C_STEEL)
    parts.append(coupling)

    return bd.Compound(children=parts, label="flywheel_and_coupling")


@step(out="../STEP/dg_engine.step")
def dg_engine():
    children = [_crankcase(), _oil_pan(), _bed_frame(), _crankshaft(),
                _flywheel_train()]
    for side in (1.0, -1.0):
        children.append(_bank_block(side))
        children.append(_valve_train(side))
        for i in range(N_CYL):
            children.append(_head(side, i))
            children.append(_rod(side, i))
            children.append(_piston(side, i))
    return bd.Compound(children=children, label="diesel_engine")


if __name__ == "__main__":
    dg_engine()
