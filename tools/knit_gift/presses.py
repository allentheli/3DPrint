"""From a pass-1 lounge sim, build the curved photo plate (and an optional seat press) as animated colliders."""
import sys, json, numpy as np, trimesh, os
from shapely.geometry import box
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
src, out = sys.argv[1], sys.argv[2]
opt = dict(tilt=0.0, travel=25.0, s_c=72.0, depth=18.0, PW=152.0, PH=102.0, PR=9.0, PT=6.0, RC=250.0, seat=0, seat_depth=10.0)
for a in sys.argv[3:]:
    k, v = a.split('='); opt[k] = float(v)
d = np.load(W + src); X, uv, panel = d['V'], d['uv'], d['panel']; cfg = json.loads(str(d['cfg']))
RL = cfg['RL']
# face curve at x ~ 0 on the back chamber's front panel
m = (panel == 1) & (np.abs(uv[:, 0]) < 7) & (uv[:, 1] > RL)
pts = X[m]; vv = uv[m, 1]; o = np.argsort(vv); pts, vv = pts[o], vv[o]
# arclength along the face from the stitched line
seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts[:, 1:], axis=0), axis=1))]
yz = np.stack([np.interp(opt['s_c'], seg, pts[:, 1]), np.interp(opt['s_c'], seg, pts[:, 2])])
yz_a = np.stack([np.interp(opt['s_c'] - 15, seg, pts[:, 1]), np.interp(opt['s_c'] - 15, seg, pts[:, 2])])
yz_b = np.stack([np.interp(opt['s_c'] + 15, seg, pts[:, 1]), np.interp(opt['s_c'] + 15, seg, pts[:, 2])])
up = (yz_b - yz_a); up /= np.linalg.norm(up)
n = np.array([up[1] * -1, up[0]])   # rotate +90 deg: front-facing normal (y negative)
if n[0] > 0: n = -n
C = np.array([0.0, *yz]); e_up = np.array([0, *up]); e_n = np.array([0, *n])
tl = np.radians(opt['tilt'])          # lean the photo's top back a little (follows the cushion's curve)
e_up, e_n = np.cos(tl) * e_up - np.sin(tl) * e_n, np.sin(tl) * e_up + np.cos(tl) * e_n
print('photo centre', np.round(C, 1), 'face lean deg', round(np.degrees(np.arctan2(up[1], up[0])), 1))
def bent_slab(w, h, r, t, R, center, depth_shift):
    poly = box(-w / 2, -h / 2, w / 2, h / 2).buffer(-r).buffer(r, resolution=16)
    sl = trimesh.creation.extrude_polygon(poly, t)
    sl = sl.subdivide().subdivide()
    p = sl.vertices.copy(); p[:, 2] -= t                       # front face at local z=0, body behind
    x, yy, zz = p[:, 0], p[:, 1], p[:, 2]
    zz = zz - x ** 2 / (2 * R)                                 # convex toward the viewer
    world = center + np.outer(x, [1, 0, 0]) + np.outer(yy, e_up) + np.outer(zz + depth_shift, e_n)
    return trimesh.Trimesh(world, sl.faces, process=False)
plate = bent_slab(opt['PW'], opt['PH'], opt['PR'], opt['PT'], opt['RC'], C, -opt['depth'])
plate.export(W + out + '_plate.ply')
colls = [dict(mesh=out + '_plate.ply', dir=list(e_n), travel=opt['travel'], f0=0.30, f1=0.70, kind='plate')]
if opt['seat']:
    # a rounded block like the bottom of a phone in a case, pressed into the valley
    hinge = (panel == 1) & (np.abs(uv[:, 0]) < 7) & (np.abs(uv[:, 1] - RL) < 3)
    hz = X[hinge].mean(0)
    blk = trimesh.creation.box(extents=[110, 40, 16]); blk = blk.subdivide().subdivide()
    ang = np.radians(65)
    Rm = trimesh.transformations.rotation_matrix(-(np.pi / 2 - ang), [1, 0, 0])
    blk.apply_transform(Rm)
    down = np.array([0, 0.35, -0.94]); down /= np.linalg.norm(down)
    blk.apply_translation(hz + np.array([0, -14, 24]) + down * opt['seat_depth'])
    blk.export(W + out + '_seat.ply')
    colls.append(dict(mesh=out + '_seat.ply', dir=list(-down), travel=40.0, f0=0.35, f1=0.75, kind='seat'))
json.dump(dict(colliders=colls, C=list(C), e_up=list(e_up), e_n=list(e_n), opt=opt), open(W + out + '.json', 'w'))
print('wrote', out)
