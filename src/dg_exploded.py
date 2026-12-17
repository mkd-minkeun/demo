"""Exploded view: the set separated along the crankshaft axis and vertically.

Groups are pulled apart so the block, the crank train, the pistons and rods, the
heads, the turbocharger and the auxiliary systems each read on their own.
"""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step

from dg_aux import (_charge_air, _cooling_system, _exhaust_manifold,
                    _exhaust_run, _fuel_system, _intake_system, _lube_system,
                    _turbocharger)
from dg_engine import (_bank_block, _bed_frame, _crankcase, _crankshaft,
                       _flywheel_train, _head, _oil_pan, _piston, _rod,
                       _valve_train)
from dg_generator import dg_generator
from dg_mounting import dg_mounting
from lib.dg import N_CYL

# Pull distances, millimetres
D_CRANK_Z = -1500.0    # crank train dropped clear below the bed
D_PISTON = 950.0       # pistons lifted out of the bores
D_ROD = 520.0
D_HEAD = 1980.0        # heads above the block
D_VALVE = 700.0
D_TURBO_X = 900.0
D_TURBO_Z = 520.0
D_AUX_Y = -2150.0
D_GEN_X = 1250.0
D_MOUNT_Z = 0.0


def _moved(shape: bd.Shape, loc: bd.Location) -> bd.Shape:
    return shape.moved(loc)


@step(out="../STEP/dg_exploded.step")
def dg_exploded():
    children = []

    # Stationary group: bed, crankcase, oil pan, cylinder blocks
    base = [_bed_frame(), _crankcase(), _oil_pan()]
    for s in (1.0, -1.0):
        base.append(_bank_block(s))
    for b in base:
        b.label = b.label or "structure"
        children.append(b)

    # Crank train dropped clear below the bed
    crank = _crankshaft()
    crank.label = "crankshaft"
    children.append(_moved(crank, bd.Location((0.0, 0.0, D_CRANK_Z))))

    fly = _flywheel_train()
    fly.label = "flywheel_and_coupling"
    children.append(_moved(fly, bd.Location((D_GEN_X, 0.0, 0.0))))

    # Pistons and rods lifted out of the bores
    for s in (1.0, -1.0):
        for i in range(N_CYL):
            p = _piston(s, i)
            p.label = f"piston:{i + 1}"
            children.append(_moved(p, bd.Location((0.0, 0.0, D_PISTON))))
            r = _rod(s, i)
            r.label = f"connecting_rod:{i + 1}"
            children.append(_moved(r, bd.Location((0.0, 0.0, D_ROD))))

    # Heads and valve train above
    for s in (1.0, -1.0):
        for i in range(N_CYL):
            h = _head(s, i)
            h.label = f"head_assembly:{i + 1}"
            children.append(_moved(h, bd.Location((0.0, 0.0, D_HEAD))))
        v = _valve_train(s)
        v.label = "valve_train"
        children.append(_moved(v, bd.Location((0.0, 0.0, D_VALVE))))

    # Turbocharger and exhaust outboard
    t = _turbocharger()
    t.label = "turbocharger"
    children.append(_moved(t, bd.Location((D_TURBO_X, 0.0, D_TURBO_Z))))

    for s in (1.0, -1.0):
        m = _exhaust_manifold(s)
        m.label = "exhaust_manifold"
        children.append(_moved(m, bd.Location((0.0, s * 560.0, 0.0))))

    r = _exhaust_run()
    r.label = "exhaust_run"
    children.append(_moved(r, bd.Location((D_TURBO_X, 0.0, D_TURBO_Z + 900.0))))

    # Auxiliaries to port
    for f in (_charge_air, _fuel_system, _lube_system, _cooling_system,
              _intake_system):
        a = f()
        children.append(_moved(a, bd.Location((0.0, D_AUX_Y, 0.0))))

    g = dg_generator()
    g.label = "generator"
    children.append(_moved(g, bd.Location((D_GEN_X, 0.0, 0.0))))

    mnt = dg_mounting()
    mnt.label = "submarine_installation"
    children.append(_moved(mnt, bd.Location((0.0, 0.0, D_MOUNT_Z))))

    return bd.Compound(children=children, label="diesel_generator_exploded")


if __name__ == "__main__":
    dg_exploded()
