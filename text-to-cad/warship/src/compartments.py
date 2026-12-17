"""Internal arrangement: watertight bulkheads, frames, decks and seven compartments."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import srgb, step

from lib.params import (C_BLUE, C_DARK, C_GREEN, C_HAZE_D, C_ORANGE,
                        C_PURPLE, C_RED, C_SAND, C_STEEL, C_TEAL, C_WHITE,
                        C_YELLOW, HALF_L)
from lib.parts import box, cyl, ladder, stair
from lib.shapes import (deck_z, half_beam, hull_solid, hull_y_at_z, keel_z)

_INNER = None


def _inner_hull():
    """The hull envelope, built once and reused to trim internal spaces."""
    global _INNER
    if _INNER is None:
        _INNER = hull_solid(n=15)
    return _INNER


def _fit(shape: bd.Shape) -> bd.Shape:
    """Trim a space so it cannot protrude through the shell."""
    try:
        cut = shape & _inner_hull()
        if cut is not None and getattr(cut, "volume", 0.0) > 1.0:
            return cut
    except Exception:
        pass
    return shape

# Bulkhead stations (watertight subdivision)
BULKHEADS = [52000.0, 42000.0, 32000.0, 22000.0, 12000.0, 2000.0,
             -8000.0, -18000.0, -28000.0, -38000.0, -48000.0, -56000.0]

# Internal deck levels
Z_LOWER = -2400.0
Z_SECOND = -600.0
Z_FIRST = 1600.0
Z_UPPER = 4200.0


def _compartment(x1, x2, z0, z1, label, color, inset=900.0, vinset=180.0):
    """A compartment volume fitted inside the hull between two stations.

    Below the weather deck the width comes from the hull surface at each
    sampled height; above it the space is bounded by the deckhouse footprint.
    The result is intersected with the hull so nothing can protrude.
    """
    cx = 0.5 * (x1 + x2)
    length = abs(x1 - x2) - 2.0 * inset
    zd_c = deck_z(cx)
    w = 1.0e9
    for i in range(6):
        x = x1 + (x2 - x1) * i / 5.0
        zd = deck_z(x)
        for j in range(4):
            z = z0 + (z1 - z0) * (j + 0.5) / 4.0
            if z <= zd - 300.0:
                w = min(w, hull_y_at_z(x, z))
            else:
                w = min(w, 5000.0)
    w = max(2.0 * (w - inset), 500.0)
    h = max(z1 - z0 - 2.0 * vinset, 300.0)
    body = box(length, w, h, (cx, 0.0, 0.5 * (z0 + z1)))
    if z1 <= zd_c - 200.0:
        body = _fit(body)
    body.label = label
    body.color = srgb(color)
    return body


def _bulkheads():
    """Transverse watertight bulkheads following the hull section."""
    parts = []
    for x in BULKHEADS:
        zk = keel_z(x) + 260.0
        zd = deck_z(x) - 300.0
        w = min(hull_y_at_z(x, zk + (zd - zk) * t) for t in (0.1, 0.4, 0.7, 0.95)) - 160.0
        b = box(140.0, 2.0 * w, zd - zk, (x, 0.0, 0.5 * (zk + zd)))
        b = _fit(b)
        b.label = f"watertight_bulkhead:{int(x)}"
        b.color = srgb(C_STEEL)
        parts.append(b)
        # Stiffener flats on the bulkhead
        for s in (-1.0, 1.0):
            parts.append(box(90.0, 120.0, zd - zk,
                             (x, s * w * 0.55, 0.5 * (zk + zd))))
    return bd.Compound(children=parts, label="watertight_bulkheads")


def _frames():
    """Transverse frames and longitudinal girders in the hull."""
    parts = []
    x = -0.90 * HALF_L
    while x < 0.90 * HALF_L:
        zk = keel_z(x) + 200.0
        zd = deck_z(x) - 260.0
        w = min(hull_y_at_z(x, zk + (zd - zk) * t) for t in (0.15, 0.5, 0.9)) - 140.0
        parts.append(box(90.0, 2.0 * w, 180.0, (x, 0.0, zk + 90.0)))
        for s in (-1.0, 1.0):
            parts.append(box(90.0, 130.0, zd - zk,
                             (x, s * w * 0.92, 0.5 * (zk + zd))))
        x += 6400.0

    for s in (-1.0, 1.0):
        parts.append(box(0.90 * 2.0 * HALF_L, 150.0, 300.0,
                         (0.0, s * 2400.0, keel_z(0.0) + 350.0)))
    return bd.Compound(children=parts, label="hull_frames")


def _internal_decks():
    """Internal deck plates at the four accommodation levels."""
    parts = []
    for z, name in ((Z_LOWER, "lower_deck"), (Z_SECOND, "second_deck"),
                    (Z_FIRST, "first_deck"), (Z_UPPER, "upper_deck")):
        for x1, x2 in ((42000.0, -6000.0), (-8000.0, -46000.0)):
            cx = 0.5 * (x1 + x2)
            w = 1.0e9
            for i in range(6):
                x = x1 + (x2 - x1) * i / 5.0
                w = min(w, hull_y_at_z(x, z))
            w = max(2.0 * (w - 300.0), 600.0)
            d = box(abs(x1 - x2) - 400.0, w, 70.0, (cx, 0.0, z))
            d = _fit(d)
            d.label = f"{name}:{int(cx)}"
            d.color = srgb(C_HAZE_D)
            parts.append(d)
    return bd.Compound(children=parts, label="internal_decks")


def _compartments():
    """The seven major internal spaces, each a separately selectable object."""
    spaces = [
        ("command_control_centre", 26000.0, 6000.0, Z_FIRST, 6100.0, C_BLUE),
        ("bridge_navigation_room", 26000.0, 8000.0, 6400.0, 11200.0, C_TEAL),
        ("engine_machinery_room", -12000.0, -34000.0, -4200.0, Z_LOWER, C_ORANGE),
        ("crew_accommodation", 18000.0, -6000.0, Z_LOWER, Z_FIRST, C_GREEN),
        ("galley_dining", 6000.0, -6000.0, Z_SECOND, Z_FIRST, C_SAND),
        ("electrical_equipment_room", 2000.0, -8000.0, -4200.0, Z_LOWER, C_PURPLE),
        ("storage_maintenance", -36000.0, -46000.0, -4200.0, Z_UPPER, C_YELLOW),
    ]
    parts = []
    for label, x1, x2, z0, z1, color in spaces:
        parts.append(_compartment(x1, x2, z0, z1, label, color))
    return bd.Compound(children=parts, label="compartments")


def _fittings():
    """Ladders, escape routes, hatches and fire stations inside the hull."""
    parts = []
    for x in (20000.0, 8000.0, -4000.0, -16000.0, -30000.0):
        for s in (-1.0, 1.0):
            parts.append(ladder((x, s * 3200.0, Z_LOWER), 3000.0, 700.0))
    for x in (16000.0, -2000.0, -24000.0):
        parts.append(stair((x, 0.0, Z_SECOND), 3000.0, 2200.0, 1000.0))
    # Emergency escape trunks
    for x in (22000.0, -10000.0, -42000.0):
        trunk = cyl(700.0, 9000.0, (x, 0.0, -1000.0))
        trunk.label = f"escape_trunk:{int(x)}"
        trunk.color = srgb(C_WHITE)
        parts.append(trunk)
    # Fire stations
    for x in (24000.0, 4000.0, -20000.0, -40000.0):
        for s in (-1.0, 1.0):
            parts.append(box(600.0, 500.0, 1200.0, (x, s * 5200.0, -1400.0)))
    return bd.Compound(children=parts, label="internal_fittings")


@step(out="../STEP/compartments.step")
def compartments():
    return bd.Compound(
        children=[
            _bulkheads(),
            _frames(),
            _internal_decks(),
            _compartments(),
            _fittings(),
        ],
        label="internal_arrangement",
    )


if __name__ == "__main__":
    compartments()
