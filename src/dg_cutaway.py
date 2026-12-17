"""Cutaway: cylinder No. 1 opened up along the starboard bank's axial plane.

The cut removes the outboard half of the starboard bank from the front of the
engine through the first cylinder, so the piston, the combustion chamber, the
valves and the water jacket of cylinder 1 are exposed in section while the other
fifteen cylinders stay whole.

The section face is the starboard bank's axial plane. Its outward normal in
assembly coordinates is (0, cos30, -sin30), so the camera that looks straight at
it is `{"direction": [0, -0.866, 0.5]}`.
"""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step

from dg_aux import dg_aux
from dg_engine import dg_engine
from dg_generator import dg_generator
from lib.dg import BANK_TILT, bank_at, clip_tool, cyl_x

# Window around cylinder 1: from just behind the front cover to the far side of
# the first bore, and from below the crankcase to above the valve cover.
CUT_X0 = -450.0
CUT_X1 = 560.0
CUT_Z0 = -600.0
CUT_Z1 = 1500.0
CUT_Y = -70.0      # bank-local; everything outboard of this is removed


def _section_tool():
    """Box occupying the outboard half of the starboard bank at cylinder 1."""
    return bank_at(1.0, 0.5 * (CUT_X0 + CUT_X1), CUT_Y + 1300.0,
                   0.5 * (CUT_Z0 + CUT_Z1)) * bd.Box(
        CUT_X1 - CUT_X0, 2600.0, CUT_Z1 - CUT_Z0)


@step(out="../STEP/dg_cutaway.step")
def dg_cutaway():
    tool = _section_tool()

    e = clip_tool(dg_engine(), tool, label="engine_section")
    e.label = "diesel_engine_section"

    a = clip_tool(dg_aux(), tool, label="auxiliaries_section")
    a.label = "auxiliary_systems_section"

    g = dg_generator()
    g.label = "generator"

    return bd.Compound(children=[e, a, g], label="diesel_generator_cutaway")


if __name__ == "__main__":
    dg_cutaway()
