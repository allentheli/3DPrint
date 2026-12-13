"""Second pass from an inflated result: the fabric patch under the photo is guided onto the curved plate
(pinned + shape-key animated), a hidden patch on the back is held; everything else reacts physically."""
import sys, json, numpy as np, bpy, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brender as B, clothlib as C
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
opt = dict(src='', out='', press='', NF=70, pin_u=70.0, pin_v0=40.0, pin_v1=140.0, P=-1.0, win_w=150.0, win_h=100.0,
           win_r=10.0, lift=0.8, f0=5, f1=40, every=10, seat=0.0, k=0.0, gus=0.0, gus_w=30.0)
for a in sys.argv[1:]:
    k, v = a.split('='); opt[k] = type(opt[k])(v)
d = np.load(W + opt['src']); V, F, uv, panel = d['V'], d['F'], d['uv'], d['panel']; cfg = json.loads(str(d['cfg']))
P = cfg['P'] if opt['P'] < 0 else opt['P']
RL = cfg['RL']
pj = json.load(open(W + opt['press'])); o = pj['opt']
Cc, e_up, e_n = map(np.array, (pj['C'], pj['e_up'], pj['e_n']))
front = Cc - o['depth'] * e_n
rel = V - front
lx, lt = rel[:, 0], rel @ e_up
qx, qy = np.abs(lx) - (opt['win_w'] / 2 - opt['win_r']), np.abs(lt) - (opt['win_h'] / 2 - opt['win_r'])
dwin = np.hypot(np.clip(qx, 0, None), np.clip(qy, 0, None)) + np.minimum(np.maximum(qx, qy), 0) - opt['win_r']
win = (dwin < 0) & (panel == 1) & (uv[:, 1] > RL)
target = V.copy()
target[win] = front + np.outer(lx[win], [1, 0, 0]) + np.outer(lt[win], e_up) + np.outer(-(lx[win] ** 2) / (2 * o['RC']) + opt['lift'], e_n)
back = (panel == -1) & (np.abs(uv[:, 0]) < opt['pin_u']) & (uv[:, 1] > RL + opt['pin_v0']) & (uv[:, 1] < RL + opt['pin_v1'])
pin = np.zeros(len(V)); pin[win] = 1.0; pin[back] = 1.0
print('window verts', int(win.sum()), 'back pins', int(back.sum()), 'max travel %.1f mm' % np.linalg.norm(target - V, axis=1).max())
B.reset()
ob = C.cloth_object('stand', V, V, F, pin=pin)
if opt['gus'] > 0:
    ring = (panel >= 0) & (uv[:, 1] > RL) & (dwin > -4)
    w = np.clip(1 - np.clip(dwin, 0, None) / opt['gus_w'], 0, 1) ** 1.5 * ring
    g = ob.vertex_groups.new(name='gusset')
    # Blender: rest factor = (1-smin) + (smin-smax)*weight, so weight 1 = unchanged, 0 = 1+gus
    for i in range(len(w)):
        g.add([int(i)], float(1 - w[i]), 'REPLACE')
    print('gusset verts', int((w > 0.01).sum()))
kp = ob.shape_key_add(name='press'); kp.data.foreach_set('co', (target * C.S).astype(np.float32).ravel())
kp.value = 0.0; kp.keyframe_insert('value', frame=opt['f0']); kp.value = 1.0; kp.keyframe_insert('value', frame=opt['f1'])
mod = C.setup_cloth(ob, P, opt['NF'], tension=cfg['TEN'], bend=cfg['BEND'], ramp=0.02, comp=cfg['COMP'], mass=cfg['mass'],
                    pin=True, pin_stiff=1.0)
s = mod.settings; s.uniform_pressure_force = P; s.keyframe_insert('uniform_pressure_force', frame=1)
s.fluid_density = cfg['FD']
if opt['gus'] > 0:
    s.vertex_group_shrink = 'gusset'; s.shrink_min = -opt['gus']; s.shrink_max = 0.0
if opt['k'] > 0:
    import trimesh
    vol = abs(trimesh.Trimesh(V * C.S, F, process=False).volume)
    s.target_volume = vol; s.pressure_factor = opt['k']
    print('volume L %.2f' % (vol * 1000))
bpy.ops.mesh.primitive_plane_add(size=3, location=(0, 0, 0)); C.collider(bpy.context.object)
cy, cz, R = d['wall']
bpy.ops.mesh.primitive_cylinder_add(radius=R * C.S, depth=0.4, vertices=128, location=(0, cy * C.S, cz * C.S), rotation=(0, np.pi / 2, 0))
C.collider(bpy.context.object, friction=2)
X, = C.run(opt['NF'], [ob], every=opt['every'])
print('extents', np.round(X.max(0) - X.min(0), 1))
np.savez_compressed(W + opt['out'], V=X, F=F, uv=uv, panel=panel, wall=d['wall'], cfg=json.dumps(cfg), press=opt['press'], win=win)
