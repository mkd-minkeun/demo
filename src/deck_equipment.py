"""Deck equipment: gun turret, VLS, boats and davits, ground tackle, flight deck."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import srgb, step

from lib.params import (C_BLACK, C_DARK, C_DECK, C_HAZE, C_HAZE_D, C_ORANGE,
                        C_RED, C_STEEL, C_WHITE, C_YELLOW, HALF_L)
from lib.parts import (bollard, box, cyl, hatch, ladder, panel, railing_edge,
                       railing_x, railing_y, tube, vent)
from lib.shapes import deck_z, half_beam

GUN_X = 43500.0
VLS_X = 34500.0
BOAT_X = -3000.0
FLIGHT_X1 = -47500.0
FLIGHT_X2 = -62500.0


def _gun_turret():
    """Forward 5-inch class gun mount: barbette, faceted housing, barrel."""
    z0 = deck_z(GUN_X)
    parts = []

    barbette = cyl(2600.0, 800.0, (GUN_X, 0.0, z0 + 400.0))
    barbette.label = "gun_barbette"
    barbette.color = srgb(C_HAZE)
    parts.append(barbette)

    housing = box(5400.0, 4000.0, 2200.0, (GUN_X - 200.0, 0.0, z0 + 1900.0))
    housing.label = "gun_housing"
    housing.color = srgb(C_HAZE)
    parts.append(housing)

    # Sloped front face of the turret. The tilt is applied as a rotation about
    # the plate's OWN centre; rotating about bd.Axis.Y would pivot it around the
    # global origin and throw the plate far below the hull.
    front = bd.Location((GUN_X + 2500.0, 0.0, z0 + 1900.0), (0.0, 18.0, 0.0)) * \
        bd.Box(1100.0, 3600.0, 2000.0)
    front.color = srgb(C_HAZE)
    parts.append(front)

    # Barrel: elevated slightly above horizontal
    barrel = cyl(200.0, 7200.0, (GUN_X + 5900.0, 0.0, z0 + 2450.0),
                 (0.0, 90.0 - 4.0, 0.0))
    barrel.label = "gun_barrel"
    barrel.color = srgb(C_DARK)
    parts.append(barrel)

    shroud = cyl(340.0, 1700.0, (GUN_X + 3300.0, 0.0, z0 + 2380.0),
                 (0.0, 90.0 - 4.0, 0.0))
    shroud.color = srgb(C_HAZE_D)
    parts.append(shroud)

    muzzle = cyl(240.0, 300.0, (GUN_X + 9300.0, 0.0, z0 + 2210.0),
                 (0.0, 90.0 - 4.0, 0.0))
    muzzle.color = srgb(C_BLACK)
    parts.append(muzzle)

    # Sight hood and access door
    parts.append(box(800.0, 600.0, 500.0, (GUN_X - 1000.0, 1700.0, z0 + 3000.0)))
    parts.append(box(140.0, 1000.0, 1500.0, (GUN_X - 2900.0, 0.0, z0 + 1700.0)))

    return bd.Compound(children=parts, label="gun_turret")


def _vls():
    """Vertical launch system: raised deck module with a cell grid."""
    z0 = deck_z(VLS_X)
    parts = []
    body = box(7000.0, 6600.0, 900.0, (VLS_X, 0.0, z0 + 450.0))
    body.label = "vls_module"
    body.color = srgb(C_HAZE)
    parts.append(body)

    for i in range(4):
        for j in range(-2, 3):
            cell = box(1450.0, 1150.0, 130.0,
                       (VLS_X - 2400.0 + i * 1600.0, j * 1250.0, z0 + 940.0))
            cell.color = srgb(C_DARK)
            parts.append(cell)

    # Exhaust / blast deflector at the aft edge
    parts.append(box(400.0, 6600.0, 500.0, (VLS_X - 3600.0, 0.0, z0 + 650.0)))
    return bd.Compound(children=parts, label="vls_launcher")


def _boat(side: float):
    """Rigid inflatable boat in its side cradle."""
    y = side * (half_beam(BOAT_X) - 900.0)
    z = deck_z(BOAT_X) + 1500.0
    parts = []
    hull = bd.Pos(BOAT_X, y, z) * bd.Box(7800.0, 2400.0, 1300.0)
    hull.label = "boat_hull"
    hull.color = srgb(C_ORANGE)
    parts.append(hull)
    collar = bd.Pos(BOAT_X, y, z + 700.0) * bd.Box(7600.0, 2600.0, 500.0)
    collar.color = srgb(C_BLACK)
    parts.append(collar)
    console = bd.Pos(BOAT_X - 1200.0, y, z + 1100.0) * bd.Box(1400.0, 1200.0, 700.0)
    console.color = srgb(C_WHITE)
    parts.append(console)
    return bd.Compound(children=parts, label=f"boat:{'starboard' if side > 0 else 'port'}")


def _davit(side: float):
    """Boat davit: pedestal, slewing post and arm."""
    y = side * (half_beam(BOAT_X) - 700.0)
    z = deck_z(BOAT_X)
    parts = [cyl(320.0, 4200.0, (BOAT_X - 4600.0, y, z + 2100.0)),
             box(2600.0, 260.0, 260.0, (BOAT_X - 3600.0, y, z + 4100.0)),
             tube((BOAT_X - 2400.0, y, z + 4100.0),
                  (BOAT_X - 2400.0, y, z + 2400.0), 140.0)]
    return bd.Compound(children=parts, label="davit")


def _ground_tackle():
    """Anchors, hawse pipes and chain stoppers at the bow."""
    parts = []
    for s in (-1.0, 1.0):
        x = 0.90 * HALF_L
        y = s * 2600.0
        z = deck_z(x) - 1500.0
        # Anchor recess and hawse pipe
        parts.append(cyl(620.0, 900.0, (x, y, z), (0.0, 90.0, 0.0)))
        # Anchor shank and flukes
        shank = box(240.0, 300.0, 2100.0, (x + 300.0, y, z - 700.0))
        shank.color = srgb(C_DARK)
        parts.append(shank)
        for a in (-1.0, 1.0):
            fluke = box(1100.0, 220.0, 700.0, (x + 300.0, y + a * 500.0,
                                               z - 1700.0))
            fluke.color = srgb(C_DARK)
            parts.append(fluke)
        # Windlass and chain stopper on deck
        parts.append(cyl(520.0, 700.0, (0.86 * HALF_L, y, deck_z(0.86 * HALF_L) + 350.0),
                         (90.0, 0.0, 0.0)))
    return bd.Compound(children=parts, label="ground_tackle")


def _flight_deck():
    """Aft flight deck: landing area, markings, safety nets and harpoon grid."""
    parts = []
    z = deck_z(FLIGHT_X1) + 60.0
    cx = 0.5 * (FLIGHT_X1 + FLIGHT_X2)
    length = abs(FLIGHT_X1 - FLIGHT_X2)

    pad = box(length, 14800.0, 120.0, (cx, 0.0, z))
    pad.label = "flight_deck"
    pad.color = srgb(C_DECK)
    parts.append(pad)

    # Landing circle and centreline
    ring = cyl(4300.0, 40.0, (cx - 2600.0, 0.0, z + 80.0))
    ring = ring - cyl(3900.0, 60.0, (cx - 2600.0, 0.0, z + 80.0))
    ring.color = srgb(C_WHITE)
    parts.append(ring)

    line = box(length * 0.92, 260.0, 40.0, (cx, 0.0, z + 80.0))
    line.color = srgb(C_WHITE)
    parts.append(line)

    for s in (-1.0, 1.0):
        edge = box(length * 0.92, 220.0, 40.0, (cx, s * 6900.0, z + 80.0))
        edge.color = srgb(C_WHITE)
        parts.append(edge)

    # Deck edge safety nets
    for s in (-1.0, 1.0):
        parts.append(box(length * 0.9, 900.0, 40.0, (cx, s * 7600.0, z - 40.0)))

    # Harpoon / RAST securing grid
    for i in range(5):
        parts.append(cyl(180.0, 60.0, (cx - 4000.0 + i * 2000.0, 0.0, z + 70.0)))

    return bd.Compound(children=parts, label="flight_deck")


def _deck_fittings():
    """Bollards, hatches, vents, railings, liferafts and fire stations."""
    parts = []
    for s in (-1.0, 1.0):
        for x in (52000.0, 40000.0, 26000.0, 12000.0, -2000.0, -16000.0,
                  -30000.0):
            y = s * (half_beam(x) - 700.0)
            z = deck_z(x)
            b = bollard((x, y, z + 60.0))
            parts.append(b)

        # Liferaft canisters along the deck edge
        for x in (24000.0, 16000.0, 8000.0, 0.0):
            y = s * (half_beam(x) - 500.0)
            z = deck_z(x) + 380.0
            can = cyl(280.0, 1400.0, (x, y, z), (0.0, 90.0, 0.0))
            can.color = srgb(C_WHITE)
            parts.append(can)

        # Fire / emergency stations
        for x in (28000.0, 4000.0, -20000.0):
            y = s * (half_beam(x) - 1200.0)
            box_ = box(900.0, 700.0, 1500.0, (x, y, deck_z(x) + 750.0))
            box_.color = srgb(C_RED)
            parts.append(box_)

    # Foredeck hatches and vents
    for x in (50000.0, 47000.0, 38000.0, 30000.0):
        parts.append(hatch((x, 0.0, deck_z(x) + 40.0), 620.0, 150.0))
    for s in (-1.0, 1.0):
        parts.append(vent((50000.0, s * 3000.0, deck_z(50000.0) + 40.0), 300.0,
                          900.0))

    # Cargo handling: foredeck and break-bulk cranes
    for x, s in ((49000.0, 1.0), (-38000.0, -1.0)):
        y = s * (half_beam(x) - 1800.0)
        z = deck_z(x)
        parts.append(cyl(420.0, 5200.0, (x, y, z + 2600.0)))
        # Jib tilt about its own centre, not the global Y axis.
        jib = bd.Location((x - 2200.0, y, z + 5000.0), (0.0, 12.0, 0.0)) * \
            bd.Box(5200.0, 300.0, 300.0)
        jib.color = srgb(C_YELLOW)
        parts.append(jib)
        parts.append(cyl(300.0, 900.0, (x, y, z + 5300.0)))

    # Deck railings around the forward deck, following the hull edge
    for s in (-1.0, 1.0):
        parts.append(railing_edge(31000.0, 57000.0, s, 1000.0, 3400.0))
        parts.append(railing_edge(-47000.0, -61000.0, s, 1000.0, 3400.0))

    return bd.Compound(children=parts, label="deck_fittings")


@step(out="../STEP/deck_equipment.step")
def deck_equipment():
    return bd.Compound(
        children=[
            _gun_turret(),
            _vls(),
            _boat(1.0),
            _boat(-1.0),
            _davit(1.0),
            _davit(-1.0),
            _ground_tackle(),
            _flight_deck(),
            _deck_fittings(),
        ],
        label="deck_equipment",
    )


if __name__ == "__main__":
    deck_equipment()
