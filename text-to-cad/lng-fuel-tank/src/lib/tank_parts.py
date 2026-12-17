"""Shipboard LNG fuel tank (IMO Type C style) - full parametric assembly.

Units: millimetres.  Tank axis = X, +Z up, +Y is the "front" side that the
cutaway opens on.
"""

from __future__ import annotations

import math

from cadgen import build123d as bd
from cadgen import srgb

# ---------------------------------------------------------------------------
# Principal dimensions
# ---------------------------------------------------------------------------
INNER_R = 1400.0
INNER_L = 4400.0
INNER_HEAD = 700.0
INNER_WALL = 25.0

INSUL_T = 250.0
CASING_WALL = 18.0

CASING_IN_R = INNER_R + INSUL_T
CASING_R = CASING_IN_R + CASING_WALL
CASING_L = 4700.0
CASING_HEAD = CASING_R / 2.0

CUT_A0, CUT_A1 = 30.0, 115.0
CUT_X0, CUT_X1 = -2500.0, 2600.0

RACK_Z = 2290.0
RACK_Y_FILL = -1050.0
RACK_Y_VENT = -1250.0
RACK_Y_PBU = -1450.0

DECK_Z = -2600.0

# ---------------------------------------------------------------------------
# Colours
# ---------------------------------------------------------------------------
C_STEEL = srgb("#C6CCD3")
C_CASING = srgb("#7C8894")
C_INSUL = srgb("#E3D6B4")
C_PIPE = srgb("#BFC5CB")
C_VALVE = srgb("#2E6E8E")
C_FRAME = srgb("#414D5A")
C_INSTR = srgb("#DDE1E5")
C_PSV = srgb("#B03A2E")
C_WHEEL = srgb("#C0392B")
C_DECK = srgb("#5B6672")
C_GAUGE = srgb("#3E7A5E")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def V(*a):
    return bd.Vector(*a) if len(a) == 3 else bd.Vector(*a[0])


def tube(p1, p2, od, wall=None):
    a = p1 if isinstance(p1, bd.Vector) else V(p1)
    b = p2 if isinstance(p2, bd.Vector) else V(p2)
    d = b - a
    if d.length < 1e-6:
        return None
    plane = bd.Plane(origin=a, z_dir=d)
    body = bd.extrude(plane * bd.Circle(od / 2), amount=d.length)
    if wall:
        body = body - bd.extrude(plane * bd.Circle(od / 2 - wall), amount=d.length)
    return body


def basis(n):
    """Two unit vectors perpendicular to n and to each other."""
    n = n.normalized()
    ref = V(0, 0, 1) if abs(n.Z) < 0.9 else V(1, 0, 0)
    e1 = n.cross(ref).normalized()
    e2 = n.cross(e1).normalized()
    return e1, e2


def elbow(p, u, v, od, bend_r, seg=6):
    p, u, v = V(p), V(u).normalized(), V(v).normalized()
    c = p - u * bend_r + v * bend_r
    pts = [c + (-v * math.cos(math.pi / 2 * i / seg)
                + u * math.sin(math.pi / 2 * i / seg)) * bend_r
           for i in range(seg + 1)]
    return bd.Compound([tube(pts[i], pts[i + 1], od) for i in range(seg)])


def pipe_run(points, od, bend_r=None, wall=None):
    R = bend_r if bend_r else od * 1.7
    P = [V(p) for p in points]
    n = len(P)
    parts = []
    for i in range(n - 1):
        a, b = P[i], P[i + 1]
        d = (b - a).normalized()
        s = a + d * (R if i > 0 else 0.0)
        e = b - d * (R if i < n - 2 else 0.0)
        if (e - s).length > 1e-6:
            t = tube(s, e, od, wall)
            if t is not None:
                parts.append(t)
    for i in range(1, n - 1):
        u = (P[i] - P[i - 1]).normalized()
        v = (P[i + 1] - P[i]).normalized()
        if abs(u.dot(v)) > 0.9999:
            continue
        parts.append(elbow(P[i], u, v, od, R))
    return bd.Compound(parts)


def flange(p, n, od, thk, bolt_r, n_bolts, bolt_d=16.0, bolts=True):
    p, n = V(p), V(n).normalized()
    disc = bd.extrude(bd.Circle(od / 2), amount=thk)
    for i in range(n_bolts):
        a = 2 * math.pi * i / n_bolts
        disc = disc - bd.Pos(bolt_r * math.cos(a), bolt_r * math.sin(a), -1) * \
            bd.Cylinder(bolt_d / 2, thk + 2)
    disc = bd.Pos(0, 0, -thk / 2) * disc
    body = bd.Plane(origin=p, z_dir=n) * disc
    if not bolts:
        return body
    e1, e2 = basis(n)
    heads = []
    for i in range(n_bolts):
        a = 2 * math.pi * i / n_bolts
        c = p + (e1 * math.cos(a) + e2 * math.sin(a)) * bolt_r
        heads.append(tube(c - n * (thk * 0.5 + 14), c + n * (thk * 0.5 + 6),
                          bolt_d * 1.55))
    return bd.Compound([body] + heads)


def valve(p, axis, size, handwheel=True):
    """Compact gate valve: body, two flanges, bonnet, stem and handwheel."""
    a = V(axis).normalized()
    p = V(p)
    parts = [tube(p - a * size * 1.0, p + a * size * 1.0, size * 1.85)]
    parts.append(flange(p - a * size * 1.0, a, size * 2.5, 20, size * 1.05, 8, 12,
                        bolts=False))
    parts.append(flange(p + a * size * 1.0, a, size * 2.5, 20, size * 1.05, 8, 12,
                        bolts=False))
    e1, e2 = basis(a)
    bdir = e1
    parts.append(tube(p, p + bdir * size * 1.5, size * 1.25))
    parts.append(tube(p + bdir * size * 1.5, p + bdir * size * 2.9, size * 0.42))
    if handwheel:
        hub = p + bdir * size * 2.9
        parts.append(bd.Plane(origin=hub, z_dir=bdir)
                     * bd.Torus(size * 0.95, size * 0.16))
        for k in range(3):
            ang = 2 * math.pi * k / 3
            spoke = (e1 * math.cos(ang) + e2 * math.sin(ang)) * size * 0.95
            parts.append(tube(hub, hub + spoke, size * 0.13))
    return bd.Compound(parts)


def clamp(p, axis, od, base=None):
    """Pipe clamp: ring around the pipe plus a standoff block."""
    a = V(axis).normalized()
    p = V(p)
    ring = tube(p - a * 26, p + a * 26, od + 34) - tube(p - a * 30, p + a * 30, od + 2)
    parts = [ring]
    if base is not None:
        parts.append(tube(p, V(base), od * 0.5))
    return bd.Compound(parts)


def casing_point(x, theta_deg, off=0.0):
    a = math.radians(theta_deg)
    return V(x, (CASING_R + off) * math.sin(a), (CASING_R + off) * math.cos(a))


def casing_normal(theta_deg):
    a = math.radians(theta_deg)
    return V(0, math.sin(a), math.cos(a))


# ---------------------------------------------------------------------------
# Pressure vessel shells
# ---------------------------------------------------------------------------
def _vessel_solid(R, L, depth, n=72):
    pts = []
    ts = [math.pi / 2 * i / n for i in range(n + 1)]
    for t in ts:
        pts.append((-(L / 2) - depth * math.cos(t), R * math.sin(t)))
    for t in reversed(ts):
        pts.append(((L / 2) + depth * math.cos(t), R * math.sin(t)))
    face = bd.Polygon(*pts, align=None)
    return bd.revolve(face, axis=bd.Axis.X)


def inner_tank():
    outer = _vessel_solid(INNER_R, INNER_L, INNER_HEAD)
    cavity = _vessel_solid(INNER_R - INNER_WALL, INNER_L, INNER_HEAD - INNER_WALL)
    return outer - cavity


def outer_casing():
    outer = _vessel_solid(CASING_R, CASING_L, CASING_HEAD)
    cavity = _vessel_solid(CASING_R - CASING_WALL, CASING_L, CASING_HEAD - CASING_WALL)
    return outer - cavity


def insulation():
    cavity = _vessel_solid(CASING_R - CASING_WALL, CASING_L, CASING_HEAD - CASING_WALL)
    tank = _vessel_solid(INNER_R, INNER_L, INNER_HEAD)
    return cavity - tank


def cut_wedge(a0=CUT_A0, a1=CUT_A1, r=2800.0, x0=CUT_X0, x1=CUT_X1, n=28):
    pts = [(0.0, 0.0)]
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((r * math.sin(a), r * math.cos(a)))
    face = bd.Plane.YZ * bd.Polygon(*pts, align=None)
    solid = bd.extrude(face, amount=x1 - x0, dir=(1, 0, 0))
    return bd.Pos(x0, 0, 0) * solid


# ---------------------------------------------------------------------------
# Internal structure
# ---------------------------------------------------------------------------
def internal_structure(wedge=None):
    parts = []
    r_in = INNER_R - INNER_WALL

    for x in (-1500.0, 0.0, 1500.0):
        ring = (bd.Cylinder(r_in, 70, rotation=(0, 90, 0))
                - bd.Cylinder(r_in - 95, 70, rotation=(0, 90, 0)))
        ring = bd.Pos(x, 0, 0) * ring
        if wedge is not None:
            ring = ring - wedge
        parts.append(ring)

    sump = bd.Pos(900, 0, -r_in + 70) * (bd.Cylinder(190, 150) - bd.Cylinder(165, 150))
    sump = sump + bd.Pos(900, 0, -r_in + 12) * bd.Cylinder(190, 24)
    if wedge is not None:
        sump = sump - wedge
    parts.append(sump)

    header = bd.Plane(origin=(0, 0, 0), z_dir=(1, 0, 0)) * bd.Torus(880, 34)
    header = bd.Pos(-800, 0, 0) * header
    drops = []
    for i in range(10):
        a = 2 * math.pi * i / 10
        y, z = 880 * math.sin(a), 880 * math.cos(a)
        drops.append(tube((-800, y, z), (-800, y * 0.86, z * 0.86 - 90), 38))
    header = header + bd.Compound(drops)
    header = header + tube((-800, 0, r_in + 60), (-800, 0, 880), 66, 14)
    if wedge is not None:
        header = header - wedge
    parts.append(header)

    dip = tube((900, 0, -r_in + 150), (900, 0, -r_in - 120), 88, 16)
    if wedge is not None:
        dip = dip - wedge
    parts.append(dip)

    return bd.Compound(parts)


# ---------------------------------------------------------------------------
# Support structure
# ---------------------------------------------------------------------------
def saddles(wedge=None):
    parts = []
    for xs in (-1500.0, 1500.0):
        band = (bd.Cylinder(CASING_R + 46, 400, rotation=(0, 90, 0))
                - bd.Cylinder(CASING_R - 3, 400, rotation=(0, 90, 0)))
        band = bd.Pos(xs, 0, 0) * band
        band = band & bd.Pos(xs, 0, -CASING_R + 280) * bd.Box(410, 4200, 1240)
        parts.append(band)

        web = bd.Pos(xs, 0, -CASING_R - 46 - 124) * bd.Box(42, 1500, 260)
        parts.append(web)

        for sy in (-1, 1):
            gus = bd.Pos(xs, sy * 420, -CASING_R - 46 - 124) * bd.Box(34, 34, 250)
            parts.append(gus)
            rib = bd.Plane(origin=(xs, sy * 760, -CASING_R - 300), z_dir=(0, 1, 0)) \
                * (bd.Polygon((-190, 0), (190, 0), (0, 260), align=None))
            rib = bd.extrude(rib, amount=30, both=True)
            parts.append(rib)

        base = bd.Pos(xs, 0, -CASING_R - 46 - 248 - 22) * bd.Box(430, 2100, 44)
        parts.append(base)

        for sy in (-1, 1):
            for sx in (-1, 1):
                parts.append(bd.Pos(xs + sx * 150, sy * 880,
                                    -CASING_R - 46 - 248 - 22) * bd.Cylinder(26, 60))
    return bd.Compound(parts)


def skid_frame():
    parts = []
    zb = -CASING_R - 46 - 248 - 44
    for sy in (-1, 1):
        parts.append(bd.Pos(0, sy * 800, zb - 80) * bd.Box(4500, 190, 160))
    for xs in (-2000.0, -700.0, 700.0, 2000.0):
        parts.append(bd.Pos(xs, 0, zb - 80) * bd.Box(150, 1800, 160))
    # longitudinal tie between saddles
    parts.append(bd.Pos(0, 0, zb - 30) * bd.Box(3400, 120, 60))
    return bd.Compound(parts)


def foundation():
    parts = [bd.Pos(0, 0, DECK_Z + 30) * bd.Box(5200, 2500, 60)]
    zb = -CASING_R - 46 - 248 - 44 - 160
    for sx in (-1, 1):
        for sy in (-1, 1):
            x = sx * 2150
            y = sy * 800
            parts.append(bd.Pos(x, y, (zb + DECK_Z + 60) / 2)
                         * bd.Box(120, 190, (zb - DECK_Z - 60)))
            parts.append(bd.Pos(x, y, DECK_Z + 80) * bd.Box(320, 300, 40))
            for dy in (-1, 1):
                parts.append(bd.Pos(x, y + dy * 90, DECK_Z + 105) * bd.Cylinder(22, 60))
    return bd.Compound(parts)


# ---------------------------------------------------------------------------
# Nozzles
# ---------------------------------------------------------------------------
def nozzle(x, theta, od, length, f_od, n_bolts, bolt_r, bolt_d=14, wall=8, pad=True):
    p = casing_point(x, theta)
    n = casing_normal(theta)
    parts = [tube(p - n * 60, p + n * length, od, wall)]
    if pad:
        parts.append(bd.Plane(origin=p, z_dir=n)
                     * (bd.Pos(0, 0, -12) * bd.Cylinder(od / 2 + 75, 24)))
    parts.append(flange(p + n * length, n, f_od, 26, bolt_r, n_bolts, bolt_d))
    return bd.Compound(parts), p + n * length, n


def top_nozzles():
    parts = []
    tops = {}
    spec = [
        ("fill", -800.0, 0.0, 114.0, 200.0, 230.0, 8, 82.0, 16.0),
        ("vent", 600.0, 0.0, 168.0, 180.0, 300.0, 8, 110.0, 18.0),
        ("pbu", 1400.0, 0.0, 76.0, 160.0, 165.0, 6, 58.0, 14.0),
        ("psv", 2000.0, 0.0, 114.0, 210.0, 230.0, 8, 82.0, 16.0),
    ]
    for name, x, th, od, ln, fod, nb, br, bd_ in spec:
        g, top, n = nozzle(x, th, od, ln, fod, nb, br, bd_)
        parts.append(g)
        tops[name] = (top, n, od)
    return bd.Compound(parts), tops


def manhole():
    p = casing_point(-1500.0, 0.0)
    n = casing_normal(0.0)
    parts = [tube(p - n * 60, p + n * 190, 560, 20)]
    parts.append(bd.Plane(origin=p, z_dir=n)
                 * (bd.Pos(0, 0, -14) * bd.Cylinder(360, 28)))
    parts.append(flange(p + n * 190, n, 700, 34, 305.0, 20, 20))
    cover = bd.Plane(origin=p + n * 232, z_dir=n) * (bd.Pos(0, 0, -22) * bd.Cylinder(350, 44))
    cover = cover - bd.Plane(origin=p + n * 232, z_dir=n) * (bd.Pos(0, 0, 10) * bd.Cylinder(300, 40))
    parts.append(cover)
    # davit arm + hinge
    parts.append(tube(p + n * 150 + V(-430, 0, 0), p + n * 150 + V(-430, 0, 0)
                      + n * 260, 46))
    parts.append(tube(p + n * 150 + V(-430, 0, 0) + n * 260,
                      p + n * 150 + V(-60, 0, 0) + n * 300, 40))
    parts.append(tube(p + n * 150 + V(-60, 0, 0) + n * 300,
                      p + n * 150 + V(-60, 0, 0) + n * 200, 26))
    # bridge over the cover
    parts.append(tube(p + n * 240 + V(-260, 0, 0), p + n * 240 + V(260, 0, 0), 34))
    return bd.Compound(parts)


# ---------------------------------------------------------------------------
# Piping systems
# ---------------------------------------------------------------------------
def fill_line(top):
    p, n, od = top
    pts = [(-3600, RACK_Y_FILL, -1500), (-3100, RACK_Y_FILL, -1500),
           (-3100, RACK_Y_FILL, RACK_Z), (-800, RACK_Y_FILL, RACK_Z),
           (-800, 0, RACK_Z), (p.X, p.Y, p.Z)]
    run = pipe_run(pts, 114, bend_r=170)
    parts = [run]
    parts.append(valve((-3100, RACK_Y_FILL, 200), (0, 0, 1), 62))
    parts.append(valve((-3100, RACK_Y_FILL, -900), (0, 0, 1), 62))
    parts.append(flange((-3600, RACK_Y_FILL, -1500), (-1, 0, 0), 260, 28, 95.0, 8, 18))
    parts.append(flange((-2060, RACK_Y_FILL, RACK_Z), (1, 0, 0), 260, 28, 95.0, 8, 18))
    parts.append(flange((-800, -560, RACK_Z), (0, 1, 0), 260, 28, 95.0, 8, 18))
    # brackets from the casing head to the vertical run
    for z in (-800.0, 0.0, 800.0):
        r = math.hypot(RACK_Y_FILL, z)
        if r < CASING_IN_R:
            xs = -(CASING_L / 2) - CASING_HEAD * math.sqrt(max(0.0, 1 - (r / CASING_R) ** 2))
        else:
            xs = -(CASING_L / 2)
        parts.append(tube((xs, RACK_Y_FILL, z), (-3100, RACK_Y_FILL, z), 46))
        parts.append(clamp((-3100, RACK_Y_FILL, z), (0, 0, 1), 114))
    return bd.Compound(parts)


def vent_line(top):
    p, n, od = top
    pts = [(p.X, p.Y, p.Z), (600, 0, RACK_Z), (600, RACK_Y_VENT, RACK_Z),
           (2700, RACK_Y_VENT, RACK_Z), (2700, RACK_Y_VENT, 2760)]
    parts = [pipe_run(pts, 168, bend_r=230)]
    parts.append(valve((600, -620, RACK_Z), (0, 1, 0), 88))
    # vent head: cone + rain cap
    parts.append(bd.Pos(2700, RACK_Y_VENT, 2760) * bd.Cone(120, 96, 190))
    parts.append(bd.Pos(2700, RACK_Y_VENT, 2955) * bd.Cylinder(150, 26))
    parts.append(bd.Pos(2700, RACK_Y_VENT, 2990) * bd.Cone(150, 60, 90))
    parts.append(flange((600, RACK_Y_VENT, RACK_Z), (0, 0, 1), 300, 26, 110.0, 8, 16))
    return bd.Compound(parts)


def pbu_line(top):
    p, n, od = top
    pts = [(p.X, p.Y, p.Z), (1400, 0, 2100), (1400, RACK_Y_PBU, 2100),
           (1400, RACK_Y_PBU, RACK_Z), (2900, RACK_Y_PBU, RACK_Z),
           (2900, RACK_Y_PBU, 900), (3220, RACK_Y_PBU, 900)]
    parts = [pipe_run(pts, 76, bend_r=130)]
    parts.append(valve((2100, RACK_Y_PBU, RACK_Z), (1, 0, 0), 44))
    parts.append(valve((2900, RACK_Y_PBU, 1500), (0, 0, 1), 44))
    parts.append(flange((3220, RACK_Y_PBU, 900), (1, 0, 0), 165, 22, 58.0, 6, 14))
    return bd.Compound(parts)


def fuel_supply():
    """Suction from the sump well out to the engine feed connection."""
    p = casing_point(900.0, 180.0)          # bottom of the casing
    n = casing_normal(180.0)
    parts = [tube(p - n * 60, p + n * 170, 130, 12)]
    parts.append(flange(p + n * 170, n, 250, 28, 92.0, 8, 18))
    pts = [(900, 0, p.Z - 170), (900, 0, -1880), (900, 1100, -1880),
           (3300, 1100, -1880), (3300, 1100, 500), (3720, 1100, 500)]
    parts.append(pipe_run(pts, 114, bend_r=180))
    parts.append(valve((2100, 1100, -1880), (1, 0, 0), 62))
    parts.append(valve((3300, 1100, -300), (0, 0, 1), 62))
    parts.append(flange((3720, 1100, 500), (1, 0, 0), 260, 28, 95.0, 8, 18))
    # brackets tying the vertical run back to the casing head
    for z in (-600.0, 200.0):
        r = math.hypot(1100.0, z)
        xs = (CASING_L / 2) + CASING_HEAD * math.sqrt(max(0.0, 1 - (r / CASING_R) ** 2))
        parts.append(tube((xs, 1100, z), (3300, 1100, z), 44))
        parts.append(clamp((3300, 1100, z), (0, 0, 1), 114))
    parts.append(clamp((3300, 1100, 1000), (0, 0, 1), 114))
    return bd.Compound(parts)


def psv_assembly(top):
    p, n, od = top
    parts = []
    base = p
    parts.append(tube(base, base + V(0, 0, 250), 190))
    parts.append(bd.Pos(base.X, base.Y, base.Z + 250) * bd.Cylinder(96, 330))
    parts.append(bd.Pos(base.X, base.Y, base.Z + 580) * bd.Cone(96, 66, 110))
    parts.append(bd.Pos(base.X, base.Y, base.Z + 690) * bd.Cylinder(74, 210))
    parts.append(bd.Pos(base.X, base.Y, base.Z + 900) * bd.Cylinder(88, 26))
    parts.append(bd.Pos(base.X, base.Y, base.Z + 926) * bd.Cylinder(30, 90))
    # outlet branch toward -Y with a flange, then a discharge riser
    parts.append(tube((base.X, base.Y, base.Z + 400), (base.X, base.Y - 300, base.Z + 400), 130))
    parts.append(flange((base.X, base.Y - 300, base.Z + 400), (0, -1, 0), 250, 26, 92.0, 8, 16))
    parts.append(pipe_run([(base.X, base.Y - 300, base.Z + 400),
                           (base.X, base.Y - 300, 2820),
                           (base.X, base.Y - 300, 2960)], 130, bend_r=200))
    parts.append(bd.Pos(base.X, base.Y - 300, 2960) * bd.Cone(110, 80, 150))
    return bd.Compound(parts)


# ---------------------------------------------------------------------------
# Instrumentation
# ---------------------------------------------------------------------------
def level_gauge():
    parts = []
    xc, yc = 3400.0, 900.0
    for z in (700.0, -700.0):
        r = math.hypot(yc, z)
        xs = (CASING_L / 2) + CASING_HEAD * math.sqrt(max(0.0, 1 - (r / CASING_R) ** 2))
        parts.append(tube((xs - 60, yc, z), (xc, yc, z), 62))
        parts.append(valve((xs + 130, yc, z), (1, 0, 0), 34))
    parts.append(tube((xc, yc, -700), (xc, yc, 700), 110, 14))
    parts.append(bd.Pos(xc, yc, 730) * bd.Cylinder(78, 60))
    parts.append(bd.Pos(xc, yc, -730) * bd.Cylinder(78, 60))
    parts.append(bd.Pos(xc + 92, yc, 0) * bd.Box(14, 150, 1420))
    for z in (-500.0, -250.0, 0.0, 250.0, 500.0):
        parts.append(bd.Pos(xc + 102, yc + 40, z) * bd.Box(8, 70, 12))
    parts.append(tube((xc, yc, 760), (xc, yc, 980), 40))
    parts.append(bd.Pos(xc, yc, 1030) * bd.Box(150, 150, 100))
    return bd.Compound(parts)


def instruments():
    parts = []
    # temperature transmitter
    p = casing_point(-1000.0, -12.0)
    n = casing_normal(-12.0)
    parts.append(tube(p - n * 30, p + n * 150, 74, 10))
    parts.append(flange(p + n * 150, n, 160, 24, 55.0, 6, 14))
    parts.append(tube(p + n * 150, p + n * 230, 60))
    parts.append(bd.Plane(origin=p + n * 300, z_dir=n) * bd.Cylinder(78, 150))
    parts.append(bd.Plane(origin=p + n * 380, z_dir=n) * bd.Cylinder(66, 30))
    # thermowell reaching into the tank
    parts.append(tube(p - n * 30, p - n * (INSUL_T + 120), 34))

    # pressure transmitter
    p2 = casing_point(200.0, -12.0)
    parts.append(tube(p2 - n * 30, p2 + n * 140, 74, 10))
    parts.append(flange(p2 + n * 140, n, 160, 24, 55.0, 6, 14))
    parts.append(tube(p2 + n * 140, p2 + n * 210, 52))
    parts.append(bd.Plane(origin=p2 + n * 270, z_dir=n) * bd.Cylinder(86, 130))
    parts.append(bd.Plane(origin=p2 + n * 350, z_dir=n) * bd.Cylinder(70, 34))
    parts.append(tube(p2 - n * 30, p2 - n * 90, 30))
    return bd.Compound(parts)


# ---------------------------------------------------------------------------
# Pipe rack, supports, lugs
# ---------------------------------------------------------------------------
def pipe_rack():
    parts = []
    for x in (-2300.0, -1200.0, 0.0, 1200.0, 2200.0):
        zs = math.sqrt(max(0.0, CASING_R ** 2 - 1250.0 ** 2))
        parts.append(bd.Pos(x, -1250, (zs + 2145) / 2) * bd.Box(110, 110, 2145 - zs))
        parts.append(bd.Pos(x, -1250, 2145) * bd.Box(130, 600, 90))
        parts.append(bd.Plane(origin=(x, -1250, zs), z_dir=(0, 0, -1))
                     * bd.Cylinder(120, 26))
        for y, od in ((RACK_Y_FILL, 114), (RACK_Y_VENT, 168), (RACK_Y_PBU, 76)):
            parts.append(clamp((x, y, RACK_Z), (1, 0, 0), od, base=(x, y, 2190)))
    return bd.Compound(parts)


def casing_rings():
    parts = []
    for x in (-1800.0, -600.0, 600.0, 1800.0):
        parts.append(bd.Pos(x, 0, 0)
                     * (bd.Cylinder(CASING_R + 26, 44, rotation=(0, 90, 0))
                        - bd.Cylinder(CASING_R - 4, 44, rotation=(0, 90, 0))))
    return bd.Compound(parts)


def lifting_lugs():
    parts = []
    for x, th in ((-2100.0, -38.0), (2100.0, -38.0), (-2100.0, 38.0), (2100.0, 38.0)):
        p = casing_point(x, th)
        n = casing_normal(th)
        plane = bd.Plane(origin=p, x_dir=(1, 0, 0), z_dir=n)
        parts.append(plane * (bd.Pos(0, 0, -10) * bd.Cylinder(95, 20)))
        plate = bd.Pos(0, 0, 120) * bd.Box(150, 30, 240)
        plate = plate - (bd.Pos(0, 0, 200) * bd.Cylinder(38, 60, rotation=(90, 0, 0)))
        parts.append(plane * plate)
    return bd.Compound(parts)


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------
def build(cutaway=True):
    wedge = cut_wedge() if cutaway else None
    children = []

    def add(shape, label, color):
        if shape is None:
            return
        shape.label = label
        shape.color = color
        children.append(shape)

    tank = inner_tank()
    if wedge is not None:
        tank = tank - wedge
    add(tank, "inner_tank", C_STEEL)

    ins = insulation()
    if wedge is not None:
        ins = ins - wedge
    add(ins, "insulation", C_INSUL)

    casing = outer_casing()
    if wedge is not None:
        casing = casing - wedge
    add(casing, "outer_casing", C_CASING)

    add(internal_structure(wedge), "internal_structure", C_STEEL)
    add(casing_rings(), "casing_stiffener_rings", C_CASING)
    add(saddles(), "saddle_supports", C_FRAME)
    add(skid_frame(), "skid_frame", C_FRAME)
    add(foundation(), "foundation", C_DECK)

    noz, tops = top_nozzles()
    add(noz, "top_nozzles", C_STEEL)
    add(manhole(), "manhole", C_STEEL)

    add(fill_line(tops["fill"]), "lng_fill_line", C_PIPE)
    add(vent_line(tops["vent"]), "vent_line", C_PIPE)
    add(pbu_line(tops["pbu"]), "pressure_buildup_line", C_PIPE)
    add(fuel_supply(), "fuel_supply_line", C_PIPE)
    add(psv_assembly(tops["psv"]), "pressure_safety_valve", C_PSV)
    add(level_gauge(), "level_gauge", C_GAUGE)
    add(instruments(), "instruments", C_INSTR)
    add(pipe_rack(), "pipe_rack", C_FRAME)
    add(lifting_lugs(), "lifting_lugs", C_FRAME)

    return bd.Compound(children=children, label="lng_fuel_tank")
