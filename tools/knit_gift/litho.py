"""The stand's lithophane: a curved photo plate (R 250 around the vertical, like the pressed plate) 152 x 102 mm with
corners r 9.7, smooth front, relief on the back (0.8 mm where bright, 3.0 where dark, darks lifted g**0.75 as on the
Mount Hood lamp), a 3 mm border at full thickness (it rests on the stand's ledge; the light only reaches the middle
146 x 96). Printed standing (102 tall), 100% infill.
Sharper (Allen, 2026-12-23, the printed tram photo: "it looks blurry, like it seems out of focus"): light spreads
sideways in the plastic over about the plate's thickness, so detail under 1-2 mm (eyes, smiles on 14-22 mm faces)
washes out. sharpen=<amount> sharp_r=<mm> sharpens the photo first (unsharp mask: detail at that size is boosted, so
after the spread it comes back closer to the photo; lithophane makers do the same). part=x0,y0,x1,y1 (mm from the
picture's top-left) builds only that piece of the picture, toned and sharpened exactly as in the whole one, for a small
test plate; notches=N cuts N small marks in its top edge to tell the pieces apart. <out>_glow.png: a simulation of the
lit print with light spreading 0.2 x the local thickness (a guess, not measured).
frame_t=<mm> keeps the frame (outside the picture) at that thickness when t_min/t_max change, so the photo still fits
its seat. The tram photo and spares (2026-12-23): t_min=0.6 t_max=2.4 frame_t=3.0 sharpen=1.3 sharp_r=0.8 (Allen,
after the simulation of 0.8-3.0 still looked blurry: "anyway to make it even better?"); about 40% more light through
than 0.8-3.0 and less sideways spread, darks a little less dark.
    python litho.py photo=<image> out=litho1      (no photo: the placeholder landscape)"""
import sys, json, numpy as np, os
from PIL import Image, ImageOps
from scipy.ndimage import map_coordinates, gaussian_filter
import manifold3d as m3d
from manifold3d import Manifold as M
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
opt = dict(photo='', out='litho1', w=152.0, h=102.0, r=9.7, iw=146.0, ih=96.0, t_min=0.8, t_max=3.0, front=0.5,
           RC=250.0, grid=0.25, press='press_U1h.json', crop='', clahe=0.0, sharpen=0.0, sharp_r=0.8, part='',
           notches=0, glow=0.2, frame_t=0.0)
for a in sys.argv[1:]:
    k, v = a.split('=', 1); opt[k] = type(opt[k])(v)


def picture():
    src = opt['photo'] or W + 'litho_placeholder.png'
    im = ImageOps.exif_transpose(Image.open(src)).convert('L')
    a = opt['iw'] / opt['ih']                                # crop the middle to the window's shape
    if opt['crop']:                                          # crop=x0,y0,x1,y1 in photo pixels; the height is fitted
        x0, y0, x1, y1 = map(float, opt['crop'].split(','))  # to the window's shape around the box's middle
        cy, h = (y0 + y1) / 2, (x1 - x0) / a
        im = im.crop((int(x0), int(cy - h / 2), int(x1), int(cy + h / 2)))
    Wi, Hi = im.size
    if Wi / Hi > a:
        nw = int(Hi * a); im = im.crop(((Wi - nw) // 2, 0, (Wi - nw) // 2 + nw, Hi))
    else:
        nh = int(Wi / a); im = im.crop((0, (Hi - nh) // 2, Wi, (Hi - nh) // 2 + nh))
    im = ImageOps.autocontrast(im, cutoff=0.5)
    g = np.asarray(im).astype(np.float32) / 255.0
    if opt['clahe'] > 0:                                     # local contrast (faces in shade), blended in by clahe
        from skimage import exposure
        g = (1 - opt['clahe']) * g + opt['clahe'] * exposure.equalize_adapthist(g, clip_limit=0.012).astype(np.float32)
    if opt['sharpen'] > 0:                                   # unsharp mask, radius in mm on the print
        ppm = g.shape[1] / opt['iw']
        g = np.clip(g + opt['sharpen'] * (g - gaussian_filter(g, opt['sharp_r'] * ppm)), 0, 1).astype(np.float32)
    return g


def glow(g, t_of):
    """the lit print, simulated: transmission exp(-1.1 t), spread sideways by glow x the local thickness (a guess),
    then 0.2 mm for the nozzle; g on the picture's own pixels"""
    ppm = g.shape[1] / opt['iw']
    t = t_of(g); T = np.exp(-1.1 * (t - opt['t_min']))
    ts = np.linspace(opt['t_min'], opt['t_max'], 6)
    stack = np.stack([gaussian_filter(T, max(opt['glow'] * tt, 0.05) * ppm) for tt in ts])
    k = np.clip((gaussian_filter(t, ppm) - ts[0]) / (ts[-1] - ts[0]) * (len(ts) - 1), 0, len(ts) - 1 - 1e-6)
    i = k.astype(int); f = k - i
    I = np.take_along_axis(stack, i[None], 0)[0] * (1 - f) + np.take_along_axis(stack, i[None] + 1, 0)[0] * f
    I = gaussian_filter(I, 0.2 * ppm); I = I / I.max()
    warm = np.array([255, 196, 128]) / 255.0
    return (np.clip((I[..., None] * warm) ** 0.9, 0, 1) * 255).astype(np.uint8)


def thickness(g):
    return opt['t_min'] + (1 - np.clip(g, 0, 1) ** 0.75) * (opt['t_max'] - opt['t_min'])


def slab(outer, inner):
    """closed solid between two (na x nz) grids (same as mount_hood_light._slab)"""
    na, nz, _ = outer.shape
    v = np.vstack([outer.reshape(-1, 3), inner.reshape(-1, 3)]); off = na * nz
    idx = lambda i, j: i * nz + j
    I, J = np.meshgrid(np.arange(na - 1), np.arange(nz - 1), indexing='ij')
    a, b, c, d = idx(I, J), idx(I + 1, J), idx(I + 1, J + 1), idx(I, J + 1)
    tris = [np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3),
            np.stack([a + off, c + off, b + off], -1).reshape(-1, 3), np.stack([a + off, d + off, c + off], -1).reshape(-1, 3)]
    def strip(e0, e1):
        return [np.stack([e0, e1, e1 + off], -1), np.stack([e0, e1 + off, e0 + off], -1)]
    i = np.arange(na - 1); j = np.arange(nz - 1)
    tris += strip(idx(i + 1, 0), idx(i, 0)) + strip(idx(i, nz - 1), idx(i + 1, nz - 1))
    tris += strip(idx(0, j), idx(0, j + 1)) + strip(idx(na - 1, j + 1), idx(na - 1, j))
    f = np.vstack([np.asarray(x).reshape(-1, 3) for x in tris]).astype(np.uint32)
    s = M(m3d.Mesh(vert_properties=v.astype(np.float32), tri_verts=f))
    if s.status() != m3d.Error.NoError or s.volume() < 0:
        s = M(m3d.Mesh(vert_properties=v.astype(np.float32), tri_verts=f[:, [0, 2, 1]]))
    assert s.status() == m3d.Error.NoError, s.status()
    return s


def build():
    o = opt; g0 = o['grid']
    nx, nt = int(round(o['w'] / g0)), int(round(o['h'] / g0))
    xs = -o['w'] / 2 + o['w'] * np.arange(nx + 1) / nx
    ts = -o['h'] / 2 + o['h'] * np.arange(nt + 1) / nt
    pic = gaussian_filter(picture(), 0.6)
    if o['part']:                                            # a piece of the picture, toned as the whole one
        ppm = pic.shape[1] / o['iw']
        px0, py0, px1, py1 = map(float, o['part'].split(','))
        pic = pic[int(round(py0 * ppm)):int(round(py1 * ppm)), int(round(px0 * ppm)):int(round(px1 * ppm))]
        o['iw'], o['ih'] = pic.shape[1] / ppm, pic.shape[0] / ppm
    Image.fromarray(glow(pic, thickness)).save(W + f"{o['out']}_glow.png")
    Hi, Wi = pic.shape
    X, T = np.meshgrid(xs, ts, indexing='ij')
    cols = (X + o['iw'] / 2) / o['iw'] * (Wi - 1); rows = (o['ih'] / 2 - T) / o['ih'] * (Hi - 1)
    g = map_coordinates(pic, [rows, cols], order=1, mode='nearest')
    t = thickness(g)
    inside = (np.abs(X) < o['iw'] / 2) & (np.abs(T) < o['ih'] / 2)
    t = np.where(inside, t, o['frame_t'] or o['t_max'])     # the frame: frame_t, else t_max
    nf = o['front'] - X ** 2 / (2 * o['RC'])                 # front face in the plate frame (out of the photo = +n)
    # print frame: x across, y = -n (front faces -y), z = t + h/2 (standing on its bottom edge)
    outer = np.stack([X, -nf, T + o['h'] / 2], -1)
    inner = np.stack([X, -(nf - t), T + o['h'] / 2], -1)
    s = slab(outer, inner)
    cs = m3d.CrossSection.square([o['w'] - 2 * o['r'], o['h'] - 2 * o['r']], center=True).offset(o['r'], m3d.JoinType.Round, 0.2, 48)
    cut = cs.extrude(60).rotate([90, 0, 0]).translate([0, 30, o['h'] / 2])   # rounded corners (prism along y)
    s = s ^ cut
    for i in range(o['notches']):                            # marks in the top edge: 1, 2, 3 ...
        x = (i - (o['notches'] - 1) / 2) * 3.0
        s = s - M.cube([1.2, 80, 1.5]).translate([x - 0.6, -40, o['h'] - 1.5])
    trans = np.exp(-1.1 * (t - o['t_min']))
    warm = np.array([255, 196, 128]) / 255.0
    prev = (np.clip((trans[..., None] * warm) ** 0.9, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(prev.transpose(1, 0, 2)[::-1]).save(W + f"{o['out']}_lit.png")
    return s


if __name__ == '__main__':
    s = build()
    mesh = s.to_mesh(); V = np.asarray(mesh.vert_properties)[:, :3]; F = np.asarray(mesh.tri_verts)
    print('litho', len(F), 'faces, volume %.1f cm3, bounds' % (s.volume() / 1000), np.round(V.min(0), 2), np.round(V.max(0), 2))
    # placed in the stand (plate frame -> world) for the mock-up
    pj = json.load(open(W + opt['press'])); C, e_up, e_n = map(np.array, (pj['C'], pj['e_up'], pj['e_n']))
    front = C - pj['opt']['depth'] * e_n
    lx, lt, ln = V[:, 0], V[:, 2] - opt['h'] / 2, -V[:, 1]
    Vw = front + np.outer(lx, [1.0, 0, 0]) + np.outer(lt, e_up) + np.outer(ln, e_n)
    np.savez_compressed(W + f"{opt['out']}.npz", V=V.astype(np.float32), F=F.astype(np.int32), Vw=Vw.astype(np.float32))
