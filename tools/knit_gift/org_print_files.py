"""Print file for the knit cushion tray and the yarn-skein pen holder, in Allen's Bambu Studio project (his X2D
settings and filament list): plate 1 the tray, plate 2 the skein, both filament 1 (the set's gray) on nozzle 1 (it reaches
the whole bed; nozzle 2 stops at x 20.5), no supports (both are shaped to print without: the Nuvia-look tray
tray_nuvia.py, skein_solid.py yarn=1; the pillow tray before it was tray_solid.py ledge=1 knit_fill=0.6 fill_blur=1.5,
trayL6).
Two files, one plate each (Allen, 2026-12-20: "given the tray and pen holder as two separate files and I am going to
publish them on makerworld"): knit-tray.3mf and skein-pen-holder.3mf, each with its own title and print profile (the
template's are the Taipei lamp's); combined=1 writes the old two-plate knit-tray-and-pen-holder.3mf instead.
Pen holder (Allen, 2026-12-20: "the inside can be smooth, it doesnt need the pattern in the inside, I want it to print
faster too"): skein4 (skein_solid.py yarn=1 hole=0: the edge and its coil kept, the hole plain), at 0.16 mm with 2 walls,
5 top / 3 bottom layers and adaptive cubic (the stand's quick inside). PrusaSlicer with the 30 mm solid bottom: skein3y
at 0.12 about 12.0 h, skein4 at 0.12 about 10.9 h (3 walls). The quick times first given (0.16 6.4 h, 0.20 5.3 h) were
sliced at 10000 acceleration by mistake; at the file's 4000/2000 0.16 quick is 6.8 h, and with the gentle moves below
0.16 7.9 h, 0.20 6.4 h, 0.12 10.4 h (2026-12-21; Bambu Studio about three quarters of these).
Gentler head moves in the pen holder's file (Allen, 2026-12-21, after his X2D warned "Multiple motion step loss
detected" on the knit tray and stand: "Update the pen holder ... to decrease the risk of this happening"):
bambu_project.gentle_moves, project-wide, so only in the pen holder's own file (gentle=0 leaves it as it was; the tray
printed well and keeps its settings).
    python org_print_files.py tray=trayN4 skein=skein4 template=<his .3mf> out=output/knit-gift/print"""
import sys, os, json, numpy as np, trimesh
import manifold3d as m3d
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
sys.path.insert(0, os.environ.get('KNIT_TOOLS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')))
import bambu_project as BP
opt = dict(tray='trayN4', skein='skein4', template='', out='output/knit-gift/print', skein_layer='0.16', tray_layer='0.2',
           solid_bottom=30.0, combined=0, gentle=1)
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
# the skein's plies are 0.3 mm of relief on 3.6 mm bands: finer layers keep them crisp. 0.12 mm until 2026-12-20; now
# 0.16 (Bambu's High Quality) with the stand's quick inside, as Allen asked for a faster print; skein_layer=0.12 for the old
SKEIN = {**BASE, "layer_height": opt['skein_layer'], "wall_loops": "2", "top_shell_layers": "5", "bottom_shell_layers": "3",
         "sparse_infill_pattern": "adaptivecubic"}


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
one = {'filament_map_mode': 'Manual', 'filament_maps': ' '.join(['1'] * 9)}   # everything on nozzle 1
tpl = opt['template'] or None
# Bambu Studio's Project tab (and MakerWorld's upload) read these; the pen holder's are the page's (docs/makerworld/
# skein-pen-holder.txt, filled again by makerworld_pack.py --model skein). The tray's outer wall and proportions were
# measured from HpInvent's "Nuvia" tray (MakerWorld, Standard Digital File License: personal printing, no sharing
# of remixes), so its file says so and is for Allen's own printing.
TRAY_META = {"Title": "Knit tray (personal print)", "Description":
             "For personal printing only: the outer shape follows HpInvent's Nuvia tray on MakerWorld (Standard Digital "
             "File License).", "ProfileTitle": "Tray: 0.2 mm, Arachne, 8 mm brim",
             "ProfileDescription": "One piece, gray PLA, no supports. 0.2 mm layers, 3 walls, Arachne, 10% gyroid, "
             "8 mm outer brim."}
import makerworld_pack as MW
_title, _prof = MW.read_text(MW.MODELS['skein']['text'])
SKEIN_META = {"Title": _title, "ProfileTitle": _prof['skein-pen-holder.3mf']['Name'],
              "ProfileDescription": _prof['skein-pen-holder.3mf']['Description']}
if opt['combined']:
    objs = [dict(name='knit-tray', plate=1, settings=TRAY, parts=[('knit-tray', tray, GRAY)]),
            dict(name='skein-pen-holder', plate=2, settings=SKEIN, parts=skein_parts)]
    p = BP.write_project(objs, ['tray (gray)', 'pen holder (gray)'], OUT + 'knit-tray-and-pen-holder.3mf', tpl,
                         plate_settings={1: one, 2: one}, meta=TRAY_META if tpl else None)
    print('wrote', p)
else:
    def gentle(cfg):
        for k, (a, b) in BP.gentle_moves(cfg).items():
            print(f'pen holder: {k} {a} -> {b}')
    for name, settings, parts, plate, meta, edit in (
            ('knit-tray', TRAY, [('knit-tray', tray, GRAY)], 'tray (gray)', TRAY_META, None),
            ('skein-pen-holder', SKEIN, skein_parts, 'pen holder (gray)', SKEIN_META,
             gentle if opt['gentle'] else None)):
        p = BP.write_project([dict(name=name, plate=1, settings=settings, parts=parts)], [plate], OUT + f'{name}.3mf',
                             tpl, plate_settings={1: one}, project_edit=edit, meta=meta if tpl else None)
        print('wrote', p)
json.dump(rep, open(OUT + "tray-and-pen-holder.json", "w"), indent=1, default=float)
