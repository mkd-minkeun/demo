"""Complete submarine diesel generator set.

`dg_set` is the machine as delivered: engine, auxiliaries, generator and the
resilient mounting with its acoustic enclosure frame. `dg_installed` adds the
engine room walkways, which belong to the compartment rather than the set.
"""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import step

from dg_aux import dg_aux
from dg_engine import dg_engine
from dg_generator import dg_generator
from dg_mounting import dg_mounting, dg_staging


@step(out="../STEP/dg_set.step")
def dg_set():
    e = dg_engine()
    e.label = "diesel_engine"
    a = dg_aux()
    a.label = "auxiliary_systems"
    g = dg_generator()
    g.label = "generator"
    m = dg_mounting()
    m.label = "submarine_installation"
    return bd.Compound(children=[e, a, g, m],
                       label="diesel_generator_set")


@step(out="../STEP/dg_installed.step")
def dg_installed():
    s = dg_set()
    s.label = "diesel_generator_set"
    w = dg_staging()
    w.label = "engine_room_staging"
    return bd.Compound(children=[s, w], label="diesel_generator_installed")


if __name__ == "__main__":
    dg_set()
    dg_installed()
