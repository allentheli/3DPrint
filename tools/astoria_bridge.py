"""The Astoria-Megler Bridge as seen from the Holiday Inn in Astoria (Allen, 2026-11-30: "printing a section of the
iconic bridge from the view of the hotel ... may need more section before or after"). Mock-up first.

The part everyone remembers: the three-span continuous truss over the shipping channel (188 + 376 + 188 m, about
60 m clear over the water), its top chord peaking over the two steel towers and running level across the middle of the
main span; the towers on concrete piers with timber fenders; before it, the Astoria approach curving in from the shore;
after it, two smaller through-truss spans and a girder span stepping down toward Washington. The river base has rows
of the old cannery pilings in front, as in Allen's photo. Our own design from photos and the published sizes (no model
of this bridge was found online).

Sizes in metres, then scaled (1:3000 by default). Members are drawn at least 0.8 mm thick so they print (about 2.4 m
real: thicker than the real ones).

    python tools/astoria_bridge.py [--section tower|whole] [--scale 2000] [--out output/astoria-bridge]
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
import turkey_scepter as TS                      # noqa: E402  (GLB writer, colors)

M = m3d.Manifold

TS.COLORS.update({
    "bridge": ("#7FA47B", False),        # the bridge's pale green (a little deeper so it shows in pictures)
    "concrete": ("#C8C5BD", False),
    "timber": ("#4A3A2C", False),
    "water": ("#5E7F8E", False),
    "piling": ("#33291F", False),
    "hills": ("#3F5A45", False),
    "hills2": ("#6F8B73", False),
    "text": ("#EEE6D2", False),
})

# The three-span unit (metres): x along the bridge (Astoria to the left), y across (the hotel side is -y), z up.
ANCHOR, MAIN = 188.0, 376.0
X_END = ANCHOR + MAIN / 2                       # 376: the anchor piers
PANEL = 23.5                                    # 8 panels per anchor span, 16 in the main span
HALF_W = 6.0                                    # side trusses at y = +-6 (two lanes)
CLEAR = 60.0                                    # deck over the water at mid-channel
K_CROWN = 2.5 / 188.0 ** 2                      # the deck's crest: 2.5 m lower at the towers, 10 m at the anchors
GRADE = 2 * K_CROWN * X_END                     # about 5.3 % beyond


def deck_z(x: float) -> float:
    """Height of the bottom chord (the road) above the water."""
    ax = abs(x)
    if ax <= X_END:
        return CLEAR - K_CROWN * x * x
    return CLEAR - K_CROWN * X_END ** 2 - GRADE * (ax - X_END)


def depth(x: float) -> float:
    """Truss depth: 12 m at the anchor ends, 46 m at the towers (the peaks), 14 m across the middle of the main span."""
    ax = abs(x)
    if ax <= 94.0:
        return 14.0
    if ax <= ANCHOR:
        return 14.0 + (46.0 - 14.0) * (ax - 94.0) / (ANCHOR - 94.0)
    return 46.0 + (12.0 - 46.0) * (ax - ANCHOR) / (X_END - ANCHOR)


# ---------------------------------------------------------------- building blocks

def bar(p, q, w: float, h: float | None = None) -> M:
    """A straight member from p to q, w wide (and h tall), square ends."""
    h = w if h is None else h
    p, q = np.asarray(p, float), np.asarray(q, float)
    d = q - p
    L = float(np.linalg.norm(d))
    if L < 1e-6:
        return M()
    u = d / L
    a = np.array([0.0, 0.0, 1.0]) if abs(u[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    v = np.cross(u, a); v /= np.linalg.norm(v)
    n = np.cross(u, v)
    pts = []
    for e in (p, q):
        for sv in (-0.5, 0.5):
            for sn in (-0.5, 0.5):
                pts.append(e + sv * w * v + sn * h * n)
    return M.hull_points(np.array(pts))


def box(x0, y0, z0, x1, y1, z1) -> M:
    return M.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def rounded_pier(cx: float, cy: float, length: float, width: float, z0: float, z1: float) -> M:
    """A concrete pier: a box with half-round ends (along x)."""
    r = width / 2
    core = box(cx - length / 2 + r, cy - r, z0, cx + length / 2 - r, cy + r, z1)
    ends = [M.cylinder(z1 - z0, r, r, 48).translate([cx + s * (length / 2 - r), cy, z0]) for s in (-1, 1)]
    return core + ends[0] + ends[1]


def union(xs: list[M]) -> M:
    xs = [x for x in xs if x is not None and not x.is_empty()]
    return M.batch_boolean(xs, m3d.OpType.Add) if xs else M()


# ---------------------------------------------------------------- the bridge

def truss(xs: list[float], zb, dep, chord: float, web: float, deep_strut: float = 26.0) -> list[M]:
    """Two side trusses (Warren with verticals) along panel points xs, bottom chord zb(x), depth dep(x), plus the top
    lateral bracing and the floor between them."""
    out = []
    for y in (-HALF_W, HALF_W):
        B = [(x, y, zb(x)) for x in xs]
        T = [(x, y, zb(x) + dep(x)) for x in xs]
        for i in range(len(xs) - 1):
            out.append(bar(B[i], B[i + 1], chord))
            out.append(bar(T[i], T[i + 1], chord))
            if i % 2 == 0:
                out.append(bar(B[i], T[i + 1], web))
            else:
                out.append(bar(T[i], B[i + 1], web))
            if min(dep(xs[i]), dep(xs[i + 1])) > deep_strut:           # deep panels near the towers: a mid strut
                m0 = (xs[i], y, zb(xs[i]) + dep(xs[i]) / 2)
                m1 = (xs[i + 1], y, zb(xs[i + 1]) + dep(xs[i + 1]) / 2)
                out.append(bar(m0, m1, web))
        for i in range(len(xs)):
            out.append(bar(B[i], T[i], web))
    for i, x in enumerate(xs):                                          # top struts and plan bracing
        zt = zb(x) + dep(x)
        out.append(bar((x, -HALF_W, zt), (x, HALF_W, zt), web))
        if i + 1 < len(xs):
            x1 = xs[i + 1]
            zt1 = zb(x1) + dep(x1)
            out.append(bar((x, -HALF_W, zt), (x1, HALF_W, zt1), web * 0.8))
        out.append(bar((x, -HALF_W, zb(x) - 1.2), (x, HALF_W, zb(x) - 1.2), web))   # floor beam
    for i in range(len(xs) - 1):                                        # the road deck
        x0, x1 = xs[i], xs[i + 1]
        out.append(M.hull_points(np.array([[x, s * (HALF_W - 0.5), zb(x) + dz] for x in (x0, x1)
                                           for s in (-1, 1) for dz in (-0.6, 0.6)])))
    return out


def tower(x: float, z0: float, z1: float, leg: float, web: float) -> list[M]:
    """A steel tower: four battered legs with struts and crossed bracing on every face."""
    top = [(x + sx * 6.0, sy * 7.0, z1) for sx in (-1, 1) for sy in (-1, 1)]
    bot = [(x + sx * 13.0, sy * 12.0, z0) for sx in (-1, 1) for sy in (-1, 1)]
    out = [bar(b, t, leg) for b, t in zip(bot, top)]
    levels = [0.0, 0.25, 0.5, 0.75, 1.0]
    pt = lambda k, f: tuple(np.array(bot[k]) + f * (np.array(top[k]) - np.array(bot[k])))
    faces = [(0, 1), (2, 3), (0, 2), (1, 3)]
    for f0, f1 in zip(levels[:-1], levels[1:]):
        for a, b in faces:
            out.append(bar(pt(a, f1), pt(b, f1), web))                 # strut
            out.append(bar(pt(a, f0), pt(b, f1), web * 0.8))           # crossed bracing
            out.append(bar(pt(b, f0), pt(a, f1), web * 0.8))
    return out


SECTIONS = {
    "whole": None,
    # Allen, 2026-11-30: the whole thing was "too big/long". One tower, the way his photo frames it: from the Astoria
    # anchor pier (with a stub of the curving approach) over the tower to the middle of the main span.
    "tower": (-X_END - 38.0, 1.6),
}


def build(scale: float = 3000.0, seed: int = 7, section: str = "whole", extras: bool = False) -> dict[str, M]:
    s = 1000.0 / scale                                                  # mm per metre
    chord, web = 1.0 / s, 0.8 / s                                       # 1.0 / 0.8 mm printed (thicker than real)
    parts: dict[str, list[M]] = {k: [] for k in ("bridge", "concrete", "timber", "water", "piling")}

    # The three-span continuous truss.
    xs = [-X_END + PANEL * i for i in range(33)]
    parts["bridge"] += truss(xs, deck_z, depth, chord, web)

    # Towers on concrete piers with timber fenders (the long low wooden walls in the photo).
    for xt in (-ANCHOR, ANCHOR):
        zb = deck_z(xt) - 1.2
        parts["bridge"] += tower(xt, 8.0, zb, chord, web)
        parts["concrete"].append(rounded_pier(xt, 0, 46, 26, -3, 8))
        for sx in (-1, 1):
            parts["timber"].append(box(xt + sx * 23 - (30 if sx < 0 else 0), -8, -3, xt + sx * 23 + (30 if sx > 0 else 0), 8, 5))
    # Anchor piers.
    for xa in (-X_END, X_END):
        parts["concrete"].append(box(xa - 4, -9, -3, xa + 4, 9, deck_z(xa) - 1.8))

    # Astoria side: the approach on concrete bents, curving in toward the shore (the hotel side) and down.
    R, sweep = 180.0, math.radians(32)
    cxy = np.array([-X_END, -R])
    pts = []
    for t in np.linspace(0, 1, 13):
        a = math.pi / 2 + t * sweep
        p = cxy + R * np.array([math.cos(a), math.sin(a)])
        pts.append((p, X_END + R * t * sweep))
    for (p0, s0), (p1, s1) in zip(pts[:-1], pts[1:]):
        z0, z1 = deck_z(-s0), deck_z(-s1)
        d = (p1 - p0) / np.linalg.norm(p1 - p0)
        n = np.array([-d[1], d[0]])
        corners = [np.r_[p + sy * (HALF_W + 0.5) * n, z + dz] for p, z in ((p0, z0), (p1, z1))
                   for sy in (-1, 1) for dz in (-3.0, 0.6)]
        parts["bridge"].append(M.hull_points(np.array(corners)))
    for p, sarc in pts[2::3]:
        z = deck_z(-sarc) - 3.0
        for sy in (-1, 1):
            parts["concrete"].append(box(p[0] - 1.8, p[1] + sy * 4.5 - 1.8, -3, p[0] + 1.8, p[1] + sy * 4.5 + 1.8, z))
        parts["concrete"].append(box(p[0] - 2.2, p[1] - 7.5, z - 2.0, p[0] + 2.2, p[1] + 7.5, z + 0.2))

    # Washington side: two through-truss spans and a girder span stepping down, on concrete piers.
    for k in range(2):
        a = X_END + 110.0 * k
        sx = [a + 22.0 * i for i in range(6)]
        parts["bridge"] += truss(sx, deck_z, lambda x: 12.0, chord, web, deep_strut=99)
        parts["concrete"].append(box(a + 110 - 3, -8, -3, a + 110 + 3, 8, deck_z(a + 110) - 1.8))
    g0, g1 = X_END + 220.0, X_END + 300.0
    parts["bridge"].append(M.hull_points(np.array([[x, sy * (HALF_W + 0.5), deck_z(x) + dz] for x in (g0, g1)
                                                   for sy in (-1, 1) for dz in (-3.0, 0.6)])))
    parts["concrete"].append(box(g1 - 3, -8, -3, g1 + 3, 8, deck_z(g1) - 3.0))

    # The river, and rows of old cannery pilings on the hotel side (a little bigger than real, to print).
    x_lo, x_hi = -X_END - 105.0, g1 + 25.0
    y_lo, y_hi = -95.0, 60.0
    rng_x = SECTIONS[section]
    if rng_x:
        cut = box(rng_x[0], -500, -100, rng_x[1], 500, 500)
        for k in ("bridge", "concrete", "timber"):
            parts[k] = [union(parts[k]) ^ cut]
        x_lo, x_hi, y_lo, y_hi = rng_x[0] - 12.0, rng_x[1] + 22.0, -80.0, 40.0
    parts["water"].append(box(x_lo, y_lo, -3 - 9.0 / s, x_hi, y_hi, -3))
    rng = np.random.default_rng(seed)
    pr = max(0.45 / s, 1.2)
    for row_y, x0, x1, gap in ((-62, -470, 150, 16), (-75, -470, 60, 20), (-86, -430, -60, 26), (-50, 230, 420, 22)):
        for x in np.arange(x0, x1, gap):
            if rng.random() < 0.18:
                continue
            xx = x + rng.uniform(-4, 4)
            yy = row_y + rng.uniform(-3, 3)
            h = rng.uniform(1.2, 2.2) / s
            if not (x_lo + 4 < xx < x_hi - 4 and y_lo + 4 < yy < y_hi - 4):
                continue
            parts["piling"].append(M.cylinder(h + 3, pr, pr * 0.9, 12).translate([xx, yy, -3]))

    out = {k: union(v).scale([s, s, s]) for k, v in parts.items() if v}
    zmin = out["water"].bounding_box()[2]
    out = {k: v.translate([0, 0, -zmin]) for k, v in out.items()}
    if extras:
        out.update(extras_for(out["water"].bounding_box()))
    return out


# The Washington hills across the river, as a two-ridge backdrop (heights in mm over the water, along the base from
# the Astoria end): far shore low and flat at the river mouth, then wooded hills rising toward Washington, as in
# Allen's photo. Kept below the road so the bridge stands out against the sky.
HILLS_FRONT = [(0.0, 1.6), (0.30, 2.2), (0.42, 3.0), (0.52, 7.5), (0.62, 11.0), (0.70, 12.5), (0.78, 9.5), (0.86, 12.0),
               (0.94, 15.0), (1.0, 13.5)]
HILLS_BACK = [(0.0, 2.8), (0.36, 3.6), (0.48, 8.0), (0.58, 14.0), (0.66, 16.5), (0.74, 14.0), (0.82, 15.5), (0.90, 19.0),
              (1.0, 17.5)]
NAME = "ASTORIA-MEGLER BRIDGE  ·  2026"


def extras_for(base_box) -> dict[str, M]:
    """The name raised on the front edge of the base, and the hills standing along its back edge."""
    from star_topper import text_outline
    x0, y0, z0, x1, y1, z1 = base_box
    out = {}
    cs = text_outline(NAME, 4.6)
    b = cs.bounds()
    if b[2] - b[0] > (x1 - x0) - 16:
        cs = text_outline(NAME, 4.6 * ((x1 - x0) - 16) / (b[2] - b[0]))
        b = cs.bounds()
    cs = cs.translate([-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2])
    t = cs.extrude(0.6)                                   # x along the text, y up, z out of the face
    m = np.array([[1, 0, 0, (x0 + x1) / 2], [0, 0, -1, y0 + 0.01], [0, 1, 0, (z0 + z1) / 2]], float)
    out["text"] = t.transform(m)
    L = x1 - x0
    for key, prof, yb, th in (("hills", HILLS_FRONT, y1 - 6.0, 2.4), ("hills2", HILLS_BACK, y1 - 2.6, 2.4)):
        us = np.linspace(0, 1, 120)
        hs = np.interp(us, [u for u, _ in prof], [h for _, h in prof])
        hs = hs + 0.5 * np.sin(us * 47.0) * (hs > 4) * 0.4                 # a little tree-line wobble
        poly = [(x0 + 1.0 + u * (L - 2.0), z1 - 0.3 + h) for u, h in zip(us, hs)]
        poly = [(x0 + 1.0 + (L - 2.0), z1 - 0.3), (x0 + 1.0, z1 - 0.3)] + poly
        cs2 = m3d.CrossSection([poly], m3d.FillRule.NonZero)
        ridge = cs2.extrude(th)                            # in x (along), y (up), z (thickness)
        out[key] = ridge.transform(np.array([[1, 0, 0, 0], [0, 0, 1, yb], [0, 1, 0, 0]], float))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Astoria-Megler Bridge mock-up")
    ap.add_argument("--scale", type=float, default=None, help="1:scale (whole: 3000, tower: 2000)")
    ap.add_argument("--section", choices=list(SECTIONS), default="tower")
    ap.add_argument("--plain", action="store_true", help="no name on the base and no hills behind")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "astoria-bridge")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.scale is None:
        args.scale = 2000.0 if args.section == "tower" else 3000.0
    parts = build(args.scale, section=args.section, extras=not args.plain)
    for k, v in parts.items():
        assert v.status() == m3d.Error.NoError and not v.is_empty(), k
    b = union(list(parts.values())).bounding_box()
    print(f"model {b[3] - b[0]:.0f} x {b[4] - b[1]:.0f} x {b[5] - b[2]:.0f} mm at 1:{args.scale:.0f}")
    up = lambda m: m.rotate([-90, 0, 0])
    name = "mockup.glb" if args.section == "whole" else f"mockup-{args.section}.glb"
    TS.to_glb({k: (up(v), k) for k, v in parts.items()}, args.out / name)
    print("wrote", args.out / name)


if __name__ == "__main__":
    main()
