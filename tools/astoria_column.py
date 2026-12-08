"""The Astoria Column (Astoria, Oregon, 1926) as a souvenir to print standing (Allen, 2026-11-29: "make a 3d file of the
column so we can print it out as a souvenir ... Make the outside picture as accurate as you can").

The mural is Attilio Pusterla's own full sketch of the frieze (the Friends of the Astoria Column publish it on their
"Artwork of the Column" page: one picture of the whole spiral, unrolled, 1926), wrapped round the shaft the way the
painting is: the drawing's middle faces west (the Lewis, Clark and Jefferson medallion over the door), its cut edges
meet on the east side, the bands climb the same way. The real mural is sgraffito (a light coat scratched through to a
dark one), so the dark parts of the picture are cut into the shaft; a dark brown wash wiped off the surface brings the
picture out the way the column shows it.

The shape comes from photos and the published numbers: 125 ft tall, the deck about 110 ft up, a 7 ft frieze about
525 ft long in 12 to 13 turns. Two-step square base with the door on the west face, a wreath ring (torus), a shaft that
narrows towards the top, a bead and an egg-and-dart capital, the square deck with its railing, the round lantern and
the ribbed dome. A small display plinth with ASTORIA COLUMN on the front is ours (--no-plinth leaves it off).

Two pieces, no supports: the column printed standing, and the deck with its lantern and dome printed standing on the
deck's flat underside (so the deck overhangs the capital as on the real one), glued on over a round peg.

    python -I tools/astoria_column.py <sketch.jpg> [--height 220] [--out output/astoria-column]
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import cv2
import manifold3d as m3d
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

M, CS = m3d.Manifold, m3d.CrossSection

# Real sizes in feet (from photos, scaled to the published 125 ft; the deck lands at ~108 ft, "about 110 ft up").
FT = dict(
    base_low=(22.5, 9.5), base_up=(19.5, 4.0), door=(3.8, 7.6),
    torus_h=3.5, torus_r=9.1,
    shaft_rb=7.0, shaft_rt=5.9,          # 14 ft across at the foot, about 16 % less at the top (the sketch is a trapezoid)
    plain=0.5, frieze=84.0, zigzag=1.2, bead=0.6,
    echinus_h=3.0, echinus_r=7.7,
    slab=(17.6, 2.3), rail_h=3.8,
    lantern_r=4.6, lantern_h=7.8, cornice=(5.15, 0.7),
    dome_r=4.75, dome_h=4.8, finial=2.7,
)
GRID = 0.2           # mm between points of the carved surfaces (finer than the 0.4 mm nozzle can follow)
PEG = (3.0, 2.0, 0.2)  # radius, height, gap: the peg on the capital and the hole under the deck (glued, so loose is fine)


def total_ft(f=FT) -> float:
    return (f["base_low"][1] + f["base_up"][1] + f["torus_h"] + f["plain"] + f["frieze"] + f["zigzag"] + f["bead"]
            + f["echinus_h"] + f["slab"][1] + f["lantern_h"] + f["cornice"][1] + f["dome_h"] + f["finial"])


# ---------------------------------------------------------------- the mural

def mural_depth(sketch: Path, n_theta: int, n_z: int, depth: float, px_mm: float, style: str = "tone",
                size: tuple[float, float] = (70.4, 145.3)) -> tuple[np.ndarray, dict]:
    """How deep to cut at each point of the frieze, on an n_theta x n_z grid (theta from east, counter-clockwise seen
    from above; z from the bottom of the frieze up). Also returns what was found in the sketch."""
    g = cv2.imread(str(sketch), cv2.IMREAD_GRAYSCALE)
    assert g is not None, f"cannot read {sketch}"
    g = g.astype(np.float32)
    H, W = g.shape
    # Ink: how much darker than the paper around it (the photo of the sketch is lit unevenly).
    paper = cv2.GaussianBlur(cv2.dilate(g, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))), (0, 0), 12)
    ink = np.clip(1.0 - g / np.maximum(paper, 1.0), 0.0, 1.0)

    # The drawing is a trapezoid (the shaft narrows): find its slanted left and right cut edges, where the dark
    # background of the photo starts. Below about row 760 the edges are outside the photo; the lines are carried on.
    lx, rx, ys = [], [], []
    for y in range(40, H - 40, 8):
        row = g[y]
        left = 0
        while left < 120 and row[left] < 95 and row[min(left + 3, W - 1)] < 95:
            left += 1
        right = W - 1
        while right > W - 120 and row[right] < 95 and row[max(right - 3, 0)] < 95:
            right -= 1
        if 2 < left < 100 and W - 100 < right < W - 3:
            lx.append(left); rx.append(right); ys.append(y)
    ys = np.array(ys, float)
    pl = np.polyfit(ys, lx, 1) if len(ys) > 10 else np.array([0.0, 0.0])
    pr = np.polyfit(ys, rx, 1) if len(ys) > 10 else np.array([0.0, W - 1.0])

    # Unroll onto a theta x y grid at the sketch's own resolution.
    wv = 1000
    th = (np.arange(wv) + 0.5) / wv
    yy = np.arange(H, dtype=float)
    xl, xr = np.polyval(pl, yy), np.polyval(pr, yy)
    X = (xl + 4)[:, None] + th[None, :] * (xr - xl - 8)[:, None]          # 4 px in from the cut edges (dark board)
    Y = np.repeat(yy[:, None], wv, 1)
    # the drawing's middle faces west: theta = 180 degrees is the middle of each row
    flat = map_coordinates(ink, [Y, X], order=1, mode="constant", cval=-1.0)
    missing = (X < 0) | (X > W - 1) | (flat < 0)
    flat[missing] = 0.0

    # The band edges: a helix of constant pitch, rising as theta grows (the drawing's lines rise to the right).
    sub = flat[:, ::8]                                   # every 8th column is plenty to find the lines
    ths = th[::8]
    best = None
    for p in np.arange(118.0, 146.0, 0.5):
        k = np.arange(-2, int(H / p) + 3)
        for c in np.arange(0.0, p, 1.0):
            ysamp = c + k[:, None] * p - (p * ths)[None, :]
            ok = (ysamp >= 0) & (ysamp <= H - 1)
            v = map_coordinates(sub, [ysamp[ok], np.broadcast_to(np.arange(len(ths)), ysamp.shape)[ok]], order=1).mean()
            if best is None or v > best[0]:
                best = (v, p, c)
    _, pitch, phase = best

    # The drawn band edges wander a little from that helix (it is a hand drawing). Follow each drawn line round
    # (best dark path, no jumps), then straighten the drawing so every line lies on the helix: the edges then meet
    # where the drawing's two ends join, and the ribbon below sits on the drawn line instead of beside it.
    flat, moved = _straighten(flat, th, pitch, phase)

    # A dark ribbon along every band edge, the whole way round (the real column has one: lettered bands).
    yg = yy[:, None] + pitch * th[None, :] - phase
    dist = np.abs(((yg + pitch / 2) % pitch) - pitch / 2)
    ribbon = np.clip((0.06 * pitch - dist) / 2.0 + 0.5, 0.0, 1.0)
    flat = np.maximum(flat, ribbon)

    # Ink to depth: paper stays at the surface, lines and dark shading are cut, the darkest to full depth.
    d = np.clip((flat - 0.18) / 0.42, 0.0, 1.0) ** 0.9
    if style == "landmarks":
        # Only the big, clear things, cut to full depth (Allen's first print: the whole drawing read as speckles).
        mx, my = size[0] / wv, size[1] / H
        cut = landmark_cut(flat, pitch, phase, mx, my)
        d = gaussian_filter(cut.astype(float), (0.06 / my, 0.06 / mx), mode=("nearest", "wrap"))
    # resample to the model grid (theta across, z up: the sketch's top row is the frieze's top)
    ti = (np.arange(n_theta) + 0.5) / n_theta * wv - 0.5
    zi = (1.0 - (np.arange(n_z) + 0.5) / n_z) * (H - 1)
    TI, ZI = np.meshgrid(ti, zi, indexing="ij")
    out = map_coordinates(d, [ZI, TI], order=1, mode="wrap")
    out = gaussian_filter(out, sigma=0.12 / px_mm, mode=("wrap", "nearest"))
    info = dict(pitch=float(pitch), phase=float(phase), turns=float(H / pitch), left=pl.tolist(), right=pr.tolist(),
                straightened_px=float(moved),
                missing=float(missing.mean()), width_top=float(np.polyval(pr, 0) - np.polyval(pl, 0)),
                width_bottom=float(np.polyval(pr, H - 1) - np.polyval(pl, H - 1)))
    info["_flat"] = flat                               # the unrolled, straightened mural with its ribbons (for the paper wrap)
    return depth * out, info


def _straighten(flat: np.ndarray, th: np.ndarray, p: float, c: float, reach: int = 26, step: int = 4):
    """Move each column up or down (smoothly) so the drawn band lines land on y = c + k*p - p*theta."""
    H, wv = flat.shape
    cols = np.arange(0, wv, step)
    sm = gaussian_filter(flat, sigma=(1.0, 10.0), mode=("nearest", "wrap"))      # long lines stand out
    offs = np.arange(-reach, reach + 1)
    ks = np.arange(-1, int(H / p) + 2)
    lines = []
    for k in ks:
        yk = c + k * p - p * th[cols]                                            # predicted line, per column
        Y = yk[:, None] + offs[None, :]
        ok = (Y >= 0) & (Y <= H - 1)
        score = map_coordinates(sm, [np.clip(Y, 0, H - 1), np.repeat(cols[:, None], len(offs), 1)], order=1)
        score[~ok] = -1.0
        # best path: dark, and it may only drift 1 px per step
        acc = score[0].copy(); back = np.zeros(score.shape, int)
        for i in range(1, len(cols)):
            prev = np.stack([np.roll(acc, 1), acc, np.roll(acc, -1)])
            prev[0, 0] = prev[2, -1] = -1e9
            j = prev.argmax(0)
            acc = prev.max(0) + score[i] - 0.004 * np.abs(offs)
            back[i] = j - 1
        path = np.zeros(len(cols), int); path[-1] = acc.argmax()
        for i in range(len(cols) - 1, 0, -1):
            path[i - 1] = path[i] + back[i, path[i]]
        strength = score[np.arange(len(cols)), path].mean()
        o = offs[path].astype(float)
        if strength < 0.25 or ok.mean() < 0.6:               # a line that is not really there: leave it alone
            o[:] = 0.0
        o = gaussian_filter(np.interp(np.arange(wv), cols, o), 6, mode="nearest")
        lines.append((k, o))
    out = np.empty_like(flat)
    yy = np.arange(H, dtype=float)
    for i in range(wv):
        dst = np.array([c + k * p - p * th[i] for k, _ in lines])
        src = dst + np.array([o[i] for _, o in lines])
        out[:, i] = np.interp(np.interp(yy, dst, src), yy, flat[:, i])
    moved = float(np.mean([np.abs(o).mean() for _, o in lines]))
    return out, moved


# The landmarks style: what of Pusterla's drawing stays big and clear at 1:176. Positions are in the unrolled,
# straightened drawing (1000 columns round from the east, 1656 rows from the top of the frieze). So far only the bottom
# 50 mm of the frieze (Allen's test piece, 2026-11-30): rows 1086-1656.
RINGS = [(497, 1249, 2.1), (445, 1288, 2.4), (552, 1286, 2.3), (502, 1405, 2.8)]
# dark figures cut as their own silhouettes (boxes in the unrolled drawing: col0, col1, row0, row1)
SHAPES = [(475, 525, 1268, 1322), (720, 875, 1455, 1560), (124, 172, 1157, 1210), (95, 120, 1198, 1222),
          (362, 405, 1148, 1192), (428, 458, 1160, 1196), (795, 965, 1190, 1255), (722, 800, 1235, 1290),
          (25, 90, 1435, 1505), (115, 160, 1450, 1505), (185, 255, 1440, 1500)]
# traced from the drawing: hulls filled, masts and sail edges as 0.7 mm lines
HULLS = [
    [(406, 1537), (421, 1539), (455, 1537), (495, 1536), (535, 1534), (567, 1530), (569, 1536), (563, 1548), (551, 1554),
     (515, 1556), (455, 1555), (425, 1552), (413, 1544)],                                         # Gray's ship
    [(749, 1383), (780, 1386), (820, 1388), (860, 1386), (880, 1384), (876, 1392), (860, 1398), (830, 1403), (800, 1404),
     (780, 1400), (764, 1390)],                                                                    # ship, Mt Hood band
    [(45, 1225), (110, 1220), (150, 1200), (180, 1185), (180, 1203), (155, 1220), (110, 1237), (60, 1232)],   # canoe
    [(355, 1188), (400, 1192), (460, 1194), (525, 1184), (525, 1194), (460, 1203), (400, 1202), (358, 1197)],
    [(800, 1255), (850, 1262), (900, 1262), (950, 1250), (975, 1230), (972, 1246), (940, 1270), (880, 1282), (830, 1280),
     (800, 1268)],                                                                                 # the Corps' boat
    [(562, 1557), (632, 1555), (630, 1566), (566, 1567)],
]
LINES = [
    [(436, 1496), (436, 1538)], [(479, 1488), (479, 1536)], [(525, 1494), (525, 1534)],
    [(424, 1503), (448, 1503)], [(420, 1518), (452, 1518)], [(465, 1497), (493, 1497)], [(462, 1514), (496, 1514)],
    [(525, 1499), (556, 1507)], [(525, 1527), (560, 1527)], [(406, 1536), (390, 1527)],
    [(820, 1336), (820, 1386)], [(852, 1340), (852, 1386)],
    [(798, 1352), (818, 1350), (819, 1370), (800, 1371), (798, 1352)],
    [(830, 1350), (852, 1348), (852, 1367), (831, 1369), (830, 1350)],
    [(786, 1374), (820, 1373), (820, 1386)], [(830, 1373), (862, 1372), (862, 1385)],
    [(352, 1545), (382, 1547)], [(365, 1538), (392, 1540)], [(598, 1535), (628, 1536)],
]
LINE_W = 0.7


def landmark_cut(flat: np.ndarray, pitch: float, phase: float, mx: float, my: float) -> np.ndarray:
    """Where to cut, for the landmarks style: medallion rings (clean discs inside), the dark figures' silhouettes in
    their boxes, the traced hulls and rigging, and the band ribbons."""
    from scipy.ndimage import binary_closing, binary_dilation, label
    H, W = flat.shape

    def disk(r_mm):
        rx, ry = max(1, int(round(r_mm / mx))), max(1, int(round(r_mm / my)))
        yy_, xx_ = np.mgrid[-ry:ry + 1, -rx:rx + 1]
        return (xx_ / rx) ** 2 + (yy_ / ry) ** 2 <= 1.0

    cut = np.zeros_like(flat, bool)
    rr, cc = np.mgrid[0:H, 0:W]
    plain = np.zeros_like(flat, bool)
    for c, r, rad in RINGS:
        d = np.hypot((cc - c) * mx, (rr - r) * my)
        cut |= (d > rad - 0.45) & (d < rad + 0.35)
        plain |= d <= rad - 0.45
    ink = gaussian_filter(flat, (0.08 / my, 0.08 / mx), mode=("nearest", "wrap"))
    for c0, c1, r0, r1 in SHAPES:
        box = binary_closing(ink[r0:r1, c0:c1] > 0.30, disk(0.15))
        lab, _ = label(box)
        area = np.bincount(lab.ravel()) * mx * my
        box = np.isin(lab, np.where(area >= 0.4)[0]) & (lab > 0)
        cut[r0:r1, c0:c1] |= binary_dilation(box, disk(0.12))
    k = 20.0                                         # drawn in millimetres, 20 px per mm, then onto the drawing's grid
    canvas = np.zeros((int(H * my * k), int(W * mx * k)), np.uint8)
    to = lambda pts: np.array([[c * mx * k, r * my * k] for c, r in pts], np.int32)
    for poly in HULLS:
        cv2.fillPoly(canvas, [to(poly)], 255, cv2.LINE_AA)
    for line in LINES:
        cv2.polylines(canvas, [to(line)], False, 255, int(LINE_W * k), cv2.LINE_AA)
    cut |= cv2.resize(canvas, (W, H), interpolation=cv2.INTER_AREA) > 110
    cut &= ~plain
    th = (np.arange(W)[None, :] + 0.5) / W
    yg = np.arange(H)[:, None] + pitch * th - phase
    cut |= np.abs(((yg + pitch / 2) % pitch) - pitch / 2) < 0.06 * pitch          # the band ribbons
    return cut


def write_test_section(info: dict, painted, length: float, out: Path, bed: float = 256.0) -> None:
    """A short piece of the shaft from just under the mural up `length` mm, standing, door side to the front."""
    import trimesh
    import turkey_scepter as TS
    from charm_maker.bambu3mf import write_bambu_3mf
    zall, radii, d = painted
    z0 = info["frieze"][0] - 1.0
    sel = (zall >= z0) & (zall <= info["frieze"][0] + length)
    seg = field_solid(zall[sel] - zall[sel][0], radii[:, sel]).rotate([0, 0, 90])
    assert seg.status() == m3d.Error.NoError
    write_bambu_3mf([("astoria-column-test", [("test", seg.translate([bed / 2, bed / 2, 0]), 1, WHITE)])],
                    out / "astoria-column-test.3mf", plate_name="astoria-column-test")
    up = lambda s: s.rotate([-90, 0, 0])
    TS.COLORS.update({"cream": ("#EEE6D2", False)})
    TS.to_glb({"test": (up(seg), "cream")}, out / "test-as-printed.glb")
    sc = trimesh.load(out / "test-as-printed.glb")
    pm = painted_mesh((zall[sel] - zall[sel][0], radii[:, sel], d[:, sel]))
    pm.apply_transform(trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0]))
    sc.add_geometry(pm, node_name="vc__mural", geom_name="vc__mural")
    sc.export(str(out / "test-painted.glb"))
    over = TS.unsupported(seg, step=0.2)
    grams, hours = TS.estimate(seg, layer=0.12, infill=0.15)
    b = seg.bounding_box()
    print(f"test section {b[3] - b[0]:.1f} x {b[4] - b[1]:.1f} x {b[5] - b[2]:.1f} mm, spots over air {len(over)}, "
          f"about {grams:.0f} g, {hours * 60:.0f} min (my guess)")
    (out / "PRINT_NOTES.md").write_text(f"""# Astoria Column: mural test piece

The bottom {length:.0f} mm of the shaft ({b[3] - b[0]:.0f} mm across), the mural in the simplified style: only the
medallions, ships, boats and the biggest figures, cut {info.get('depth', 1.0):.1f} mm deep, plus the band ribbons.
Picture: `test-picture.png` (as printed, then after the brown wash, from four sides).

- `astoria-column-test.3mf`: one piece, standing. Slot 1: white.
- 0.12 mm layers. **Quality > Wall generator: Arachne**. **Quality > Seam position: Back**. No supports, no brim.
- About {hours * 60:.0f} min (my guess; Bambu Studio shows the real time after **Slice plate**).
- Then the brown wash: paint on a band, wipe the surface right away with a damp paper towel.

What to look at, at arm's length: the Lewis, Clark and Jefferson trefoil and Robert Gray's ring (door side), Gray's
three-masted ship under them, the Corps' boat, a second ship and the two standing men (south side). The back has
fewer pictures in this test.
""")


# ---------------------------------------------------------------- solids from surfaces

def field_solid(z: np.ndarray, radii: np.ndarray) -> M:
    """A closed solid round the z axis: radii[i, j] at angle 2*pi*i/n and height z[j] (flat ends)."""
    n, nz = radii.shape
    th = 2 * np.pi * np.arange(n) / n
    x = radii * np.cos(th)[:, None]
    y = radii * np.sin(th)[:, None]
    zz = np.broadcast_to(z[None, :], radii.shape)
    v = np.stack([x.T.ravel(), y.T.ravel(), zz.T.ravel()], 1)          # index j*n + i
    v = np.vstack([v, [[0, 0, z[0]], [0, 0, z[-1]]]])
    B, T = len(v) - 2, len(v) - 1
    i = np.arange(n)
    tris = []
    for j in range(nz - 1):
        a, b = j * n + i, j * n + (i + 1) % n
        c, d = (j + 1) * n + (i + 1) % n, (j + 1) * n + i
        tris.append(np.stack([a, b, c], 1)); tris.append(np.stack([a, c, d], 1))
    tris.append(np.stack([np.full(n, B), (i + 1) % n, i], 1))
    top = (nz - 1) * n
    tris.append(np.stack([np.full(n, T), top + i, top + (i + 1) % n], 1))
    mesh = m3d.Mesh(vert_properties=v.astype(np.float32), tri_verts=np.vstack(tris).astype(np.uint32))
    s = M(mesh)
    assert s.status() == m3d.Error.NoError, s.status()
    return s


def revolve_profile(pts: list[tuple[float, float]], seg: int = 160) -> M:
    """Solid of revolution from (r, z) points listed bottom to top (closed down the axis)."""
    poly = [(0.0, pts[0][1])] + list(pts) + [(0.0, pts[-1][1])]
    return M.revolve(CS([poly], m3d.FillRule.NonZero), seg)


def box(x0, y0, z0, x1, y1, z1) -> M:
    return M.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def union(xs: list[M]) -> M:
    xs = [x for x in xs if x is not None and not x.is_empty()]
    return M.batch_boolean(xs, m3d.OpType.Add) if xs else M()


# ---------------------------------------------------------------- the column

def build(sketch: Path, height: float = 220.0, plinth: bool = True, depth: float = 0.55, plain: bool = False,
          style: str = "tone"):
    """Returns ({part: solid} in plate coordinates (door at the front, -y), mural info, painted shaft for pictures)."""
    f = FT
    pl_h = 4.5 if plinth else 0.0
    s = (height - pl_h) / total_ft()                 # mm per foot
    mm = lambda feet: feet * s
    z = pl_h
    parts: dict[str, list[M]] = {"base": [], "column": [], "deck": [], "dome": []}

    # Display plinth (ours) with the name on the front.
    hl = mm(f["base_low"][0]) / 2
    if plinth:
        ph = hl + 4.0
        parts["base"].append(M.batch_hull([box(-ph, -ph, 0, ph, ph, pl_h - 0.8), box(-ph + 0.8, -ph + 0.8, 0, ph - 0.8, ph - 0.8, pl_h)]))
        parts["base"] += plinth_text("ASTORIA COLUMN", ph, pl_h, front=True)
        parts["base"] += plinth_text("ASTORIA, OREGON 1926", ph, pl_h, front=False)

    # Square base in two steps; the door on the west face.
    h1 = mm(f["base_low"][1])
    low = box(-hl, -hl, z, hl, hl, z + h1)
    dw, dh = mm(f["door"][0]), mm(f["door"][1])
    dd = max(0.8, mm(0.3))
    low = low - box(-hl - 1, -dw / 2, z, -hl + dd, dw / 2, z + dh)                 # west = -x (compass: x east)
    lintel = box(-hl - 0.5, -dw / 2 - 0.6, z + dh, -hl + 0.01, dw / 2 + 0.6, z + dh + 0.6)
    parts["base"] += [low, M.batch_hull([lintel, box(-hl, -dw / 2 - 1.2, z + dh - 0.1, -hl + 0.01, dw / 2 + 1.2, z + dh + 1.2)])]
    z += h1
    hu = mm(f["base_up"][0]) / 2
    parts["base"].append(box(-hu, -hu, z - 0.01, hu, hu, z + mm(f["base_up"][1])))
    z += mm(f["base_up"][1])
    z_torus = z

    # Wreath ring (a torus wrapped in bound leaves), its underside no flatter than 45 degrees.
    th_ = mm(f["torus_h"]); rT = mm(f["torus_r"]); rb = mm(f["shaft_rb"])
    zs = np.linspace(0, th_, 60)
    prof = np.empty_like(zs)
    for k, t in enumerate(zs / th_):
        if t < 0.22:
            prof[k] = rT - mm(0.75) + (rT - (rT - mm(0.75))) * t / 0.22          # 45-degree-ish foot
        else:
            u = (t - 0.22) / 0.78
            prof[k] = rb + (rT - rb) * math.cos(u * math.pi / 2) ** 0.8
    n = int(2 * math.pi * rT / GRID * 0.7)
    TH = 2 * np.pi * np.arange(n) / n
    leaves = 0.22 * (0.5 + 0.5 * np.cos(72 * TH[:, None] + 9.0 * (zs[None, :] / th_) * 2 * np.pi))
    bulge = np.sin(np.clip(zs / th_, 0, 1) * np.pi)[None, :]
    prof[-1] -= 0.02
    torus = field_solid(np.concatenate([[z - 0.3], zs[1:] + z]), prof[None, :] + leaves * bulge)   # sunk into the base
    parts["column"].append(torus)
    z += th_

    # Shaft: plain foot, the frieze, a zigzag band, then the bead.
    z_shaft0 = z - mm(0.8)
    z_fr0 = z + mm(f["plain"])
    z_fr1 = z_fr0 + mm(f["frieze"])
    z_zz1 = z_fr1 + mm(f["zigzag"])
    z_bead1 = z_zz1 + mm(f["bead"])
    rt = mm(f["shaft_rt"])
    z_shaft_foot = z
    r_at = lambda zz: rb + (rt - rb) * (zz - z) / (z_bead1 - z)
    n = int(round(2 * math.pi * rb / GRID / 2)) * 2
    nz = int(round((z_fr1 - z_fr0) / GRID))
    cut, info = mural_depth(sketch, n, nz, depth, GRID, style, (math.pi * (rb + rt), z_fr1 - z_fr0))
    if plain:
        cut[:] = 0.0                                   # smooth shaft for the paper wrap (the printed picture goes on it)
    zf = z_fr0 + (np.arange(nz) + 0.5) * (z_fr1 - z_fr0) / nz
    nzz = max(6, int(round((z_zz1 - z_fr1) / GRID)))
    zz_ = np.linspace(z_fr1, z_zz1, nzz + 1)[1:]
    TH = 2 * np.pi * np.arange(n) / n
    teeth = 48
    phase = (TH[:, None] * teeth / (2 * np.pi)) % 1.0
    tz = (zz_[None, :] - z_fr1) / (z_zz1 - z_fr1)
    tri = (np.abs(phase - 0.5) * 2 > tz * 0.85 + 0.12) & (tz > 0.12) & (tz < 0.88)           # dark triangles pointing down
    zz_cut = np.where(tri, depth * 0.7, 0.0)
    zfoot = np.array([z_shaft0, z_fr0 - 0.05])
    ztop = np.array([z_zz1 + 0.05, z_bead1 + 0.5])
    zall = np.concatenate([zfoot, zf, zz_, ztop])
    cutall = np.concatenate([np.zeros((n, 2)), cut, zz_cut, np.zeros((n, 2))], 1)
    radii = r_at(zall)[None, :] - cutall
    shaft = field_solid(zall, radii)
    parts["column"].append(shaft)
    painted = (zall, radii, cutall / depth)

    # Bead (astragal) and the egg-and-dart capital.
    rb2 = r_at(z_bead1)
    bh = z_bead1 - z_zz1
    e = 0.013                       # keep the bead's edges off the shaft's own rings (they would make sliver triangles)
    parts["column"].append(revolve_profile([(rb2 - 0.3, z_zz1 + e), (rb2 + bh * 0.45, z_zz1 + bh * 0.45), (rb2 + bh * 0.5, z_zz1 + bh * 0.6),
                                            (rb2 - e, z_bead1 - e), (rb2 - 0.3, z_bead1 - e)], seg=157).rotate([0, 0, 0.37]))
    z = z_bead1
    eh = mm(f["echinus_h"]); re_ = mm(f["echinus_r"])
    zs = np.linspace(0, eh, 70)
    prof = rb2 + (re_ - rb2) * np.sin(zs / eh * math.pi / 2)
    n_e = int(2 * math.pi * re_ / GRID * 0.7)
    TH = 2 * np.pi * np.arange(n_e) / n_e
    eggs = 26
    u = (TH[:, None] * eggs / (2 * np.pi)) % 1.0
    w = (zs[None, :] / eh)
    egg = np.clip(1 - ((u - 0.5) / 0.36) ** 2 - ((w - 0.5) / 0.38) ** 2, 0, None) ** 0.5
    rim = np.clip(1 - np.abs(np.abs(u - 0.5) - 0.43) / 0.04, 0, 1) * (w > 0.15) * (w < 0.9)        # dart grooves
    prof[0] -= 0.02
    capital = field_solid(zs + z - 0.011, prof[None, :] + 0.45 * egg - 0.25 * rim)
    parts["column"].append(capital)
    z += eh

    # Deck slab: square and flat underneath, overhanging the capital as on the real column. The deck, lantern and
    # dome print as a second piece standing on that flat underside (no supports) and are glued on; a round peg on
    # top of the capital goes into a hole under the slab, so it sits centred and square.
    hs = mm(f["slab"][0]) / 2
    z_slab = z
    zt = z + mm(f["slab"][1])
    parts["column"].append(M.cylinder(PEG[1] + 0.5, PEG[0], PEG[0], 64).translate([0, 0, z - 0.5]))
    hole = M.cylinder(PEG[1] + 0.3, PEG[0] + PEG[2], PEG[0] + PEG[2], 64).translate([0, 0, z - 0.01])
    parts["deck"].append(box(-hs, -hs, z, hs, hs, zt) - hole)
    z = zt

    # Railing round the deck edge: posts every ~2 mm, a top rail and a bottom rail.
    rh = mm(f["rail_h"]); t = 0.85; ins = mm(0.25)
    a = hs - ins
    rail = []
    for side in range(4):
        L = 2 * a
        npost = max(2, int(round(L / 2.1)))
        for k in range(npost + 1):
            xk = -a + L * k / npost
            rail.append(box(xk - t / 2, a - t, z - 0.01, xk + t / 2, a, z + rh).rotate([0, 0, 90 * side]))
        rail.append(box(-a, a - t, z + rh - 0.9, a, a, z + rh).rotate([0, 0, 90 * side]))
        rail.append(box(-a, a - t, z - 0.01, a, a, z + 0.7).rotate([0, 0, 90 * side]))
    parts["deck"].append(union(rail))

    # Lantern with eight tall windows, a cornice, the ribbed dome and its finial.
    rl = mm(f["lantern_r"]); lh = mm(f["lantern_h"])
    lantern = M.cylinder(lh, rl, rl, 160).translate([0, 0, z - 0.01])
    win = []
    for k in range(8):
        win.append(box(rl - 0.5, -mm(0.6), z + mm(1.2), rl + 1, mm(0.6), z + mm(5.4)).rotate([0, 0, 22.5 + 45 * k]))
    band = M.cylinder(mm(0.9), rl + 0.25, rl + 0.25, 160).translate([0, 0, z + lh - mm(1.4)])
    parts["deck"].append(union([lantern - union(win), band]))
    z += lh
    rc, ch = mm(f["cornice"][0]), mm(f["cornice"][1])
    parts["deck"].append(revolve_profile([(rl - 0.5, z - 0.02), (rl, z - 0.02), (rc, z + (rc - rl)), (rc, z + ch), (rl - 0.5, z + ch)]))
    z += ch
    z_dome = z - 0.02                                 # the dome's color starts here
    rd, dh_ = mm(f["dome_r"]), mm(f["dome_h"])
    zs = np.linspace(0, dh_, 80)
    prof = np.maximum(rd * np.sqrt(np.clip(1 - (zs / dh_) ** 2, 0, 1)), 0.6)
    n_d = int(2 * math.pi * rd / GRID * 0.6)
    TH = 2 * np.pi * np.arange(n_d) / n_d
    ribs = 0.3 * np.clip(1 - np.abs(((TH[:, None] * 16 / (2 * np.pi)) % 1.0) - 0.5) / 0.08, 0, 1) * (zs[None, :] < dh_ * 0.9)
    parts["dome"].append(field_solid(zs + z - 0.02, prof[None, :] + ribs))
    z += dh_
    fh = mm(f["finial"])
    parts["dome"].append(M.sphere(mm(0.55), 48).translate([0, 0, z + mm(0.35)]))
    parts["dome"].append(M.cylinder(fh, 0.75, 0.4, 32).translate([0, 0, z + mm(0.3)]))      # thicker than real: prints

    # Two printed pieces, each cut into its color parts by height (so they never overlap), door turned to the
    # front (-y). Assembled here; write_outputs lays them out for printing.
    column = union([union(parts["base"]), union(parts["column"])])
    top = union([union(parts["deck"]), union(parts["dome"])])
    slab_ = lambda a0, a1: box(-500, -500, a0, 500, 500, a1)
    out = {"base": column ^ slab_(-1, z_torus), "column": column ^ slab_(z_torus, 1e4),
           "deck": top ^ slab_(-1, z_dome), "dome": top ^ slab_(z_dome, 1e4)}
    out = {k: v.rotate([0, 0, 90]) for k, v in out.items()}
    info.update(scale=s, height=top.bounding_box()[5], deck=zt, z_slab=z_slab, z_torus=z_torus, frieze=(z_fr0, z_fr1),
                shaft_r=(rb, rt), shaft_z=(z_shaft_foot, z_bead1))
    return out, info, painted


def plinth_text(text: str, ph: float, pl_h: float, front: bool) -> list[M]:
    from star_topper import text_outline
    cs = text_outline(text, 2.3)
    b = cs.bounds()
    w = b[2] - b[0]
    if w > 2 * ph - 8:
        cs = text_outline(text, 2.3 * (2 * ph - 8) / w)
        b = cs.bounds()
    cs = cs.translate([-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2])
    t = cs.extrude(0.55)                                   # x along the text, y up, z out of the face
    # west face (front after turning; compass x = west is -x): reading direction -y, up +z, out -x
    if front:
        m = np.array([[0, 0, -1, -ph + 0.02], [-1, 0, 0, 0], [0, 1, 0, (pl_h - 0.8) / 2]], float)
    else:
        m = np.array([[0, 0, 1, ph - 0.02], [1, 0, 0, 0], [0, 1, 0, (pl_h - 0.8) / 2]], float)
    return [t.transform(m)]


# ---------------------------------------------------------------- outputs

def wrapped_mesh(painted, info: dict, rot_deg: float = 90.0):
    """The shaft with the paper wrap on it (for the picture): the mural's own colors."""
    m = painted_mesh(painted, rot_deg)
    zall, radii, _ = painted
    n, nz = radii.shape
    flat = info["_flat"]
    H, wv = flat.shape
    zf0, zf1 = info["frieze"]
    Z = np.broadcast_to(zall[None, :], radii.shape)
    U = np.broadcast_to((np.arange(n) / n * wv)[:, None], radii.shape)
    row = (zf1 - Z) / (zf1 - zf0) * (H - 1)
    ink = map_coordinates(flat, [np.clip(row, 0, H - 1), U], order=1, mode="wrap")
    ink[(Z < zf0 - 0.4) | (Z > zf1)] = 0.0
    col = sepia(ink.T.ravel()) / 255.0
    col = np.round(255 * col ** 2.2).astype(np.uint8)                 # glTF vertex colors are linear
    m.visual.vertex_colors = np.hstack([col, np.full((len(col), 1), 255, np.uint8)])
    return m


def painted_mesh(painted, rot_deg: float = 90.0):
    """The shaft surface (not printed) colored like the real mural, for the picture: tan, dark brown where cut."""
    import trimesh
    zall, radii, dark = painted
    n, nz = radii.shape
    th = 2 * np.pi * np.arange(n) / n + math.radians(rot_deg)
    r = radii + 0.02
    v = np.stack([(r * np.cos(th)[:, None]).T.ravel(), (r * np.sin(th)[:, None]).T.ravel(),
                  np.broadcast_to(zall[None, :], radii.shape).T.ravel()], 1)
    i = np.arange(n)
    tris = []
    for j in range(nz - 1):
        a, b = j * n + i, j * n + (i + 1) % n
        c, d = (j + 1) * n + (i + 1) % n, (j + 1) * n + i
        tris.append(np.stack([a, b, c], 1)); tris.append(np.stack([a, c, d], 1))
    t = np.clip(dark.T.ravel(), 0, 1)[:, None]
    light, darkc = np.array([222, 190, 140]), np.array([92, 58, 36])
    col = (light * (1 - t) + darkc * t) / 255.0
    col = np.round(255 * col ** 2.2).astype(np.uint8)                 # glTF vertex colors are linear
    m = trimesh.Trimesh(v, np.vstack(tris), process=False)
    m.visual.vertex_colors = np.hstack([col, np.full((len(col), 1), 255, np.uint8)])
    return m


def main() -> None:
    ap = argparse.ArgumentParser(description="Astoria Column souvenir")
    ap.add_argument("sketch", type=Path, help="Pusterla's unrolled sketch of the frieze (astoriacolumn.org, artwork.jpg)")
    ap.add_argument("--height", type=float, default=220.0, help="total height in mm, plinth included")
    ap.add_argument("--no-plinth", action="store_true")
    ap.add_argument("--depth", type=float, default=None, help="how deep the mural is cut, mm (0.55; landmarks 1.0)")
    ap.add_argument("--style", choices=["tone", "landmarks"], default="tone",
                    help="tone: the whole drawing; landmarks: medallions, ships, boats and big figures only, bold")
    ap.add_argument("--test-section", type=float, default=0.0, metavar="MM",
                    help="only a short piece of the shaft, from the bottom of the mural up (a test print)")
    ap.add_argument("--plain-shaft", action="store_true", help="smooth shaft, no cut mural (for the paper wrap)")
    ap.add_argument("--colors", action="store_true", help="two plates in cream, tan and gray (default: one plate, one filament)")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "astoria-column")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.depth is None:
        args.depth = 1.0 if args.style == "landmarks" else 0.55
    parts, info, painted = build(args.sketch, args.height, not args.no_plinth, args.depth, args.plain_shaft, args.style)
    info["depth"] = args.depth
    if args.test_section:
        write_test_section(info, painted, args.test_section, args.out)
        return
    for k, p in parts.items():
        assert p.status() == m3d.Error.NoError and not p.is_empty(), k
    print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in info.items() if k not in ("left", "right", "_flat")})
    write_outputs(parts, painted, info, args.out, args.colors)


WHITE = (245, 244, 240)
COLORS = {"base": ("cream", (238, 230, 210), 1), "column": ("tan", (205, 168, 118), 2),
          "deck": ("cream", (238, 230, 210), 1), "dome": ("gray", (150, 160, 165), 3)}


def write_outputs(parts: dict[str, M], painted, info: dict, out: Path, colors: bool = False, bed: float = 256.0) -> None:
    import trimesh
    import turkey_scepter as TS
    from charm_maker.bambu3mf import write_bambu_3mf
    pieces = {"astoria-column-1-column": {k: parts[k] for k in ("base", "column")},
              "astoria-column-2-top": {k: parts[k].translate([0, 0, -info["z_slab"]]) for k in ("deck", "dome")}}
    placed: dict[str, dict[str, M]] = {}
    for f in out.glob("astoria-column*.3mf"):
        f.unlink()                                   # no stale plate files from the other mode
    if colors:
        # Two plates, so each changes color only once, by height: the column standing (cream base, tan column), and
        # the deck piece standing on the slab's flat underside (cream deck and lantern, gray dome).
        for n, p in pieces.items():
            b = union(list(p.values())).bounding_box()
            placed[n] = {k: v.translate([bed / 2 - (b[0] + b[3]) / 2, bed / 2 - (b[1] + b[4]) / 2, 0]) for k, v in p.items()}
            write_bambu_3mf([(n, [(k, v, COLORS[k][2], COLORS[k][1]) for k, v in placed[n].items()])],
                            out / f"{n}.3mf", plate_name=n)
        column_file = out / "astoria-column-1-column.3mf"
    else:
        # One filament (Allen, 2026-11-29: white for both): both pieces on one plate, side by side, room for the brim.
        boxes = {n: union(list(p.values())).bounding_box() for n, p in pieces.items()}
        gap = 18.0
        widths = {n: b[3] - b[0] for n, b in boxes.items()}
        x = bed / 2 - (sum(widths.values()) + gap) / 2
        for n, p in pieces.items():
            b = boxes[n]
            placed[n] = {k: v.translate([x - b[0], bed / 2 - (b[1] + b[4]) / 2, 0]) for k, v in p.items()}
            x += widths[n] + gap
        write_bambu_3mf([(n, [(k, v, 1, WHITE) for k, v in p.items()]) for n, p in placed.items()],
                        out / "astoria-column.3mf", plate_name="astoria-column")
        column_file = out / "astoria-column.3mf"
    # The column is 190 mm tall on a 47 mm foot (Allen: "concern it falling over"): a brim set on that object.
    object_settings(column_file, "astoria-column-1-column", BRIM)

    # Pictures, assembled: as printed (one color, the mural only in the cuts) and after a brown wash.
    up = lambda s: s.rotate([-90, 0, 0])
    TS.COLORS.update({"cream": ("#EEE6D2", False), "tan": ("#CDA876", False), "gray": ("#8E9AA0", True)})
    TS.to_glb({k: (up(v), COLORS[k][0]) for k, v in parts.items()}, out / "mockup-as-printed.glb")
    sc = trimesh.load(out / "mockup-as-printed.glb")
    pm = painted_mesh(painted)
    pm.apply_transform(trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0]))
    sc.add_geometry(pm, node_name="vc__mural", geom_name="vc__mural")
    sc.export(str(out / "mockup-painted.glb"))
    sc = trimesh.load(out / "mockup-as-printed.glb")
    wm = wrapped_mesh(painted, info)
    wm.apply_transform(trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0]))
    sc.add_geometry(wm, node_name="vc__wrap", geom_name="vc__wrap")
    sc.export(str(out / "mockup-wrapped.glb"))
    write_wrap(info, out)

    # Checks: closed parts, nothing over air, sizes, rough time.
    bad_edges, total_g, total_h, sizes, times = {}, 0.0, 0.0, {}, {}
    for n, p in placed.items():
        for k, v in p.items():
            m = v.to_mesh()
            t = trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), process=False)
            _, c = np.unique(np.sort(t.edges, axis=1), axis=0, return_counts=True)
            bad_edges[k] = int((c != 2).sum())
        whole = union(list(p.values()))
        over = TS.unsupported(whole, step=0.2)
        grams, hours = TS.estimate(whole, layer=0.12, infill=0.15)
        total_g += grams; total_h += hours
        wb = whole.bounding_box()
        sizes[n] = f"{wb[3] - wb[0]:.0f} x {wb[4] - wb[1]:.0f} mm, {wb[5] - wb[2]:.0f} mm tall"
        times[n] = hours
        print(f"{n}: {wb[3] - wb[0]:.1f} x {wb[4] - wb[1]:.1f} x {wb[5] - wb[2]:.1f} mm at x {wb[0]:.0f}..{wb[3]:.0f}; "
              f"spots over air {len(over)} {over[:6]}; about {grams:.0f} g, {hours:.1f} h at 0.12 mm (my guess)")
    print(f"odd edges {bad_edges}; together about {total_g:.0f} g, {total_h:.1f} h")
    write_notes(out, info, sizes, times, colors)
    print("wrote", out)


BRIM = {"brim_type": "outer_only", "brim_width": "8"}


def object_settings(path: Path, obj_name: str, settings: dict[str, str]) -> None:
    """Per-object print settings stored in the 3MF (Bambu Studio keeps object overrides as metadata on the object)."""
    import zipfile
    files = {}
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            files[n] = z.read(n)
    cfg = files["Metadata/model_settings.config"].decode()
    extra = "".join(f'<metadata key="{k}" value="{v}"/>' for k, v in settings.items())
    i = cfg.index(f'<metadata key="name" value="{obj_name}"/>')
    i = cfg.index("<part ", i)
    files["Metadata/model_settings.config"] = (cfg[:i] + extra + cfg[i:]).encode()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for n, data in files.items():
            z.writestr(n, data)


SEPIA_LIGHT, SEPIA_DARK = np.array([233, 214, 176]), np.array([66, 40, 22])


def sepia(ink: np.ndarray) -> np.ndarray:
    """The mural's colors on the column: tan plaster, brown drawing (ink 0..1 -> RGB)."""
    t = np.clip((ink - 0.08) / 0.75, 0.0, 1.0) ** 0.9
    return SEPIA_LIGHT * (1 - t[..., None]) + SEPIA_DARK * t[..., None]


def write_wrap(info: dict, out: Path, dpi: int = 300, paper: float = 0.1) -> Path:
    """The mural printed on paper, cut to the shaft's exact development (a cone: a very slightly curved strip), to glue
    round the column (Allen, 2026-11-30: the cut mural "doesn't show up well": people are 5-8 mm tall, too small to cut).
    Letter page, two copies, a 50 mm line to check the print scale."""
    from PIL import Image, ImageDraw, ImageFont
    flat = info["_flat"]
    H, wv = flat.shape
    (rb, rt), (zs0, zs1), (zf0, zf1) = info["shaft_r"], info["shaft_z"], info["frieze"]
    r_at = lambda z: rb + (rt - rb) * (z - zs0) / (zs1 - zs0) + paper / 2
    z0, z1 = zf0 - 0.4, zf1                              # from the wreath ring to the zigzag band
    r0, r1 = r_at(z0), r_at(z1)
    h = z1 - z0
    sl = math.hypot(h, r0 - r1)
    L0 = r0 * sl / (r0 - r1)                             # apex to the bottom edge
    L1 = L0 - sl
    phi = 2 * math.pi * r0 / L0
    tab = 6.0 / ((L0 + L1) / 2)                          # a 6 mm glue tab past the right end
    px = dpi / 25.4
    xs = np.array([L0 * math.sin(-phi / 2), L0 * math.sin(phi / 2 + tab), L1 * math.sin(-phi / 2), L1 * math.sin(phi / 2 + tab)])
    ys = np.array([L1 * math.cos(phi / 2 + tab), L0])
    w_mm, h_mm = xs.max() - xs.min() + 2, ys.max() - ys.min() + 2
    Wp, Hp = int(w_mm * px), int(h_mm * px)
    X, Y = np.meshgrid(xs.min() - 1 + (np.arange(Wp) + 0.5) / px, ys.min() - 1 + (np.arange(Hp) + 0.5) / px)
    rho, alpha = np.hypot(X, Y), np.arctan2(X, Y)
    u = alpha / phi + 0.5
    z = z0 + (L0 - rho) / sl * h
    inside = (rho >= L1) & (rho <= L0) & (u >= 0) & (u <= 1 + tab / phi)
    row = (zf1 - z) / (zf1 - zf0) * (H - 1)
    col = np.clip(u, 0, 1) * wv - 0.5
    ink = map_coordinates(flat, [np.clip(row, 0, H - 1), col], order=1, mode="wrap")
    ink[(z < zf0) | (u > 1)] = 0.0
    rgb = np.where(inside[..., None], sepia(ink), 255).astype(np.uint8)
    strip = Image.fromarray(rgb)
    d = ImageDraw.Draw(strip)
    # cut line (gray) round the strip, the tab marked, and ticks at the middle (it faces the door)
    edge = inside & ~(np.roll(inside, 1, 0) & np.roll(inside, -1, 0) & np.roll(inside, 1, 1) & np.roll(inside, -1, 1))
    arr = np.asarray(strip).copy(); arr[edge] = (120, 120, 120); strip = Image.fromarray(arr); d = ImageDraw.Draw(strip)
    try:
        f_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", int(2.2 * px))
        f_text = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", int(3.4 * px))
        f_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(5.0 * px))
    except OSError:
        f_small = f_text = f_title = ImageFont.load_default()
    xt = (L0 + L1) / 2 * math.sin(phi / 2 + tab / 2) - (xs.min() - 1)
    yt = (L0 + L1) / 2 * math.cos(phi / 2) - (ys.min() - 1)
    tab_img = Image.new("RGBA", (int(40 * px), int(3 * px)), (0, 0, 0, 0))
    ImageDraw.Draw(tab_img).text((0, 0), "GLUE UNDER", fill=(150, 150, 150), font=f_small)
    tab_img = tab_img.rotate(90, expand=True)
    strip.paste(tab_img, (int(xt * px - tab_img.width / 2), int(yt * px - tab_img.height / 2)), tab_img)
    for yy_ in (L0, L1):
        x = -(xs.min() - 1) * px; y = (yy_ - (ys.min() - 1)) * px
        d.line([(x, y - (2.5 * px if yy_ == L1 else -0.0)), (x, y + (2.5 * px if yy_ == L0 else 0.0))], fill=(200, 30, 30), width=3)

    # The page: Letter, two strips (one spare), the scale line and the steps.
    page = Image.new("RGB", (int(8.5 * dpi), int(11 * dpi)), "white")
    pd = ImageDraw.Draw(page)
    m = int(14 * px)
    pd.text((m, m), "Astoria Column: mural wrap", fill=(40, 30, 20), font=f_title)
    steps = [
        "1. Print at Actual size (100%), not Fit to page. The line below must measure 50 mm.",
        "2. Cut out one strip along the gray line (the other is a spare).",
        "3. Glue stick all over the back. Red marks: the middle, it faces the door. Bottom edge on the wreath ring.",
        "4. Wrap round to the back. The right end's tab goes under; the left end laps over it.",
        "5. Optional: a thin coat of Mod Podge or clear matte spray on top, once dry.",
    ]
    y = m + int(9 * px)
    for st in steps:
        pd.text((m, y), st, fill=(40, 30, 20), font=f_text); y += int(5.2 * px)
    y += int(2 * px)
    pd.line([(m, y), (m + int(50 * px), y)], fill=(0, 0, 0), width=4)
    for x in (m, m + int(50 * px)):
        pd.line([(x, y - int(2 * px)), (x, y + int(2 * px))], fill=(0, 0, 0), width=4)
    pd.text((m + int(52 * px), y - int(2 * px)), "50 mm", fill=(0, 0, 0), font=f_text)
    top = y + int(8 * px)
    gap = int(12 * px)
    x0 = (page.width - 2 * strip.width - gap) // 2
    for k in range(2):
        page.paste(strip, (x0 + k * (strip.width + gap), top))
    path = out / "astoria-column-mural-wrap.pdf"
    page.save(path, resolution=dpi)
    page.resize((page.width // 3, page.height // 3)).save(out / "astoria-column-mural-wrap.png")
    info["wrap"] = dict(width_bottom=2 * math.pi * r0, width_top=2 * math.pi * r1, height=h, arc_deg=math.degrees(phi))
    return path


def _hm(h: float) -> str:
    m = int(round(h * 60 / 5) * 5)
    return f"{m // 60} h {m % 60} min" if m >= 60 else f"{m} min"


def write_notes(out: Path, info: dict, sizes: dict, times: dict, colors: bool = False) -> None:
    c, t = "astoria-column-1-column", "astoria-column-2-top"
    if colors:
        plates = f"""## Plate 1: `{c}.3mf` (the column, {sizes[c]})

- Slot 1: cream or white (the square base). Slot 2: tan or beige (wreath ring, shaft with the mural, capital).
  One color change, about {info['z_torus']:.0f} mm up. For one color, set both parts to the same filament.
- About {_hm(times[c])} (my guess; Bambu Studio shows the real time after **Slice plate**).

## Plate 2: `{t}.3mf` (the deck, lantern and dome, {sizes[t]})

- Prints standing on the deck's flat underside. Slot 1: cream (deck, railing, lantern). Slot 3: gray or silver
  (the dome). One color change.
- About {_hm(times[t])} (my guess).
"""
    else:
        plates = f"""## One plate: `astoria-column.3mf`

- Both pieces, one filament (slot 1, white): on the left the column ({sizes[c]}), on the right the deck, lantern
  and dome ({sizes[t]}), standing on the deck's flat underside.
- About {_hm(times[c] + times[t])} (my guess; Bambu Studio shows the real time after **Slice plate**).
"""
    (out / "PRINT_NOTES.md").write_text(f"""# Astoria Column: print notes

A {info['height']:.0f} mm souvenir of the Astoria Column (1:{304.8 / info['scale']:.0f}), the mural cut into the shaft from
Attilio Pusterla's own drawing of the whole frieze. Picture: `astoria-column-picture.png`.

{plates}
## Settings

- 0.12 mm layers (the mural is fine detail). **Quality > Wall generator: Arachne**.
- **Quality > Seam position: Back**: the seam line then runs down the east side, at the back, where the two ends of
  the drawing meet. The door faces the front of the plate.
- No supports, 15% infill.
- Brim on the column (it is 190 mm tall on a 47 mm foot): the file already asks for **Outer brim only**, 8 mm wide.
  Check it after **Slice plate**: the preview shows a flat ring round the foot. If there is none, click the column in
  the object list on the left, then on the right **Others** tab: **Brim type** = **Outer brim only**, **Brim width**
  = 8 mm. Peel the brim off after printing. Wipe the plate with dish soap and warm water first, and keep the
  printer's door and lid closed (no drafts). The top piece needs no brim.

## Putting it together

Glue the top piece on: the round peg on top of the column goes into the hole under the deck. Turn the deck so its
sides line up with the sides of the base, and hold it a minute (super glue, a few drops on top of the capital).

## Making the mural show (like the real one)

The real mural is sgraffito: a light coat scratched through to a dark coat. Here the dark parts are cut 0.55 mm into
the shaft. Brush brown acrylic paint, thinned with about the same amount of water, over a section of the shaft, then
right away wipe the surface with a damp paper towel: the paint stays in the cuts and the picture comes out (the
second view in `astoria-column-picture.png`). Kids can do this. Optional: railing black, lantern pale yellow, dome gray-green, wreath brown.

## The mural on paper (sharper than the cuts)

At this size a person in the mural is 5-8 mm tall: the printer cannot cut their outlines, so after a wash the cut
mural reads as speckles (Allen's first print, 2026-11-30). `astoria-column-mural-wrap.pdf` is Pusterla's drawing in the
column's brown tones, cut to the shaft's exact shape (a strip slightly wider at the bottom). Print it at **Actual size**
on plain paper (check the 50 mm line), cut one strip out, glue stick on the back, middle (red marks) toward the door,
bottom edge on the wreath ring, tab under, left end over it. It goes over the cut column as is; for a smooth shaft
under the paper, build with `--plain-shaft`. Picture: `astoria-column-wrapped-picture.png`.

## What is and is not exact

- The mural is Pusterla's 1926 drawing of the whole frieze (Friends of the Astoria Column, "Artwork of the Column"),
  wrapped the way the column is painted: the Lewis, Clark and Jefferson medallion is over the door (west), Robert
  Gray's medallion and ship under it, Fort Clatsop above. The finished mural follows the drawing closely, but the
  lettering on the band ribbons and the smallest faces are too small to print at this size (a person is about 10 mm
  tall).
- A thin strip on the east side of the lower half (about 2% of the mural) is not in the photo of the drawing; it is
  left plain there.
- Sizes are from photos and published numbers (125 ft tall, deck about 110 ft up): close, not measured.
- The small display plinth with ASTORIA COLUMN on the front and ASTORIA, OREGON 1926 on the back is ours.
""")


if __name__ == "__main__":
    main()
