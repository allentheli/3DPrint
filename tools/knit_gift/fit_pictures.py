"""GLB scenes of the fit test: the pieces on the bed, and how they go together (puck, plug, photo corner)"""
import sys, os, numpy as np, trimesh
OUTD = sys.argv[1]; P = sys.argv[2]
sys.argv = [sys.argv[0], 'tag=stand7', 'out=' + OUTD]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import print_files as PF
GRAY, WHITE, PUCK = [150, 152, 154, 255], [245, 243, 236, 255], [60, 62, 66, 255]


def col(m, c):
    """PBR colour (the renderer reads materials) and z-up -> y-up, as the other tools' mock-ups"""
    m = m.copy()
    m.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
    m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
        baseColorFactor=list(c), metallicFactor=0.0, roughnessFactor=0.7))
    return m


ring, tplug, seat, pc = (trimesh.load(P + f) for f in ('tunnel-ring.stl', 'test-plug.stl', 'seat-corner.stl',
                                                        'photo-corner.stl'))
foot = -(PF.R + 4.0) - 4.0
# --- on the bed (as laid out in the 3MF): plate 1 gray, the white corner beside it for the picture
bed = trimesh.Scene()
for m, (x, y) in ((ring, (80, 128)), (tplug, (175, 80)), (seat, (175, 175))):
    b = m.bounds; bed.add_geometry(col(m.copy().apply_translation([x - b[:, 0].mean(), y - b[:, 1].mean(), -b[0, 2]]), GRAY))
b = pc.bounds
bed.add_geometry(col(pc.copy().apply_translation([300 - b[:, 0].mean(), 128 - b[:, 1].mean(), -b[0, 2]]), WHITE))
plate = trimesh.creation.box([256, 256, 1.0]); plate.apply_translation([128, 128, -0.5])
bed.add_geometry(col(plate, [40, 40, 44, 255]))
bed.export(OUTD + 'fit_bed.glb')
# --- how it goes together, pulled apart along the tunnel (ring frame: x = lx, y = -pa, z = pu - foot)
ex = trimesh.Scene()
ex.add_geometry(col(ring, GRAY))
pk = trimesh.creation.cylinder(radius=29.5, height=7.9, sections=96)
pk.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
face = trimesh.creation.cylinder(radius=25.5, height=0.6, sections=96)
face.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
pull = 45.0                                                   # pulled back out of the tunnel for the picture
pk.apply_translation([0, -4.25 + pull, -foot]); face.apply_translation([0, -8.2 - 0.3 + pull, -foot])
ex.add_geometry(col(pk, PUCK)); ex.add_geometry(col(face, [255, 236, 200, 255]))
tp = tplug.copy()
T = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, -foot], [0, 0, 0, 1]], float)   # (x, y, z) -> (x, z, -y - foot)
tp.apply_transform(T); tp.apply_translation([0, 2 * pull, 0])
ex.add_geometry(col(tp, GRAY))
# the seat corner beside it, with the photo corner lifted out in front of its seat
fr, e_up_, e_n_ = PF.front, PF.e_up, PF.e_n
pts = lambda lx, lt, lnc: fr + lx * PF.ex + lt * e_up_ + (lnc - lx ** 2 / 500.0) * e_n_
z_c = pts(-45.0, -PF.o['rec_h'] / 2, PF.o['ledge'])[2] - 6.0
V = pc.vertices
W_ = fr + np.outer(V[:, 0], PF.ex) + np.outer(V[:, 2] - 51.0, e_up_) + np.outer(-V[:, 1], e_n_) - [0, 0, z_c]
ph = trimesh.Trimesh(W_ + 25.0 * e_n_, pc.faces, process=False)
ex.export(OUTD + 'fit_parts.glb')
se = trimesh.Scene()
se.add_geometry(col(seat, GRAY)); se.add_geometry(col(ph, WHITE))
se.export(OUTD + 'fit_seat.glb')
so = trimesh.Scene(); so.add_geometry(col(seat, GRAY)); so.export(OUTD + 'fit_seat_only.glb')
print('ok')
