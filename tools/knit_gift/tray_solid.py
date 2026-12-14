"""Printable cushion tray from the carved fluffy pillow (tray_carve.py, trayC7): one solid with the knit baked in, made
to print with no supports.

Pipeline as stand_solid.py: the cloth mesh is midpoint-subdivided (shape unchanged, fabric coordinates carried), turned
into a signed distance by ray parity and point-to-plane, then the underside is made printable: from the top down every
layer may reach at most `ang` degrees past the layer below it (each layer is grown to hold the one above, eroded by
pitch x tan(ang)); the material this adds sits under the pillow's lower curve, where it meets the table, so the visible
bulge keeps its shape. Then a flat base cut, marching cubes, and the knit displaced along the normals in the fabric's own
coordinates (fading at the bag seam, on the added underside and on the cut base).

ledge=1 (Allen, 2026-12-14: "I just want the actual tray area and rim of the area going into the tray to be flat, the
outline before that looks like a pillow that should stay"): the pillow stays (outline, puffy sides, bag seam), and
around the opening its top is made one level flat ledge at rim_z (cut where the pillow rose higher, filled out to
df_out mm from the floor's outline where it dipped), with tray walls (wall_deg, a rb foot, a k_in rounded lip) down to
the flat floor. The flat top, the walls and the floor carry the knit as one flat panel unrolled down the walls
(stitches the pillow's size), sewn to the pillow by a plain seam 2 mm below the top, just under its rounded outer edge.
knit_fill=0.6: the knit also on the printable fill (the 45-degree band under the pillow's lower curve, which shows from
the side), at that fraction of the full depth (0.6 keeps the bumps' undersides to specks); fill_blur=1.5 smooths the
fill's 0.5 mm layer steps first (sigma in voxels). With knit_fill (meant with ledge=1) the sides above the seam also
get even rows counted from the seam (kv pattern mm per mm), with a plain line corner_w mm wide up each corner.
    python tray_solid.py [src=trayC7.npz] [pitch=0.5] [ang=45] [out=tray1] [ledge=1 rim_z=59 df_out=19] [knit_fill=0.6 fill_blur=1.5]"""
import sys, os, json, numpy as np, trimesh
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solidlib import (W, log, densify, sdf, mc, knit_tile, sample_tile, uv_jacobians, fabric_uv, overhang, keep_main,
                      settle, printable_fill, sd_rr, sd_rr_normal, smin)
from scipy.spatial import cKDTree

opt = dict(src='trayC7.npz', pitch=0.5, ang=45.0, zcut=1.0, amp=0.75, out='tray1', max_edge=0.9, band=4.0, fill_k=3.0,
           knit_under=1.0, blur=1.0, ledge=0, rim_z=59.0, df_out=19.0, wall_deg=75.0, rb=5.0, k_in=3.0, k_cap=2.0,
           k_fill=3.0, seam_w=1.0, su=1.04, sv=1.09, knit_fill=0.0, fill_blur=0.0, kv=1.05, corner_w=0.6)
for a in sys.argv[1:]:
    k, v = a.split('=', 1); opt[k] = type(opt[k])(v) if k in opt else v

d = np.load(W + opt['src']); V0, F0, uv0, panel0 = d['V'].astype(float), d['F'], d['uv'], d['panel']
cfg = json.loads(str(d['cfg'])); TW, TL = cfg['TW'], cfg['TL']
dish = json.loads(str(d['dish']))
ctr = (V0.min(0)[:2] + V0.max(0)[:2]) / 2
V0[:, :2] -= ctr                                          # centred on the bed's origin
log('cloth', len(V0), 'verts', 'size', np.round(V0.max(0) - V0.min(0), 1).tolist())

# ---- dense surface (faces under max_edge), fabric coordinates carried
A0 = np.c_[uv0, panel0.astype(float)]
Vd, Fd, Ad = densify(V0, F0, A0, opt['max_edge'])
uvd, pnd = Ad[:, :2], Ad[:, 2]
md = trimesh.Trimesh(Vd, Fd, process=False); Nd = md.vertex_normals.copy()
log('dense', len(Vd), 'verts', len(Fd), 'faces; watertight', md.is_watertight)
Jd = uv_jacobians(Vd, Fd, uvd)

# ---- grid and distance
h = opt['pitch']
lo = Vd.min(0) - 4 * h - opt['band']; hi = Vd.max(0) + 4 * h + opt['band']
lo[2] = opt['zcut'] - 2 * h
n = np.ceil((hi - lo) / h).astype(int)
log('grid', n.tolist(), '%.0f M voxels' % (n.prod() / 1e6))
S = sdf(Vd, Fd, Nd, lo, h, n, opt['band'], 'tray')
if opt['blur'] > 0:                                       # takes out the faint steps point-to-plane leaves at creases
    S = ndimage.gaussian_filter(S, opt['blur'])           # (the bag seam); the knit comes after, so it stays sharp

# ---- flat ledge and tray walls (ledge=1)
if opt['ledge']:
    dc = np.array(dish['ctr'][:2]) - ctr; th = np.radians(dish['rot'])
    zf, Hr, ta = dish['z_floor'], opt['rim_z'], np.tan(np.radians(opt['wall_deg']))

    def dish_local(x, y):
        rx, ry = x - dc[0], y - dc[1]
        return np.cos(th) * rx + np.sin(th) * ry, -np.sin(th) * rx + np.cos(th) * ry

    def z_dish(df):
        return zf + np.where(df > 0, ta * (np.sqrt(df ** 2 + opt['rb'] ** 2) - opt['rb']), 0.0)

    xs = lo[0] + (np.arange(n[0]) + 0.5) * h; ys = lo[1] + (np.arange(n[1]) + 0.5) * h
    LX, LY = dish_local(*np.meshgrid(xs, ys, indexing='ij'))
    DF = sd_rr(LX, LY, dish['FW'], dish['FL'], dish['FR'])
    ZD = z_dish(DF); SL = np.where(DF > 0, ta * DF / np.sqrt(DF ** 2 + opt['rb'] ** 2), 0.0)
    for kz in range(n[2]):
        zk = lo[2] + (kz + 0.5) * h
        sk = S[:, :, kz]
        L = np.maximum.reduce([np.full_like(DF, zk - (Hr + 3.0)), DF - opt['df_out'], np.full_like(DF, zf - 2.0 - zk)])
        sk = smin(sk, L, opt['k_fill'])                           # fill out to df_out where the pillow dipped
        sk = -smin(-sk, -(zk - Hr) * np.ones_like(DF), opt['k_cap'])   # one level top, rounded where it meets the side
        sk = -smin(-sk, -(zk - ZD) / np.sqrt(1 + SL ** 2), opt['k_in'])  # the tray: flat floor, walls, rounded lip
        S[:, :, kz] = np.clip(sk, -opt['band'], opt['band'])
    log('flat ledge at z %.1f out to %.0f mm from the floor outline; walls %.0f degrees' % (Hr, opt['df_out'], opt['wall_deg']))

# ---- printable underside: top down, each layer holds the one above eroded by h*tan(ang)
Sf, added = printable_fill(S, h, opt['ang'], opt['band'], opt['fill_k'])
log('underside fill: %.1f cm3 added under the cushion' % (added / 1e3))
if opt['fill_blur'] > 0:                                  # the fill is built layer by layer: smooth its 0.5 mm steps
    wgt = np.clip(2 * ndimage.gaussian_filter((Sf < S - 0.05).astype(np.float32), 2.0), 0, 1)
    Sf = Sf * (1 - wgt) + ndimage.gaussian_filter(Sf, opt['fill_blur']) * wgt

# ---- flat base
z = lo[2] + (np.arange(n[2]) + 0.5) * h
Sf = np.maximum(Sf, (opt['zcut'] - z)[None, None, :])
Vm, Fm = mc(Sf, lo, h)
log('marching cubes', len(Vm), 'verts', len(Fm), 'faces')

# ---- knit in the fabric's own coordinates
mm = trimesh.Trimesh(Vm, Fm, process=False); Nm = mm.vertex_normals
uv, dd, ii = fabric_uv(Vm, Vd, uvd, Jd)
ds0 = np.minimum.reduce([TW / 2 - np.abs(uv[:, 0]), uv[:, 1], TL - uv[:, 1]])  # distance to the bag seam in the pattern
afac = np.ones(len(Vm)); corner = np.ones(len(Vm))
if opt['knit_fill'] > 0:
    # knit_fill (Allen, 2026-12-14: "the bottom sides of the tray has no knitted texture?"). Two places had none or a
    # smeared one. (1) The printable fill under the pillow's lower curve is off the cloth, so it was left plain: it now
    # takes the bottom panel's own fabric coordinates, carried out from the nearest cloth (they run on evenly: about
    # 1.4 pattern mm per mm of height on the 45-degree fill), shallower where it faces down (knit_fill) so it still
    # prints without supports. (2) The sim pulled the top panel taut up the sides: 2 times above 40 mm and 10 times in
    # the strip just above the seam (30-40 mm), so stitches were drawn out into vertical streaks. Across, the cloth is
    # fine. So above the seam each point keeps its cloth's across-coordinate and takes, as its distance from the panel's
    # edge, its distance on the surface from the seam below it: even rows of true-size stitches up to the ledge seam.
    # Front and back count from their seams, the ends from theirs; where they meet, a thin plain line runs up each
    # corner (a corner seam, as on a sewn cushion), since the two sides' stitches do not line up there.
    pe = np.c_[uvd[:, 1], TL - uvd[:, 1], uvd[:, 0] + TW / 2, TW / 2 - uvd[:, 0]]   # front, back, left end, right end
    dside = np.stack([cKDTree(Vd[pe[:, k] < 0.4]).query(Vm, workers=4)[0] for k in range(4)], 1)
    dist_seam = dside.min(1)                                  # to the seam the cloth itself is sewn along
    x, y, zv = Vm[:, 0], Vm[:, 1], Vm[:, 2]
    band = (zv > 36) & (zv < 44)
    d0 = np.abs(x[band]).max() - np.abs(y[band]).max()        # the corners' 45-degree lines: |x| - |y| = d0
    endside = (np.abs(x) - np.abs(y)) > d0
    k = np.where(endside, np.where(x < 0, 2, 3), np.where(y < 0, 0, 1))
    en = dside[np.arange(len(Vm)), k] * opt['kv']
    top = pnd[ii] > 0
    if opt['ledge']:
        top &= zv < opt['rim_z'] + 1.0
    for kk, (ax, base_, sg) in enumerate(((1, 0.0, 1), (1, TL, -1), (0, -TW / 2, 1), (0, TW / 2, -1))):
        s = top & (k == kk)
        uv[s, ax] = base_ + sg * en[s]
    dm = np.abs(np.abs(x) - np.abs(y) - d0) / np.sqrt(2)      # mm from the corner line, across
    corner = np.where(top, np.clip((dm - opt['corner_w']) / 2.0, 0, 1), 1.0)
    nn = Nm / np.maximum(np.linalg.norm(Nm, axis=1, keepdims=True), 1e-9)
    afac = 1 - (1 - opt['knit_fill']) * np.clip((-nn[:, 2] - 0.1) / 0.3, 0, 1)   # shallower where it faces down
    log('knit on the sides: rows from the seam on %d points above it (corner lines at |x|-|y| = %.1f); the fill below'
        ' in the bottom panel\'s own coordinates' % (top.sum(), d0))
else:
    dist_seam = cKDTree(Vm[(ds0 < 0.6) & (dd < 0.6)]).query(Vm, workers=4)[0]   # ... and on the surface
ddfade = np.clip(1 - (dd - 0.3) / 1.0, 0, 1) if opt['knit_fill'] <= 0 else np.ones(len(Vm))
seamfade = np.clip((dist_seam - 1.5) / 3.5, 0, 1) if opt['knit_fill'] > 0 else np.clip((ds0 - 1.5) / 3.5, 0, 1)
fade = seamfade * afac * corner * ddfade                  # on the cloth (and, with knit_fill, the fill)
fade *= np.clip((Vm[:, 2] - opt['zcut'] - 0.3) / 2.0, 0, 1)
fade *= np.where(pnd[ii] < -0.5, opt['knit_under'], 1.0)  # the bottom panel (knit_under=0: plain underneath)
if opt['ledge']:
    # the flat top, the walls and the floor: one flat panel of knit, unrolled down the walls; the pillow keeps its cloth's
    # own coordinates (off-cloth only where the ledge was filled or cut, so the hidden underside alone stays plain)
    x, y, zv = Vm[:, 0], Vm[:, 1], Vm[:, 2]
    lx, ly = dish_local(x, y)
    dfv = sd_rr(lx, ly, dish['FW'], dish['FL'], dish['FR'])
    ndx, ndy = sd_rr_normal(lx, ly, dish['FW'], dish['FL'], dish['FR'])
    d_open = (Hr - zf) / ta + opt['rb'] * 0.5
    dd_ = np.linspace(0, d_open + 8, 3001); wprof = np.c_[dd_, z_dish(dd_)]
    wseg = np.r_[0, np.cumsum(np.hypot(*np.diff(wprof, axis=0).T))]
    wall_arc = wseg[np.argmin(np.abs(wprof[:, 1] - Hr))] - wseg
    _, iw = cKDTree(wprof).query(np.c_[dfv, zv])
    in_dish = (dfv < d_open + opt['k_in']) & (zv < Hr - 0.2) & (zv > zf - 1.0)
    on_floor = in_dish & (zv < zf + 0.6) & (dfv < 0.5)
    panel = in_dish | (zv > Hr - 2.0)
    pu, pv = lx.copy(), ly.copy()
    wl = in_dish & ~on_floor
    ew = np.clip(wall_arc[iw] - (d_open - dfv), 0, None)
    pu[wl] -= ndx[wl] * ew[wl]; pv[wl] -= ndy[wl] * ew[wl]
    uv[panel, 0] = pu[panel] * opt['su']; uv[panel, 1] = pv[panel] * opt['sv']
    fade = np.where(panel, 1.0, seamfade * corner)
    fade *= np.where(panel, 1.0, afac) * np.where(zv < zf - 2.0, ddfade, 1.0)
    fade *= np.where(in_dish, 1.0, np.clip((np.abs(zv - (Hr - 2.0)) - 0.3) / opt['seam_w'], 0, 1))   # the seam
    fade *= np.where(in_dish, np.clip((np.hypot(dfv, zv - zf) - 1.5) / 2.5, 0, 1), 1.0)  # floor seam
    fade *= np.clip((zv - opt['zcut'] - 0.3) / 2.0, 0, 1)
    fade *= np.where(pnd[ii] < -0.5, opt['knit_under'], 1.0)
tile = knit_tile()
hgt = sample_tile(tile, uv[:, 0], uv[:, 1]) * fade * opt['amp']
Vk, flip, nfix = settle(Vm, Fm, Nm, hgt)
log('knit: %d faces folded at slivers, smoothed; %d left' % (nfix, len(flip)))
np.savez_compressed(W + f"{opt['out']}_diag.npz", Vm=Vm.astype(np.float32), Fm=Fm.astype(np.int32), fade=fade.astype(np.float16),
                    dd=dd.astype(np.float16), flip=flip)
Vk[:, 2] -= opt['zcut']                                   # stands on z = 0
mk, nc = keep_main(Vk, Fm)
log('kept the main piece of', nc)
vol = mk.volume / 1e6
bb = mk.bounds
base = mk.area_faces[(mk.face_normals[:, 2] < -0.99) & (mk.triangles_center[:, 2] < 0.05)].sum() / 100
ov60, ov45 = overhang(mk, 60.0), overhang(mk, 45.0)
info = dict(watertight=bool(mk.is_watertight), winding=bool(mk.is_winding_consistent), volume_L=round(vol, 3),
            bounds=np.round(bb, 1).tolist(), size=np.round(bb[1] - bb[0], 1).tolist(), base_cm2=round(base, 1),
            overhang60_cm2=round(ov60, 1), overhang45_cm2=round(ov45, 1), dish=dish, ctr=ctr.tolist(), opt=opt)
if opt['ledge']:
    V = mk.vertices; lx, ly = dish_local(V[:, 0], V[:, 1])
    on_top = (V[:, 2] > opt['rim_z'] - opt['zcut'] - 3) & (sd_rr(lx, ly, dish['FW'], dish['FL'], dish['FR']) > d_open + opt['k_in'])
    info['rim_top'] = np.round(np.percentile(V[on_top, 2], [0, 5, 50, 95, 100]), 2).tolist()
    info['floor_z'] = round(zf - opt['zcut'], 2)
log(json.dumps(info))
np.savez_compressed(W + f"{opt['out']}_body.npz", V=mk.vertices.astype(np.float32), F=mk.faces.astype(np.int32))
json.dump(info, open(W + f"{opt['out']}_meta.json", 'w'), indent=1)
log('done')
