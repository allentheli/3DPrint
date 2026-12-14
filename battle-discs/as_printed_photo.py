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


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("photo", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--debug", type=Path)
    args = ap.parse_args()
    bgr = cv2.imread(str(args.photo))
    if bgr is None:
        raise SystemExit(f"cannot read {args.photo}")
    out, coloured, debug = as_printed(bgr)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(args.out), out, [cv2.IMWRITE_JPEG_QUALITY, 93])
    if args.debug:
        cv2.imwrite(str(args.debug), debug)
    print(f"wrote {args.out}: {coloured.sum() / coloured.size:.1%} of the photo was marker colour, now white plastic")


if __name__ == "__main__":
    main()
