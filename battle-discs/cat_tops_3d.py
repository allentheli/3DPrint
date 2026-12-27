#!/usr/bin/env python3
"""Battle discs: the printable cat tops, from the cut-out cats `cat_tops.py` writes.

Allen, 2026-12-12: "I think only the princess should be the dome rounded shape, the others maybe outlines? with the
exception of their weapons if applicable". Read as the Charm Maker's "raised lines" style (`config.yaml` relief:
`outlined`, the outline raised 0.6 mm as a rounded ridge):

- every cat but the princess: a flat cap in the shape of the cat, 1.0 mm thick, his colours flush in its top, his plum
  outline raised 0.6 mm above them as a rounded ridge, so its top is at 1.6 mm (Allen, after playing job 3: "I want
  the topper to not be too thick (with the few exceptions that we made), it makes it harder to get on it"; job 3's
  tops were 2.0; then "ok lets do 1.6");
- the princess: C2's dome (1.2 mm at the base's edge to 4.0 at the centre), her picture on it, the outline flush;
- the working parts (horn, staff and orb, tail fin, wings, hat, wall) smooth, their outline flush: arms with their top
  level with the ridges (1.6 mm), the hat sloping from 5.0 mm on the head to 1.6 at its tip (the sheet's side view),
  the shield cat's wall 5.0 mm tall (C3's wall). Their top edges are rounded 0.6 mm, like the printed arms.
- From 20.4 mm out, every underside drops 1.0 mm below the top of the base (the brief's rule). The princess's dome and
  the wall run along the edge, so they end in that lip all round: carried out to 21.2 mm (a 0.8 mm lip), his outline
  moved out with them.
- The hexagon plug (11.88 mm, 3.2 mm long: the plug test's C, printed like the tops) under the middle, its corners
  on the ports (30 + 60k degrees here: the cats' front is +y), so every top fits every base.

Two colours a top (Allen, 2026-12-12: "make the color two tone ... just like black and while or which every 2 color
I choose for each team"): his outline, only in the top 0.84 mm ("outline should be black, but the underside doesnt need
to be"), is one part; everything else (the colours, the underside, the sides below the top, the plug) is the other. He
picks the two filaments per team in Bambu Studio (they start on black and white). `--colours full` gives each of his
colours its own part instead (his shading merged into its colour). Either way, outline strokes thinner than 0.45 mm are widened and specks too small to print go to the colour around them.

    python -I battle-discs/cat_tops_3d.py output/battle-discs/cat-tops [--template his.3mf] [--only unicorn ...]

writes output/battle-discs/cat-tops-3d/: one STL per top as it prints (plug down), the 3MF (all seven on one plate,
supports on), mock-up GLBs and pictures, and checks.json.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import cv2
import manifold3d as m3d
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "tools"))
import job2 as J2  # noqa: E402

M, CS = m3d.Manifold, m3d.CrossSection
DEFAULT_OUT = HERE.parent / "output" / "battle-discs" / "cat-tops-3d"

PX = 243.0 / 20.0           # px per mm (cat_tops.py)
CATS = ["catcat", "unicorn", "princess", "wizard", "mermaid", "fairy", "shield"]
TITLES = {"catcat": "Cat-cat", "unicorn": "Unicorn cat", "princess": "Princess cat", "wizard": "Wizard cat",
          "mermaid": "Mermaid cat", "fairy": "Fairy cat", "shield": "Shield cat"}
KIND = {"cat": 1, "arm": 2, "hat": 3, "wall": 4, "dome": 5}           # cat_tops.KINDS

# The plug: 3.2 mm long, not the brief's 2.5 (Allen, 2026-12-13: a few tops "a little loose" pushed in the right way,
# but from the band side "it fits good"): the hole grips better towards the band end, so the plug runs on to where the
# hole's bevel starts at that end (0.3 mm short of the band face: job 3's bases are 3.5 mm, S1 3.4). 11.88 across the
# flats (J2.PLUG_FIT), from the plug test plate printed like the tops ("its C").
PLUG_LENGTH = 3.2
SLAB = 1.0                  # the flat cats' cap under the colours: with the ridge 1.6 mm (Allen: "ok lets do 1.6")
RAISE = 0.6                 # the outline ridge above the colours (Charm Maker relief.outline_raise)
RIDGE_ROUND = 0.3           # its rounded shoulders (half his 0.6 mm thinnest line: a full round top there)
TOP = SLAB + RAISE          # top of the ridges and of the arms: 1.6
WALL_TOP = 5.0              # C3's wall, from the cap's underside
HAT = [(10.0, 4.0), (15.0, 5.0), (20.4, 4.0), (28.0, TOP)]   # (y, top) along the hat, the sheet's side view
EDGE_ROUND = J2.TOP_ROUND   # 0.6 mm: the working parts' top edges, like the printed arms
SKIN = 0.84                 # colours fill the top 7 layers (0.12 mm): the outline hides the fill colour under it
MIN_LINE = 0.45             # thinner outline strokes are widened to this (one line of a 0.4 mm nozzle)
MIN_COLOUR = 0.4            # a colour narrower than this goes to the colour around it
MIN_AREA = 0.25             # mm²: smaller specks of a colour too
DOME_TOP, DOME_EDGE = 4.0, 1.2                # C2
RIM_LINE = 1.0              # the princess's rim: an outline ring this wide round the edge
LIP_OUT = 21.2              # the dome's and the wall's lip: from J2.ARM_DROP_FROM (20.4) out to here
STEP = 0.06                 # height of each step of a rounded edge (half a 0.12 mm layer)
FINE = 3                    # the pixel maps are traced 3 times finer than his picture ...
SMOOTH = 0.12               # ... after a Gaussian vote this wide (mm), so lines come out smooth (Allen: "I want the
                            # lines to be smoother, like the scales, cat tails, wizard")
DENSITY = J2.DENSITY
# Every top prints on PLA supports (no PETG), set on each top and as the file's Global settings too, so the Support tab
# shows them on whichever way it is looked at (Allen, 2026-12-12: "it doesnt have the support on"). The 0.24 mm gap
# (two 0.12 layers) is what lets PLA supports lift off; on the build plate only, since every overhang is over the plate.
SUPPORTS = {**J2.OBJECT_SETTINGS["supports"], "support_on_build_plate_only": "1", "support_threshold_angle": "30"}
BASE_SETTINGS = {**J2.OBJECT_SETTINGS["solid"], "enable_support": "0"}   # bases in a file whose Global settings are SUPPORTS

PLUM = (58, 46, 76)
# Each cat's colours: (part name, colour shown, his colours that go into it). His shading tones go into their colour.
PALETTES = {
    "catcat": [("orange coat", (252, 193, 121), [(252, 193, 121), (238, 161, 92), (247, 221, 187)]),
               ("dark orange heart", (231, 140, 70), [(231, 140, 70)]),
               ("cream", (250, 243, 228), [(250, 243, 228)]),
               ("pink", (247, 174, 177), [(247, 174, 177)]),
               ("red collar", (219, 87, 51), [(219, 87, 51)]),
               ("green eyes", (111, 177, 116), [(111, 177, 116)])],
    "unicorn": [("white coat", (253, 254, 255), [(253, 254, 255), (228, 225, 242)]),
                ("pink", (250, 179, 196), [(250, 179, 196)]),
                ("gold horn", (251, 219, 131), [(251, 219, 131), (227, 169, 59), (250, 243, 195)]),
                ("dark gold bands", (200, 138, 53), [(200, 138, 53)]),
                ("mint", (169, 229, 204), [(169, 229, 204)])],
    "princess": [("pink dress", (252, 179, 208), [(252, 179, 208), (240, 144, 181)]),
                 ("light pink", (251, 201, 223), [(251, 201, 223)]),
                 ("cream", (253, 248, 237), [(253, 248, 237), (250, 226, 237), (237, 222, 197)]),
                 ("gold crown", (251, 212, 111), [(251, 212, 111), (223, 172, 76)]),
                 ("hot pink bow", (225, 109, 160), [(225, 109, 160)])],
    "wizard": [("grey coat", (103, 98, 132), [(103, 98, 132), (82, 77, 110)]),
               ("purple hat", (139, 114, 214), [(139, 114, 214), (105, 81, 181)]),
               ("brown staff", (184, 130, 90), [(184, 130, 90), (127, 90, 72)]),
               ("cream", (241, 237, 227), [(241, 237, 227), (224, 212, 211)]),
               ("gold", (249, 216, 127), [(249, 216, 127)]),
               ("blue orb", (133, 210, 243), [(133, 210, 243)]),
               ("pink", (218, 143, 164), [(218, 143, 164)])],
    "mermaid": [("cream", (253, 245, 230), [(253, 245, 230), (237, 222, 197)]),
                ("teal tail", (64, 191, 182), [(64, 191, 182), (46, 166, 161)]),
                ("light teal", (135, 226, 219), [(135, 226, 219)]),
                ("orange patch", (242, 168, 111), [(242, 168, 111)]),
                ("brown patch", (136, 91, 73), [(136, 91, 73)]),
                ("gold", (245, 214, 113), [(245, 214, 113)]),
                ("pink", (248, 176, 187), [(248, 176, 187)])],
    "fairy": [("pale blue wings", (214, 237, 251), [(214, 237, 251)]),
              ("white", (252, 254, 254), [(252, 254, 254)]),
              ("yellow coat", (253, 240, 183), [(253, 240, 183), (241, 218, 137), (250, 239, 203)]),
              ("pink", (249, 178, 186), [(249, 178, 186), (209, 133, 154)]),
              ("lavender", (194, 183, 224), [(194, 183, 224)])],
    "shield": [("tan coat", (213, 166, 123), [(213, 166, 123), (191, 138, 93)]),
               ("steel blue wall", (128, 155, 193), [(128, 155, 193), (97, 118, 156)]),
               ("light steel", (185, 199, 216), [(181, 195, 214), (196, 213, 236)]),
               ("cream", (249, 242, 229), [(249, 242, 229), (232, 207, 185)]),
               ("pink", (243, 164, 172), [(243, 164, 172)]),
               ("gold", (248, 212, 116), [(248, 212, 116)]),
               ("red plume", (226, 88, 44), [(226, 88, 44)])],
}


# ---------------------------------------------------------------- the picture: colours and kinds

def lab(rgb) -> np.ndarray:
    a = np.asarray(rgb, np.uint8).reshape(-1, 1, 3)
    return cv2.cvtColor(a, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)


def disk(r_px: float) -> np.ndarray:
    r = max(1, int(round(r_px)))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def u8(m) -> np.ndarray:
    return m.astype(np.uint8)


def nearest_fill(labels: np.ndarray, todo: np.ndarray) -> np.ndarray:
    """Pixels in `todo` take the label of the nearest pixel that keeps its own."""
    known = ~todo
    idx = cv2.distanceTransformWithLabels(u8(todo), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)[1]
    src = np.zeros(idx.max() + 1, labels.dtype)
    src[idx[known]] = labels[known]
    out = labels.copy()
    out[todo] = src[idx[todo]]
    return out


TWO_TONE = [("outline", (40, 40, 40), [PLUM]), ("fill", (250, 250, 250), [])]


def read_cat(folder: Path, key: str, tones: str = "two"):
    """(colour label per pixel, -1 outside; kind per pixel; palette; notes). tones "two": his outline and everything
    else (Allen, 2026-12-12: "make the color two tone ... just like black and while or which every 2 color I choose
    for each team"); "full": his colours (PALETTES)."""
    im = cv2.imread(str(folder / f"{key}.png"), cv2.IMREAD_UNCHANGED)
    kinds = cv2.imread(str(folder / f"{key}-parts.png"), cv2.IMREAD_GRAYSCALE)
    if im is None or kinds is None:
        sys.exit(f"{key}: run cat_tops.py first (no {key}.png / {key}-parts.png in {folder})")
    alpha = im[:, :, 3] > 127
    rgb = cv2.cvtColor(im[:, :, :3], cv2.COLOR_BGR2RGB)
    palette = [("outline", PLUM, [PLUM])] + PALETTES[key]
    src_lab, src_part = [], []
    for i, (_, _, sources) in enumerate(palette):
        for s in sources:
            src_lab.append(lab(s)[0])
            src_part.append(i)
    src_lab, src_part = np.array(src_lab), np.array(src_part)
    px = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)
    d = ((px[:, None, :] - src_lab[None]) ** 2).sum(2)
    labels = np.where(alpha.ravel(), src_part[d.argmin(1)], -1).reshape(alpha.shape).astype(np.int16)
    notes = []
    if tones == "two":
        labels[labels > 0] = 1
        palette = TWO_TONE
    # outline strokes thinner than MIN_LINE: widened (only inside the cat)
    plum = labels == 0
    thin = plum & ~cv2.morphologyEx(u8(plum), cv2.MORPH_OPEN, disk(MIN_LINE / 2 * PX)).astype(bool)
    grow = cv2.dilate(u8(thin), disk(0.15 * PX)).astype(bool) & alpha & ~plum
    labels[grow] = 0
    # colours narrower than MIN_COLOUR, and specks: to the colour around them
    todo = np.zeros_like(alpha)
    for i in range(1, len(palette)):
        m = labels == i
        keep = cv2.morphologyEx(u8(m), cv2.MORPH_OPEN, disk(MIN_COLOUR / 2 * PX)).astype(bool)
        k, cc, st, _ = cv2.connectedComponentsWithStats(u8(keep), connectivity=4)
        small = np.isin(cc, [j for j in range(1, k) if st[j, 4] < MIN_AREA * PX * PX])
        keep &= ~small
        todo |= m & ~keep
    labels = nearest_fill(labels, todo | ~alpha)
    labels[~alpha] = -1
    used = [i for i in range(len(palette)) if (labels == i).any()]
    lost = [palette[i][0] for i in range(len(palette)) if i not in used]
    if lost:
        notes.append("too small to print, went to the colour around it: " + ", ".join(lost))
    return labels, kinds, palette, notes


def princess_rim(labels: np.ndarray, kinds: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Her dress out to LIP_OUT with a plain circle for its rim (Allen, 2026-12-12: "the princes rim can just be
    circle dont worry about the little circle pattern"): his rim outline (from 18.8 mm out; her ear tips stop at 18.0)
    is taken off, the dress's colour carried out, and a clean outline ring put round the edge."""
    n = labels.shape[0]
    c = n // 2
    yy, xx = np.mgrid[0:n, 0:n]
    R = np.hypot((xx - c) / PX, (c - yy) / PX)
    band = (R > 15.0) & (R < 18.5) & (labels > 0)
    main = np.bincount(labels[band]).argmax()
    labels, kinds = labels.copy(), kinds.copy()
    disc = R <= LIP_OUT
    labels[disc & ((R >= 18.5) | (labels < 0))] = main
    labels[disc & (R >= LIP_OUT - RIM_LINE)] = 0
    kinds[disc] = KIND["dome"]
    return labels, kinds


def stretch_wall(labels: np.ndarray, kinds: np.ndarray, r_in: float = 15.0, keep: float = 18.6,
                 ink: float = 0.8) -> tuple[np.ndarray, np.ndarray]:
    """The shield's wall (from r_in out) taken outward so its outer edge is at LIP_OUT: the wall runs along the edge,
    so it ends in the lip. Inside `keep` (its dots) and its outer outline (`ink` wide) keep their shape; the plain
    band between them stretches."""
    n = labels.shape[0]
    c = n // 2
    yy, xx = np.mgrid[0:n, 0:n]
    X, Y = (xx - c) / PX, (c - yy) / PX
    R = np.hypot(X, Y)
    wall = kinds == KIND["wall"]
    r_old = R[wall].max() + 0.5 / PX
    k = (r_old - ink - keep) / (LIP_OUT - ink - keep)
    rs = np.where(R > LIP_OUT - ink, R - (LIP_OUT - r_old), np.where(R > keep, keep + (R - keep) * k, R))
    f = np.where(R > 0, rs / np.maximum(R, 1e-9), 1.0)
    su = np.clip(np.round(c + X * f * PX).astype(int), 0, n - 1)
    sv = np.clip(np.round(c - Y * f * PX).astype(int), 0, n - 1)
    new = (R > r_in) & (R <= LIP_OUT) & wall[sv, su]
    labels, kinds = labels.copy(), kinds.copy()
    gone = wall & ~new
    labels[gone], kinds[gone] = -1, 0
    labels[new], kinds[new] = labels[sv[new], su[new]], KIND["wall"]
    return labels, kinds


# ---------------------------------------------------------------- plan shapes

def refine(m: np.ndarray, within: np.ndarray | None = None) -> np.ndarray:
    """A map of labels FINE times finer, each pixel taking the label with the most weight around it (a Gaussian
    SMOOTH mm wide): smooth edges, his lines' small wobbles and the pixel steps gone. With `within` (a finer mask),
    only the labels inside it vote and pixels outside it are 0."""
    n = m.shape[0] * FINE
    best = np.full((n, n), -1.0, np.float32)
    out = np.zeros((n, n), m.dtype)
    for v in np.unique(m if within is None else m[m > 0]):
        w = cv2.resize(cv2.GaussianBlur((m == v).astype(np.float32), (0, 0), SMOOTH * PX), (n, n),
                       interpolation=cv2.INTER_LINEAR)
        up = w > best
        best[up], out[up] = w[up], v
    if within is not None:
        out[~within] = 0
    return out


def cs_of(mask: np.ndarray, grow: float = 0.0) -> CS:
    """The pixels as a CrossSection in mm (centre of the picture at the origin, +y up), grown by `grow` mm. The
    picture is his (PX pixels a mm) or FINE times finer."""
    n = mask.shape[0]
    c = n // 2
    px = PX * n / 901
    contours, _ = cv2.findContours(u8(mask), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    loops = []
    for ct in contours:
        ct = cv2.approxPolyDP(ct, 0.5, True)[:, 0, :].astype(float)
        if len(ct) < 3:
            continue
        loops.append(np.c_[(ct[:, 0] - c) / px, (c - ct[:, 1]) / px])
    if not loops:
        return CS()
    cs = CS.even_odd(loops) if hasattr(CS, "even_odd") else CS(loops, m3d.FillRule.EvenOdd)   # manifold3d 4 / 3
    # the contour runs through the edge pixels' centres: half a pixel out to the pixels' edge, then `grow`
    return cs.offset(0.5 / px + grow, m3d.JoinType.Round)


def prism(cs: CS, z0: float, z1: float) -> M:
    if cs.is_empty():
        return M()
    return M.extrude(cs, z1 - z0).translate((0, 0, z0))


def flat_top(region: CS, outer: CS, z0: float, top: float, rho: float) -> M:
    """`region` from z0 up to `top`, its top edges rounded rho where they are on the edge of `outer` (so not where it
    meets a part as tall as itself), in steps of STEP."""
    n = max(2, round(rho / STEP))
    pieces = [prism(region, z0, top - rho)]
    for j in range(n):
        h0, h1 = rho * j / n, rho * (j + 1) / n
        hm = (h0 + h1) / 2
        a = rho - math.sqrt(rho * rho - hm * hm)
        pieces.append(prism(outer.offset(-a, m3d.JoinType.Round) ^ region, top - rho + h0 - 1e-3, top - rho + h1))
    return M.batch_boolean([p for p in pieces if not p.is_empty()], m3d.OpType.Add)


def under_hat(lower: float) -> M:
    """Everything below the hat's sloping top (HAT, straight on past both ends), lowered by `lower`."""
    box = M.cube((80, 80, 20), center=True).translate((0, 0, 0))
    for (y0, z0), (y1, z1) in zip(HAT, HAT[1:]):
        s = (z1 - z0) / (y1 - y0)                       # z <= z0 - lower + s (y - y0)
        nv = np.array([0.0, s, -1.0]) / math.hypot(s, 1.0)
        box = box.trim_by_plane(tuple(nv), float((-(z0 - lower) + s * y0) / math.hypot(s, 1.0)))
    return box


def hat_solid(region: CS, outer: CS, z0: float) -> M:
    rho = EDGE_ROUND
    n = max(2, round(rho / STEP))
    pieces = [prism(region, z0, 10.0) ^ under_hat(rho)]
    for j in range(n):
        hm = rho * (j + 0.5) / n
        a = rho - math.sqrt(rho * rho - hm * hm)
        pieces.append(prism(outer.offset(-a, m3d.JoinType.Round) ^ region, z0, 10.0) ^ under_hat(rho - rho * (j + 1) / n))
    return M.batch_boolean([p for p in pieces if not p.is_empty()], m3d.OpType.Add)


def drop_cut() -> M:
    """Taken off a part that reaches down to -ARM_DROP: everything inside ARM_DROP_FROM below the cap's underside
    (job 2's arm, turned all round), so the underside drops only from 20.4 mm out."""
    F, r0, D = J2.FILLET, J2.ARM_DROP_FROM, J2.ARM_DROP
    cut = [(0.0, -D - 1), (r0 + F, -D - 1), (r0 + F, -D)]
    cut += [(r0 + F + F * math.cos(a), -D + F + F * math.sin(a)) for a in np.radians(np.linspace(-90, -180, 9))[1:]]
    cut += [(r0, 0.0), (0.0, 0.0)]
    return J2.revolve(cut)


def dome_solid() -> M:
    """C2's dome (a sphere through 1.2 mm at 20 mm and 4.0 at the centre) carried out to LIP_OUT, its edge rounded
    0.6 mm, the underside dropping 1.0 mm from 20.4 mm out."""
    R, top, T = 20.0, DOME_TOP, DOME_EDGE
    Rd = (R ** 2 + (top - T) ** 2) / (2 * (top - T))
    zc = top - Rd
    rf = EDGE_ROUND
    fc = (LIP_OUT - rf, zc + math.sqrt((Rd - rf) ** 2 - (LIP_OUT - rf) ** 2))
    at = math.atan2(fc[1] - zc, fc[0])
    fillet = [(fc[0] + rf * math.cos(a), fc[1] + rf * math.sin(a)) for a in np.linspace(0, at, 17)]
    dome = [(Rd * math.cos(a), zc + Rd * math.sin(a)) for a in np.linspace(at, math.pi / 2, J2.ARC_STEPS + 1)]
    F, r0, D = J2.FILLET, J2.ARM_DROP_FROM, J2.ARM_DROP
    pts = [(0.0, 0.0), (r0, 0.0), (r0, -D), (LIP_OUT, -D)] + fillet + dome[1:-1] + [(0.0, top)]
    prof = J2.rounded(pts, [0, F, F, F] + [0] * (len(pts) - 4), [])
    return J2.revolve(prof)


def plug() -> M:
    """The plug (J2.PLUG_FIT, 11.88 mm, PLUG_LENGTH long), its corners on the ports (30 + 60k degrees: the hole's
    corners in the bases)."""
    return J2.plug(J2.PLUG_FIT, -PLUG_LENGTH, J2.PLUG_BURIED).rotate((0, 0, 30))


# ---------------------------------------------------------------- one top

def build(folder: Path, key: str, tones: str = "two"):
    labels, kinds, palette, notes = read_cat(folder, key, tones)
    if key == "princess":
        labels, kinds = princess_rim(labels, kinds)
    if key == "shield":
        labels, kinds = stretch_wall(labels, kinds)
    # traced FINE times finer, smoothed
    alpha = refine((labels >= 0).astype(np.uint8)).astype(bool)
    labels = refine(labels + 1, alpha).astype(np.int32) - 1
    kinds = refine(kinds, alpha)
    S = cs_of(alpha)
    # (the working parts a little bigger than drawn, inside the cat's outline, so they and the rest meet exactly)
    km = {k: cs_of(alpha & (kinds == v), grow=0.1) ^ S for k, v in KIND.items()}
    weapons = km["arm"] + km["hat"] + km["wall"]
    # that 0.1 mm stands up as the side of a working part: the outline's colour, so a side is one colour all up
    # (Allen: "the inner side vertical part of the shield should be one solid color")
    sides = weapons - (cs_of(alpha & np.isin(kinds, [KIND["arm"], KIND["hat"], KIND["wall"]])) ^ S)
    pieces = [plug()]
    if key == "princess":
        pieces.append(dome_solid())
    else:
        body = S - weapons
        pieces.append(prism(body, 0.0, SLAB))
        line = cs_of(labels == 0) ^ body
        pieces.append(flat_top(line, line + weapons, SLAB - 1e-3, TOP, RIDGE_ROUND))
        cut = drop_cut()
        lo = -J2.ARM_DROP
        if not km["arm"].is_empty():
            pieces.append(flat_top(km["arm"], S, lo, TOP, EDGE_ROUND) - cut)
        if not km["wall"].is_empty():
            pieces.append(flat_top(km["wall"], S, lo, WALL_TOP, EDGE_ROUND) - cut)
        if not km["hat"].is_empty():
            pieces.append(hat_solid(km["hat"], S, lo) - cut)
    solid = M.batch_boolean(pieces, m3d.OpType.Add)
    bits = sorted(solid.decompose(), key=lambda m: -m.volume())     # specks the booleans leave (no volume)
    if len(bits) > 1 and all(b.volume() < 0.01 for b in bits[1:]):
        solid = bits[0]
    # colours: the top SKIN mm under every upward face, cut by each colour's shape seen from above. The outline is
    # only that skin; everything under the colours (the cap's underside, the sides below the top, the plug) is the
    # biggest fill colour (Allen, 2026-12-12: "outline should be black, but the underside doesnt need to be").
    # The 0.1 mm sides go with it, so a working part's side is one colour all the way down (Allen: "the inner side
    # vertical part of the shield should be one solid color").
    if key == "princess":
        sides = CS()                                                  # (no raised parts on her dome)
    skin = solid - solid.translate((0, 0, -SKIN))
    col = lambda shape: skin ^ prism(shape, -5, 10)                   # noqa: E731
    line = col(cs_of(labels == 0) - sides)
    parts, taken = [], cs_of(labels == 0) + sides  # each colour stops where the outline starts
    for i in range(1, len(palette)):
        shape = cs_of(labels == i, grow=0.0) - taken
        if shape.is_empty():
            continue
        taken = taken + shape
        p = col(shape)
        if p.volume() > 1e-4:
            parts.append([palette[i][0], palette[i][1], p])
    base = solid - M.batch_boolean([line] + [p for _, _, p in parts], m3d.OpType.Add)
    if parts:
        big = max(parts, key=lambda q: q[2].volume())
        big[2] = big[2] + base
        parts = [(palette[0][0], palette[0][1], line)] + [tuple(q) for q in parts]
    else:
        parts = [(palette[0][0], palette[0][1], line + base)]
    return solid, parts, dict(labels=labels, kinds=kinds, S=S, km=km, notes=notes, palette=palette)


# ---------------------------------------------------------------- checks

def measure(key: str, solid: M, parts, info) -> dict:
    res = {"cat": key, "problems": [], "notes": list(info["notes"])}
    probs = res["problems"]
    if solid.status() != m3d.Error.NoError:
        probs.append(f"solid status {solid.status()}")
    pieces = solid.decompose()
    if len(pieces) != 1:
        probs.append(f"{len(pieces)} separate solids (want 1): " + ", ".join(f"{p.volume():.2f} mm³" for p in pieces))
    vol = solid.volume()
    res["mass_g"] = round(vol / 1000 * DENSITY, 2)
    b = solid.bounding_box()
    res["size_mm"] = [round(b[3] - b[0], 1), round(b[4] - b[1], 1)]
    res["top_mm"] = round(b[5], 2)
    res["bottom_mm"] = round(b[2], 2)
    want_top = {"princess": DOME_TOP, "wizard": max(z for _, z in HAT), "shield": WALL_TOP}.get(key, TOP)
    if abs(b[5] - want_top) > 0.05:
        probs.append(f"top at {b[5]:.2f} mm, want {want_top}")
    if abs(b[2] + PLUG_LENGTH) > 0.01:
        probs.append(f"plug end at {b[2]:.2f}, want {-PLUG_LENGTH}")
    # every part a closed solid; colour volumes
    res["parts"] = {}
    total = 0.0
    for name, _, p in parts:
        if p.status() != m3d.Error.NoError:
            probs.append(f"part {name}: status {p.status()}")
        total += p.volume()
        res["parts"][name] = round(p.volume() / 1000 * DENSITY, 3)
    if abs(total - vol) > 0.01 * vol:
        probs.append(f"parts add up to {total:.1f} mm³, the top is {vol:.1f}")
    # the plug sits under the cap: the hexagon (with 0.5 mm round it) inside the cap's footprint at z = 0
    foot = solid.slice(0.05)
    hexa = CS([J2.J.RoundedHexagon(J2.PLUG_FIT, J2.HEX_CORNER).ring(-0.5)]).rotate(30)
    if (hexa - foot).area() > 0.01:
        probs.append(f"the plug is not all under the cap ({(hexa - foot).area():.2f} mm² outside)")
    # past 20.4 mm (with 0.2 mm for its rounded step): only parts that drop 1.0 mm below the top of the base
    reach = 0.0
    for z in (-J2.ARM_DROP + 0.05, 0.05, 1.0):
        sec = solid.slice(z)
        for poly in sec.to_polygons():
            r = np.hypot(poly[:, 0], poly[:, 1])
            reach = max(reach, r.max())
    res["reach_mm"] = round(reach, 2)
    below = solid.slice(-J2.ARM_DROP + 0.05).offset(0.25, m3d.JoinType.Round)   # (the lip's outer corner is rounded)
    deck = solid.slice(0.05) - CS.circle(J2.ARM_DROP_FROM + J2.FILLET + 0.05, 720)
    if (deck - below).area() > 0.05:
        probs.append(f"{(deck - below).area():.2f} mm² past {J2.ARM_DROP_FROM} mm does not drop {J2.ARM_DROP} mm")
    inner_low = solid.slice(-J2.ARM_DROP + 0.05) ^ CS.circle(J2.ARM_DROP_FROM - 0.01, 720)
    hexa_low = CS([J2.J.RoundedHexagon(J2.PLUG_FIT, J2.HEX_CORNER).ring(-0.6)]).rotate(30)
    if (inner_low - hexa_low).area() > 0.05:
        probs.append(f"something inside {J2.ARM_DROP_FROM} mm hangs below the top of the base besides the plug "
                     f"({(inner_low - hexa_low).area():.2f} mm²)")
    # parts past the 40 mm circle point at a port
    past = solid.slice(0.5) - CS.circle(20.6, 720)
    res["past_the_base"] = []
    for poly in past.decompose():
        pts = np.vstack(poly.to_polygons())
        ang = np.degrees(np.arctan2(pts[:, 1], pts[:, 0]))
        r = np.hypot(pts[:, 0], pts[:, 1])
        res["past_the_base"].append({"area_mm2": round(poly.area(), 1), "far_mm": round(r.max(), 1),
                                     "far_deg": round(float(ang[r.argmax()]), 1)})
    return res


# ---------------------------------------------------------------- pictures and files

def to_glb(named: list[tuple[str, tuple, M]], path: Path):
    sc = trimesh.Scene()
    for name, rgb, s in named:
        mm = s.to_mesh()
        t = trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=False)
        t.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
            baseColorFactor=list(rgb) + [255], metallicFactor=0.0, roughnessFactor=0.55))
        safe = name.replace(" ", "_")
        sc.add_geometry(t, node_name=f"c__{safe}", geom_name=f"c__{safe}")
    sc.export(str(path))


def filaments(template: Path | None) -> list[tuple[int, tuple[int, int, int]]]:
    """(number, colour) of each filament in his template, the first of any repeated colour."""
    if template is None:
        return []
    import zipfile
    with zipfile.ZipFile(template) as z:
        ps = json.loads(z.read("Metadata/project_settings.config"))
    out, seen = [], set()
    for i, hx in enumerate(ps["filament_colour"], start=1):
        rgb = tuple(int(hx[k:k + 2], 16) for k in (1, 3, 5))
        if rgb not in seen:
            seen.add(rgb)
            out.append((i, rgb))
    return out


def nearest_filament(rgb, fils) -> int:
    if not fils:
        return 1
    c = lab(rgb)[0]
    d = [((lab(f)[0] - c) ** 2).sum() for _, f in fils]
    return fils[int(np.argmin(d))][0]


def final_bases() -> list[tuple[str, M]]:
    """The four final bases (job2 --set bases: job 3's, holes included), as they print (band up, deck on the plate),
    centred on the hole."""
    out = []
    for p in J2.read_table(HERE / "bases_pieces.csv"):
        s = J2.print_solid(J2.build(p), p)
        b = s.bounding_box()
        out.append((p.part, s.translate((-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]))))
    return out


def raster(cs: CS, n: int, res: float) -> np.ndarray:
    """`cs` filled into an n x n grid of res-mm pixels (holes filled too: only ever used to keep things apart)."""
    img = np.zeros((n, n), np.uint8)
    polys = [np.round(np.asarray(q) / res).astype(np.int32) for q in cs.to_polygons()]
    if polys:
        cv2.fillPoly(img, polys, 1)
    return img


def place_bases(blocked: CS, want: int, bed: float, res: float = 0.5) -> list[tuple[str, M]]:
    """Up to `want` bases (round, hexagon, star, flower in turn) where they fit round what is `blocked` (already grown
    by the 5 mm gap), front row first, 5 mm from the bed's edge and from each other. A pixel grid finds the free spots
    (every spot at once); each pick is then checked exactly."""
    n = int(round(bed / res))
    edge = CS.square((bed + 20, bed + 20)).translate((-10, -10)) - CS.square((bed - 10, bed - 10)).translate((5, 5))
    placed, count = [], {}
    shadows = [(name, s, s.project()) for name, s in final_bases()]
    for i in range(want):
        name, s, sh = shadows[i % len(shadows)]
        x0, y0, x1, y1 = sh.bounds()
        local = sh.translate((-x0, -y0))
        k = raster(local, int(math.ceil(max(x1 - x0, y1 - y0) / res)) + 2, res).astype(np.float32)
        img = cv2.dilate(raster(blocked + edge, n, res), np.ones((3, 3), np.uint8)).astype(np.float32)
        hit = cv2.filter2D(img, -1, k, anchor=(0, 0), borderType=cv2.BORDER_CONSTANT)
        free = hit < 0.5
        free[n - k.shape[0]:, :] = False
        free[:, n - k.shape[1]:] = False
        spot = None
        for yy, xx in zip(*np.nonzero(free)):                     # rows from the front, left to right
            cand = local.translate((xx * res, yy * res))
            if (cand ^ (blocked + edge)).is_empty():
                spot = (xx * res - x0, yy * res - y0)
                break
        if spot is None:
            break
        blocked = blocked + sh.translate(spot).offset(5, m3d.JoinType.Round)
        count[name] = count.get(name, 0) + 1
        placed.append((f"{name} base" + (f" {count[name]}" if count[name] > 1 else ""), s.translate((*spot, 0))))
    return placed


def write_3mf(tops: dict, path: Path, template: Path | None, bases: int = 0) -> list[str]:
    import bambu_project as BP
    objects, problems = tops_objects(tops, template, bases)
    meta = {**J2.PROJECT_METADATA, "Title": "Battle discs: cat tops" + (" and bases" if bases else "")}
    BP.write_project(objects, ["cat tops (supports)"], path, template, metadata=meta,
                     wipe_tower=[J2.WIPE_TOWER] if template else None, project_settings=SUPPORTS)
    return problems


def tops_objects(tops: dict, template: Path | None, bases: int = 0, plate: int = 1) -> tuple[list[dict], list[str]]:
    """The tops laid out on one plate (and `bases` final bases in the room left), as `bambu_project` objects, with
    what the checks found. Each object's `plug_at` is where its plug's middle sits on the bed."""
    import bambu_project as BP
    fils = filaments(template)
    rows = [[k for k in ("unicorn", "mermaid", "wizard") if k in tops],
            [k for k in ("fairy", "princess") if k in tops],
            [k for k in ("catcat", "shield") if k in tops]]
    rows = [r for r in rows if r]
    boxes = {}
    for k, (solid, _) in tops.items():
        b = solid.bounding_box()
        boxes[k] = (b[3] - b[0], b[4] - b[1])
    pos = J2.layout(rows, boxes)
    problems, objects, placed_boxes = [], [], []
    for k, (solid, parts) in tops.items():
        b = solid.bounding_box()
        cx, cy = pos[k]
        mv = (cx - (b[0] + b[3]) / 2, cy - (b[1] + b[4]) / 2, -b[2])
        bb = solid.translate(mv).bounding_box()
        placed_boxes.append(bb)
        if bb[0] < 5 or bb[1] < 5 or bb[3] > BP.BED - 5 or bb[4] > BP.BED - 5:
            problems.append(f"{k} is within 5 mm of the bed's edge")
        objects.append(dict(name=f"{TITLES[k]} top", plate=plate, settings=SUPPORTS, key=k, plug_at=mv[:2],
                            parts=[(name, p.translate(mv), nearest_filament(rgb, fils)) for name, rgb, p in parts]))
    for i, a in enumerate(placed_boxes):
        for b in placed_boxes[i + 1:]:
            gap = max(b[0] - a[3], a[0] - b[3], b[1] - a[4], a[1] - b[4])
            if gap < 5:
                problems.append(f"two tops are {gap:.1f} mm apart")
    x, y = J2.WIPE_TOWER
    for b in placed_boxes:
        gap = max(x - b[3], b[0] - (x + J2.WIPE_TOWER_SIZE), y - b[4], b[1] - (y + J2.WIPE_TOWER_SIZE))
        if gap < 5:
            problems.append(f"the prime tower spot is {gap:.1f} mm from a top")
    if bases:
        # Bases in the room the tops leave (Allen, 2026-12-13: "is there room to put more bases on there? so it can print
        # overnight"): one colour (the fill's filament), their own settings with supports off (the plate's are on).
        tower = CS.square((J2.WIPE_TOWER_SIZE, J2.WIPE_TOWER_SIZE)).translate((x, y))
        blocked = M.batch_boolean([q for o in objects for _, q, _ in o["parts"]], m3d.OpType.Add).project()
        blocked = (blocked + tower).offset(5, m3d.JoinType.Round)
        fill = nearest_filament(TWO_TONE[1][1], fils)
        on = place_bases(blocked, bases, BP.BED)
        for name, s in on:
            objects.append(dict(name=name, plate=plate, settings=BASE_SETTINGS, parts=[(name, s, fill)]))
        if len(on) < bases:
            problems.append(f"room for {len(on)} bases, not {bases}")
    return objects, problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cutouts", type=Path, help="the folder cat_tops.py wrote (<cat>.png, <cat>-parts.png)")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--template", type=Path, help="Allen's Bambu Studio project (his X2D settings)")
    ap.add_argument("--only", nargs="*", choices=CATS)
    ap.add_argument("--bases", type=int, default=0,
                    help="also this many final bases (round, hexagon, star, flower in turn) in the room the tops leave")
    ap.add_argument("--colours", choices=["two", "full"], default="two",
                    help="two: his outline and one fill (Allen picks the two per team); full: his colours")
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    tops, report = {}, {}
    for key in a.only or CATS:
        solid, parts, info = build(a.cutouts, key, a.colours)
        res = measure(key, solid, parts, info)
        report[key] = res
        lift = (0, 0, PLUG_LENGTH)                     # prints plug-down: the plug's end on the plate
        solid, parts = solid.translate(lift), [(n, c, p.translate(lift)) for n, c, p in parts]
        tops[key] = (solid, parts)
        mm = solid.to_mesh()
        trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts)).export(a.out / f"{key}.stl")
        # mock-up: lying as on the table, seen from above (the renderer's z is towards the viewer)
        to_glb([(n, c, p) for n, c, p in parts], a.out / f"{key}.glb")
        print(f"{key}: {res['mass_g']} g, {res['size_mm'][0]} x {res['size_mm'][1]} mm, top {res['top_mm']} mm, "
              f"reach {res['reach_mm']} mm, {len(parts)} parts" + ("; " + "; ".join(res["problems"]) if res["problems"]
                                                                     else ""))
    if a.only is None or len(a.only) == len(CATS):
        name = "battle-discs-cat-tops" + (f"-and-{a.bases}-bases" if a.bases else "") + ".3mf"
        problems = write_3mf(tops, a.out / name, a.template, a.bases)
        report["plate"] = problems
        print("plate:", "; ".join(problems) if problems else "ok")
    (a.out / "checks.json").write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
