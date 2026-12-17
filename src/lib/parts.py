"""Reusable fitting factories: boxes, tubes, railings, ladders, hatches, bollards."""

from __future__ import annotations

import math

from cadgen import build123d as bd


def box(l: float, w: float, h: float, at=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0)):
    """Axis-aligned box centred on `at`, optionally rotated (degrees)."""
    return bd.Location(at, rot) * bd.Box(l, w, h)


def cyl(r: float, h: float, at=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0)):
    """Cylinder centred on `at`; axis is +Z before `rot`."""
    return bd.Location(at, rot) * bd.Cylinder(r, h)


def tube(p1, p2, od: float, wall: float | None = None):
    """Round tube between two arbitrary points."""
    a, b = bd.Vector(*p1), bd.Vector(*p2)
    d = b - a
    plane = bd.Plane(origin=a, z_dir=d)
    t = bd.extrude(plane * bd.Circle(od / 2.0), amount=d.length)
    if wall:
        t = t - bd.extrude(plane * bd.Circle(od / 2.0 - wall), amount=d.length)
    return t


def taper_box(l1: float, w1: float, l2: float, w2: float, h: float,
              at=(0.0, 0.0, 0.0)):
    """Lofted box tapering from (l1, w1) at the bottom to (l2, w2) at the top."""
    a = bd.Pos(0, 0, 0) * bd.Rectangle(l1, w1)
    b = bd.Pos(0, 0, h) * bd.Rectangle(l2, w2)
    return bd.Pos(*at) * bd.loft([a, b])


def railing_x(x1: float, x2: float, y: float, z: float, height: float = 1050.0,
              spacing: float = 3200.0):
    """Guard railing running along X at a fixed (y, z)."""
    parts = []
    n = max(int(abs(x2 - x1) / spacing), 1)
    for i in range(n + 1):
        x = x1 + (x2 - x1) * i / n
        parts.append(box(60.0, 60.0, height, (x, y, z + height / 2.0)))
    parts.append(box(abs(x2 - x1), 70.0, 70.0,
                     ((x1 + x2) / 2.0, y, z + height)))
    parts.append(box(abs(x2 - x1), 50.0, 50.0,
                     ((x1 + x2) / 2.0, y, z + height * 0.55)))
    return bd.Compound(children=parts, label="railing")


def railing_edge(x1: float, x2: float, side: float, height: float = 1050.0,
                 spacing: float = 3000.0, inset: float = 320.0,
                 z_lift: float = 60.0):
    """Guard railing that follows the hull's deck edge along X.

    Posts are placed at the actual deck-edge breadth for each station, so the
    railing tracks the sheer and the plan taper instead of floating in space.
    """
    from lib.shapes import deck_z, half_beam

    parts = []
    n = max(int(abs(x2 - x1) / spacing), 1)
    xs = [x1 + (x2 - x1) * i / n for i in range(n + 1)]
    for x in xs:
        y = side * max(half_beam(x) - inset, 200.0)
        z = deck_z(x) + z_lift
        parts.append(box(60.0, 60.0, height, (x, y, z + height / 2.0)))
    for a, b in zip(xs, xs[1:]):
        ya = side * max(half_beam(a) - inset, 200.0)
        yb = side * max(half_beam(b) - inset, 200.0)
        za = deck_z(a) + z_lift + height
        zb = deck_z(b) + z_lift + height
        parts.append(tube((a, ya, za), (b, yb, zb), 70.0))
        parts.append(tube((a, ya, za - height * 0.45),
                          (b, yb, zb - height * 0.45), 50.0))
    return bd.Compound(children=parts, label="railing")


def railing_y(y1: float, y2: float, x: float, z: float, height: float = 1050.0,
              spacing: float = 3200.0):
    """Guard railing running along Y at a fixed (x, z)."""
    parts = []
    n = max(int(abs(y2 - y1) / spacing), 1)
    for i in range(n + 1):
        y = y1 + (y2 - y1) * i / n
        parts.append(box(60.0, 60.0, height, (x, y, z + height / 2.0)))
    parts.append(box(70.0, abs(y2 - y1), 70.0,
                     (x, (y1 + y2) / 2.0, z + height)))
    return bd.Compound(children=parts, label="railing")


def ladder(at, height: float = 2600.0, width: float = 620.0, rot=(0.0, 0.0, 0.0)):
    """Inclined access ladder: two stringers plus rungs."""
    parts = []
    for s in (-1.0, 1.0):
        parts.append(box(90.0, 60.0, height * 1.06,
                         (0.0, s * width / 2.0, height / 2.0)))
    n = max(int(height / 280.0), 2)
    for i in range(n + 1):
        parts.append(box(70.0, width, 40.0, (0.0, 0.0, height * i / n)))
    body = bd.Compound(children=parts, label="ladder")
    return bd.Location(at, rot) * body


def stair(at, run: float = 2600.0, rise: float = 2600.0, width: float = 900.0,
          rot=(0.0, 0.0, 0.0)):
    """Straight staircase: treads plus side stringers."""
    parts = []
    n = max(int(rise / 190.0), 3)
    for i in range(n):
        z = rise * (i + 1) / n
        x = -run / 2.0 + run * (i + 0.5) / n
        parts.append(box(run / n + 30.0, width, 45.0, (x, 0.0, z)))
    for s in (-1.0, 1.0):
        parts.append(box(run * 1.05, 60.0, rise * 0.55,
                         (0.0, s * width / 2.0, rise * 0.45)))
    body = bd.Compound(children=parts, label="stair")
    return bd.Location(at, rot) * body


def bollard(at, r: float = 190.0, h: float = 620.0):
    """Mooring bollard: pedestal plus cross head."""
    parts = [cyl(r, h, (0.0, 0.0, h / 2.0)),
             cyl(r * 0.55, h * 0.9, (0.0, 0.0, h * 1.25))]
    head = box(r * 2.6, r * 1.1, r * 0.55, (0.0, 0.0, h * 1.05))
    body = bd.Compound(children=parts + [head], label="bollard")
    return bd.Pos(*at) * body


def hatch(at, r: float = 520.0, h: float = 130.0, rot=(0.0, 0.0, 0.0)):
    """Raised deck hatch: coaming plus cover."""
    parts = [cyl(r, h, (0.0, 0.0, h / 2.0)),
             cyl(r * 0.86, h * 0.5, (0.0, 0.0, h * 1.2))]
    body = bd.Compound(children=parts, label="hatch")
    return bd.Location(at, rot) * body


def vent(at, r: float = 260.0, h: float = 900.0, rot=(0.0, 0.0, 0.0)):
    """Gooseneck / mushroom ventilator."""
    parts = [cyl(r * 0.55, h, (0.0, 0.0, h / 2.0)),
             cyl(r, r * 0.45, (0.0, 0.0, h))]
    body = bd.Compound(children=parts, label="vent")
    return bd.Location(at, rot) * body


def window_band(x1: float, x2: float, y: float, z: float, h: float = 900.0,
                inset: float = 0.0):
    """A dark glazing band on a vertical bulkhead facing +/-Y."""
    return box(abs(x2 - x1), 60.0, h, ((x1 + x2) / 2.0, y, z))


def panel(l: float, w: float, h: float, at, rot=(0.0, 0.0, 0.0)):
    """Flat equipment panel (radar / sensor face)."""
    return bd.Location(at, rot) * bd.Box(l, w, h)


def dome(at, r: float = 900.0, base_h: float = 350.0):
    """Satcom radome: short drum plus hemispherical cap."""
    parts = [cyl(r, base_h, (0.0, 0.0, base_h / 2.0)),
             bd.Pos(0, 0, base_h) * bd.Sphere(r)]
    return bd.Pos(*at) * bd.Compound(children=parts, label="radome")


def ring_platform(at, r_out: float = 2600.0, r_in: float = 1500.0,
                  h: float = 90.0):
    """Annular maintenance platform around a mast or funnel."""
    outer = cyl(r_out, h, (0.0, 0.0, h / 2.0))
    inner = cyl(r_in, h * 2.0, (0.0, 0.0, h / 2.0))
    return bd.Pos(*at) * (outer - inner)
