"""The stand's lithophane: a curved photo plate (R 250 around the vertical, like the pressed plate) 152 x 102 mm with
corners r 9.7, smooth front, relief on the back (0.8 mm where bright, 3.0 where dark, darks lifted g**0.75 as on the
Mount Hood lamp), a 3 mm border at full thickness (it rests on the stand's ledge; the light only reaches the middle
146 x 96). Printed standing (102 tall), 100% infill.
    python litho.py photo=<image> out=litho1      (no photo: the placeholder landscape)"""
import sys, json, numpy as np, os
from PIL import Image, ImageOps
from scipy.ndimage import map_coordinates, gaussian_filter
import manifold3d as m3d
from manifold3d import Manifold as M
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
opt = dict(photo='', out='litho1', w=152.0, h=102.0, r=9.7, iw=146.0, ih=96.0, t_min=0.8, t_max=3.0, front=0.5,
           RC=250.0, grid=0.25, press='press_U1h.json', crop='', clahe=0.0)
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
    return g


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
    Hi, Wi = pic.shape
    X, T = np.meshgrid(xs, ts, indexing='ij')
    cols = (X + o['iw'] / 2) / o['iw'] * (Wi - 1); rows = (o['ih'] / 2 - T) / o['ih'] * (Hi - 1)
    g = map_coordinates(pic, [rows, cols], order=1, mode='nearest')
    t = thickness(g)
    inside = (np.abs(X) < o['iw'] / 2) & (np.abs(T) < o['ih'] / 2)
    t = np.where(inside, t, o['t_max'])
    nf = o['front'] - X ** 2 / (2 * o['RC'])                 # front face in the plate frame (out of the photo = +n)
    # print frame: x across, y = -n (front faces -y), z = t + h/2 (standing on its bottom edge)
    outer = np.stack([X, -nf, T + o['h'] / 2], -1)
    inner = np.stack([X, -(nf - t), T + o['h'] / 2], -1)
    s = slab(outer, inner)
    cs = m3d.CrossSection.square([o['w'] - 2 * o['r'], o['h'] - 2 * o['r']], center=True).offset(o['r'], m3d.JoinType.Round, 0.2, 48)
    cut = cs.extrude(60).rotate([90, 0, 0]).translate([0, 30, o['h'] / 2])   # rounded corners (prism along y)
    s = s ^ cut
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
