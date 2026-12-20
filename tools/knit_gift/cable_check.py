"""Room for the LED light's cord in the knit stand (Allen, 2026-12-20: "is there enough space for the puck light's wire
to come out?"). The cord leaves the light's back at the edge through a notch, sideways, and has to turn to go out the
back under the plug. In the side cut through the cable slot (the plane through the light's axis and the slot's
middle), this finds the gentlest bend a round cord of each thickness can take: straight down out of the notch, an arc
of radius r turning toward the back, then straight out, clear of the stand, the plug and the light.

    KNIT_WORK=<work dir>/ python cable_check.py tag=stand14 [x=0,2] [out=<picture.png>]
"""
import os, sys, json, numpy as np, trimesh
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union

W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
opt = dict(tag='stand14', x='0,2', out='')
for a in sys.argv[1:]:
    k, v = a.split('=', 1); opt[k] = v
PUCK_R, PUCK_H = 29.5, 7.9                                 # Allen's light: 59.0 across, 7.9 thick


def frame(tag):
    o = json.load(open(W + tag + '_meta.json'))['opt']
    pj = json.load(open(W + o['press']))
    C, e_up, e_n = map(np.array, (pj['C'], pj['e_up'], pj['e_n']))
    front = C - pj['opt']['depth'] * e_n - np.array([0, 0, o['zcut']])
    s_ = o['puck_tilt']; nr = np.hypot(1, s_)
    U = (e_up + s_ * e_n) / nr; A = (e_n - s_ * e_up) / nr                  # up the light's face; its axis (to the photo)
    O = front + o['puck_lt'] * e_up + o['puck_back'] * e_n                  # middle of the light's back
    return O, A, U


def side_cut(tag, part, x0):
    """the part's section in the plane x = x0, as (along the axis, up the face), 0 at the light's back middle"""
    O, A, U = frame(tag)
    d = np.load(W + f'{tag}_{part}.npz'); m = trimesh.Trimesh(d['V'], d['F'], process=False)
    s = m.section(plane_origin=O + np.array([x0, 0, 0]), plane_normal=[1.0, 0, 0]); g = Polygon()
    for e in (s.discrete if s is not None else []):
        rel = e - O; xy = np.c_[rel @ A, rel @ U]
        if len(xy) >= 3:
            g = g.symmetric_difference(Polygon(xy).buffer(0))
    return g.intersection(box(-40, -60, 20, 0))


def cord_path(d, r, th):
    """centre line: down out of the notch (the cord flush with the light's back), arc r turning by th to the back,
    then 30 mm straight"""
    p1 = np.array([d / 2, -PUCK_R]); cx = np.array([d / 2 - r, -PUCK_R]); t = np.radians(np.linspace(0, th, 30))
    arc = np.c_[cx[0] + r * np.cos(t), cx[1] - r * np.sin(t)]
    hd = np.array([-np.sin(np.radians(th)), -np.cos(np.radians(th))])
    return np.vstack([[d / 2, -26.0], p1, arc, arc[-1] + 30 * hd])


def best_bend(obs, d):
    best = None
    for r in np.arange(0.5, 20.01, 0.25):
        for th in range(15, 91, 5):
            tube = LineString(cord_path(d, r, th)).buffer(d / 2 - 0.05).difference(box(-1, -PUCK_R, 8, 0))  # notch
            if tube.intersection(obs).area < 0.01 and (best is None or r > best[0]):
                best = (r, th)
    return best


if __name__ == '__main__':
    tag = opt['tag']
    light = box(0, -PUCK_R, PUCK_H, 0)
    for x0 in map(float, opt['x'].split(',')):
        obs = unary_union([side_cut(tag, 'body', x0), side_cut(tag, 'plug', x0), light])
        res = []
        for d in (3.0, 3.5, 4.0, 4.5):
            b = best_bend(obs, d)
            res.append(f'{d} mm cord: ' + (f'bends {b[0]:.1f} mm round' if b else 'does not fit'))
        print(f'{tag}, side cut {x0:+.0f} mm from the slot middle: ' + '; '.join(res))
    if opt['out']:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        from shapely.plotting import plot_polygon
        body, plug = side_cut(tag, 'body', 0.0), side_cut(tag, 'plug', 0.0)
        fig, ax = plt.subplots(figsize=(6, 6)); win = box(-22, -50, 14, -14)
        for g, c in ((body, '0.7'), (plug, '#f0a060'), (light, '#ffe066')):
            plot_polygon(g.intersection(win), ax=ax, add_points=False, facecolor=c, edgecolor='k', linewidth=0.5)
        r, th = best_bend(unary_union([body, plug, light]), 3.0)
        p = cord_path(3.0, r, th); p[0, 1] = -26.5
        ax.plot(p[:, 0], p[:, 1], color='#c0392b', lw=11, solid_capstyle='butt', alpha=0.85)
        ax.set_xlim(-22, 14); ax.set_ylim(-50, -14); ax.set_aspect('equal'); ax.axis('off')
        ax.set_title(f'{tag}: a 3 mm cord bends {r:.1f} mm round')
        plt.tight_layout(); plt.savefig(opt['out'], dpi=110); print('wrote', opt['out'])
