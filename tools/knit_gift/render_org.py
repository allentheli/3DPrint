"""Cycles render of the organizers: the cloth-simulated cushion tray (knit in the fabric's rest coordinates)
and the refined yarn skein with pens."""
import sys, json, numpy as np, bpy, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brender as B, trimesh, skein2
from knit_tile import NX, NY, SW, SH
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
opt = dict(tray='trayP_q1.npz', out='org', views='set', size=1000, samples=96, amp=0.75, color='214,196,166', pix=1.5,
           exposure=0.9, scale=0.95, pens=1, show='both', phone_in=0)
for a in sys.argv[1:]:
    k, v = a.split('=', 1); opt[k] = type(opt[k])(v)
YARN = [((c / 255 + 0.055) / 1.055) ** 2.4 for c in map(int, opt['color'].split(','))]
d = np.load(W + opt['tray']); V, F, uv, panel = d['V'].copy(), d['F'], d['uv'], d['panel']; cfg = json.loads(str(d['cfg']))
bb_ctr = (V.min(0)[:2] + V.max(0)[:2]) / 2; V[:, :2] -= bb_ctr; V[:, 2] -= V[:, 2].min()
V *= opt['scale']
TW, TL = cfg['TW'], cfg['TL']
ds = np.minimum.reduce([TW / 2 - np.abs(uv[:, 0]), uv[:, 1], TL - uv[:, 1]])
fade = np.clip((ds - 1.5) / 3.5, 0, 1)
tray_ctr = np.array([-78.0, -18.0]); V[:, :2] += tray_ctr
dish = json.loads(str(d['dish'])) if 'dish' in d.files else None
B.reset()
B.studio(center=(0, 0, 40), key=(-0.55, -0.75, 0.9), key_power=1.6e6, exposure=opt['exposure'])

def yarn_mat(name, knit):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt = mat.node_tree
    bs = nt.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*YARN, 1); bs.inputs['Roughness'].default_value = 0.78
    bs.inputs['Sheen Weight'].default_value = 0.25
    if knit:
        img = bpy.data.images.load(W + 'knit_tile.png'); img.colorspace_settings.name = 'Non-Color'
        tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img; tex.extension = 'REPEAT'; tex.interpolation = 'Cubic'
        uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'UVMap'; nt.links.new(uvn.outputs['UV'], tex.inputs['Vector'])
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'fade'
        mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
        nt.links.new(tex.outputs['Color'], mul.inputs[0]); nt.links.new(at.outputs['Fac'], mul.inputs[1])
        disp = nt.nodes.new('ShaderNodeDisplacement'); disp.inputs['Midlevel'].default_value = 0.0
        disp.inputs['Scale'].default_value = opt['amp']
        nt.links.new(mul.outputs[0], disp.inputs['Height'])
        nt.links.new(disp.outputs['Displacement'], nt.nodes['Material Output'].inputs['Displacement'])
        ramp = nt.nodes.new('ShaderNodeMapRange'); ramp.inputs['To Min'].default_value = 0.72
        nt.links.new(tex.outputs['Color'], ramp.inputs['Value'])
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1.0
        mix.inputs['A'].default_value = (*YARN, 1)
        nt.links.new(ramp.outputs['Result'], mix.inputs['B']); nt.links.new(mix.outputs['Result'], bs.inputs['Base Color'])
        mat.displacement_method = 'BOTH'
    return mat

# tray
ob = B.mesh('tray', V, F, mat=yarn_mat('yarn_knit', True))
ob.hide_render = opt['show'] == 'skein'
me = ob.data; uvl = me.uv_layers.new(name='UVMap'); loops = F.ravel()
uvl.data.foreach_set('uv', np.stack([uv[loops, 0] / (NX * SW), uv[loops, 1] / (NY * SH)], 1).astype(np.float32).ravel())
ca = me.color_attributes.new('fade', 'FLOAT_COLOR', 'POINT')
ca.data.foreach_set('color', np.repeat(fade[:, None], 4, 1).astype(np.float32).ravel())
sm = ob.modifiers.new('subd', 'SUBSURF'); sm.use_adaptive_subdivision = True; sm.adaptive_pixel_size = opt['pix']
sm.levels = 1; sm.render_levels = 3
if opt['phone_in'] and dish is not None:   # the phone (in a case) lying flat in the dish
    from shapely.geometry import box as sbox
    ph = trimesh.creation.extrude_polygon(sbox(-75.25 + 9, -38 + 9, 75.25 - 9, 38 - 9).buffer(9, resolution=12), 10.5)
    dc = (np.array(dish['ctr']) - bb_ctr) * opt['scale'] + tray_ctr
    win_ = d['win']; Vw = V[win_]
    zf_ = np.percentile(Vw[:, 2], 5)
    T4 = trimesh.transformations.rotation_matrix(np.radians(dish['rot']), [0, 0, 1]); T4[:3, 3] = [dc[0], dc[1], zf_ + 0.3]
    ph.apply_transform(T4)
    B.mesh('phone', ph.vertices, ph.faces, color=(0.045, 0.06, 0.08), rough=0.25)
# skein
sk_ctr = (72.0, 32.0)
parts, info = skein2.build(center=sk_ctr)
ym = yarn_mat('yarn_plain', False)
for prt in parts:
    o_ = B.mesh(prt['name'], prt['V'], prt['F'], mat=ym); o_.hide_render = opt['show'] == 'tray'
cav = trimesh.creation.cylinder(radius=info['r_in'], height=80, sections=64)
cav.apply_translation([sk_ctr[0], sk_ctr[1], info['z_rim'] - 41]); cav.invert()
cav_ob = None

items = [((-7, 5), (-0.20, 0.12), (66, 104, 152), 4.2), ((8, -3), (0.17, -0.06), (184, 78, 66), 4.0),
         ((1, 10), (0.03, 0.24), (52, 52, 56), 3.8), ((-3, -9), (-0.06, -0.21), (214, 172, 58), 3.6),
         ((5, 4), (0.12, 0.10), (150, 120, 190), 2.6)]
for k, ((px, py), (tx, ty), colr, rad) in enumerate(items if (opt['pens'] and opt['show'] != 'tray') else []):
    # each pen stands on the cavity floor and leans out, but passes through the opening with room to spare
    rim_xy = np.array([px + tx * 60, py + ty * 60]); rmax = info['r_in'] - rad - 2.0
    if np.linalg.norm(rim_xy) > rmax:
        rim_xy *= rmax / np.linalg.norm(rim_xy)
    base_xy = rim_xy * 0.25
    zb = info['floor_z'] + rad; base = np.array([sk_ctr[0] + base_xy[0], sk_ctr[1] + base_xy[1], zb])
    dvec = np.array([*(rim_xy - base_xy), info['z_rim'] - zb]); dvec /= np.linalg.norm(dvec)
    cyl = trimesh.creation.cylinder(radius=rad, height=145, sections=32)
    T4 = trimesh.geometry.align_vectors([0, 0, 1], dvec); T4[:3, 3] = base + dvec * 72.5; cyl.apply_transform(T4)
    lin = tuple(((c / 255 + 0.055) / 1.055) ** 2.4 for c in colr)
    B.mesh(f'pen{k}', cyl.vertices, cyl.faces, color=lin, rough=0.35)
print('tray extents', np.round(V.max(0) - V.min(0), 1), 'skein', round(info['width'], 1), round(info['height'], 1))
tgt = {'set': np.array([-3, 8, 38]), 'tray': np.array([tray_ctr[0], tray_ctr[1], 15]), 'skein': np.array([sk_ctr[0], sk_ctr[1], 55]), 'skeintop': np.array([sk_ctr[0], sk_ctr[1], 80])}
cams = {'set': (np.array([-270, -700, 360]), 75), 'tray': (np.array([-270, -580, 460]), 75), 'skein': (np.array([-150, -360, 120]), 75), 'skeintop': (np.array([-60, -150, 330]), 75)}
for vname in opt['views'].split(','):
    eye, lens = cams[vname]
    B.camera(tuple(tgt[vname] + eye), tuple(tgt[vname]), lens=lens)
    out = W + f'{opt["out"]}_{vname}.png'
    B.render(out, (opt['size'], opt['size']), opt['samples'])
    print('rendered', out, flush=True)
