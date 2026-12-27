#!/usr/bin/env python3
"""Battle disc game, job 1: the flick-test pieces.

Builds every printed part from the parameter table `test_pieces.csv` (one row per printed part), writes one STL
per part with the plate-side face down (Z = 0), then reads the STL files back and checks them against the table:
size, thickness, the lift and width of each edge (measured on cross-sections), engraving depth and ID height,
watertightness, volume and mass. It also draws a cross-section picture of each part and a mock-up scene for the
top-view sheet.

    python -I battle-discs/make_test_pieces.py                       # writes output/battle-discs/job1/
    python -I battle-discs/make_test_pieces.py --out <folder>
    python -I battle-discs/make_test_pieces.py --job 2               # job 2's pieces (job2.py), output/battle-discs/job2/

How a part is built. Every outline here is convex, so the part's cross-section at height z is simply the outline
moved inward by a distance d(z): d = 0 on the rim, d = width where an edge cut meets its face. The profile d(z)
is the edge drawing in the table (lift x width on each face, square side wall between), with every sharp corner
of that profile rounded by FILLET. Stacking the moved-in outlines and joining neighbouring rings with triangles
gives the exact solid: for a disc it is the turned profile, for the rounded hexagon the cut runs square to each
side and follows the rounded corners (a cone there), as the brief asks. The ID, the dot and P15's locating ring
are then cut in with manifold3d.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import manifold3d as m3d
import numpy as np
import trimesh
from matplotlib import font_manager
from matplotlib.path import Path as MplPath
from matplotlib.textpath import TextPath

HERE = Path(__file__).resolve().parent
TABLE = HERE / "test_pieces.csv"
DEFAULT_OUT = HERE.parent / "output" / "battle-discs" / "job1"

# ---------------------------------------------------------------- shared settings (same for every part)
FILLET = 0.2                 # mm, rounding of every sharp corner of the edge profile ("about 0.2 mm")
FILLET_STEPS_PER_90 = 8      # straight pieces per quarter turn of a rounding
DISC_SEGMENTS = 360          # points around a disc (one per degree; 0.0008 mm off a true circle)
HEX_CORNER_STEPS = 24        # straight pieces per rounded hexagon corner (even: one point sits on the corner's middle)
ENGRAVE_DEPTH = 0.3          # mm, ID, dot and locating ring
ID_HEIGHT = 8.0              # mm, height of the engraved ID (P and digits have the same height)
ID_FONTS = ["Liberation Sans", "DejaVu Sans"]   # bold; the first one found is used (DejaVu ships with matplotlib)
DOT_DIAMETER = 2.0           # mm, plate-side face only
DOT_GAP = 1.5                # mm from the end of the ID to the edge of the dot
RING_WIDTH = 0.4             # mm, P15 base's locating ring (its inner edge sits on the foot's edge)
DENSITY = 1.24               # g/cm3, PLA
TOLERANCE = 0.05             # mm, a measurement further than this from the table is flagged
FACE_MARGIN = 1.0            # mm, engravings must stay this far inside the flat part of a face

COS30 = math.cos(math.radians(30))

# Bambu Studio settings stored on an object in the 3MF, by the table's print column (keys checked in Bambu Studio's
# PrintConfig.cpp). "solid" parts take the plate's own settings (100% infill is set for the whole plate).
OBJECT_SETTINGS = {
    "light": {"wall_loops": "2", "top_shell_layers": "3", "top_shell_thickness": "0",     # the X2D 0.12 preset's 0.6
              "bottom_shell_layers": "3", "bottom_shell_thickness": "0",                  # mm would turn 3 layers into 5
              "sparse_infill_density": "10%"},
    "supports": {"enable_support": "1", "support_type": "normal(auto)"},                  # only 0.6 mm of height
    "solid": {},
}
PLATE_PITCH = (52.0, 50.0)    # mm between piece centres on the plate (x, y): at least 6 mm of gap
PLATE_CENTRE = (128.0, 136.0)  # of the 256 x 256 mm bed; the grid leaves the front 40 mm clear


# ---------------------------------------------------------------- the parameter table

@dataclass
class Part:
    part: str
    label: str
    outline: str
    size: float
    corner_radius: float
    T: float
    plate_edge: tuple[float, float]       # (lift, width); (0, 0) is square
    upper_edge: tuple[float, float]
    id_faces: str                         # both / upper / none
    dot: bool
    ring_d: float                         # locating ring centre-line diameter, 0 for none
    print: str
    tests: str
    notes: list[str] = field(default_factory=list)


def parse_edge(text: str) -> tuple[float, float]:
    t = text.strip().lower().replace("×", "x").replace(" ", "")
    if t == "square":
        return (0.0, 0.0)
    lift, width = (float(v) for v in t.split("x"))
    if lift <= 0 or width <= 0:
        raise ValueError(f"edge '{text}': lift and width must both be above 0 (or write 'square')")
    return (lift, width)


def read_table(path: Path = TABLE) -> list[Part]:
    parts = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            p = Part(part=row["part"], label=row["label"], outline=row["outline"].strip().lower(),
                     size=float(row["size_mm"]), corner_radius=float(row["corner_radius_mm"] or 0),
                     T=float(row["thickness_mm"]), plate_edge=parse_edge(row["plate_edge"]),
                     upper_edge=parse_edge(row["upper_edge"]), id_faces=row["id_faces"].strip().lower(),
                     dot=row["dot"].strip().lower() == "yes", ring_d=float(row["locating_ring_mm"] or 0),
                     print=row["print"].strip().lower(), tests=row["tests"])
            if p.plate_edge[0] + p.upper_edge[0] > p.T + 1e-9:
                raise ValueError(f"{p.part}: the two edge lifts add up to more than the thickness")
            parts.append(p)
    return parts


# ---------------------------------------------------------------- outlines

class Disc:
    kind = "disc"

    def __init__(self, diameter: float):
        self.R = diameter / 2
        self.breaks: list[float] = []      # inset distances where the ring changes shape (none for a circle)
        # (name, horizontal direction of the cut). A plane through the axis along +x, through a ring point.
        self.sections = [("through the centre", (1.0, 0.0))]

    def ring(self, d: float) -> np.ndarray:
        a = np.arange(DISC_SEGMENTS) * (2 * math.pi / DISC_SEGMENTS)
        r = self.R - d
        return np.c_[r * np.cos(a), r * np.sin(a)]

    def extent(self, d: float, direction) -> float:
        """Distance from the centre to the outline moved in by d, along a section direction."""
        return self.R - d

    def size_xy(self) -> tuple[float, float]:
        return (2 * self.R, 2 * self.R)


class RoundedHexagon:
    """Regular hexagon, `flats` across the flats, corners rounded to `rc`. Flats run along x (top and bottom), so
    two corners point along +x and -x."""
    kind = "hexagon"

    def __init__(self, flats: float, rc: float):
        self.a = flats / 2            # apothem
        self.rc = rc
        self.breaks = [rc]            # moved in past rc, the rounded corners become sharp
        self.sections = [("through the middle of a side", (0.0, 1.0)), ("through a corner", (1.0, 0.0))]

    def ring(self, d: float) -> np.ndarray:
        r = max(self.rc - d, 0.0)
        c = (self.a - max(self.rc, d)) / COS30
        pts = []
        for j in range(6):
            phi = math.radians(60 * j)
            C = np.array([c * math.cos(phi), c * math.sin(phi)])
            if r > 1e-9:
                al = phi + np.radians(np.linspace(-30, 30, HEX_CORNER_STEPS + 1))
                pts.extend(C + r * np.c_[np.cos(al), np.sin(al)])
            else:
                pts.append(C)
            mid = phi + math.radians(30)          # middle of the side between this corner and the next
            pts.append((self.a - d) * np.array([math.cos(mid), math.sin(mid)]))
        return np.array(pts)

    def extent(self, d: float, direction) -> float:
        if abs(direction[0]) < 1e-9:              # through the middle of a side
            return self.a - d
        return (self.a - max(self.rc, d)) / COS30 + max(self.rc - d, 0.0)   # through a corner

    def size_xy(self) -> tuple[float, float]:
        return (2 * self.extent(0, (1, 0)), 2 * self.a)


def make_outline(p: Part):
    if p.outline == "disc":
        return Disc(p.size)
    if p.outline == "hexagon":
        return RoundedHexagon(p.size, p.corner_radius)
    raise ValueError(f"{p.part}: unknown outline '{p.outline}'")


# ---------------------------------------------------------------- the edge profile d(z)

def sharp_profile(T: float, plate: tuple[float, float], upper: tuple[float, float], far: float = 3.0):
    """The edge drawing as (d, z) corner points, from the plate-side face (d inward) round the rim to the upper
    face. The first and last points lie `far` further in on the faces."""
    (lb, wb), (lt, wt) = plate, upper
    pts = [(wb + far, 0.0)]
    pts += [(wb, 0.0), (0.0, lb)] if lb > 0 else [(0.0, 0.0)]
    pts += [(0.0, T - lt), (wt, T)] if lt > 0 else [(0.0, T)]
    pts.append((wt + far, T))
    out = []
    for q in pts:                                  # a side wall of zero height leaves two equal points
        if not out or math.dist(out[-1], q) > 1e-9:
            out.append(q)
    return [np.array(q, float) for q in out]


def round_corners(pts: list[np.ndarray], r, notes: list[str], min_turn: float = 0.0) -> list[np.ndarray]:
    """Rounds every inner corner of the polyline with radius r (less where a straight piece is too short). r is one
    radius for every corner or one per point (0: leave that corner sharp). Corners turning less than min_turn
    (radians) are left as they are: the points of a drawn arc."""
    n = len(pts)
    radii = list(r) if isinstance(r, (list, tuple, np.ndarray)) else [r] * n
    turn, tang = [0.0] * n, [0.0] * n
    for i in range(1, n - 1):
        u = pts[i] - pts[i - 1]
        w = pts[i + 1] - pts[i]
        u, w = u / np.linalg.norm(u), w / np.linalg.norm(w)
        t = math.acos(max(-1.0, min(1.0, float(u @ w))))
        if t < max(min_turn, 1e-9) or radii[i] <= 0:
            continue
        turn[i] = t
        tang[i] = radii[i] * math.tan(t / 2)
    for i in range(n - 1):                         # two roundings must fit on the straight piece between them
        seg = float(np.linalg.norm(pts[i + 1] - pts[i]))
        if tang[i] + tang[i + 1] > seg:
            k = seg / (tang[i] + tang[i + 1])
            tang[i] *= k
            tang[i + 1] *= k
            notes.append(f"rounding reduced on a {seg:.2f} mm straight piece of the edge profile")
    out = [pts[0]]
    for i in range(1, n - 1):
        if turn[i] < 1e-9:
            out.append(pts[i])
            continue
        u = (pts[i] - pts[i - 1]) / np.linalg.norm(pts[i] - pts[i - 1])
        w = (pts[i + 1] - pts[i]) / np.linalg.norm(pts[i + 1] - pts[i])
        rr = tang[i] / math.tan(turn[i] / 2)
        A = pts[i] - u * tang[i]
        side = 1.0 if (u[0] * w[1] - u[1] * w[0]) > 0 else -1.0
        normal = side * np.array([-u[1], u[0]])
        C = A + rr * normal
        a0 = math.atan2(*(A - C)[::-1])
        steps = max(2, math.ceil(turn[i] / (math.pi / 2) * FILLET_STEPS_PER_90))
        for k in range(steps + 1):
            a = a0 + side * turn[i] * k / steps
            out.append(C + rr * np.array([math.cos(a), math.sin(a)]))
    out.append(pts[-1])
    return out


def edge_profile(p: Part, outline) -> list[tuple[float, float]]:
    """(d, z) samples from the edge of the plate-side face round the rim to the edge of the upper face, with the
    corners rounded and a sample wherever the ring changes shape (hexagon corners turning sharp)."""
    pts = round_corners(sharp_profile(p.T, p.plate_edge, p.upper_edge), FILLET, p.notes)[1:-1]
    prof = [(float(q[0]), float(q[1])) for q in pts]
    for b in outline.breaks:
        out = [prof[0]]
        for (d0, z0), (d1, z1) in zip(prof, prof[1:]):
            if (d0 - b) * (d1 - b) < 0:
                t = (b - d0) / (d1 - d0)
                out.append((b, z0 + t * (z1 - z0)))
            out.append((d1, z1))
        prof = out
    return prof


# ---------------------------------------------------------------- the solid

def _stitch(ia, ua, ib, ub) -> list[tuple[int, int, int]]:
    """Triangles joining a lower ring (indices ia, polar angles ua) to the ring above it, both counter-clockwise
    seen from above; works for rings with different point counts (a sharp corner fans out to a rounded one)."""
    na, nb = len(ia), len(ib)
    ua = np.append(ua, ua[0] + 2 * math.pi)
    ub = np.append(ub, ub[0] + 2 * math.pi)
    i = j = 0
    tris = []
    while i < na or j < nb:
        if j == nb or (i < na and ua[i + 1] <= ub[j + 1]):
            tris.append((ia[i], ia[(i + 1) % na], ib[j % nb]))
            i += 1
        else:
            tris.append((ia[i % na], ib[(j + 1) % nb], ib[j]))
            j += 1
    return tris


def body(p: Part, outline) -> m3d.Manifold:
    return loft(outline, edge_profile(p, outline), p.part)


def loft(outline, prof: list[tuple[float, float]], what: str = "part") -> m3d.Manifold:
    """The solid whose cross-section at each height z of the (d, z) profile (going up) is the outline moved in by d.
    The outline must be convex around the origin; d may be negative (moved out)."""
    verts, rings = [], []
    for d, z in prof:
        ring = outline.ring(d)
        idx = np.arange(len(verts), len(verts) + len(ring))
        u = np.unwrap(np.arctan2(ring[:, 1], ring[:, 0]))
        verts.extend(np.c_[ring, np.full(len(ring), z)])
        rings.append((idx, u))
    tris = []
    for (ia, ua), (ib, ub) in zip(rings, rings[1:]):
        tris += _stitch(ia, ua, ib, ub)
    bottom, top = len(verts), len(verts) + 1
    verts += [(0.0, 0.0, prof[0][1]), (0.0, 0.0, prof[-1][1])]
    ib, it = rings[0][0], rings[-1][0]
    tris += [(bottom, ib[(k + 1) % len(ib)], ib[k]) for k in range(len(ib))]
    tris += [(top, it[k], it[(k + 1) % len(it)]) for k in range(len(it))]
    mesh = m3d.Mesh(vert_properties=np.asarray(verts, np.float32), tri_verts=np.asarray(tris, np.uint32))
    solid = m3d.Manifold(mesh)
    if solid.status() != m3d.Error.NoError:
        raise RuntimeError(f"{what}: the body mesh is not a closed solid ({solid.status()})")
    return solid


# ---------------------------------------------------------------- engravings

def _font_file() -> str:
    for fam in ID_FONTS:
        path = font_manager.findfont(font_manager.FontProperties(family=fam, weight="bold"), fallback_to_default=False)
        if path:
            return path
    raise RuntimeError("no font found for the IDs")


def _flatten(path: MplPath, steps: int = 16) -> list[np.ndarray]:
    """Glyph outlines as closed polygons (curves cut into `steps` straight pieces each)."""
    polys, cur, last = [], [], None
    for v, code in path.iter_segments(curves=True, simplify=False):
        v = np.asarray(v, float)
        if code == MplPath.MOVETO:
            if len(cur) > 2:
                polys.append(np.array(cur))
            cur, last = [v[-2:]], v[-2:]
        elif code == MplPath.LINETO:
            cur.append(v)
            last = v
        elif code == MplPath.CURVE3:
            c, e = v[:2], v[2:]
            for t in np.linspace(0, 1, steps + 1)[1:]:
                cur.append((1 - t) ** 2 * last + 2 * (1 - t) * t * c + t ** 2 * e)
            last = e
        elif code == MplPath.CURVE4:
            c1, c2, e = v[:2], v[2:4], v[4:]
            for t in np.linspace(0, 1, steps + 1)[1:]:
                cur.append((1 - t) ** 3 * last + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * e)
            last = e
        elif code == MplPath.CLOSEPOLY:
            if len(cur) > 2:
                polys.append(np.array(cur))
            cur = []
    if len(cur) > 2:
        polys.append(np.array(cur))
    return [q[:-1] if np.allclose(q[0], q[-1]) else q for q in polys]


def id_shape(text: str) -> m3d.CrossSection:
    """The ID as a flat shape ID_HEIGHT tall, centred on the origin, reading left to right seen from above."""
    tp = TextPath((0, 0), text, size=10, prop=font_manager.FontProperties(fname=_font_file()))
    loops, CS = _flatten(tp), m3d.CrossSection       # manifold3d 4 has even_odd, 3 has FillRule
    cs = CS.even_odd(loops) if hasattr(CS, "even_odd") else CS(loops, m3d.FillRule.EvenOdd)
    x0, y0, x1, y1 = cs.bounds()
    k = ID_HEIGHT / (y1 - y0)
    return cs.translate((-(x0 + x1) / 2, -(y0 + y1) / 2)).scale((k, k))


def face_marks(p: Part) -> dict[str, m3d.CrossSection]:
    """What is cut into each face, as seen when looking straight at that face (plate side: piece turned over
    left to right)."""
    upper, plate = m3d.CrossSection(), m3d.CrossSection()
    if p.label and p.id_faces in ("both", "upper"):
        upper = id_shape(p.label)
    if p.label and p.id_faces == "both":
        plate = id_shape(p.label)
    if p.dot:
        half = id_shape(p.label).bounds()[2] if p.label else 0.0
        dot = m3d.CrossSection.circle(DOT_DIAMETER / 2, 96).translate((half + DOT_GAP + DOT_DIAMETER / 2, 0))
        plate = plate + dot
    if p.ring_d:
        ro, ri = p.ring_d / 2 + RING_WIDTH / 2, p.ring_d / 2 - RING_WIDTH / 2
        plate = plate + (m3d.CrossSection.circle(ro, 1440) - m3d.CrossSection.circle(ri, 1440))
    return {"upper": upper, "plate": plate}


def cutters(p: Part) -> m3d.Manifold:
    marks = face_marks(p)
    out = m3d.Manifold()
    if not marks["upper"].is_empty():
        out = out + marks["upper"].extrude(ENGRAVE_DEPTH + 1).translate((0, 0, p.T - ENGRAVE_DEPTH))
    if not marks["plate"].is_empty():
        # turned over left to right, so it reads correctly when the piece is turned over that way
        out = out + marks["plate"].mirror((1, 0)).extrude(ENGRAVE_DEPTH + 1).translate((0, 0, -1))
    return out


def check_marks_fit(p: Part, outline) -> None:
    """Each engraving must sit on the flat part of its face, FACE_MARGIN clear of where the edge cut starts.
    (P15's locating ring is meant to sit near the edge of the plate-side face, which is flat to the rim.)"""
    import shapely.geometry as sg
    marks = face_marks(p)
    for face, (lift, width) in (("upper", p.upper_edge), ("plate", p.plate_edge)):
        cs = marks[face]
        if cs.is_empty():
            continue
        flat = sg.Polygon(outline.ring(width + FILLET + FACE_MARGIN))
        for poly in cs.to_polygons():
            if len(poly) >= 3 and not flat.buffer(1e-6).contains(sg.Polygon(poly)):
                if p.ring_d and face == "plate" and width == 0:
                    continue
                raise ValueError(f"{p.part}: the {face}-face engraving runs into the edge cut")


def build(p: Part) -> m3d.Manifold:
    outline = make_outline(p)
    check_marks_fit(p, outline)
    solid = body(p, outline) - cutters(p)
    if solid.status() != m3d.Error.NoError or len(solid.decompose()) != 1:
        raise RuntimeError(f"{p.part}: not one closed solid after engraving")
    return solid


def to_trimesh(solid: m3d.Manifold) -> trimesh.Trimesh:
    mm = solid.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3].astype(float), np.asarray(mm.tri_verts),
                           process=True)


# ---------------------------------------------------------------- measuring the exported files

def section_loop(mesh: trimesh.Trimesh, direction) -> np.ndarray:
    """The cross-section through the centre along `direction`, as (s, z) points of its outer loop."""
    a = np.array([direction[0], direction[1], 0.0])
    n = np.array([-direction[1], direction[0], 0.0])
    path = mesh.section(plane_origin=[0, 0, 0], plane_normal=n)
    loops = sorted(path.discrete, key=lambda q: np.ptp(q @ a), reverse=True)
    q = loops[0]
    return np.c_[q @ a, q[:, 2]]


def measure_rim(loop: np.ndarray, window: float = 9.0) -> dict:
    """Lift and width of the plate-side and upper edges on the +s side of a section loop.
    The width is where the straight cut next to the face, carried on, meets the face; the lift is where the
    straight cut next to the side wall, carried on, meets the side wall. So the 0.2 mm roundings don't count.
    Only straight pieces within `window` of the rim count (wider than the widest band, short of any hole)."""
    pts = loop if np.allclose(loop[0], loop[-1]) else np.vstack([loop, loop[:1]])
    s_rim = float(pts[:, 0].max())
    z0, z1 = float(pts[:, 1].min()), float(pts[:, 1].max())
    mid = (z0 + z1) / 2
    sloped = []
    for p0, p1 in zip(pts, pts[1:]):
        ds, dz = p1 - p0
        L = math.hypot(ds, dz)
        ang = math.degrees(math.atan2(abs(dz), abs(ds)))
        if L > 0.15 and 0.5 < ang < 89.5 and min(p0[0], p1[0]) > s_rim - window:
            sloped.append((p0, p1))
    out = {"rim": s_rim, "thickness": z1 - z0}
    for face, zf, below in (("plate", z0, True), ("upper", z1, False)):
        # a plate-side cut rises as it runs out to the rim, an upper-side one falls (by height alone, a band that
        # reaches down past the middle, as on a 0.3 mm rim, was read as part of the plate-side edge)
        segs = [sg for sg in sloped if ((sg[1][1] - sg[0][1]) * (sg[1][0] - sg[0][0]) > 0) == below]
        if not segs:
            out[face] = (0.0, 0.0)
            continue
        segs.sort(key=lambda sg: abs((sg[0][1] + sg[1][1]) / 2 - zf))
        f0, f1 = segs[0]            # next to the face
        s0, s1 = segs[-1]           # next to the side wall
        s_at_face = f0[0] + (zf - f0[1]) * (f1[0] - f0[0]) / (f1[1] - f0[1])
        z_at_rim = s0[1] + (s_rim - s0[0]) * (s1[1] - s0[1]) / (s1[0] - s0[0])
        out[face] = (abs(z_at_rim - zf), s_rim - s_at_face)
    return out


def engraving_check(mesh: trimesh.Trimesh, z: float) -> dict:
    """Holes in the horizontal slice at height z: how many, and their combined size."""
    path = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if path is None:
        return {"holes": 0}
    loops = sorted((q[:, :2] for q in path.discrete), key=lambda q: np.ptp(q[:, 0]) * np.ptp(q[:, 1]))
    holes = loops[:-1]                     # every loop but the outline (letter holes count too: they sit inside)
    if not holes:
        return {"holes": 0}
    pts = np.vstack(holes)
    return {"holes": len(holes), "x": (pts[:, 0].min(), pts[:, 0].max()), "y": (pts[:, 1].min(), pts[:, 1].max())}


def measure(p: Part, mesh: trimesh.Trimesh) -> dict:
    outline = make_outline(p)
    lo, hi = mesh.bounds
    res = {"part": p.part, "watertight": bool(mesh.is_watertight), "winding": bool(mesh.is_winding_consistent),
           "is_volume": bool(mesh.is_volume), "bodies": len(mesh.split(only_watertight=False)),
           "size": [float(v) for v in hi - lo], "z_min": float(lo[2]),
           "volume_mm3": float(mesh.volume), "mass_g": float(mesh.volume) / 1000 * DENSITY, "sections": []}
    exp_xy = outline.size_xy()
    res["expected_size"] = [exp_xy[0], exp_xy[1], p.T]
    flags = []
    for k, (e, g) in enumerate(zip(res["expected_size"], res["size"])):
        if abs(e - g) > TOLERANCE:
            flags.append(f"size {'XYZ'[k]} {g:.3f} vs {e:.3f}")
    for name, direction in outline.sections:
        loop = section_loop(mesh, direction)
        exp = {"rim": outline.extent(0, direction)}
        for face, (lift, width) in (("plate", p.plate_edge), ("upper", p.upper_edge)):
            exp[face] = (lift, outline.extent(0, direction) - outline.extent(width, direction))
        sides = []
        for sign in (1, -1):
            got = measure_rim(np.c_[sign * loop[:, 0], loop[:, 1]])
            sides.append(got)
            if abs(got["rim"] - exp["rim"]) > TOLERANCE:
                flags.append(f"{name}: rim at {got['rim']:.3f} vs {exp['rim']:.3f}")
            for face in ("plate", "upper"):
                for q, what in ((0, "lift"), (1, "width")):
                    if abs(got[face][q] - exp[face][q]) > TOLERANCE:
                        flags.append(f"{name}: {face}-side {what} {got[face][q]:.3f} vs {exp[face][q]:.3f}")
        res["sections"].append({"name": name, "direction": direction, "expected": exp, "measured": sides,
                                "loop": loop.tolist()})
    # engravings: present 0.29 mm into the face, gone 0.31 mm in; the ID's height
    marks = face_marks(p)
    res["engraving"] = {}
    for face, z_in, z_past in (("upper", p.T - ENGRAVE_DEPTH + 0.01, p.T - ENGRAVE_DEPTH - 0.01),
                               ("plate", ENGRAVE_DEPTH - 0.01, ENGRAVE_DEPTH + 0.01)):
        want = not marks[face].is_empty()
        a, b = engraving_check(mesh, z_in), engraving_check(mesh, z_past)
        info = {"wanted": want, "holes_inside": a["holes"], "holes_past_depth": b["holes"]}
        if want and a["holes"]:
            info["height"] = float(a["y"][1] - a["y"][0])
        res["engraving"][face] = info
        if want and (a["holes"] == 0 or b["holes"] != 0):
            flags.append(f"{face}-face engraving depth is not {ENGRAVE_DEPTH} mm")
        if not want and a["holes"]:
            flags.append(f"{face}-face has an engraving it should not have")
        if want and p.label and face in ("upper",) and abs(info.get("height", 0) - ID_HEIGHT) > TOLERANCE:
            flags.append(f"upper-face ID is {info.get('height', 0):.2f} mm tall")
    if not (res["watertight"] and res["winding"] and res["is_volume"]):
        flags.append("not watertight")
    if res["bodies"] != 1:
        flags.append(f"{res['bodies']} separate bodies")
    if abs(res["z_min"]) > 1e-6:
        flags.append("plate-side face is not at Z = 0")
    res["flags"] = flags
    return res


# ---------------------------------------------------------------- pictures

def draw_section(p: Part, res: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    secs = res["sections"]
    fig = plt.figure(figsize=(12, 3.6 * len(secs)), dpi=110)
    gs = fig.add_gridspec(2 * len(secs), 2, height_ratios=[0.5, 2.2] * len(secs), hspace=0.55, wspace=0.12)
    outline = make_outline(p)
    for k, sec in enumerate(secs):
        loop = np.array(sec["loop"])
        closed = np.vstack([loop, loop[:1]])
        axf = fig.add_subplot(gs[2 * k, :])
        axf.fill(closed[:, 0], closed[:, 1], color="#8fb3d9", lw=0)
        axf.plot(closed[:, 0], closed[:, 1], color="#1f3b57", lw=0.6)
        axf.set_aspect("equal")
        axf.set_title(f"{p.part}: section {sec['name']} (true scale, mm)", fontsize=10, loc="left")
        axf.tick_params(labelsize=7)
        # the spec profile, sharp corners, for comparison
        d_dir = sec["direction"]
        spec = sharp_profile(p.T, p.plate_edge, p.upper_edge, far=0.0)
        dz = []
        for (d0, z0), (d1, z1) in zip(spec, spec[1:]):
            for t in np.linspace(0, 1, 40):
                dz.append((d0 + t * (d1 - d0), z0 + t * (z1 - z0)))
        for side, sign in enumerate((-1, 1)):
            ax = fig.add_subplot(gs[2 * k + 1, side])
            ax.fill(sign * closed[:, 0], closed[:, 1], color="#8fb3d9", lw=0)
            ax.plot(sign * closed[:, 0], closed[:, 1], color="#1f3b57", lw=1.0, label="part (from the STL)")
            sx = [outline.extent(d, d_dir) for d, _ in dz]
            ax.plot(sx, [z for _, z in dz], "--", color="#d0442f", lw=1.0, label="table (corners not rounded)")
            rim = sec["expected"]["rim"]
            ax.set_xlim(rim - 7.0, rim + 0.6)
            ax.set_ylim(-0.4, p.T + 0.4)
            ax.set_aspect("equal")
            ax.grid(True, lw=0.3, color="#bbbbbb")
            ax.tick_params(labelsize=7)
            got = sec["measured"][0 if sign == 1 else 1]
            ex = sec["expected"]
            txt = []
            for face, nm in (("upper", "upper"), ("plate", "plate side")):
                gl, gw = got[face]
                el, ew = ex[face]
                txt.append(f"{nm}: {'square' if el == 0 else f'{gl:.2f} x {gw:.2f}'}"
                           f"  (table {'square' if el == 0 else f'{el:.2f} x {ew:.2f}'})")
            ax.set_title(("left" if sign == -1 else "right") + " rim, zoomed (mirrored to read the same way)"
                         if sign == -1 else "right rim, zoomed", fontsize=9, loc="left")
            ax.text(0.01, 0.97, "\n".join(txt), transform=ax.transAxes, fontsize=8, va="top",
                    bbox=dict(boxstyle="round", fc="white", ec="#cccccc", alpha=0.9))
            if k == 0 and sign == 1:
                ax.legend(fontsize=7, loc="lower left")
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def write_glb(meshes: dict[str, trimesh.Trimesh], path: Path, flip: bool) -> None:
    """Every part laid out in a grid, seen from above (flip: turned over left to right, plate side up)."""
    sc = trimesh.Scene()
    names = list(meshes)
    cols, pitch = 6, 52.0
    for i, name in enumerate(names):
        t = meshes[name].copy()
        if flip:
            t.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [0, 1, 0]))
        t.apply_translation([(i % cols) * pitch, -(i // cols) * pitch, -t.bounds[0][2]])
        # colour each triangle by what it is, seen from above: the flat face light, a sloped band orange,
        # an engraving floor dark, walls mid-blue
        t.unmerge_vertices()
        nz = t.face_normals[:, 2]
        depth = t.bounds[1][2] - t.triangles_center[:, 2]
        col = np.tile([143, 179, 217, 255], (len(t.faces), 1))
        col[(nz > 0.999) & (depth < 0.05)] = [207, 224, 240, 255]
        col[(nz > 0.999) & (depth > 0.2) & (depth < 0.4)] = [12, 34, 66, 255]
        col[(nz > 0.2) & (nz <= 0.999)] = [226, 118, 28, 255]
        t.visual = trimesh.visual.ColorVisuals(t, face_colors=col)
        sc.add_geometry(t, node_name=f"vc__{name}", geom_name=f"vc__{name}")
    sc.export(str(path))


def plate_layout(names: list[str], bed: float = 256.0, cols: int = 4) -> dict[str, tuple[float, float]]:
    """Centre of each piece on one plate: rows of `cols`, first row at the back, around PLATE_CENTRE."""
    rows = math.ceil(len(names) / cols)
    px, py = PLATE_PITCH
    pos = {}
    for i, n in enumerate(names):
        r, c = divmod(i, cols)
        pos[n] = (PLATE_CENTRE[0] + (c - (cols - 1) / 2) * px, PLATE_CENTRE[1] + ((rows - 1) / 2 - r) * py)
    return pos


def write_3mf(solids: dict[str, m3d.Manifold], parts: list[Part], path: Path, template: Path | None) -> list[str]:
    """Every part on one plate of one Bambu Studio project file, each its own object named after its row, with the
    P5 and P10 settings stored on them. Returns problems (pieces off the bed or too close); empty when fine."""
    sys.path.insert(0, str(HERE.parent / "tools"))
    import bambu_project as BP
    names = [p.part for p in parts]
    pos = plate_layout(names, BP.BED)
    placed, boxes = {}, {}
    for p in parts:
        s = solids[p.part]
        b = s.bounding_box()
        cx, cy = pos[p.part]
        placed[p.part] = s.translate((cx - (b[0] + b[3]) / 2, cy - (b[1] + b[4]) / 2, -b[2]))
        boxes[p.part] = placed[p.part].bounding_box()
    problems = []
    for n, b in boxes.items():
        if b[0] < 5 or b[1] < 5 or b[3] > BP.BED - 5 or b[4] > BP.BED - 5:
            problems.append(f"{n} is within 5 mm of the bed's edge or off it")
    for i, a in enumerate(names):
        for b_ in names[i + 1:]:
            A, B = boxes[a], boxes[b_]
            gap = max(B[0] - A[3], A[0] - B[3], B[1] - A[4], A[1] - B[4])
            if gap < 5:
                problems.append(f"{a} and {b_} are {gap:.1f} mm apart")
    objects = [dict(name=p.part, plate=1, settings=OBJECT_SETTINGS[p.print], parts=[(p.part, placed[p.part], 1)])
               for p in parts]
    BP.write_project(objects, ["battle discs job 1"], path, template)
    return problems


def finish_pictures(out: Path, names: list[str]) -> None:
    """sections.pdf (one page per part) and top-views.png (rendered with tools/render3d, which needs
    `npm install` in tools/render3d once per session; skipped with a note if it is missing)."""
    import subprocess
    from PIL import Image
    pages = [Image.open(out / "sections" / f"{n}-section.png").convert("RGB") for n in names]
    pages[0].save(out / "sections.pdf", save_all=True, append_images=pages[1:], resolution=110)
    tools = HERE.parent / "tools"
    if not (tools / "render3d" / "node_modules").exists():
        print("top views skipped: run (cd tools/render3d && npm install) once, then this script again")
        return
    for glb, png in (("top-views-upper.glb", "top-upper.png"), ("top-views-plate-side.glb", "top-plate.png")):
        subprocess.run(["node", str(tools / "render3d" / "render.mjs"), str(out / glb), str(out / png),
                        "0", "0", "1800", "940"], check=True, capture_output=True)
    subprocess.run([sys.executable, str(tools / "picture_sheet.py"), str(out / "top-views.png"),
                    "Job 1 test pieces, seen from above (orange: sloped band, blue: engraved)",
                    str(out / "top-upper.png"), "Upper faces, as they sit on the printer plate",
                    str(out / "top-plate.png"), "Plate-side faces (each piece turned over left to right): ID, dot, "
                    "P15 base's locating ring; the foot is the small disc", "--cols", "1", "--cell", "1800x940"],
                   check=True, capture_output=True)


# ---------------------------------------------------------------- report

def fmt_edge(e: tuple[float, float]) -> str:
    return "square" if e == (0.0, 0.0) else f"{e[0]:.1f} x {e[1]:.1f}"


def report(parts: list[Part], results: dict[str, dict]) -> str:
    L = ["# Job 1 checks: measured from the exported STL files", "",
         f"Tolerance {TOLERANCE} mm. Lift x width are measured on cross-sections through the centre, on both rims;"
         " the table shows the rim furthest from the spec. The 0.2 mm roundings are left out of the measurement"
         " (each straight cut is carried on to its face and to the side wall, as the spec draws it).", "",
         "| Part | Section | Size X x Y (mm) | T | Plate-side edge: spec / measured | Upper edge: spec / measured |"
         " Watertight | Volume (mm³) | Mass (g) | Flags |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for p in parts:
        r = results[p.part]
        for k, sec in enumerate(r["sections"]):
            cells = []
            for face in ("plate", "upper"):
                ex = sec["expected"][face]
                worst = max(sec["measured"], key=lambda g: max(abs(g[face][0] - ex[0]), abs(g[face][1] - ex[1])))
                gl, gw = worst[face]
                cells.append("square / square" if ex == (0.0, 0.0) and (gl, gw) == (0.0, 0.0) else
                             f"{ex[0]:.2f} x {ex[1]:.2f} / {gl:.3f} x {gw:.3f}")
            first = k == 0
            L.append(f"| {p.part if first else ''} | {sec['name']} | "
                     f"{(f'{r['size'][0]:.3f} x {r['size'][1]:.3f}') if first else ''} | "
                     f"{(f'{r['size'][2]:.3f}') if first else ''} | {cells[0]} | {cells[1]} | "
                     f"{('yes' if r['watertight'] and r['is_volume'] and r['bodies'] == 1 else 'NO') if first else ''} | "
                     f"{(f'{r['volume_mm3']:.0f}') if first else ''} | {(f'{r['mass_g']:.2f}') if first else ''} | "
                     f"{('; '.join(r['flags']) or 'none') if first else ''} |")
    L += ["", "Expected sizes: discs 40.000 x 40.000 (P15 foot 32.000); hexagons 45.569 across the corners (x) x"
          " 40.000 across the flats (y). Through a hexagon corner, a band wider than the 2 mm corner radius measures"
          " wider than on a side (P14 upper: 5.464), because the cut runs square to each side.", "",
          "## Engravings", "",
          "| Part | Upper face | Plate-side face |", "|---|---|---|"]
    for p in parts:
        e = results[p.part]["engraving"]
        cells = []
        for face in ("upper", "plate"):
            i = e[face]
            if not i["wanted"]:
                cells.append("none" if i["holes_inside"] == 0 else "UNEXPECTED")
            else:
                ok = i["holes_inside"] > 0 and i["holes_past_depth"] == 0
                h = f", {i['height']:.2f} mm tall" if "height" in i else ""
                cells.append(f"{'0.30 mm deep' if ok else 'DEPTH WRONG'}{h}")
        L.append(f"| {p.part} | {cells[0]} | {cells[1]} |")
    L += ["", "(Plate-side heights include the dot or, on P15's base, the locating ring.)", ""]
    return "\n".join(L)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--job" in argv:                            # job 2's pieces are built by job2.py, with this script's methods
        i = argv.index("--job")
        job, argv = argv[i + 1], argv[:i] + argv[i + 2:]
        if job == "2":
            sys.path.insert(0, str(HERE))
            import job2
            return job2.main(argv)
        if job != "1":
            raise SystemExit(f"no job {job}: there are jobs 1 and 2")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--job", help="1 (this table, the default) or 2 (job2_pieces.csv, built by job2.py)")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--only", nargs="*", help="build only these parts (e.g. P2 P14)")
    ap.add_argument("--no-pictures", action="store_true")
    ap.add_argument("--template", type=Path, help="a project Allen saved in Bambu Studio for his X2D (his printer, "
                    "filaments and settings come with the 3MF); without it the 3MF is the pieces and their settings")
    args = ap.parse_args(argv)
    parts = [p for p in read_table() if not args.only or p.part in args.only]
    out = args.out
    (out / "stl").mkdir(parents=True, exist_ok=True)
    (out / "sections").mkdir(parents=True, exist_ok=True)
    results, meshes, solids = {}, {}, {}
    for p in parts:
        solid = build(p)
        solids[p.part] = solid
        stl = out / "stl" / f"{p.part}.stl"
        to_trimesh(solid).export(stl)
        mesh = trimesh.load_mesh(stl)               # check the file as written, not the solid in memory
        meshes[p.part] = mesh
        results[p.part] = measure(p, mesh)
        r = results[p.part]
        print(f"{p.part:9s} {r['size'][0]:7.3f} x {r['size'][1]:7.3f} x {r['size'][2]:5.3f} mm  "
              f"{r['volume_mm3']:7.0f} mm3  {r['mass_g']:5.2f} g  "
              f"{'watertight' if r['watertight'] else 'NOT WATERTIGHT'}  flags: {'; '.join(r['flags']) or 'none'}")
        if not args.no_pictures:
            draw_section(p, r, out / "sections" / f"{p.part}-section.png")
    (out / "CHECKS.md").write_text(report(parts, results), encoding="utf-8")
    slim = {k: {kk: vv for kk, vv in v.items() if kk != "sections"} | {
        "sections": [{kk: vv for kk, vv in s.items() if kk != "loop"} for s in v["sections"]]} for k, v in results.items()}
    (out / "checks.json").write_text(json.dumps(slim, indent=1), encoding="utf-8")
    if not args.no_pictures:
        write_glb(meshes, out / "top-views-upper.glb", flip=False)
        write_glb(meshes, out / "top-views-plate-side.glb", flip=True)
        finish_pictures(out, [p.part for p in parts])
    bad = [k for k, v in results.items() if v["flags"]]
    plate = write_3mf(solids, parts, out / "battle-discs-job1.3mf", args.template)
    for problem in plate:
        print("plate:", problem)
    print(f"\nwrote {out}  ({len(parts)} parts; flagged: {', '.join(bad) or 'none'}; "
          f"plate: {'; '.join(plate) or 'fits'})")
    return 1 if bad or plate else 0


if __name__ == "__main__":
    sys.exit(main())
