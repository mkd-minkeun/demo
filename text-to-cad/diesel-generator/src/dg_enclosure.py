"""Acoustic enclosure for the diesel generator set — a separate, optional item.

The brief lists the noise-shielding enclosure as a demountable panel frame that is
shown only when wanted, so it is kept out of the set assembly and built here as
its own model. Two variants are produced: the bare frame (`dg_enclosure`) and the
same frame with the acoustic panels fitted (`dg_enclosure_closed`).

The enclosure is sized to the set envelope, 4800 x 1900 x 2600 mm.
"""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import srgb, step

from lib.dg import C_IRON_D, C_WHITE
from lib.parts import box

ENCL_X0 = -260.0
ENCL_X1 = 4460.0
ENCL_Y = 900.0
ENCL_Z0 = -820.0
ENCL_Z1 = 1780.0

POST_X = (ENCL_X0, 1150.0, 2600.0, ENCL_X1)


def _enclosure(panels: bool):
    """Demountable enclosure: frame posts, rails, roof and removable panels."""
    parts = []

    for x in POST_X:
        for s in (-1.0, 1.0):
            p = box(80.0, 80.0, ENCL_Z1 - ENCL_Z0,
                    (x, s * ENCL_Y, 0.5 * (ENCL_Z0 + ENCL_Z1)))
            p.label = "frame_post"
            p.color = srgb(C_IRON_D)
            parts.append(p)

    for s in (-1.0, 1.0):
        for z in (ENCL_Z0 + 120.0, ENCL_Z1 - 90.0):
            parts.append(box(ENCL_X1 - ENCL_X0, 70.0, 70.0,
                             (0.5 * (ENCL_X0 + ENCL_X1), s * ENCL_Y, z)))

    for x in POST_X:
        parts.append(box(70.0, 2.0 * ENCL_Y, 70.0, (x, 0.0, ENCL_Z1 - 90.0)))

    if panels:
        for s in (-1.0, 1.0):
            for x0, x1 in ((ENCL_X0 + 80.0, 1070.0), (1230.0, 2520.0),
                           (2680.0, ENCL_X1 - 80.0)):
                pan = box(x1 - x0, 26.0, ENCL_Z1 - ENCL_Z0 - 260.0,
                          (0.5 * (x0 + x1), s * (ENCL_Y - 40.0),
                           0.5 * (ENCL_Z0 + ENCL_Z1)))
                pan.label = "acoustic_panel"
                pan.color = srgb(C_WHITE)
                parts.append(pan)

    roof = box(ENCL_X1 - ENCL_X0 - 120.0, 2.0 * ENCL_Y - 120.0, 40.0,
               (0.5 * (ENCL_X0 + ENCL_X1), 0.0, ENCL_Z1 - 50.0))
    roof.label = "enclosure_roof"
    roof.color = srgb(C_IRON_D)
    parts.append(roof)

    return bd.Compound(children=parts, label="acoustic_enclosure")


@step(out="../STEP/dg_enclosure.step")
def dg_enclosure():
    """Open enclosure frame with the removable panels taken off."""
    return _enclosure(panels=False)


@step(out="../STEP/dg_enclosure_closed.step")
def dg_enclosure_closed():
    """The enclosure with the acoustic panels fitted."""
    return _enclosure(panels=True)


if __name__ == "__main__":
    dg_enclosure()
    dg_enclosure_closed()
