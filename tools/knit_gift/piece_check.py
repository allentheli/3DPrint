"""where a printed piece's downward faces are, by angle past vertical"""
import sys, numpy as np, trimesh
for f in sys.argv[1:]:
    t = trimesh.load(f)
    n = t.face_normals; a = t.area_faces; c = t.triangles_center
    past = 90 - np.degrees(np.arccos(np.clip(-n[:, 2], -1, 1)))   # degrees past vertical (90 = flat ceiling)
    up = c[:, 2] > 0.3
    print(f.split('/')[-1], 'bounds', np.round(t.bounds, 1).tolist())
    for lo, hi in ((44, 46), (46, 55), (55, 70), (70, 91)):
        s = up & (past > lo) & (past <= hi)
        if a[s].sum() > 1:
            print(f'   {lo}-{hi} deg past vertical: {a[s].sum() / 100:.2f} cm2  z {c[s, 2].min():.0f}..{c[s, 2].max():.0f}'
                  f'  x {c[s, 0].min():.0f}..{c[s, 0].max():.0f}  y {c[s, 1].min():.0f}..{c[s, 1].max():.0f}')
