"""A small knit bolster tucked under the back cushion, so the approved stand shape stands on its own (Allen,
2026-12-13: "we can just add a stand of sort on the back"). It is the stand's own cloth-simulated front roll,
scaled (sx across, s up and front-to-back) and turned around (180 degrees about the vertical, no mirroring, so the
knit keeps its handedness), its flat bottom on the table like the roll's, slid back under the back cushion until it
presses `press` mm into it. The knit coordinates are scaled with it so the stitches stay the same size.
    python make_bolster.py src=lounge_U1h.npz sx=0.85 s=0.8 press=2.5 out=B1"""
import sys, json, numpy as np, trimesh, os
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
opt = dict(src='lounge_U1h.npz', sx=0.85, s=0.8, press=2.5, out='B1')
for a in sys.argv[1:]:
    k, v = a.split('=', 1); opt[k] = type(opt[k])(v)
d = np.load(W + opt['src'], allow_pickle=True)
V, F, uv, panel = d['V'].astype(float), d['F'], d['uv'].astype(float), d['panel']
cfg = json.loads(str(d['cfg'])); RL = cfg['RL']
vm = uv[F][:, :, 1].mean(1)


def part(sel):
    Fs = F[sel]; used = np.unique(Fs)
    return V[used], np.searchsorted(used, Fs), uv[used], panel[used]


Vr, Fr, uvr, pr = part(vm < RL)
Vb, Fb, _, _ = part(vm > RL)
back = trimesh.Trimesh(Vb, Fb, process=False)
z_floor = np.percentile(Vr[:, 2], 2)                       # the roll's flattened bottom
c = np.array([(Vr[:, 0].min() + Vr[:, 0].max()) / 2, (Vr[:, 1].min() + Vr[:, 1].max()) / 2, z_floor])
B = (Vr - c) * [opt['sx'], opt['s'], opt['s']]
B[:, :2] *= -1                                             # 180 degrees about z
uvB = uvr * [opt['sx'], opt['s']]
z0 = -np.percentile(B[:, 2], 2) + z_floor                  # bottom back on the table
sub = np.random.default_rng(0).choice(len(B), min(4000, len(B)), replace=False)


def depth(yc):
    P = B[sub] + [0, yc, z0]
    sd = trimesh.proximity.signed_distance(back, P)        # positive inside the back cushion
    return sd.max()


lo, hi = 0.0, 140.0                                         # slide back until it presses `press` mm in
for _ in range(22):
    mid = (lo + hi) / 2
    if depth(mid) > opt['press']:
        lo = mid
    else:
        hi = mid
yc = hi
Bw = B + [0, yc, z0]
m = trimesh.Trimesh(Bw, Fr, process=False)
print('bolster', np.round(m.bounds, 1).tolist(), 'watertight', m.is_watertight, 'vol %.2f L' % (m.volume / 1e6),
      'centre y %.1f' % yc, 'press %.2f mm' % depth(yc))
np.savez_compressed(W + f"bolster_{opt['out']}.npz", V=Bw.astype(np.float32), F=Fr.astype(np.int32),
                    uv=uvB.astype(np.float32), panel=pr, cfg=json.dumps(dict(opt=opt, RL=RL)))
# the stand with its bolster in one mesh (for the tipping check and the sim renders)
off = len(V)
np.savez_compressed(W + f"lounge_U1h{opt['out']}.npz", V=np.vstack([V, Bw]).astype(np.float32),
                    F=np.vstack([F, Fr + off]).astype(np.int32), uv=np.vstack([uv, uvB]).astype(np.float32),
                    panel=np.concatenate([panel, pr]), wall=d['wall'], cfg=d['cfg'], press=d['press'],
                    win=np.concatenate([d['win'], np.zeros(len(Bw), bool)]))
