"""Where can the puck go in the stand with its back bolster? For each puck height and tilt: the deepest puck that
keeps the plug >= 5 mm thick (rays to the back cushion), how close the backward tunnel (r 31.5 incl. ribs) comes to
the bolster, the chamber depth at its middle and where the puck's axis meets the photo."""
import os, json, numpy as np, trimesh
from scipy.spatial import cKDTree
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
d = np.load(W + 'lounge_U1h.npz', allow_pickle=True); V, F, uv = d['V'], d['F'], d['uv']; RL = json.loads(str(d['cfg']))['RL']
vm = uv[F][:, :, 1].mean(1); Fs = F[vm > RL]; used = np.unique(Fs)
back = trimesh.Trimesh(V[used], np.searchsorted(used, Fs), process=False)
b = np.load(W + 'bolster_B1.npz'); bol = trimesh.Trimesh(b['V'], b['F'], process=False)
bp = trimesh.sample.sample_surface_even(bol, 60000)[0]
pj = json.load(open(W + 'press_U1h.json')); C, e_up, e_n = map(np.array, (pj['C'], pj['e_up'], pj['e_n']))
front = C - pj['opt']['depth'] * e_n; ex = np.array([1., 0, 0])
rel = bp - front; bx, blt, bln = rel @ ex, rel @ e_up, rel @ e_n
ang = np.radians(np.arange(0, 360, 12)); rim = [(r * np.cos(a), r * np.sin(a)) for r in (0, 12, 24, 30.5) for a in ang]
for plt in (4, 10, 16, 22):
    for s in (0.0, 0.15, 0.29, 0.45):
        nr = np.hypot(1, s); ul, un = 1 / nr, s / nr; al, an = -s / nr, 1 / nr      # u, a in (lt, ln)
        # plug thickness for a back face centred at ln0: march from each face point along -a to the back surface
        def thick(ln0):
            P0 = np.array([front + px * ex + (plt + pu * ul) * e_up + (ln0 + pu * un) * e_n for px, pu in rim])
            dirw = -(al * e_up + an * e_n)
            out = []
            loc, ri, _ = back.ray.intersects_location(P0, np.repeat(dirw[None], len(P0), 0), multiple_hits=True)
            for k in range(len(P0)):
                h = loc[ri == k]
                tt = (h - P0[k]) @ dirw if len(h) else np.array([])
                tt = tt[tt > 0]
                inside = back.contains(P0[k:k + 1])[0]
                out.append(tt.min() if (len(tt) and inside) else -1)
            return np.array(out)
        best = None
        for ln0 in np.arange(-40, -66, -1.0):
            t = thick(ln0)
            if t.min() >= 5: best = (ln0, t.min(), t.max())
            else: break
        if best is None: print(f'lt {plt:3d} tilt {s:.2f}: no room'); continue
        ln0 = best[0]
        # bolster points in the puck frame: inside the backward tunnel?
        du, dn = blt - plt, bln - ln0
        pu, pa = du * ul + dn * un, du * al + dn * an
        r = np.hypot(bx, pu); behind = pa < 8.5
        clear = (r[behind] - 31.5).min() if behind.any() else 99
        wall = ln0 + 10.5 * an; aim_lt = plt + (-2.5 - (ln0 + 8.5 * an)) / an * al if an else plt
        print(f'lt {plt:3d} tilt {s:.2f}: back face ln {ln0:.0f}, plug {best[1]:.1f}-{best[2]:.1f} mm, '
              f'bolster clearance {clear:5.1f} mm, chamber depth at middle {(-2.5 - wall):.0f} mm, axis meets photo at lt {aim_lt:.0f}')
