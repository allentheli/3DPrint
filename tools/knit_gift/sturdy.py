"""How sturdy is the printed stand? On the print model's own solid (cushions joined, recess, chamber and tunnel cut):
thin spots (where the biggest ball that fits is under `thin` mm across), the solid area of each printed layer (a
print breaks between layers), and the size of the joints where the bolster and the roll meet the back cushion.
    python sturdy.py tag=stand4 src=lounge_U1h.npz extra=bolster_B1.npz puck_tilt=0.45 puck_lt=16 puck_back=-43"""
import sys, json, numpy as np, os
from scipy import ndimage
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
args = dict(a.split('=', 1) for a in sys.argv[1:])
tag = args.pop('tag', 'stand4'); joints = int(args.pop('joints', 0)); thin = float(args.pop('thin', 4.0)); step = int(args.pop('step', 2))
sys.argv = ['stand_solid.py'] + [f'{k}={v}' for k, v in args.items()] + [f'out={tag}']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stand_solid as ss
meta = json.load(open(W + f'{tag}_meta.json')); lo = np.array(meta['lo']); h0 = meta['h']
S = np.load(W + f'{tag}_S.npy', mmap_mode='r')[::step, ::step, ::step].astype(np.float32)
h = h0 * step; n = np.array(S.shape)
ss.SB.update(S=np.load(W + f'{tag}_S.npy'), lo=lo, h=h0)
xs = lo[0] + (np.arange(n[0]) * step + 0.5) * h0; ys = lo[1] + (np.arange(n[1]) * step + 0.5) * h0
zs = lo[2] + (np.arange(n[2]) * step + 0.5) * h0
X, Y = np.meshgrid(xs, ys, indexing='ij')
inside = np.zeros(n, bool)
for k, z in enumerate(zs):
    P = np.stack([X.ravel(), Y.ravel(), np.full(X.size, z)], 1); s = S[:, :, k].ravel()
    rec, cham, tun = ss.cutters(P, s)
    f = np.maximum.reduce([s, -rec, -cham, -tun, np.full_like(s, ss.opt['zcut'] - z)])
    inside[:, :, k] = (f < 0).reshape(X.shape)
print(f'grid {n} at {h} mm, solid {inside.sum() * h ** 3 / 1e6:.2f} L')
# thin spots: medial ridge of the distance map below thin/2
D = ndimage.distance_transform_edt(inside) * h
ridge = inside & (D >= ndimage.maximum_filter(D, size=3) - 1e-6) & (D > 0)
thin_v = ridge & (D < thin / 2) & (zs[None, None, :] > ss.opt['zcut'] + 1.0)
lab, nl = ndimage.label(ndimage.binary_dilation(thin_v, iterations=2) & inside)
spots = []
for i, sl in enumerate(ndimage.find_objects(lab)):
    m = lab[sl] == i + 1
    if m.sum() * h ** 3 < 20: continue                  # ignore specks under 20 mm3
    idx = np.argwhere(m) + [s.start for s in sl]
    P = np.c_[xs[idx[:, 0]], ys[idx[:, 1]], zs[idx[:, 2]] - ss.opt['zcut']]
    spots.append(dict(vol_mm3=round(float(m.sum() * h ** 3)), min_thick=round(float(2 * D[sl][m & thin_v[sl]].min()), 1) if (m & thin_v[sl]).any() else None,
                      x=[round(float(P[:, 0].min())), round(float(P[:, 0].max()))], y=[round(float(P[:, 1].min())), round(float(P[:, 1].max()))],
                      z=[round(float(P[:, 2].min())), round(float(P[:, 2].max()))]))
spots.sort(key=lambda d: -d['vol_mm3'])
print('thin spots (under %.1f mm):' % thin)
for sp in spots[:15]: print('  ', sp)
# solid area per printed layer, and pieces per layer
print('layer z (from the table): solid area cm2, pieces')
rows = []
for k, z in enumerate(zs):
    zz = z - ss.opt['zcut']
    if zz < 0: continue
    a = inside[:, :, k].sum() * h * h / 100
    nc = ndimage.label(inside[:, :, k])[1]
    rows.append((zz, a, nc))
for zz, a, nc in rows[::max(1, int(10 / h))]: print(f'  {zz:6.1f}  {a:7.1f}  {nc}')
amin = min(rows[2:], key=lambda r: r[1]); print('  smallest layer area above 2 mm: %.1f cm2 at z %.1f' % (amin[1], amin[0]))
# joints (memory hungry: joints=1): label solid voxels by the nearest cushion surface that contains them
if not joints: sys.exit(0)
import trimesh
from scipy.spatial import cKDTree
chs = ss.chambers()
P = np.c_[xs[np.nonzero(inside)[0]], ys[np.nonzero(inside)[1]], zs[np.nonzero(inside)[2]]]
dist = []
for c in chs:
    dd, _ = cKDTree(c['V'][::7]).query(P, workers=4)
    m = trimesh.Trimesh(c['V'], c['F'], process=False)
    ins = np.zeros(len(P), bool)
    for c0 in range(0, len(P), 500000):
        ins[c0:c0 + 500000] = m.contains(P[c0:c0 + 500000])
    dist.append(np.where(ins, -1.0, dd))                  # inside a cushion wins; otherwise the nearest surface
L = np.full(n, -1, np.int8); L[inside] = np.argmin(np.stack(dist, 1), 1)
names = [c['name'] for c in chs]
for a in range(len(chs)):
    for b in range(a + 1, len(chs)):
        cnt = 0
        for ax in range(3):
            A = np.take(L, range(0, n[ax] - 1), axis=ax); B = np.take(L, range(1, n[ax]), axis=ax)
            cnt += int(((A == a) & (B == b)).sum() + ((A == b) & (B == a)).sum())
        print(f'joint {names[a]}-{names[b]}: about {cnt * h * h / 100:.1f} cm2')
