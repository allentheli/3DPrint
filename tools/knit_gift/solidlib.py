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


def knit_tile():
    im = np.asarray(Image.open(W + 'knit_tile.png')).astype(np.float32) / 65535.0
    return im[::-1]                                       # row 0 = bottom, as Blender reads UVs


def sample_tile(tile, u, v):
    Hp, Wp = tile.shape
    x = (u / (NX * SW)) % 1.0 * Wp - 0.5; y = (v / (NY * SH)) % 1.0 * Hp - 0.5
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
