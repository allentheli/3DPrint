"""Cycles render of a simulated stand: knit displacement in the fabric's own (rest) coordinates,
window cut where the photo plate sits, emissive lithophane, optional phone. Views like the v4 renders."""
import sys, json, numpy as np, bpy, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brender as B, trimesh
from knit_tile import NX, NY, SW, SH
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
opt = dict(src='', out='stand', views='photo,phone,side', size=900, samples=96, knit=1, amp=0.75, lit=1,
           color='214,196,166', clay=0, pix=1.5, phone='', exposure=0.9, cut=0, glow=1.3)
for a in sys.argv[1:]:
    k, v = a.split('=', 1); opt[k] = type(opt[k])(v)
d = np.load(W + opt['src']); V, F, uv, panel = d['V'].copy(), d['F'], d['uv'], d['panel']; cfg = json.loads(str(d['cfg']))
press = str(d['press']) if 'press' in d.files else ''
YARN = B_lin = [((c / 255 + 0.055) / 1.055) ** 2.4 for c in map(int, opt['color'].split(','))]
RL, L, BW = cfg['RL'], cfg['RL'] + cfg['BL'], cfg['BW']
# seam distance in the flat pattern
ds = np.minimum.reduce([BW / 2 - np.abs(uv[:, 0]), uv[:, 1], L - uv[:, 1], np.abs(uv[:, 1] - RL)])
fade = np.clip((ds - 1.5) / 3.5, 0, 1)
keep = np.ones(len(F), bool)
plate = None
if press:
    pj = json.load(open(W + press))
    C, e_up, e_n = map(np.array, (pj['C'], pj['e_up'], pj['e_n'])); o = pj['opt']
    rel = V - (C - o['depth'] * e_n)
    lx, lt, lz = rel @ np.array([1.0, 0, 0]), rel @ e_up, rel @ e_n
    lz = lz + lx ** 2 / (2 * o['RC'])                    # height above the curved plate front
    ww, wh, wr = 146.0, 96.0, 9.0
    qx, qy = np.abs(lx) - (ww / 2 - wr), np.abs(lt) - (wh / 2 - wr)
    dwin = np.hypot(np.clip(qx, 0, None), np.clip(qy, 0, None)) + np.minimum(np.maximum(qx, qy), 0) - wr
    inwin = (dwin < 0) & (lz > -6) & (lz < 4) & (panel == 1)
    if 'win' in d.files:
        inwin = d['win'] & (dwin < 0)
    if opt['cut'] == 1:
        keep = ~inwin[F].all(1)
    elif opt['cut'] == 2:   # exact cut along the photo's rounded rectangle
        import clipmesh
        near = (panel >= 0) & (lz < 14) & (lz > -10) & (dwin < 10)
        fade = fade * np.where(near, np.clip(dwin / 4.0, 0, 1) ** 1.5, 1.0)
        region = (panel >= 0) & (lz < 14) & (lz > -10) & (dwin < 12)
        fv = np.where(region, dwin, 50.0)
        fv = np.where(np.abs(fv) < 1e-4, 1e-4, fv)
        V, F, (uv, fade, panel) = clipmesh.clip(V, F, fv, [uv, fade, panel.astype(float)])
        panel = np.round(panel).astype(int)
        keep = np.ones(len(F), bool)
        print('exact window cut, faces', len(F))
    else:   # keep the cloth whole; the photo lies just in front of the pinned patch, knit fades out under it
        near = (panel >= 0) & (lz < 14) & (lz > -10) & (dwin < 10)
        fade = fade * np.where(near, np.clip((dwin - 1.0) / 5.0, 0, 1), 1.0)
    plate = trimesh.load(W + [c for c in pj['colliders'] if c['kind'] == 'plate'][0]['mesh'], process=False)
    print('window faces removed', int((~keep).sum()))
F2 = F[keep]
B.reset()
sc = bpy.context.scene
lo, hi = V.min(0), V.max(0)
ctr = (lo + hi) / 2
B.studio(center=(0, ctr[1], hi[2] * 0.45), key=(-0.55, -0.75, 0.9), key_power=2.4e6, exposure=opt['exposure'])
mat = bpy.data.materials.new('yarn'); mat.use_nodes = True; nt = mat.node_tree
bs = nt.nodes['Principled BSDF']
bs.inputs['Base Color'].default_value = (*YARN, 1); bs.inputs['Roughness'].default_value = 0.78
bs.inputs['Sheen Weight'].default_value = 0.25
ob = B.mesh('pillow', V, F2, mat=mat)
me = ob.data
uvl = me.uv_layers.new(name='UVMap')
loops = F2.ravel()
uvc = np.stack([uv[loops, 0] / (NX * SW), uv[loops, 1] / (NY * SH)], 1).astype(np.float32)
uvl.data.foreach_set('uv', uvc.ravel())
ca = me.color_attributes.new('fade', 'FLOAT_COLOR', 'POINT')
ca.data.foreach_set('color', np.repeat(fade[:, None], 4, 1).astype(np.float32).ravel())
if opt['knit'] and not opt['clay']:
    img = bpy.data.images.load(W + 'knit_tile.png'); img.colorspace_settings.name = 'Non-Color'
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img; tex.extension = 'REPEAT'; tex.interpolation = 'Cubic'
    uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'UVMap'
    nt.links.new(uvn.outputs['UV'], tex.inputs['Vector'])
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'fade'
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(tex.outputs['Color'], mul.inputs[0]); nt.links.new(at.outputs['Fac'], mul.inputs[1])
    disp = nt.nodes.new('ShaderNodeDisplacement'); disp.inputs['Midlevel'].default_value = 0.0
    disp.inputs['Scale'].default_value = opt['amp']
    nt.links.new(mul.outputs[0], disp.inputs['Height'])
    nt.links.new(disp.outputs['Displacement'], nt.nodes['Material Output'].inputs['Displacement'])
    # darken the gaps between stitches a touch (yarn shadowing)
    ramp = nt.nodes.new('ShaderNodeMapRange'); ramp.inputs['To Min'].default_value = 0.72
    nt.links.new(tex.outputs['Color'], ramp.inputs['Value'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1.0
    mix.inputs['A'].default_value = (*YARN, 1)
    nt.links.new(ramp.outputs['Result'], mix.inputs['B'])
    nt.links.new(mix.outputs['Result'], bs.inputs['Base Color'])
    mat.displacement_method = 'BOTH'
    sm = ob.modifiers.new('subd', 'SUBSURF'); sm.use_adaptive_subdivision = True; sm.adaptive_pixel_size = opt['pix']
    sm.levels = 1; sm.render_levels = 3
else:
    sm = ob.modifiers.new('subd', 'SUBSURF'); sm.levels = sm.render_levels = 1
if plate is not None:
    pm = B.material('plate', (0.92, 0.9, 0.86), 0.5)
    B.mesh('plate', plate.vertices, plate.faces, mat=pm)
    # lithophane picture on the plate front: a thin curved quad grid just in front of it
    from PIL import Image as I, ImageDraw as D, ImageFilter as Fi
    # placeholder landscape (sky, sun, hills, four people) until Allen's photo comes
    im = I.new('L', (730, 480), 0); dr = D.Draw(im)
    for y in range(480):
        dr.line([(0, y), (730, y)], fill=int(235 - 50 * y / 480))
    dr.ellipse([520, 60, 600, 140], fill=250)
    dr.polygon([(0, 260), (120, 170), (230, 230), (360, 140), (500, 240), (620, 190), (730, 250), (730, 480), (0, 480)], fill=150)
    dr.polygon([(0, 340), (180, 290), (380, 330), (560, 285), (730, 320), (730, 480), (0, 480)], fill=105)
    def fig(x, base, h):
        r = h * 0.13; dr.ellipse([x - r, base - h, x + r, base - h + 2 * r], fill=55)
        dr.rounded_rectangle([x - h * 0.17, base - h + 2.1 * r, x + h * 0.17, base], radius=int(h * 0.12), fill=55)
    fig(250, 430, 150); fig(470, 430, 160); fig(330, 430, 95); fig(395, 430, 88)
    im = im.filter(Fi.GaussianBlur(2.2)); im.save(W + 'litho_placeholder.png')
    mk = I.new('L', (730, 480), 0)
    sx, sy = 730 / 152, 480 / 102
    D.Draw(mk).rounded_rectangle([3 * sx, 3 * sy, 149 * sx, 99 * sy], radius=int(9 * sx), fill=255)
    mk.save(W + 'litho_mask.png')
    nx_, ny_ = 80, 54
    xs = np.linspace(-76, 76, nx_); ts = np.linspace(-51, 51, ny_)
    Xg, Tg = np.meshgrid(xs, ts)
    P = (C - (o['depth'] - (0.3 if opt['cut'] else 1.7)) * e_n)[None, None] + Xg[..., None] * np.array([1, 0, 0]) + Tg[..., None] * e_up \
        + (-(Xg ** 2) / (2 * o['RC']))[..., None] * e_n
    idx = np.arange(nx_ * ny_).reshape(ny_, nx_)
    Fq = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    lm = bpy.data.materials.new('litho'); lm.use_nodes = True; lt_ = lm.node_tree
    tb = lt_.nodes['Principled BSDF']
    timg = lt_.nodes.new('ShaderNodeTexImage'); timg.image = bpy.data.images.load(W + 'litho_placeholder.png')
    # lit: warm glow through a lithophane (thin = bright); unlit: plain white plastic with a faint picture
    cr = lt_.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (0.20, 0.09, 0.03, 1) if opt['lit'] else (0.62, 0.6, 0.56, 1)
    cr.color_ramp.elements[1].color = (1.0, 0.86, 0.62, 1) if opt['lit'] else (0.80, 0.78, 0.74, 1)
    lt_.links.new(timg.outputs['Color'], cr.inputs['Fac'])
    if opt['lit']:
        tb.inputs['Base Color'].default_value = (0.0, 0.0, 0.0, 1)
        lt_.links.new(cr.outputs['Color'], tb.inputs['Emission Color']); tb.inputs['Emission Strength'].default_value = opt['glow']
    else:
        lt_.links.new(cr.outputs['Color'], tb.inputs['Base Color'])
    tb.inputs['Roughness'].default_value = 0.4
    if not opt['cut']:
        mimg = lt_.nodes.new('ShaderNodeTexImage'); mimg.image = bpy.data.images.load(W + 'litho_mask.png')
        mimg.image.colorspace_settings.name = 'Non-Color'
        lt_.links.new(mimg.outputs['Color'], tb.inputs['Alpha'])
    lo_ = B.mesh('litho', P.reshape(-1, 3), Fq, mat=lm)
    luv = lo_.data.uv_layers.new(name='UVMap')
    uvq = np.stack([(Xg.ravel() + 76) / 152, (Tg.ravel() + 51) / 102], 1)[Fq.ravel()].astype(np.float32)
    luv.data.foreach_set('uv', uvq.ravel())
phone_ob = None
if opt['phone']:
    import trimesh as T
    pm_ = T.load(W + opt['phone'], process=False)
    phone_ob = B.mesh('phone', pm_.vertices, pm_.faces, color=(0.045, 0.06, 0.08), rough=0.25)
tgt = np.array([0, ctr[1], hi[2] * 0.45])
cams = dict(photo=(tgt + np.array([-260, -560, 230]), 75), phone=(tgt + np.array([-260, -560, 230]), 75),
            side=(tgt + np.array([-560, 60, 260]), 75), front=(tgt + np.array([0, -600, 120]), 75),
            back=(tgt + np.array([330, 520, 260]), 75), top=(tgt + np.array([-60, -260, 620]), 75), profile=(tgt + np.array([-700, 0, 30]), 75))
for vname in opt['views'].split(','):
    if phone_ob is not None:
        phone_ob.hide_render = vname not in ('phone', 'side', 'profile')
    eye, lens = cams[vname]
    B.camera(tuple(eye), tuple(tgt), lens=lens)
    out = W + f'{opt["out"]}_{vname}.png'
    B.render(out, (opt['size'], opt['size']), opt['samples'])
    print('rendered', out, flush=True)
