"""Print file for the knit cushion tray and the yarn-skein pen holder, in Allen's Bambu Studio project (his X2D
settings and filament list): plate 1 the tray, plate 2 the skein, both filament 1 (the set's gray) on nozzle 1 (it reaches
the whole bed; nozzle 2 stops at x 20.5), no supports (both are shaped to print without: the Nuvia-look tray
tray_nuvia.py, skein_solid.py yarn=1; the pillow tray before it was tray_solid.py ledge=1 knit_fill=0.6 fill_blur=1.5,
trayL6).
    python org_print_files.py tray=trayN4 skein=skein3y template=<his .3mf> out=output/knit-gift/print"""
import sys, os, json, numpy as np, trimesh
import manifold3d as m3d
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
sys.path.insert(0, os.environ.get('KNIT_TOOLS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')))
import bambu_project as BP
opt = dict(tray='trayN4', skein='skein3y', template='', out='output/knit-gift/print', skein_layer='0.12', tray_layer='0.2',
           solid_bottom=30.0)
for a in sys.argv[1:]:
    k, v = a.split('=', 1); opt[k] = type(opt[k])(v) if k in opt else v
OUT = opt['out'].rstrip('/') + '/'
os.makedirs(OUT, exist_ok=True)
GRAY = 1
# the stand's settings (0.20 mm, 3 walls, 10% gyroid, infill every second layer: PrusaSlicer 16% faster, nothing shows),
# no supports; the tray's big base gets the 8 mm brim (lesson from the Taipei tray that warped); it peels off the
# tray's plain bottom edge
BASE = {"layer_height": "0.2", "wall_loops": "3", "sparse_infill_density": "10%", "sparse_infill_pattern": "gyroid",
        "infill_combination": "1", "enable_support": "0"}
# the Nuvia-look tray's crest narrows to a few millimetres: Arachne walls follow it (lesson: Arachne for anything thin)
TRAY = {**BASE, "layer_height": opt['tray_layer'], "brim_type": "outer_only", "brim_width": "8", "wall_generator": "arachne"}
# the skein's plies are 0.3 mm of relief on 3.6 mm bands: finer layers keep them crisp (small piece, so the time is small)
SKEIN = {**BASE, "layer_height": opt['skein_layer']}


def load(tag):
    d = np.load(W + f'{tag}_body.npz')
    m = m3d.Manifold(m3d.Mesh(vert_properties=np.asarray(d['V'], np.float32), tri_verts=np.asarray(d['F'], np.uint32)))
    assert m.status() == m3d.Error.NoError, m.status()
    return m


def on_bed(m, x, y, turn=0.0):
    m = m.rotate([0, 0, turn])
    b = m.bounding_box()
    return m.translate([x - (b[0] + b[3]) / 2, y - (b[1] + b[4]) / 2, -b[2]])


def check(name, m, brim):
    mm = m.to_mesh(); V = np.asarray(mm.vert_properties)[:, :3]
    t = trimesh.Trimesh(V, np.asarray(mm.tri_verts), process=False)
    foot = V[V[:, 2] < 0.05]
    b = m.bounding_box()
    r = dict(volume_cm3=round(m.volume() / 1e3, 1), size=np.round(np.array(b[3:]) - b[:3], 1).tolist(),
             bed_x=[round(b[0], 1), round(b[3], 1)], bed_y=[round(b[1], 1), round(b[4], 1)],
             base_x=[round(foot[:, 0].min() - brim, 1), round(foot[:, 0].max() + brim, 1)],
             base_y=[round(foot[:, 1].min() - brim, 1), round(foot[:, 1].max() + brim, 1)],
             pieces=len(t.split(only_watertight=False)), watertight=bool(t.is_watertight))
    assert 0 <= b[0] and b[3] <= 256 and 0 <= b[1] and b[4] <= 256, f'{name} is off the bed'
    assert r['base_x'][0] >= 0 and r['base_x'][1] <= 256 and r['base_y'][0] >= 0 and r['base_y'][1] <= 256, f'{name} brim off the bed'
    print(f'{name:8s}', r, flush=True)
    return r


tray = on_bed(load(opt['tray']), 128, 128)
skein = on_bed(load(opt['skein']), 128, 128)
rep = dict(tray=check('tray', tray, 8.0), skein=check('skein', skein, 0.0))
skein_parts = [('skein-pen-holder', skein, GRAY)]
if opt['solid_bottom'] > 0:
    # Allen (2026-12-20): "should the pen holder bottom be heavier so it wont tip?" It weighs about 113 g on a 5 cm foot,
    # so a push of about 35 g at the rim tips it with pens leaning in it. Solid infill in the bottom 30 mm (a modifier
    # box, nothing visible changes): about 190 g, the centre of mass 36 mm up instead of 51, a tilt of 28 degrees
    # instead of 21 with five pens leaning one way, and about 60% more push to tip; about 75 g and an hour more in
    # PrusaSlicer.
    b = skein.bounding_box()
    box = m3d.Manifold.cube([b[3] - b[0] + 4, b[4] - b[1] + 4, opt['solid_bottom']]).translate([b[0] - 2, b[1] - 2, 0])
    skein_parts.append(('solid-bottom', box, GRAY, 'modifier_part',
                        {'sparse_infill_density': '100%', 'sparse_infill_pattern': 'zig-zag'}))
    rep['skein_solid_bottom_mm'] = opt['solid_bottom']
objs = [dict(name='knit-tray', plate=1, settings=TRAY, parts=[('knit-tray', tray, GRAY)]),
        dict(name='skein-pen-holder', plate=2, settings=SKEIN, parts=skein_parts)]
one = {'filament_map_mode': 'Manual', 'filament_maps': ' '.join(['1'] * 9)}   # everything on nozzle 1
p = BP.write_project(objs, ['tray (gray)', 'pen holder (gray)'], OUT + 'knit-tray-and-pen-holder.3mf',
                     opt['template'] or None, plate_settings={1: one, 2: one})
json.dump(rep, open(OUT + "tray-and-pen-holder.json", "w"), indent=1, default=float)
print('wrote', p)
