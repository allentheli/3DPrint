"""Iron a strip of the simulated cloth flat (Allen, 2026-12-13: the fabric bunched up just above the plug on the back
should be flush with the middle of the back, knit kept).

The back sheet's pattern is a grid of columns (constant u) and rows (constant v, 4 mm apart). Above the plug the sim
left an accordion fold: between lt 45 and 68 (plate frame, mm up the photo) each column zigzags and holds 15-20 mm more
fabric than the straight distance. For every column, the rows between the last one below lt=B0 and the first one
above lt=B1 are laid out evenly on the straight line between those two rows, then pushed along e_n onto a smooth
surface filled in from the cloth around the strip (thin-plate spline through bands below and above it). Columns near
the side seams move less (the seam stays put).

The knit keeps its stitch size: a second set of pattern coordinates `uvk` (used only for the knit texture; seams still
fade by `uv`) takes the fold's extra fabric out: inside the strip v runs with the new arc length, above it v is
shifted down by the column's extra (smoothed across the columns, so the rows above stay level).
    python iron.py src=lounge_U1h.npz out=lounge_U1h_iron.npz b0=38 b1=74"""
import sys, os, json, numpy as np
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import gaussian_filter1d
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
opt = dict(src='lounge_U1h.npz', press='press_U1h.json', out='lounge_U1h_iron.npz', b0=38.0, b1=74.0, ring=12.0,
           u_full=100.0, sigma=20.0)
for a in sys.argv[1:]:
    k, v = a.split('=', 1); opt[k] = type(opt[k])(v)

d = dict(np.load(W + opt['src']))
V, F, uv, pan = d['V'].astype(float), d['F'], d['uv'].astype(float), d['panel']
cfg = json.loads(str(d['cfg'])); RL, BW = cfg['RL'], cfg['BW']
pj = json.load(open(W + opt['press'])); C, e_up, e_n = map(np.array, (pj['C'], pj['e_up'], pj['e_n']))
front = C - pj['opt']['depth'] * e_n


def coords(P):
    rel = P - front
    return rel[..., 0], rel @ e_up, rel @ e_n


lx, lt, ln = coords(V)
back = (pan == -1) & (uv[:, 1] > RL)                     # the back cushion's back sheet (seam vertices are panel 0)
U = np.round(uv[:, 0], 3)
cols = []
for u in np.unique(U[back]):
    c = np.nonzero(back & (U == u))[0]; c = c[np.argsort(uv[c, 1])]
    t = lt[c]
    kb = int(np.argmax(t > opt['b0'])) - 1                # last row below the strip (rows below it are smooth)
    kt = len(t) - 1 - int(np.argmax(t[::-1] < opt['b1'])) + 1   # first row above the strip, counted from the top
    if kb < 0 or kt >= len(t) or kt - kb < 2:
        continue
    cols.append(dict(u=u, c=c, kb=kb, kt=kt))

# the smooth surface: thin-plate spline of ln over (lx, lt) through the sheet just below and just above the strip
ring = back & (((lt > opt['b0'] - opt['ring']) & (lt < opt['b0'])) | ((lt > opt['b1']) & (lt < opt['b1'] + opt['ring'])))
ring &= np.abs(uv[:, 0]) < BW / 2 - 6
rbf = RBFInterpolator(np.c_[lx[ring], lt[ring]], ln[ring], kernel='thin_plate_spline', smoothing=5.0)
print('surface from', int(ring.sum()), 'cloth points; fit rms %.2f mm'
      % np.sqrt(np.mean((rbf(np.c_[lx[ring], lt[ring]]) - ln[ring]) ** 2)))

V1 = V.copy(); extra = []
for col in cols:
    c, kb, kt = col['c'], col['kb'], col['kt']
    Pb, Pt = V[c[kb]], V[c[kt]]; vb, vt = uv[c[kb], 1], uv[c[kt], 1]
    w = np.clip((BW / 2 - abs(col['u'])) / (BW / 2 - opt['u_full']), 0, 1)
    idx = c[kb + 1:kt]
    f = (uv[idx, 1] - vb) / (vt - vb)
    P = Pb + f[:, None] * (Pt - Pb)
    x, t, n = coords(P)
    P = P + (rbf(np.c_[x, t]) - n)[:, None] * e_n
    V1[idx] = V[idx] + w * (P - V[idx])
    path = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V1[c[kb:kt + 1]], axis=0), axis=1))]
    col.update(vb=vb, vt=vt, path=path, w=w)
    extra.append((vt - vb) - path[-1])
extra = np.array(extra)
us = np.array([c_['u'] for c_ in cols])
ext_s = gaussian_filter1d(extra, opt['sigma'] / np.median(np.diff(us)), mode='nearest')
uvk = uv.copy()
squeeze = []
for col, e in zip(cols, ext_s):
    c, kb, kt, path = col['c'], col['kb'], col['kt'], col['path']
    span = (col['vt'] - col['vb']) - e                  # pattern length the strip keeps
    uvk[c[kb:kt + 1], 1] = col['vb'] + path * span / path[-1]
    uvk[c[kt + 1:], 1] = uv[c[kt + 1:], 1] - e
    squeeze.append(path[-1] / span)
squeeze = np.array(squeeze)
print('columns ironed', len(cols), '| extra fabric per column: %.1f-%.1f mm (smoothed %.1f-%.1f)'
      % (extra.min(), extra.max(), ext_s.min(), ext_s.max()))
print('stitch height in the strip: %.0f%%-%.0f%% of normal (100 = unchanged)' % (100 / squeeze.max(), 100 / squeeze.min()))
mv = np.linalg.norm(V1 - V, axis=1)
print('vertices moved', int((mv > 0.01).sum()), 'by up to %.1f mm' % mv.max())

# folded-over triangles left in the sheet? (normal flipped against the back direction)
Fb = F[back[F].all(1)]
def fnorm(Vx):
    n_ = np.cross(Vx[Fb[:, 1]] - Vx[Fb[:, 0]], Vx[Fb[:, 2]] - Vx[Fb[:, 0]]); return n_ / np.linalg.norm(n_, axis=1)[:, None]
moved_f = (mv[Fb] > 0.01).any(1)
print('back-sheet faces moved', int(moved_f.sum()), 'facing forward after (folded):',
      int(((fnorm(V1) @ e_n) > 0)[moved_f].sum()), 'before:', int(((fnorm(V) @ e_n) > 0)[moved_f].sum()))
d['V'] = V1.astype(d['V'].dtype); d['uvk'] = uvk.astype(d['uv'].dtype)
np.savez_compressed(W + opt['out'], **d)
json.dump(dict(opt=opt, extra=extra.round(2).tolist(), extra_smoothed=ext_s.round(2).tolist()),
          open(W + opt['out'].replace('.npz', '.json'), 'w'))
print('wrote', opt['out'])
