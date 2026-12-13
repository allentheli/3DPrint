"""Yarn-skein pen holder, refined from v4's build_skein: same oval skein of plied bands crossing in an X,
plus an uneven top edge and a few loose plied strands wrapping over the shoulder near the opening."""
import numpy as np

def grid_faces(nr, nc):
    idx = np.arange(nr * nc).reshape(nr, nc)
    a = idx[:-1, :-1].ravel(); b = idx[:-1, 1:].ravel(); c = idx[1:, :-1].ravel(); d = idx[1:, 1:].ravel()
    return np.concatenate([np.stack([a, c, b], 1), np.stack([b, c, d], 1)])

def smax0(z, e=1.5):
    return 0.5 * (z + np.sqrt(z * z + e * e))

def tube(path, rad, nseg=10):
    """Tube along a polyline; rad may vary per point (tapered ends)."""
    T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    ref = np.where(np.abs(T[:, 2:3]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]])
    N = np.cross(T, ref); N /= np.linalg.norm(N, axis=1, keepdims=True); Bn = np.cross(T, N)
    ang = np.linspace(0, 2 * np.pi, nseg, endpoint=False)
    rad = np.broadcast_to(rad, (len(path),))
    V = path[:, None] + rad[:, None, None] * (np.cos(ang)[None, :, None] * N[:, None] + np.sin(ang)[None, :, None] * Bn[:, None])
    V = V.reshape(-1, 3)
    i = np.arange(len(path) - 1)[:, None] * nseg; j = np.arange(nseg)[None]; j1 = (j + 1) % nseg
    F = np.concatenate([np.stack([i + j, i + nseg + j, i + j1], -1).reshape(-1, 3),
                        np.stack([i + j1, i + nseg + j, i + nseg + j1], -1).reshape(-1, 3)])
    caps = []
    for k, sgn in ((0, 1), (len(path) - 1, -1)):         # close the ends with a fan
        V = np.vstack([V, path[k]]); ci = len(V) - 1
        ring = k * nseg + np.arange(nseg)
        caps.append(np.stack([np.full(nseg, ci), ring[(np.arange(nseg) + (1 if sgn < 0 else 0)) % nseg],
                              ring[(np.arange(nseg) + (0 if sgn < 0 else 1)) % nseg]], 1))
    return V, np.concatenate([F] + caps)

def build(a=38.0, c=62.0, center=(0, 0), seed=11, wobble=2.2, loose=3, NT=900, NP=560, floor_z=18.0, PH_H=0.66):
    rng = np.random.default_rng(seed)

    th = np.linspace(0, 2 * np.pi, NT); ph = np.linspace(PH_H, np.pi - 0.01, NP)
    TH, PHg = np.meshgrid(th, ph)
    p = np.stack([np.sin(PHg) * np.cos(TH), np.sin(PHg) * np.sin(TH), np.cos(PHg)], -1)
    Reff, SPmm, YT = 46.0, 3.6, 1.5
    SP = SPmm / Reff
    def strands(lat, lon, k):
        base = np.sqrt(np.abs(np.cos(np.pi * lat / SP)))
        twist = 0.32 * np.cos(2 * np.pi * (lon * Reff / 2.3) + np.pi * lat / SP * 2.0 + k)
        return YT * base + twist * base
    lat0 = np.arcsin(np.clip(p[..., 2], -1, 1)); lon0 = np.arctan2(p[..., 1], p[..., 0])
    h = 0.6 + strands(lat0, lon0, 0)
    K = 16
    for k in range(K):
        al = k * np.pi / K + rng.uniform(-0.08, 0.08)
        be = rng.choice([-1, 1]) * rng.uniform(0.28, 0.5)
        n = np.array([np.cos(al) * np.cos(be), np.sin(al) * np.cos(be), np.sin(be)])
        e1 = np.cross(n, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1)
        lat = np.arcsin(np.clip(p @ n, -1, 1)); lon = np.arctan2(p @ e2, p @ e1)
        w = rng.uniform(0.2, 0.3)
        inb = np.abs(lat) < w
        edge = np.clip((w - np.abs(lat)) / 0.025, 0, 1)
        hk = 0.6 + 0.9 * (k + 1) / K + strands(lat, lon, k) * edge
        h = np.where(inb, hk, h)
    # the yarn rolls smoothly over the edge of the opening (no cut strand ends showing)
    wl = np.clip(1 - (PHg - PH_H) / 0.09, 0, 1) ** 1.5
    h = h * (1 - wl) + 1.4 * wl
    lip = np.clip((PHg - PH_H) / 0.16, 0, 1)
    rscale = 0.86 + 0.14 * np.sqrt(lip)
    # uneven top: the shoulder and lip rise and dip a little around the opening (hand-wound, not machine-flat)
    wob = wobble * (0.6 * np.sin(TH + 0.7) + 0.4 * np.sin(2 * TH + 2.1) + 0.25 * np.sin(3 * TH + 0.3))
    fadeT = np.clip(1 - (PHg - PH_H) / 0.7, 0, 1) ** 2
    P = np.stack([a * p[..., 0] * rscale, a * p[..., 1] * rscale, c * p[..., 2] - (1 - np.sqrt(lip)) * 6 + wob * fadeT], -1)
    nrm = np.stack([p[..., 0] / a, p[..., 1] / a, p[..., 2] / c], -1); nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    P0 = P.copy()
    P = P + nrm * h[..., None]
    cut = -c * 0.88
    P[..., 2] = smax0(P[..., 2] - cut, 1.0)
    P0[..., 2] = smax0(P0[..., 2] - cut, 1.0)
    # open centre-pull hole: a tube from the rim straight down to a flat floor, part of the same surface
    rim = P[0]; rr = np.hypot(rim[:, 0], rim[:, 1]); r_in = float(rr.mean() - 2.0); z_rim = float(rim[:, 2].mean())
    ang = np.arctan2(rim[:, 1], rim[:, 0])
    zs = np.concatenate([rim[:, 2].mean() - np.array([1.2, 3.0]), np.linspace(z_rim - 6, floor_z, 40)])
    rows = []
    for k, z in enumerate(zs[::-1]):                 # bottom of the hole first, up to just under the rim
        r = np.full(NT, r_in) if k < len(zs) - 2 else r_in + (rr - r_in) * (0.35 if k == len(zs) - 1 else 0.1)
        zz = np.full(NT, z) if k < len(zs) - 2 else rim[:, 2] - (zs[0] - z_rim) * 0 - (1.2 if k == len(zs) - 1 else 3.0)
        rows.append(np.stack([r * np.cos(ang), r * np.sin(ang), zz], -1))
    G = np.concatenate([np.array(rows), P], 0)
    nr = G.shape[0]
    Vg = G.reshape(-1, 3); Fg = grid_faces(nr, NT)
    ctr_i = len(Vg); Vg = np.vstack([Vg, [0, 0, floor_z]])
    j = np.arange(NT - 1)
    Ffloor = np.stack([np.full(NT - 1, ctr_i), j, j + 1], 1)   # faces up
    parts = [dict(name='skein', V=Vg, F=np.concatenate([Fg, Ffloor]), kind='yarn')]
    # loose plied strands over the shoulder, just outside the opening (they do not cross the opening)
    def surf(thq, phq):
        fi = np.clip((phq - PH_H) / (np.pi - 0.01 - PH_H) * (NP - 1), 0, NP - 1.001)
        fj = (thq % (2 * np.pi)) / (2 * np.pi) * (NT - 1)
        i0, j0 = fi.astype(int), fj.astype(int); di, dj = fi - i0, fj - j0
        def bil(G):
            return (G[i0, j0] * ((1 - di) * (1 - dj))[:, None] + G[i0 + 1, j0] * (di * (1 - dj))[:, None]
                    + G[i0, j0 + 1] * ((1 - di) * dj)[:, None] + G[i0 + 1, j0 + 1] * (di * dj)[:, None])
        nn = bil(nrm); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
        return bil(P), nn
    r_y = 1.55
    for m in range(loose):
        al = rng.uniform(0, np.pi) + m * np.pi / loose
        be = rng.uniform(0.76, 0.86) * (1 if m % 2 == 0 else -1)
        n = np.array([np.cos(al) * np.cos(be), np.sin(al) * np.cos(be), np.sin(be)])
        e1 = np.cross(n, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1)
        top = e2 if e2[2] > 0 else -e2
        t = np.linspace(-1, 1, 420) * rng.uniform(1.25, 1.55)
        q = np.outer(np.cos(t), top) + np.outer(np.sin(t), e1)          # arc centred on the circle's highest point
        phq = np.arccos(np.clip(q[:, 2], -1, 1)); thq = np.arctan2(q[:, 1], q[:, 0])
        S, nn = surf(thq, phq)
        slack = 0.5 * np.exp(-(t / 0.5) ** 2)                            # a touch of slack over the top
        taper = np.clip((1 - np.abs(t) / np.abs(t).max()) / 0.08, 0, 1) ** 0.5
        C = S + nn * (r_y * 0.75 + slack)[:, None]
        T_ = np.gradient(C, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True)
        Bn = np.cross(T_, nn); Bn /= np.linalg.norm(Bn, axis=1, keepdims=True)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
        for ply in range(2):                                             # two plies twisted together
            phs = 2 * np.pi * L / 5.0 + ply * np.pi
            Cp = C + 0.5 * r_y * (np.cos(phs)[:, None] * nn + np.sin(phs)[:, None] * Bn)
            V, F = tube(Cp, 0.62 * r_y * np.maximum(taper, 0.15))
            parts.append(dict(name=f'loose{m}_{ply}', V=V, F=F, kind='yarn'))
    # rim info for the cavity and pens
    for prt in parts:
        prt['V'] = prt['V'] + np.array([center[0], center[1], 0])
    return parts, dict(r_in=r_in, z_rim=z_rim, floor_z=floor_z, center=center, height=float(P[..., 2].max()), width=float(2 * np.abs(P[..., 0]).max()))
