"""Seamless knit-stitch height tile (stockinette V's), from knit3d.knit()'s stitch model."""
import sys, numpy as np, os
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SW, SH = 4.2, 3.4            # stitch width / row height, mm
NX, NY = 8, 10               # stitches per tile
PX = 24                      # pixels per mm
def tile(out='knit_tile.png'):
    w, h = NX * SW, NY * SH
    xs = (np.arange(int(w * PX)) + 0.5) / PX; ys = (np.arange(int(h * PX)) + 0.5) / PX
    X, Y = np.meshgrid(xs, ys)
    z = np.zeros_like(X)
    ci, cj = np.floor(X / SW), np.floor(Y / SH)
    a = np.radians(26); sa, sb = 0.70 * SH, 0.33 * SW
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            cx0 = (ci + di) * SW + SW / 2; cy0 = (cj + dj) * SH
            for side in (-1, 1):
                dx = X - (cx0 + side * SW * 0.22); dy = Y - (cy0 + SH * 0.60)
                ang = -side * a
                u = dx * np.sin(ang) + dy * np.cos(ang); v = dx * np.cos(ang) - dy * np.sin(ang)
                r2 = (u / sa) ** 2 + (v / sb) ** 2
                z = np.maximum(z, np.clip(1 - r2, 0, None) ** 0.8)
    # yarn ply twist: faint diagonal ridges along each leg
    rng = np.random.default_rng(3)
    jit = rng.normal(0, 0.035, (NY, NX))
    z = z * (1 + jit[cj.astype(int) % NY, ci.astype(int) % NX])
    z = np.clip(z, 0, 1)
    Image.fromarray((z * 65535).astype(np.uint16)).save(os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/' + out)
    return w, h
if __name__ == '__main__':
    print(tile())
