"""Cycles mock-up of a printable knit piece (the mesh that gets printed, knit baked in): the tray or the skein pen
holder, in yarn color, with optional props (a phone in the tray, pens in the skein). `under` shows it turned over.
    python mock_piece.py tag=tray1 views=three,low,under [phone=1]
    python mock_piece.py tag=skein1 views=three,top [pens=1]"""
import sys, json, os, numpy as np, bpy, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brender as B
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
opt = dict(tag='tray1', views='three,low,under', size=900, samples=64, color='214,196,166', out='', exposure=0.9,
           phone=0, pens=0, lens=75.0, eye='', at='')
for a in sys.argv[1:]:
    k, v = a.split('=', 1); opt[k] = type(opt[k])(v)
out = opt['out'] or opt['tag'] + '_mock'
meta = json.load(open(W + f"{opt['tag']}_meta.json"))
lin = lambda c: [((x / 255 + 0.055) / 1.055) ** 2.4 for x in c]
YARN = lin(map(int, opt['color'].split(',')))
body = np.load(W + f"{opt['tag']}_body.npz")
Vb0, Fb = body['V'].astype(float), body['F']


def yarn():
    mat = bpy.data.materials.new('yarn'); mat.use_nodes = True
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*YARN, 1); bs.inputs['Roughness'].default_value = 0.8
    bs.inputs['Sheen Weight'].default_value = 0.2
    return mat


def phone_in_dish(Vb):
    """a phone in a case (150.5 x 76 x 10.5 mm) lying on the dish floor"""
    from shapely.geometry import box
    dish = meta['dish']; c = np.array(dish['ctr']) - meta['ctr']; th = np.radians(dish['rot'])
    rel = Vb[:, :2] - c; lx = np.cos(th) * rel[:, 0] + np.sin(th) * rel[:, 1]; ly = -np.sin(th) * rel[:, 0] + np.cos(th) * rel[:, 1]
    floor = (np.abs(lx) < 70) & (np.abs(ly) < 34)
    zf = np.percentile(Vb[floor, 2], 97)                   # rests on the knit's tops
    ph = trimesh.creation.extrude_polygon(box(-75.25 + 9, -38 + 9, 75.25 - 9, 38 - 9).buffer(9, resolution=12), 10.5)
    T = trimesh.transformations.rotation_matrix(th, [0, 0, 1]); T[:3, 3] = [c[0], c[1], zf]
    ph.apply_transform(T)
    return ph, zf


def pens_in(Vb):
    """a few pens and pencils standing in the centre-pull hole, leaning on its rim"""
    info = meta.get('info', {}); r = info.get('r_in', 19.0); zf = info.get('floor_z', 18.0)
    c = np.array(meta.get('center', [0.0, 0.0]))
    rng = np.random.default_rng(4); out = []
    for k in range(5):
        a = 2 * np.pi * k / 5 + 0.3; rr = r * 0.45
        foot = np.array([c[0] + rr * np.cos(a) * 0.6, c[1] + rr * np.sin(a) * 0.6, zf])
        tilt = np.radians(rng.uniform(6, 13)); ln = rng.uniform(140, 150)
        d = np.array([np.cos(a) * np.sin(tilt), np.sin(a) * np.sin(tilt), np.cos(tilt)])
        cyl = trimesh.creation.cylinder(radius=4.2, height=ln, sections=6 if k % 2 else 24)
        T = trimesh.geometry.align_vectors([0, 0, 1], d); T[:3, 3] = foot + d * ln / 2
        cyl.apply_transform(T); out.append(cyl)
    return out


def scene(view):
    B.reset()
    Vb = Vb0.copy()
    if view == 'under':                                    # turned over onto its top, to show the bottom
        Vb[:, 1:] *= -1; Vb[:, 2] -= Vb[:, 2].min()
    lo, hi = Vb.min(0), Vb.max(0)
    ctr = (lo + hi) / 2
    B.studio(center=(ctr[0], ctr[1], hi[2] * 0.45), key=(-0.55, -0.75, 0.9), key_power=2.4e6, exposure=opt['exposure'])
    B.mesh('piece', Vb, Fb, mat=yarn())
    if opt['phone'] and view != 'under':
        ph, _ = phone_in_dish(Vb)
        B.mesh('phone', ph.vertices, ph.faces, color=(0.045, 0.06, 0.08), rough=0.25)
    if opt['pens'] and view != 'under':
        cols = [(0.05, 0.12, 0.35), (0.6, 0.08, 0.06), (0.85, 0.65, 0.1), (0.05, 0.05, 0.05), (0.1, 0.35, 0.15)]
        for k, p in enumerate(pens_in(Vb)):
            B.mesh(f'pen{k}', p.vertices, p.faces, color=cols[k % 5], rough=0.4, smooth=False)
    return np.array([ctr[0], ctr[1], hi[2] * 0.4]), hi - lo


for v in opt['views'].split(','):
    tgt, ext = scene(v)
    s = max(ext[0], ext[1], ext[2] * 1.6) / 245.0         # camera distance follows the piece's size
    cams = dict(three=[-270, -580, 460], low=[-330, -640, 90], under=[-270, -580, 460], top=[-60, -150, 520],
                side=[-700, 0, 60], front=[0, -650, 200])
    if opt['at']:                                          # close-ups: at=x,y,z eye=x,y,z (mm, absolute)
        tgt = np.array([float(x) for x in opt['at'].split(',')])
    eye = np.array([float(x) for x in opt['eye'].split(',')]) if opt['eye'] else tgt + np.array(cams[v]) * s
    B.camera(tuple(eye), tuple(tgt), lens=opt['lens'])
    p = W + f'{out}_{v}.png'; B.render(p, (opt['size'], opt['size']), opt['samples']); print('rendered', p, flush=True)
