"""Seamless knit-stitch height tiles (stockinette V's), from knit3d.knit()'s stitch model.

Two stitches (Allen, 2026-12-19, after the reference prints he sent: "Nuvia look bold knit"):
  - classic: 4.2 x 3.4 mm, rounded legs (the stand, the pillow tray, the pen holder);
  - bold:    5.4 x 3.9 mm, fuller legs with flat-ish tops and narrow, sharp grooves between them, like the knitted octopus
             and capybara; laid about twice as deep (amp 1.4 mm). Each leg rises gently from below and drops steeply
             at its top, so on an upright wall the steep side faces up (no overhang) and the gentle side faces down;
             a groove between the stitch columns makes them read as columns of V's, not as zigzag rows.
    python knit_tile.py [bold]"""
import sys, numpy as np, os
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SW, SH = 4.2, 3.4            # stitch width / row height, mm (classic)
NX, NY = 8, 10               # stitches per tile
PX = 24                      # pixels per mm
STYLES = dict(
    classic=dict(sw=4.2, sh=3.4, tilt=26, sa_f=0.70, sb_f=0.33, off=0.22, cy_f=0.60, expo=0.8, expo_lo=0.8, tuck=0.0,
                 jit=0.035, px=24, out='knit_tile.png'),
    bold=dict(sw=5.4, sh=3.9, tilt=32, sa_f=0.78, sb_f=0.28, off=0.24, cy_f=0.62, expo=0.45, expo_lo=0.9, tuck=0.0,
              jit=0.03, jit_leg=True, groove=0.75, groove_w=0.45, px=25, out='knit_tile_bold.png'))                    # 25 px/mm: a whole number of pixels


def heights(sw, sh, tilt, sa_f, sb_f, off, cy_f, expo, expo_lo, tuck, jit, px=PX, jit_leg=False, groove=0.0,
            groove_w=0.45, **_):
    """the tile as a height field in 0..1, rows bottom to top as written to the png (row 0 = top of the image)"""
    w, h = NX * sw, NY * sh
    xs = (np.arange(int(round(w * px))) + 0.5) / px; ys = (np.arange(int(round(h * px))) + 0.5) / px
    X, Y = np.meshgrid(xs, ys)
    z = np.zeros_like(X)
    ci, cj = np.floor(X / sw), np.floor(Y / sh)
    a = np.radians(tilt); sa, sb = sa_f * sh, sb_f * sw
    rng = np.random.default_rng(3)
    jt = rng.normal(0, jit, (NY, NX))
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            cx0 = (ci + di) * sw + sw / 2; cy0 = (cj + dj) * sh
            for side in (-1, 1):
                dx = X - (cx0 + side * sw * off); dy = Y - (cy0 + sh * cy_f)
                ang = -side * a
                u = dx * np.sin(ang) + dy * np.cos(ang); v = dx * np.cos(ang) - dy * np.sin(ang)
                r2 = (u / sa) ** 2 + (v / sb) ** 2
                base = np.clip(1 - r2, 0, None)
                if expo_lo == expo and tuck == 0:
                    leg = base ** expo
                else:                                   # u > 0 is the leg's lower end (png rows run down)
                    t = np.clip(u / sa / 0.6 + 0.5, 0, 1); t = t * t * (3 - 2 * t)
                    leg = base ** (expo + (expo_lo - expo) * t) * (1 - tuck * np.clip(u / sa, -1, 1))
                if jit_leg:                             # each stitch a touch fuller or flatter, no step at cell edges
                    leg = leg * (1 + jt[(cj + dj).astype(int) % NY, (ci + di).astype(int) % NX])
                z = np.maximum(z, leg)
    if groove:                                          # a groove between stitch columns, so they read as columns
        d = np.abs(((X + sw / 2) % sw) - sw / 2)       # (not as zigzag rows) and each leg stands on its own
        z = z * (1 - groove * np.exp(-(d / groove_w) ** 2))
    if not jit_leg:                                     # (the classic tile: kept as first made)
        z = z * (1 + jt[cj.astype(int) % NY, ci.astype(int) % NX])
    return np.clip(z, 0, 1)


def tile(style='classic'):
    p = STYLES[style]
    z = heights(**p)
    Image.fromarray((z * 65535).astype(np.uint16)).save(
        os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/' + p['out'])
    return NX * p['sw'], NY * p['sh']


if __name__ == '__main__':
    print(tile(sys.argv[1] if len(sys.argv) > 1 else 'classic'))
