"""How hard the skein pen holder is to knock over, as printed (Allen, 2026-12-20: "should the pen holder bottom be
heavier so it wont tip?"). The mass is added up layer by layer: walls (1.3 mm) and the skins above and below
surfaces solid, the rest at the infill, with the bottom `solid` mm at 100%. Pens: 8 g, 140 mm, either upright or all
leaning one way across the hole (bottom on the floor's far side, resting on the near rim).

    KNIT_WORK=<work dir>/ python steady_check.py tag=skein3y solid=0,30 pens=5
"""
import os, sys, json, numpy as np, trimesh
from shapely.ops import unary_union
from scipy.spatial import ConvexHull

W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
opt = dict(tag='skein3y', solid='0,30', infill='0.10', pens='5', wall='1.3', dz='0.4')
for a in sys.argv[1:]:
    k, v = a.split('=', 1); opt[k] = v
RHO = 1.24e-3                                               # PLA, g per mm3
PEN, PEN_L = 8.0, 140.0


def mass_by_layer(m, infill_at, wall, dz):
    zs = np.arange(dz / 2, m.bounds[1][2], dz)
    P = [unary_union([p.buffer(0) for p in s.polygons_full]) if s is not None else None
         for s in m.section_multiplane([0, 0, 0], [0, 0, 1], list(zs))]
    E = [g.buffer(-wall) if g is not None else None for g in P]
    tot, mom = 0.0, np.zeros(3)
    for k, z in enumerate(zs):
        if P[k] is None:
            continue
        core = E[k]
        for j in range(max(0, k - 2), min(len(zs), k + 3)):          # about 0.8 mm above and below: solid skins
            core = core.intersection(E[j]) if E[j] is not None else core.intersection(core.buffer(-1e3))
        for g, w in ((P[k].difference(E[k]), 1.0), (E[k].difference(core), 1.0), (core, infill_at(z))):
            if g.area > 0:
                mm = g.area * w * dz * RHO
                tot += mm; mom += mm * np.array([g.centroid.x, g.centroid.y, z])
    return tot, mom / tot


if __name__ == '__main__':
    d = np.load(W + opt['tag'] + '_body.npz'); m = trimesh.Trimesh(d['V'], d['F'], process=False)
    b = m.bounds; m.apply_translation([-(b[0][0] + b[1][0]) / 2, -(b[0][1] + b[1][1]) / 2, -b[0][2]])
    info = json.load(open(W + opt['tag'] + '_meta.json'))['info']
    r, floor, rim = info['r_in'], info['floor_z'], info['z_rim']
    foot = m.vertices[m.vertices[:, 2] < 0.05][:, :2]; eqs = ConvexHull(foot).equations
    lean = np.arctan2(2 * r, rim - floor)
    leaning = np.array([-r + PEN_L / 2 * np.sin(lean), 0, floor + PEN_L / 2 * np.cos(lean)])
    n = int(opt['pens'])
    for solid in map(float, opt['solid'].split(',')):
        M, c = mass_by_layer(m, lambda z: 1.0 if z < solid else float(opt['infill']), float(opt['wall']), float(opt['dz']))
        print(f'solid bottom {solid:.0f} mm: {M:.0f} g, centre of mass {c[2]:.1f} mm up')
        for name, extra in (('empty', None), (f'{n} pens upright', (n * PEN, np.array([0, 0, floor + PEN_L / 2]))),
                            (f'{n} pens leaning one way', (n * PEN, leaning))):
            Mt, ct = (M, c) if extra is None else (M + extra[0], (c * M + extra[1] * extra[0]) / (M + extra[0]))
            dist = -(eqs[:, :2] @ ct[:2] + eqs[:, 2])
            dx = dist[eqs[:, 0] > 0.5].min()                          # tipping toward the lean (+x)
            push = Mt * dx / rim                                      # grams of push at the rim
            print(f'  {name:24s} tips past {np.degrees(np.arctan2(dx, ct[2])):4.1f} degrees, or a push of {push:.0f} g at the rim')
