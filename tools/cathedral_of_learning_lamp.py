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

As a lamp (like the ZedPrints one): white or clear filament, hollow (1.2 mm walls), windows recessed to a 0.6 mm skin so
they glow, the piers standing 1.6 mm proud so they stay darker, as by night. Two pieces, cut at the base's roof: the
tower (everything above it) prints standing, every ceiling inside sloped at 45 degrees; the base prints upside down on
its roof. The light (Allen's 59 mm puck) lies under the base.

    python -I tools/cathedral_of_learning_lamp.py [--scale 640]

writes output/cathedral-of-learning-lamp/: mockup.glb, mockup-lit.glb (pictures are rendered from these).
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
WIN = 0.6                     # windows recessed to a 0.6 mm skin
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


def facade(plan: list, edge: tuple, z_lo: float, z_hi: float, top: float, fa: Facade, pier_from: float) -> None:
    """Draw a face plan on a face (edge). z_lo, z_hi in metres: where its windows go; top: the block's top (m)."""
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
            body = slab(rect2(s0, s1, Z(pier_from), zt), -Pd, 0.01)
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
            facade(plan, es[face], lo, b["top"], b["top"], fa, pier_from=0.0 if name == "ne_bay" else lo)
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
    fa.add.append(on_edge(slab(frame - hole, -PIER * K - 0.5, 0.01), edge))
    fa.cut.append(on_edge(slab(hole, -PIER * K - 1.0, -PIER * K - 0.25), edge))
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
    adds.append(box(r, Z(147.4), Z(b["top"])))
    # Corner towers (photos: each about a quarter of the face wide, rising over the belvedere), with a small
    # pinnacle on each of their corners (LiDAR: the highest points, 161-162 m over the 158.5 m parapet).
    t = 4.5 * K
    pin = 1.0 * K
    for cx, cy in ((x0, y0), (x1 - t, y0), (x1 - t, y1 - t), (x0, y1 - t)):
        adds.append(M.cube([t, t, Z(161.0) - Z(147.0)]).translate([cx, cy, Z(147.0)]))
        for px, py in ((cx, cy), (cx + t - pin, cy), (cx, cy + t - pin), (cx + t - pin, cy + t - pin)):
            adds.append(M.cube([pin, pin, Z(1.2)]).translate([px, py, Z(161.0)]))
            adds.append(M.hull_points([[px, py, Z(162.2)], [px + pin, py, Z(162.2)], [px, py + pin, Z(162.2)],
                                       [px + pin, py + pin, Z(162.2)], [px + pin / 2, py + pin / 2, Z(164.5)]]))
    # the mast
    mx, my = X(MAST["v"]), Y(MAST["u"])
    adds.append(M.cylinder(Z(MAST["z1"]) - Z(b["roof"]), 0.8, 0.55, 24).translate([mx, my, Z(b["roof"])]))
    # the open top: inside the parapet walls (2 mm), down to the roof at 153 m
    inner = (x0 + 2.0, x1 - 2.0, y0 + 2.0, y1 - 2.0)
    cuts.append(box(inner, Z(b["roof"]), Z(b["top"]) + 1))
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
    return M.batch_boolean(adds, ADD), M.batch_boolean(cuts, ADD), M.batch_boolean(panes, ADD)


def main() -> None:
    ap = argparse.ArgumentParser(description="Cathedral of Learning lamp: mock-up")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "cathedral-of-learning-lamp")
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
    # Lit from inside (white filament): the stone glows a little through the 1.2 mm walls, the windows (0.6 mm) bright.
    TS.to_glb({"body": (up(body), "glowstone"), "panes": (up(panes), "glowwin")}, args.out / "mockup-lit.glb")
    print("wrote", args.out)


if __name__ == "__main__":
    main()
