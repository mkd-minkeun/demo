"""Propulsion: shafts, propellers, rudders, machinery seats, sea chests, piping."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import srgb, step

from lib.params import (C_BRONZE, C_DARK, C_HAZE_D, C_RED, C_STEEL, C_YELLOW)
from lib.parts import box, cyl, tube

SHAFT_Z = -3600.0
SHAFT_Y = 3100.0
SHAFT_X1 = -36000.0
SHAFT_X2 = -59500.0
PROP_X = -59800.0


def _propeller(side: float):
    """Five-blade controllable-pitch propeller on its shaft end."""
    parts = []
    hub = cyl(620.0, 1400.0, (PROP_X, side * SHAFT_Y, SHAFT_Z), (0.0, 90.0, 0.0))
    hub.label = "propeller_hub"
    hub.color = srgb(C_BRONZE)
    parts.append(hub)

    for i in range(5):
        ang = i * 72.0
        blade = bd.Pos(PROP_X, side * SHAFT_Y, SHAFT_Z) * bd.Box(260.0, 1150.0, 2900.0)
        blade = blade.rotate(bd.Axis.X, ang).rotate(bd.Axis.X, 0.0)
        blade = bd.Pos(PROP_X, side * SHAFT_Y, SHAFT_Z) * (
            bd.Box(240.0, 1100.0, 2800.0).rotate(bd.Axis.X, ang)
        )
        blade.color = srgb(C_BRONZE)
        parts.append(blade)

    cone = cyl(360.0, 900.0, (PROP_X - 900.0, side * SHAFT_Y, SHAFT_Z),
               (0.0, 90.0, 0.0))
    cone.color = srgb(C_BRONZE)
    parts.append(cone)
    return bd.Compound(children=parts, label=f"propeller:{'starboard' if side > 0 else 'port'}")


def _shaft_line(side: float):
    """Shaft, stern tube, bearings, brackets and shaft alley."""
    parts = []
    y = side * SHAFT_Y
    shaft = cyl(300.0, SHAFT_X1 - SHAFT_X2, (0.5 * (SHAFT_X1 + SHAFT_X2), y,
                                             SHAFT_Z), (0.0, 90.0, 0.0))
    shaft.label = "propeller_shaft"
    shaft.color = srgb(C_STEEL)
    parts.append(shaft)

    tube_ = cyl(520.0, 6500.0, (SHAFT_X2 + 3250.0, y, SHAFT_Z), (0.0, 90.0, 0.0))
    tube_.label = "stern_tube"
    tube_.color = srgb(C_HAZE_D)
    parts.append(tube_)

    for x in (SHAFT_X2 + 1200.0, SHAFT_X2 + 5200.0, SHAFT_X1 - 4000.0):
        parts.append(cyl(700.0, 500.0, (x, y, SHAFT_Z), (0.0, 90.0, 0.0)))

    # A-bracket supporting the shaft outside the hull
    parts.append(tube((SHAFT_X2 + 900.0, y, SHAFT_Z),
                      (SHAFT_X2 + 900.0, side * 1500.0, SHAFT_Z + 1400.0),
                      300.0))
    return bd.Compound(children=parts, label=f"shaft_line:{'starboard' if side > 0 else 'port'}")


def _rudder(side: float):
    """Semi-balanced spade rudder behind the propeller."""
    parts = []
    x = PROP_X + 2600.0
    y = side * SHAFT_Y
    stock = cyl(260.0, 4200.0, (x, y, SHAFT_Z + 1500.0))
    stock.color = srgb(C_STEEL)
    parts.append(stock)

    blade = box(1500.0, 320.0, 3400.0, (x - 200.0, y, SHAFT_Z - 900.0))
    blade.label = "rudder_blade"
    blade.color = srgb(C_DARK)
    parts.append(blade)

    parts.append(box(900.0, 260.0, 900.0, (x - 600.0, y, SHAFT_Z + 800.0)))
    return bd.Compound(children=parts, label=f"rudder:{'starboard' if side > 0 else 'port'}")


def _machinery():
    """Engine room: propulsion diesels, gearboxes, generators, auxiliaries."""
    parts = []
    for s in (-1.0, 1.0):
        y = s * 3100.0
        # Main diesel alternator set
        engine = box(11000.0, 3200.0, 3600.0, (-20000.0, y, -2200.0))
        engine.label = "main_engine"
        engine.color = srgb(C_HAZE_D)
        parts.append(engine)

        for i in range(6):
            parts.append(cyl(420.0, 900.0, (-24500.0 + i * 1800.0, y, -100.0)))

        # Gearbox and thrust block
        gear = box(3200.0, 2400.0, 2600.0, (-29000.0, y, -2400.0))
        gear.color = srgb(C_DARK)
        parts.append(gear)

        # Generator sets forward
        gen = box(5200.0, 2000.0, 2400.0, (-10000.0, s * 4200.0, -3000.0))
        gen.label = "generator"
        gen.color = srgb(C_YELLOW)
        parts.append(gen)

    # Auxiliary machinery: pumps, purifiers, compressors
    for x in (-8000.0, -14000.0, -26000.0, -32000.0):
        for s in (-1.0, 1.0):
            parts.append(box(1600.0, 1400.0, 1500.0, (x, s * 5200.0, -3400.0)))

    # Sea chests and cooling water boxes
    for s in (-1.0, 1.0):
        parts.append(box(2400.0, 700.0, 1400.0, (-18000.0, s * 6800.0, -3200.0)))

    return bd.Compound(children=parts, label="machinery")


def _piping():
    """Representative engine-room piping runs and exhaust uptakes."""
    parts = []
    for s in (-1.0, 1.0):
        y = s * 4600.0
        parts.append(tube((-28000.0, y, -800.0), (4000.0, y, -800.0), 320.0))
        parts.append(tube((-28000.0, y, -1400.0), (4000.0, y, -1400.0), 260.0))
        parts.append(tube((-28000.0, y, 200.0), (4000.0, y, 200.0), 420.0))
        # Exhaust uptake from engine room to funnel base
        parts.append(tube((-20000.0, s * 2400.0, 400.0),
                          (1500.0, s * 2400.0, 6200.0), 700.0))
    return bd.Compound(children=parts, label="engine_room_piping")


@step(out="../STEP/propulsion.step")
def propulsion():
    return bd.Compound(
        children=[
            _propeller(1.0),
            _propeller(-1.0),
            _shaft_line(1.0),
            _shaft_line(-1.0),
            _rudder(1.0),
            _rudder(-1.0),
            _machinery(),
            _piping(),
        ],
        label="propulsion",
    )


if __name__ == "__main__":
    propulsion()
