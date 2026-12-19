"""Knit tray in the Nuvia look, with the bold knit (Allen, 2026-12-19, after the reference models he sent: "Nuvia look
bold knit"). Our own shape, built from the Nuvia tray's proportions (measured, never its mesh): a padded fabric tray,
  - outer wall: upright, the padding pushing it out a little (bulge) above the middle, then rounding over into
  - a narrow rounded crest, and on the inside one long rounded shoulder that falls into
  - an upright lower inner wall and a flat floor big enough for Emma's phone in its case (150.5 x 76 mm) with room,
  - soft fabric folds on the inside shoulder and wall, bunched at the corners, fading before the floor,
  - the bold knit (knit_tile.py bold, 5.4 x 3.9 mm stitches, 1.4 mm deep) everywhere you see: stitch columns run up the
    outside, over the crest and down the inside, one row per 3.9 mm of cloth, the same number of stitches all the way
    round at every height (so they shrink a little toward the floor); the floor is its own panel, with a plain seam
    ring where it meets the wall, and the bottom is flat and plain.
Everything is one cross-section (distance in from the base outline, height) swept round a rounded rectangle, so the
solid is an exact distance field; the folds offset it; the voxels get the 45-degree printable fill as the other trays.
    python tray_nuvia.py [out=trayN4] [A=102] [B=65] [H=32] [pitch=0.25] [section_only=1]"""
import sys, os, json, numpy as np, trimesh
from scipy import ndimage
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solidlib import (W, log, mc, knit_tile, sample_tile, overhang, keep_main, settle, printable_fill, sd_rr, NX,
                      BOLD_SW, BOLD_SH, coarse_base, simplify)

opt = dict(out='trayN4', pitch=0.25, A=102.0, B=65.0, Rc=26.0, H=32.0, zf=3.0, Df=20.5, Dtop=2.2, bulge=2.0,
           t0=0.55, lean=0.3,
           crest_r=2.5, fillet=3.0, folds=1, fold_amp=3.2, seed=7, amp=1.4, tile='knit_tile_bold.png', ang=45.0,
           band=4.0, fill_k=3.0, seam=1.2, g2=0.04, section_only=0,
           simplify=0.004)   # fewer triangles, surface moved at most about 0.03 mm (0: off, as trayN3)
for a in sys.argv[1:]:
    k, v = a.split('=', 1); opt[k] = type(opt[k])(v) if k in opt else v
o = opt
A, B, Rc, H, zf, Df = o['A'], o['B'], o['Rc'], o['H'], o['zf'], o['Df']
a_, b_ = A - Rc, B - Rc                                    # half lengths of the straight sides

# ---- the cross-section, in (D, z): D = distance in from the base outline (negative = outside it)
oz = np.array([0, .156, .3125, .47, .625, .75, .844, .922, .969, 1.0]) * H
oD = np.array([0, -.375, -.675, -.9, -1.0, -.925, -.65, -.225, .075, .3]) * o['bulge']
D_out = PchipInterpolator(oz, oD, extrapolate=True)          # the outer wall, bulging out a little above the middle
def D_in(z):
    """the inner wall: a steep lean from the floor (lean of the way out), then one long rounded shoulder (a quarter
    ellipse from t0 of the height) up to the crest"""
    t = np.clip((z - zf) / (H - zf), 0, 1)
    tau = np.clip((t - o['t0']) / (1 - o['t0']), 0, 1)
    g = o['lean'] * t + (1 - o['lean']) * (1 - np.sqrt(1 - tau * tau))
    return Df - (Df - o['Dtop']) * g


g2 = o['g2']
Dg = np.arange(-8.0, B + 4.0, g2); Zg = np.arange(-2.0, H + 4.0, g2)
DD, ZZ = np.meshgrid(Dg, Zg, indexing='ij')
inside = (ZZ >= -1.5) & (ZZ <= H) & (DD >= D_out(np.clip(ZZ, 0, H))) & ((ZZ <= zf) | (DD <= D_in(ZZ)))


def sdf2(m):
    return (ndimage.distance_transform_edt(~m) - ndimage.distance_transform_edt(m)) * g2


# round the crest (an opening, upper part only: the base edge stays square on the plate) and fillet the floor
r = o['crest_r']
opened = sdf2(sdf2(inside) < -r) < r
inside = np.where(ZZ > H * 0.5, opened, inside)
f = o['fillet']
closed = sdf2(sdf2(inside) < f) < -f
inside = np.where((ZZ < zf + 3 * f) & (DD > Df - 3 * f), closed, inside)
S2 = sdf2(inside).astype(np.float32)

# the cross-section's outline, in order from the base of the outer wall up, over the crest, down to the floor's middle
from skimage.measure import find_contours
cs = max(find_contours(S2, 0.0), key=len)
P = np.c_[Dg[0] + cs[:, 0] * g2, Zg[0] + cs[:, 1] * g2]
keep = (P[:, 1] > 0.0) & (P[:, 0] < B - 1.0)              # not the base line, not the middle of the floor
i0 = np.argmin(np.where(keep, np.hypot(P[:, 0] - D_out(0.0), P[:, 1]), 1e9))
P = np.roll(P, -i0, axis=0)
if P[5, 1] < P[0, 1]:                                     # walk upward first
    P = P[::-1]; P = np.roll(P, 1, axis=0)
stop = np.nonzero((P[:, 1] < zf + 0.5) & (P[:, 0] > B - 2.0))[0]
P = P[:stop[0] + 1] if len(stop) else P
sig = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]  # cloth length from the base, along the cross-section
i_crest = np.argmax(P[:, 1]); s_crest = sig[i_crest]
i_floor = np.nonzero((P[:, 1] < zf + 0.15) & (np.arange(len(P)) > i_crest))[0][0]
s_floor = sig[i_floor]                                    # where the inner wall's fillet meets the flat floor
ptree = cKDTree(P)
log('cross-section: %.1f mm of cloth from the base to the crest, %.1f mm down to the floor; floor at D %.1f'
    % (s_crest, s_floor - s_crest, P[i_floor, 0]))
_, inear = ptree.query(np.c_[DD.ravel(), ZZ.ravel()], workers=4)
SIG2 = sig[inear].reshape(DD.shape).astype(np.float32)
if o['section_only']:                                     # a picture of the cross-section, then stop
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(12, 5)); ax.plot(P[:, 0], P[:, 1], 'k-', lw=1)
    ax.plot(*P[[i_crest, i_floor]].T, 'ro'); ax.set_aspect('equal'); ax.grid(alpha=.3); ax.invert_xaxis()
    ax.set_xlabel('mm in from the base outline'); ax.set_ylabel('height, mm')
    fig.savefig(W + o['out'] + '_section.png', dpi=110, bbox_inches='tight'); sys.exit()


def lookup(T, D, z, order=1):
    c = np.stack([(np.asarray(D) - Dg[0]) / g2, (np.asarray(z) - Zg[0]) / g2])
    return ndimage.map_coordinates(T, c.reshape(2, -1), order=order, mode='nearest').reshape(np.shape(D))


# ---- around the outline: each level's own rounded rectangle (corner radius Rc - D), its length as 0..1
def around(x, y, D):
    R = np.clip(Rc - D, 0.0, None)
    L4 = a_ + b_ + R * np.pi / 2
    ax, ay = np.abs(x), np.abs(y)
    qx, qy = ax - a_, ay - b_
    q1 = np.where((qx > 0) & (qy > 0), b_ + R * np.arctan2(qy, qx),
                  np.where(qx >= qy, np.clip(ay, 0, b_), b_ + R * np.pi / 2 + (a_ - np.clip(ax, 0, a_))))
    s = np.where(x >= 0, np.where(y >= 0, q1, 4 * L4 - q1), np.where(y >= 0, 2 * L4 - q1, 2 * L4 + q1))
    return s / (4 * L4)


# ---- the folds: ridges running down the inside, as a table over (around, down the cloth)
Dmid = 12.0
P_ref = 4 * (a_ + b_ + (Rc - Dmid) * np.pi / 2)              # mm around, measured halfway down the inside
rng = np.random.default_rng(o['seed'])
L_in = s_floor - s_crest
folds = []
cmid = np.array([b_ + (Rc - Dmid) * np.pi / 4])
L4m = P_ref / 4
corners = np.r_[cmid, 2 * L4m - cmid, 2 * L4m + cmid, 4 * L4m - cmid]
for c in corners:                                          # bunched at each corner: three closer ridges, fanning in
    for off in (-8.0, 0.0, 8.0):
        folds.append(dict(s=c + off + rng.uniform(-1.5, 1.5), a=rng.uniform(0.95, 1.25), w=rng.uniform(2.6, 3.4),
                          tilt=rng.uniform(-0.12, 0.12), st=rng.uniform(2.0, 4.0), en=rng.uniform(0.62, 0.82) * L_in))
cs_sorted = np.sort(corners)
for k in range(4):                                          # along each side: broad soft ridges 14-26 mm apart
    c0, c1 = cs_sorted[k], (cs_sorted[(k + 1) % 4] + (P_ref if k == 3 else 0))
    s = c0 + 12 + rng.uniform(0, 4)
    while s < c1 - 12:
        folds.append(dict(s=s, a=rng.uniform(0.8, 1.2), w=rng.uniform(4.5, 7.5), tilt=rng.uniform(-0.25, 0.25),
                          st=rng.uniform(2.5, 7.0), en=rng.uniform(0.45, 0.78) * L_in))
        s += rng.uniform(14, 26)
log('%d folds' % len(folds))
fs = np.arange(0, P_ref, 0.1); fsig = np.arange(s_crest - 2, s_floor + 2, 0.1)
FS, FG = np.meshgrid(fs, fsig, indexing='ij')
FT = np.zeros(FS.shape, np.float32)
ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
if o['folds']:
    for fd in folds:
        dsg = FG - s_crest
        ds = (FS - fd['s'] - fd['tilt'] * (dsg - L_in / 2) + P_ref / 2) % P_ref - P_ref / 2
        env = ss((dsg - fd['st']) / 6.0) * (1 - ss((dsg - fd['en'] + 9.0) / 9.0))
        FT = np.maximum(FT, (fd['a'] * np.exp(-(ds / fd['w']) ** 2) * env).astype(np.float32))
FT *= o['fold_amp']


def fold(snorm, sg):
    c = np.stack([(np.asarray(snorm) * P_ref) % P_ref / 0.1, (np.asarray(sg) - fsig[0]) / 0.1])
    return ndimage.map_coordinates(FT, c.reshape(2, -1), order=1, mode='nearest').reshape(np.shape(sg))


def field(x, y, z, D=None, sn=None):
    """the solid (negative inside), before the printable fill"""
    if D is None:
        D = -sd_rr(x, y, 2 * A, 2 * B, Rc)
    if sn is None:
        sn = around(x, y, D)
    S = lookup(S2, D, z)
    sg = lookup(SIG2, D, z, order=0)
    on_in = (sg > s_crest) & (sg < s_floor)
    return S - np.where(on_in, fold(sn, sg), 0.0)


# ---- voxels
h = o['pitch']
pad = o['bulge'] + 4
lo = np.array([-A - pad, -B - pad, -2 * h])
hi = np.array([A + pad, B + pad, H + o['fold_amp'] + 3])
n = np.ceil((hi - lo) / h).astype(int)
xs = lo[0] + (np.arange(n[0]) + 0.5) * h; ys = lo[1] + (np.arange(n[1]) + 0.5) * h
X, Y = np.meshgrid(xs, ys, indexing='ij')
D3 = -sd_rr(X, Y, 2 * A, 2 * B, Rc); SN3 = around(X, Y, D3)
S = np.empty(n, np.float32)
zz = lo[2] + (np.arange(n[2]) + 0.5) * h
for kz in range(n[2]):
    S[:, :, kz] = np.clip(field(X, Y, np.full_like(X, zz[kz]), D3, SN3), -o['band'], o['band'])
log('grid', n.tolist(), '%.0f M voxels' % (n.prod() / 1e6))
Sf, added = printable_fill(S, h, o['ang'], o['band'], o['fill_k'])
log('printable fill: %.2f cm3 added' % (added / 1e3))
Sf = np.maximum(Sf, (0.0 - zz)[None, None, :])              # flat base on the plate
del S
Vm, Fm = mc(Sf, lo, h)
del Sf
log('marching cubes', len(Vm), 'verts', len(Fm), 'faces')

# ---- the knit, in the cloth's own coordinates
mm = trimesh.Trimesh(Vm, Fm, process=False); Nm = mm.vertex_normals
x, y, zv = Vm[:, 0], Vm[:, 1], Vm[:, 2]
D = -sd_rr(x, y, 2 * A, 2 * B, Rc)
sn = around(x, y, D)
_, ip = ptree.query(np.c_[D, zv], workers=4)
sg = sig[ip]
nw = int(round(4 * (a_ + b_ + Rc * np.pi / 2) / BOLD_SW / NX)) * NX   # stitches round: a whole number of tiles
u = sn * nw * BOLD_SW
v = sg.copy()
fl = sg >= s_floor                                          # the floor: its own panel
u[fl] = x[fl]; v[fl] = y[fl]
fade = np.clip((np.abs(sg - s_floor) - o['seam']) / 1.5, 0, 1)   # plain seam ring round the floor
fade *= np.clip((zv - 0.3) / 2.0, 0, 1)                      # plain at the plate
fade *= np.where(zv < 0.05, 0.0, 1.0)
fade *= np.clip(1 - (field(x, y, zv, D, sn) - 0.3) / 1.0, 0, 1)  # off the designed surface = the added fill: plain
tile = knit_tile(o['tile'])
hgt = sample_tile(tile, u, v, BOLD_SW, BOLD_SH) * fade * o['amp']
Vk, flip, nfix = settle(Vm, Fm, Nm, hgt)
log('knit: %d faces folded at slivers, smoothed; %d left' % (nfix, len(flip)))
mk, nc = keep_main(Vk, Fm)
Vc, Fc, nflat = coarse_base(mk.vertices, mk.faces)
mk = trimesh.Trimesh(Vc, Fc, process=False)
log('flat base: %d tiny faces replaced; %d faces in all (was %d)' % (nflat, len(Fc), len(Fm)))
if o['simplify']:
    Vc, Fc = simplify(Vc, Fc, o['simplify'])
    mk = trimesh.Trimesh(Vc, Fc, process=False)
    log('simplified: %d faces' % len(Fc))
bb = mk.bounds
base = mk.area_faces[(mk.face_normals[:, 2] < -0.99) & (mk.triangles_center[:, 2] < 0.05)].sum() / 100
FW, FL = 2 * (A - P[i_floor, 0]), 2 * (B - P[i_floor, 0])
info = dict(watertight=bool(mk.is_watertight), winding=bool(mk.is_winding_consistent), volume_L=round(mk.volume / 1e6, 3),
            size=np.round(bb[1] - bb[0], 1).tolist(), base_cm2=round(base, 1), overhang60_cm2=round(overhang(mk, 60), 2),
            overhang45_cm2=round(overhang(mk, 45), 2), faces=int(len(mk.faces)), parts=int(nc), stitches_round=nw,
            floor_flat=[round(FW, 1), round(FL, 1)], floor_z=zf,
            dish=dict(ctr=[0.0, 0.0], rot=0.0, FW=round(FW, 1), FL=round(FL, 1), FR=round(max(Rc - P[i_floor, 0], 0), 1)),
            ctr=[0.0, 0.0], folds=len(folds), opt=o)
log(json.dumps(info))
np.savez_compressed(W + f"{o['out']}_body.npz", V=mk.vertices.astype(np.float32), F=mk.faces.astype(np.int32))
np.savez_compressed(W + f"{o['out']}_section.npz", P=P, sig=sig, s_crest=s_crest, s_floor=s_floor)
json.dump(info, open(W + f"{o['out']}_meta.json", 'w'), indent=1)
log('done')
