"""Cycles mock-up of the printable stand itself (the meshes that get printed, knit baked in): body + plug in yarn
color, the lithophane glowing (its lit preview on the plate front), optional phone; or exploded to show the parts.
    python mock_stand.py tag=stand2 views=photo,profile,back,explode"""
import sys, json, numpy as np, bpy, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brender as B
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
opt = dict(tag='stand2', litho='litho1', views='photo,profile,back', size=900, samples=64, color='214,196,166',
           phone='', out='', exposure=0.9, glow=2.0)
for a in sys.argv[1:]:
    k, v = a.split('=', 1); opt[k] = type(opt[k])(v)
out = opt['out'] or opt['tag'] + '_mock'
meta = json.load(open(W + f"{opt['tag']}_meta.json")); o = meta['opt']; zc = o['zcut']
pj = json.load(open(W + o['press'])); C, e_up, e_n = map(np.array, (pj['C'], pj['e_up'], pj['e_n']))
front = C - pj['opt']['depth'] * e_n - [0, 0, zc]
lin = lambda c: [((x / 255 + 0.055) / 1.055) ** 2.4 for x in c]
YARN = lin(map(int, opt['color'].split(',')))
body = np.load(W + f"{opt['tag']}_body.npz"); plug = np.load(W + f"{opt['tag']}_plug.npz")
lit = np.load(W + f"{opt['litho']}.npz")


def scene(explode=False, phone=False):
    B.reset()
    Vb = body['V'].astype(float)
    lo, hi = Vb.min(0), Vb.max(0)
    B.studio(center=(0, (lo[1] + hi[1]) / 2, hi[2] * 0.45), key=(-0.55, -0.75, 0.9), key_power=2.4e6, exposure=opt['exposure'])
    mat = bpy.data.materials.new('yarn'); mat.use_nodes = True
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*YARN, 1); bs.inputs['Roughness'].default_value = 0.8
    bs.inputs['Sheen Weight'].default_value = 0.2
    B.mesh('body', Vb, body['F'], mat=mat)
    s_ = o.get('puck_tilt', 0.0); ax = (e_n - s_ * e_up) / np.hypot(1.0, s_)   # the puck's axis (tilted with the back)
    dp = -ax * 70 if explode else 0
    B.mesh('plug', plug['V'].astype(float) + dp, plug['F'], mat=mat)
    # the lithophane: white plastic, glowing picture on its front
    dl = e_n * 70 if explode else 0
    B.mesh('litho', lit['Vw'].astype(float) - [0, 0, zc] + dl, lit['F'], color=(0.9, 0.9, 0.88), rough=0.5)
    nx, nt = 120, 80
    hw, hh = (o['rec_w'] - 0.6) / 2, (o['rec_h'] - 0.6) / 2      # the photo (76 x 51 at full size)
    xs = np.linspace(-hw, hw, nx + 1); ts = np.linspace(-hh, hh, nt + 1)
    X, T = np.meshgrid(xs, ts, indexing='ij')
    RC2 = 2 * pj['opt'].get('RC', 250.0)
    P = front + X[..., None] * [1, 0, 0] + T[..., None] * e_up + (o['litho_front'] + 0.08 - X ** 2 / RC2)[..., None] * e_n + dl
    I, J = np.meshgrid(np.arange(nx), np.arange(nt), indexing='ij')
    q = lambda i, j: i * (nt + 1) + j
    Fq = np.stack([q(I, J), q(I + 1, J), q(I + 1, J + 1), q(I, J + 1)], -1).reshape(-1, 4)
    lm = bpy.data.materials.new('glow'); lm.use_nodes = True; nt_ = lm.node_tree
    em = nt_.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = opt['glow']
    tx = nt_.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(W + f"{opt['litho']}_lit.png")
    nt_.links.new(tx.outputs['Color'], em.inputs['Color'])
    nt_.links.new(em.outputs['Emission'], nt_.nodes['Material Output'].inputs['Surface'])
    ob = B.mesh('glow', P.reshape(-1, 3), Fq, mat=lm)
    uvl = ob.data.uv_layers.new(name='UVMap')
    uvq = np.stack([(X.ravel() + 76) / 152, (T.ravel() + 51) / 102], 1)[Fq.ravel()].astype(np.float32)
    uvl.data.foreach_set('uv', uvq.ravel())
    if opt['phone'] and phone:                               # only the side view shows the phone (it hides the photo)
        import trimesh as T_
        pm = T_.load(W + opt['phone'], process=False)
        B.mesh('phone', pm.vertices - [0, 0, zc], pm.faces, color=(0.045, 0.06, 0.08), rough=0.25)
    return np.array([0, (lo[1] + hi[1]) / 2, hi[2] * 0.45])


cams = dict(photo=[-260, -560, 230], profile=[-700, 0, 30], back=[330, 520, 260], explode=[-520, 380, 300],
            front=[0, -600, 120], side=[-700, 0, 30], backlow=[260, 620, 70],
            backnear=[120, 230, 60], frontnear=[-90, -250, 40])   # close-ups of the knit (aimed lower down)
for v in opt['views'].split(','):
    tgt = scene(explode=(v == 'explode'), phone=(v == 'profile'))
    if v.endswith('near'):
        tgt = tgt + ([0, 40, -10] if v == 'backnear' else [0, -40, -25])
    B.camera(tuple(tgt + cams[v]), tuple(tgt), lens=75 if v != 'explode' else 62)
    p = W + f'{out}_{v}.png'; B.render(p, (opt['size'], opt['size']), opt['samples']); print('rendered', p, flush=True)
