"""Shared pieces for the knit print models (tray_solid.py, skein_solid.py): voxel occupancy by ray parity, a signed
distance near a dense surface, smooth min, marching cubes, the knit tile and the fabric-coordinate Jacobians that carry
it onto the marching-cubes surface. stand_solid.py keeps its own copies (it reads its options at import), the same code."""
import os, time, numpy as np, trimesh
from scipy.spatial import cKDTree
from scipy import ndimage
from PIL import Image

W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
NX, NY, SW, SH = 8, 10, 4.2, 3.4                            # knit tile (stitches, mm) as in knit_tile.py / renders
T0 = time.time()


def log(*a):
    print('[%5.0f s]' % (time.time() - T0), *a, flush=True)


def densify(V, F, A, max_edge=1.0, rounds=8):
    """midpoint-subdivide the faces with an edge over max_edge (shape unchanged), carrying vertex attributes A"""
    for _ in range(rounds):
        e = np.linalg.norm(V[F[:, [1, 2, 0]]] - V[F], axis=2).max(1)
        idx = np.nonzero(e > max_edge)[0]
        if not len(idx):
            break
        V, F, At = trimesh.remesh.subdivide(V, F, face_index=idx, vertex_attributes={'a': A})
        A = At['a']
    return V, F, A


def occupancy(V, F, lo, h, n):
    """inside test at voxel centres by ray parity along +z (winding sum)"""
    tri = V[F]; a = tri[:, :, :2]
    e1, e2 = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]
    det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
    ok = np.abs(det) > 1e-12
    tri, a, e1, e2, det = tri[ok], a[ok], e1[ok], e2[ok], det[ok]
    ox, oy = lo[0] + 1.2345e-4 * h, lo[1] + 2.3456e-4 * h
    i0 = np.ceil((a[:, :, 0].min(1) - ox) / h - 0.5).astype(int); i1 = np.floor((a[:, :, 0].max(1) - ox) / h - 0.5).astype(int)
    j0 = np.ceil((a[:, :, 1].min(1) - oy) / h - 0.5).astype(int); j1 = np.floor((a[:, :, 1].max(1) - oy) / h - 0.5).astype(int)
    D = np.zeros((n[0], n[1], n[2] + 1), np.int16)
    K = int(max((i1 - i0).max(), (j1 - j0).max())) + 1
    sgn = np.where(det < 0, 1, -1).astype(np.int16)      # outward normal down: entering the solid going up
    for di in range(K):
        for dj in range(K):
            i, j = i0 + di, j0 + dj
            s = (i <= i1) & (j <= j1)
            if not s.any():
                continue
            px = ox + (i[s] + 0.5) * h; py = oy + (j[s] + 0.5) * h
            A0 = a[s, 0]; E1, E2, De = e1[s], e2[s], det[s]
            l1 = ((px - A0[:, 0]) * E2[:, 1] - (py - A0[:, 1]) * E2[:, 0]) / De
            l2 = ((py - A0[:, 1]) * E1[:, 0] - (px - A0[:, 0]) * E1[:, 1]) / De
            inside = (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
            if not inside.any():
                continue
            Tz = tri[s][:, :, 2]
            z = Tz[:, 0] + l1 * (Tz[:, 1] - Tz[:, 0]) + l2 * (Tz[:, 2] - Tz[:, 0])
            k = np.floor((z - lo[2]) / h - 0.5).astype(int) + 1
            ii, jj, kk = i[s][inside], j[s][inside], np.clip(k[inside], 0, n[2])
            good = (ii >= 0) & (ii < n[0]) & (jj >= 0) & (jj < n[1])
            np.add.at(D, (ii[good], jj[good], kk[good]), sgn[s][inside][good])
    return np.cumsum(D, axis=2, dtype=np.int16)[:, :, :n[2]] > 0


def sdf(V, F, N, lo, h, n, band, name='mesh'):
    """signed distance (negative inside) within `band` of the surface: point-to-plane to the nearest dense vertex"""
    occ = occupancy(V, F, lo, h, n)
    log(name, 'occupancy %.3f L' % (int(occ.sum()) * h ** 3 / 1e6))
    edge = occ ^ ndimage.binary_erosion(occ)
    nb = ndimage.distance_transform_edt(~edge, return_distances=True).astype(np.float32) * h <= band + h
    idx = np.nonzero(nb)
    P = lo + (np.stack(idx, 1) + 0.5) * h
    tree = cKDTree(V)
    dist = np.empty(len(P), np.float32)
    for c0 in range(0, len(P), 4_000_000):
        Pc = P[c0:c0 + 4_000_000]
        dd, ii = tree.query(Pc, workers=4)
        pp = np.abs(np.einsum('ij,ij->i', Pc - V[ii], N[ii]))
        dist[c0:c0 + 4_000_000] = np.minimum(dd, pp)
    S = np.full(n, band, np.float32)
    S[idx] = np.minimum(dist, band)
    S[occ] *= -1
    return S


def smin(a, b, k):
    hh = np.clip(k - np.abs(a - b), 0, None) / k
    return np.minimum(a, b) - hh * hh * k * 0.25


def mc(S, lo, h, level=0.0):
    from skimage.measure import marching_cubes
    Vm, Fm, _, _ = marching_cubes(S, level=level, spacing=(h, h, h), allow_degenerate=False)
    return Vm + lo + 0.5 * h, Fm


def knit_tile(name='knit_tile.png'):
    """the knit height tile written by knit_tile.py (knit_tile_bold.png: the bold stitch, BOLD_SW x BOLD_SH)"""
    im = np.asarray(Image.open(W + name)).astype(np.float32) / 65535.0
    return im[::-1]                                       # row 0 = bottom, as Blender reads UVs


BOLD_SW, BOLD_SH = 5.4, 3.9                                 # the bold stitch (knit_tile.py STYLES['bold'])


def sample_tile(tile, u, v, sw=SW, sh=SH):
    Hp, Wp = tile.shape
    x = (u / (NX * sw)) % 1.0 * Wp - 0.5; y = (v / (NY * sh)) % 1.0 * Hp - 0.5
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = x - x0; fy = y - y0
    x0 %= Wp; y0 %= Hp; x1 = (x0 + 1) % Wp; y1 = (y0 + 1) % Hp
    return (tile[y0, x0] * (1 - fx) * (1 - fy) + tile[y0, x1] * fx * (1 - fy) + tile[y1, x0] * (1 - fx) * fy
            + tile[y1, x1] * fx * fy)


def uv_jacobians(V, F, uv):
    """per vertex, d(uv)/d(xyz) (2x3), so a point near the surface gets the fabric coordinates of its own spot"""
    E1, E2 = V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]
    D1, D2 = uv[F[:, 1]] - uv[F[:, 0]], uv[F[:, 2]] - uv[F[:, 0]]
    E = np.stack([E1, E2], 2)
    Dm = np.stack([D1, D2], 2)
    G = np.einsum('mji,mjk->mik', E, E)
    Gi = np.linalg.inv(G + np.eye(2) * 1e-12)
    Jf = np.einsum('mab,mbc,mdc->mad', Dm, Gi, E)
    J = np.zeros((len(V), 2, 3)); cnt = np.zeros(len(V))
    for c in range(3):
        np.add.at(J, F[:, c], Jf); np.add.at(cnt, F[:, c], 1)
    return J / cnt[:, None, None]


def fabric_uv(Vm, Vd, uvd, Jd):
    """fabric coordinates at the marching-cubes vertices, and their distance from the cloth surface"""
    dd, ii = cKDTree(Vd).query(Vm, workers=4)
    return uvd[ii] + np.einsum('mij,mj->mi', Jd[ii], Vm - Vd[ii]), dd, ii


def overhang(m, deg=60.0, zmin=0.3):
    """area (cm2) of faces facing down past `deg` from vertical (Bambu's default support threshold is 30 degrees
    from horizontal, the same thing), above the first layer"""
    nz = m.face_normals[:, 2]
    zc = m.triangles_center[:, 2]
    sel = (nz < -np.cos(np.radians(90 - deg)) + 1e-9) & (zc > zmin)
    return m.area_faces[sel].sum() / 100


def keep_main(V, F):
    m = trimesh.Trimesh(V, F, process=False)
    comps = m.split(only_watertight=False)
    big = max(comps, key=lambda c: abs(c.volume))
    return big, len(comps)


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


def printable_fill(S, h, ang=45.0, band=4.0, k=3.0):
    """make a voxel solid print without supports: from the top down, every layer must hold the layer above eroded by
    h * tan(ang) (in 2D); where it does not, material is added (smooth-joined, radius k). Returns the new field and the
    added volume in mm3. A 3D distance cannot do this: under a flat underside it is the distance to that face, not the
    depth inside the layer."""
    step = h * np.tan(np.radians(ang))
    Sf = S.copy(); added = 0
    prev = None
    for kz in range(S.shape[2] - 1, -1, -1):
        sl = S[:, :, kz]
        if prev is not None and prev.any():
            din = ndimage.distance_transform_edt(prev) * h      # 2D depth inside the layer above
            dout = ndimage.distance_transform_edt(~prev) * h
            sd2 = np.where(prev, -din + 0.5 * h, dout - 0.5 * h)
            fill = sd2 + step                                     # that layer eroded by `step`
            need = (fill < 0) & (sl >= 0)
            if need.any():
                Sf[:, :, kz] = smin(sl, np.maximum(fill, -band), k)
                added += int(need.sum())
        prev = Sf[:, :, kz] < 0
    return Sf, added * h ** 3


def sd_rr(x, y, w, hgt, r):
    """2D signed distance to a rounded rectangle w x hgt, corner radius r (negative inside)"""
    qx, qy = np.abs(x) - (w / 2 - r), np.abs(y) - (hgt / 2 - r)
    return np.hypot(np.clip(qx, 0, None), np.clip(qy, 0, None)) + np.minimum(np.maximum(qx, qy), 0) - r


def sd_rr_normal(x, y, w, hgt, r):
    """outward unit direction of the rounded rectangle's distance field (the nearest outline point's normal)"""
    e = 1e-3
    gx = (sd_rr(x + e, y, w, hgt, r) - sd_rr(x - e, y, w, hgt, r)) / (2 * e)
    gy = (sd_rr(x, y + e, w, hgt, r) - sd_rr(x, y - e, w, hgt, r)) / (2 * e)
    g = np.hypot(gx, gy) + 1e-12
    return gx / g, gy / g


def coarse_base(V, F, eps=1e-3):
    """the flat base on the plate as a few big triangles instead of marching cubes' grid of tiny ones (same outline,
    same shape, a far smaller file): drop the faces lying in the plate's plane and fill each outline loop there again
    (ear clipping, the outline's own vertices, so the solid stays closed)"""
    import mapbox_earcut as earcut
    z0 = V[:, 2].min()
    flat = (V[F][:, :, 2] - z0).max(1) < eps
    F2 = F[~flat]
    de = np.r_[F2[:, [0, 1]], F2[:, [1, 2]], F2[:, [2, 0]]]
    key = de[:, 0].astype(np.int64) * len(V) + de[:, 1]
    rkey = de[:, 1].astype(np.int64) * len(V) + de[:, 0]
    bnd = de[~np.isin(key, rkey)]                         # edges with no twin: the hole left by the dropped faces
    nxt = dict(zip(bnd[:, 0].tolist(), bnd[:, 1].tolist()))
    new = []
    while nxt:
        start = next(iter(nxt)); loop = [start]; cur = nxt.pop(start)
        while cur != start:
            loop.append(cur); cur = nxt.pop(cur)
        loop = np.array(loop)
        tri = earcut.triangulate_float64(V[loop, :2].astype(np.float64), np.array([len(loop)], np.uint32))
        tri = loop[np.asarray(tri, dtype=np.int64).reshape(-1, 3)]
        p = V[tri][:, :, :2]
        area = (p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 2, 0] - p[:, 0, 0]) * (p[:, 1, 1] - p[:, 0, 1])
        tri[area > 0] = tri[area > 0][:, ::-1]               # face down, onto the plate
        new.append(tri)
    F3 = np.r_[F2, *new] if new else F2
    used = np.unique(F3); remap = np.full(len(V), -1); remap[used] = np.arange(len(used))
    return V[used], remap[F3], int(flat.sum())


def refine(V, F, sel):
    """split the selected faces 1-to-4 at their edge midpoints, and their neighbours just enough to stay closed (a face
    with one split edge in 2, with two in 3), so a watertight mesh stays watertight. The shape does not change (new
    points lie on the old faces); what it buys is twice the vertex density where a fine pattern is laid on afterwards."""
    m = len(F)
    E = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], axis=1)
    Eu, inv = np.unique(E, axis=0, return_inverse=True)
    fe = inv.reshape(3, m).T                                # per face: edges ab, bc, ca
    split = np.zeros(len(Eu), bool); split[fe[sel].ravel()] = True
    midx = np.full(len(Eu), -1, np.int64); midx[split] = len(V) + np.arange(split.sum())
    V2 = np.r_[V, (V[Eu[split, 0]] + V[Eu[split, 1]]) / 2]
    M = midx[fe]; s = M >= 0; cnt = s.sum(1)
    out = [F[cnt == 0]]
    # rotate each face so its pattern is canonical: one split -> on ab; two -> the unsplit one is ca
    r = np.zeros(m, np.int64)
    r[(cnt == 1) & s[:, 1]] = 1; r[(cnt == 1) & s[:, 2]] = 2
    r[(cnt == 2) & ~s[:, 0]] = 1; r[(cnt == 2) & ~s[:, 1]] = 2
    idx = (np.arange(3)[None, :] + r[:, None]) % 3
    Fr = np.take_along_axis(F, idx, 1); Mr = np.take_along_axis(M, idx, 1)
    a, b, c = Fr[:, 0], Fr[:, 1], Fr[:, 2]; mab, mbc, mca = Mr[:, 0], Mr[:, 1], Mr[:, 2]
    k = cnt == 1
    out += [np.c_[a, mab, c][k], np.c_[mab, b, c][k]]
    k = cnt == 2
    out += [np.c_[mab, b, mbc][k], np.c_[a, mab, mbc][k], np.c_[a, mbc, c][k]]
    k = cnt == 3
    out += [np.c_[a, mab, mca][k], np.c_[mab, b, mbc][k], np.c_[mca, mbc, c][k], np.c_[mab, mbc, mca][k]]
    return V2, np.concatenate(out).astype(F.dtype)


def simplify(V, F, eps=1e-3):
    """fewer triangles, same shape (Allen, 2026-12-19: "with that many triangles it will have a hard time slicing ...
    simplify without loosing detail"): pyfqmr's lossless mode merges triangles only while the quadric error stays under
    eps (1e-3: the surface moves at most about 0.02 mm, under the slicer's own 0.012 mm path resolution plus a hair, far
    under a 0.4 mm line or a 0.2 mm layer), so flat and smooth faces lose most of theirs and the knit keeps its own.
    It can leave a triangle doubled back on itself (a fin, a few dozen in millions): those pairs are dropped so the solid
    stays closed. Returns V, F."""
    import pyfqmr
    s = pyfqmr.Simplify(); s.setMesh(np.asarray(V, np.float64), np.asarray(F, np.int64))
    s.simplify_mesh_lossless(epsilon=eps, preserve_border=True, verbose=False)
    V2, F2, _ = s.getMesh()
    Fs = np.sort(F2, axis=1)
    _, inv, cnt = np.unique(Fs, axis=0, return_inverse=True, return_counts=True)
    inv = inv.ravel()
    keep = cnt[inv] == 1
    for g in np.nonzero(cnt > 1)[0]:                        # doubled faces: opposite pairs cancel, same-way copies keep one
        idx = np.nonzero(inv == g)[0]
        nrm = np.cross(V2[F2[idx, 1]] - V2[F2[idx, 0]], V2[F2[idx, 2]] - V2[F2[idx, 0]])
        ref = nrm[0]; same = (nrm @ ref) > 0
        if same.sum() != (~same).sum():
            keep[idx[same][0] if same.sum() > (~same).sum() else idx[~same][0]] = True
    F3 = F2[keep]
    used = np.unique(F3); remap = np.full(len(V2), -1); remap[used] = np.arange(len(used))
    return V2[used], remap[F3]


def uphill(N):
    """per vertex, the unit direction straight up along the surface (zero where the surface is level)"""
    z = np.array([0.0, 0.0, 1.0])
    t = z[None, :] - N[:, 2:3] * N
    n = np.linalg.norm(t, axis=1, keepdims=True)
    return np.where(n > 1e-6, t / np.maximum(n, 1e-12), 0.0)


def underfill(H_at, uv, Jt, N, scale, limit=60.0, step=0.2, reach=8.0):
    """knit that prints without extra supports. On a surface that faces down (a back leaning out, the lower half of a
    roll), the underside of each stitch tips further down than the surface itself, so a deep knit turns a printable
    35-degree wall into thousands of spots past 60 degrees that the slicer props up (the bold knit on the stand's back:
    22 cm2 above 20 mm, the classic 6). Here every stitch's underside is filled in, below the bump, at the steepest
    slope that keeps it within `limit` degrees of upright: going straight up the surface from a point, the knit may rise
    by at most tan(limit - surface angle) per mm. The tops and the grooves between the stitch columns keep their depth;
    upright and upward-facing surfaces are unchanged; an underside already past the limit (supported anyway) goes plain.
    H_at(u, v): the tile height (0..1); uv: each vertex's fabric coordinates; Jt: how uv moves per mm going uphill (the
    uv Jacobian times uphill(N)); N: the surface normals before the knit; scale: depth per vertex (amp times fades).
    Returns the heights to move each vertex out by."""
    th = np.degrees(np.arcsin(np.clip(-N[:, 2], -1, 1)))      # how far the surface faces down, from upright
    G = np.tan(np.radians(np.clip(limit - th, 0.0, 89.0)))
    h = H_at(uv[:, 0], uv[:, 1]) * scale
    out = h.copy()
    for k in range(1, int(reach / step) + 1):
        d = k * step
        idx = np.nonzero(G * d < scale)[0]                    # further up the fill would be below the knit anyway
        if not len(idx):
            break
        hu = H_at(uv[idx, 0] + d * Jt[idx, 0], uv[idx, 1] + d * Jt[idx, 1]) * scale[idx] - G[idx] * d
        out[idx] = np.maximum(out[idx], hu)
    return out
