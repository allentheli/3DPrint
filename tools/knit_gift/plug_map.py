"""thickness of the stand's plug (along the puck axis) on a grid across its face, to place a finger pocket"""
import sys, json, numpy as np, os
sys.argv = [sys.argv[0]] + sys.argv[1:]
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
tag = sys.argv[1] if len(sys.argv) > 1 else 'stand6'
meta = json.load(open(W + f'{tag}_meta.json')); o = meta['opt']
pj = json.load(open(W + o['press'])); C, e_up, e_n = map(np.array, (pj['C'], pj['e_up'], pj['e_n']))
front = C - pj['opt']['depth'] * e_n
d = np.load(W + f'{tag}_plug.npz'); V = d['V'].astype(float); V[:, 2] += o['zcut']
rel = V - front; lx, lt, ln = rel[:, 0], rel @ e_up, rel @ e_n
s = o['puck_tilt']; nr = np.hypot(1, s); du, dn = lt - o['puck_lt'], ln - o['puck_back']
pu, pa = (du + s * dn) / nr, (-s * du + dn) / nr
print('pa range', pa.min().round(1), pa.max().round(1), 'lx', lx.min().round(1), lx.max().round(1), 'pu', pu.min().round(1), pu.max().round(1))
ix = np.floor((lx + 35) / 5).astype(int); iu = np.floor((pu + 35) / 5).astype(int)
T = np.full((14, 16), np.nan)
for i, j, p in zip(ix, iu, pa):
    if 0 <= i < 14 and 0 <= j < 16:
        T[i, j] = np.nanmin([T[i, j], p]) if not np.isnan(T[i, j]) else p
print('thickness (mm) by pu (rows, top first) x lx (cols)')
print('pu\\lx ' + ' '.join(f'{-35 + 5 * i + 2.5:5.0f}' for i in range(14)))
for j in range(15, -1, -1):
    print(f'{-35 + 5 * j + 2.5:5.0f} ' + ' '.join('   . ' if np.isnan(T[i, j]) else f'{-T[i, j]:5.1f}' for i in range(14)))
