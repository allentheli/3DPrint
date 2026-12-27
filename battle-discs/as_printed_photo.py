"""Turn a photo of hand-coloured Flick Clash pieces back into how they came off the printer.

Allen (2026-12-14): "Make pieces in this photo into the original black and white like if the kids have not colored
them as if they just came out of the printer so people know what the printer looks like".

Plain image processing, no AI and no redrawing: the black printed lines, the white bases and the table are the
photo's own pixels. Only the areas the marker coloured, inside the tops' black lines, are changed: each coloured
pixel becomes the white plastic around it (a smooth field taken from the photo's own white pixels, so the light and
shadow carry on), and the soft edge where marker meets a black line is rebuilt as a black-to-white edge.

    python battle-discs/as_printed_photo.py <photo> <out.jpg> [--debug <debug.png>]

The photo is Allen's and never goes in git; the output goes in output/ (also not in git).
"""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np

BLACK_L, BLACK_C = 40.0, 9.0       # printed black PLA: dark and grey (dark marker red is more coloured)
WHITE_L = 70.0                     # printed white PLA is lighter than this
SEAL = 8                           # gaps in the tops' outlines up to about twice this (pixels) are closed
RIM = 3                            # pixels at the edge of a top's outline that are never changed
CLEAN_C = 3.5                      # white plastic with no marker tint: this close to the plastic's own colour
GRAIN_SIGMA, GRAIN, GRAIN_MAX = 1.5, 0.5, 5.0   # fine detail kept from the photo in the new white (marker edges are bigger)
WOOD_HUE = (55.0, 105.0)           # the table's hue range in degrees (measured: 99% of it is 72-96)


def lab_of(bgr):
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[..., 0] * 100 / 255
    a, b = lab[..., 1] - 128, lab[..., 2] - 128
    return L, a, b, np.hypot(a, b)


def blur(x, sigma):
    return cv2.GaussianBlur(x, (0, 0), sigma)


def fill_from(values, weight, sigmas):
    """Normalized convolution: each pixel gets the weighted average of `values` where `weight` is 1, nearby first.

    Starts from the widest average and blends in each nearer one where it has enough samples, smoothly, so the
    filled area shows no seams where one scale hands over to the next."""
    values = values.astype(np.float32)
    weight = weight.astype(np.float32)
    weighted = values * (weight[..., None] if values.ndim == 3 else weight)
    total = max(float(weight.sum()), 1.0)
    out = np.broadcast_to(weighted.sum((0, 1)) / total, values.shape).astype(np.float32).copy()
    for sigma in sorted(sigmas, reverse=True):
        w = blur(weight, sigma)
        v = blur(weighted, sigma)
        est = v / np.maximum(w, 1e-6)[..., None] if values.ndim == 3 else v / np.maximum(w, 1e-6)
        trust = np.clip(w / 0.25, 0, 1)
        if values.ndim == 3:
            trust = trust[..., None]
        out = out * (1 - trust) + est * trust
    return out


def disc_small(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def fill_holes(mask):
    """Fills every hole in `mask` (anything not reachable from the photo's edge)."""
    h, w = mask.shape
    flood = mask.astype(np.uint8).copy()
    pad = np.zeros((h + 2, w + 2), np.uint8)
    flood_bg = flood.copy()
    for y, x in ((0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)):
        if flood_bg[y, x] == 0:
            cv2.floodFill(flood_bg, pad, (x, y), 2)
    return mask | (flood_bg == 0)


def as_printed(bgr):
    """Returns (picture, changed mask, debug picture)."""
    L, a, b, C = lab_of(bgr)
    black = (L < BLACK_L) & (C < BLACK_C)

    # Where the tops are: their black outlines, small gaps closed, filled in.
    disc = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * SEAL + 1, 2 * SEAL + 1))
    tops = fill_holes(cv2.morphologyEx(black.astype(np.uint8), cv2.MORPH_CLOSE, disc) > 0)

    # White plastic with no marker tint: its own colour, measured on the bright plastic in the photo.
    bright = (L > 80) & (C < 8)
    aw, bw = (np.median(a[bright]), np.median(b[bright])) if bright.any() else (0.0, 0.0)
    clean = (L > WHITE_L) & (np.hypot(a - aw, b - bw) < CLEAN_C)

    # Everything inside a top's outline that is not black line was white plastic before the marker. Its outer
    # few pixels are left alone: there the closing may have reached past the outline onto the table.
    rim = tops & ~(cv2.erode(tops.astype(np.uint8), disc_small(RIM)) > 0)
    inside = tops & ~black & ~rim
    # Marker that spills past a broken outline (the wizard's hat): a colour the wooden table never has, joined
    # to a top. Paint specks on the table away from the pieces are not joined, so they stay.
    hue = np.degrees(np.arctan2(b, a))
    unwoody = ~black & ~clean & (C > 12) & ((hue < WOOD_HUE[0]) | (hue > WOOD_HUE[1]))
    n, labels = cv2.connectedComponents(unwoody.astype(np.uint8), connectivity=8)
    touching = np.unique(labels[unwoody & (cv2.dilate(tops.astype(np.uint8), disc_small(2)) > 0)])
    spill = np.isin(labels, touching[touching > 0]) & ~tops
    spill = fill_holes(spill) & ~black & ~tops        # and what the marker surrounds (the faint edge of the hat's heart)
    changed = inside | spill

    near_black = cv2.dilate(black.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0

    # The white plastic the marker sits on: light and shade from the photo's own white pixels nearby.
    img = bgr.astype(np.float32)
    plastic = clean & ~near_black
    white_field = fill_from(img, plastic, (12, 30, 80, 200))
    # Black line colour nearby, and the marker's own lightness away from the lines (for the edge blend).
    black_field = fill_from(img, black & (L < 25), (4, 12, 40))
    pure = changed & ~near_black
    L_marker = fill_from(L, pure, (4, 12, 40))
    L_black = fill_from(L, black, (4, 12, 40))
    # How much of each changed pixel is black line: 0 for pure marker, 1 for pure black.
    alpha = np.clip((L_marker - L) / np.maximum(L_marker - L_black, 5.0), 0, 1)
    alpha[~near_black] = 0
    alpha = alpha[..., None]

    # The plastic's own fine grain (print lines, sparkle) from the photo, so the new white is not too smooth.
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    grain = np.clip(gray - blur(gray, GRAIN_SIGMA), -GRAIN_MAX, GRAIN_MAX)[..., None] * GRAIN

    out = img.copy()
    blend = alpha * black_field + (1 - alpha) * (white_field + grain)
    out[changed] = blend[changed]

    debug = bgr.copy()
    debug[tops] = (debug[tops] * 0.5 + np.array([255, 0, 0]) * 0.5).astype(np.uint8)
    debug[changed] = (debug[changed] * 0.4 + np.array([0, 0, 255]) * 0.6).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8), changed, debug


# ---------------------------------------------------------------- the print files

# Allen (2026-12-14): "u need to compare it to the print files, some of them are off". The kids' acrylic markers are
# opaque: they cover printed black lines (the wizard's hat outline, the shield's dots) and add black of their own
# (filled-in eyes), so the photo alone cannot say which black was printed. Each top in the photo is matched to its
# print file and its black and white are taken from the file; the photo still gives the light, shade and grain.

CANVAS_PX_MM = 10.0                # the print files' top views are matched at this scale
RAISED = (3, 4)                    # cat_tops_3d.KIND: the hat and the wall stand up to 5 mm, so they sit a little
                                   # shifted in a photo taken at an angle: matched again on their own
MIN_FIT = 0.6                      # a top that matches worse than this is left as the plain marker removal made it
SURE_FIT = 0.9                     # a match this close needs no other print file tried


def top_views(cutouts: Path) -> dict:
    """Each cat's printed top seen from above, as cat_tops_3d.build makes it: labels (-1 outside, 0 the black
    outline, 1 white) and kinds (cat_tops_3d.KIND), cropped, at cat_tops_3d.PX * FINE pixels a mm."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import cat_tops_3d as CT
    views = {}
    for key in CT.CATS:
        labels, kinds, _, _ = CT.read_cat(cutouts, key, "two")
        if key == "princess":
            labels, kinds = CT.princess_rim(labels, kinds)
        if key == "shield":
            labels, kinds = CT.stretch_wall(labels, kinds)
        alpha = CT.refine((labels >= 0).astype(np.uint8)).astype(bool)
        labels = CT.refine(labels + 1, alpha).astype(np.int32) - 1
        kinds = CT.refine(kinds, alpha)
        ys, xs = np.nonzero(labels >= 0)
        y0, x0 = max(ys.min() - 40, 0), max(xs.min() - 40, 0)
        sl = (slice(y0, ys.max() + 40), slice(x0, xs.max() + 40))
        views[key] = dict(labels=labels[sl].astype(np.int8), kinds=kinds[sl].astype(np.uint8), px_mm=CT.PX * CT.FINE)
    return views


def _canvas(view, mask):
    f = CANVAS_PX_MM / view["px_mm"]
    return cv2.resize(mask.astype(np.float32), None, fx=f, fy=f, interpolation=cv2.INTER_AREA)


def _canvas_to_model(view):
    """3x3: canvas pixel -> print-file pixel (cv2.resize's pixel-centre convention)."""
    f = CANVAS_PX_MM / view["px_mm"]
    return np.array([[1 / f, 0, 0.5 / f - 0.5], [0, 1 / f, 0.5 / f - 0.5], [0, 0, 1]])


def _ecc(template, inp, warp, motion, sigmas, scale):
    """ECC from `warp` (template pixel -> input pixel), coarse to fine; returns (score, warp), score -1 if it fails."""
    cc = -1.0
    for sig in sigmas:
        t = blur(template, sig)
        i = blur(inp, sig * scale)
        w0 = warp[:2].copy() if motion != cv2.MOTION_HOMOGRAPHY else warp.copy()
        try:
            cc, w1 = cv2.findTransformECC(t, i, w0.astype(np.float32), motion,
                                          (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-7), None, 5)
        except cv2.error:
            return -1.0, warp
        warp = w1.astype(np.float64) if motion == cv2.MOTION_HOMOGRAPHY else np.vstack([w1, [0, 0, 1]])
    return float(cc), warp


def coarse_fit(black_half, view, box):
    """Best guesses (score, photo px a mm, turn in degrees, centre x, y) for the print file's top in the photo's patch
    `box`, searched on the photo at half size; the best few, all different."""
    H, W = black_half.shape
    can = _canvas(view, view["labels"] == 0)
    can = cv2.resize(can, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    ch, cw = can.shape
    x, y, w, h = (v / 2 for v in box)
    sil_mm2 = (view["labels"] >= 0).sum() / view["px_mm"] ** 2
    s0 = np.sqrt(w * h * 0.75 / sil_mm2)                         # half-photo px a mm, roughly
    cx, cy = x + w / 2, y + h / 2
    half = int(np.hypot(ch, cw) * 1.25 * s0 * 2 / CANVAS_PX_MM / 2) + 30
    X0, Y0, X1, Y1 = int(max(cx - half, 0)), int(max(cy - half, 0)), int(min(cx + half, W)), int(min(cy + half, H))
    region = blur(black_half[Y0:Y1, X0:X1], 1)
    cands = []
    for s in s0 * np.linspace(0.8, 1.2, 7):
        k = s * 2 / CANVAS_PX_MM                                  # canvas (half) px -> half-photo px
        side = int(np.hypot(ch, cw) * k) + 4
        if side >= min(region.shape):
            continue
        for th in range(-45, 46, 3):
            A = cv2.getRotationMatrix2D((cw / 2, ch / 2), th, k)
            A[:, 2] += side / 2 - np.array([cw / 2, ch / 2])
            tpl = blur(cv2.warpAffine(can, A, (side, side)), 1)
            _, v, _, loc = cv2.minMaxLoc(cv2.matchTemplate(region, tpl, cv2.TM_CCOEFF_NORMED))
            cands.append((v, 2 * s, th, 2 * (X0 + loc[0] + side / 2), 2 * (Y0 + loc[1] + side / 2)))
    cands.sort(reverse=True)
    starts = []
    for c in cands:
        if all(abs(c[2] - p[2]) > 6 or np.hypot(c[3] - p[3], c[4] - p[4]) > 25 for p in starts):
            starts.append(c)
        if len(starts) == 3:
            break
    return starts


def fit_top(black, view, starts):
    """Where the print file's top sits in the photo, refined from the coarse guesses: (score, homography photo
    pixel -> canvas pixel)."""
    H, W = black.shape
    can = _canvas(view, view["labels"] == 0)
    ch, cw = can.shape
    best = (-1.0, None)
    for v, s, th, px, py in starts:
        A = cv2.getRotationMatrix2D((cw / 2, ch / 2), th, s / CANVAS_PX_MM)
        A[:, 2] += np.array([px, py]) - np.array([cw / 2, ch / 2])
        warp0 = np.linalg.inv(np.vstack([A, [0, 0, 1]]))           # photo -> canvas
        # work on the patch around the top: template pixel = photo pixel - (x0, y0)
        F = np.linalg.inv(warp0)
        corners = F @ np.array([[0, 0, 1], [cw, 0, 1], [0, ch, 1], [cw, ch, 1]], float).T
        corners = corners[:2] / corners[2]
        x0, y0 = np.maximum(corners.min(1).astype(int) - 10, 0)
        x1, y1 = np.minimum(corners.max(1).astype(int) + 10, [W, H])
        T = np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1]], float)
        tpl = black[y0:y1, x0:x1]
        warp = warp0 @ T
        cc, warp = _ecc(tpl, can, warp / warp[2, 2], cv2.MOTION_AFFINE, (5, 3, 2), CANVAS_PX_MM / s)
        cc, warp = _ecc(tpl, can, warp, cv2.MOTION_HOMOGRAPHY, (3, 2, 1.5), CANVAS_PX_MM / s)
        if cc > best[0]:
            best = (cc, warp @ np.linalg.inv(T))
    return best


def fit_raised(black, view, warp):
    """The hat or wall matched again on its own (it stands taller, so it shows shifted): a canvas-space affine
    correction (canvas -> canvas), or None. Found on the photo straightened into the print file's frame."""
    part = np.isin(view["kinds"], RAISED) & (view["labels"] >= 0)
    if not part.any():
        return None
    can = _canvas(view, (view["labels"] == 0) & part)
    reach = cv2.dilate(_canvas(view, part), np.ones((9, 9), np.uint8)) > 0.05
    ch, cw = can.shape
    straight = cv2.warpPerspective(black, warp, (cw, ch), flags=cv2.INTER_LINEAR) * reach
    ys, xs = np.nonzero(reach)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    T = np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1]], float)
    cc, shift = _ecc(straight[y0:y1, x0:x1], can, T.copy(), cv2.MOTION_TRANSLATION, (3, 2, 1.5), 1.0)
    if cc < MIN_FIT:
        return None
    cc2, aff = _ecc(straight[y0:y1, x0:x1], can, shift.copy(), cv2.MOTION_AFFINE, (2, 1.5), 1.0)
    if cc2 > cc and abs(np.linalg.det(aff[:2, :2]) - 1) < 0.1:
        shift = aff
    return shift @ np.linalg.inv(T)


def paint_tops(bgr, out, views, report):
    """Each top in `out` (the marker already taken out) repainted from its print file: black where the file is
    black, white where it is white, the photo's own pixels kept wherever the photo already agrees."""
    L, a, b, C = lab_of(bgr)
    black = (L < BLACK_L) & (C < BLACK_C)
    H, W = black.shape
    disc = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * SEAL + 1, 2 * SEAL + 1))
    tops = fill_holes(cv2.morphologyEx(black.astype(np.uint8), cv2.MORPH_CLOSE, disc) > 0)
    n, _, st, _ = cv2.connectedComponentsWithStats(tops.astype(np.uint8))
    boxes = [tuple(st[i, :4]) for i in range(1, n) if st[i, 4] > 0.003 * H * W]
    blackf = black.astype(np.float32)
    half = cv2.resize(blackf, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    fits = []
    for box in boxes:
        # which print file: fitted closely in the coarse match's order until one fits for sure, the closest fit
        # wins (the coarse match alone put the wizard fifth: its hat's outline is painted over)
        guesses = sorted(((coarse_fit(half, v, box), k) for k, v in views.items()), key=lambda t: -t[0][0][0])
        cc, warp, key = -1.0, None, guesses[0][1]
        for starts, k in guesses:
            c, w = fit_top(blackf, views[k], starts)
            if c > cc:
                cc, warp, key = c, w, k
            if cc >= SURE_FIT:
                break
        if cc < MIN_FIT:
            report.append(f"a top at {box[:2]} matched no print file well (best {key}, {cc:.2f}): left as it was")
            continue
        raised = fit_raised(blackf, views[key], warp)
        fits.append((key, cc, warp, raised))
        has_raised = np.isin(views[key]["kinds"], RAISED).any()
        report.append(f"{key}: matched its print file ({cc:.2f})"
                      + ("; its hat or wall matched on its own" if raised is not None else
                         "; its hat or wall kept with the rest (no closer match)" if has_raised else ""))

    # coverage of black and of the top, from each print file, at the photo's pixels
    cov_black = np.zeros((H, W), np.float32)
    cov_top = np.zeros((H, W), np.float32)
    for key, cc, warp, raised in fits:
        v = views[key]
        lab = v["labels"]
        sig = 0.5 * v["px_mm"] / CANVAS_PX_MM * CANVAS_PX_MM / 8.0
        part = np.isin(v["kinds"], RAISED) & (lab >= 0)
        layers = [(lab >= 0, warp)] if raised is None else [(~part, warp), (part, raised @ warp)]
        for which, w in layers:
            if not which.any():
                continue
            m = _canvas_to_model(v) @ w                               # photo pixel -> print-file pixel
            sil = cv2.warpPerspective(blur(((lab >= 0) & which).astype(np.float32), sig), m, (W, H),
                                      flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
            blk = cv2.warpPerspective(blur(((lab == 0) & which).astype(np.float32), sig), m, (W, H),
                                      flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
            # the raised part lies over what is behind it
            cov_black = cov_black * (1 - sil) + blk
            cov_top = np.maximum(cov_top, sil)
    fb = np.clip(cov_black / np.maximum(cov_top, 1e-6), 0, 1)       # share of the top that is black, per pixel

    bright = (L > 80) & (C < 8)
    aw, bw = (np.median(a[bright]), np.median(b[bright])) if bright.any() else (0.0, 0.0)
    clean = (L > WHITE_L) & (np.hypot(a - aw, b - bw) < CLEAN_C)
    print_black, print_white = fb > 0.9, (fb < 0.1) & (cov_top > 0.9)
    img = bgr.astype(np.float32)
    near_black = cv2.dilate(black.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    white_field = fill_from(img, clean & ~near_black & ~(cov_top > 0.1) | (clean & print_white & ~near_black),
                            (12, 30, 80, 200))
    black_field = fill_from(img, black & (L < 25) & ~(print_white & (cov_top > 0.5)), (4, 12, 40))
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    grain = np.clip(gray - blur(gray, GRAIN_SIGMA), -GRAIN_MAX, GRAIN_MAX)[..., None] * GRAIN
    made = fb[..., None] * (black_field + grain) + (1 - fb[..., None]) * (white_field + grain)
    # keep the photo where it already shows what was printed (its real highlights and texture)
    agree = (print_black & black) | (print_white & clean)
    keep = blur(cv2.erode(agree.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), 0.8)[..., None]
    top = keep * img + (1 - keep) * made
    t = cov_top[..., None]
    result = t * top + (1 - t) * out.astype(np.float32)
    return np.clip(result, 0, 255).astype(np.uint8), cov_top > 0.5, fb


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("photo", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--debug", type=Path)
    ap.add_argument("--cutouts", type=Path, default=Path(__file__).resolve().parent.parent / "output/battle-discs/cat-tops",
                    help="the folder cat_tops.py wrote: the tops' print files are built from it")
    ap.add_argument("--photo-only", action="store_true", help="do not match the tops to their print files")
    args = ap.parse_args()
    bgr = cv2.imread(str(args.photo))
    if bgr is None:
        raise SystemExit(f"cannot read {args.photo}")
    out, coloured, debug = as_printed(bgr)
    if not args.photo_only:
        report = []
        out, on_tops, fb = paint_tops(bgr, out, top_views(args.cutouts), report)
        print("\n".join(report))
        if args.debug:
            debug = bgr.copy()
            debug[on_tops & (fb > 0.5)] = (0, 0, 255)
            debug[on_tops & (fb <= 0.5)] = (255, 200, 0)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(args.out), out, [cv2.IMWRITE_JPEG_QUALITY, 93])
    if args.debug:
        cv2.imwrite(str(args.debug), debug)
    print(f"wrote {args.out}: {coloured.sum() / coloured.size:.1%} of the photo was marker colour, now white plastic")


if __name__ == "__main__":
    main()
