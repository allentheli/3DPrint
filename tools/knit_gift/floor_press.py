"""Third pass for printing: the back cushion's underside settles onto the table, so the printed stand stands on its
own (in the sim the back leaned on a hidden support and only the roll touched the table; a rigid print would tip
over backwards). The photo patch is held where it is, so the phone check stays valid; the underside is guided down
(pinned + shape-key animated) and everything else reacts physically under constant pressure."""
import sys, json, numpy as np, bpy, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brender as B, clothlib as C
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
opt = dict(src='lounge_U1h.npz', out='lounge_F1.npz', Y0=-30.0, Y1=35.0, Y2=80.0, z0=1.0, nz=-0.25, zmax=95.0,
           NF=60, f0=5, f1=40, every=10, k=0.0, gus=0.0, gus_w=30.0, P=-1.0, wall=1, hold_back=0, hold_roll=0.0, hold_front=0, band_v0=130.0, band_v1=190.0, band_s=0.0)
for a in sys.argv[1:]:
    k, v = a.split('='); opt[k] = type(opt[k])(v)
d = np.load(W + opt['src']); V, F, uv, panel, win = d['V'], d['F'], d['uv'], d['panel'], d['win']
cfg = json.loads(str(d['cfg'])); P = cfg['P'] if opt['P'] < 0 else opt['P']
import trimesh
m = trimesh.Trimesh(V, F, process=False); n = m.vertex_normals
y, z = V[:, 1], V[:, 2]
s = np.clip((y - opt['Y1']) / (opt['Y2'] - opt['Y1']), 0, 1); s = s * s * (3 - 2 * s)
under = (n[:, 2] < opt['nz']) & (y > opt['Y0']) & (z < opt['zmax']) & ~win & (s < 0.999)
under &= (panel != 1) & (n[:, 1] > -0.3)            # never the crease the phone stands in (front panel)
target = V.copy()
target[under, 2] = opt['z0'] + (z[under] - opt['z0']).clip(0) * s[under]
drop = V[:, 2] - target[:, 2]
under &= drop > 0.3                                   # already on the table: leave free
pin = np.zeros(len(V)); pin[under] = 1.0; pin[win] = 1.0
if opt['hold_roll'] > 0:                              # keep the roll (and the crease the phone stands in) as it is
    roll = (uv[:, 1] < cfg['RL'] + opt['hold_roll']) & ~under
    pin[roll] = 1.0; print('roll verts held', int(roll.sum()))
if opt['hold_front']:                                 # the back cushion's front face stays (its top too); the back may puff
    fr = (panel == 1) & (uv[:, 1] > cfg['RL']) & ~under
    pin[fr] = 1.0; print('front face verts held', int(fr.sum()))
print('underside verts', int(under.sum()), 'window verts', int(win.sum()), 'max drop %.1f mm' % drop[under].max())
B.reset()
ob = C.cloth_object('stand', V, V, F, pin=pin)
gw = np.zeros(len(V)); bw = np.zeros(len(V))
if opt['gus'] > 0:
    # extra fabric on the cushion's lower sides so they follow the underside down without straining
    from scipy.spatial import cKDTree
    dist, _ = cKDTree(V[under]).query(V)
    gw = np.clip(1 - dist / opt['gus_w'], 0, 1) ** 1.5 * (~win)
if opt['band_s'] > 0:
    # the bunched band on the upper back (left by the photo press holding a back patch): shorten that cloth so
    # pressure pulls it smooth
    vv = uv[:, 1] - cfg['RL']; ramp = 12.0
    bw = np.clip(np.minimum(vv - opt['band_v0'], opt['band_v1'] - vv) / ramp, 0, 1) * (panel <= 0)
if opt['gus'] > 0 or opt['band_s'] > 0:
    # one shrink group: factor = (1 - smin) + (smin - smax) * w, smin = -gus, smax = band_s
    gs, bs = opt['gus'], opt['band_s']; w0 = gs / (gs + bs) if gs + bs > 0 else 1.0
    w = w0 * (1 - gw) + (1 - w0) * bw
    g = ob.vertex_groups.new(name='gusset')
    for i in range(len(w)):
        g.add([int(i)], float(w[i]), 'REPLACE')
    print('gusset verts', int((gw > 0.01).sum()), 'band verts', int((bw > 0.01).sum()))
kp = ob.shape_key_add(name='press'); kp.data.foreach_set('co', (target * C.S).astype(np.float32).ravel())
kp.value = 0.0; kp.keyframe_insert('value', frame=opt['f0']); kp.value = 1.0; kp.keyframe_insert('value', frame=opt['f1'])
mod = C.setup_cloth(ob, P, opt['NF'], tension=cfg['TEN'], bend=cfg['BEND'], ramp=0.02, comp=cfg['COMP'], mass=cfg['mass'],
                    pin=True, pin_stiff=1.0)
st = mod.settings; st.uniform_pressure_force = P; st.keyframe_insert('uniform_pressure_force', frame=1)
st.fluid_density = cfg['FD']
if opt['gus'] > 0 or opt['band_s'] > 0:
    st.vertex_group_shrink = 'gusset'; st.shrink_min = -opt['gus']; st.shrink_max = opt['band_s']
if opt['k'] > 0:
    vol = abs(m.volume) * C.S ** 3
    st.target_volume = vol; st.pressure_factor = opt['k']
bpy.ops.mesh.primitive_plane_add(size=3, location=(0, 0, 0)); C.collider(bpy.context.object)
if opt['wall']:
    cy, cz, R = d['wall']
    bpy.ops.mesh.primitive_cylinder_add(radius=R * C.S, depth=0.4, vertices=128, location=(0, cy * C.S, cz * C.S),
                                        rotation=(0, np.pi / 2, 0))
    C.collider(bpy.context.object, friction=2)
X, = C.run(opt['NF'], [ob], every=opt['every'])
print('extents', np.round(X.max(0) - X.min(0), 1), 'window moved max %.2f mm' % np.linalg.norm(X[win] - V[win], axis=1).max())
np.savez_compressed(W + opt['out'], V=X, F=F, uv=uv, panel=panel, wall=d['wall'], cfg=json.dumps(cfg), press=str(d['press']),
                    win=win)
