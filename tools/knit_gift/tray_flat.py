"""Knit tray with a flat, level rim (Allen, 2026-12-14: "The edges or rim of the tray should be flush and flat like an
actual tray"). The cloth-sim pillow (tray_solid.py) pinches in at the middle of each side, so its border was only 18-21 mm
there and rose and dipped; this tray is built from its cross-section instead, like a padded fabric tray:

  - outline: a rounded rectangle (straight sides), A x B at the seam, corner radius Rc;
  - side: upright from the seam piping (a 1.4 mm bead at zs) up to a rounded shoulder (Rs across, sh_v tall) that meets
    the flat rim at H; below the seam it curves in toward the table (the hidden underside then gets the same 45-degree
    printable fill as tray_solid);
  - rim: flat and level all round, then a soft rounded inner edge (k_in) into the hollow;
  - hollow: the same as before (floor FW x FL, corner FR, walls wall_deg with a rb foot, depth below the rim).

The knit is laid in the fabric's own coordinates, unrolled: the top fabric runs from the seam up over the shoulder,
across the rim and down the walls (each point's knit position is the flat rim's plus the extra length of cloth over the
shoulder or down the wall), so stitches keep their size instead of stretching; the floor is its own panel (a plain seam
line where the walls meet it) and so is the part below the piping.
    python tray_flat.py [out=trayF1] [H=50] [A=121] [B=83] [Rc=40]"""
import sys, os, json, numpy as np, trimesh
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solidlib import (W, log, mc, knit_tile, sample_tile, overhang, keep_main, settle, printable_fill, sd_rr,
                      sd_rr_normal, smin)

opt = dict(out='trayF1', pitch=0.5, A=121.0, B=83.0, Rc=40.0, H=50.0, zs=26.0, Rs=10.0, sh_v=12.0, lo_v=14.0, lo_in=12.0,
           bead=1.4, bead_w=1.6, bulge=1.5, FW=160.0, FL=84.0, FR=20.0, depth=22.0, wall_deg=72.0, rb=6.0, k_in=5.0,
           ang=45.0, zcut=1.0, amp=0.75, band=4.0, fill_k=3.0, seam_fade=1.5)
for a in sys.argv[1:]:
    k, v = a.split('=', 1); opt[k] = type(opt[k])(v) if k in opt else v
o = opt
H, zs = o['H'], o['zs']
z_floor = H - o['depth']
ta = np.tan(np.radians(o['wall_deg']))


# ---- the side's cross-section: D_b(z) = how far in from the seam outline the surface is at height z
def ell(t):
    """quarter ellipse, 0 at t=0 (vertical tangent) to 1 at t=1 (horizontal tangent)"""
    t = np.clip(t, 0, 1)
    return 1 - np.sqrt(1 - t * t)


def D_b(z):
    z = np.asarray(z, float)
    up = o['Rs'] * ell((z - (H - o['sh_v'])) / o['sh_v'])                     # rounded shoulder into the flat rim
    lo = o['lo_in'] * ell(((o['lo_v']) - z) / o['lo_v'])                      # curls in toward the table
    pad = o['bulge'] * np.sin(np.clip(z / H, 0, 1) * np.pi)                   # the padding pushes the side out a little
    bead = o['bead'] * np.exp(-((z - zs) / o['bead_w']) ** 2)                 # the seam piping
    return up + lo - pad - bead


# the profile as a curve in (D, z), with arc length, for unrolling the fabric
zz = np.linspace(0, H, 4001)
prof = np.c_[D_b(zz), zz]
seg = np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]
i_s = np.argmin(np.abs(zz - zs))
arc_top = seg[-1] - seg                                    # cloth from a point up to the flat rim's start
arc_seam = np.abs(seg - seg[i_s])                          # cloth from the seam
prof_tree = cKDTree(prof)

# the wall's cross-section in (df, z): df = distance out from the floor's outline
d_open = o['depth'] / ta + o['rb'] * 0.5


def z_dish(df):
    return z_floor + np.where(df > 0, ta * (np.sqrt(df ** 2 + o['rb'] ** 2) - o['rb']), 0.0)


dd_ = np.linspace(0, d_open + 6, 3001)
wprof = np.c_[dd_, z_dish(dd_)]
wseg = np.r_[0, np.cumsum(np.hypot(*np.diff(wprof, axis=0).T))]
i_open = np.argmin(np.abs(wprof[:, 1] - H))
wall_arc = wseg[i_open] - wseg                             # cloth from the rim's inner edge down to a point (<0 above it)
wall_tree = cKDTree(wprof)


def fields(x, y, z):
    """body field (negative inside), before the printable fill; x, y, z broadcast"""
    D = -sd_rr(x, y, 2 * o['A'], 2 * o['B'], o['Rc'])                       # inward distance from the seam outline
    body = np.maximum(D_b(z) - D, z - H)
    df = sd_rr(x, y, o['FW'], o['FL'], o['FR'])
    zd = z_dish(df)
    sl = np.where(df > 0, ta * df / np.sqrt(df ** 2 + o['rb'] ** 2), 0.0)
    cav = (z - zd) / np.sqrt(1 + sl ** 2)                  # material below the dish surface
    return -smin(-body, -cav, o['k_in'])                   # smooth max: rounded inner rim


# ---- voxels
h = o['pitch']
lo = np.array([-o['A'] - o['bead'] - 6, -o['B'] - o['bead'] - 6, o['zcut'] - 2 * h])
hi = np.array([o['A'] + o['bead'] + 6, o['B'] + o['bead'] + 6, H + 4])
n = np.ceil((hi - lo) / h).astype(int)
xs = lo[0] + (np.arange(n[0]) + 0.5) * h; ys = lo[1] + (np.arange(n[1]) + 0.5) * h
X, Y = np.meshgrid(xs, ys, indexing='ij')
S = np.empty(n, np.float32)
for kz in range(n[2]):
    S[:, :, kz] = np.clip(fields(X, Y, lo[2] + (kz + 0.5) * h), -o['band'], o['band'])
log('grid', n.tolist(), '%.0f M voxels' % (n.prod() / 1e6))
Sf, added = printable_fill(S, h, o['ang'], o['band'], o['fill_k'])
log('underside fill: %.1f cm3 added under the curl' % (added / 1e3))
z = lo[2] + (np.arange(n[2]) + 0.5) * h
Sf = np.maximum(Sf, (o['zcut'] - z)[None, None, :])
Vm, Fm = mc(Sf, lo, h)
log('marching cubes', len(Vm), 'verts')

# ---- knit in unrolled fabric coordinates
mm = trimesh.Trimesh(Vm, Fm, process=False); Nm = mm.vertex_normals
x, y, zv = Vm[:, 0], Vm[:, 1], Vm[:, 2]
D = -sd_rr(x, y, 2 * o['A'], 2 * o['B'], o['Rc'])
nox, noy = sd_rr_normal(x, y, 2 * o['A'], 2 * o['B'], o['Rc'])
df = sd_rr(x, y, o['FW'], o['FL'], o['FR'])
ndx, ndy = sd_rr_normal(x, y, o['FW'], o['FL'], o['FR'])
_, ip = prof_tree.query(np.c_[D, zv])                      # nearest point of the side's cross-section
_, iw = wall_tree.query(np.c_[df, zv])
in_dish = (df < d_open + 1.0) & (zv < H - 0.3)             # walls and floor
on_floor = in_dish & (zv < z_floor + 0.6) & (df < 0.5)
below = ~in_dish & (zv < zs)                               # under the piping: its own panel
u, v = x.copy(), y.copy()
side = ~in_dish & ~below & (D < o['Rs'] + 0.5)              # side above the piping and the shoulder
e = arc_top[ip] - (o['Rs'] - D)
u[side] += nox[side] * e[side]; v[side] += noy[side] * e[side]
wall = in_dish & ~on_floor
ew = np.clip(wall_arc[iw] - (d_open - df), 0, None)
u[wall] -= ndx[wall] * ew[wall]; v[wall] -= ndy[wall] * ew[wall]
eb = D - arc_seam[ip]                                      # unrolled from the piping inward
u[below] += nox[below] * eb[below]; v[below] += noy[below] * eb[below]
# fades: the piping, the seam where the walls meet the floor, the cut base, the hidden printable fill
fade = np.clip((np.abs(zv - zs) - o['seam_fade']) / 2.0, 0, 1)
dj = np.hypot(df, zv - z_floor)
fade *= np.where(in_dish, np.clip((dj - 1.5) / 2.5, 0, 1), 1.0)
fade *= np.clip((zv - o['zcut'] - 0.3) / 2.0, 0, 1)
fade *= np.clip(1 - (fields(x, y, zv) - 0.3) / 1.0, 0, 1)  # off the designed surface = the added fill: plain
tile = knit_tile()
hgt = sample_tile(tile, u, v) * fade * o['amp']
Vk, flip, nfix = settle(Vm, Fm, Nm, hgt)
log('knit: %d faces folded at slivers, smoothed; %d left' % (nfix, len(flip)))
Vk[:, 2] -= o['zcut']
mk, nc = keep_main(Vk, Fm)
bb = mk.bounds
base = mk.area_faces[(mk.face_normals[:, 2] < -0.99) & (mk.triangles_center[:, 2] < 0.05)].sum() / 100
# the rim: is it level? heights of the rim top (knit tops) all round
Dk = -sd_rr(mk.vertices[:, 0], mk.vertices[:, 1], 2 * o['A'], 2 * o['B'], o['Rc'])
rim = (Dk > o['Rs'] + 1) & (sd_rr(mk.vertices[:, 0], mk.vertices[:, 1], o['FW'], o['FL'], o['FR']) > d_open + o['k_in'] + 1) & \
      (mk.vertices[:, 2] > o['H'] - o['zcut'] - 4)                 # the top only, not the base under it
rz = mk.vertices[rim, 2]
info = dict(watertight=bool(mk.is_watertight), winding=bool(mk.is_winding_consistent), volume_L=round(mk.volume / 1e6, 3),
            size=np.round(bb[1] - bb[0], 1).tolist(), base_cm2=round(base, 1), overhang60_cm2=round(overhang(mk, 60), 1),
            rim_top=[round(float(rz.min()), 2), round(float(np.percentile(rz, 50)), 2), round(float(rz.max()), 2)],
            floor_z=round(z_floor - o['zcut'], 1), dish=dict(ctr=[0.0, 0.0], rot=0.0, FW=o['FW'], FL=o['FL'], FR=o['FR']),
            ctr=[0.0, 0.0], opt=o)
log(json.dumps(info))
np.savez_compressed(W + f"{o['out']}_body.npz", V=mk.vertices.astype(np.float32), F=mk.faces.astype(np.int32))
json.dump(info, open(W + f"{o['out']}_meta.json", 'w'), indent=1)
log('done')
