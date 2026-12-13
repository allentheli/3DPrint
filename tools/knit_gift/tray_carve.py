"""Cushion tray from a fully inflated (fluffy) simulated pillow: the tray area is carved out of the top as a
clean hollow (flat floor that fits a phone and pens, sloped walls with a rounded foot, a smoothly rounded rim).
The knit keeps the fabric's own coordinates, so it stretches down into the hollow like real fabric."""
import sys, os, json, numpy as np, trimesh
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
opt = dict(src='tray_X1.npz', out='trayC.npz', FW=162.0, FL=86.0, FR=22.0, depth=26.0, wall_deg=60.0, rb=6.0,
           k=7.0, dx=0.0, dy=0.0, rot=1.5, zs=1.0, sub=2, smooth=10, puff=10.0, puff_w=11.0, puff_off=10.0)
for a in sys.argv[1:]:
    k_, v = a.split('=', 1); opt[k_] = type(opt[k_])(v)
d = np.load(W + opt['src']); V, F, uv, panel = d['V'].copy(), d['F'], d['uv'], d['panel']; cfg = json.loads(str(d['cfg']))
V[:, 2] -= V[:, 2].min(); V[:, 2] *= opt['zs']
def taubin(V, F, it, fixed):
    V0 = V.copy()
    for _ in range(it):      # one pass at a time, the seam held where the simulation put it
        m = trimesh.Trimesh(V, F, process=False)
        trimesh.smoothing.filter_taubin(m, lamb=0.5, nu=0.53, iterations=1)
        V = np.asarray(m.vertices).copy(); V[fixed] = V0[fixed]
    return V
if opt['smooth']:
    V = taubin(V, F, opt['smooth'], panel == 0)
for _ in range(opt['sub']):
    attrs = np.column_stack([uv, panel.astype(float)])
    V, F, A = trimesh.remesh.subdivide(V, F, vertex_attributes={'a': attrs})
    A = A['a']; uv, panel = A[:, :2], np.round(A[:, 2] * 2) / 2
if opt['smooth']:
    V = taubin(V, F, 4, panel < 0.75 & (panel > 0.25) if False else (np.abs(panel) < 0.75))
V[:, 2] -= V[:, 2].min()
ctr = (V.min(0)[:2] + V.max(0)[:2]) / 2 + np.array([opt['dx'], opt['dy']])
th = np.radians(opt['rot']); c, s = np.cos(th), np.sin(th)
px, py = V[:, 0] - ctr[0], V[:, 1] - ctr[1]
lx, ly = c * px + s * py, -s * px + c * py
qx, qy = np.abs(lx) - (opt['FW'] / 2 - opt['FR']), np.abs(ly) - (opt['FL'] / 2 - opt['FR'])
df = np.hypot(np.clip(qx, 0, None), np.clip(qy, 0, None)) + np.minimum(np.maximum(qx, qy), 0) - opt['FR']
top = panel > 0.75
# rim height = the pillow's own surface where the hollow meets it; floor set from the lowest part of the rim
ta = np.tan(np.radians(opt['wall_deg']))
z_floor = None
for _ in range(3):   # the rim line depends on the floor height (walls slope), so settle it in a few passes
    w_out = opt['depth'] / ta if z_floor is None else 0
    rimband = top & (np.abs(df - (opt['depth'] / ta)) < 2.5)
    z_floor = np.percentile(V[rimband, 2], 10) - opt['depth']
zd = z_floor + np.where(df > 0, ta * (np.sqrt(df ** 2 + opt['rb'] ** 2) - opt['rb']), 0.0)
# the filling pushed aside by the hollow puffs the border up into a soft rounded roll
d_open = opt['depth'] / ta
bump = opt['puff'] * np.exp(-((df - d_open - opt['puff_off']) / opt['puff_w']) ** 2)
bump = np.where(df < d_open + opt['puff_off'], opt['puff'] * np.exp(-((df - d_open - opt['puff_off']) / (opt['puff_w'] * 1.6)) ** 2), bump)
zp = V[:, 2] + np.where(top, bump * np.clip(V[:, 2] / 20.0, 0, 1), 0.0)
k = opt['k']
h = np.clip(0.5 + 0.5 * (zp - zd) / k, 0, 1)           # smooth min: rounded rim where the pillow meets the wall
zc = zp * (1 - h) + zd * h - k * h * (1 - h)
V[top, 2] = np.where(zd[top] < zp[top] + k, zc[top], zp[top])
win = top & (df < 0)
print('floor at %.1f mm, rim (10th pct) %.1f, opening about %.0f x %.0f, overall %s' % (
    z_floor, z_floor + opt['depth'], opt['FW'] + 2 * opt['depth'] / ta, opt['FL'] + 2 * opt['depth'] / ta,
    np.round(V.max(0) - V.min(0), 1)))
dish = dict(ctr=[float(ctr[0]), float(ctr[1])], rot=opt['rot'], FW=opt['FW'], FL=opt['FL'], FR=opt['FR'], z_floor=float(z_floor))
np.savez_compressed(W + opt['out'], V=V, F=F, uv=uv, panel=panel.astype(int), cfg=json.dumps(cfg), dish=json.dumps(dish), win=win)
