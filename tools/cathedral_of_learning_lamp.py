"""Cathedral of Learning lamp (Allen, 2026-12-05: "next I want to make the cathedral of learning in pittsburgh, go do
research so we get the design perfect, and end up something like this https://zedprints.com/products/cathedral-of-learning
size can be modified to fix the x2d").

The building (University of Pittsburgh; Charles Klauder, 1926-1937; 42 floors, 535 ft / 163 m; steel frame faced with
Indiana limestone). Its massing here is measured, not guessed:

- Heights and the plan of every tower block from the USGS 3DEP airborne LiDAR (PA_WesternPA_2_2019, about 8 points per
  m2; the AWS public copy, read with `photos/cathedral-of-learning/lidar/`, not in git), turned 43.4 degrees to the
  building's own axes. The crown's top points come back classed as noise (class 18); they are used. Heights are above
  the low (Forbes Avenue side) grade, 276.5 m above sea level: then the crown's pinnacles stand 163-164 m, the
  published 535 ft. The lawn side is 3.5 m higher.
- The base's outline from OpenStreetMap (way 841117946, ODbL; it matches the LiDAR roofs), its roofs from the LiDAR.
- Facade patterns (piers, window bays, the tall tracery windows at the top of each block, the crown's turrets and open
  belvedere, the mast) from Wikimedia Commons photos of every side, kept in `photos/cathedral-of-learning/commons/`.

Axes: u toward the northeast (the lawn, the main entrance), v toward the northwest. In the model the northeast face
is the front (-y), the northwest face is on the right (+x). Blocks (metres; u, v ranges; top):

    shaft      29 x 27      to 125   (corners stepped: 116.5, 108.5; clasping buttresses to 90)
    crown      28.5 x 18.5  to 147.5 (its long sides flush with the upper crown)
    lantern    19 x 18.5    to 158.5 (roof 153; an open belvedere of three arches on each face; corner turrets
                                      with pinnacles to 164.5; the radio mast to 171)
    NE bay     11.75 x 18.5 to 48.5  (the main entrance below)
    NW and SE wings 18 x 12.5 to 63
    SW block   10.75 x 18.5 to 97.5, then 13 x 18.5 to 40
    base       the OSM outline, 80 x 102 m, to 20.5 (the long front arms to 14)

As a lamp (like the ZedPrints one): white or clear filament, hollow (1.2 mm walls), windows recessed to a 0.45 mm skin
(one printed line; Allen, 2026-12-05: thinner rather than holes) so they glow, the piers standing 1.6 mm proud so they
stay darker, as by night. Pieces, cut at the base's roof:

- the tower (everything above the roof, plus the NE bay down to the ground and an 8 mm hidden foot), standing, 243 mm;
  inside, 11 rooms whose ceilings all slope at 45 degrees, the walls between them 1.2 mm, all open at the bottom so the
  light shines straight in (Allen, 2026-12-06, printing it in white PLA); where the NE bay stands in front of the base,
  the cut follows a 45-degree slope per column so neither piece prints over air, starting 0.6 mm behind the front
  (SEAM_BAND) so the base's first layer there is not a knife edge;
- the base (the real ground floor, OSM outline), upside down on its roof: a socket with crush ribs (the Taipei's tested
  0.20 mm gap and 0.10 mm bite), a hollow over the light, the light (Allen's 59 mm puck) in a round pocket 0.4 mm
  round it (the Taipei's tested fit; its wall hangs from the base above, see light_ring), a cable slot;
- the two long front arms (lower than the base's roof, so they can't print with it upside down), twins, glued into
  shallow pockets in the base's front corners (0.15 mm gap, untested).

    python -I tools/cathedral_of_learning_lamp.py --template <his X2D .3mf> [--no-print-file]

writes output/cathedral-of-learning-lamp/: mockup.glb, mockup-lit.glb (pictures are rendered from these),
cathedral-lamp-2-plates.3mf (his X2D settings and filament list when --template is given; plate 1 the tower, filament 1, 0.12 mm, 8 walls, Arachne, seam Back, 8 mm brim;
plate 2 the base and arms upside down, filament 2, 0.16 mm, Arachne, an 8 mm brim on the base) and PRINT_NOTES.md.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import manifold3d as m3d
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

M, CS = m3d.Manifold, m3d.CrossSection
ADD = m3d.OpType.Add

SCALE = 640.0                 # 1:640: the tower piece 243 mm tall (Allen's X2D: 256), the whole lamp 267 mm
K = 1000.0 / SCALE            # mm per metre
UC, VC = 11.25, -6.75         # the tower's centre, metres (building axes)
Z_SPLIT = 20.5                # m: the base's roof, where the two pieces meet

WALL = 1.2                    # mm
WIN = 0.45                    # windows recessed to a 0.45 mm skin, one printed line (Allen, 2026-12-05: thinner, not holes)
PIER = 1.0                    # m: piers stand out from the wall (LiDAR: the shaft's piers 1 m proud)
ROOF = 1.6                    # mm: roofs over the hollow

# Floors (m): the tower's office floors, 3.85 m apart from the base's roof up (42 floors to the crown).
FLOOR0, FLOOR_H = 21.2, 3.85
SILL, HEAD = 0.7, 3.25        # window from floor + SILL to floor + HEAD
CHANNEL = 0.3                 # mm: each column of windows sits in a strip recessed this much

# Blocks: u range, v range (metres, building axes), top (m: the parapet's top), the roof inside (m).
BLOCKS = {
    "shaft":   dict(u=(-3.25, 25.75), v=(-20.25, 6.75), top=125.0),
    "crown":   dict(u=(-3.0, 25.5), v=(-16.0, 2.5), top=147.5),
    "lantern": dict(u=(1.75, 20.75), v=(-16.0, 2.5), top=158.5, roof=153.0),
    "ne_bay":  dict(u=(25.75, 37.5), v=(-16.0, 2.5), top=48.5),
    "nw_wing": dict(u=(2.25, 20.25), v=(6.75, 19.25), top=63.0),
    "se_wing": dict(u=(2.25, 20.25), v=(-32.75, -20.25), top=63.0),
    "sw_tall": dict(u=(-14.0, -3.25), v=(-16.0, 2.5), top=97.5),
    "sw_low":  dict(u=(-27.0, -14.0), v=(-16.0, 2.5), top=40.0),
}
MAST = dict(u=UC, v=-6.75, z1=171.0, r=0.5)      # the radio mast (WPTS and the W3YJ repeater), m

# The base: rectangles (u0, u1, v0, v1, top) from the OSM outline (way 841117946) and the LiDAR roofs. The south-west
# pavilions' roofs read 17.5-18 m; they are kept at the main roof's 20.5 so the base can print upside down on its roof.
BASE_RECTS = [
    (-27.5, 34.4, -38.6, 28.4, 20.5),              # the main block
    (-43.5, -27.5, -37.0, -24.0, 20.5),            # south-west pavilions and the strip between them
    (-44.5, -43.5, -31.7, -29.5, 20.5),
    (-33.3, -27.5, -24.0, 13.9, 20.5),
    (-34.7, -33.3, -18.5, -15.7, 20.5), (-35.4, -33.3, -9.0, -1.2, 20.5), (-35.0, -33.3, 5.4, 8.1, 20.5),
    (-43.0, -27.5, 13.9, 26.6, 20.5),
    (-44.4, -43.0, 18.6, 21.7, 20.5),
    # bays along the north-west and south-east sides (about 1.3 m out)
    (-23.4, -18.9, 28.4, 29.6, 20.5), (-2.4, 2.3, 28.4, 29.7, 20.5), (6.7, 14.7, 28.4, 30.1, 20.5),
    (18.6, 23.4, 28.4, 29.7, 20.5),
    (-23.4, -18.6, -39.9, -38.6, 20.5), (-2.1, 2.7, -40.0, -38.6, 20.5), (6.6, 14.5, -40.7, -38.6, 20.5),
    (18.6, 23.3, -40.1, -38.6, 20.5),
    # bays on the front
    (34.4, 35.8, 12.1, 16.8, 20.5), (34.4, 35.8, -26.8, -22.2, 20.5),
    # the two long front arms (LiDAR roofs 14 m)
    (24.4, 34.4, 28.4, 44.5, 14.0), (27.5, 31.3, 44.5, 45.8, 14.0),
    (24.7, 34.6, -54.7, -38.6, 14.0), (27.7, 31.3, -56.2, -54.7, 14.0),
]


def X(v: float) -> float:
    return (v - VC) * K


def Y(u: float) -> float:
    return -(u - UC) * K


def Z(h: float) -> float:
    return h * K


def rect_xy(u: tuple, v: tuple) -> tuple[float, float, float, float]:
    xs, ys = sorted((X(v[0]), X(v[1]))), sorted((Y(u[0]), Y(u[1])))
    return xs[0], xs[1], ys[0], ys[1]


def box(r: tuple, z0: float, z1: float) -> M:
    x0, x1, y0, y1 = r
    return M.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


# --------------------------------------------------------------------------------------------- faces and drawing

def edges(r: tuple) -> dict[str, tuple]:
    """The four faces of a model rectangle as edges (p, q) going round anticlockwise, so the outside is on the right.
    Named by compass: front (-y) is the northeast face."""
    x0, x1, y0, y1 = r
    return {"ne": ((x0, y0), (x1, y0)), "nw": ((x1, y0), (x1, y1)), "sw": ((x1, y1), (x0, y1)),
            "se": ((x0, y1), (x0, y0))}


def on_edge(m: M, edge: tuple) -> M:
    """A solid drawn in face coordinates (s along the face, seen from outside left to right, from p; d into the wall,
    0 on its face; z up) put on the face."""
    (px, py), (qx, qy) = edge
    L = math.hypot(qx - px, qy - py)
    ex, ey = (qx - px) / L, (qy - py) / L
    mat = np.array([[ex, -ey, 0.0, px], [ey, ex, 0.0, py], [0.0, 0.0, 1.0, 0.0]])
    return m.transform(mat)


def edge_len(edge: tuple) -> float:
    (px, py), (qx, qy) = edge
    return math.hypot(qx - px, qy - py)


def slab(cs: CS, d0: float, d1: float) -> M:
    """A shape drawn in (s, z) made solid from depth d0 to d1 into the wall (negative: out in front of it)."""
    return cs.extrude(d1 - d0).translate([0, 0, -d1]).rotate([90, 0, 0])


def rect2(s0: float, s1: float, z0: float, z1: float) -> CS:
    return CS.square([s1 - s0, z1 - z0]).translate([s0, z0])


def pointed(s0: float, s1: float, z0: float, z1: float, segs: int = 24) -> CS:
    """A Gothic opening from s0 to s1, z0 to its point at z1 (an equilateral arch if there is room, else flatter)."""
    w = s1 - s0
    rise = max(min(0.866 * w, z1 - z0), 0.5 * w)
    zs = z1 - rise
    # Two arcs of radius R centred on the springing line at s0 + R and s1 - R: each passes through its own
    # springing point and the apex (R = w gives the equilateral arch).
    R = (w * w / 4 + rise * rise) / w
    c1, c2 = s0 + R, s1 - R
    arch = CS.circle(R, segs * 2).translate([c1, zs]) ^ CS.circle(R, segs * 2).translate([c2, zs])
    arch = arch ^ rect2(s0, s1, zs, z1 + 1)
    body = rect2(s0, s1, z0, zs + 1e-3) if zs > z0 else CS()
    return (body + arch) ^ rect2(s0 - 1, s1 + 1, z0, z1)


def floors(z0: float, z1: float) -> list[float]:
    """Floor levels (m) whose windows fit between z0 and z1."""
    out, f = [], FLOOR0
    while f + HEAD <= z1 + 1e-6:
        if f + SILL >= z0 - 1e-6:
            out.append(f)
        f += FLOOR_H
    return out


# Face plans: segments across a face, left to right as seen from outside, widths in metres (scaled to fit).
#   ("P", w)              a pier, standing PIER proud, its top at the block's top (small pinnacle)
#   ("S", w)              a pier with a slit window up it (one per floor)
#   ("C", w)              a corner (plain wall)
#   ("B", w, n, head)     a bay of n lights, a window on every floor; head: "arch" (the top windows pointed),
#                         "open" (runs to the top), or ("tracery", z0, z1) (a tall Gothic window spanning the bay)
def plan_shaft(w: float, centre_head) -> list:
    c = w - 21.0
    return [("C", 3.0), ("S", 2.5), ("B", 3.5, 2, "arch"), ("P", 1.5), ("B", c, 4, centre_head), ("P", 1.5),
            ("B", 3.5, 2, "arch"), ("S", 2.5), ("C", 3.0)]


FACES = {
    "shaft": dict(ne=plan_shaft(27.0, "open"), sw=plan_shaft(27.0, "open"),
                  nw=plan_shaft(29.0, ("tracery", 107.0, 123.0)), se=plan_shaft(29.0, ("tracery", 107.0, 123.0))),
    "crown": dict(ne=[("P", 3.0), ("S", 2.5), ("B", 7.5, 4, ("tracery", 129.5, 145.5)), ("S", 2.5), ("P", 3.0)],
                  sw=[("P", 3.0), ("S", 2.5), ("B", 7.5, 4, ("tracery", 129.5, 145.5)), ("S", 2.5), ("P", 3.0)],
                  nw=[("C", 1.5), ("B", 1.75, 1, "arch"), ("C", 1.5), ("P", 3.0), ("S", 2.5), ("B", 8.0, 4, ("tracery", 129.5, 145.5)),
                      ("S", 2.5), ("P", 3.0), ("C", 1.5), ("B", 1.75, 1, "arch"), ("C", 1.5)],
                  se=[("C", 1.5), ("B", 1.75, 1, "arch"), ("C", 1.5), ("P", 3.0), ("S", 2.5), ("B", 8.0, 4, ("tracery", 129.5, 145.5)),
                      ("S", 2.5), ("P", 3.0), ("C", 1.5), ("B", 1.75, 1, "arch"), ("C", 1.5)]),
    "ne_bay": dict(ne=[("P", 3.0), ("S", 2.0), ("B", 8.5, 4, ("tracery", 33.5, 46.5)), ("S", 2.0), ("P", 3.0)],
                   nw=[("P", 1.5), ("B", 3.25, 2, "arch"), ("P", 2.25), ("B", 3.25, 2, "arch"), ("P", 1.5)],
                   se=[("P", 1.5), ("B", 3.25, 2, "arch"), ("P", 2.25), ("B", 3.25, 2, "arch"), ("P", 1.5)]),
    "nw_wing": dict(nw=[("P", 5.4), ("B", 7.2, 4, ("tracery", 46.5, 61.5)), ("P", 5.4)],
                    ne=[("P", 3.0), ("B", 2.7, 2, "arch"), ("P", 2.6), ("B", 2.7, 2, "arch"), ("P", 1.5)],
                    sw=[("P", 1.5), ("B", 2.7, 2, "arch"), ("P", 2.6), ("B", 2.7, 2, "arch"), ("P", 3.0)]),
    "se_wing": dict(se=[("P", 5.4), ("B", 7.2, 4, ("tracery", 46.5, 61.5)), ("P", 5.4)],
                    ne=[("P", 1.5), ("B", 2.7, 2, "arch"), ("P", 2.6), ("B", 2.7, 2, "arch"), ("P", 3.0)],
                    sw=[("P", 3.0), ("B", 2.7, 2, "arch"), ("P", 2.6), ("B", 2.7, 2, "arch"), ("P", 1.5)]),
    "sw_tall": dict(sw=[("P", 3.0), ("S", 2.0), ("B", 8.5, 4, ("tracery", 81.5, 96.0)), ("S", 2.0), ("P", 3.0)],
                    nw=[("P", 1.5), ("B", 3.5, 2, "arch"), ("P", 1.0), ("B", 3.5, 2, "arch"), ("P", 1.25)],
                    se=[("P", 1.25), ("B", 3.5, 2, "arch"), ("P", 1.0), ("B", 3.5, 2, "arch"), ("P", 1.5)]),
    "sw_low": dict(sw=[("P", 3.0), ("B", 4.0, 2, "arch"), ("P", 4.5), ("B", 4.0, 2, "arch"), ("P", 3.0)],
                   nw=[("P", 1.5), ("B", 3.0, 2, "arch"), ("P", 4.0), ("B", 3.0, 2, "arch"), ("P", 1.5)],
                   se=[("P", 1.5), ("B", 3.0, 2, "arch"), ("P", 4.0), ("B", 3.0, 2, "arch"), ("P", 1.5)]),
}


class Facade:
    """Collects, for a face: pieces to add (piers), cuts (windows, to the skin), and panes (for the lit pictures)."""

    def __init__(self):
        self.add: list[M] = []
        self.cut: list[M] = []
        self.panes: list[M] = []

    def window(self, cs: CS, edge: tuple, depth: float = WALL - WIN, front: float = -PIER * K - 1.0):
        self.cut.append(on_edge(slab(cs, front, depth), edge))
        self.panes.append(on_edge(slab(cs, depth - 0.05, depth), edge))

    def channel(self, cs: CS, edge: tuple, depth: float = CHANNEL, front: float = -PIER * K - 1.0):
        """A shallow recess (no glass): a column of windows reads as one tall strip, as on the building, where the
        spandrels between the windows sit back with the glass and only the stone ribs stand at the face."""
        self.cut.append(on_edge(slab(cs, front, depth), edge))


def tracery(s0: float, s1: float, z0: float, z1: float, n: int) -> CS:
    """A tall Gothic window (mm): the opening less its stone: mullions between the n lights, a transom at every floor,
    and in the head two smaller pointed arches and a ring over them."""
    w = s1 - s0
    hole = pointed(s0, s1, z0, z1)
    bar, tr = 0.32 * K, 0.55 * K
    bars = []
    for i in range(1, n):
        s = s0 + w * i / n
        bars.append(rect2(s - bar / 2, s + bar / 2, z0, z1))
    zs = z1 - 0.866 * w
    for f in floors(z0 / K - 1.0, zs / K):
        zf = Z(f + HEAD + 0.15)
        if z0 + 1.0 < zf < zs - 0.5:
            bars.append(rect2(s0, s1, zf, zf + tr))
    # the head: two sub-arches springing at zs over each half, a ring above them
    for a, b in ((s0, s0 + w / 2), (s0 + w / 2, s1)):
        outer = pointed(a, b, zs - 0.5, zs + 0.866 * (b - a))
        inner = pointed(a + bar, b - bar, zs - 0.6, zs + 0.866 * (b - a) - bar * 1.6)
        bars.append(outer - inner)
    r = w * 0.17
    cz = zs + 0.866 * w * 0.68
    bars.append(CS.circle(r, 40).translate([s0 + w / 2, cz]) - CS.circle(r - bar, 40).translate([s0 + w / 2, cz]))
    stone = CS.batch_boolean(bars, ADD) ^ hole
    return hole - stone


def facade(plan: list, edge: tuple, z_lo: float, z_hi: float, top: float, fa: Facade, pier_from: float,
           corbel: bool = False) -> None:
    """Draw a face plan on a face (edge). z_lo, z_hi in metres: where its windows go; top: the block's top (m).
    corbel: the piers start out of the wall at 45 degrees (where nothing is under them: the crown's piers over the
    shaft's windows), so they print standing without supports."""
    L = edge_len(edge)
    total = sum(seg[1] for seg in plan)
    k = L / total
    s = 0.0
    Pd = PIER * K
    for seg in plan:
        kind, w = seg[0], seg[1] * k
        s0, s1 = s, s + w
        s = s1
        if kind in ("P", "S"):
            # The pier: standing out PIER from the face, from where it can stand (the base's roof or the block
            # below it) to just under the top, a small pyramid cap on it.
            zt = Z(top) - 0.6
            zb = Z(pier_from)
            body = slab(rect2(s0, s1, zb + (Pd if corbel else 0.0), zt), -Pd, 0.01)
            if corbel:
                body = body + M.hull_points([[s0, 0.01, zb], [s1, 0.01, zb], [s0, 0.0, zb], [s1, 0.0, zb],
                                             [s0, -Pd, zb + Pd + 0.01], [s1, -Pd, zb + Pd + 0.01],
                                             [s0, 0.01, zb + Pd + 0.01], [s1, 0.01, zb + Pd + 0.01]])
            cap_pts = [[s0, -Pd, zt], [s1, -Pd, zt], [s0, 0.0, zt], [s1, 0.0, zt],
                       [(s0 + s1) / 2, -Pd / 2, zt + min(w, 2.2)]]
            cap = M.hull_points([[p[0], p[1], p[2]] for p in cap_pts])
            fa.add.append(on_edge(body + cap.translate([0, 0, 0]), edge))
            if kind == "S":
                sw = 0.5 * K
                sc = (s0 + s1) / 2
                fl = floors(z_lo, min(z_hi, top - 2.0))
                for f in fl:
                    fa.window(pointed(sc - sw / 2, sc + sw / 2, Z(f + SILL), Z(f + HEAD)), edge)
                if fl:
                    fa.channel(pointed(sc - sw / 2, sc + sw / 2, Z(fl[0] + SILL), Z(fl[-1] + HEAD)), edge)
        elif kind == "B":
            n, head = seg[2], seg[3]
            mull = 0.45 * K
            margin = 0.35 * K
            lw = (w - 2 * margin - (n - 1) * mull) / n
            t_z0 = t_z1 = None
            if isinstance(head, tuple):
                t_z0, t_z1 = Z(head[1]), Z(head[2])
                fa.window(tracery(s0 + margin, s1 - margin, t_z0, t_z1, n), edge)
            fl = [f for f in floors(z_lo, min(z_hi, top - 1.8)) if t_z0 is None or Z(f + HEAD) <= t_z0 - 0.3]
            for j, f in enumerate(fl):
                za, zb = Z(f + SILL), Z(f + HEAD)
                last = j == len(fl) - 1
                for i in range(n):
                    a = s0 + margin + i * (lw + mull)
                    if head == "arch" and last:
                        fa.window(pointed(a, a + lw, za, zb + lw * 0.5), edge)
                    else:
                        fa.window(rect2(a, a + lw, za, zb), edge)
            if fl:
                z_a, z_b = Z(fl[0] + SILL), Z(fl[-1] + HEAD)
                for i in range(n):
                    a = s0 + margin + i * (lw + mull)
                    if head == "arch":
                        fa.channel(pointed(a, a + lw, z_a, z_b + lw * 0.5), edge)
                    else:
                        fa.channel(rect2(a, a + lw, z_a, (t_z0 if t_z0 is not None else z_b)), edge)


def parapet(r: tuple, top: float, h: float = 1.4, step: float = 2.2, notch: float = 1.0, depth: float = 0.7) -> M:
    """Battlements round a roof: notches cut into the top of the walls (the walls themselves rise to `top`)."""
    x0, x1, y0, y1 = r
    cuts = []
    zt = Z(top)
    for (px, py), (qx, qy) in edges(r).values():
        L = math.hypot(qx - px, qy - py)
        n = max(int(L / (step * K)), 1)
        ex, ey = (qx - px) / L, (qy - py) / L
        nx, ny = ey, -ex                      # outward
        for i in range(n):
            c = (i + 0.5) * L / n
            cx, cy = px + ex * c + nx * 0.6, py + ey * c + ny * 0.6
            cuts.append(M.cube([notch * K if abs(ex) > 0.5 else 3.2, notch * K if abs(ey) > 0.5 else 3.2,
                                2 * depth * K], True).translate([cx, cy, zt]))
    return M.batch_boolean(cuts, ADD)


# --------------------------------------------------------------------------------------------- the building

def block_rect(name: str) -> tuple:
    b = BLOCKS[name]
    return rect_xy(b["u"], b["v"])


PARAPET = 1.2                 # m: roofs sit this far under the top of the walls round them
PARAPET_WALL = 1.4            # mm


def block_solid(name: str) -> tuple[M, M]:
    """One block with its piers, windows, roof well and battlements, and its window panes. Each block is finished on
    its own and the blocks are then joined, so a block standing in front of another's face fills that face's windows
    instead of being cut by them."""
    b = BLOCKS[name]
    r = block_rect(name)
    # Each block stands on what is under it: the crown on the shaft's roof (inside the shaft it would fill the
    # shaft's own windows, its faces being only 0.25 m behind the shaft's), the rest on the base's roof.
    z_from = {"ne_bay": 0.0, "crown": Z(BLOCKS["shaft"]["top"] - PARAPET) - 0.01}.get(name, Z(Z_SPLIT) - 0.01)
    s = box(r, z_from, Z(b["top"]))
    x0, x1, y0, y1 = r
    w = PARAPET_WALL
    well = box((x0 + w, x1 - w, y0 + w, y1 - w), Z(b["top"] - PARAPET), Z(b["top"]) + 1)
    fa = Facade()
    if name in FACES:
        es = edges(r)
        lo = {"crown": 125.0, "ne_bay": 23.0}.get(name, Z_SPLIT)
        for face, plan in FACES[name].items():
            pf = {"ne_bay": 0.0, "crown": BLOCKS["shaft"]["top"] - PARAPET}.get(name, lo)
            facade(plan, es[face], lo, b["top"], b["top"], fa, pier_from=pf, corbel=name == "crown")
    if name == "ne_bay":
        portal(edges(r)["ne"], fa)
    s = s - well + M.batch_boolean(fa.add, ADD) if fa.add else s - well
    cuts = fa.cut + [parapet(r, b["top"])]
    if name == "shaft":
        s = shaft_corners(s)
    s = s - M.batch_boolean(cuts, ADD)
    panes = M.batch_boolean(fa.panes, ADD) if fa.panes else M()
    return s, panes


def portal(edge: tuple, fa: Facade) -> None:
    """The main entrance on the lawn (north-east) face, under the NE bay's window strip: a deep pointed doorway in a
    moulded arch under a gable, between two little turrets with pinnacles. The lawn is 3.5 m above the low grade."""
    mid = edge_len(edge) / 2
    g = 3.5
    for c in (mid - 4.0 * K, mid + 4.0 * K):
        tw, d = 1.2 * K, 0.8 * K
        body = slab(rect2(c - tw / 2, c + tw / 2, 0.0, Z(24.0)), -d - PIER * K, 0.01)
        cap = M.hull_points([[c - tw / 2, -d - PIER * K, Z(24.0)], [c + tw / 2, -d - PIER * K, Z(24.0)],
                             [c - tw / 2, 0.0, Z(24.0)], [c + tw / 2, 0.0, Z(24.0)],
                             [c, -(d + PIER * K) / 2, Z(27.0)]])
        fa.add.append(on_edge(body + cap, edge))
    # the gable over the arch and the arch's moulding stand out in front of the bay's face
    gable = CS([[[mid - 3.4 * K, Z(g + 11.0)], [mid + 3.4 * K, Z(g + 11.0)], [mid, Z(g + 17.5)]]])
    frame = pointed(mid - 3.2 * K, mid + 3.2 * K, Z(g), Z(g + 12.0)) + gable
    frame = frame - pointed(mid - 2.6 * K, mid + 2.6 * K, Z(g), Z(g + 11.0))
    hole = CS([[[mid - 2.75 * K, Z(g + 11.4)], [mid + 2.75 * K, Z(g + 11.4)], [mid, Z(g + 15.9)]]])
    fa.add.append(on_edge(slab(frame, -PIER * K - 0.5, 0.01), edge))
    # The gable's triangle: a niche 0.75 mm deep (through, its flat bottom would be a bridge in the base, printed
    # upside down), its sill sloping back at 45 degrees.
    pts = [(x, z) for x, z in np.asarray(hole.to_polygons()[0])]
    d0, d1 = -PIER * K - 1.0, -PIER * K - 0.5 + 0.75
    zl = min(z for _, z in pts)
    fa.cut.append(on_edge(M.hull_points([[x, d0, z] for x, z in pts] +
                                        [[x, d1, z + (d1 - d0) if abs(z - zl) < 1e-6 else z] for x, z in pts]), edge))
    # the doorway: an arch in steps, the doors at the back (they glow)
    fa.channel(pointed(mid - 2.6 * K, mid + 2.6 * K, Z(g), Z(g + 11.0)), edge, depth=0.25)
    fa.channel(pointed(mid - 2.1 * K, mid + 2.1 * K, Z(g), Z(g + 10.0)), edge, depth=0.5)
    fa.window(pointed(mid - 1.6 * K, mid + 1.6 * K, Z(g), Z(g + 9.0)), edge, depth=WALL - WIN)


def base_facade(base_cs: CS) -> Facade:
    """Windows round the base, on every face of its outline: bays about 4.2 m apart, kept 1.5 m from the corners, in
    rows: tall pointed windows on the ground floor (the Commons Room and the halls), then square ones."""
    fa = Facade()
    tops = [(rect_xy((u0, u1), (v0, v1)), h) for (u0, u1, v0, v1, h) in BASE_RECTS]
    for loop in base_cs.to_polygons():
        pts = [tuple(p) for p in loop]
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            L = math.hypot(q[0] - p[0], q[1] - p[1])
            if L < 3.0 * K:
                continue
            ex, ey = (q[0] - p[0]) / L, (q[1] - p[1]) / L
            mx, my = (p[0] + q[0]) / 2 - ey * 0.5, (p[1] + q[1]) / 2 + ex * 0.5      # just inside (left)
            h = max((t for (x0, x1, y0, y1), t in tops if x0 <= mx <= x1 and y0 <= my <= y1), default=None)
            if h is None:
                continue
            n = int((L - 2 * 1.5 * K) / (4.2 * K))
            if n < 1:
                continue
            step = (L - 2 * 1.5 * K) / n
            rows = [(4.0, 8.5, "arch"), (9.8, 12.6, "rect"), (14.0, 17.4, "rect")] if h > 18 else \
                   [(4.0, 8.0, "arch"), (9.5, 12.2, "rect")]
            for j in range(n):
                c = 1.5 * K + step * (j + 0.5)
                ww = min(1.7 * K, step * 0.5)
                for z0, z1, kind in rows:
                    for dc in (-ww * 0.55, ww * 0.55):
                        a, b = c + dc - ww * 0.45, c + dc + ww * 0.45
                        cs = pointed(a, b, Z(z0), Z(z1)) if kind == "arch" else rect2(a, b, Z(z0), Z(z1))
                        fa.window(cs, (p, q), front=-1.0)
                fa.channel(rect2(c - ww * 1.05, c + ww * 1.05, Z(rows[0][0]), Z(rows[-1][1])), (p, q), depth=0.25,
                           front=-1.0)
    return fa


def exterior() -> tuple[M, M, dict]:
    """The whole building above the ground (z = 0 at the low grade), as one solid, and its window panes."""
    solids, panes = [], []
    for name in BLOCKS:
        if name == "lantern":
            continue
        s, p = block_solid(name)
        solids.append(s)
        panes.append(p)
    # Where a lower block stands against a taller one, fill the taller one's window grooves behind it up to the lower
    # block's roof: hidden anyway, and otherwise they would be slots from the lower block's hollow up to the open air
    # above its roof.
    against = {"ne_bay": (3, 0.8), "nw_wing": (0, -0.8), "se_wing": (1, 0.8), "sw_tall": (2, -0.8), "sw_low": (2, -0.8)}
    for name, (side, grow) in against.items():
        r = list(block_rect(name))
        r[side] += grow
        z0 = 0.0 if name == "ne_bay" else Z(Z_SPLIT) - 0.01
        solids.append(box(tuple(r), z0, Z(BLOCKS[name]["top"] - PARAPET)))
    lan, lan_cut, lan_panes = lantern()
    solids.append(lan - lan_cut)
    panes.append(lan_panes)
    # The base.
    base_cs = CS.batch_boolean([CS.square([X(v1) - X(v0), Y(u0) - Y(u1)]).translate([X(v0), Y(u1)])
                                for (u0, u1, v0, v1, _) in BASE_RECTS], ADD)
    base = M.batch_boolean([box(rect_xy((u0, u1), (v0, v1)), 0.0, Z(h)) for (u0, u1, v0, v1, h) in BASE_RECTS], ADD)
    bf = base_facade(base_cs)
    solids.append(base - M.batch_boolean(bf.cut, ADD))
    panes.append(M.batch_boolean(bf.panes, ADD))
    body = M.batch_boolean(solids, ADD)
    return body, M.batch_boolean(panes, ADD), dict(base_cs=base_cs)


def shaft_corners(body: M) -> M:
    """The shaft's corners step down at the top (LiDAR: 116.5, 108.5); clasping buttresses to 90 m."""
    sr = block_rect("shaft")
    x0, x1, y0, y1 = sr
    c3, c2, c1 = 3.0 * K, 2.0 * K, 1.0 * K
    corner_cut, buttress = [], []
    for sx, sy in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        dx, dy = (1 if sx == x0 else -1), (1 if sy == y0 else -1)
        def sq(a, b, z0, z1, ox=0.0, oy=0.0):
            xa, xb = sorted((sx + dx * ox, sx + dx * (ox + a)))
            ya, yb = sorted((sy + dy * oy, sy + dy * (oy + b)))
            return M.cube([xb - xa, yb - ya, z1 - z0]).translate([xa, ya, z0])
        corner_cut.append(sq(c3, c3, Z(116.5), Z(130)))
        corner_cut.append(sq(c1, c3, Z(108.5), Z(116.6)))
        corner_cut.append(sq(c3, c1, Z(108.5), Z(116.6)))
        # the clasping buttress: an L standing PIER out round the corner, 3 m along each face
        L1 = sq(c3 + c1, c1, Z(Z_SPLIT), Z(90.0), ox=-c1, oy=-c1)
        L2 = sq(c1, c3 + c1, Z(Z_SPLIT), Z(90.0), ox=-c1, oy=-c1)
        cap = M.hull_points([[sx - dx * c1, sy - dy * c1, Z(90.0)], [sx + dx * c3, sy - dy * c1, Z(90.0)],
                             [sx - dx * c1, sy + dy * c3, Z(90.0)], [sx, sy, Z(90.0)],
                             [sx - dx * c1 * 0.5, sy - dy * c1 * 0.5, Z(94.0)]])
        buttress += [L1, L2, cap]
    return body - M.batch_boolean(corner_cut, ADD) + M.batch_boolean(buttress, ADD)


def lantern() -> tuple[M, M, M]:
    """The crown's top stage (147.5 to 158.5 m): corner turrets to 161 with pinnacles to 164.5, between them on every
    face a band of quatrefoils and an open belvedere of three pointed arches, the radio mast in the middle."""
    b = BLOCKS["lantern"]
    r = block_rect("lantern")
    x0, x1, y0, y1 = r
    adds, cuts, panes = [], [], []
    # it stands on the crown's roof (146.3 m, under the crown's parapet)
    z_on = Z(BLOCKS["crown"]["top"] - PARAPET) - 0.01
    adds.append(box(r, z_on, Z(b["top"])))
    # Corner towers (photos: each about a quarter of the face wide, rising over the belvedere), with a small
    # pinnacle on each of their corners (LiDAR: the highest points, 161-162 m over the 158.5 m parapet).
    t = 4.5 * K
    pin = 1.0 * K
    for cx, cy in ((x0, y0), (x1 - t, y0), (x1 - t, y1 - t), (x0, y1 - t)):
        adds.append(M.cube([t, t, Z(161.0) - z_on]).translate([cx, cy, z_on]))
        for px, py in ((cx, cy), (cx + t - pin, cy), (cx, cy + t - pin), (cx + t - pin, cy + t - pin)):
            adds.append(M.cube([pin, pin, Z(1.2)]).translate([px, py, Z(161.0)]))
            adds.append(M.hull_points([[px, py, Z(162.2)], [px + pin, py, Z(162.2)], [px, py + pin, Z(162.2)],
                                       [px + pin, py + pin, Z(162.2)], [px + pin / 2, py + pin / 2, Z(164.5)]]))
    # the mast
    mx, my = X(MAST["v"]), Y(MAST["u"])
    mast = M.cylinder(Z(MAST["z1"]) - Z(b["roof"]), 0.8, 0.55, 24).translate([mx, my, Z(b["roof"])])
    adds.append(mast)
    # the open top: inside the parapet walls (2 mm), down to the roof at 153 m
    # (the corner turrets stay whole: cut into, they would end in a roof over air)
    inner = (x0 + 2.0, x1 - 2.0, y0 + 2.0, y1 - 2.0)
    turrets = M.batch_boolean([M.cube([t, t, 30.0]).translate([cx, cy, Z(b["roof"]) - 1])
                               for cx, cy in ((x0, y0), (x1 - t, y0), (x1 - t, y1 - t), (x0, y1 - t))], ADD)
    cuts.append(box(inner, Z(b["roof"]), Z(b["top"]) + 1) - turrets)
    fa = Facade()
    for face, e in edges(r).items():
        L = edge_len(e)
        mid = L / 2
        # three open arches, through the parapet wall into the open top (they show the sky by day)
        aw, gap = 1.6 * K, 0.55 * K
        for i in (-1, 0, 1):
            c = mid + i * (aw + gap)
            hole = pointed(c - aw / 2, c + aw / 2, Z(153.4), Z(157.4))
            cuts.append(on_edge(slab(hole, -1.0, 3.0), e))
        # quatrefoils in a band under them (shallow)
        n = 4
        for i in range(n):
            c = t + (L - 2 * t) * (i + 0.5) / n
            q = CS.batch_boolean([CS.circle(0.28 * K, 16).translate([c + dx * 0.25 * K, Z(150.2) + dz * 0.25 * K])
                                  for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))], ADD)
            cuts.append(on_edge(slab(q, -1.0, 0.35), e))
        # a slit window up each turret's face
        for c in (t / 2, L - t / 2):
            for zz in (148.0, 152.0, 156.0):
                fa.window(pointed(c - 0.25 * K, c + 0.25 * K, Z(zz), Z(zz + 2.6)), e, front=-1.0)
    cuts += fa.cut
    panes += fa.panes
    # (the open top's cut must not take the mast's foot: it stands on the roof)
    return M.batch_boolean(adds, ADD), M.batch_boolean(cuts, ADD) - mast, M.batch_boolean(panes, ADD)


# --------------------------------------------------------------------------------------------- print pieces

FOOT = 8.0                    # mm: the tower's hidden foot, as deep as the Taipei 101's
SOCKET = dict(gap=0.20, seat=1.5, tube=1.6)        # gap as the Taipei 101 socket (Allen's 1-dot test ring, 2026-12-05)
RIBS = dict(bite=0.10, base=1.6, tip=0.4, ramp=1.0, count=12)   # crush ribs, as on the Taipei 101 stand
FLOOR = 0.6                   # mm: the tower's sloped floor over the base's front slope (the bottom is open:
# Allen, 2026-12-06, printing it in white PLA: the light goes straight into every room instead of through a white floor;
# the tower's foot is 10 cm across, so it needs no whole first layer to stand on, as the slim Taipei 101 did)
SEAM_BAND = 0.6               # mm: under the entrance bay the base's slope starts this far behind the front face, so
# its first layer upside down is a band a line wide or more, not a knife edge (Bambu Studio, 2026-12-06: "floating
# regions" on the base plate: 0.1-0.3 mm slivers it cannot print under the third layer); the tower gets a 0.6 mm ledge
PUCK = dict(d=59.0, h=7.9, gap=0.4)                # Allen's LED light (measured 2026-12-03); gap as the Taipei's
# pocket (tested 2026-12-03: "fits the base well")
RING = dict(wall=1.6, lip=1.5, over=0.6, notch=(5.0, 6.0))   # the light's round pocket: its wall, the lips over the
# light (as the Cranbrook stand's ledge), their height over it (as the Taipei's pocket), the cable notch (wide, tall)
ARM_FIT = dict(depth=0.6, gap=0.15)                # the front arms' ends sit in a pocket in the base's wall


def room(x0: float, x1: float, y0: float, y1: float, z0: float, top: float, springs: dict) -> M:
    """A hollow room (mm): the box x0..x1, y0..y1, z0..top, its ceiling 45 degrees in from each wall named in
    `springs` (x0, x1, y0, y1) from that wall's spring height up, so nothing over it prints in mid-air. A wall not
    named stays upright (the room runs on into a taller room there)."""
    def rect(z):
        g = lambda k: max(0.0, z - springs[k]) if springs.get(k) is not None else 0.0
        return x0 + g("x0"), x1 - g("x1"), y0 + g("y0"), y1 - g("y1")
    zs = sorted({z0, top} | {v for v in springs.values() if v is not None and z0 < v < top})
    pts, last = [], None
    for z in zs:
        a, b, c, d = rect(z)
        if a < b and c < d:
            pts += [[a, c, z], [b, c, z], [a, d, z], [b, d, z]]
            last = z
            continue
        lo, hi = last, z
        for _ in range(60):
            mid = (lo + hi) / 2
            a, b, c, d = rect(mid)
            lo, hi = (mid, hi) if (a < b and c < d) else (lo, mid)
        a, b, c, d = rect(lo)
        pts += [[a, c, lo], [b, c, lo], [a, d, lo], [b, d, lo]]
        break
    return M.hull_points(pts)


def inset(r: tuple, d: float) -> tuple:
    return r[0] + d, r[1] - d, r[2] + d, r[3] - d


def slab_under(name: str) -> float:
    """The underside of a block's roof slab (mm)."""
    b = BLOCKS[name]
    return Z(b.get("roof", b["top"] - PARAPET)) - ROOF / 1.0


def tower_rooms(z0: float) -> list[M]:
    """The tower's hollow as rooms, every ceiling at 45 degrees (see DECISIONS.md):
    - the core: the shaft (a plus-shaped pair of rooms, its corners stepping in near the top in two little rooms of
      their own), running on up into the crown, whose room closes under the lantern's roof. Each shoulder's ceiling
      reaches the room above exactly at the roof slab, so no ceiling ever hangs in mid-air;
    - each lower block (NE bay, wings, south-west blocks) its own two rooms (split behind a pier, so the windows near
      the top still have hollow behind them), next to the shaft behind one 1.2 mm wall."""
    W = WALL
    sx, cr, ln = block_rect("shaft"), block_rect("crown"), block_rect("lantern")
    si, ci, li = inset(sx, W), inset(cr, W), inset(ln, W)
    T_s, T_c, T_l = slab_under("shaft"), slab_under("crown"), Z(BLOCKS["lantern"]["roof"]) - ROOF
    corner = 3.0 * K + W
    reach = lambda d, T: (T - d) if d > 1e-9 else None
    rooms = []
    # Shaft: Sa runs the full length (y), Sb the full width (x); the corners (stepped in above 108.5 m) are left out.
    a = (sx[0] + corner, sx[1] - corner, si[2], si[3])
    rooms.append(room(*a, z0, T_s + 4, dict(x0=reach(ci[0] - a[0], T_s), x1=reach(a[1] - ci[1], T_s),
                                           y0=reach(ci[2] - a[2], T_s), y1=reach(a[3] - ci[3], T_s))))
    b = (si[0], si[1], sx[2] + corner, sx[3] - corner)
    rooms.append(room(*b, z0, T_s + 4, dict(x0=reach(ci[0] - b[0], T_s), x1=reach(b[1] - ci[1], T_s),
                                           y0=reach(ci[2] - b[2], T_s), y1=reach(b[3] - ci[3], T_s))))
    # The corners: hollow below the steps, their outer walls closing in from 107.5 m (so they clear the 1 m step at
    # 108.5 m by a wall), their inner sides inside the plus.
    e = 2.0
    zc = Z(107.5)
    for gx in (-1, 1):
        for gy in (-1, 1):
            xr = (si[0], sx[0] + corner + e) if gx < 0 else (sx[1] - corner - e, si[1])
            yr = (si[2], sx[2] + corner + e) if gy < 0 else (sx[3] - corner - e, si[3])
            sp = {("x0" if gx < 0 else "x1"): zc, ("y0" if gy < 0 else "y1"): zc}
            rooms.append(room(*xr, *yr, z0, zc + 20, sp))
    # Crown: from inside the shaft's rooms up; its ends close onto the lantern's walls at the crown's roof, its long
    # sides (flush with the lantern) close under the lantern's roof.
    half = (ci[1] - ci[0]) / 2
    rooms.append(room(*ci, T_s - 3, T_l, dict(y0=reach(li[2] - ci[2], T_c), y1=reach(ci[3] - li[3], T_c),
                                              x0=T_l - half, x1=T_l - half)))
    # Lower blocks: two rooms each, a full hip roof in each.
    cells = {
        "ne_bay": ("y", Y(31.625)), "nw_wing": ("x", X(13.75)), "se_wing": ("x", X(-27.25)),
        "sw_tall": ("y", Y(-8.75)), "sw_low": ("y", Y(-20.5)),
    }
    for name, (axis, cut) in cells.items():
        r = list(inset(block_rect(name), W))
        # the side against the shaft (or, for the low SW block, against the tall one) goes to that block's face:
        # one wall between the rooms
        if name == "ne_bay":
            r[3] = sx[2]
        elif name == "nw_wing":
            r[0] = sx[1]
        elif name == "se_wing":
            r[1] = sx[0]
        elif name == "sw_tall":
            r[2] = sx[3]
        elif name == "sw_low":
            r[2] = block_rect("sw_tall")[3]
        T = slab_under(name)
        halves = ([(r[0], cut - W / 2, r[2], r[3]), (cut + W / 2, r[1], r[2], r[3])] if axis == "x" else
                  [(r[0], r[1], r[2], cut - W / 2), (r[0], r[1], cut + W / 2, r[3])])
        for h in halves:
            rise = min(h[1] - h[0], h[3] - h[2]) / 2
            sp = T - rise
            rooms.append(room(*h, z0, T, dict(x0=sp, x1=sp, y0=sp, y1=sp)))
    return rooms


def front_zone(body: M) -> CS:
    """The NE bay stands out past the base's front, so there the two pieces meet on a slope instead of the base's roof:
    45 degrees, rising toward the front, so the tower (standing) and the base (upside down) both print without
    supports. The slope starts, across the width, at the front of whatever is there just under the roof (a turret, a
    pier, the porch's gable or the bay's wall), so nothing on the base's side starts in mid-air. This returns the area
    in front of that line, in plan (within the bay's width, in front of the base's front face)."""
    zs = Z(Z_SPLIT)
    lim = CS.square([40.0, 100.0]).translate([-20.0, Y(34.4) - 100.0])
    s = body.slice(zs - 0.1) ^ lim
    behind = s.extrude(1.0).transform(np.array([[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 60.0, 0.0],
                                                [0.0, 0.0, 1.0, 0.0]])).project()
    return lim - behind


def under_slope(front: CS, lift: float = 0.0, back: float = 0.0) -> M:
    """Everything under the slope (raised by `lift`), from its start at the roof back to where it meets the foot's
    bottom (FOOT + gap lower down; `back` mm further for a floor that must run on down to the plate)."""
    zs = Z(Z_SPLIT)
    prism = front.extrude(90.0).translate([0, 0, zs - 88.0])
    sheared = prism.transform(np.array([[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, -1.0, zs], [0.0, 0.0, 1.0, 0.0]]))
    reach = front.translate([0.0, FOOT + SOCKET["gap"] * R2 + back]).extrude(zs + 20.0).translate([0, 0, -10.0])
    return sheared.translate([0, 0, lift]) ^ reach


def offset(cs: CS, d: float) -> CS:
    return cs.offset(d, m3d.JoinType.Miter, 2.0)


def crush_ribs(sock: CS, z0: float, z1: float, y_min: float) -> list[M]:
    """Crush ribs (as on the Taipei 101 stand) on the socket's longest straight walls, spread round: trapezoids
    RIBS['base'] wide on the wall and RIBS['tip'] at their edge, standing in gap + bite, so they bite RIBS['bite'] into
    the foot; over the last RIBS['ramp'] mm under the mouth they fade back into the wall."""
    edges_ = []
    for loop in sock.to_polygons():
        pts = [np.array(q, dtype=float) for q in loop]
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            L = float(np.linalg.norm(q - p))
            if L >= 4.0 and (p[1] + q[1]) / 2 > y_min:
                edges_.append((L, p, q))
    edges_.sort(key=lambda e: -e[0])
    chosen, ribs = [], []
    h = SOCKET["gap"] + RIBS["bite"]
    for L, p, q in edges_:
        mid = (p + q) / 2
        if any(np.linalg.norm(mid - c) < 22.0 for c in chosen):
            continue
        chosen.append(mid)
        t = (q - p) / L
        n = np.array([-t[1], t[0]])              # inward: the outline goes round anticlockwise

        def prof(d, mid=mid, t=t, n=n):
            return CS([[tuple(mid - t * RIBS["base"] / 2 - n * 0.1), tuple(mid + t * RIBS["base"] / 2 - n * 0.1),
                        tuple(mid + t * RIBS["tip"] / 2 + n * d), tuple(mid - t * RIBS["tip"] / 2 + n * d)]])
        zr = z1 - RIBS["ramp"]
        ribs.append(prof(h).extrude(zr - z0).translate([0, 0, z0]) +
                    M.batch_hull([prof(h).extrude(0.01).translate([0, 0, zr - 0.01]),
                                  prof(-0.05).extrude(0.01).translate([0, 0, z1 - 0.01])]))
        if len(ribs) >= RIBS["count"]:
            break
    return ribs


def light_ring(solid: M, keep_out: M, cable_deg: float) -> tuple[M, dict]:
    """The light's round pocket under the base (Allen, 2026-12-05: "theres no snug pocket for it like we did before?"):
    a wall round the light, PUCK['gap'] clear of it like the Taipei's tested pocket, from the table up. The base prints
    upside down, so the wall must hang from base above it. Above the light most of it is the opening into the tower;
    only at the four inside corners of the tower's cross is the base solid above (the socket's wall, from 21.5 mm, or
    the roof). There the wall runs up into it; between the corners it stops lower, closing in from them at 45 degrees
    (V-shaped tops: upside down, every bit of it starts on the bit printed before), and the light also shines out
    sideways into the base there. Lips RING['over'] over the light where the wall is tall enough (they catch it when
    the base is turned over to put it in), and a notch for the cable at cable_deg."""
    r0 = PUCK["d"] / 2 + PUCK["gap"]
    r1 = r0 + RING["wall"]
    rm = (r0 + r1) / 2
    zl = PUCK["h"] + RING["over"]
    n = 360
    th = np.radians(np.arange(n))
    radii = (r0 + 0.05, rm, r1 - 0.05)
    # The lowest height with the base solid above, at the wall's inside, middle and outside (all three, or none),
    # and solid for at least 1 mm up from there (the wall runs 0.5 mm into it; a sliver of the socket's seat is not
    # enough to hang from).
    zz = np.arange(zl + RING["lip"] + 0.5, Z(Z_SPLIT) + 0.01, 0.25)
    filled = np.zeros((len(radii), n, len(zz)), bool)
    dot = CS.square([0.08, 0.08], True)
    probes = CS.batch_boolean([dot.translate([r * math.cos(t), r * math.sin(t)]) for r in radii for t in th], ADD)
    for j, z in enumerate(zz):
        for q in (solid.slice(float(z)) ^ probes).decompose():
            b = q.bounds()
            x, y = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            i = int(np.argmin([abs(math.hypot(x, y) - r) for r in radii]))
            k = int(round(math.degrees(math.atan2(y, x)))) % n
            filled[i, k, j] = True
    run = 5                                         # 1 mm of solid at 0.25 mm steps
    solid_run = np.ones((n, len(zz) - run + 1), bool)
    for d in range(run):
        solid_run &= filled[:, :, d:len(zz) - run + 1 + d].all(axis=0)
    hang = np.array([zz[np.argmax(row)] if row.any() else np.inf for row in solid_run])
    # The wall's top at each degree: into the base where it is solid above, else closing in at 45 degrees from there
    # (measured along the wall, at its outside, where the slope is shallowest).
    # Spreading only from below the socket's space (over the opening the wall can't reach higher than that).
    step = r1 * math.radians(1.0)
    cap = keep_out.bounding_box()[2] - 0.05
    top = np.full(n, -np.inf)
    for k in np.nonzero(np.isfinite(hang))[0]:
        dk = np.minimum(np.abs(np.arange(n) - k), n - np.abs(np.arange(n) - k))
        top = np.maximum(top, min(hang[k], cap) - dk * step)
    top = np.where(np.isfinite(hang), hang + 0.5, top)
    wedges, lips = [], []
    for k in range(n):
        a, b = th[k], th[(k + 1) % n] + (2 * math.pi if k == n - 1 else 0.0)
        ta, tb = top[k], top[(k + 1) % n]
        if min(ta, tb) <= 0.5:
            continue
        pts = [(r * math.cos(t), r * math.sin(t), z) for r in (r0, r1) for t, zt in ((a, ta), (b, tb))
               for z in (0.0, zt)]
        wedges.append(M.hull_points(pts))
        if min(ta, tb) >= zl + RING["lip"] + 0.5:
            rl = r0 - RING["lip"]
            lips.append(M.hull_points([(r * math.cos(t), r * math.sin(t), z) for t in (a, b)
                                       for r, z in ((rl, zl), (r0 + 0.01, zl), (r0 + 0.01, zl + RING["lip"] + 0.01))]))
    ring = M.batch_boolean(wedges + lips, ADD)
    w, h = RING["notch"]
    c = math.radians(cable_deg)
    notch = M.cube([RING["wall"] + 2.0, w, h + 1.0]).translate([r0 - 1.0, -w / 2, -1.0]).rotate([0, 0, cable_deg])
    room_ = M.cylinder(zl + 1.0, r0, r0, 256).translate([0, 0, -1.0])
    ring = ring - notch - room_ - keep_out
    ring = M.batch_boolean([q for q in ring.decompose() if q.volume() > 1.0], ADD)    # no zero-thickness flaps
    info = dict(low=float(top[np.isfinite(top)].min()), hung=int(np.isfinite(hang).sum()),
                lips=len(lips), notch=(rm * math.cos(c), rm * math.sin(c)))
    return ring, info


ARMS = {"nw": [(24.4, 34.4, 28.4, 44.5), (27.5, 31.3, 44.5, 45.8)],
        "se": [(24.7, 34.6, -54.7, -38.6), (27.7, 31.3, -56.2, -54.7)]}
R2 = math.sqrt(2.0)


def pieces(body: M) -> dict:
    """The lamp in print pieces (model coordinates, mm): the tower (everything over the base's roof, plus its hidden
    foot), the base, and the two long front arms (their roofs are lower than the base's, so upside down they would
    start in mid-air: they print on their own and are glued on)."""
    zs = Z(Z_SPLIT)
    zf = zs - FOOT
    big = 500.0
    g, seat, tube = SOCKET["gap"], SOCKET["seat"], SOCKET["tube"]
    # (never cut exactly in a face of the model: the base's roof is at zs, the arms' ends on the base's sides; a cut in
    # the plane of a face can fall either way)
    eps = 0.001
    above = body ^ M.cube([big, big, big], True).translate([0, 0, zs + eps + big / 2])
    below = body ^ M.cube([big, big, big], True).translate([0, 0, zs + eps - big / 2])
    sec = above.slice(zs + 0.02)
    # the slope starts SEAM_BAND behind the front face: the base keeps a flat band that wide on its roof (its first
    # layer upside down), the tower a ledge over it (below, `ledge`)
    face = front_zone(body)
    front = face.translate([0.0, SEAM_BAND])
    zone = front.translate([0.0, FOOT + g * R2])           # where the slope is above the foot's bottom
    y_f = zone.bounds()[3]
    foot = sec.extrude(zs - zf + 0.02).translate([0, 0, zf])
    bay_box = M.cube([40.0, 100.0, zs + 2.0]).translate([-20.0, Y(34.4) - eps - 100.0, -1.0])
    # Across the width the slope steps (it starts further back where there is no turret or pier); a floor or a shell
    # keeps its thickness across a step by following the higher (for the tower's floor) or the lower (for the base's
    # shell) of its neighbours.
    widen = lambda cs, w: CS.batch_boolean([cs.translate([dx * w / 4, 0.0]) for dx in range(-4, 5)], ADD)
    narrow = lambda cs, w: CS.batch_boolean([cs.translate([dx * w / 4, 0.0]) for dx in range(-4, 5)],
                                            m3d.OpType.Intersect)
    # The rooms are open at the bottom (the light shines straight in); over the base's slope the tower keeps a sloped
    # floor, run on down to the plate so it does not start in mid-air where the open room behind it begins.
    rooms = M.batch_boolean(tower_rooms(zf - 1.0), ADD) - \
        under_slope(widen(front, FLOOR + 0.1), (g + FLOOR) * R2, back=FLOOR * R2 + SEAM_BAND + 2.0)
    # over the base's flat band the tower's underside is flat too (a 0.6 mm ledge standing), the gap above it
    ledge = under_slope(front, g * R2) ^ M.cube([big, big, big], True).translate([0, 0, zs + g - big / 2])
    tower = (above + foot + (below ^ bay_box)) - ledge - rooms
    # The base: the socket (the foot's outline + gap), a 45-degree seat under it, the opening up into the tower.
    sock = offset(sec, g)
    steps = 20
    funnel = [offset(sec, g - (g + seat) * k / steps).extrude((g + seat) / steps + 0.01)
              .translate([0, 0, zf + g - (g + seat) * (k + 1) / steps]) for k in range(steps)]
    z_open = zf - seat
    pocket = sock.extrude(zs - zf + 1).translate([0, 0, zf + g]) + M.batch_boolean(funnel, ADD) + \
        offset(sec, -seat).extrude(z_open + 1.01).translate([0, 0, -1])
    keep_b = under_slope(front)
    pocket = pocket - keep_b
    over = zone.extrude(zs + 20.0).translate([0, 0, -10.0]) - keep_b
    pocket = pocket + ((sock.extrude(zs + 2.0).translate([0, 0, -1.0]) + bay_box) ^ over)
    # The socket's wall is a tube (1.6 mm) hanging from the roof; under the slope a 1.6 mm sloped shell; the rest of
    # the base hollow (1.2 mm walls, 1.6 mm roof), open below.
    rects = [(u0, u1, v0, v1) for (u0, u1, v0, v1, h) in BASE_RECTS if h >= Z_SPLIT]
    ne = BLOCKS["ne_bay"]
    rects.append((ne["u"][0], ne["u"][1], ne["v"][0], ne["v"][1]))
    outline = CS.batch_boolean([CS.square([X(v1) - X(v0), Y(u0) - Y(u1)]).translate([X(v0), Y(u1)])
                                for (u0, u1, v0, v1) in rects], ADD)
    hollow = offset(outline, -WALL).extrude(zs - ROOF + 1).translate([0, 0, -1])
    keep = offset(sec, g + tube).extrude(zs).translate([0, 0, z_open - 1.0]) - under_slope(narrow(front, tube + 0.1), -tube * R2)
    hollow = hollow - keep
    # The light lies on the table under the base, face up, under the tower, in a round pocket (light_ring, added
    # once the base is cut); its cable leaves through a slot in the back wall.
    slot = M.cube([5.0, 20.0, 6.0]).translate([9.5, Y(-33.3) - 10.0, -1.0])
    # The arms come off; the base keeps a 0.6 mm pocket for each arm's end, open behind for the light.
    h = Z(14.0)
    d, ag = ARM_FIT["depth"], ARM_FIT["gap"]
    arm_boxes, base_cuts, arms = {}, [], {}
    widest = max(Y(u0) - Y(u1) for (u0, u1, v0, v1), _ in ARMS.values())     # either arm fits either pocket
    for k, ((u0, u1, v0, v1), bump) in ARMS.items():
        nw = k == "nw"
        xa = X(v0) if nw else X(v1)                   # the face it is glued to
        xs = sorted((X(v0), X(v1)))
        lo, hi = Y(u1), Y(u0)
        bx = sorted((X(bump[2]), X(bump[3])))
        xs = [xs[0] + eps, xs[1]] if nw else [xs[0], xs[1] - eps]
        box_arm = M.cube([xs[1] - xs[0], hi - lo, h + 2]).translate([xs[0], lo, -1]) + \
            M.cube([bx[1] - bx[0], Y(bump[0]) - Y(bump[1]), h + 2]).translate([bx[0], Y(bump[1]), -1])
        arm_boxes[k] = box_arm
        tx = xa - d if nw else xa
        tongue = M.cube([d + 0.01, hi - lo, h + 1]).translate([tx if nw else tx - 0.01, lo, -1])
        piece = (body ^ box_arm) + (below ^ tongue)
        hx0, hx1 = (xa - d - 0.5, xs[1] - WALL) if nw else (xs[0] + WALL, xa + d + 0.5)
        piece = piece - M.cube([hx1 - hx0, hi - lo - 2 * WALL, h - ROOF + 1]).translate([hx0, lo + WALL, -1])
        arms[k] = piece
        pw = widest + 2 * ag
        base_cuts.append(M.cube([d + 0.01, pw, h + ag + 1])
                         .translate([tx - (0.0 if nw else 0.01), hi - widest - ag, -1]))
        ox = (xa - WALL - 0.6) if nw else (xa - 0.1)
        base_cuts.append(M.cube([WALL + 0.7, hi - lo - 2 * WALL, h - ROOF + 1]).translate([ox, lo + WALL, -1]))
    base = below - M.batch_boolean(list(arm_boxes.values()), ADD)
    base = (base - hollow) - pocket - slot - M.batch_boolean(base_cuts, ADD)
    socket_space = pocket ^ M.cube([big, big, big], True).translate([0, 0, z_open - 0.01 + big / 2])
    ring, ring_info = light_ring(base, socket_space, math.degrees(math.atan2(Y(-33.3), 12.0)))
    base = base + ring
    ribs = M.batch_boolean(crush_ribs(sock, zf + g, zs, y_f + 2.0), ADD) ^ below
    base = base + ribs
    out = dict(tower=tower, base=base, arm_nw=arms["nw"], arm_se=arms["se"])
    for k, m in out.items():
        out[k] = drop_crumbs(m, k)
    return dict(out, section=sec, y_f=y_f, ribs=ribs, foot=foot, ring=ring, ring_info=ring_info)


def drop_crumbs(m: M, name: str) -> M:
    """Leave out loose crumbs under 1 mm3 (bits of battlement cut off at a corner by the notches either side): they
    would only print as specks in mid-air. Closed hollows inside (negative volume) stay."""
    crumbs = [q for q in m.decompose() if 0 <= q.volume() < 1.0]
    if not crumbs:
        return m
    print(f"{name}: left out {len(crumbs)} loose crumb(s), {sum(c.volume() for c in crumbs):.2f} mm3")
    return m - M.batch_boolean(crumbs, ADD)


# --------------------------------------------------------------------------------------------- the print file

TOWER_FILAMENT, BASE_FILAMENT = 1, 2      # Allen's X2D project: 1 and 2 white (1 may be his clear)
TOWER_SETTINGS = {"layer_height": "0.12", "brim_type": "outer_only", "brim_width": "8",      # 243 mm tall
                  # as on the Taipei 101 and Cranbrook towers: 8 walls fill the thick spots with wall lines, so no
                  # infill shows through when it is lit
                  "wall_loops": "8", "wall_generator": "arachne", "seam_position": "back"}
ARM_SETTINGS = {"layer_height": "0.16", "wall_generator": "arachne"}
# The base's first layer (its roof) is one big patch, but under the entrance porch it starts as a row of thin strips
# (the 0.6 mm SEAM_BAND, 1-5 mm2 each) that join the rest only 6 mm up; Allen, 2026-12-06: "at the beginning there is
# very little contact and it got messed up". They can't be widened (the tower, already printed, sits right behind them),
# so a brim ties them down, as on the tower (PrusaSlicer here warns "Low bed adhesion" without it, not with it).
BASE_SETTINGS = dict(ARM_SETTINGS, brim_type="outer_only", brim_width="8")


def print_parts(P: dict) -> dict[str, M]:
    """As printed on a 256 mm bed: plate 1 the tower standing (its hidden foot on the plate, front toward the front);
    plate 2 the base upside down (its roof on the plate, front still toward the front) and the two front arms upside
    down beside it."""
    t = P["tower"]
    b = t.bounding_box()
    tower = t.translate([128 - (b[0] + b[3]) / 2, 128 - (b[1] + b[4]) / 2, -b[2]])
    flip = lambda m: m.rotate([0, 180, 0])
    base = flip(P["base"])
    bb = base.bounding_box()
    base = base.translate([104 - (bb[0] + bb[3]) / 2, 128 - (bb[1] + bb[4]) / 2, -bb[2]])
    out = dict(tower=tower, base=base)
    for k, y in (("arm_nw", 150.0), ("arm_se", 100.0)):
        a = flip(P[k])
        ab = a.bounding_box()
        out[k] = a.translate([212 - (ab[0] + ab[3]) / 2, y - (ab[1] + ab[4]) / 2, -ab[2]])
    return out


def write_print_file(pp: dict[str, M], out: Path, template: Path | None) -> Path:
    import bambu_project as BP
    objects = [dict(name="cathedral-tower", plate=1, settings=TOWER_SETTINGS,
                    parts=[("tower", pp["tower"], TOWER_FILAMENT)]),
               dict(name="cathedral-base", plate=2, settings=BASE_SETTINGS,
                    parts=[("base", pp["base"], BASE_FILAMENT)]),
               dict(name="cathedral-arm-right", plate=2, settings=ARM_SETTINGS,
                    parts=[("arm-nw", pp["arm_nw"], BASE_FILAMENT)]),
               dict(name="cathedral-arm-left", plate=2, settings=ARM_SETTINGS,
                    parts=[("arm-se", pp["arm_se"], BASE_FILAMENT)])]
    path = BP.write_project(objects, ["tower", "base and arms"], out / "cathedral-lamp-2-plates.3mf", template)
    import taipei101_allen_file as A
    A.check(path, pp, plates={"tower": 1, "base": 2, "arm_nw": 2, "arm_se": 2})
    return path


def write_notes(out: Path, pp: dict, checks: dict, template: Path | None) -> None:
    import bambu_project as BP
    fil = BP.filament_names(template) if template else []
    fname = lambda n: next((x.split(": ", 1)[1] for x in fil if x.startswith(f"{n}: ")), f"filament {n}")
    tb, bb = pp["tower"].bounding_box(), pp["base"].bounding_box()
    grams = lambda m: m.volume() / 1000 * 1.24
    arms_g = grams(pp["arm_nw"]) + grams(pp["arm_se"])
    tf = pp["tower"].slice(0.06).area()
    open_how = ("**File > Open Project**, pick `cathedral-lamp-2-plates.3mf` (it carries your X2D settings and "
                "filament list from your Taipei 101 stand file)." if template else
                "**File > Import > Import 3MF/STL/STEP/SVG/OBJ/AMF...**, pick `cathedral-lamp-2-plates.3mf`.")
    text = f"""# Cathedral of Learning lamp: print notes

Open it: {open_how} One file, two plates. Everything in one filament per plate, no color changes, **no supports**.

## Plate 1: the tower

- **Filament {TOWER_FILAMENT}** ({fname(TOWER_FILAMENT)}): white PLA Basic, for the limestone look.
- Standing up, {tb[5] - tb[2]:.0f} mm tall, {tb[3] - tb[0]:.0f} x {tb[4] - tb[1]:.0f} mm. Hollow inside (1.2 mm walls,
  the windows 0.45 mm thin so they glow brighter), open at the bottom so the light shines straight up into every
  room (white plastic would dim it). It stands on its walls only ({tf:.0f} mm2), so keep the brim.
- Set on the object already (check under **Objects**: right-click the tower, or its settings icon): layer height
  **0.12 mm**, **Wall loops 8**, wall generator **Arachne**, **Seam position Back**, **Brim type Outer brim only**,
  **Brim width 8 mm**. If any of these show different, set them by hand.
- About {grams(pp['tower']):.0f} g. About **22 hours** at 0.12 mm (your Bambu Studio, 2026-12-06; a slice here with
  Bambu-like speeds said the same). The time is in the layers: about 17 h at 0.16 mm, about 14 h at 0.20 mm (fewer
  walls hardly matter: the walls are thin). Change it on the object: **Layer height** under the tower's settings.
- Checked here: one solid; nothing starts in mid-air; {checks['tower_over']:.1f} mm2 in all hangs out past 60
  degrees, in specks (window heads and the like, and a 0.6 mm ledge low on the entrance bay's front).

## Plate 2: the base and its two front arms

- **Filament {BASE_FILAMENT}** ({fname(BASE_FILAMENT)}): white (not clear: the light sits under the base).
- All three print **upside down** (roof on the plate). The base is {bb[3] - bb[0]:.0f} x {bb[4] - bb[1]:.0f} x
  {bb[5] - bb[2]:.0f} mm, the real building's ground floor; the two long front arms are lower than the base, so they
  print as their own pieces and are glued on.
- Set on the objects: layer height **0.16 mm**, **Arachne**; on the base also **Brim type Outer brim only**,
  **Brim width 8 mm** (check under **Objects**: the base's settings; if they show different, set them by hand). Why:
  under the entrance porch the base starts as a row of thin strips, 1-5 mm2 each, that join the rest only 6 mm up
  (where your first print went wrong); they can't be made wider, because the tower sits right behind them, so the brim
  holds them down. It also runs into the big opening in the roof (that opening is open toward the front): peel it
  out, and scrape off any bit left on the socket's edge so the tower goes in.
- About {grams(pp['base']):.0f} g for the base and {arms_g:.0f} g for the arms; about 4.5 hours, the brim adds about
  7 minutes (a slice here; Bambu Studio's number is the real one).
- Checked here: nothing starts in mid-air, also counting layers too thin to print (the base's front edge under the
  entrance porch used to start as a knife edge, which Bambu Studio showed as floating regions; it now starts 0.6 mm
  wide); {checks['base_over']:.1f} mm2 hangs past 60 degrees, in specks.

## Putting it together

1. **The arms**: each arm's end has a 0.6 mm lip that slides into a shallow pocket in the side of the base, at the
   front corners, the arm's front flush with the base's front. The two arms are twins: either fits either side. A
   thin line of glue (super glue or plastic cement) on the lip, push it in, hold a minute.
2. **The light**: turn the base upside down. In the middle is a round pocket, just 0.4 mm bigger than the light all
   round (the size that fitted your Taipei 101 stand). Drop the light in **glowing side down**: it rests on small lips
   inside. Lay its cable in the notch in the pocket's rim that points to the back, and on through the slot at the
   bottom of the back wall. Hold the light in with your fingers and turn the base back over onto the table: the light
   lies on the table under the tower, glowing up.
3. **The tower**: the main entrance (the porch with the two little turrets) faces the front, like the base's long
   arms. Push it into the socket in the base's roof: its hidden foot goes 8 mm in; at the front the porch rests on a
   45-degree slope. Small ridges inside the socket grip it. Too tight: shave the ridges with a hobby knife. Loose: a
   drop of glue.
4. Switch on.

The socket uses the gap and ridges your Taipei 101 tower fitted (the one-dot test ring), and the light's pocket the
Taipei stand's 0.4 mm; this socket's shape and this pocket (a ring wall, not a solid stand) are untested, and so are
the arms' glue fit (0.15 mm gap), how bright it looks (with the open bottom the lowest floors will likely glow
brighter than the top), and the print times.
"""
    (out / "PRINT_NOTES.md").write_text(text)


def main() -> None:
    ap = argparse.ArgumentParser(description="Cathedral of Learning lamp: mock-up and print file")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "cathedral-of-learning-lamp")
    ap.add_argument("--template", type=Path, help="a project Allen saved in Bambu Studio (his X2D settings and filaments)")
    ap.add_argument("--no-print-file", action="store_true", help="pictures only")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    import time
    t0 = time.time()
    body, panes, extra = exterior()
    print(f"exterior {time.time() - t0:.1f} s; status {body.status()}, volume {body.volume() / 1000:.1f} cm3")
    bb = body.bounding_box()
    print("size %.1f x %.1f x %.1f mm" % (bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2]))
    import turkey_scepter as TS
    TS.COLORS.update({"limestone": ("#D3CBB8", False), "glass": ("#3A4048", False)})
    up = lambda m: m.rotate([-90, 0, 0])
    TS.COLORS.update({"glowstone": ("#E2CCA4", False), "glowwin": ("#FFE3B0", False)})
    TS.to_glb({"body": (up(body), "limestone"), "panes": (up(panes), "glass")}, args.out / "mockup.glb")
    # Lit from inside (white filament): the stone glows a little through the 1.2 mm walls, the windows (0.45 mm) bright.
    TS.to_glb({"body": (up(body), "glowstone"), "panes": (up(panes), "glowwin")}, args.out / "mockup-lit.glb")
    if not args.no_print_file:
        import taipei101_gift_box as G
        P = pieces(body)
        for k in ("tower", "base", "arm_nw", "arm_se"):
            assert P[k].status() == m3d.Error.NoError, k
            solid = [q for q in P[k].decompose() if q.volume() > 0]
            assert len(solid) == 1, f"{k} is {len(solid)} pieces"
        voids = [q for q in P["tower"].decompose() if q.volume() < 0]
        print(f"tower: {len(voids)} closed hollows (every room open at the bottom)")
        assert not voids
        tb = P["tower"].bounding_box()
        print(f"tower's first layer: {P['tower'].slice(tb[2] + 0.06).area():.0f} mm2")
        clash = (P["tower"] ^ (P["base"] - P["ribs"])).volume()
        print(f"tower and base overlap {(P['tower'] ^ P['base']).volume():.2f} mm3 (crush ribs), elsewhere {clash:.4f}")
        assert clash < 0.01
        for k in ("arm_nw", "arm_se"):
            assert (P[k] ^ P["base"]).volume() < 1e-6 and (P[k] ^ P["tower"]).volume() < 1e-6, k
        light = M.cylinder(PUCK["h"], PUCK["d"] / 2, PUCK["d"] / 2, 256)
        assert (light ^ P["base"]).volume() < 1e-6, "the light does not fit its pocket"
        ri = P["ring_info"]
        print(f"light pocket: hung from the base over {ri['hung']} degrees, lowest top {ri['low']:.1f} mm, "
              f"lips over {ri['lips']} degrees; the light fits")
        pp = print_parts(P)
        isl, over = G.support_check(pp["tower"], step=0.12)
        bisl, bover = G.support_check(pp["base"] + pp["arm_nw"] + pp["arm_se"], step=0.16)
        print(f"tower: islands {isl}, past 60 degrees {over:.1f} mm2; base and arms: islands {bisl}, "
              f"past 60 degrees {bover:.1f} mm2")
        assert not isl and not bisl
        thin_t = G.thin_starts(pp["tower"], 0.2, 0.12)
        thin_b = G.thin_starts(pp["base"] + pp["arm_nw"] + pp["arm_se"], 0.2, 0.16)
        print(f"spots over layers too thin to print (Bambu Studio's floating regions): tower {thin_t}, base {thin_b}")
        assert not thin_t and not thin_b
        first = sorted((q.area() for q in pp["base"].slice(0.08).decompose()), reverse=True)
        print(f"base's first layer: {first[0]:.0f} mm2 plus {len(first) - 1} loose strip(s) under the porch "
              f"({sum(first[1:]):.1f} mm2; the brim ties them down)")
        for k, m in pp.items():
            v = m.volume()
            print(f"  {k}: {v / 1000:.1f} cm3, about {v / 1000 * 1.24:.0f} g")
        path = write_print_file(pp, args.out, args.template)
        write_notes(args.out, pp, dict(tower_over=over, base_over=bover), args.template)
        print("wrote", path)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
