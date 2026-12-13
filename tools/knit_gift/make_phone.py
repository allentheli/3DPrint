"""Phone (with case) as a rounded slab at the pose from phonecheck: python make_phone.py <pose.json> <out.ply>"""
import sys, json, numpy as np, trimesh as T
from shapely.geometry import box
p = json.load(open(sys.argv[1]))
W, H, TH = 76.0, 150.5, 10.5
B, d, nf = np.array(p['B']), np.array(p['d']), np.array(p['nf'])
poly = box(-W / 2 + 9, 0 + 9, W / 2 - 9, H - 9).buffer(9, resolution=12)
m = T.creation.extrude_polygon(poly, TH)          # x across, y along length, z thickness
v = m.vertices.copy()
# fillet the thickness edges a little by shrinking near faces
out = np.zeros_like(v)
for i, (x, t, z) in enumerate(v):
    yz = B + d * t + nf * z
    out[i] = (x, yz[0], yz[1])
T.Trimesh(out, m.faces).export(sys.argv[2])
print('phone ok', out.min(0).round(1), out.max(0).round(1))
