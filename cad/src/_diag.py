import math
from cadgen import build123d as bd
from lib.shapes import _face_at, stations, half_beam, deck_z
from lib.params import HALF_L, DECK_PLATE

x_min, x_max, n = -0.985 * HALF_L, 0.985 * HALF_L, 41
xs = stations(n, x_min, x_max)
print("first xs", [round(v) for v in xs[:4]], "last", [round(v) for v in xs[-4:]])

for wind in ("cw", "ccw"):
    faces = []
    for x in xs:
        zd = deck_z(x)
        w = max(half_beam(x) - 170.0, 70.0)
        if wind == "cw":
            pts = [(-w, zd + DECK_PLATE), (w, zd + DECK_PLATE), (w, zd), (-w, zd)]
        else:
            pts = [(-w, zd), (w, zd), (w, zd + DECK_PLATE), (-w, zd + DECK_PLATE)]
        faces.append(_face_at(x, pts))
    bad = [(i, round(xs[i])) for i, f in enumerate(faces) if not f.is_valid or f.area < 1.0]
    print(wind, "invalid faces:", bad)
    ok = None
    for k in range(2, len(faces) + 1):
        try:
            bd.loft(faces[:k])
            ok = k
        except Exception:
            print("  ", wind, "first failing prefix ends at", k - 1, "x=", round(xs[k - 1]))
            break
    print("  ", wind, "max ok prefix:", ok)
