"""Auxiliary systems: turbocharger, charge-air cooler, fuel, lube, cooling, exhaust.

The systems are laid out the way a marine V16 is dressed: exhaust manifolds run
along the outboard face of each bank into a single turbocharger at the rear, the
compressor feeds a charge-air cooler in the vee, and the fuel, lube and cooling
equipment hangs off the front and port side of the engine.
"""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import srgb, step

from lib.dg import (BANK_HW, BLOCK_X1, CX, CYL_X0, C_ALU, C_BLUE, C_COPPER,
                    C_DARK, C_EXH, C_GREEN, C_INSUL, C_IRON, C_IRON_D, C_RED,
                    C_STEEL, C_YELLOW, N_CYL, bank_point, cyl_x)
from lib.parts import box, cyl, tube

MANIFOLD_Y = 854.0
MANIFOLD_Z = 792.0
VALLEY_Z = 1290.0


# ------------------------------------------------------------------- exhaust
def _exhaust_manifold(side: float):
    """Water-cooled manifold along the outboard face, one branch per cylinder."""
    parts = []
    y = side * MANIFOLD_Y
    main = tube((40.0, y, MANIFOLD_Z), (BLOCK_X1 - 40.0, y, MANIFOLD_Z), 176.0)
    main.label = "exhaust_manifold"
    main.color = srgb(C_INSUL)
    parts.append(main)

    for i in range(N_CYL):
        x = cyl_x(i)
        p = bank_point(side, x, BANK_HW - 20.0, 900.0)
        parts.append(tube(p, (x, y, MANIFOLD_Z), 104.0))

    end = cyl(96.0, 60.0, (BLOCK_X1 - 40.0, y, MANIFOLD_Z), (0.0, 90.0, 0.0))
    parts.append(end)
    return bd.Compound(children=parts,
                       label="exhaust_system:" + ("starboard" if side > 0 else "port"))


def _turbocharger():
    """Turbine, bearing housing, compressor and the ducting at the rear."""
    parts = []

    turbine = cyl(178.0, 150.0, (2700.0, 0.0, 1275.0), (0.0, 90.0, 0.0))
    turbine.label = "turbine_housing"
    turbine.color = srgb(C_EXH)
    parts.append(turbine)

    scroll = (bd.Torus(148.0, 66.0).rotate(bd.Axis.Y, 90.0))
    scroll = bd.Pos(2700.0, 0.0, 1275.0) * scroll
    scroll.label = "turbine_scroll"
    scroll.color = srgb(C_EXH)
    parts.append(scroll)

    bearing = cyl(98.0, 210.0, (2860.0, 0.0, 1275.0), (0.0, 90.0, 0.0))
    bearing.label = "bearing_housing"
    bearing.color = srgb(C_IRON_D)
    parts.append(bearing)

    comp = cyl(196.0, 160.0, (3020.0, 0.0, 1275.0), (0.0, 90.0, 0.0))
    comp.label = "compressor_housing"
    comp.color = srgb(C_ALU)
    parts.append(comp)

    comp_scroll = (bd.Torus(166.0, 70.0).rotate(bd.Axis.Y, 90.0))
    comp_scroll = bd.Pos(3020.0, 0.0, 1275.0) * comp_scroll
    comp_scroll.label = "compressor_scroll"
    comp_scroll.color = srgb(C_ALU)
    parts.append(comp_scroll)

    inlet = cyl(104.0, 150.0, (3105.0, 0.0, 1275.0), (0.0, 90.0, 0.0))
    inlet = inlet - cyl(88.0, 170.0, (3105.0, 0.0, 1275.0), (0.0, 90.0, 0.0))
    inlet.label = "compressor_inlet"
    inlet.color = srgb(C_STEEL)
    parts.append(inlet)

    # Exhaust trunk from both manifolds into the turbine inlet
    for s in (-1.0, 1.0):
        parts.append(tube((BLOCK_X1 - 40.0, s * MANIFOLD_Y, MANIFOLD_Z),
                          (2600.0, s * 250.0, 1150.0), 150.0))
        parts.append(tube((2600.0, s * 250.0, 1150.0),
                          (2650.0, s * 90.0, 1225.0), 150.0))

    return bd.Compound(children=parts, label="turbocharger")


def _charge_air():
    """Charge-air cooler in the vee plus the ducts to and from the compressor."""
    parts = []

    core = box(2100.0, 620.0, 300.0, (1180.0, 0.0, VALLEY_Z))
    core.label = "charge_air_cooler"
    core.color = srgb(C_ALU)
    parts.append(core)

    for s in (-1.0, 1.0):
        tank = box(220.0, 660.0, 360.0, (150.0, s * 0.0, VALLEY_Z))
        tank.color = srgb(C_ALU)
        parts.append(tank)

    for i in range(9):
        x = 250.0 + 232.0 * i
        parts.append(box(16.0, 600.0, 320.0, (x, 0.0, VALLEY_Z)))

    # Compressor discharge up into the cooler
    parts.append(tube((3020.0, 0.0, 1400.0), (3020.0, 0.0, 1520.0), 170.0))
    parts.append(tube((3020.0, 0.0, 1520.0), (2320.0, 0.0, 1500.0), 170.0))
    parts.append(tube((2320.0, 0.0, 1500.0), (2320.0, 0.0, VALLEY_Z + 150.0), 170.0))

    # Cooler outlets down the vee to each bank's intake manifold
    for s in (-1.0, 1.0):
        y = s * 250.0
        parts.append(tube((300.0, s * 300.0, VALLEY_Z - 150.0),
                          (300.0, y, 1000.0), 132.0))
        parts.append(tube((300.0, y, 1000.0), (BLOCK_X1 - 60.0, y, 1000.0), 132.0))
        for i in range(N_CYL):
            x = cyl_x(i)
            p = bank_point(s, x, -(BANK_HW - 30.0), 880.0)
            parts.append(tube((x, y, 1000.0), p, 78.0))

    return bd.Compound(children=parts, label="charge_air_system")


# ---------------------------------------------------------------------- fuel
def _fuel_system():
    """High-pressure pump, filters and sixteen injector lines."""
    parts = []

    pump = box(520.0, 230.0, 300.0, (420.0, 645.0, 120.0))
    pump.label = "injection_pump"
    pump.color = srgb(C_GREEN)
    parts.append(pump)

    gov = box(230.0, 260.0, 240.0, (120.0, 645.0, 150.0))
    gov.color = srgb(C_DARK)
    parts.append(gov)

    filt = cyl(120.0, 420.0, (760.0, 700.0, 330.0))
    filt.label = "fuel_filter"
    filt.color = srgb(C_GREEN)
    parts.append(filt)
    parts.append(cyl(150.0, 40.0, (760.0, 700.0, 560.0)))

    for s in (-1.0, 1.0):
        for i in range(N_CYL):
            x = cyl_x(i)
            inj = bank_point(s, x, 0.0, 925.0)
            parts.append(tube((420.0 + 20.0 * i, 645.0, 270.0), inj, 17.0))

    return bd.Compound(children=parts, label="fuel_injection_system")


# ---------------------------------------------------------------------- lube
def _lube_system():
    """Oil pump, duplex filters, gallery and the cooler feed."""
    parts = []

    pump = box(300.0, 240.0, 260.0, (-140.0, 0.0, -430.0))
    pump.label = "lube_oil_pump"
    pump.color = srgb(C_YELLOW)
    parts.append(pump)

    for i, x in enumerate((-120.0, 60.0)):
        f = cyl(128.0, 400.0, (x, -700.0, 200.0))
        f.label = f"lube_oil_filter:{i + 1}"
        f.color = srgb(C_YELLOW)
        parts.append(f)
        parts.append(cyl(150.0, 34.0, (x, -700.0, 420.0)))

    for s in (-1.0, 1.0):
        g = tube((0.0, s * 610.0, 170.0), (BLOCK_X1, s * 610.0, 170.0), 56.0)
        g.label = "main_oil_gallery"
        g.color = srgb(C_STEEL)
        parts.append(g)

    parts.append(tube((CX, -610.0, 170.0), (CX, -690.0, 200.0), 46.0))
    parts.append(tube((CX, 610.0, 170.0), (CX, 690.0, 200.0), 46.0))

    return bd.Compound(children=parts, label="lubrication_system")


# ------------------------------------------------------------------- cooling
def _cooling_system():
    """Fresh-water heat exchanger, circulation pump and connecting pipework."""
    parts = []

    hx = cyl(190.0, 1000.0, (1150.0, -742.0, 430.0), (0.0, 90.0, 0.0))
    hx.label = "heat_exchanger"
    hx.color = srgb(C_RED)
    parts.append(hx)

    for x in (700.0, 1600.0):
        parts.append(cyl(205.0, 60.0, (x, -742.0, 430.0), (0.0, 90.0, 0.0)))

    for x in (760.0, 1540.0):
        parts.append(box(90.0, 300.0, 120.0, (x, -610.0, 430.0)))

    pump = cyl(150.0, 260.0, (-160.0, -560.0, 120.0), (0.0, 90.0, 0.0))
    pump.label = "cooling_water_pump"
    pump.color = srgb(C_BLUE)
    parts.append(pump)

    parts.append(tube((-160.0, -560.0, 120.0), (-160.0, -742.0, 300.0), 92.0))
    parts.append(tube((-160.0, -742.0, 300.0), (650.0, -742.0, 430.0), 92.0))

    for s in (-1.0, 1.0):
        parts.append(tube((300.0, s * 560.0, 300.0), (1150.0, s * 700.0, 430.0), 70.0))

    return bd.Compound(children=parts, label="cooling_system")


# ------------------------------------------------------- exhaust run and intake
def _exhaust_run():
    """Lagged exhaust riser from the turbine to the hull penetration flange."""
    parts = []

    riser = tube((2700.0, 0.0, 1390.0), (2700.0, 0.0, 1450.0), 260.0)
    riser.label = "exhaust_riser"
    riser.color = srgb(C_INSUL)
    parts.append(riser)

    bend = tube((2700.0, 0.0, 1450.0), (2450.0, 0.0, 1450.0), 250.0)
    parts.append(bend)

    run = tube((2450.0, 0.0, 1450.0), (1500.0, 0.0, 1450.0), 250.0)
    run.label = "exhaust_pipe"
    run.color = srgb(C_INSUL)
    parts.append(run)

    parts.append(tube((1500.0, 0.0, 1450.0), (1500.0, -950.0, 1450.0), 250.0))

    for x in (2550.0, 2100.0, 1700.0):
        parts.append(cyl(290.0, 70.0, (x, 0.0, 1450.0), (0.0, 90.0, 0.0)))

    return bd.Compound(children=parts, label="exhaust_run")


def _intake_system():
    """Air filter housing and the snorkel connection flange."""
    parts = []

    filt = cyl(300.0, 520.0, (3420.0, 0.0, 1275.0), (0.0, 90.0, 0.0))
    filt.label = "air_filter_housing"
    filt.color = srgb(C_BLUE)
    parts.append(filt)

    parts.append(cyl(330.0, 40.0, (3160.0, 0.0, 1275.0), (0.0, 90.0, 0.0)))
    parts.append(tube((3105.0, 0.0, 1275.0), (3160.0, 0.0, 1275.0), 200.0))

    neck = tube((3420.0, 0.0, 1535.0), (3420.0, 0.0, 1740.0), 200.0)
    neck.label = "snorkel_duct"
    neck.color = srgb(C_BLUE)
    parts.append(neck)

    flange = cyl(260.0, 40.0, (3420.0, 0.0, 1760.0))
    flange.label = "snorkel_flange"
    flange.color = srgb(C_STEEL)
    parts.append(flange)

    return bd.Compound(children=parts, label="air_intake_system")


@step(out="../STEP/dg_aux.step")
def dg_aux():
    return bd.Compound(
        children=[
            _exhaust_manifold(1.0),
            _exhaust_manifold(-1.0),
            _turbocharger(),
            _charge_air(),
            _fuel_system(),
            _lube_system(),
            _cooling_system(),
            _exhaust_run(),
            _intake_system(),
        ],
        label="diesel_auxiliaries",
    )


if __name__ == "__main__":
    dg_aux()
