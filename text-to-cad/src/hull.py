"""Hull structure: shell, weather deck, waterline and boot-top bands, keel, bilge keels."""

from __future__ import annotations

from cadgen import build123d as bd
from cadgen import srgb, step

from lib.params import (C_ANTIFOUL, C_DARK, C_DECK, C_HAZE, C_RED, HALF_L)
from lib.shapes import (band_strip, deck_plate, hull_solid, hull_y_at_z,
                        keel_z)


def _keel_plate() -> bd.Shape:
    """Flat plate keel running along the bottom of the hull."""
    faces = []
    for x in lin_range(-0.44 * HALF_L, 0.44 * HALF_L, 9):
        zk = keel_z(x)
        faces.append(
            bd.Plane(origin=(x, 0.0, 0.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
            * bd.Polygon((-560.0, zk - 70.0), (560.0, zk - 70.0),
                         (560.0, zk + 150.0), (-560.0, zk + 150.0), align=None)
        )
    return bd.loft(faces)


def lin_range(a: float, b: float, n: int):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def _bilge_keel(side: float) -> bd.Shape:
    """Bilge keel fin, a passive roll-damping plate."""
    faces = []
    for x in (0.34 * HALF_L, 0.20 * HALF_L, 0.06 * HALF_L, -0.08 * HALF_L,
              -0.22 * HALF_L, -0.34 * HALF_L):
        z = 0.42 * keel_z(x) - 700.0
        y = hull_y_at_z(x, z)
        pts = [(y - 80.0, z + 380.0), (y + 560.0, z + 150.0),
               (y + 560.0, z - 150.0), (y - 80.0, z - 380.0)]
        if side < 0:
            pts = [(-a, b) for (a, b) in reversed(pts)]
        faces.append(
            bd.Plane(origin=(x, 0.0, 0.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
            * bd.Polygon(*pts, align=None)
        )
    return bd.loft(faces)


@step(out="../STEP/hull.step")
def hull():
    shell = hull_solid(n=19)
    shell.label = "hull_shell"
    shell.color = srgb(C_HAZE)

    deck = deck_plate()
    deck.label = "weather_deck"
    deck.color = srgb(C_DECK)

    wl_s = band_strip(-70.0, 70.0, side=1.0, out=24.0, thick=44.0)
    wl_s.label = "waterline:starboard"
    wl_s.color = srgb(C_RED)
    wl_p = band_strip(-70.0, 70.0, side=-1.0, out=24.0, thick=44.0)
    wl_p.label = "waterline:port"
    wl_p.color = srgb(C_RED)

    boot_s = band_strip(-1050.0, -150.0, side=1.0, out=18.0, thick=44.0)
    boot_s.label = "boot_top:starboard"
    boot_s.color = srgb(C_ANTIFOUL)
    boot_p = band_strip(-1050.0, -150.0, side=-1.0, out=18.0, thick=44.0)
    boot_p.label = "boot_top:port"
    boot_p.color = srgb(C_ANTIFOUL)

    keel = _keel_plate()
    keel.label = "flat_keel"
    keel.color = srgb(C_DARK)

    bk_s = _bilge_keel(1.0)
    bk_s.label = "bilge_keel:starboard"
    bk_s.color = srgb(C_DARK)
    bk_p = _bilge_keel(-1.0)
    bk_p.label = "bilge_keel:port"
    bk_p.color = srgb(C_DARK)

    return bd.Compound(
        children=[shell, deck, wl_s, wl_p, boot_s, boot_p, keel, bk_s, bk_p],
        label="hull_structure",
    )


if __name__ == "__main__":
    hull()
