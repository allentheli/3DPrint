"""Will the printed stand stand? Footprint = the stand's section at the base cut; centre of mass of a print with
`walls` mm of shell and `infill` fraction inside; the phone (iPhone in a case, 200 g) adds its weight; then the
backward push on the screen (a tap, along the screen's normal) that would tip it over the footprint's rear edge.
    python stability.py lounge_F3.npz [zcut=2.5 walls=1.3 infill=0.10]"""
import sys, json, numpy as np, trimesh, os
from shapely.geometry import Polygon, MultiPolygon, Point
from shapely.ops import unary_union
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
opt = dict(zcut=2.5, walls=1.3, infill=0.10, rho=1.24, phone_g=200.0, PH=150.5, PT=10.5)
src = sys.argv[1]
for a in sys.argv[2:]:
    k, v = a.split('='); opt[k] = float(v)


def report(V, F, phone=None, label=''):
    m = trimesh.Trimesh(V, F, process=False)
    zc = opt['zcut']                                   # the table is z = 0 in the sim
    sec = m.section(plane_origin=[0, 0, zc], plane_normal=[0, 0, 1])
    polys = []
    if sec is not None:
        p2, T = sec.to_2D()
        for p in p2.polygons_full:
            q = np.c_[np.asarray(p.exterior.coords), np.zeros(len(p.exterior.coords)), np.ones(len(p.exterior.coords))] @ T.T
            polys.append(Polygon(q[:, :2]))
    foot = unary_union(polys).convex_hull if polys else None
    vol, area = abs(m.volume), m.area
    cv = m.center_mass
    tri = m.triangles; a = m.area_faces; cs = (tri.mean(1) * a[:, None]).sum(0) / a.sum()
    m_shell = area * opt['walls'] * opt['rho'] / 1000
    m_fill = max(vol - area * opt['walls'], 0) * opt['infill'] * opt['rho'] / 1000
    M = m_shell + m_fill
    com = (cs * m_shell + cv * m_fill) / M
    out = dict(label=label, grams=round(M), com=np.round(com, 1).tolist())
    if foot is None:
        print(label, 'no footprint'); return out
    xs, ys = foot.exterior.xy
    out['foot_y'] = [round(min(ys), 1), round(max(ys), 1)]; out['foot_x'] = [round(min(xs), 1), round(max(xs), 1)]
    # rear edge behind the centre of mass (the side it tips over): footprint's extent in +y along x = com x
    line_y = [y for x, y in zip(xs, ys)]
    rear = foot.intersection(Polygon([(com[0] - 0.5, -1e3), (com[0] + 0.5, -1e3), (com[0] + 0.5, 1e3), (com[0] - 0.5, 1e3)]))
    y_rear = rear.bounds[3] if not rear.is_empty else max(ys)
    out['rear_edge_y'] = round(y_rear, 1)
    g = 9.81 / 1000
    rest = M * g * (y_rear - com[1])                     # N*mm restoring moment of the stand
    out['margin_mm'] = round(y_rear - com[1], 1)
    if phone is not None:
        Bp, d = np.array(phone['B']), np.array(phone['d']); nf = np.array(phone['nf'])
        pc = Bp + d * opt['PH'] / 2 + nf * opt['PT'] / 2   # phone centre (y, z)
        rest_p = opt['phone_g'] * g * (y_rear - pc[0])
        push = -nf                                         # the screen faces +nf; a tap pushes into it (back, down)
        # moment about rear edge (y_rear, z=zc) of unit force at pc: tipping if it rotates backward (+y over the edge)
        arm = pc - np.array([y_rear, zc])
        tip_per_N = -(arm[0] * push[1] - arm[1] * push[0])
        out['phone_centre'] = np.round(pc, 1).tolist()
        out['tap_to_tip_N'] = round((rest + rest_p) / tip_per_N, 2) if tip_per_N > 0 else float('inf')
        com_all = (com[1] * M + pc[0] * opt['phone_g']) / (M + opt['phone_g'])
        out['margin_with_phone_mm'] = round(y_rear - com_all, 1)
    print(json.dumps(out))
    return out


if __name__ == '__main__':
    d = np.load(W + src)
    pj = W + src.replace('.npz', '_phone.json')
    try:
        phone = json.load(open(pj))
    except OSError:
        phone = None
    report(d['V'], d['F'], phone, src)
