"""A tall phone photo as a 4:3 landscape cover (Allen, 2026-12-05: "make this 4:3 and nice", his lit Taipei 101 for
MakerWorld, whose covers are 4:3 and whose app crops them to a square in the middle).

Only Allen's own photo is used, and the subject keeps its real colours; nothing is drawn or generated. The chosen
part of the photo (`--rows`, `--cols`: leave out an outlet or a door edge) stays sharp in the middle. The sides are
continued from the photo's own edge colours, row by row (a cord or a thin bright line in the edge is painted out
first so it does not streak), softly blurred like a shallow depth of field, with a little grain. A vignette round
the subject darkens the corners (good for a night light), and a touch of contrast. The output has no EXIF (no date,
phone or place).

    python -I tools/cover_4x3.py <photo> <out.jpg> --rows 30 1290 --cols 112 932 --center 522 700 [--width 1600]

`--center` is the subject's middle in the photo's pixels (after turning it upright), so the vignette is lightest
there; keep the subject inside the middle square of the result (the app's crop).
"""

from __future__ import annotations

import argparse

import cv2
import numpy as np
from PIL import Image, ImageOps


def cover(photo: np.ndarray, rows: tuple[int, int], cols: tuple[int, int], center: tuple[int, int],
          width: int = 1600, feather: int = 140, band: int = 60) -> np.ndarray:
    im = photo.astype(np.float32) / 255.0
    y0, y1 = rows
    xa, xb = cols
    h = y1 - y0
    w = round(h * 4 / 3)
    crop = im[y0:y1, xa:xb]
    cw = xb - xa
    if cw > w:
        raise SystemExit(f"the kept columns ({cw} px) are wider than 4:3 of the kept rows ({w} px)")
    left = (w - cw) // 2

    # The edge bands without cords: thin bright lines (white top-hat) painted out before their colours are carried.
    u8 = (crop * 255).astype(np.uint8)
    grey = cv2.cvtColor(u8, cv2.COLOR_BGR2GRAY)
    tophat = cv2.morphologyEx(grey, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    thin = (tophat > 25).astype(np.uint8)
    thin[:, band + 20:cw - band - 20] = 0
    thin = cv2.dilate(thin, np.ones((9, 9), np.uint8))
    clean = cv2.inpaint(u8, thin, 9, cv2.INPAINT_TELEA).astype(np.float32) / 255.0

    def edge(colours: np.ndarray) -> np.ndarray:
        # one colour per row, without thin bright rows (a table edge's sheen) that would stretch into lines
        c = (np.clip(colours, 0, 1)[:, None, :] * 255).astype(np.uint8)
        return cv2.medianBlur(c, 31)[:, 0, :].astype(np.float32) / 255.0

    bg = np.zeros((h, w, 3), np.float32)
    bg[:, :left] = edge(np.median(clean[:, :band], axis=1))[:, None, :]
    bg[:, left + cw:] = edge(np.median(clean[:, -band:], axis=1))[:, None, :]
    bg[:, left:left + cw] = clean
    bg = cv2.GaussianBlur(bg, (0, 0), sigmaX=36, sigmaY=14)
    bg += np.random.default_rng(1).normal(0, 0.012, bg.shape).astype(np.float32)

    a = np.ones(cw, np.float32)
    ramp = np.linspace(0, 1, feather, dtype=np.float32) ** 1.5
    a[:feather], a[-feather:] = ramp, ramp[::-1]
    out = bg.copy()
    out[:, left:left + cw] = crop * a[None, :, None] + bg[:, left:left + cw] * (1 - a[None, :, None])

    cx, cy = left + (center[0] - xa), center[1] - y0
    r = np.sqrt(((np.arange(w)[None, :] - cx) / (w * 0.62)) ** 2 + ((np.arange(h)[:, None] - cy) / (h * 0.78)) ** 2)
    out *= np.clip(1.0 - 0.55 * np.clip(r - 0.35, 0, None) ** 1.4 / 0.65 ** 1.4, 0.35, 1.0)[..., None]
    out = np.clip((np.clip(out, 0, 1) - 0.5) * 1.06 + 0.49, 0, 1)
    out = (out * 255 + 0.5).astype(np.uint8)
    return cv2.resize(out, (width, round(width * 3 / 4)), interpolation=cv2.INTER_AREA)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("photo")
    ap.add_argument("out")
    ap.add_argument("--rows", type=int, nargs=2, required=True, help="top and bottom row to keep (upright photo)")
    ap.add_argument("--cols", type=int, nargs=2, required=True, help="left and right column to keep sharp")
    ap.add_argument("--center", type=int, nargs=2, required=True, help="the subject's middle, x y")
    ap.add_argument("--width", type=int, default=1600)
    args = ap.parse_args()
    rgb = np.asarray(ImageOps.exif_transpose(Image.open(args.photo)).convert("RGB"))
    out = cover(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), tuple(args.rows), tuple(args.cols), tuple(args.center), args.width)
    cv2.imwrite(args.out, out, [cv2.IMWRITE_JPEG_QUALITY, 93])
    print(f"wrote {args.out} ({out.shape[1]} x {out.shape[0]})")


if __name__ == "__main__":
    main()
