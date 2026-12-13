"""iPhone 15/16 (in a case) leaning on the stand: port of phone_pose() from pillow_v4.py to point sets.
face: back-cushion front surface points (Y,Z) excluding the photo; win: photo surface points; roll: roll top points."""
import sys, json, numpy as np

def phone_pose(face, win, roll, PH=150.5, PT=10.5):
    best = None
    for adeg in np.arange(82, 50, -0.25):
        a = np.radians(adeg)
        d = np.array([np.cos(a), np.sin(a)]); nf = np.array([-np.sin(a), np.cos(a)])
        # phone leans back toward +Y: its back plane is {p : p.nf = c}; pillow points are on the -nf side... flip:
        fz = face[face[:, 1] > 30]
        c = np.max(fz @ nf)
        ro = roll @ nf
        band = (ro > c) & (ro < c + PT)
        t0 = np.max(roll[band] @ d) if band.any() else -1e9
        t0 = max(t0, -(c * nf[1]) / d[1], -((c + PT) * nf[1]) / d[1])
        along = fz @ d
        cont = (fz @ nf) > c - 0.4
        ca = along[cont]
        ok = ca[(ca > t0 + PH * 0.5) & (ca < t0 + PH)]
        if ok.size:
            best = dict(alpha=a, d=d, nf=nf, c=c, t0=t0, contact_along=ok.max()); break
    if best is None:
        return None
    a, d, nf, c, t0 = best['alpha'], best['d'], best['nf'], best['c'], best['t0']
    wo, wa = win @ nf, win @ d
    under = (wa > t0) & (wa < t0 + PH)
    gap = c - wo[under].max() if under.any() else np.inf
    B = c * nf + t0 * d
    return dict(B=B, alpha=a, d=d, nf=nf, gap=gap, overhang=t0 + PH - best['contact_along'],
                contact=B + d * (best['contact_along'] - t0), c=c, t0=t0)

def points(npz, press_json=None, half_w=37.0, window=(146.0, 96.0, 9.0)):
    d = np.load(npz); V, uv, panel = d['V'], d['uv'], d['panel']; cfg = json.loads(str(d['cfg']))
    RL = cfg['RL']
    sel = np.abs(V[:, 0]) < half_w
    back_front = sel & (panel >= 0) & (uv[:, 1] > RL + 2)
    roll_top = sel & (panel >= 0) & (uv[:, 1] < RL - 2)
    win_mask = np.zeros(len(V), bool); winpts = np.zeros((0, 2))
    if press_json:
        pj = json.load(open(press_json)); o = pj['opt']
        C, e_up, e_n = map(np.array, (pj['C'], pj['e_up'], pj['e_n']))
        rel = V - (C - o['depth'] * e_n)
        lx, lt = rel[:, 0], rel @ e_up
        ww, wh, wr = window
        qx, qy = np.abs(lx) - (ww / 2 - wr), np.abs(lt) - (wh / 2 - wr)
        dwin = np.hypot(np.clip(qx, 0, None), np.clip(qy, 0, None)) + np.minimum(np.maximum(qx, qy), 0) - wr
        win_mask = (dwin < 0) & (panel == 1)
        # the photo surface itself (plate front), sampled under the phone's width
        xs = np.linspace(-half_w, half_w, 15); ts = np.linspace(-wh / 2, wh / 2, 40)
        Xg, Tg = np.meshgrid(xs, ts)
        P = (C - o['depth'] * e_n)[None, None] + Xg[..., None] * np.array([1, 0, 0]) + Tg[..., None] * e_up \
            + (-(Xg ** 2) / (2 * o['RC']))[..., None] * e_n
        winpts = P.reshape(-1, 3)[:, 1:]
    face = V[back_front & ~win_mask][:, 1:]
    roll = V[roll_top][:, 1:]
    return face, winpts, roll, V

if __name__ == '__main__':
    npz = sys.argv[1]; pj = sys.argv[2] if len(sys.argv) > 2 else None
    face, win, roll, V = points(npz, pj)
    if not len(win):
        win = face[:1] * 0 - 1e6
    p = phone_pose(face, win, roll)
    if p is None:
        print('no stable phone pose found'); sys.exit(1)
    print(f"phone angle {np.degrees(p['alpha']):.1f} deg, gap to photo {p['gap']:.1f} mm, phone above contact {p['overhang']:.1f} mm")
    print('phone bottom (y,z)', np.round(p['B'], 1), 'contact (y,z)', np.round(p['contact'], 1))
    json.dump({k: (v.tolist() if hasattr(v, 'tolist') else float(v)) for k, v in p.items()}, open(npz.replace('.npz', '_phone.json'), 'w'))
