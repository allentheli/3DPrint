#!/usr/bin/env python3
"""Battle disc game, job 2: band and top test pieces.

Run it through the job-1 script (same methods, same rules):

    python -I battle-discs/make_test_pieces.py --job 2                  # writes output/battle-discs/job2/
    python -I battle-discs/make_test_pieces.py --job 2 --only B9 C2    # some parts only
    python -I battle-discs/make_test_pieces.py --job 2 --set plug-tiles   # tighter plug tiles -> .../plug-tiles/
    python -I battle-discs/make_test_pieces.py --job 2 --set job3         # job 3: the four outline bases -> .../job3/

Builds every part in `job2_pieces.csv` (one row per printed part), writes one STL per part lying the way it prints,
reads each STL back and measures it against the table and the shared numbers below, writes one Bambu Studio 3MF per
plate (plate 1 without supports, plate 2 for supports; with `--template`, one 3MF with both plates and the supports set
on plate 2's objects) and, for a look before handing over, cross-sections and pictures of both plates.

How the parts are built (job 1's method, `make_test_pieces.py`): a disc with edge cuts is the outline moved in by
d(z), stacked ring by ring (`loft`), with every corner of the d(z) drawing rounded 0.2 mm. Turned shapes (pockets, the
saucer, the tops' caps) are their (r, z) drawing revolved. The tail ramp is the disc cut by a plane, its edges rounded
by shrinking the sharp shape 0.2 mm and rolling a 0.2 mm ball over it. IDs, the dot and the arrows are cut 0.3 mm deep.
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
import shapely.geometry as sg
import trimesh
from shapely.geometry.polygon import orient

import make_test_pieces as J
import outline_bases as OB

HERE = J.HERE
TABLE = HERE / "job2_pieces.csv"
DEFAULT_OUT = HERE.parent / "output" / "battle-discs" / "job2"

# ---------------------------------------------------------------- shared numbers (the brief's "unless stated otherwise")
BASE_DIAMETER = 40.0      # every base piece
FILLET = J.FILLET         # 0.2 mm on every sharp corner where the shape allows
TOP_ROUND = 0.6           # the tops' top edges
HEX_CORNER = 0.6          # corner radius of the socket hole and of every plug
HEX_CHAMFER = 0.3         # at both ends of the hole and on the plug's end
PLUG_LENGTH = 2.5         # out of the tile or cap
PLUG_BURIED = 0.5         # the plug also runs this far into its tile or cap, so the two are one solid
PLUG_FIT = 11.88          # tested (Allen, 2026-12-13, the plug test plate: "its C"): the plug across the flats for the
                          # 12.0 mm hole, on a 3.2 mm plug (cat_tops_3d.PLUG_LENGTH) printed upright like the tops.
                          # Before: tiles gave 11.88 (between 85 and 90); job 3's 11.88 tops (2.5 mm plug) were "too
                          # tight somehow on the job 3 plate": 11.85; of the cat tops at 11.85 x 2.5 a few were a
                          # little loose, but from the band side "it fits good" (the hole is wider at the deck end,
                          # printed on the plate). Plug test (plug_test.py, upright on supports): A 11.85 x 2.5,
                          # B 11.85 x 3.2, C 11.88 x 3.2, D 11.82 x 3.2; C held best. Use on new tops, 3.2 mm long.
ARM_WIDTH = 6.0
ARM_DROP = 1.0            # the arm's underside, past ARM_DROP_FROM, below the cap's underside
ARM_DROP_FROM = 20.4      # mm from the centre (the base's rim is at 20.0)
WALL_BOTTOM = 0.5         # the shield wall starts inside the cap
SAUCER_TIP_ROUND = 0.2    # B13's rim tip (a 45-degree corner)
ARROW = dict(length=12.0, head=5.0, head_width=6.0, shaft=2.0)
ARC_STEPS = 60            # straight pieces in B9's arc band and C2's dome
SEGMENTS = 360            # points round every turned shape (one per degree, starting on +x)
MIN_TURN = math.radians(2.0)   # corners gentler than this are the points of a drawn arc: not rounded
MARGIN = J.FACE_MARGIN    # engravings stay this far inside the flat part of a face
TOLERANCE = J.TOLERANCE
DENSITY = J.DENSITY
DEPTH = J.ENGRAVE_DEPTH

# Only in a one-file project made with Allen's template (--template); without one each plate is its own file with no
# object settings. Plate 2 carries a PLA-only fallback: a 0.24 mm gap (two layers) above the supports, easier to lift
# off than the preset's 0.12. With PETG, Allen picks it as the support interface in Bambu Studio and accepts its own
# X2D recommendation (zero gap, tree hybrid); a stored zero gap would weld PLA supports on if PETG were missed.
# Every piece also carries the brief's print settings, so the file opens ready to slice whatever his template's preset
# is (his Taipei lamp file: 0.16 mm, 15% gyroid). "zig-zag" is Bambu Studio's key for Rectilinear.
PRINT_SETTINGS = {"layer_height": "0.12", "sparse_infill_density": "100%", "sparse_infill_pattern": "zig-zag",
                  "elefant_foot_compensation": "0.15"}
OBJECT_SETTINGS = {"solid": PRINT_SETTINGS,
                   "supports": {**PRINT_SETTINGS, "enable_support": "1", "support_type": "normal(auto)",
                                "support_top_z_distance": "0.24"}}
# With a template: the file's own title (his template's belongs to the Taipei lamp), and the prime tower's corner on
# each plate. Only plate 2 uses a second filament (PETG supports); his template's prime tower is 60 mm wide and its
# spot (138, 182) is on plate 2's top row, so it goes to the empty front right corner (checked in write_3mf).
PROJECT_METADATA = {"Title": "Battle discs, job 2: band and top test pieces", "ProfileTitle": "",
                    "ProfileDescription": "", "Description": "", "DesignerCover": "", "ProfileCover": ""}
WIPE_TOWER = (185.0, 10.0)
WIPE_TOWER_SIZE = 60.0     # his template's prime_tower_width; its depth taken as no more than this
PLATE_NAMES = ["job 2 plate 1 - bases (no supports)", "job 2 plate 2 - tops and B14 (supports)"]
PLATE_ROWS = {1: [["B1", "B2", "B3", "B4"], ["B5", "B6", "B7", "B8"], ["B9", "B10", "B11", "B12"],
                  ["B13", "S1", ("TP1", "TP2", "TP3", "TP4")]],
              2: [["C7", "C6", "C5"], ["C4", "C1", "C2"], ["C3", "B14"]]}
# What `--set` builds: job 2 itself, or the tighter plug tiles (Allen, 2026-12-12: tile 8, 11.8 mm, fit best of TP1-TP4
# "and even then it feels like it can still be a little tighter"). Each tile's number is its plug's hundredths (85 is
# 11.85); 12 is the full 12.00 mm, the hole's own size. They go into the S1 he already printed.
SETS = {
    "job2": dict(table=TABLE, rows=PLATE_ROWS, names=PLATE_NAMES, file="battle-discs-job2.3mf", out=DEFAULT_OUT,
                 title="Battle discs, job 2: band and top test pieces"),
    "plug-tiles": dict(table=HERE / "plug_tiles_pieces.csv", rows={1: [[("TP5", "TP6", "TP7", "TP8")]]},
                       names=["plug tiles 11.85 to 12.00"], file="battle-discs-plug-tiles.3mf",
                       out=DEFAULT_OUT.parent / "plug-tiles", title="Battle discs: tighter plug tiles"),
    # Job 3 (Allen, 2026-12-12). The four outline bases (round, hexagon, flower, star; outline_bases.py), each with a
    # tested band, all one height, and C1b and C5b, C1 and C5 with the tested 11.88 mm plug (C5b: Allen, 2026-12-12).
    # One plate; the two tops alone have supports.
    # From the talk after job 2 ("the band doesnt go all the way up to the top? so a lot of times the piece just bump
    # into each other instead of going over") every base has the 0.3 mm rim (Allen, 2026-12-12: "Let's just do no
    # wall"), so all take the 2.6 mm lift (B6-B8) at 3.5 mm. E1-E8 (B1-B8 with that rim, three heights) were dropped.
    "job3": dict(table=HERE / "job3_pieces.csv",
                 rows={1: [["R7", "H6", "S7", "F8"], ["C1b", "C5b"]]},   # the tops in front, clear of the prime tower
                 names=["job 3 - outline bases, C1 and C5 with the 11.88 plug"], file="battle-discs-job3.3mf",
                 out=DEFAULT_OUT.parent / "job3", title="Battle discs, job 3: outline bases"),
    # The final bases (Allen, 2026-12-13: "and give me the final bases"): job 3's four exactly as printed (the hole
    # too, so the cat tops' 3.2 mm plug grips them all the same), without the two test tops. One of each; he adds
    # copies in Bambu Studio.
    "bases": dict(table=HERE / "bases_pieces.csv", rows={1: [["R7", "H6"], ["S7", "F8"]]},
                  names=["battle disc bases - round, hexagon, star, flower"], file="battle-discs-bases.3mf",
                  out=DEFAULT_OUT.parent / "bases", title="Battle discs: the bases"),
}
MIN_BAND = 3.0            # outline bases (Allen, 2026-12-12): at least this much band everywhere,
MIN_FOOT = 2.0            # and this much footprint round the hole (from its corners)
RIM_MIN = 0.3             # the tallest band's rim; every outline base shares its height (lift + rim + 0.6 chamfer)
GAP = 10.0                # mm between pieces on a plate (5 is the least the check accepts)
BLOCK_GAP = 6.0           # between the four fit tiles, which sit as a 2 x 2 block
PLATE_CENTRE = J.PLATE_CENTRE


# ---------------------------------------------------------------- the parameter table

@dataclass
class Part:
    part: str
    label: str
    kind: str                              # band / ramp / saucer / tile / top
    T: float
    plate_edge: tuple[float, float]
    band: tuple[str, float, float] | None  # (straight / arc / ramp, lift, width or ramp start)
    extras: dict[str, str]
    id_faces: str                          # both / plate / upper / top
    dot: bool
    plate: int
    print: str
    expected_mass: tuple[float, float] | None
    tests: str
    notes: list[str] = field(default_factory=list)


def parse_band(text: str):
    t = text.strip().lower()
    if not t:
        return None
    style = "straight"
    for word in ("arc", "ramp"):
        if t.startswith(word):
            style, t = word, t[len(word):]
    lift, width = J.parse_edge(t)
    return (style, lift, width)


def read_table(path: Path = TABLE) -> list[Part]:
    parts = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            extras = {}
            for item in filter(None, (x.strip() for x in row["extras"].split(";"))):
                key, _, val = item.partition(" ")
                extras[key] = val.strip()
            em = row["expected_mass_g"].strip()
            parts.append(Part(
                part=row["part"], label=row["label"], kind=row["kind"].strip().lower(), T=float(row["thickness_mm"]),
                plate_edge=J.parse_edge(row["plate_edge"]) if row["plate_edge"].strip() else (0.0, 0.0),
                band=parse_band(row["band"]), extras=extras, id_faces=row["id_faces"].strip().lower(),
                dot=row["dot"].strip().lower() == "yes", plate=int(row["plate"]), print=row["print"].strip().lower(),
                expected_mass=tuple(float(v) for v in (em.split("-") * 2)[:2]) if em else None, tests=row["tests"]))
    return parts


def nums(text: str) -> list[float]:
    return [float(v) for v in text.replace("x", " ").split()]


# ---------------------------------------------------------------- shapes

class Stadium:
    """An arm seen from above: a bar `half` wide either side of the +x axis from the origin to `end`, both ends round."""

    def __init__(self, end: float, half: float):
        self.end, self.half, self.breaks = end, half, []

    def ring(self, d: float) -> np.ndarray:
        r = self.half - d
        right = [(self.end + r * math.cos(a), r * math.sin(a)) for a in np.radians(np.linspace(-90, 90, 49))]
        n = max(2, math.ceil(self.end / 1.0))
        top = [(x, r) for x in np.linspace(self.end, 0, n + 1)[1:-1]]
        left = [(r * math.cos(a), r * math.sin(a)) for a in np.radians(np.linspace(90, 270, 49))]
        bottom = [(x, -r) for x in np.linspace(0, self.end, n + 1)[1:-1]]
        return np.array(right + top + left + bottom)


def revolve(pts, degrees: float = 360.0) -> m3d.Manifold:
    """The (r, z) drawing (a closed outline, r >= 0) turned round the z axis."""
    poly = orient(sg.Polygon(pts), 1.0)
    cs = m3d.CrossSection([np.asarray(poly.exterior.coords)[:-1]])
    return m3d.Manifold.revolve(cs, SEGMENTS, degrees)


def rounded(pts, radii, notes) -> list[tuple[float, float]]:
    """Corners of an open polyline rounded (radius per point; the first and last points stay)."""
    out = J.round_corners([np.array(q, float) for q in pts], radii, notes, min_turn=MIN_TURN)
    return [(float(q[0]), float(q[1])) for q in out]


def band_profile(p: Part) -> list[tuple[float, float]]:
    """(d, z) from the plate-side face round the rim to the band face, corners rounded; job 1's drawing with the
    band as a straight cut or, for an arc band, a circular arc that leaves the face level."""
    T, (lb, wb) = p.T, p.plate_edge
    style, lt, wt = p.band
    far = 3.0
    pts = [(wb + far, 0.0)] + ([(wb, 0.0), (0.0, lb)] if lb > 0 else [(0.0, 0.0)])
    if style == "arc":
        R = (wt ** 2 + lt ** 2) / (2 * lt)
        phi0 = math.asin(wt / R)
        for k in range(ARC_STEPS + 1):
            phi = phi0 * (1 - k / ARC_STEPS)
            pts.append((wt - R * math.sin(phi), T - R + R * math.cos(phi)))
    else:
        pts += [(0.0, T - lt), (wt, T)]
    pts.append((wt + far, T))
    return rounded(pts, FILLET, p.notes)[1:-1]


def plug(flats: float, z_end: float, z_root: float) -> m3d.Manifold:
    """Hexagon plug (corners on +-x, like the hole), chamfered at its free end z_end, reaching to z_root."""
    hexo = J.RoundedHexagon(flats, HEX_CORNER)
    c = HEX_CHAMFER
    prof = ([(c, z_end), (0.0, z_end + c), (0.0, z_root)] if z_end < z_root else
            [(0.0, z_root), (0.0, z_end - c), (c, z_end)])
    return J.loft(hexo, prof, "plug")


def hole_cutter(T: float, flats: float) -> m3d.Manifold:
    """The socket: the hexagon straight through, widened 0.3 mm at 45 degrees at both faces (carried on 0.5 mm past
    them, so the cut is clean)."""
    c, e = HEX_CHAMFER, 0.5
    prof = [(-(c + e), -e), (0.0, c), (0.0, T - c), (-(c + e), T + e)]
    return J.loft(J.RoundedHexagon(flats, HEX_CORNER), prof, "hole")


def pocket_cutter(T: float, radius: float, depth: float) -> m3d.Manifold:
    """Round pocket from the upper face: floor corner and top edge rounded 0.2 mm."""
    zf, F = T - depth, FILLET
    pts = [(0.0, zf), (radius - F, zf)]
    pts += [(radius - F + F * math.cos(a), zf + F + F * math.sin(a)) for a in np.radians(np.linspace(-90, 0, 9))[1:]]
    pts += [(radius + F + F * math.cos(a), T - F + F * math.sin(a)) for a in np.radians(np.linspace(180, 90, 9))]
    pts += [(radius + F, T + 1.0), (0.0, T + 1.0)]
    return revolve(pts)


def arrow_shape(tail_x: float, y: float) -> m3d.CrossSection:
    """An arrow pointing to -x (away from the tail), its tail at tail_x."""
    L, h, hw, s = ARROW["length"], ARROW["head"], ARROW["head_width"] / 2, ARROW["shaft"] / 2
    tip, base = tail_x - L, tail_x - L + h
    pts = [(tail_x, y - s), (tail_x, y + s), (base, y + s), (base, y + hw), (tip, y), (base, y - hw), (base, y - s)]
    poly = orient(sg.Polygon(pts), 1.0)
    return m3d.CrossSection([np.asarray(poly.exterior.coords)[:-1]])


def id_marks(label: str, dot: bool, at=(0.0, 0.0), height: float = J.ID_HEIGHT) -> m3d.CrossSection:
    """The ID (and the dot after it) as read looking straight at the face, centred at `at`, `height` tall."""
    cs = J.id_shape(label)
    if height != J.ID_HEIGHT:
        cs = cs.scale((height / J.ID_HEIGHT, height / J.ID_HEIGHT))
    if dot:
        half = cs.bounds()[2]
        cs = cs + m3d.CrossSection.circle(J.DOT_DIAMETER / 2, 96).translate((half + J.DOT_GAP + J.DOT_DIAMETER / 2, 0))
    return cs.translate(at)


def plate_view(cs: m3d.CrossSection) -> m3d.CrossSection:
    """Marks drawn as seen looking at the plate-side face, turned into model coordinates (mirrored left to right, so
    they read correctly with the piece turned over that way)."""
    return cs.mirror((1, 0))


def fits(cs: m3d.CrossSection, allowed) -> bool:
    zone = allowed.buffer(1e-6)
    return all(sg.Polygon(q).within(zone) for q in cs.to_polygons() if len(q) >= 3)


def place_id(p: Part, label: str, dot: bool, allowed, plate_side: bool, at=None, extra=None,
             height: float = J.ID_HEIGHT, quiet: bool = False):
    """The ID where it fits: at `at` or the centre, else the nearest spot straight below (-y) where it fits. None
    (with a note) if it fits nowhere."""
    tries = [at] if at is not None else [(0.0, -0.1 * k) for k in range(0, 200)]
    ok = []
    for xy in tries:
        cs = id_marks(label, dot, xy, height)
        cs = plate_view(cs) if plate_side else cs
        if extra is not None:
            cs = cs + extra
        if fits(cs, allowed):
            ok.append((xy, cs))
        elif ok:
            break
    if not ok:
        if not quiet:
            p.notes.append(f"{'plate-side' if plate_side else 'upper'} ID left off: no room")
        return None
    return ok[len(ok) // 2][1] if at is None and ok[0][0] != (0.0, 0.0) else ok[0][1]


# ---------------------------------------------------------------- building

@dataclass
class Face:
    name: str
    z: float                   # height of the face in the part's own (band-up / print) coordinates
    inward: int                # +1: material above the face (plate side), -1: below (a face looking up)
    marks: m3d.CrossSection    # what is cut in, model coordinates
    kind: str = "flat"         # flat / dome


@dataclass
class Built:
    solid: m3d.Manifold        # in design coordinates (= print coordinates except B14, which prints turned over)
    faces: list[Face]
    expect: dict
    flip: bool = False


def cut_marks(solid: m3d.Manifold, faces: list[Face]) -> m3d.Manifold:
    for f in faces:
        if f.marks is None or f.marks.is_empty() or f.kind != "flat":
            continue
        if f.inward < 0:
            solid = solid - f.marks.extrude(DEPTH + 1).translate((0, 0, f.z - DEPTH))
        else:
            solid = solid - f.marks.extrude(DEPTH + 1).translate((0, 0, f.z - 1))
    return solid


def disc_zone(r: float):
    return sg.Point(0, 0).buffer(r, 720)


def build_band(p: Part) -> Built:
    R = BASE_DIAMETER / 2
    prof = band_profile(p)
    solid = J.loft(J.Disc(BASE_DIAMETER), prof, p.part)
    plate_zone = disc_zone(R - prof[0][0] - MARGIN)
    upper_zone = disc_zone(R - prof[-1][0] - MARGIN)
    expect = {"profile": prof}
    if "pocket" in p.extras:
        dia, depth = nums(p.extras["pocket"])
        solid = solid - pocket_cutter(p.T, dia / 2, depth)
        upper_zone = upper_zone.difference(disc_zone(dia / 2 + FILLET + MARGIN))
        expect["pocket"] = (dia, depth)
    if "hole" in p.extras:
        flats = nums(p.extras["hole"])[0]
        solid = solid - hole_cutter(p.T, flats)
        keep_out = sg.Polygon(J.RoundedHexagon(flats, HEX_CORNER).ring(-(HEX_CHAMFER + MARGIN)))
        plate_zone, upper_zone = plate_zone.difference(keep_out), upper_zone.difference(keep_out)
        expect["hole"] = flats
    faces = []
    if p.id_faces in ("both", "upper"):
        faces.append(Face("upper", p.T, -1, place_id(p, p.label, False, upper_zone, False)))
    if p.id_faces in ("both", "plate"):
        faces.append(Face("plate", 0.0, +1, place_id(p, p.label, p.dot, plate_zone, True)))
    faces = [f for f in faces if f.marks is not None]
    solid = cut_marks(solid, faces)
    return Built(solid, faces, expect, flip="upside-down" in p.extras)


def build_ramp(p: Part) -> Built:
    """The disc with 0.6 x 0.6 edges on both faces, cut by one flat ramp at the tail (+x). Every edge is rounded by
    FILLET: the sharp shape is shrunk by FILLET (exact for this convex shape) and a FILLET ball rolled over it."""
    R, T, (lb, wb) = BASE_DIAMETER / 2, p.T, p.plate_edge
    _, lift, start = p.band
    sec = sg.Polygon([(-R + wb, 0), (R - wb, 0), (R, lb), (R, T - lb), (R - wb, T), (-R + wb, T), (-R, T - lb),
                      (-R, lb)])
    half = orient(sec.buffer(-FILLET, join_style=2, mitre_limit=10).intersection(sg.box(0, -1, R + 1, T + 1)), 1.0)
    core = m3d.Manifold.revolve(m3d.CrossSection([np.asarray(half.exterior.coords)[:-1]]), SEGMENTS)
    s = lift / (R - start)                       # ramp: z = T - s (x - start) for x >= start
    v = math.hypot(s, 1.0)
    core = core.trim_by_plane((-s / v, 0.0, -1.0 / v), -(T + s * start) / v + FILLET)
    solid = core.minkowski_sum(m3d.Manifold.sphere(FILLET, 32))
    if solid.status() != m3d.Error.NoError:
        raise RuntimeError(f"{p.part}: rounding failed")
    tang = FILLET * math.tan(math.atan2(lb, wb) / 2)
    flat = disc_zone(R - wb - tang - MARGIN)
    upper_zone = flat.intersection(sg.box(-R, -R, start - FILLET - MARGIN, R))
    arrow_up, arrow_plate = arrow_shape(5.0, -5.5), arrow_shape(6.0, -5.5)
    faces = [Face("upper", T, -1, place_id(p, p.label, False, upper_zone, False, at=(-2.0, 4.5), extra=arrow_up)),
             Face("plate", 0.0, +1, place_id(p, p.label, p.dot, flat, True, at=(0.0, 4.5), extra=arrow_plate))]
    faces = [f for f in faces if f.marks is not None]
    return Built(cut_marks(solid, faces), faces, {"lift": lift, "start": start})


def build_saucer(p: Part) -> Built:
    R, shell = BASE_DIAMETER / 2, p.T
    flat, rim = float(p.extras["flat"]), float(p.extras["rim-lift"])
    th = math.atan2(rim, R - flat)                         # 45 degrees for 17.5 / 2.5
    knee = flat - shell * math.tan(th / 2)                 # where the upper face starts to rise
    pts = [(0.0, 0.0), (flat, 0.0), (R, rim), (R, rim + shell / math.cos(th)), (knee, shell), (0.0, shell)]
    prof = rounded(pts, [0, FILLET, FILLET, SAUCER_TIP_ROUND, FILLET, 0], p.notes)
    solid = revolve(prof)
    tb = FILLET * math.tan(th / 2)
    faces = [Face("upper", shell, -1, place_id(p, p.label, False, disc_zone(knee - tb - MARGIN), False)),
             Face("plate", 0.0, +1, place_id(p, p.label, p.dot, disc_zone(flat - tb - MARGIN), True))]
    faces = [f for f in faces if f.marks is not None]
    expect = {"flat": flat, "rim": rim, "angle": math.degrees(th), "shell": shell,
              "height": max(z for _, z in prof), "unrounded_height": rim + shell / math.cos(th)}
    return Built(cut_marks(solid, faces), faces, expect)


def build_tile(p: Part) -> Built:
    size, flats = float(p.extras["size"]), float(p.extras["plug"])
    tile_part = J.Part(part=p.part, label="", outline="disc", size=size, corner_radius=0, T=p.T,
                       plate_edge=(0.0, 0.0), upper_edge=(0.0, 0.0), id_faces="none", dot=False, ring_d=0,
                       print="solid", tests="")
    solid = J.body(tile_part, J.Disc(size)) + plug(flats, p.T + PLUG_LENGTH, p.T - PLUG_BURIED)
    zone = disc_zone(size / 2 - FILLET - MARGIN)
    faces = [Face("plate", 0.0, +1, place_id(p, p.label, False, zone, True, at=(0.0, 0.0)))]
    faces = [f for f in faces if f.marks is not None]
    return Built(cut_marks(solid, faces), faces, {"size": size, "plug": flats})


def arm(end: float, angle: float, T: float) -> m3d.Manifold:
    """One arm along `angle` from the centre to `end` mm out (round tip), top level with the cap's top (T), its
    underside ARM_DROP below the cap's underside from ARM_DROP_FROM outward and level with it inside that."""
    half = ARM_WIDTH / 2
    prof = rounded([(3.0, -ARM_DROP), (0.0, -ARM_DROP), (0.0, T), (3.0, T)], [0, FILLET, TOP_ROUND, 0], [])[1:-1]
    bar = J.loft(Stadium(end - half, half), prof, "arm")
    F, r0 = FILLET, ARM_DROP_FROM
    cut = [(0.0, -ARM_DROP - 1), (r0 + F, -ARM_DROP - 1), (r0 + F, -ARM_DROP)]
    cut += [(r0 + F + F * math.cos(a), -ARM_DROP + F + F * math.sin(a)) for a in np.radians(np.linspace(-90, -180, 9))[1:]]
    cut += [(r0, 0.0), (0.0, 0.0)]
    return (bar - revolve(cut)).rotate((0, 0, angle))


def wall(cap_r: float, thick: float, height: float, degrees: float) -> m3d.Manifold:
    """Shield wall on the cap's edge (centred on +y), `degrees` round from tip to tip, ends round in plan, top edges
    rounded TOP_ROUND. Its ends sit on whole degrees so its outer face matches the cap's."""
    w, rc = thick / 2, cap_r - thick / 2
    half = round(degrees / 2 - math.degrees(math.asin(w / rc)))     # end centres at +-half degrees from +y
    prof = rounded([(cap_r - thick + 0.0, WALL_BOTTOM), (cap_r, WALL_BOTTOM), (cap_r, height),
                    (cap_r - thick, height), (cap_r - thick, WALL_BOTTOM + 0.01)],
                   [0, 0, TOP_ROUND, TOP_ROUND, 0], [])
    body = revolve(prof, 2 * half).rotate((0, 0, 90 - half))
    end_prof = rounded([(0.0, WALL_BOTTOM), (w, WALL_BOTTOM), (w, height), (0.0, height)], [0, 0, TOP_ROUND, 0], [])
    for a in (90 - half, 90 + half):
        puck = m3d.Manifold.revolve(m3d.CrossSection([np.asarray(orient(sg.Polygon(end_prof), 1.0).exterior.coords)[:-1]]),
                                    120)
        body = body + puck.translate((rc * math.cos(math.radians(a)), rc * math.sin(math.radians(a)), 0))
    return body


def build_top(p: Part) -> Built:
    cap_d, flats, T = nums(p.extras["cap"])[0], float(p.extras["plug"]), p.T
    R = cap_d / 2
    expect = {"cap": cap_d, "plug": flats, "T": T}
    if "dome" in p.extras:
        top = float(p.extras["dome"])
        Rd = (R ** 2 + (top - T) ** 2) / (2 * (top - T))
        zc = top - Rd                                       # the dome is a sphere about (0, zc)
        rf = TOP_ROUND                                      # its edge: a 0.6 mm round touching the side and the dome
        fc = (R - rf, zc + math.sqrt((Rd - rf) ** 2 - (R - rf) ** 2))
        at = math.atan2(fc[1] - zc, fc[0])
        fillet = [(fc[0] + rf * math.cos(a), fc[1] + rf * math.sin(a)) for a in np.linspace(0, at, 17)]
        dome = [(Rd * math.cos(a), zc + Rd * math.sin(a)) for a in np.linspace(at, math.pi / 2, ARC_STEPS + 1)]
        pts = [(0.0, 0.0), (R, 0.0)] + fillet + dome[1:-1] + [(0.0, top)]
        prof = rounded(pts, [0, FILLET] + [0] * (len(pts) - 2), p.notes)
        expect.update(dome=top, dome_radius=Rd, height=top)
    else:
        prof = rounded([(0.0, 0.0), (R, 0.0), (R, T), (0.0, T)], [0, FILLET, TOP_ROUND, 0], p.notes)
        expect["height"] = T
    cap = revolve(prof)
    pieces = [cap, plug(flats, -PLUG_LENGTH, PLUG_BURIED)]
    zone = disc_zone(R - TOP_ROUND - MARGIN)
    if "wall" in p.extras:
        thick, height, degrees = nums(p.extras["wall"])
        pieces.append(wall(R, thick, height, degrees))
        zone = zone.intersection(disc_zone(R - thick - MARGIN))
        expect.update(wall=(thick, height, degrees), height=height)
    arms = []
    if "arms" in p.extras:
        for k, end in enumerate(nums(p.extras["arms"])):
            arms.append((end, 180.0 * k))                         # a second arm points the opposite way
            pieces.append(arm(end, 180.0 * k, T))
        expect["arms"] = arms
    solid = m3d.Manifold.batch_boolean(pieces, m3d.OpType.Add)
    marks = place_id(p, p.label, False, zone, False, at=(0.0, 0.0))
    faces = []
    if marks is not None:
        if "dome" in p.extras:
            cutter = marks.extrude(10).translate((0, 0, 0.5)) - cap.translate((0, 0, -DEPTH))
            solid = solid - cutter
            faces.append(Face("top", expect["dome"], -1, marks, kind="dome"))
        else:
            faces.append(Face("top", T, -1, marks))
            solid = cut_marks(solid, faces)
    # print plug-down: the plug's end on the plate
    solid = solid.translate((0, 0, PLUG_LENGTH))
    for f in faces:
        f.z += PLUG_LENGTH
    return Built(solid, faces, expect)


def build_outline(p: Part) -> Built:
    """A base with one of the four outlines (outline_bases.py): round footprint, band as straight lines from the
    footprint's edge out to the outline at the band's lift, a rim up to the 0.6 x 0.6 top chamfer, the hexagon hole
    with its corners on the ports, the ID on the deck (the face on the plate, the top in play)."""
    kind = p.extras["outline"]
    port = float(p.extras.get("port", OB.PORT_ARC))         # 0: pointed corners (Allen: crisper hexagon and star)
    loop, info = OB.outline(kind, port)
    T, (lb, wb) = p.T, p.plate_edge
    _, lift, width = p.band
    R_min = float(np.hypot(loop[:, 0], loop[:, 1]).min())
    r_fp = OB.PORT_RADIUS - width
    flats = nums(p.extras["hole"])[0]
    hole_corner = (flats / 2 - HEX_CORNER) / J.COS30 + HEX_CORNER
    if R_min - r_fp < MIN_BAND - 1e-9:                      # Allen: shrink the footprint as little as possible
        new = R_min - MIN_BAND
        p.notes.append(f"footprint shrunk from {2 * r_fp:.1f} to {2 * new:.1f} mm across, for {MIN_BAND:.0f} mm of band "
                       f"at the narrowest")
        r_fp = new
    if r_fp - hole_corner < MIN_FOOT - 1e-9:
        p.notes.append(f"only {r_fp - hole_corner:.2f} mm of footprint round the hole's corners")
    rim = T - lb - lift
    if rim < RIM_MIN - 1e-9:
        raise ValueError(f"{p.part}: lift {lift} leaves a rim of {rim:.2f} mm under T {T}")
    solid = OB.base_solid(loop, T, lift, r_fp, chamfer=lb, fillet=FILLET) - hole_cutter(T, flats)
    poly = sg.Polygon(loop)
    zone = poly.buffer(-(lb + FILLET * math.tan(math.radians(22.5)) + MARGIN), quad_segs=32)
    zone = zone.difference(sg.Polygon(J.RoundedHexagon(flats, HEX_CORNER).ring(-(HEX_CHAMFER + MARGIN))))
    marks = None
    for h in (J.ID_HEIGHT, 7.0, 6.0, 5.0):
        marks = place_id(p, p.label, p.dot, zone, True, height=h, quiet=True)
        if marks is not None:
            if h != J.ID_HEIGHT:
                p.notes.append(f"ID {h:.0f} mm tall to fit between the hole and the rim")
            break
    if marks is None:
        p.notes.append("ID left off: no room on the deck")
    faces = [Face("plate", 0.0, +1, marks)] if marks is not None else []
    expect = dict(kind=kind, loop=loop, info=info, lift=lift, width=width, r_fp=r_fp, rim=rim, hole=flats,
                  hole_corner=hole_corner, R_min=R_min, port=port)
    return Built(cut_marks(solid, faces), faces, expect)


BUILDERS = {"band": build_band, "ramp": build_ramp, "saucer": build_saucer, "tile": build_tile, "top": build_top,
            "outline": build_outline}


def build(p: Part) -> Built:
    b = BUILDERS[p.kind](p)
    if b.solid.status() != m3d.Error.NoError or len(b.solid.decompose()) != 1:
        raise RuntimeError(f"{p.part}: not one closed solid")
    return b


def print_solid(b: Built, p: Part) -> m3d.Manifold:
    """The part as it lies on the plate: B14 turned over (band face down), the rest as built."""
    return b.solid.rotate((180, 0, 0)).translate((0, 0, p.T)) if b.flip else b.solid


def to_design(mesh: trimesh.Trimesh, b: Built, p: Part) -> trimesh.Trimesh:
    if not b.flip:
        return mesh
    m = mesh.copy()
    m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0]))
    m.apply_translation([0, 0, p.T])
    return m


# ---------------------------------------------------------------- measuring the exported files

def section(mesh: trimesh.Trimesh, direction, offset: float = 0.0) -> list[np.ndarray]:
    """Loops of the vertical cut along `direction` (through the centre, or `offset` to its left) as (s, z)."""
    a = np.array([direction[0], direction[1], 0.0])
    n = np.array([-direction[1], direction[0], 0.0])
    path = mesh.section(plane_origin=n * offset, plane_normal=n)
    return [np.c_[q @ a, q[:, 2]] for q in path.discrete] if path is not None else []


def side(loops: list[np.ndarray], sign: int) -> np.ndarray:
    """The loop reaching furthest to one side, mirrored so that side is +s."""
    q = max(loops, key=lambda q: (sign * q[:, 0]).max())
    return np.c_[sign * q[:, 0], q[:, 1]]


def dense(loop: np.ndarray, step: float = 0.02) -> np.ndarray:
    """Points every `step` mm along a closed loop (a cut through big flat triangles has few points)."""
    pts = np.vstack([loop, loop[:1]])
    out = []
    for p0, p1 in zip(pts, pts[1:]):
        n = max(1, int(math.ceil(np.linalg.norm(p1 - p0) / step)))
        out.extend(p0 + (p1 - p0) * t for t in np.arange(n) / n)
    return np.array(out)


def slice_loops(mesh: trimesh.Trimesh, z: float) -> list[np.ndarray]:
    path = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    return [q[:, :2] for q in path.discrete] if path is not None else []


def across(loop: np.ndarray, angle_deg: float) -> float:
    d = np.array([math.cos(math.radians(angle_deg)), math.sin(math.radians(angle_deg))])
    v = loop @ d
    return float(v.max() - v.min())


def hex_loop(mesh, z: float) -> np.ndarray:
    """The hexagon (hole or plug) in the slice at z: the loop nearest the centre."""
    loops = slice_loops(mesh, z)
    return min(loops, key=lambda q: np.linalg.norm(q, axis=1).mean())


def fit_line(pts: np.ndarray) -> tuple[float, float]:
    b, a = np.polyfit(pts[:, 0], pts[:, 1], 1)
    return a, b                                   # z = a + b s


def fit_circle(pts: np.ndarray) -> tuple[float, float, float]:
    A = np.c_[2 * pts[:, 0], 2 * pts[:, 1], np.ones(len(pts))]
    c = np.linalg.lstsq(A, (pts ** 2).sum(1), rcond=None)[0]
    return c[0], c[1], math.sqrt(c[2] + c[0] ** 2 + c[1] ** 2)


class Checks:
    def __init__(self, part: str):
        self.part, self.rows, self.flags = part, [], []

    def add(self, what: str, spec: float, got: float, tol: float = TOLERANCE, unit: str = "mm"):
        bad = bool(not (abs(got - spec) <= tol))
        self.rows.append({"what": what, "spec": spec, "got": got, "tol": tol, "unit": unit, "bad": bad})
        if bad:
            self.flags.append(f"{what} {got:.3f} vs {spec:.3f}")

    def fail(self, text: str):
        self.flags.append(text)


def holes(mesh, z: float) -> list[np.ndarray]:
    """Every loop of the slice at z except the outline (the one enclosing the most area)."""
    loops = slice_loops(mesh, z)
    if not loops:
        return []
    areas = [abs(sg.Polygon(q).area) if len(q) >= 3 else 0 for q in loops]
    k = int(np.argmax(areas))
    return [q for i, q in enumerate(loops) if i != k]


def same_loop(a: np.ndarray, b: np.ndarray, tol: float = 0.1) -> bool:
    return bool(np.all(np.abs(np.r_[a.min(0), a.max(0)] - np.r_[b.min(0), b.max(0)]) < tol))


def check_engraving(c: Checks, mesh, f: Face):
    """A flat face's marks: there just inside the depth, gone just past it, nothing deeper, and the engraved area's
    outer box where the marks were drawn."""
    zin, zpast, zref = (f.z + f.inward * (DEPTH - 0.01), f.z + f.inward * (DEPTH + 0.01), f.z + f.inward * (DEPTH + 0.2))
    hin, hpast, href = holes(mesh, zin), holes(mesh, zpast), holes(mesh, zref)
    new = [q for q in hin if not any(same_loop(q, r) for r in hpast)]
    if not new:
        c.fail(f"{f.name}-face engraving missing")
        return
    if len(hpast) != len(href):
        c.fail(f"{f.name}-face engraving deeper than {DEPTH} mm")
    pts = np.vstack(new)
    x0, y0, x1, y1 = f.marks.bounds()
    c.add(f"{f.name}-face engraving width", x1 - x0, float(np.ptp(pts[:, 0])))
    c.add(f"{f.name}-face engraving height", y1 - y0, float(np.ptp(pts[:, 1])))
    c.add(f"{f.name}-face engraving centre x", (x0 + x1) / 2, float(pts[:, 0].min() + pts[:, 0].max()) / 2)
    c.add(f"{f.name}-face engraving centre y", (y0 + y1) / 2, float(pts[:, 1].min() + pts[:, 1].max()) / 2)


def check_no_engraving(c: Checks, mesh, name: str, z: float, inward: int):
    hin = holes(mesh, z + inward * (DEPTH - 0.01))
    href = holes(mesh, z + inward * (DEPTH + 0.2))
    if len(hin) != len(href):
        c.fail(f"{name} face has an engraving it should not have")


def check_rims(c: Checks, mesh, plate_edge, upper_edge, window: float, sides=(1, -1), directions=((1, 0), (0, 1))):
    for direction in directions:
        loops = section(mesh, direction)
        for sign in sides:
            name = f"{'x' if direction[0] else 'y'}{'+' if sign > 0 else '-'} rim"
            got = J.measure_rim(side(loops, sign), window)
            c.add(f"{name}: edge of the rim", BASE_DIAMETER / 2, got["rim"])
            for face, spec in (("plate", plate_edge), ("upper", upper_edge)):
                if spec is None:
                    continue
                c.add(f"{name}: {face}-side lift", spec[0], got[face][0])
                c.add(f"{name}: {face}-side width", spec[1], got[face][1])


def measure(p: Part, b: Built, mesh_print: trimesh.Trimesh) -> dict:
    c = Checks(p.part)
    lo, hi = mesh_print.bounds
    res = {"part": p.part, "watertight": bool(mesh_print.is_watertight and mesh_print.is_winding_consistent
                                              and mesh_print.is_volume),
           "bodies": len(mesh_print.split(only_watertight=False)), "size": [float(v) for v in hi - lo],
           "volume_mm3": float(mesh_print.volume), "mass_g": float(mesh_print.volume) / 1000 * DENSITY}
    if not res["watertight"]:
        c.fail("not watertight")
    if res["bodies"] != 1:
        c.fail(f"{res['bodies']} separate bodies")
    if abs(lo[2]) > 1e-6:
        c.fail("does not stand on Z = 0")
    mesh = to_design(mesh_print, b, p)
    getattr(sys.modules[__name__], f"measure_{p.kind}")(c, p, b, mesh, res)
    for f in b.faces:
        if f.kind == "flat":
            check_engraving(c, mesh, f)
    if p.expected_mass:
        lo_m, hi_m = p.expected_mass
        if not (lo_m - 0.1 <= res["mass_g"] <= hi_m + 0.1):
            c.fail(f"mass {res['mass_g']:.2f} g vs the brief's {lo_m}-{hi_m} g")
    res["rows"], res["flags"], res["notes"] = c.rows, c.flags, p.notes
    return res


def measure_band(c: Checks, p: Part, b: Built, mesh, res):
    R = BASE_DIAMETER / 2
    style, lift, width = p.band
    lo, hi = mesh.bounds
    for k, what in enumerate(("size X", "size Y")):
        c.add(what, BASE_DIAMETER, hi[k] - lo[k])
    c.add("thickness", p.T, hi[2] - lo[2])
    window = min(width + 2.0, 12.0)
    check_rims(c, mesh, p.plate_edge, (lift, width) if style == "straight" else None, window)
    if style == "arc":
        Rs = (width ** 2 + lift ** 2) / (2 * lift)
        for sign in (1, -1):
            q = dense(side(section(mesh, (1, 0)), sign))
            band = q[(q[:, 1] > p.T / 2) & (q[:, 0] > R - width + 0.3) & (q[:, 0] < R - 0.35)]
            sc, zc, Rf = fit_circle(band)
            dev = np.abs(np.hypot(band[:, 0] - (R - width), band[:, 1] - (p.T - Rs)) - Rs).max()
            tag = "+" if sign > 0 else "-"
            c.add(f"x{tag} arc band: radius", Rs, Rf, tol=0.3)
            c.add(f"x{tag} arc band: leaves the face (mm in from the rim)", width, R - sc)
            c.add(f"x{tag} arc band: lift at the rim", lift, p.T - (zc + math.sqrt(Rf ** 2 - (R - sc) ** 2)))
            c.add(f"x{tag} arc band: furthest from the drawn arc", 0.0, float(dev))
    if "pocket" in b.expect:
        dia, depth = b.expect["pocket"]
        loop = min(slice_loops(mesh, p.T - depth / 2), key=lambda q: np.linalg.norm(q, axis=1).mean())
        c.add("pocket diameter (x)", dia, across(loop, 0))
        c.add("pocket diameter (y)", dia, across(loop, 90))
        q = dense(side(section(mesh, (1, 0)), 1))
        floor = q[(np.abs(q[:, 0]) < dia / 2 - 1) & (q[:, 1] > 0.5)]
        c.add("pocket depth", depth, p.T - float(np.median(floor[:, 1])))
    if "hole" in b.expect:
        check_hole(c, mesh, p.T, b.expect["hole"])
    upper = [f for f in b.faces if f.name == "upper"]
    if not upper:
        check_no_engraving(c, mesh, "upper", p.T, -1)


def check_hole(c: Checks, mesh, T: float, flats: float) -> float:
    """The socket: across the flats and the corners halfway up, the chamfer at both faces, straight just inside.
    Returns the measured distance from the centre to a corner."""
    corners = 2 * ((flats / 2 - HEX_CORNER) / J.COS30 + HEX_CORNER)
    mid = hex_loop(mesh, T / 2)
    for a in (30, 90, 150):
        c.add(f"hole across the flats ({a} deg)", flats, across(mid, a))
    for a in (0, 60, 120):
        c.add(f"hole across the corners ({a} deg)", corners, across(mid, a))
    for z, name in ((0.05, "plate side"), (T - 0.05, "upper side")):
        c.add(f"hole chamfer, 0.05 mm in from the {name}", flats + 2 * (HEX_CHAMFER - 0.05),
              across(hex_loop(mesh, z), 90))
    c.add("hole straight 0.35 mm in", flats, across(hex_loop(mesh, 0.35), 90))
    return max(across(mid, a) for a in (0, 60, 120)) / 2


def measure_outline(c: Checks, p: Part, b: Built, mesh, res):
    e, T = b.expect, p.T
    loop, lift, r_fp = e["loop"], e["lift"], e["r_fp"]
    lb = p.plate_edge[0]
    lo, hi = mesh.bounds
    c.add("size X", float(np.ptp(loop[:, 0])), hi[0] - lo[0])
    c.add("size Y", float(np.ptp(loop[:, 1])), hi[1] - lo[1])
    c.add("thickness (all outline bases share it)", T, hi[2] - lo[2])
    r_all = np.hypot(mesh.vertices[:, 0], mesh.vertices[:, 1])
    c.add("furthest from the centre (nothing past the 40 mm circle)", OB.PORT_RADIUS, float(r_all.max()), tol=0.001)
    # halfway up the rim's straight stretch (the outline itself), between the 0.2 mm roundings at its ends; the band's
    # rounding is longest at the ports, where the band is gentlest (a 0.3 mm rim under a 2.6 x 11 band keeps 0.06 mm)
    t_top = FILLET * math.tan(math.atan2(p.plate_edge[1], lb) / 2)
    t_band = FILLET * math.tan((math.pi / 2 - math.atan2(lift, p.band[2])) / 2)
    zr = lb + (t_top + e["rim"] - t_band) / 2
    rim_loop = max(slice_loops(mesh, zr), key=lambda q: sg.Polygon(q).area)
    th = np.degrees(np.arctan2(rim_loop[:, 1], rim_loop[:, 0]))
    rr = np.hypot(rim_loop[:, 0], rim_loop[:, 1])
    c.add("outline nearest the centre (solid middle 32 mm across)", e["R_min"], float(rr.min()))
    if e["kind"] != "round":
        for pa in OB.PORT_ANGLES:
            d = (th - pa + 180) % 360 - 180
            near = np.abs(d) < 25
            if e["port"] == 0:                               # a pointed corner: its tip on the circle, at the port
                k = np.argmax(np.where(near, rr, -np.inf))
                c.add(f"corner at {pa:.0f} deg: tip on the 40 mm circle", OB.PORT_RADIUS, float(rr[k]))
                c.add(f"corner at {pa:.0f} deg: tip's direction (deg)", 0.0, float(d[k]), tol=0.1, unit="deg")
                continue
            dd = d[near & (rr > OB.PORT_RADIUS - 1e-4)]       # the flower's petals leave it tangentially
            c.add(f"port at {pa:.0f} deg: arc on the 40 mm circle (mm)", e["port"],
                  math.radians(float(dd.max() - dd.min())) * OB.PORT_RADIUS)
            c.add(f"port at {pa:.0f} deg: centred (deg)", 0.0, float(dd.max() + dd.min()) / 2, tol=0.1, unit="deg")
        for va in [pa + 30 for pa in OB.PORT_ANGLES]:
            d = (th - va + 180) % 360 - 180
            near = np.abs(d) < 10
            k = np.argmin(np.where(near, rr, np.inf))
            c.add(f"between ports at {va:.0f} deg: distance from the centre",
                  float(OB.radius_at(loop, np.array([math.radians(va)]))[0]), float(rr[k]))
            if e["kind"] != "hexagon":                       # a straight side has no single innermost point
                c.add(f"between ports at {va:.0f} deg: innermost point's direction (deg)", 0.0, float(d[k]), tol=0.2,
                      unit="deg")
    feet = []
    for ang in np.arange(0.0, 60.0, 5.0):
        dirn = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
        R_here = float(OB.radius_at(loop, np.array([math.radians(ang)]))[0])
        window = min(R_here - r_fp + 2.0, R_here - 7.6)
        got = J.measure_rim(side(section(mesh, dirn), 1), window)
        foot = got["rim"] - got["upper"][1]
        feet.append(foot)
        c.add(f"{ang:.0f} deg: band lift at the outline", lift, got["upper"][0])
        c.add(f"{ang:.0f} deg: footprint radius (round)", r_fp, foot)
        if ang % 30 == 0:                                    # square to the outline here: the top chamfer is 0.6 x 0.6
            c.add(f"{ang:.0f} deg: top chamfer lift", lb, got["plate"][0])
            if e["port"] == 0 and ang % 60 == 0:             # a pointed corner: the cut runs down its middle, where
                deck = sg.Polygon(loop).buffer(-p.plate_edge[1], quad_segs=32)   # the 0.6 chamfers of its sides meet
                d_here = float(OB.radius_at(np.asarray(deck.exterior.coords)[:-1], np.array([math.radians(ang)]))[0])
                c.add(f"{ang:.0f} deg: top chamfer width (down the corner's middle)", R_here - d_here, got["plate"][1])
            else:
                c.add(f"{ang:.0f} deg: top chamfer width", p.plate_edge[1], got["plate"][1])
            c.add(f"{ang:.0f} deg: rim", e["rim"], T - got["plate"][0] - got["upper"][0])
    band = float(rr.min()) - float(np.mean(feet))
    c.add("narrowest band", e["R_min"] - r_fp, band)
    if band < MIN_BAND - TOLERANCE:
        c.fail(f"narrowest band {band:.2f} mm, under {MIN_BAND:.0f}")
    corner = check_hole(c, mesh, T, e["hole"])
    foot = float(np.mean(feet)) - corner
    c.add("footprint round the hole's corners", r_fp - e["hole_corner"], foot)
    if foot < MIN_FOOT - TOLERANCE:
        c.fail(f"footprint round the hole {foot:.2f} mm, under {MIN_FOOT:.0f}")
    check_no_engraving(c, mesh, "footprint", T, -1)
    res["rim_mm"], res["footprint_mm"], res["narrowest_band_mm"] = e["rim"], 2 * r_fp, float(rr.min()) - r_fp


def measure_ramp(c: Checks, p: Part, b: Built, mesh, res):
    R, T = BASE_DIAMETER / 2, p.T
    lo, hi = mesh.bounds
    for k, what in enumerate(("size X", "size Y")):
        c.add(what, BASE_DIAMETER, hi[k] - lo[k])
    c.add("thickness", T, hi[2] - lo[2])
    check_rims(c, mesh, p.plate_edge, p.plate_edge, 3.0, directions=((0, 1),))
    check_rims(c, mesh, p.plate_edge, p.plate_edge, 3.0, sides=(-1,), directions=((1, 0),))
    check_rims(c, mesh, p.plate_edge, None, 3.0, sides=(1,), directions=((1, 0),))
    lift, start = b.expect["lift"], b.expect["start"]
    for off in (0.0, 8.0, -8.0):
        q = dense(side(section(mesh, (1, 0), off), 1))
        x_rim = math.sqrt(R ** 2 - off ** 2)
        ramp = q[(q[:, 0] > start + 1) & (q[:, 0] < x_rim - 1) & (q[:, 1] > 1.0)]
        a, sl = fit_line(ramp)
        where = "centre" if off == 0 else f"{off:+.0f} mm to the side"
        c.add(f"ramp ({where}): starts at x", start, (T - a) / sl)
        c.add(f"ramp ({where}): lift at the tail tip (x = {R:.0f})", lift, T - (a + sl * R))
    line = [q for q in slice_loops(mesh, T - 0.05) if q[:, 0].max() > start]
    pts = np.vstack(line)
    crease = pts[(pts[:, 0] > start - 1) & (np.abs(pts[:, 1]) < 15)]
    c.add("ramp start line: straight (spread along x)", 0.0, float(np.ptp(crease[:, 0])))


def measure_saucer(c: Checks, p: Part, b: Built, mesh, res):
    e = b.expect
    lo, hi = mesh.bounds
    for k, what in enumerate(("size X", "size Y")):
        c.add(what, BASE_DIAMETER, hi[k] - lo[k])
    c.add("height (rim tip rounded)", e["height"], hi[2] - lo[2])
    for direction in ((1, 0), (0, 1)):
        loops = section(mesh, direction)
        for sign in (1, -1):
            q = dense(side(loops, sign))
            tag = f"{'x' if direction[0] else 'y'}{'+' if sign > 0 else '-'}"
            low = q[(q[:, 0] > e["flat"] + 0.4) & (q[:, 0] < 19.6) & (q[:, 1] < q[:, 0] - e["flat"] + 0.9)]
            a, sl = fit_line(low)
            c.add(f"{tag} underside: angle (deg)", e["angle"], math.degrees(math.atan(sl)), tol=0.3, unit="deg")
            c.add(f"{tag} underside: flat out to", e["flat"], -a / sl)
            c.add(f"{tag} underside: height at the rim", e["rim"], a + sl * BASE_DIAMETER / 2)
            up = q[(q[:, 0] > 17.4) & (q[:, 0] < 19.3) & (q[:, 1] > q[:, 0] - e["flat"] + 0.9)]
            a2, sl2 = fit_line(up)
            c.add(f"{tag} shell thickness on the slope", e["shell"], (a2 - a) * math.cos(math.atan(sl)))
            ring = q[(q[:, 0] > 13) & (q[:, 0] < 16)]
            c.add(f"{tag} shell thickness, flat centre", e["shell"], float(ring[:, 1].max() - ring[:, 1].min()))
            c.add(f"{tag} rim", BASE_DIAMETER / 2, float(q[:, 0].max()))


def measure_tile(c: Checks, p: Part, b: Built, mesh, res):
    size, flats = b.expect["size"], b.expect["plug"]
    lo, hi = mesh.bounds
    for k, what in enumerate(("size X", "size Y")):
        c.add(what, size, hi[k] - lo[k])
    c.add("height (tile + plug)", p.T + PLUG_LENGTH, hi[2] - lo[2])
    q = dense(side(section(mesh, (0, 1)), 1))
    c.add("tile thickness", p.T, float(q[(q[:, 0] > size / 2 - 2) & (q[:, 0] < size / 2 - 0.5), 1].max()))
    measure_plug(c, mesh, flats, p.T + PLUG_LENGTH / 2, p.T + PLUG_LENGTH - 0.05)


def measure_plug(c: Checks, mesh, flats: float, z_mid: float, z_end: float):
    corners = 2 * ((flats / 2 - HEX_CORNER) / J.COS30 + HEX_CORNER)
    loop = hex_loop(mesh, z_mid)
    for a in (30, 90, 150):
        c.add(f"plug across the flats ({a} deg)", flats, across(loop, a))
    for a in (0, 60, 120):
        c.add(f"plug across the corners ({a} deg; 0 = +x)", corners, across(loop, a))
    c.add("plug end chamfer, 0.05 mm from the end", flats - 2 * (HEX_CHAMFER - 0.05), across(hex_loop(mesh, z_end), 90))


def measure_top(c: Checks, p: Part, b: Built, mesh, res):
    e = b.expect
    zu, R = PLUG_LENGTH, e["cap"] / 2
    lo, hi = mesh.bounds
    x_max = max([R] + [end for end, ang in e.get("arms", []) if ang == 0])
    x_min = -max([R] + [end for end, ang in e.get("arms", []) if ang == 180])
    c.add("size X (cap and arms)", x_max - x_min, hi[0] - lo[0])
    c.add("size Y", e["cap"], hi[1] - lo[1])
    c.add("height above the cap's underside", e["height"], hi[2] - zu)
    measure_plug(c, mesh, e["plug"], zu / 2, 0.05)
    q = dense(side(section(mesh, (0, 1)), -1))
    under = q[(q[:, 0] > 7.5) & (q[:, 0] < R - 1) & (q[:, 1] < zu + 0.5)]
    c.add("plug length (cap underside above its end)", PLUG_LENGTH, float(np.median(under[:, 1])))
    edge = slice_loops(mesh, zu + 0.5 * min(e["T"], 1.0))
    c.add("cap radius (-y)", R, -float(np.vstack(edge)[:, 1].min()))
    top = q[(q[:, 0] > 8) & (q[:, 0] < R - 1) & (q[:, 1] > zu + 0.5)]
    if "dome" in e:
        Rd = e["dome_radius"]
        cz = zu + e["dome"] - Rd
        dev = np.abs(np.hypot(top[:, 0], top[:, 1] - cz) - Rd).max()
        c.add("dome: furthest from the drawn sphere", 0.0, float(dev))
        s0, z0, Rf = fit_circle(top)
        c.add("dome: height at the centre", e["dome"], z0 + Rf - zu)
        c.add("dome: thickness at the edge (r = 20)", e["T"], z0 + math.sqrt(Rf ** 2 - (R - s0) ** 2) - zu)
        q2 = dense(side(section(mesh, (1, 0), 1.5), 1))
        letters = q2[(q2[:, 0] < 7) & (q2[:, 0] > -7) & (q2[:, 1] > zu + 2)]
        dz = np.sqrt(Rd ** 2 - letters[:, 0] ** 2 - 1.5 ** 2) + cz - letters[:, 1]
        c.add("dome ID: engraving depth", DEPTH, float(dz.max()), tol=0.02)
        if (dz > DEPTH - 0.02).sum() < 10:
            c.fail("dome ID: engraving missing")
    else:
        c.add("cap thickness", e["T"], float(np.median(top[:, 1])) - zu)
    if "wall" in e:
        thick, height, degrees = e["wall"]
        loops = slice_loops(mesh, zu + 3.5)
        pts = np.vstack(loops)
        r = np.hypot(pts[:, 0], pts[:, 1])
        ang = np.degrees(np.arctan2(pts[:, 1], pts[:, 0]))
        c.add("wall: inner radius", R - thick, float(r.min()))
        c.add("wall: outer radius", R, float(r.max()))
        c.add("wall: angle round, tip to tip (deg)", degrees, float(np.ptp(ang)), tol=0.5, unit="deg")
        c.add("wall: centred on +y (deg)", 90.0, float(ang.min() + ang.max()) / 2, tol=0.5, unit="deg")
    for end, angle in e.get("arms", []):
        d = (math.cos(math.radians(angle)), math.sin(math.radians(angle)))
        tag = f"arm to {'+' if angle == 0 else '-'}x"
        c.add(f"{tag}: reach from the centre", end, float((mesh.vertices[:, :2] @ np.array(d)).max()))
        q = dense(side(section(mesh, d), 1))
        tip = end - ARM_WIDTH / 2
        c.add(f"{tag}: underside past {ARM_DROP_FROM} mm (below the cap's underside)", ARM_DROP,
              zu - float(np.median(q[(q[:, 0] > ARM_DROP_FROM + 0.4) & (q[:, 0] < end - 0.4) & (q[:, 1] < zu - 0.5), 1])))
        c.add(f"{tag}: underside from the cap to {ARM_DROP_FROM} mm", 0.0,
              zu - float(np.median(q[(q[:, 0] > R + 0.5) & (q[:, 0] < ARM_DROP_FROM - 0.3) & (q[:, 1] < zu + 0.5), 1])))
        step = q[(q[:, 1] > zu - ARM_DROP + 0.3) & (q[:, 1] < zu - 0.3) & (q[:, 0] > R) & (q[:, 0] < ARM_DROP_FROM + 1.5)]
        c.add(f"{tag}: step at", ARM_DROP_FROM, float(np.median(step[:, 0])))
        c.add(f"{tag}: top level with the cap's top", e["T"],
              float(np.median(q[(q[:, 0] > R + 1) & (q[:, 0] < tip - 1) & (q[:, 1] > zu), 1])) - zu)
        span = np.vstack([dense(lp) for lp in slice_loops(mesh, zu - 0.5)])
        part = span[span @ np.array(d) > ARM_DROP_FROM + 0.3]
        c.add(f"{tag}: width", ARM_WIDTH, float(np.ptp(part @ np.array([-d[1], d[0]]))))


# ---------------------------------------------------------------- plates and the 3MF

def layout(rows, boxes: dict[str, tuple[float, float]]) -> dict[str, tuple[float, float]]:
    """Centre of each part's footprint on the bed: rows from the back, each row centred, the whole block centred on
    PLATE_CENTRE. A tuple in a row is a 2 x 2 block (the fit tiles)."""
    def item_size(it):
        if isinstance(it, tuple):
            w = max(boxes[n][0] for n in it)
            d = max(boxes[n][1] for n in it)
            return 2 * w + BLOCK_GAP, 2 * d + BLOCK_GAP
        return boxes[it]
    row_sizes = [[item_size(it) for it in row] for row in rows]
    depths = [max(d for _, d in rs) for rs in row_sizes]
    total = sum(depths) + GAP * (len(rows) - 1)
    pos, y = {}, PLATE_CENTRE[1] + total / 2
    for row, rs, depth in zip(rows, row_sizes, depths):
        width = sum(w for w, _ in rs) + GAP * (len(row) - 1)
        x = PLATE_CENTRE[0] - width / 2
        cy = y - depth / 2
        for it, (w, d) in zip(row, rs):
            cx = x + w / 2
            if isinstance(it, tuple):
                sw, sd = (w - BLOCK_GAP) / 2, (d - BLOCK_GAP) / 2
                for k, n in enumerate(it):
                    pos[n] = (cx + (-1 if k % 2 == 0 else 1) * (sw + BLOCK_GAP) / 2,
                              cy + (1 if k < 2 else -1) * (sd + BLOCK_GAP) / 2)
            else:
                pos[it] = (cx, cy)
            x += w + GAP
        y -= depth + GAP
    return pos


def write_3mf(solids: dict[str, m3d.Manifold], parts: list[Part], path: Path, template: Path | None,
              rows_by_plate=PLATE_ROWS, plate_names=PLATE_NAMES, title: str | None = None) -> list[str]:
    sys.path.insert(0, str(HERE.parent / "tools"))
    import bambu_project as BP
    by_name = {p.part: p for p in parts}
    problems, objects, boxes_on = [], [], {}
    for plate in (1, 2):
        rows = [[it for it in row if (all(n in by_name for n in it) if isinstance(it, tuple) else it in by_name)]
                for row in rows_by_plate.get(plate, [])]
        rows = [r for r in rows if r]
        if not rows:
            continue
        names = [n for row in rows for it in row for n in (it if isinstance(it, tuple) else (it,))]
        boxes = {}
        for n in names:
            b = solids[n].bounding_box()
            boxes[n] = (b[3] - b[0], b[4] - b[1])
        pos = layout(rows, boxes)
        placed = {}
        for n in names:
            s = solids[n]
            b = s.bounding_box()
            cx, cy = pos[n]
            placed[n] = s.translate((cx - (b[0] + b[3]) / 2, cy - (b[1] + b[4]) / 2, -b[2]))
            bb = placed[n].bounding_box()
            if bb[0] < 5 or bb[1] < 5 or bb[3] > BP.BED - 5 or bb[4] > BP.BED - 5:
                problems.append(f"{n} is within 5 mm of the bed's edge or off it (plate {plate})")
        for i, a in enumerate(names):
            for b_ in names[i + 1:]:
                A, B = placed[a].bounding_box(), placed[b_].bounding_box()
                gap = max(B[0] - A[3], A[0] - B[3], B[1] - A[4], A[1] - B[4])
                if gap < 5:
                    problems.append(f"{a} and {b_} are {gap:.1f} mm apart (plate {plate})")
        boxes_on[plate] = [placed[n].bounding_box() for n in names]
        objects += [dict(name=n, plate=plate, settings=OBJECT_SETTINGS[by_name[n].print],
                         parts=[(n, placed[n], 1)]) for n in names]
        if any(by_name[n].plate != plate for n in names):
            problems.append(f"plate {plate} holds a part the table puts on another plate")
    plates = sorted({o["plate"] for o in objects})
    if template is None:
        # Bambu Studio sets up plates only from a 3MF that carries its project settings; without Allen's template
        # everything opened on one plate (Allen, 2026-12-12). So one file per plate, each opened as its own project,
        # with no settings on the objects: plate 2's supports are set for its whole file (see README.md).
        for k in plates:
            mine = [dict(o, plate=1, settings={}) for o in objects if o["plate"] == k]
            BP.write_project(mine, [plate_names[k - 1]], plate_file(path, k))
        return problems
    x, y = WIPE_TOWER                   # only a plate with supports can get a second filament (PETG), so a prime tower
    for plate, boxes in boxes_on.items():
        if not any(o["plate"] == plate and by_name[o["name"]].print == "supports" for o in objects):
            continue
        for b in boxes:
            gap = max(x - b[3], b[0] - (x + WIPE_TOWER_SIZE), y - b[4], b[1] - (y + WIPE_TOWER_SIZE))
            if gap < 5:
                problems.append(f"the prime tower spot is {gap:.1f} mm from a piece (plate {plate})")
    for o in objects:
        o["plate"] = plates.index(o["plate"]) + 1
    BP.write_project(objects, [plate_names[k - 1] for k in plates], path, template,
                     metadata={**PROJECT_METADATA, "Title": title or PROJECT_METADATA["Title"]}, wipe_tower=[WIPE_TOWER] * len(plates))
    return problems


def plate_file(path: Path, plate: int) -> Path:
    """battle-discs-job2.3mf -> battle-discs-job2-plate1.3mf: one plate's file, made without a template."""
    return path.with_name(f"{path.stem}-plate{plate}{path.suffix}")


# ---------------------------------------------------------------- pictures (for a look before handing over)

def draw_sections(p: Part, mesh: trimesh.Trimesh, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    dirs = [((1, 0), "along x (left to right)"), ((0, 1), "along y (front to back)")]
    fig, axes = plt.subplots(len(dirs), 1, figsize=(14, 3.2 * len(dirs)), dpi=110)
    for ax, (d, name) in zip(axes, dirs):
        for q in section(mesh, d):
            cl = np.vstack([q, q[:1]])
            ax.fill(cl[:, 0], cl[:, 1], color="#8fb3d9", lw=0)
            ax.plot(cl[:, 0], cl[:, 1], color="#1f3b57", lw=0.6)
        ax.set_aspect("equal")
        ax.grid(True, lw=0.3, color="#cccccc")
        ax.set_title(f"{p.part}: cut through the centre {name}, as printed (mm, true scale)", fontsize=10, loc="left")
        ax.tick_params(labelsize=7)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def write_plate_glb(solids: dict[str, m3d.Manifold], parts: list[Part], plate: int, path: Path,
                    rows_by_plate=PLATE_ROWS) -> None:
    names = [p.part for p in parts if p.plate == plate]
    boxes = {}
    for n in names:
        b = solids[n].bounding_box()
        boxes[n] = (b[3] - b[0], b[4] - b[1])
    rows = [[it for it in row if (all(n in boxes for n in it) if isinstance(it, tuple) else it in boxes)]
            for row in rows_by_plate.get(plate, [])]
    pos = layout([r for r in rows if r], boxes)
    sc = trimesh.Scene()
    for n in names:
        b = solids[n].bounding_box()
        t = J.to_trimesh(solids[n].translate((pos[n][0] - (b[0] + b[3]) / 2, pos[n][1] - (b[1] + b[4]) / 2, -b[2])))
        t.unmerge_vertices()
        nz = t.face_normals[:, 2]
        col = np.tile([143, 179, 217, 255], (len(t.faces), 1))
        col[nz > 0.999] = [207, 224, 240, 255]
        col[(nz > 0.2) & (nz <= 0.999)] = [226, 118, 28, 255]
        col[nz < -0.2] = [120, 120, 120, 255]
        t.visual = trimesh.visual.ColorVisuals(t, face_colors=col)
        sc.add_geometry(t, node_name=f"vc__{n}", geom_name=f"vc__{n}")
    bed = trimesh.creation.box(extents=[256, 256, 0.4])
    bed.apply_translation([128, 128, -0.2])
    bed.visual = trimesh.visual.ColorVisuals(bed, face_colors=[60, 60, 60, 255])
    sc.add_geometry(bed, node_name="vc__bed", geom_name="vc__bed")
    sc.apply_transform(trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0]))   # the viewer's up is +y
    sc.export(str(path))


def finish_pictures(out: Path, names: list[str], title: str = "Job 2") -> None:
    import subprocess
    from PIL import Image
    pages = [Image.open(out / "sections" / f"{n}-section.png").convert("RGB") for n in names]
    pages[0].save(out / "sections.pdf", save_all=True, append_images=pages[1:], resolution=110)
    tools = HERE.parent / "tools"
    if not (tools / "render3d" / "node_modules").exists():
        print("plate pictures skipped: run (cd tools/render3d && npm install) once, then this script again")
        return
    shots = []
    for plate in (1, 2):
        glb = out / f"plate{plate}.glb"
        if not glb.exists():
            continue
        for view, az, el in (("top", 0, 89), ("angle", -25, 30)):
            png = out / f"plate{plate}-{view}.png"
            subprocess.run(["node", str(tools / "render3d" / "render.mjs"), str(glb), str(png), str(az), str(el),
                            "1400", "1100"], check=True, capture_output=True)
            shots += [str(png), f"Plate {plate}, {view}"]
    if shots:
        subprocess.run([sys.executable, str(tools / "picture_sheet.py"), str(out / "plates.png"),
                        f"{title}: plates (orange: sloped surfaces, grey: overhangs)", *shots, "--cols", "2",
                        "--cell", "1400x1100"], check=True, capture_output=True)


# ---------------------------------------------------------------- report

def report(parts: list[Part], results: dict[str, dict]) -> str:
    L = ["# Job 2 checks: measured from the exported STL files", "",
         f"Tolerance {TOLERANCE} mm unless a row says otherwise. Rims are measured on cuts through the centre, with "
         "each straight cut carried on to its face and to the side wall (so the 0.2 mm roundings don't count).", "",
         "| Part | Mass (g) | Volume (mm³) | Size X x Y x Z | Watertight | Flags | Notes |", "|---|---|---|---|---|---|---|"]
    for p in parts:
        r = results[p.part]
        sz = " x ".join(f"{v:.2f}" for v in r["size"])
        L.append(f"| {p.part} | {r['mass_g']:.2f} | {r['volume_mm3']:.0f} | {sz} | "
                 f"{'yes' if r['watertight'] and r['bodies'] == 1 else 'NO'} | {'; '.join(r['flags']) or 'none'} | "
                 f"{'; '.join(dict.fromkeys(r['notes'])) or ''} |")
    for p in parts:
        r = results[p.part]
        L += ["", f"## {p.part}: {p.tests}", "", "| Check | Spec | Measured | |", "|---|---|---|---|"]
        for row in r["rows"]:
            L.append(f"| {row['what']} | {row['spec']:.3f} | {row['got']:.3f} | {'OFF' if row['bad'] else 'ok'} |")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", default="job2", choices=sorted(SETS), help="job2 (default), plug-tiles, job3 or bases")
    ap.add_argument("--out", type=Path, help="default: output/battle-discs/<the set's name>/")
    ap.add_argument("--only", nargs="*", help="build only these parts (e.g. B9 C2)")
    ap.add_argument("--no-pictures", action="store_true")
    ap.add_argument("--template", type=Path, help="a project Allen saved in Bambu Studio for his X2D")
    args = ap.parse_args(argv)
    chosen = SETS[args.set]
    parts = [p for p in read_table(chosen["table"]) if not args.only or p.part in args.only]
    out = args.out or chosen["out"]
    (out / "stl").mkdir(parents=True, exist_ok=True)
    (out / "sections").mkdir(parents=True, exist_ok=True)
    results, solids = {}, {}
    for p in parts:
        b = build(p)
        solid = print_solid(b, p)
        solids[p.part] = solid
        stl = out / "stl" / f"{p.part}.stl"
        J.to_trimesh(solid).export(stl)
        mesh = trimesh.load_mesh(stl)                  # check the file as written
        r = results[p.part] = measure(p, b, mesh)
        print(f"{p.part:5s} {r['size'][0]:6.2f} x {r['size'][1]:6.2f} x {r['size'][2]:5.2f} mm  {r['mass_g']:5.2f} g  "
              f"{'watertight' if r['watertight'] else 'NOT WATERTIGHT'}  flags: {'; '.join(r['flags']) or 'none'}"
              + (f"  ({'; '.join(dict.fromkeys(r['notes']))})" if r["notes"] else ""))
        if not args.no_pictures:
            draw_sections(p, mesh, out / "sections" / f"{p.part}-section.png")
    (out / "CHECKS.md").write_text(report(parts, results), encoding="utf-8")
    (out / "checks.json").write_text(json.dumps(results, indent=1, default=float), encoding="utf-8")
    plate = write_3mf(solids, parts, out / chosen["file"], args.template, chosen["rows"], chosen["names"],
                      chosen["title"])
    if not args.no_pictures:
        for k in (1, 2):
            if any(p.plate == k for p in parts):
                write_plate_glb(solids, parts, k, out / f"plate{k}.glb", chosen["rows"])
        finish_pictures(out, [p.part for p in parts], chosen["title"])
    for problem in plate:
        print("plate:", problem)
    bad = [k for k, v in results.items() if v["flags"]]
    print(f"\nwrote {out}  ({len(parts)} parts; flagged: {', '.join(bad) or 'none'}; plates: {'; '.join(plate) or 'fit'})")
    return 1 if bad or plate else 0


if __name__ == "__main__":
    sys.exit(main())
