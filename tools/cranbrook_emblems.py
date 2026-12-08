"""The three Cranbrook Kingswood emblems as flat shapes for inlays (Allen, 2026-12-05: "I like the archer on one side and
the kingswood crowned tree on the other and the letter C overlap with K in the middle").

Traced from pictures, never redrawn by hand or generated: every outline comes from a photo's own pixels.

- CK: Allen's own image of the school's CK monogram (`ck-logo-allen.png`, a navy C under a green K). Each pixel goes to
  the nearest of the image's three colors (white, navy, green); the C is what is navy, the K what is green.
- The archer: the school's photo of the Cranbrook Alumni Association's bronze archer plaque (schools.cranbrook.edu,
  news item 508017, the 752 x 500 "zoom" copy). The kneeling figure is cut out with OpenCV's GrabCut (seeded by how much
  brighter and more golden than the dark plaque each spot is). The plaque's thin lines are too faint to cut out, so
  they are laid over the photo where they are, as lines: the bow is the circle through its two tips and its top,
  the strings run from the tips to the drawing hand, the arrow up the raised arm, the ground line across the plaque.
  The plaque's own round edge is the medallion's ring.
- The Kingswood tree: the school's photo of the bronze crowned-tree sculpture, front on (news item 522580). GrabCut
  again, then the light wall behind showing between the branches is taken out, and the tree is cut off where its
  trunk meets the round base. The crown is its own shape (gold): the photo's lit right half, mirrored (the left half is
  in shadow), plus the fleur-de-lis' diamond tip, which is too thin to cut out by color, laid over it where it is.

Everything is cleaned so no line or gap is under about 0.5 mm (`clean`). The photos are in `photos/cranbrook-logo/`,
never in git (the school's pictures).
"""

from __future__ import annotations

import math
from pathlib import Path

import cv2
import manifold3d as m3d
import numpy as np

M, CS = m3d.Manifold, m3d.CrossSection
ROUND = m3d.JoinType.Round
ROOT = Path(__file__).resolve().parent.parent
PHOTOS = ROOT / "photos" / "cranbrook-logo"
CK_IMAGE = PHOTOS / "ck-logo-allen.png"
ARCHER_IMAGE = PHOTOS / "zoom-508017_415160.jpg"
TREE_IMAGE = PHOTOS / "zoom-522580_432082.jpg"

# Read on the archer photo (its own pixels, 752 x 500): the plaque's round edge, the bow (its two tips and its top, where
# the raised fist holds it), the drawing hand at the chest where both strings and the arrow meet, the ground line.
ARCHER = dict(centre=(373.0, 239.0), r=201.0, bow=((210.0, 140.0), (372.0, 47.0), (543.0, 150.0)),
              nock=(370.0, 228.0), arrow_top=(372.0, 52.0), ground_y=370.0, box=(250, 40, 480, 372),
              fist=(372.0, 402.0, 66.0),   # the raised fist, x from, x to, its bottom
              # The kneeling leg (Allen, 2026-12-08: it "looks kind of weird", then "the thigh and calf [are] morphed
              # together making it look too thick"): GrabCut took the shaded calf for plaque and cut a square notch.
              # Read on the photo zoomed 5x and 8x: in this box it is all leg except the sliver of plaque between the
              # back of the thigh (upper edge, the hamstring's dark line) and the calf lying on the ground (lower edge,
              # just above the bright line along the calf's top), from under the buttock to its point at the knee.
              kneel_box=(375.0, 316.0, 453.0, 369.0),
              kneel_gap=((367.0, 355.5), (380.0, 348.5), (391.0, 342.0), (400.0, 337.5), (410.0, 333.0), (420.0, 327.0),
                         (430.0, 321.5), (437.5, 318.0), (446.0, 316.5), (453.5, 316.0), (453.5, 348.0), (450.0, 351.0),
                         (447.5, 354.0), (440.0, 352.5), (430.0, 350.0), (420.0, 348.0), (410.0, 346.0), (400.0, 344.6),
                         (391.0, 346.5), (380.0, 351.5), (368.0, 357.0)),
              # The creases (`relief_lines`) that read badly at 86 mm (Allen, 2026-12-08: "make sure both arms are clear
              # and the bow line looks better"), boxes x0, y0, x1, y1 holding a stroke's middle: two little marks on the
              # raised forearm (they split it like a second arm), the lumpy double band where the bowstring crosses the
              # chest, the short tick by the drawing hand. In their place, read on the photo zoomed 6x: the bowstring cut
              # straight across the body (from the nock toward its tip, like the gold string outside), and the drawing
              # fist's right edge, the dark line between it and the chest, from under the string to the thigh.
              drop_creases=((380.0, 55.0, 410.0, 100.0), (370.0, 190.0, 450.0, 232.0), (366.0, 238.0, 378.0, 262.0)),
              fist_edge=((371.5, 233.0), (373.8, 238.0), (375.0, 245.0), (374.6, 252.0), (373.4, 258.0), (372.6, 261.5)))
# Read on the tree photo (451 x 500): the tree's axis (the fleur-de-lis' tip), where the trunk meets the base, the
# crown's box, the fleur-de-lis diamond (top, widest, bottom), and the ring round it all, the same proportions as the
# archer's (its ground line 0.652 of the radius below the middle).
TREE = dict(axis=223.0, ground_y=381.0, crown_box=(128, 231, 318, 320), r=250.0,
            diamond=((223.0, 236.5), (8.0, 250.5), 266.0), trunk_fill_below=300.0, crown_back=(253, 231, 318, 256))


def mask_cs(mask: np.ndarray, k: float, eps: float = 0.8, min_area: float = 0.0) -> CS:
    """A 0/255 mask drawn k times the source picture's size, as a shape in source pixels, y up (rows go down). Pieces
    and holes under min_area (source pixels squared) are left out."""
    m = (cv2.GaussianBlur(mask, (0, 0), 0.8 * k) > 127).astype(np.uint8)
    contours, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    polys = []
    for c in contours:
        if abs(cv2.contourArea(c)) / (k * k) < min_area:
            continue
        c = cv2.approxPolyDP(c, eps * k / 3, True)
        if len(c) >= 3:
            p = c[:, 0, :].astype(float) / k
            polys.append(np.stack([p[:, 0], -p[:, 1]], 1))
    return CS(polys, m3d.FillRule.EvenOdd)


def clean(cs: CS, r: float = 0.25) -> CS:
    """No gap and no line thinner than 2r (mm): a closing then an opening."""
    return cs.offset(r, ROUND).offset(-2 * r, ROUND).offset(r, ROUND)


def drop_specks(cs: CS, min_area: float) -> CS:
    """Without the pieces smaller than min_area (a boolean leaves hairline slivers along shared edges, and those break
    a later offset)."""
    keep = [q for q in cs.decompose() if q.area() >= min_area]
    return CS.batch_boolean(keep, m3d.OpType.Add) if keep else CS()


def biggest(mask: np.ndarray) -> np.ndarray:
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask)
    out = np.zeros_like(mask)
    if n > 1:
        out[lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))] = 255
    return out


def stroke(a, b, w: float) -> CS:
    """A line w wide with round ends from a to b."""
    return CS.hull_points([(a[0] + w / 2 * math.cos(t), a[1] + w / 2 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24)] +
                          [(b[0] + w / 2 * math.cos(t), b[1] + w / 2 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24)])


def circle_through(p1, p2, p3) -> tuple[np.ndarray, float]:
    (x1, y1), (x2, y2), (x3, y3) = p1, p2, p3
    d = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    ux = ((x1 * x1 + y1 * y1) * (y2 - y3) + (x2 * x2 + y2 * y2) * (y3 - y1) + (x3 * x3 + y3 * y3) * (y1 - y2)) / d
    uy = ((x1 * x1 + y1 * y1) * (x3 - x2) + (x2 * x2 + y2 * y2) * (x1 - x3) + (x3 * x3 + y3 * y3) * (x2 - x1)) / d
    c = np.array([ux, uy])
    return c, float(np.linalg.norm(np.asarray(p1) - c))


# ----------------------------------------------------------------------------------------------------------- CK

def ck(height: float, path: Path = CK_IMAGE) -> dict[str, CS]:
    """{'C', 'K'}: the monogram `height` mm tall, centred on the origin. The K lies over the C, as in the logo."""
    im = cv2.imread(str(path))
    assert im is not None, f"can't read {path}"
    cv2.setRNGSeed(1)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5)
    _, _, cen = cv2.kmeans(im.reshape(-1, 3).astype(np.float32), 3, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    white = int(np.argmax(cen.sum(1)))
    rest = [i for i in range(3) if i != white]
    green = max(rest, key=lambda i: cen[i][1] - cen[i][0])      # BGR: more green than blue
    navy = [i for i in rest if i != green][0]
    k = 4
    big = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC).astype(np.float32)
    d = np.stack([((big - c) ** 2).sum(-1) for c in cen], -1)
    lab = d.argmin(-1)
    ker = np.ones((5, 5), np.uint8)
    shapes = {}
    for name, i in (("C", navy), ("K", green)):
        m = (lab == i).astype(np.uint8) * 255
        m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, ker), cv2.MORPH_CLOSE, ker)
        shapes[name] = mask_cs(m, k, min_area=40.0)
    # Where they meet, anti-aliased edge pixels can read as white: close those slivers into the C.
    both = (shapes["C"] + shapes["K"]).offset(1.5, ROUND).offset(-1.5, ROUND)
    shapes["C"] = drop_specks(both - shapes["K"], 4.0)
    b = (shapes["C"] + shapes["K"]).bounds()
    s = height / (b[3] - b[1])
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    return {n: clean(v.translate([-cx, -cy]).scale([s, s])) for n, v in shapes.items()}


# ----------------------------------------------------------------------------------------------------------- archer

def relief_lines(big: np.ndarray, fg: np.ndarray, k: int, band: float = 14.0, lo: float = 80.0, hi: float = 94.0,
                 min_len: int = 40, max_wiggle: float = 1.6) -> np.ndarray:
    """The plaque's own modelling inside the figure, as thin centre lines (a 0/1 mask the size of `big`): the dark
    creases of the bronze relief (where the front thigh lies over the back leg, the shoulder, the drawing hand, the
    string across the chest, the ear). Found as dark ridges in the photo's lightness (the Sato filter, 2-4 px at k
    times the photo), kept with a hysteresis threshold (a crease is kept where part of it is among the darkest `hi`
    percent and the rest among the `lo` percent), thinned to centre lines, short bits under `min_len` px dropped.
    Nothing within `band` px of the figure's edge (there the edge itself is the line). Only single strokes are kept:
    a crease whose length is over `max_wiggle` times its longer side is a knot of little marks (the face, the ear,
    the knuckles), which at gift-box size print as blotches."""
    from skimage.filters import apply_hysteresis_threshold, sato
    from skimage.morphology import remove_small_objects, skeletonize
    light = cv2.cvtColor(big, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32) / 255
    r = sato(light, sigmas=[2, 3, 4], black_ridges=True)
    dist = cv2.distanceTransform((fg > 0).astype(np.uint8), cv2.DIST_L2, 5)
    vals = r[dist > 4]
    m = apply_hysteresis_threshold(np.where(dist > band, r, 0), np.percentile(vals, lo), np.percentile(vals, hi))
    sk = remove_small_objects(skeletonize(m), max_size=min_len - 1, connectivity=2).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(sk, connectivity=8)
    keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] <= max_wiggle * max(st[i, cv2.CC_STAT_WIDTH], st[i, cv2.CC_STAT_HEIGHT])]
    return np.isin(lab, keep).astype(np.uint8)


def stroke_paths(sk: np.ndarray, sigma: float) -> list[np.ndarray]:
    """Each piece of a thinned line mask as one stroke: the longest path through it (spurs left out), its points
    (row, column) blurred along its length (a Gaussian, `sigma` px), so it reads as one smooth line."""
    from collections import deque
    from scipy.ndimage import gaussian_filter1d
    n, lab = cv2.connectedComponents(sk, connectivity=8)
    steps = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
    paths = []
    for i in range(1, n):
        pts = set(zip(*np.nonzero(lab == i)))

        def far(start):
            par, q, last = {start: None}, deque([start]), start
            while q:
                last = q.popleft()
                for dy, dx in steps:
                    nb = (last[0] + dy, last[1] + dx)
                    if nb in pts and nb not in par:
                        par[nb] = last
                        q.append(nb)
            return last, par

        a, _ = far(min(pts))
        b, par = far(a)
        path = [b]
        while par[path[-1]] is not None:
            path.append(par[path[-1]])
        path = np.array(path, float)
        if len(path) > 4:
            path = np.stack([gaussian_filter1d(path[:, 0], sigma, mode="nearest"),
                             gaussian_filter1d(path[:, 1], sigma, mode="nearest")], 1)
        paths.append(path)
    return paths


def archer(diameter: float, ring_w: float = 1.4, path: Path = ARCHER_IMAGE, detail_w: float = 0.0,
           bow_w: tuple[float, float] = (0.9, 1.8)) -> dict[str, CS]:
    """{'figure', 'lines', 'ring', 'exergue'}: the archer medallion `diameter` mm across (outside its ring), centred on
    the origin. `exergue` is the space under the ground line, for a word. With `detail_w` > 0 also 'details': the
    relief's creases inside the figure (`relief_lines`) as lines that wide (mm)."""
    A = ARCHER
    im = cv2.imread(str(path))
    assert im is not None, f"can't read {path}"
    cv2.setRNGSeed(1)
    k = 3
    big = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    mask = np.full(big.shape[:2], cv2.GC_BGD, np.uint8)
    x0, y0, x1, y1 = A["box"]
    mask[k * y0:k * y1, k * x0:k * x1] = cv2.GC_PR_BGD
    lab = cv2.cvtColor(big, cv2.COLOR_BGR2LAB).astype(np.float32)
    bgL = cv2.medianBlur(lab[..., 0].astype(np.uint8), 151).astype(np.float32)
    bgB = cv2.medianBlur(lab[..., 2].astype(np.uint8), 151).astype(np.float32)
    score = (lab[..., 0] - bgL) / 18 + (lab[..., 2] - bgB) / 5     # brighter and more golden than the plaque round it
    mask[(mask == cv2.GC_PR_BGD) & (score > 0.5)] = cv2.GC_PR_FGD
    mask[(mask == cv2.GC_PR_FGD) & (score > 1.4)] = cv2.GC_FGD
    cv2.grabCut(big, mask, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    fg = np.isin(mask, [cv2.GC_FGD, cv2.GC_PR_FGD]).astype(np.uint8) * 255
    # Above the fist GrabCut also takes in a ragged piece of the bow and the plaque's top; the bow is drawn as a line
    # below instead. The opening takes off the thin string and arrow lines it caught (drawn below as well).
    fx0, fx1, fy = A["fist"]
    fg[:int(k * fy), :int(k * fx0)] = 0
    fg[:int(k * fy), int(k * fx1):] = 0
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    bx0, by0, bx1, by1 = A["kneel_box"]
    fg[int(k * by0):int(k * by1), int(k * bx0):int(k * bx1)] = 255
    cv2.fillPoly(fg, [np.round(np.array(A["kneel_gap"]) * k).astype(np.int32)], 0)
    fig_px = mask_cs(biggest(fg), k, min_area=30.0)
    # Pixels to mm: the plaque's edge just inside the ring.
    cx, cy = A["centre"]
    r_in = diameter / 2 - ring_w
    s = (r_in - 0.5) / A["r"]
    mm = lambda p: ((p[0] - cx) * s, -(p[1] - cy) * s)
    figure = fig_px.translate([-cx, cy]).scale([s, s])
    figure = figure - CS.square([diameter, diameter], True).translate([0, -diameter / 2 - (A["ground_y"] - cy) * s])
    # The bow: tapered from bow_w[1] mm where the fist holds it to bow_w[0] mm at its tips (1.8 and 0.9 on the medallion).
    (l, top, rt) = [np.array(mm(p)) for p in A["bow"]]
    c, R = circle_through(l, top, rt)
    a0, a1 = math.atan2(*(l - c)[::-1]), math.atan2(*(rt - c)[::-1])
    if a1 > a0:
        a1 -= 2 * math.pi
    ts = np.linspace(0, 1, 80)
    w = lambda t: bow_w[0] + (bow_w[1] - bow_w[0]) * math.sin(math.pi * t)
    outer = [(c[0] + (R + w(t) / 2) * math.cos(a0 + (a1 - a0) * t), c[1] + (R + w(t) / 2) * math.sin(a0 + (a1 - a0) * t)) for t in ts]
    inner = [(c[0] + (R - w(t) / 2) * math.cos(a0 + (a1 - a0) * t), c[1] + (R - w(t) / 2) * math.sin(a0 + (a1 - a0) * t)) for t in ts]
    bow = CS([outer + inner[::-1]], m3d.FillRule.EvenOdd)      # (drawn clockwise)
    nock = mm(A["nock"])
    lines = [bow, stroke(l, nock, 0.8), stroke(rt, nock, 0.8), stroke(mm(A["arrow_top"]), nock, 0.8)]
    gy = -(A["ground_y"] - cy) * s
    disc = CS.circle(r_in, 192)
    lines.append(CS.square([diameter, 1.0]).translate([-diameter / 2, gy - 1.0]) ^ disc)
    lines = CS.batch_boolean(lines, m3d.OpType.Add) ^ disc
    ring = CS.circle(diameter / 2, 192) - disc
    exergue = disc ^ CS.square([diameter, diameter]).translate([-diameter / 2, gy - 1.0 - diameter])
    gap = CS([np.array([mm(q) for q in A["kneel_gap"]])], m3d.FillRule.EvenOdd)
    out = dict(figure=clean(figure), lines=lines, ring=ring, exergue=exergue, kneel_gap=gap)
    if detail_w > 0:
        body = biggest(fg)
        body[int(k * A["ground_y"]):] = 0
        sk = relief_lines(big, body, k)
        px_mm = k / s                                       # pixels of `big` per mm
        m = np.zeros_like(sk)
        from scipy.ndimage import gaussian_filter1d
        thick = max(3, int(round(detail_w * px_mm)))
        drop = lambda q: any(x0 <= q[1] <= x1 and y0 <= q[0] <= y1 for x0, y0, x1, y1 in A["drop_creases"])
        paths = [p for p in stroke_paths(sk, 0.9 * px_mm) if not drop(p.mean(0) / k)]
        # The bowstring across the body and the fist's edge, as (row, col) in `big`'s pixels; the string runs on past
        # the figure (cut off at its edge later), the fist's edge is smoothed through its points.
        (nx, ny), (tx, ty) = A["nock"], A["bow"][2]
        paths.append(np.array([[ny, nx], [ty, tx]]) * k)
        f = np.array(A["fist_edge"])[:, ::-1] * k
        u = np.linspace(0, len(f) - 1, 60)
        f = np.stack([np.interp(u, np.arange(len(f)), f[:, 0]), np.interp(u, np.arange(len(f)), f[:, 1])], 1)
        paths.append(np.stack([gaussian_filter1d(f[:, i], 4, mode="nearest") for i in (0, 1)], 1))
        for path in paths:
            pts = np.round(path[:, ::-1] * 16).astype(np.int32)
            cv2.polylines(m, [pts], False, 255, thickness=thick, lineType=cv2.LINE_AA, shift=4)
        out["details"] = clean(mask_cs(m, k, eps=0.5).translate([-cx, cy]).scale([s, s]), 0.15)
    return out


def smooth(cs: CS, sigma: float, step: float = 0.25) -> CS:
    """Every contour resampled every `step` mm and blurred along its length (a Gaussian, `sigma` mm): takes out the
    photo's pixel wobble, which shows when a traced shape is drawn as a thin outline. Short contours stay as they are."""
    polys = []
    for p in cs.to_polygons():
        p = np.asarray(p)
        q = np.vstack([p, p[:1]])
        seg = np.linalg.norm(np.diff(q, axis=0), axis=1)
        length = seg.sum()
        if length < 8 * sigma:
            polys.append(p)
            continue
        s = np.concatenate([[0.0], np.cumsum(seg)])
        t = np.arange(0.0, length, step)
        x, y = np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])
        n = int(3 * sigma / step)
        k = np.exp(-0.5 * (np.arange(-n, n + 1) * step / sigma) ** 2)
        k /= k.sum()
        wrap = lambda v: np.concatenate([v[-n:], v, v[:n]])
        polys.append(np.stack([np.convolve(wrap(x), k, "valid"), np.convolve(wrap(y), k, "valid")], 1))
    return CS(polys, m3d.FillRule.EvenOdd).simplify(0.01)


def archer_art(height: float, style: str = "outline", w: float = 1.0, detail_w: float = 0.8,
               sigma: float = 1.5, bow_w: tuple[float, float] = (1.0, 2.3)) -> CS:
    """The archer alone, no ring, about `height` mm from the ground line to the bow's top, centred on the origin, as one
    shape in one color:

    - "outline" (Allen, 2026-12-07: "just have the outline of the archer"): the figure's outline `w` wide;
    - "drawing": the outline plus the relief's creases inside it (`relief_lines`), `detail_w` wide;
    - "solid" (Allen, 2026-12-08: "make it better? it doesnt need to be just the outline"): the figure filled, the
      creases cut out of it as lines of the lid's color, like a struck medal.

    Always the bow and strings as on the medallion (stopping at the figure) and the ground line with square ends. The
    figure's edge is smoothed (`smooth`, `sigma` mm) and carried down into the ground line, so the feet stand on it. The
    bow is a little bolder than on the medallion (`bow_w`, tips and grip, mm; Allen, 2026-12-08: "the bow line looks
    better"), so it reads apart from its 0.8 mm strings."""
    a0 = archer(100.0, bow_w=bow_w)
    b0 = (a0["figure"] + a0["lines"]).bounds()
    a = archer(100.0 * height / (b0[3] - b0[1]), detail_w=detail_w if style != "outline" else 0.0, bow_w=bow_w)
    fig, gy = a["figure"], a["figure"].bounds()[1]           # the figure is cut off at the ground line's top
    # Carried 4 mm down past the ground before smoothing (so the feet's corners stay square), cut back after.
    foot = fig ^ CS.square([400, 0.5]).translate([-200, gy])
    fig = fig + CS.batch_boolean([foot.translate([0, -0.25 * i]) for i in range(1, 17)], m3d.OpType.Add)
    fig = smooth(fig, sigma) ^ CS.square([400, 400]).translate([-200, gy])
    # The smoothing closes the thin end of the sliver between the kneeling thigh and calf: cut it again, at least
    # 0.6 mm wide, so the two stay apart to the knee.
    fig = drop_specks(fig - a["kneel_gap"].offset(0.3, ROUND), 1.0)
    band = CS.square([400, 1.02]).translate([-200, gy - 1.01])
    gb = (a["lines"] ^ band).bounds()                        # the ground line: as long as on the medallion, square ends
    ground = CS.square([gb[2] - gb[0], 1.0]).translate([gb[0], gy - 1.0])
    strings = a["lines"] - band
    if style == "solid":
        details = smooth(a["details"], 0.4) ^ fig.offset(-0.6, ROUND)    # at least 0.6 mm of gold round each line
        out = clean(fig - details, 0.3) + (strings - fig) + ground
        out = clean(out, 0.2)
    else:
        inner = fig.offset(-w, ROUND)
        sole = inner ^ CS.square([400, 0.5]).translate([-200, gy + w])   # the inside's bottom, carried down through the line
        inner = inner + CS.batch_boolean([sole.translate([0, -0.25 * i]) for i in range(1, int((w + 0.6) / 0.25) + 1)],
                                         m3d.OpType.Add)
        out = (fig - inner) + (strings - inner) + ground
        if style == "drawing":
            out = out + (smooth(a["details"], 0.4) ^ inner)
        out = clean(out, 0.2)
    b = out.bounds()
    return out.translate([-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2])


def archer_outline(height: float, w: float = 1.0, sigma: float = 1.5) -> CS:
    return archer_art(height, "outline", w=w, sigma=sigma)


# ----------------------------------------------------------------------------------------------------------- tree

def tree_masks(path: Path = TREE_IMAGE, k: int = 3) -> tuple[np.ndarray, np.ndarray]:
    """(tree, crown) masks, k times the photo's size."""
    T = TREE
    im = cv2.imread(str(path))
    assert im is not None, f"can't read {path}"
    cv2.setRNGSeed(1)
    big = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    mask = np.full(big.shape[:2], cv2.GC_BGD, np.uint8)
    mask[k * 5:k * 495, k * 40:k * 420] = cv2.GC_PR_BGD
    lab0 = cv2.cvtColor(big, cv2.COLOR_BGR2LAB).astype(np.float32)
    mask[(mask == cv2.GC_PR_BGD) & (lab0[..., 0] < 120)] = cv2.GC_PR_FGD
    mask[(mask == cv2.GC_PR_FGD) & (lab0[..., 0] < 80)] = cv2.GC_FGD
    cv2.grabCut(big, mask, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
    fg = np.isin(mask, [cv2.GC_FGD, cv2.GC_PR_FGD]).astype(np.uint8) * 255
    fg = biggest(cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)))
    # The light wall showing between the branches (GrabCut fills some of those gaps in).
    lab = cv2.cvtColor(cv2.GaussianBlur(big, (0, 0), 1.5), cv2.COLOR_BGR2LAB).astype(np.float32)
    L, A_, B = lab[..., 0], lab[..., 1], lab[..., 2]
    wall = (L > 145) & (np.abs(A_ - 131) < 6) & (np.abs(B - 131) < 8)
    tree = ((fg > 0) & ~wall).astype(np.uint8) * 255
    tree = cv2.morphologyEx(cv2.morphologyEx(tree, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)),
                            cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    tree = biggest(tree)
    # Fill the canopy's small dark pockets, and every hole from the crown down (the trunk's bright highlight reads as
    # wall); keep the big gaps between the branches.
    n, lab2, st, cen = cv2.connectedComponentsWithStats(255 - tree)
    for j in range(1, n):
        if (st[j, cv2.CC_STAT_AREA] < 1500 * k * k / 9 or cen[j][1] > k * T["trunk_fill_below"]
                or abs(cen[j][0] - k * T["axis"]) < k * 12):                      # the trunk's highlight up the middle
            if st[j, cv2.CC_STAT_LEFT] > 0 and st[j, cv2.CC_STAT_TOP] > 0:     # not the outside
                tree[lab2 == j] = 255
    tree[k * int(T["ground_y"]):, :] = 0
    tree = biggest(tree)
    # The crown: gold-lit (bright and yellow) pixels in its box, right half only, mirrored about the tree's axis.
    cx = T["axis"]
    x0, y0, x1, y1 = T["crown_box"]
    box = np.zeros(L.shape, bool)
    box[k * y0:k * y1, int(k * cx):k * x1] = True
    lab = cv2.cvtColor(cv2.GaussianBlur(big, (0, 0), 1.2), cv2.COLOR_BGR2LAB).astype(np.float32)
    cr = (box & (lab[..., 0] > 85) & (lab[..., 2] > 136)).astype(np.uint8) * 255
    cr[:k * 236, int(k * (cx - 14)):int(k * (cx + 14))] = 0                    # above the fleur's tip: the trunk
    cr = cv2.morphologyEx(cr, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    cr = biggest(cv2.morphologyEx(cr, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)))
    # The crown's back point rising behind its right corner is in shadow: take it from the tree's own outline there.
    bx0, by0, bx1, by1 = T["crown_back"]
    back = np.zeros_like(cr)
    back[k * by0:k * by1, k * bx0:k * bx1] = tree[k * by0:k * by1, k * bx0:k * bx1]
    cr = biggest(cv2.morphologyEx(np.maximum(cr, back), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)))
    ax = int(round(k * cx))
    full = cr.copy()
    for x in range(ax, min(cr.shape[1], 2 * ax)):
        full[:, 2 * ax - x - 1] = np.maximum(full[:, 2 * ax - x - 1], cr[:, x])
    return tree, full


def tree(diameter: float, ring_w: float = 1.4, path: Path = TREE_IMAGE) -> dict[str, CS]:
    """{'tree', 'crown', 'lines', 'ring', 'exergue'}: the Kingswood tree medallion, laid out like the archer's."""
    T = TREE
    k = 3
    tm, cm = tree_masks(path, k)
    tree_px, crown_px = mask_cs(tm, k, min_area=20.0), mask_cs(cm, k, min_area=20.0)
    (dx, dy), (hw, wy), by = T["diamond"]
    diamond = CS([[(dx, -dy), (dx + hw, -wy), (dx, -by), (dx - hw, -wy)]])
    crown_px = crown_px + diamond
    cy = T["ground_y"] - (ARCHER["ground_y"] - ARCHER["centre"][1]) / ARCHER["r"] * T["r"]    # same layout as the archer
    cx = T["axis"]
    r_in = diameter / 2 - ring_w
    s = (r_in - 0.5) / T["r"]
    to_mm = lambda cs: cs.translate([-cx, cy]).scale([s, s])
    tr, crn = to_mm(tree_px), to_mm(crown_px)
    gy = -(T["ground_y"] - cy) * s
    disc = CS.circle(r_in, 192)
    lines = CS.square([diameter, 1.0]).translate([-diameter / 2, gy - 1.0]) ^ disc
    ring = CS.circle(diameter / 2, 192) - disc
    exergue = disc ^ CS.square([diameter, diameter]).translate([-diameter / 2, gy - 1.0 - diameter])
    crn = clean(crn)
    return dict(tree=clean(tr - crn) ^ disc, crown=crn ^ disc, lines=lines, ring=ring, exergue=exergue)


def preview(shapes: dict[str, CS], colors: dict[str, tuple], path: Path, px_mm: float = 12.0) -> None:
    """A flat picture of the shapes (for checking against the photos)."""
    b = CS.batch_boolean(list(shapes.values()), m3d.OpType.Add).bounds()
    W, H = int((b[2] - b[0]) * px_mm) + 40, int((b[3] - b[1]) * px_mm) + 40
    img = np.full((H, W, 3), 255, np.uint8)
    for name, cs in shapes.items():
        polys = [np.round(np.stack([(np.asarray(p)[:, 0] - b[0]) * px_mm + 20, (b[3] - np.asarray(p)[:, 1]) * px_mm + 20], 1)).astype(np.int32)
                 for p in cs.to_polygons()]
        acc = np.zeros((H, W), np.uint8)         # even-odd: each contour flips the pixels inside it
        for p in polys:
            one = np.zeros((H, W), np.uint8)
            cv2.fillPoly(one, [p], 1)
            acc ^= one
        img[acc > 0] = colors.get(name, (0, 0, 0))[::-1]
    cv2.imwrite(str(path), img)
