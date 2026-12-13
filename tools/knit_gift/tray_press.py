"""Cushion tray, pass 2: the top fabric inside the dish outline is guided down onto a rounded dish
(pinned + shape-key animated); the rest of the pillow reacts (volume kept), with extra fabric in a ring."""
import sys, json, numpy as np, bpy, trimesh, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brender as B, clothlib as C
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
opt = dict(src='', out='', DW=84.0, DL=56.0, DR=20.0, D=18.0, wall=10.0, dx=3.0, dy=-2.0, rot=4.0, NF=70, f0=5, f1=40,
           k=300.0, gus=0.15, gus_w=20.0, every=10, mode='anim', soft=0.0, soft_w=25.0, pinbot=0, P=-1.0, floor_z=-1.0, fill=1.0, zs=1.0)
for a in sys.argv[1:]:
    k, v = a.split('=', 1); opt[k] = type(opt[k])(v)
d = np.load(W + opt['src']); V, F, uv, panel = d['V'].copy(), d['F'], d['uv'], d['panel']; cfg = json.loads(str(d['cfg']))
zmin = V[:, 2].min(); V[:, 2] = zmin + (V[:, 2] - zmin) * opt['zs']   # a flatter (less lofty) pillow as the starting shape
ctr = (V.min(0) + V.max(0)) / 2
th = np.radians(opt['rot']); cr, sr = np.cos(th), np.sin(th)
px, py = V[:, 0] - ctr[0] - opt['dx'], V[:, 1] - ctr[1] - opt['dy']
lx, ly = cr * px + sr * py, -sr * px + cr * py
qx, qy = np.abs(lx) - (opt['DW'] / 2 - opt['DR']), np.abs(ly) - (opt['DL'] / 2 - opt['DR'])
dd = np.hypot(np.clip(qx, 0, None), np.clip(qy, 0, None)) + np.minimum(np.maximum(qx, qy), 0) - opt['DR']
top = panel == 1
z_rim = np.median(V[top & (np.abs(dd) < 2), 2]); z_floor = z_rim - opt['D'] if opt['floor_z'] < 0 else opt['floor_z']
dish = top & (dd < 0)
s = np.clip(-dd / opt['wall'], 0, 1); s = s * s * (3 - 2 * s)
target = V.copy(); target[dish, 2] = V[dish, 2] * (1 - s[dish]) + z_floor * s[dish]
pin = dish.astype(float)
if opt['pinbot']:
    pin[(panel == -1) & (V[:, 2] < 6)] = 1.0   # the underside resting on the table stays put (stuffing, not gas)
print('dish verts', int(dish.sum()), 'rim z %.1f floor z %.1f' % (z_rim, z_floor))
B.reset()
V0 = target if opt['mode'] == 'pre' else V
ob = C.cloth_object('tray', V0, V0, F, pin=pin)
if opt['soft'] > 0:   # knit stretches: soft fabric in and around the dish (weight 1 = full stiffness)
    ws = np.clip(1 - np.clip(dd, 0, None) / opt['soft_w'], 0, 1) * top
    g2 = ob.vertex_groups.new(name='stiff')
    for i in range(len(ws)):
        g2.add([int(i)], float(1 - ws[i]), 'REPLACE')
if opt['gus'] > 0:
    w = np.clip(1 - np.clip(dd, 0, None) / opt['gus_w'], 0, 1) ** 1.5 * top * (dd > -3)
    g = ob.vertex_groups.new(name='gusset')
    for i in range(len(w)):
        g.add([int(i)], float(1 - w[i]), 'REPLACE')
if opt['mode'] == 'anim':
  kp = ob.shape_key_add(name='press'); kp.data.foreach_set('co', (target * C.S).astype(np.float32).ravel())
  kp.value = 0.0; kp.keyframe_insert('value', frame=opt['f0']); kp.value = 1.0; kp.keyframe_insert('value', frame=opt['f1'])
Pp = cfg['P'] if opt['P'] < 0 else opt['P']
mod = C.setup_cloth(ob, Pp, opt['NF'], tension=cfg['TEN'], bend=cfg['BEND'], ramp=0.02, comp=cfg['COMP'], mass=cfg['mass'],
                    pin=True, pin_stiff=1.0)
st = mod.settings; st.uniform_pressure_force = Pp; st.keyframe_insert('uniform_pressure_force', frame=1)
if opt['gus'] > 0:
    st.vertex_group_shrink = 'gusset'; st.shrink_min = -opt['gus']; st.shrink_max = 0.0
if opt['soft'] > 0:
    st.vertex_group_structural_stiffness = 'stiff'; st.tension_stiffness_max = cfg['TEN']; st.tension_stiffness = opt['soft']
    st.compression_stiffness_max = cfg['COMP']; st.shear_stiffness_max = cfg['TEN'] * 0.3; st.shear_stiffness = opt['soft'] * 0.3
if opt['k'] > 0:
    vol = abs(trimesh.Trimesh(V0 * C.S, F, process=False).volume); st.target_volume = vol * opt['fill']; st.pressure_factor = opt['k']
    print('volume L %.2f target %.2f' % (vol * 1000, vol * opt['fill'] * 1000))
bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0)); C.collider(bpy.context.object)
X, = C.run(opt['NF'], [ob], every=opt['every'])
print('extents', np.round(X.max(0) - X.min(0), 1))
dish_info = dict(ctr=[float(ctr[0] + opt['dx']), float(ctr[1] + opt['dy'])], rot=opt['rot'], DW=opt['DW'], DL=opt['DL'], DR=opt['DR'],
                 z_floor=float(z_floor))
np.savez_compressed(W + opt['out'], V=X, F=F, uv=uv, panel=panel, cfg=json.dumps(cfg), dish=json.dumps(dish_info), win=dish)
