"""Checks on the printable stand (stand_solid.py output): closed solids, one piece each, the iPhone fit on the real
printed surface (knit included), how much needs support, and stability.
    python stand_checks.py stand2 lounge_F14.npz"""
import sys, json, numpy as np, trimesh, os
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import phonecheck as PC
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
tag, src = sys.argv[1], sys.argv[2]
meta = json.load(open(W + f'{tag}_meta.json')); o = meta['opt']; zcut = o['zcut']
d = np.load(W + src); Vc, uvc, pc = d['V'], d['uv'], d['panel']; cfg = json.loads(str(d['cfg'])); RL = cfg['RL']
pj = json.load(open(W + o['press'])); C, e_up, e_n = map(np.array, (pj['C'], pj['e_up'], pj['e_n']))
front = C - pj['opt']['depth'] * e_n
RC2 = 2 * pj['opt'].get('RC', 250.0)                       # the photo plate's curve (smaller in scale_stand.py copies)
rep = {}
parts = {}
for name in ('body', 'plug'):
    z = np.load(W + f'{tag}_{name}.npz'); m = trimesh.Trimesh(z['V'].astype(float), z['F'], process=False)
    bodies = m.split(only_watertight=False)
    rep[name] = dict(faces=len(m.faces), watertight=bool(m.is_watertight), pieces=len(bodies),
                     piece_vols_cm3=sorted([round(abs(b.volume) / 1000, 2) for b in bodies], reverse=True)[:4],
                     volume_cm3=round(abs(m.volume) / 1000, 1), size_mm=np.round(m.extents, 1).tolist())
    parts[name] = m
body = parts['body']
# phone fit on the printed surface (stand coordinates are the sim's lowered by zcut)
V = body.vertices + [0, 0, zcut]
sel = np.abs(V[:, 0]) < 37.0
idx = cKDTree(Vc).query(V[sel])[1]
on = cKDTree(Vc).query(V[sel])[0] < 4.0                     # on the cloth surface (not the cut faces)
P = V[sel][on]; uv = uvc[idx][on]; pan = pc[idx][on]
rel = P - front; lx, lt, ln = rel[:, 0], rel @ e_up, rel @ e_n
lnc = ln + lx ** 2 / RC2
rec = (np.abs(lx) < o['rec_w'] / 2 + 1) & (np.abs(lt) < o['rec_h'] / 2 + 1) & (lnc < 3)
face = P[(pan >= 0) & (uv[:, 1] > RL + 2) & ~rec][:, 1:]
roll = P[(pan >= 0) & (uv[:, 1] < RL - 2)][:, 1:]
# the photo plate's front, where the phone must not touch
gx, gt = np.meshgrid(np.linspace(-36, 36, 25), np.linspace(-(o['rec_h'] / 2 - 1.3), o['rec_h'] / 2 - 1.3, 41))
gx, gt = gx.ravel(), gt.ravel()
win = (front + np.outer(gx, [1, 0, 0]) + np.outer(gt, e_up) + np.outer(o['litho_front'] - gx ** 2 / RC2, e_n))[:, 1:]
p = PC.phone_pose(face, win, roll)
if p is None:
    rep['phone'] = 'no stable pose'
else:
    rep['phone'] = dict(angle=round(float(np.degrees(p['alpha'])), 1), gap_to_photo=round(float(p['gap']), 1),
                        above_contact=round(float(p['overhang']), 1), bottom_yz=np.round(p['B'] - [0, zcut], 1).tolist())
# supports: faces steeper than 60 degrees past vertical (normal within 30 degrees of straight down), above the base
n = body.face_normals; c = body.triangles_center; a = body.area_faces
over = (n[:, 2] < -np.cos(np.radians(30))) & (c[:, 2] > 0.6)
rep['overhang_cm2'] = round(a[over].sum() / 100, 1)
zs = c[over, 2]
rep['overhang_z_hist'] = {f'{int(z0)}-{int(z0 + 20)}': round(a[over][(zs >= z0) & (zs < z0 + 20)].sum() / 100, 1)
                          for z0 in range(0, 180, 20) if ((zs >= z0) & (zs < z0 + 20)).any()}
ext = (n[:, 2] < -np.cos(np.radians(30))) & (c[:, 2] > 0.6)
# base footprint
base = (n[:, 2] < -0.999) & (c[:, 2] < 0.3)
rep['base_cm2'] = round(a[base].sum() / 100, 1)
print(json.dumps(rep, indent=1))
json.dump(rep, open(W + f'{tag}_checks.json', 'w'), indent=1)
