"""Closed two-panel pillow bags (front and back panel share the seam ring).
Returns the flat sewing pattern (rest) and a pre-puffed start shape (init)."""
import numpy as np

def bag(W, L, res, puff=0.19, rng=None, tri=True, quilt=()):
    nu, nv = int(round(W / res)) + 1, int(round(L / res)) + 1
    u = np.linspace(-W / 2, W / 2, nu); v = np.linspace(0, L, nv)
    U, Vv = np.meshgrid(u, v)
    edge = np.zeros_like(U, bool); edge[0, :] = edge[-1, :] = edge[:, 0] = edge[:, -1] = True
    qrows = [int(round(q / L * (nv - 1))) for q in quilt]
    for j in qrows:
        edge[j, :] = True
    idx_f = np.arange(nu * nv).reshape(nv, nu)
    inner = ~edge
    idx_b = -np.ones((nv, nu), int)
    idx_b[inner] = nu * nv + np.arange(inner.sum()); idx_b[edge] = idx_f[edge]
    su, sv = 2 * U / W, 2 * Vv / L - 1
    rows = [0] + sorted(qrows) + [nv - 1]
    dv = np.zeros_like(U)
    for a0, a1 in zip(rows[:-1], rows[1:]):
        va, vb = v[a0], v[a1]
        m = (Vv >= va) & (Vv <= vb)
        dv[m] = np.maximum(dv[m], np.clip(1 - (2 * (Vv[m] - va) / (vb - va) - 1) ** 2, 0, None) * (vb - va) / L)
    dome = np.clip(1 - su ** 2, 0, None) ** 0.6 * dv ** 0.6
    T = puff * min(W, L) * dome            # half-thickness of the start shape
    rest_f = np.stack([U, Vv, 0.01 * T], -1).reshape(-1, 3)
    rest_b = np.stack([U, Vv, -0.01 * T], -1)[inner]
    # start shape: puffed lens, sides pulled in a little (approx. of the inflated form)
    shrink = 1 - 0.10 * dome
    init_f = np.stack([U * (1 - 0.08 * (1 - sv ** 2)), Vv - (Vv - L / 2) * 0.08 * (1 - su ** 2), T], -1).reshape(-1, 3)
    init_b = np.stack([U * (1 - 0.08 * (1 - sv ** 2)), Vv - (Vv - L / 2) * 0.08 * (1 - su ** 2), -T], -1)[inner]
    rest = np.concatenate([rest_f, rest_b]); init = np.concatenate([init_f, init_b])
    if rng is not None:
        init[:, 2] += rng.normal(0, 0.2, len(init)) * (np.abs(init[:, 2]) > 0.5)
    a = idx_f[:-1, :-1]; b = idx_f[:-1, 1:]; c = idx_f[1:, 1:]; d = idx_f[1:, :-1]
    ab = idx_b[:-1, :-1]; bb = idx_b[:-1, 1:]; cb = idx_b[1:, 1:]; db = idx_b[1:, :-1]
    if tri:
        alt = ((np.arange(nv - 1)[:, None] + np.arange(nu - 1)[None, :]) % 2 == 0)
        t1 = np.where(alt[..., None], np.stack([a, b, c], -1), np.stack([a, b, d], -1))
        t2 = np.where(alt[..., None], np.stack([a, c, d], -1), np.stack([b, c, d], -1))
        Ff = np.concatenate([t1.reshape(-1, 3), t2.reshape(-1, 3)])
        t1 = np.where(alt[..., None], np.stack([ab, cb, bb], -1), np.stack([ab, db, bb], -1))
        t2 = np.where(alt[..., None], np.stack([ab, db, cb], -1), np.stack([bb, db, cb], -1))
        Fb = np.concatenate([t1.reshape(-1, 3), t2.reshape(-1, 3)])
    else:
        Ff = np.stack([a, b, c, d], -1).reshape(-1, 4); Fb = np.stack([ab, db, cb, bb], -1).reshape(-1, 4)
    F = np.concatenate([Ff, Fb])
    uv = np.concatenate([np.stack([U, Vv], -1).reshape(-1, 2), np.stack([U, Vv], -1)[inner]])
    panel = np.concatenate([np.where(edge.ravel(), 0, 1), -np.ones(inner.sum(), int)])
    return dict(rest=rest, init=init, F=F, uv=uv, panel=panel, nu=nu, nv=nv)
