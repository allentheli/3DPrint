"""overhang faces inside the light chamber (behind the photo): how steep and where"""
import sys, json, numpy as np, trimesh, os
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
tag = sys.argv[1] if len(sys.argv) > 1 else 'stand6'
meta = json.load(open(W + f'{tag}_meta.json')); o = meta['opt']
pj = json.load(open(W + o['press'])); C, e_up, e_n = map(np.array, (pj['C'], pj['e_up'], pj['e_n']))
front = C - pj['opt']['depth'] * e_n
d = np.load(W + f'{tag}_body.npz'); V = d['V'].astype(float); V[:, 2] += o['zcut']
m = trimesh.Trimesh(V, d['F'], process=False)
c = m.triangles_center; n = m.face_normals; a = m.area_faces
rel = c - front; lx, lt, ln = rel[:, 0], rel @ e_up, rel @ e_n; lnc = ln + lx ** 2 / (2 * pj['opt'].get('RC', 250.0))
s_ = o['puck_tilt']; nr = np.hypot(1, s_); du, dn = lt - o['puck_lt'], ln - o['puck_back']
pa = (-s_ * du + dn) / nr
inside = (pa > o['puck_h'] + o['ch_wall'] - 0.6) & (np.abs(lx) < o['ch_w'] / 2 + 0.5) & (np.abs(lt) < o['ch_h'] / 2 + 0.5) & (lnc < o['ledge'] - 0.3)
ang = np.degrees(np.arccos(np.clip(-n[:, 2], -1, 1)))     # 0 = facing straight down
for lim in (30, 40, 45, 50):
    s = inside & (ang < 90 - lim)
    print(f'chamber faces more than {lim} deg past vertical: {a[s].sum() / 100:6.1f} cm2', end='')
    if s.any():
        print(f'   lt {lt[s].min():.0f}..{lt[s].max():.0f}  lnc {lnc[s].min():.0f}..{lnc[s].max():.0f}  z {c[s, 2].min():.0f}..{c[s, 2].max():.0f}')
    else:
        print()
s = inside & (ang < 45)
h, e = np.histogram(ang[inside & (ang < 60)], bins=12, range=(0, 60), weights=a[inside & (ang < 60)] / 100)
print('area (cm2) by angle from straight down:', {f'{int(e[i])}-{int(e[i + 1])}': round(float(h[i]), 1) for i in range(12)})
