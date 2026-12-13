"""Pillow stand as ONE long cushion with a stitched line across: the front chamber is the roll,
the back chamber leans on a hidden curved support. Optional photo plate pressed into the face."""
import sys, json, numpy as np, bpy, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brender as B, clothlib as C
from bag import bag
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
cfg = dict(tag='L1', BW=225, RL=105, BL=235, res=4.0, P=10, TEN=40, COMP=1.5, BEND=0.4, NF=150, FD=0.0,
           lean=68, bend_len=40, y0=-110, wall_r=180, wall_gap=36.0, plate='', seed=5, mass=0.0002, skew=3.0, ramp=0.5, mold='', mold_off=1.5)
for a in sys.argv[1:]:
    k, v = a.split('='); cfg[k] = type(cfg[k])(v)
print(cfg)
rng = np.random.default_rng(cfg['seed'])
B.reset()

def path(s, segs):
    Lp = sum(l for l, _ in segs); sd = np.linspace(0, Lp, 8000); dsd = sd[1] - sd[0]
    kd = np.zeros_like(sd); acc = 0
    for l, kk in segs:
        kd[(sd >= acc) & (sd < acc + l)] = kk; acc += l
    phid = np.radians(np.concatenate([[0], np.cumsum(kd[:-1] * dsd)]))
    Yd = np.concatenate([[0], np.cumsum(np.cos(phid[:-1]) * dsd)]); Zd = np.concatenate([[0], np.cumsum(np.sin(phid[:-1]) * dsd)])
    phi = np.interp(s, sd, phid)
    return np.interp(s, sd, Yd), np.interp(s, sd, Zd), -np.sin(phi), np.cos(phi)

L = cfg['RL'] + cfg['BL']
bk = bag(cfg['BW'], L, cfg['res'], quilt=(cfg['RL'],))
r = bk['rest']; u, v, z = r[:, 0], r[:, 1], r[:, 2] * 8.0
# the stitched line is a touch crooked (sewn by hand)
v_s = v + cfg['skew'] * (u / cfg['BW']) * np.exp(-((v - cfg['RL']) / 30) ** 2)
segs = [(cfg['RL'] - cfg['bend_len'] / 2, 0.0), (cfg['bend_len'], cfg['lean'] / cfg['bend_len']), (L, 0.0)]
Yc, Zc, nY, nZ = path(v_s, segs)
V = np.stack([u, cfg['y0'] + Yc + nY * z, Zc + nZ * z], 1)
V[:, 2] += 2.0 - V[:, 2].min()
V[:, 2] += rng.normal(0, 0.12, len(u)) * (bk['panel'] != 0)
F = bk['F']
ob = C.cloth_object('stand', V, V, F)
mod = C.setup_cloth(ob, cfg['P'], cfg['NF'], tension=cfg['TEN'], bend=cfg['BEND'], ramp=cfg['ramp'], comp=cfg['COMP'], mass=cfg['mass'])
mod.settings.fluid_density = cfg['FD']
bpy.ops.mesh.primitive_plane_add(size=3, location=(0, 0, 0)); C.collider(bpy.context.object)
s_mid = cfg['RL'] + cfg['bend_len'] / 2 + 0.45 * cfg['BL']
yc, zc, ny, nz = path(np.array([s_mid]), segs)
R = cfg['wall_r']; gap = cfg['wall_gap']
cy = cfg['y0'] + yc[0] - ny[0] * (gap + R); cz = zc[0] + 2 - nz[0] * (gap + R)
bpy.ops.mesh.primitive_cylinder_add(radius=R * C.S, depth=0.4, vertices=128, location=(0, cy * C.S, cz * C.S), rotation=(0, np.pi / 2, 0))
C.collider(bpy.context.object, friction=2)
if cfg['mold']:
    import trimesh
    md = np.load(W + cfg['mold']); MV, MF, Muv, Mp = md['V'], md['F'], md['uv'], md['panel']
    fm = ((Mp[MF] <= 0).all(1)) & ((Muv[MF][:, :, 1] > cfg['RL'] + 15).all(1))
    tm = trimesh.Trimesh(MV, MF, process=False)
    vn = tm.vertex_normals
    sub = trimesh.Trimesh(MV + vn * cfg['mold_off'], MF[fm], process=False)
    sub.remove_unreferenced_vertices()
    mo = B.mesh('mold', sub.vertices * C.S, sub.faces)
    C.collider(mo, thick=0.0006, friction=4)
    print('mold faces', len(sub.faces))
if cfg['plate']:
    pj = json.load(open(W + cfg['plate']))
    import trimesh
    for cd in pj['colliders']:
        pm = trimesh.load(W + cd['mesh'], process=False)
        pl = B.mesh(cd['kind'], pm.vertices * C.S, pm.faces, color=(0.9, 0.9, 0.9))
        C.collider(pl, thick=0.0008, friction=3)
        dv = np.array(cd['dir']) * cd['travel'] * C.S
        if cd['travel'] > 0:
            for f, k in ((1, 1.0), (int(cd['f0'] * cfg['NF']), 1.0), (int(cd['f1'] * cfg['NF']), 0.0)):
                pl.location = tuple(dv * k); pl.keyframe_insert('location', frame=f)
X, = C.run(cfg['NF'], [ob], every=30)
print('extents', np.round(X.max(0) - X.min(0), 1), 'min', np.round(X.min(0), 1), 'max', np.round(X.max(0), 1))
np.savez_compressed(W + f'lounge_{cfg["tag"]}.npz', V=X, F=F, uv=bk['uv'], panel=bk['panel'],
                    wall=np.array([cy, cz, R]), cfg=json.dumps(cfg), press=cfg['plate'])
