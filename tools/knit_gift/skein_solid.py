"""Printable yarn-skein pen holder from skein2.build (the approved look): one closed solid, no supports.

The skein's surface is already fine yarn geometry (plied bands about 0.25 mm apart), so it is closed as a mesh rather than
voxelised (that would blur the plies): the grid's wrap-around seam is welded, the tiny hole at the bottom pole closed,
then the three loose plied strands are fused on (manifold3d union) and the bottom cut flat at `base_z` above the
skein's lowest point (a wider, steadier foot and a steeper start to the underside).
    python skein_solid.py [base_z=4] [out=skein1] [yarn=1] [hole=0]
yarn=1 (Allen, 2026-12-14: yarn from every angle): yarn inside the hole and on its floor, a coil over the opening's edge.
hole=0 with yarn=1 (Allen, 2026-12-20: the inside can be smooth, print faster): the edge and its coil kept, the hole's
wall smooth and its floor flat."""
import sys, os, json, numpy as np, trimesh
import manifold3d as m3
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skein2
from solidlib import W, log, overhang

opt = dict(base_z=4.0, out='skein1', seed=11, floor_z=18.0, yarn=0, hole=1)
for a in sys.argv[1:]:
    k, v = a.split('=', 1); opt[k] = type(opt[k])(v) if k in opt else v

NT = 900
parts, info = skein2.build(center=(0.0, 0.0), seed=opt['seed'], floor_z=opt['floor_z'], NT=NT, inner_yarn=bool(opt['yarn']),
                           hole_yarn=bool(opt['hole']))
sk = parts[0]
V, F = sk['V'].astype(float), sk['F'].copy()
ng = (len(V) - 1) // NT                                    # grid rows (the last vertex is the floor's centre)
# weld the seam: column NT-1 is column 0 again
col = np.arange(len(V)); r_, c_ = divmod(np.arange(ng * NT), NT)
col[:ng * NT] = np.where(c_ == NT - 1, r_ * NT, np.arange(ng * NT))
F = col[F]
F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]
# close the tiny ring at the bottom pole with a fan
ring = (ng - 1) * NT + np.arange(NT - 1)
V = np.vstack([V, V[ring].mean(0)]); ci = len(V) - 1
F = np.vstack([F, np.stack([np.full(NT - 1, ci), np.roll(ring, -1), ring], 1)])
m = trimesh.Trimesh(V, F, process=True)
m.remove_unreferenced_vertices()
if not m.is_winding_consistent:
    trimesh.repair.fix_winding(m)
if m.volume < 0:
    m.invert()
log('skein shell', len(m.vertices), 'verts; watertight', m.is_watertight, 'winding', m.is_winding_consistent,
    'vol %.1f cm3' % (m.volume / 1e3))


def to_m(mesh):
    return m3.Manifold(m3.Mesh(vert_properties=np.asarray(mesh.vertices, np.float32),
                               tri_verts=np.asarray(mesh.faces, np.uint32)))


M = to_m(m)
log('skein manifold', M.status(), M.num_tri())
tubes = []
for p in parts[1:]:
    t = trimesh.Trimesh(p['V'], p['F'], process=True)
    if t.volume < 0:
        t.invert()
    Mt = to_m(t)
    if Mt.status() != m3.Error.NoError or Mt.num_tri() == 0:
        log('strand', p['name'], 'not closed:', Mt.status(), '(left out)')
        continue
    tubes.append(Mt)
M = m3.Manifold.batch_boolean([M] + tubes, m3.OpType.Add)
log('with %d loose plies' % len(tubes), M.status(), M.num_tri())
# flat base
z0 = float(np.asarray(M.to_mesh().vert_properties)[:, 2].min()) + opt['base_z']
M = M.trim_by_plane([0, 0, 1], z0).translate([0, 0, -z0])
mm = M.to_mesh(); Vo = np.asarray(mm.vert_properties)[:, :3].astype(float); Fo = np.asarray(mm.tri_verts).astype(int)
out = trimesh.Trimesh(Vo, Fo, process=False)
comps = out.split(only_watertight=False)                   # the plies trap tiny air pockets against the skein (inner
out = max(comps, key=lambda c: c.volume)                    # shells of hundredths of a mm3): keep the outer shell only
log('filled %d trapped pockets (%.2f mm3)' % (len(comps) - 1, -sum(c.volume for c in comps if c is not out)))
Vo, Fo = out.vertices, out.faces
bb = out.bounds
base = out.area_faces[(out.face_normals[:, 2] < -0.99) & (out.triangles_center[:, 2] < 0.05)]
bverts = Vo[np.abs(Vo[:, 2]) < 1e-6]
r_base = float(np.hypot(bverts[:, 0], bverts[:, 1]).min()) if len(bverts) else 0.0
com = out.center_mass
# tipping: the smallest tilt that puts the centre of mass over the base's edge (convex hull of the footprint)
from scipy.spatial import ConvexHull
hull = ConvexHull(bverts[:, :2]); eqs = hull.equations
d_edge = float(np.min(-(eqs[:, :2] @ com[:2] + eqs[:, 2])))
tip = float(np.degrees(np.arctan2(d_edge, com[2])))
res = dict(watertight=bool(out.is_watertight), winding=bool(out.is_winding_consistent), volume_cm3=round(out.volume / 1e3, 1),
           size=np.round(bb[1] - bb[0], 1).tolist(), base_cm2=round(base.sum() / 100, 1), base_inner_radius=round(r_base, 1),
           com=np.round(com, 1).tolist(), tip_deg=round(tip, 1), overhang60_cm2=round(overhang(out, 60.0), 2),
           overhang45_cm2=round(overhang(out, 45.0), 2), hole_d=round(2 * info['r_in'], 1),
           hole_depth=round(info['z_rim'] - opt['floor_z'], 1), floor_z=round(opt['floor_z'] - z0, 1), opt=opt)
log(json.dumps(res))
inf = dict(info, floor_z=opt['floor_z'] - z0, z_rim=info['z_rim'] - z0)
np.savez_compressed(W + f"{opt['out']}_body.npz", V=Vo.astype(np.float32), F=Fo.astype(np.int32))
json.dump(dict(res, info=inf, center=[0.0, 0.0]), open(W + f"{opt['out']}_meta.json", 'w'), indent=1, default=float)
log('done')
