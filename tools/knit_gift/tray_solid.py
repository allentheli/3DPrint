"""Printable cushion tray from the carved fluffy pillow (tray_carve.py, trayC7): one solid with the knit baked in, made
to print with no supports.

Pipeline as stand_solid.py: the cloth mesh is midpoint-subdivided (shape unchanged, fabric coordinates carried), turned
into a signed distance by ray parity and point-to-plane, then the underside is made printable: from the top down every
layer may reach at most `ang` degrees past the layer below it (each layer is grown to hold the one above, eroded by
pitch x tan(ang)); the material this adds sits under the pillow's lower curve, where it meets the table, so the visible
bulge keeps its shape. Then a flat base cut, marching cubes, and the knit displaced along the normals in the fabric's own
coordinates (fading at the bag seam, on the added underside and on the cut base).
    python tray_solid.py [src=trayC7.npz] [pitch=0.5] [ang=45] [out=tray1]"""
import sys, os, json, numpy as np, trimesh
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solidlib import W, log, densify, sdf, mc, knit_tile, sample_tile, uv_jacobians, fabric_uv, overhang, keep_main, smin

opt = dict(src='trayC7.npz', pitch=0.5, ang=45.0, zcut=1.0, amp=0.75, out='tray1', max_edge=0.9, band=4.0, fill_k=3.0,
           knit_under=1.0, blur=1.0)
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

def folded(V, F, adj):
    """faces turned more than 100 degrees against a neighbour (a fold the knit made at a sliver)"""
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-30)[:, None]
    bad = (fn[adj[:, 0]] * fn[adj[:, 1]]).sum(1) < -0.17
    return np.unique(adj[bad].ravel())


def settle(Vm, Fm, Nm, hgt, passes=15):
    """marching cubes leaves near-zero-size sliver triangles, and the knit can push their corners past each other (dark
    specks in renders, tiny self-crossings in the print). The corners of such folds, and their neighbours, move to their
    neighbours' mean position a few times over: a smoothing of a fraction of a square millimetre right there."""
    import scipy.sparse as sp
    nv = len(Vm); e = np.r_[Fm[:, [0, 1]], Fm[:, [1, 2]], Fm[:, [2, 0]]]
    Adj = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(nv, nv)).tocsr(); Adj = ((Adj + Adj.T) > 0).astype(float)
    deg = np.maximum(np.asarray(Adj.sum(1)).ravel(), 1)
    adj = trimesh.Trimesh(Vm, Fm, process=False).face_adjacency
    Vk = Vm + Nm * hgt[:, None]
    first = None
    for _ in range(passes):
        bf = folded(Vk, Fm, adj)
        if first is None:
            first = len(bf)
        if not len(bf):
            break
        bad = np.zeros(nv, bool); bad[Fm[bf].ravel()] = True
        bad = bad | (Adj @ bad.astype(float) > 0)
        avg = (Adj @ Vk) / deg[:, None]
        Vk[bad] = avg[bad]
    return Vk, folded(Vk, Fm, adj), first


# ---- grid and distance
h = opt['pitch']
lo = Vd.min(0) - 4 * h - opt['band']; hi = Vd.max(0) + 4 * h + opt['band']
lo[2] = opt['zcut'] - 2 * h
n = np.ceil((hi - lo) / h).astype(int)
log('grid', n.tolist(), '%.0f M voxels' % (n.prod() / 1e6))
S = sdf(Vd, Fd, Nd, lo, h, n, opt['band'], 'tray')
if opt['blur'] > 0:                                       # takes out the faint steps point-to-plane leaves at creases
    S = ndimage.gaussian_filter(S, opt['blur'])           # (the bag seam); the knit comes after, so it stays sharp

# ---- printable underside: top down, each layer holds the one above eroded by h*tan(ang)
step = h * np.tan(np.radians(opt['ang']))
Sf = S.copy(); added = 0
prev = None
for kz in range(n[2] - 1, -1, -1):
    sl = S[:, :, kz]
    if prev is not None and prev.any():
        din = ndimage.distance_transform_edt(prev) * h      # 2D depth inside the layer above
        dout = ndimage.distance_transform_edt(~prev) * h
        sd2 = np.where(prev, -din + 0.5 * h, dout - 0.5 * h)  # 2D signed distance of the layer above
        fill = sd2 + step                                     # that layer eroded by `step`
        need = fill < 0
        if (need & (sl >= 0)).any():
            new = smin(sl, np.maximum(fill, -opt['band']), opt['fill_k'])
            added += int((need & (sl >= 0)).sum())
            Sf[:, :, kz] = new
    prev = Sf[:, :, kz] < 0
log('underside fill: %.1f cm3 added under the cushion' % (added * h ** 3 / 1e3))

# ---- flat base
z = lo[2] + (np.arange(n[2]) + 0.5) * h
Sf = np.maximum(Sf, (opt['zcut'] - z)[None, None, :])
Vm, Fm = mc(Sf, lo, h)
log('marching cubes', len(Vm), 'verts', len(Fm), 'faces')

# ---- knit in the fabric's own coordinates
mm = trimesh.Trimesh(Vm, Fm, process=False); Nm = mm.vertex_normals
uv, dd, ii = fabric_uv(Vm, Vd, uvd, Jd)
ds = np.minimum.reduce([TW / 2 - np.abs(uv[:, 0]), uv[:, 1], TL - uv[:, 1]])   # distance to the bag seam in the pattern
fade = np.clip((ds - 1.5) / 3.5, 0, 1)
fade *= np.clip(1 - (dd - 0.3) / 1.0, 0, 1)               # on the cloth only (not the added underside, not the base)
fade *= np.clip((Vm[:, 2] - opt['zcut'] - 0.3) / 2.0, 0, 1)
fade *= np.where(pnd[ii] < -0.5, opt['knit_under'], 1.0)  # the bottom panel (knit_under=0: plain underneath)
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
log(json.dumps(info))
np.savez_compressed(W + f"{opt['out']}_body.npz", V=mk.vertices.astype(np.float32), F=mk.faces.astype(np.int32))
json.dump(info, open(W + f"{opt['out']}_meta.json", 'w'), indent=1)
log('done')
