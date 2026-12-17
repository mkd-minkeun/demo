"""Parametric hull form for the frigate-class combat support vessel.

The hull is described by four longitudinal curves (half beam, deck sheer, keel
line, bilge-turn fraction) plus a superellipse exponent for the bilge radius.
Each station is a closed wire of smooth splines and straight knuckles; lofting
the stations gives the hull solid with a small number of clean faces.

Coordinate system: +X forward (bow), +Y starboard, +Z up, Z = 0 at the
design waterline.  All units are millimetres.
"""

from __future__ import annotations

import math

from cadgen import build123d as bd

from lib.params import HALF_B, HALF_L

# --------------------------------------------------------------- form curves
# Control points are (x, value), ordered bow -> stern.  The entrance is a long
# continuous taper: a warship's plan form has no parallel midbody to speak of,
# which is what separates it from a barge.

_HALF_BEAM = [
    (HALF_L, 40.0),
    (0.975 * HALF_L, 880.0),
    (0.940 * HALF_L, 1860.0),
    (0.895 * HALF_L, 3050.0),
    (0.840 * HALF_L, 4260.0),
    (0.775 * HALF_L, 5390.0),
    (0.700 * HALF_L, 6360.0),
    (0.615 * HALF_L, 7120.0),
    (0.520 * HALF_L, 7660.0),
    (0.420 * HALF_L, 7960.0),
    (0.310 * HALF_L, 8080.0),
    (0.190 * HALF_L, HALF_B),
    (0.060 * HALF_L, HALF_B),
    (-0.070 * HALF_L, 8075.0),
    (-0.200 * HALF_L, 7990.0),
    (-0.340 * HALF_L, 7800.0),
    (-0.480 * HALF_L, 7500.0),
    (-0.610 * HALF_L, 7120.0),
    (-0.730 * HALF_L, 6660.0),
    (-0.830 * HALF_L, 6150.0),
    (-0.910 * HALF_L, 5640.0),
    (-0.960 * HALF_L, 5200.0),
    (-HALF_L, 4860.0),
]

_DECK_Z = [
    (HALF_L, 10050.0),
    (0.965 * HALF_L, 9050.0),
    (0.910 * HALF_L, 8150.0),
    (0.840 * HALF_L, 7520.0),
    (0.750 * HALF_L, 7110.0),
    (0.630 * HALF_L, 6850.0),
    (0.480 * HALF_L, 6750.0),
    (0.300 * HALF_L, 6710.0),
    (0.100 * HALF_L, 6700.0),
    (-0.100 * HALF_L, 6670.0),
    (-0.320 * HALF_L, 6600.0),
    (-0.540 * HALF_L, 6480.0),
    (-0.740 * HALF_L, 6320.0),
    (-0.880 * HALF_L, 6180.0),
    (-HALF_L, 6080.0),
]

_KEEL_Z = [
    (HALF_L, 5400.0),
    (0.978 * HALF_L, 3700.0),
    (0.950 * HALF_L, 1600.0),
    (0.912 * HALF_L, -150.0),
    (0.868 * HALF_L, -1550.0),
    (0.800 * HALF_L, -2950.0),
    (0.712 * HALF_L, -3980.0),
    (0.600 * HALF_L, -4620.0),
    (0.460 * HALF_L, -4800.0),
    (0.280 * HALF_L, -4800.0),
    (0.060 * HALF_L, -4800.0),
    (-0.160 * HALF_L, -4790.0),
    (-0.340 * HALF_L, -4720.0),
    (-0.500 * HALF_L, -4580.0),
    (-0.650 * HALF_L, -4350.0),
    (-0.780 * HALF_L, -4020.0),
    (-0.880 * HALF_L, -3620.0),
    (-0.950 * HALF_L, -3200.0),
    (-HALF_L, -2900.0),
]

_TURN_F = [
    (HALF_L, 0.38),
    (0.700 * HALF_L, 0.40),
    (0.300 * HALF_L, 0.42),
    (0.000 * HALF_L, 0.425),
    (-0.400 * HALF_L, 0.44),
    (-0.750 * HALF_L, 0.46),
    (-HALF_L, 0.50),
]

_EXP_N = [
    (HALF_L, 1.80),
    (0.900 * HALF_L, 2.10),
    (0.750 * HALF_L, 2.50),
    (0.550 * HALF_L, 2.90),
    (0.300 * HALF_L, 3.20),
    (-0.300 * HALF_L, 3.20),
    (-0.700 * HALF_L, 3.00),
    (-HALF_L, 2.80),
]

# Waterline half breadth as a fraction of the deck half breadth: a fine
# waterline entrance below a flared bow is what makes the hull read as a
# warship rather than a slab-sided barge.
_WL_RATIO = [
    (HALF_L, 0.52),
    (0.940 * HALF_L, 0.62),
    (0.880 * HALF_L, 0.72),
    (0.800 * HALF_L, 0.82),
    (0.700 * HALF_L, 0.89),
    (0.560 * HALF_L, 0.93),
    (0.380 * HALF_L, 0.955),
    (0.150 * HALF_L, 0.965),
    (-0.150 * HALF_L, 0.965),
    (-0.450 * HALF_L, 0.955),
    (-0.750 * HALF_L, 0.940),
    (-HALF_L, 0.930),
]


def _interp(ctrl, x):
    """Smoothstep interpolation through descending control points."""
    if x >= ctrl[0][0]:
        return ctrl[0][1]
    if x <= ctrl[-1][0]:
        return ctrl[-1][1]
    for (x0, y0), (x1, y1) in zip(ctrl, ctrl[1:]):
        if x1 <= x <= x0:
            t = (x - x0) / (x1 - x0)
            s = t * t * (3.0 - 2.0 * t)
            return y0 + (y1 - y0) * s
    return ctrl[-1][1]


def half_beam(x: float) -> float:
    """Half breadth at deck level."""
    return max(_interp(_HALF_BEAM, x), 40.0)


def deck_z(x: float) -> float:
    """Height of the weather deck (sheer line)."""
    return _interp(_DECK_Z, x)


def keel_z(x: float) -> float:
    """Height of the keel / bottom shell."""
    return _interp(_KEEL_Z, x)


def turn_f(x: float) -> float:
    """Fraction of the section height at which the bilge turn sits."""
    return _interp(_TURN_F, x)


def exp_n(x: float) -> float:
    """Superellipse exponent controlling bilge radius fullness."""
    return _interp(_EXP_N, x)


def wl_ratio(x: float) -> float:
    """Waterline half breadth as a fraction of deck half breadth at x."""
    return _interp(_WL_RATIO, x)


def hull_y_at_z(x: float, z: float) -> float:
    """Hull surface half breadth at (x, z)."""
    hb = half_beam(x)
    zk = keel_z(x)
    zd = deck_z(x)
    zt = zk + turn_f(x) * (zd - zk)
    yt = hb * wl_ratio(x)
    n = exp_n(x)
    z = min(max(z, zk + 1.0), zd - 1.0)
    if z <= zt:
        a = 1.0 - (z - zk) / (zt - zk)
        a = min(max(a, 0.0), 1.0)
        c = a ** (n / 2.0)
        u = (2.0 / math.pi) * math.acos(min(c, 1.0))
        return yt * (math.sin(u * math.pi / 2.0) ** (2.0 / n))
    v = (z - zt) / (zd - zt)
    return yt + (hb - yt) * (v ** 1.7)


def _section_curves(x: float, hb: float, zk: float, zd: float):
    """Point lists for the bottom and side curves of one station."""
    zt = zk + turn_f(x) * (zd - zk)
    yt = hb * wl_ratio(x)
    n = exp_n(x)

    low = []
    for i in range(0, 7):
        u = i / 6.0
        y = yt * (math.sin(u * math.pi / 2.0) ** (2.0 / n))
        z = zk + (zt - zk) * (1.0 - math.cos(u * math.pi / 2.0) ** (2.0 / n))
        low.append((y, z))

    up = [(yt, zt)]
    for i in range(1, 5):
        v = i / 4.0
        y = yt + (hb - yt) * (v ** 1.7)
        z = zt + (zd - zt) * v
        up.append((y, z))
    return low, up


def station_face(x: float, hb: float, zk: float, zd: float) -> bd.Face:
    """Closed planar face for one station."""
    low, up = _section_curves(x, hb, zk, zd)
    pts = list(low)
    pts.extend(up[1:])
    pts.extend([(-y, z) for (y, z) in reversed(up[1:])])
    pts.extend([(-y, z) for (y, z) in reversed(low[1:])])
    plane = bd.Plane(origin=(x, 0.0, 0.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return plane * bd.Polygon(*pts, align=None)


def stations(n: int, x_min: float = -HALF_L, x_max: float = HALF_L):
    """Cosine-spaced stations: dense at bow and stern."""
    return [x_max - (x_max - x_min) * (1.0 - math.cos(math.pi * i / (n - 1))) / 2.0
            for i in range(n)]


def lin_stations(n: int, x_min: float = -HALF_L, x_max: float = HALF_L):
    """Evenly spaced stations, for sections whose width changes quickly."""
    return [x_min + (x_max - x_min) * i / (n - 1) for i in range(n)]


def _dedupe(pairs, tol: float = 2.0):
    """Drop a station whose section repeats the previous one exactly.

    Identical consecutive sections make a zero-thickness loft band, which the
    kernel rejects.
    """
    out = []
    for key, face in pairs:
        if out and all(abs(a - b) <= tol for a, b in zip(key, out[-1][0])):
            continue
        out.append((key, face))
    return [face for _, face in out]


def hull_loft(x_min: float = -HALF_L, x_max: float = HALF_L, n: int = 15):
    """Loft the hull between two stations.

    Evenly spaced stations keep the loft's band widths uniform; cosine spacing
    bunches sections at the ends and leaves visible creases where the spacing
    changes.
    """
    pairs = []
    for x in lin_stations(n, x_min, x_max):
        hb = half_beam(x)
        zk = keel_z(x)
        zd = deck_z(x)
        pairs.append(((round(hb, 1), round(zk, 1), round(zd, 1)),
                      station_face(x, hb, zk, zd)))
    return bd.loft(_dedupe(pairs))


def hull_solid(n: int = 15) -> bd.Shape:
    """Solid hull envelope, keel to sheer line."""
    return hull_loft(n=n)


def deck_plate(x_min: float = -0.935 * HALF_L, x_max: float = 0.935 * HALF_L,
               n: int = 33, inset: float = 70.0, thick: float = 220.0,
               proud: float = 45.0):
    """Weather-deck plate following the sheer, inset from the deck edge."""
    pairs = []
    for x in lin_stations(n, x_min, x_max):
        zd = deck_z(x) + proud
        w = max(half_beam(x) - inset, 220.0)
        pts = [(-w, zd - thick), (w, zd - thick), (w, zd), (-w, zd)]
        pairs.append(((round(w, 1), round(zd, 1)),
                      bd.Plane(origin=(x, 0.0, 0.0), x_dir=(0, 1, 0),
                               z_dir=(1, 0, 0)) * bd.Polygon(*pts, align=None)))
    return bd.loft(_dedupe(pairs))


def band_strip(z_lo: float, z_hi: float, side: float = 1.0,
               out: float = 22.0, thick: float = 40.0,
               x_min: float = -0.958 * HALF_L, x_max: float = 0.958 * HALF_L,
               n: int = 71):
    """A painted band hugging the shell between two heights, one side.

    Built analytically from the hull surface so it follows the shell exactly;
    `side` = +1 starboard, -1 port.
    """
    faces = []
    for x in lin_stations(n, x_min, x_max):
        zk = keel_z(x)
        zd = deck_z(x)
        zl = max(z_lo, zk + 120.0)
        zh = min(z_hi, zd - 140.0)
        if zh - zl < 90.0:
            continue
        y1 = hull_y_at_z(x, zl)
        y2 = hull_y_at_z(x, zh)
        pts = [(y1 + out, zl), (y2 + out, zh),
               (max(y2 - thick, 8.0), zh), (max(y1 - thick, 8.0), zl)]
        if side < 0:
            pts = [(-a, b) for (a, b) in reversed(pts)]
        faces.append(bd.Plane(origin=(x, 0.0, 0.0), x_dir=(0, 1, 0),
                              z_dir=(1, 0, 0)) * bd.Polygon(*pts, align=None))
    return bd.loft(faces)
