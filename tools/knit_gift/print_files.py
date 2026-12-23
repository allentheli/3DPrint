"""Print files for Emma's knit phone stand, in Allen's Bambu Studio project (his X2D settings and filament list).

Fit test (about half an hour, before the long stand print), pieces cut straight out of the stand and the photo:
  plate 1, gray: a ring of the puck tunnel (front wall with the light hole, the puck's pocket, the four crush ribs, the
  cable slot), a short plug with its finger pocket, and the photo seat's bottom-left corner (ledge and two bumps);
  plate 2, white: the matching corner of the tram photo.
The stand (`knit-stand.3mf`): plate 1 the stand (gray) with its plug (if it fits beside it). The photos
(`knit-photos.3mf`): plate 1 the tram photo, plate 2 the two spare photos (white), with gentler head moves for the whole
file (bambu_project.gentle_moves: Allen's X2D warned "Multiple motion step loss detected" on the knit prints, 2026-12-21,
and those settings are project-wide, so the photos got a file of their own and the stand's settings stay as they were).
photo_file=0 puts the photos back on plates 2 and 3 of the stand's file, with the stand's settings. Pieces are laid on
the bed the way they print.
    python print_files.py tag=stand7 template=<his .3mf> out=output/knit-gift/print
A knit swatch (stage=swatch, `knit-swatch.3mf`): a block cut out of the stand beside the photo window, at the stand's
own tilt and turn and with its settings, to see the knit print before the long print.
A photo sharpness test (stage=photo_test, `photo-sharpness-test.3mf`): the pieces in test_strips (litho.py part=...
notches=N: the same faces, toned as in the whole photo, 1 or 2 marks in the top edge) side by side on one plate,
with the photos' settings and gentle moves; Allen holds them beside his printed (blurry) photo."""
import sys, os, json, numpy as np, trimesh
import manifold3d as m3d
from shapely.geometry import Point, Polygon, box as sbox
from shapely.ops import unary_union
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
sys.path.insert(0, os.environ.get('KNIT_TOOLS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')))
import bambu_project as BP
from knit_gift import bambu_filament as BF
M, CS = m3d.Manifold, m3d.CrossSection
opt = dict(tag='stand10', template='', out='output/knit-gift/print', photos='litho_fam3,litho_fam1,litho_fam2',
           names='tram,rose-garden,kitchen', ring_len=14.0, test_plug=10.0, stage='all',
           interface='Bambu PETG Basic @BBL X2D 0.4 nozzle', interface_slot=9, interface_colour='#000000',
           inside='quick', sw_x='-100,-77', sw_z='70,110', photo_file=1,
           test_strips='litho_test1,litho_test2')
for a in sys.argv[1:]:
    k, v = a.split('='); opt[k] = type(opt[k])(v) if k in opt else v
OUT = opt['out'].rstrip('/') + '/'
os.makedirs(OUT, exist_ok=True)

meta = json.load(open(W + f"{opt['tag']}_meta.json")); o = meta['opt']
pj = json.load(open(W + o['press'])); C, e_up, e_n = map(np.array, (pj['C'], pj['e_up'], pj['e_n']))
front = C - pj['opt']['depth'] * e_n - np.array([0, 0, o['zcut']])       # in the print frame (stand base at z = 0)
ex = np.array([1.0, 0, 0])
s_ = o['puck_tilt']; nr = np.hypot(1, s_)
U = (e_up + s_ * e_n) / nr                                 # up the puck's face
A = (e_n - s_ * e_up) / nr                                 # along its axis toward the photo
O = front + o['puck_lt'] * e_up + o['puck_back'] * e_n     # centre of the puck's back face (pa = 0)
R = o['puck_d'] / 2
WALL_F = o['puck_h'] + o['ch_wall']                        # front face of the wall with the light hole

STAND = {"layer_height": "0.2", "wall_loops": "3", "sparse_infill_density": "10%", "sparse_infill_pattern": "gyroid"}
STAND_BODY = {**STAND, "brim_type": "outer_only", "brim_width": "8", "enable_support": "1", "support_type": "tree(auto)",
              "support_on_build_plate_only": "1"}
# the support's top layers (the ones touching the stand) in PETG from the second nozzle: PLA does not stick to PETG,
# so the supports come off cleanly. Top Z distance 0 is right for a different material (Bambu's own advice).
# interface=none leaves supports all gray.
PETG_IF = {"support_interface_filament": str(opt['interface_slot']), "support_top_z_distance": "0",
           "support_interface_top_layers": "3", "support_interface_spacing": "0"}
if opt['interface'] not in ('', 'none'):
    STAND_BODY.update(PETG_IF)
# Allen (2026-12-13): "the print time is about 28-30 hrs for the stand alone ... is there way to reduce it without
# compromizing quality?", then "speed is not of the upmost important, ... would it effect the quality or strength?".
# PrusaSlicer, stand8, his 0.16 High Quality speeds: 37.3 h / 603 g. Sparse infill every second layer (infill
# combination): 31.2 h / 575 g, the same gyroid printed in thicker passes behind 3 walls: nothing shows, strength about
# the same. Kept (inside=combine, the default). Tried and put back, since quality and strength come first:
# Bambu's Standard inner wall / infill speeds (only 0.2 h more: the knit's tiny moves never reach even the old speeds,
# and the gray would run near the hotend's flow limit), adaptive cubic for gyroid (3.8 h, 60 g less plastic inside),
# 5 top layers (0.8 h, a thinner skin over the domed tops). inside=fast: all of them (26.4 h / 500 g); inside=hq: none.
# Allen (2026-12-20, the 85% stand): "it still takes a long time, anyway we can shorten it?". inside=quick (the default
# since): only what is hidden changes, the knit's outer wall prints exactly as before. PrusaSlicer on stand16 (hqF,
# 0.2 mm): 21.3 h / 378 g as it was; 2 walls 19.3 h; 5 top and 3 bottom layers (1.0 mm on top, Bambu's Standard) 19.8 h;
# adaptive cubic 18.9 h; the three together 15.2 h / 284 g. Not used: thicker layers (0.24 mm alone took 22.7 h: the knit
# is tiny moves and 6 top layers get thicker; 14.3 h with the rest, and the stitches would step more); inner walls and
# infill at 10000 acceleration (13.6 h with the rest), because Bambu Studio keeps accelerations for the whole project
# (PrintConfig, not per object), so the photos on plates 2 and 3 would print differently too.
QUICK = {"infill_combination": "1", "wall_loops": "2", "top_shell_layers": "5", "bottom_shell_layers": "3",
         "sparse_infill_pattern": "adaptivecubic"}
INSIDE = {'hq': {}, 'combine': {"infill_combination": "1"}, 'quick': QUICK,
          'fast': {"infill_combination": "1", "inner_wall_speed": "300,600,600,200,200,200",
                   "sparse_infill_speed": "270,600,600,200,200,200",
                   "internal_solid_infill_speed": "250,600,600,200,200,200",
                   "sparse_infill_pattern": "adaptivecubic", "top_shell_layers": "5"}}
STAND_BODY.update(INSIDE[opt['inside']])
COUPON = {**STAND, "brim_type": "outer_only", "brim_width": "8"}
PHOTO = {"layer_height": "0.12", "sparse_infill_density": "100%", "wall_generator": "arachne", "brim_type": "outer_only",
         "brim_width": "8", "wall_loops": "5"}
# 5 walls (Allen, 2026-12-23: the printed photo "looks blurry"): with 2, every spot thicker than about 1.7 mm was filled
# with short zig-zag infill whose air gaps scatter the light; 4 Arachne walls a side already fill 3 mm solid (PrusaSlicer:
# no infill left, 4 h 42 min instead of 4 h 59, 15% fewer sharp turns), 5 for margin
# the full photos stand 102 mm tall on 4 cm2 (Allen, 2026-12-13: "it seems very dangerous printing it straight up"):
# PrusaSlicer flags "Low bed adhesion" with an 8 mm brim and not with 15 (2.5 min, 0.6 g more); the 35 mm fit-test corner
# keeps 8
PHOTO_TALL = {**PHOTO, "brim_width": "15"}
GRAY, WHITE = 1, 2                                         # filament numbers in his project's list


def to_manifold(V, F):
    m = M(m3d.Mesh(vert_properties=np.asarray(V, np.float32), tri_verts=np.asarray(F, np.uint32)))
    assert m.status() == m3d.Error.NoError, m.status()
    return m


def from_manifold(m):
    mm = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=False)


def load(name):
    d = np.load(W + name)
    return np.asarray(d['V'], float), np.asarray(d['F'], np.int64)


def in_frame(V, axes, origin):
    """coordinates of V along three orthonormal axes from origin"""
    return (V - origin) @ np.stack(axes, 1)


def teardrop_both(Rr, n=160):
    """circle with 45-degree points above and below: prints sideways with nothing steeper than 45 degrees"""
    c = Point(0, 0).buffer(Rr, n // 4)
    q = Rr / np.sqrt(2)
    up = Polygon([(0, Rr * np.sqrt(2)), (q, q), (0, 0), (-q, q)])
    dn = Polygon([(0, -Rr * np.sqrt(2)), (q, -q), (0, 0), (-q, -q)])
    return unary_union([c, up, dn])


def section_to_cs(poly):
    from shapely.geometry.polygon import orient
    return CS([np.asarray(orient(poly, 1.0).exterior.coords)[:-1]])            # counter-clockwise


def wedge_xyz(pu0, pu1, pa_floor, pa_u, half_w=12.0):
    """the plug's finger pocket, in plug-print coordinates (x = lx, y = -pu, z = -pa): under the mouth's top edge an
    undercut whose ceiling climbs at 45 degrees toward the puck (prints without support), for a fingertip to hook"""
    top = pu1 + (pa_floor - pa_u)
    yz = np.array([(-pu0, -pa_floor), (-top, -pa_floor), (-pu1, -pa_u), (-pu0, -pa_u)])
    V = np.concatenate([np.c_[np.full(4, -half_w), yz], np.c_[np.full(4, half_w), yz]])
    hull = trimesh.convex.convex_hull(V)
    return to_manifold(hull.vertices, hull.faces)


def pocket(pu0, pu1, pa_floor, pa_u, half_w=12.0, r=4.0):
    """mouth pu0..pu1 tall, 2 * half_w wide, open from the floor (pa_floor) out through the back, plus the undercut"""
    mouth = CS.square([2 * half_w - 2 * r, (pu1 - pu0) - 2 * r], center=True).offset(r, m3d.JoinType.Round, 0.2, 32)
    mouth = mouth.extrude(80.0).translate([0, -(pu0 + pu1) / 2, -pa_floor])
    return mouth + wedge_xyz(pu0, pu1, pa_floor, pa_u, half_w - 0.01)


def plug_frame(V):
    """plug print coordinates: x = lx, y = -pu, z = -pa (the face that presses on the puck flat on the bed)"""
    q = in_frame(V, [ex, -U, -A], O)
    return q


# ------------------------------------------------------------------ pieces
def stand_pieces():
    Vb, Fb = load(f"{opt['tag']}_body.npz")
    Vp, Fp = load(f"{opt['tag']}_plug.npz")
    body = to_manifold(Vb, Fb)
    plug = to_manifold(plug_frame(Vp), Fp)
    plug = plug - pocket(0.0, 12.0, -14.0, -25.0)          # finger pocket in the middle of the plug's back
    return body, plug


def tunnel_ring(body):
    """the tunnel as it is in the stand, 4 mm of stand around it, from 14 mm behind the puck to the light-hole wall;
    printed in the stand's own direction (tunnel lying down, pointed roof up), turned 9 degrees so the foot is flat"""
    mm = body.to_mesh()
    Vb, Fb = np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts)
    # ring frame: x = lx, y = -pa, z = pu (right-handed); rigid, so the body keeps its shape
    q = in_frame(Vb, [ex, -A, U], O)
    b = to_manifold(q, Fb)
    foot = -(R + 4.0) - 4.0                                # 4 mm under the cable slot's floor
    q = (R + 4.0) / np.sqrt(2)                             # where the ring's outside turns 45 degrees
    # a 48 mm wide foot with straight sides up to that point (nothing steeper than 45 degrees, no supports)
    sec = unary_union([teardrop_both(R + 4.0), sbox(-q, foot, q, 0)])
    sec = sec.intersection(sbox(-60, foot, 60, 80))
    region = section_to_cs(sec).extrude(WALL_F + opt['ring_len']).translate([0, 0, -opt['ring_len']])
    region = region.rotate([90, 0, 0])                     # extrusion axis z -> -y, i.e. along pa
    ring = b ^ region
    ring = ring.translate([0, 0, -foot])
    return ring


def test_plug(plug_full):
    """the plug's first test_plug mm (what sits in the ring's ribs), with a smaller finger pocket"""
    Vp, Fp = load(f"{opt['tag']}_plug.npz")
    p = to_manifold(plug_frame(Vp), Fp)
    p = p.trim_by_plane([0, 0, -1], -opt['test_plug'])     # keep z <= test_plug
    return p - pocket(0.0, 12.0, -4.0, -opt['test_plug'] + 1.0)


def recess_corner(body):
    """the photo seat's bottom-left corner: recess walls, the ledge behind the photo's border, the bump on the bottom
    wall (x = -45) and on the side wall (28 mm below the middle); printed the way the stand prints it"""
    bx = o.get('bump_x', 45.0)
    xs = (-(o['rec_w'] / 2 + 5.7), -(bx - 11.0))                           # (-82, -34) at full size
    RC2 = 2 * pj['opt'].get('RC', 250.0)
    pts = lambda lx, lt, lnc: front + lx * ex + lt * e_up + (lnc - lx ** 2 / RC2) * e_n
    z_c = pts(-bx, -o['rec_h'] / 2, o['ledge'])[2] - 6.0                   # 6 mm under the bump's foot
    led = [pts(x, t, o['ledge']) for x in np.linspace(*xs, 25) for t in (-o['rec_h'] / 2, -16.0)]
    y_b = max(p_[1] for p_ in led) + 4.0                                   # 4 mm behind the deepest bit of ledge
    c = body
    c = c.trim_by_plane([1, 0, 0], xs[0]).trim_by_plane([-1, 0, 0], -xs[1])
    c = c.trim_by_plane(-e_up, -(front @ e_up - 16.0))                       # lt <= -16
    c = c.trim_by_plane(-e_n, -(front @ e_n + 14.0))                         # ln <= 14 in front
    c = c.trim_by_plane([0, 0, 1], z_c).trim_by_plane([0, -1, 0], -y_b)
    parts = sorted(c.decompose(), key=lambda p_: -p_.volume())          # a knit speck the cut box catches goes
    if len(parts) > 1:
        print('seat corner: left out %d speck(s), %.1f mm3' % (len(parts) - 1, sum(p_.volume() for p_ in parts[1:])))
    return parts[0].translate([0, 0, -z_c])


def swatch(body):
    """Allen (2026-12-19): "do a little swatch for the current knitted pattern, and print at an angle that we would be
    printing". A block cut straight out of the stand where the back is solid and knitted on both faces, beside the
    photo window (x `sw_x`, z `sw_z`): the back's outside leaning back about 40 degrees (the stitch undersides filled,
    where supports would go if anything is wrong) and the front with its bunched rolls, both at the stand's own tilt.
    The cut faces are plain."""
    x0, x1 = map(float, opt['sw_x'].split(',')); z0, z1 = map(float, opt['sw_z'].split(','))
    c = body.trim_by_plane([1, 0, 0], x0).trim_by_plane([-1, 0, 0], -x1)
    c = c.trim_by_plane([0, 0, 1], z0).trim_by_plane([0, 0, -1], -z1)
    parts = sorted(c.decompose(), key=lambda p_: -p_.volume())          # a knit speck the box catches goes
    return parts[0].translate([0, 0, -z0])


def petg_setup(tpl):
    """the PETG support interface in slot `interface_slot`, pinned to nozzle 2: (project edit, plate settings)"""
    if opt['interface'] in ('', 'none') or not tpl:
        return None, None
    k = opt['interface_slot']
    maps = ['1'] * 9
    maps[k - 1] = '2'

    def edit(cfg):
        assert len(cfg['filament_map']) == len(maps), 'his template has 9 filaments; this one differs'
        n = BF.set_slot(cfg, k, opt['interface'], opt['interface_colour'], plate_temps_from=GRAY)
        cfg['filament_map'][k - 1] = '2'
        print(f'filament {k} is now {opt["interface"]} on nozzle 2 ({n} settings; plate temperatures from '
              f'filament {GRAY}, so the plate stays at PLA heat)')
    return edit, {1: {'filament_map_mode': 'Manual', 'filament_maps': ' '.join(maps)}}


def photo(name):
    V, F = load(f'{name}.npz')
    return to_manifold(V, F)


def photo_corner(ph):
    """the same corner of the photo (print frame: x = across, z = up the photo + 51), standing like the photo"""
    c = ph.trim_by_plane([1, 0, 0], -(o['rec_w'] / 2 + 5.7)).trim_by_plane([-1, 0, 0], o.get('bump_x', 45.0) - 11.0)
    c = c.trim_by_plane([0, 0, -1], -(o['rec_h'] / 2 - 0.3 - 16.0))      # up the photo to 16 mm under its middle
    return c


# ------------------------------------------------------------------ layout and checks
def on_bed(m, x, y, turn=0.0):
    """centre the piece's footprint at (x, y), resting on z = 0, turned about z by `turn` degrees"""
    m = m.rotate([0, 0, turn])
    b = m.bounding_box()
    return m.translate([x - (b[0] + b[3]) / 2, y - (b[1] + b[4]) / 2, -b[2]])


def report(name, m):
    t = from_manifold(m)
    comps = t.split(only_watertight=False)
    n = t.face_normals; a = t.area_faces; cz = t.triangles_center[:, 2]
    steep = (n[:, 2] < -np.cos(np.radians(45))) & (cz > 0.5)
    b = m.bounding_box()
    r = dict(volume_cm3=round(m.volume() / 1000, 1), size_mm=np.round(np.array(b[3:]) - b[:3], 1).tolist(),
             pieces=len(comps), watertight=bool(t.is_watertight),
             steeper_than_45_cm2=round(float(a[steep].sum()) / 100, 2),
             base_cm2=round(float(a[(n[:, 2] < -0.99) & (cz < 0.05)].sum()) / 100, 1))
    print(f'{name:22s}', r, flush=True)
    return r


def footprint(m, z_max=None):
    t = from_manifold(m)
    from shapely.geometry import MultiPoint
    P = t.vertices if z_max is None else t.vertices[t.vertices[:, 2] < z_max]
    return MultiPoint(P[:, :2]).convex_hull


def support_blocker(inset=0.6, h=1.0):
    """the stand's hollows (the puck tunnel to 45 mm behind the puck, the light hole, the light box), `inset` mm inside
    their walls, as a Bambu Studio support blocker: tree supports from the plate otherwise climb in through the back
    opening and the light hole (PrusaSlicer's did) for the light hole's 2 mm top, which bridges on its own"""
    import importlib
    argv0 = sys.argv
    sys.argv = ['stand_solid.py'] + [f'{k}={v}' for k, v in o.items() if k != 'ledge']
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))           # stand_solid.py sits beside this file
    SS = importlib.import_module('stand_solid')
    sys.argv = argv0
    SS.SB.update(S=np.load(W + f"{opt['tag']}_S.npy"), lo=np.array(meta['lo']), h=meta['h'])
    lift = np.array([0, 0, o['zcut']])                     # stand_solid works before the base was moved to z = 0
    hw, hh = o['rec_w'] / 2, o['rec_h'] / 2                 # the photo recess (76 x 51 at full size)
    corners = [front + lift + a * ex + b * e_up + c * e_n for a in (-hw, hw) for b in (-hh, hh) for c in (2, -75)]
    corners += [O + lift + a * ex + b * U + c * A for a in (-32, 32) for b in (-36, 44) for c in (-46, 13)]
    lo = np.min(corners, 0) - 3; hi = np.max(corners, 0) + 3
    n = np.ceil((hi - lo) / h).astype(int)
    xs, ys = (lo[0] + (np.arange(n[0]) + 0.5) * h, lo[1] + (np.arange(n[1]) + 0.5) * h)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    F = np.empty(n, np.float32)
    for kz in range(n[2]):
        P = np.stack([X.ravel(), Y.ravel(), np.full(X.size, lo[2] + (kz + 0.5) * h)], 1)
        _, lt_, ln_, _ = SS.frame(P)
        _, pa_ = SS.puck_frame(lt_, ln_)
        rec, cham_hole, tun = SS.cutters(P, SS.Sbase_at(P))
        void = np.minimum(cham_hole, np.maximum(tun, -(pa_ + 45.0)))
        F[:, :, kz] = (void + inset).reshape(X.shape)
    F[0], F[-1], F[:, 0], F[:, -1], F[:, :, 0], F[:, :, -1] = 1, 1, 1, 1, 1, 1      # closed at the grid's edges
    Vm, Fm = SS.mc(F, lo, h)
    t = trimesh.Trimesh(Vm - lift, Fm, process=True)
    parts = t.split(only_watertight=False)
    t = max(parts, key=lambda c: abs(c.volume))
    print(f'support blocker: {len(parts)} piece(s), kept {abs(t.volume) / 1000:.0f} cm3', flush=True)
    return to_manifold(t.vertices, t.faces)


def plug_spot(body_p, plug, margin=6.0, room=11.0, keep_out=None):
    """a place on the bed for the plug clear of the stand's shadow (its 8 mm brim and 3 mm more) and of `keep_out`
    (x0, y0, x1, y1: the prime tower and its brim): rasters at 1 mm"""
    from scipy import ndimage
    from scipy.signal import fftconvolve
    from shapely import affinity, contains_xy
    from shapely.geometry import MultiPoint
    Vb = np.asarray(body_p.to_mesh().vert_properties)[:, :3]
    occ = np.zeros((256, 256), bool)
    ij = np.clip(np.floor(Vb[:, :2]).astype(int), 0, 255)
    occ[ij[:, 0], ij[:, 1]] = True
    occ = ndimage.binary_fill_holes(ndimage.binary_closing(occ, iterations=3))
    yy, xx = np.mgrid[-int(room):int(room) + 1, -int(room):int(room) + 1]
    occ = ndimage.binary_dilation(occ, structure=(xx ** 2 + yy ** 2) <= room ** 2)
    if keep_out is not None:
        x0, y0, x1, y1 = (int(np.clip(v, 0, 256)) for v in keep_out)
        occ[max(x0 - int(room), 0):x1 + int(room), max(y0 - int(room), 0):y1 + int(room)] = True
    hull = MultiPoint(np.asarray(plug.to_mesh().vert_properties)[:, :2]).convex_hull
    gx, gy = np.mgrid[0:256, 0:256] + 0.5
    for turn in range(0, 360, 15):
        h = affinity.rotate(hull, turn, origin=(0, 0))
        x0, y0, x1, y1 = h.bounds
        w, d = int(np.ceil(x1 - x0)) + 1, int(np.ceil(y1 - y0)) + 1
        mx, my = np.mgrid[0:w, 0:d] + 0.5
        mask = contains_xy(h, mx + x0, my + y0).astype(float)
        hit = fftconvolve(occ.astype(float), mask[::-1, ::-1], mode='valid') > 0.5     # [i, j]: mask's corner at (i, j)
        ok = ~hit
        I, J = np.nonzero(ok)
        keep = (I >= margin) & (J >= margin) & (I + w <= 256 - margin) & (J + d <= 256 - margin)
        if keep.any():
            k = np.argmax(np.hypot(I[keep] + w / 2 - 128, J[keep] + d / 2 - 128))       # into a corner
            i, j = I[keep][k], J[keep][k]
            # place the turned plug so its outline's corner (x0, y0) lands at cell (i, j)
            m = plug.rotate([0, 0, turn])
            b = m.bounding_box()
            return m.translate([i - x0, j - y0, -b[2]])
    return None


def tower_place(body, brim=8.0, tower_brim=8.0, gap=0.5, tower=36.0, res=0.5):
    """How the stand is turned and where it and its prime tower go on plate 1. Bambu Studio warns "Prime Tower is too
    close to others, and collisions may be caused" when the tower's outline touches the stand's convex hull (its
    outline from above with every dent filled in; Print.cpp), and Allen got it wherever he dragged the tower
    (2026-12-13). His tower has rib walls: before slicing Bambu checks a square of max(depth limit by height,
    sqrt(purge / layer x infill gap)) + rib width / sqrt(2) = 29.5 + 5.7 = 35.1 mm here (171 mm tall; up to 38.5 in
    other versions), and after slicing the real outline: the square (about 30 mm: 60 mm3 per nozzle switch, two per
    PETG layer) with its rib ends, about `tower` mm, plus its auto brim (8 mm all round, `tower_brim`), about 52 mm.
    prime_tower_width does not change a rib-wall tower (WipeTower.cpp: side = sqrt(depth x width), depth ~ 1/width).
    So the stand is turned (quarter turns first, then each degree within 10 of them) and pushed into each corner of
    the bed, and the biggest free square is measured: clear of the hull (+`gap`) and of the stand's brim (`brim` + 1
    from its footprint), on the bed and where his second nozzle reaches (x >= 20.5; the stand's hull too, for the
    PETG). The first quarter turn with room for tower + 2 x tower_brim + 1 wins, else the biggest square; the tower
    is centred in it. Returns the turn (degrees about z), the offset after turning, the tower's front-left corner
    (wipe_tower_x/y: the rib outline's corner; its brim reaches tower_brim further) and the square's side."""
    from scipy import ndimage
    from scipy.spatial import ConvexHull
    from shapely.geometry import MultiPoint
    from shapely import affinity
    from skimage.draw import polygon as fill_poly
    V = np.asarray(body.to_mesh().vert_properties)[:, :3]
    P2 = V[:, :2]
    hull0 = MultiPoint(P2[ConvexHull(P2).vertices]).convex_hull
    foot0 = MultiPoint(V[V[:, 2] < 0.3][::3, :2])
    n = int(256 / res)
    r = int((brim + 1) / res)
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    disk = (xx ** 2 + yy ** 2) <= r * r
    want = tower + 2 * tower_brim + 1

    def measure(turn):
        hull = affinity.rotate(hull0, turn, origin=(0, 0))
        foot = np.asarray([(p.x, p.y) for p in affinity.rotate(foot0, turn, origin=(0, 0)).geoms])
        hx0, hy0, hx1, hy1 = hull.bounds
        fx0, fy0, fx1, fy1 = foot[:, 0].min(), foot[:, 1].min(), foot[:, 0].max(), foot[:, 1].max()
        xlo, xhi = max(21.5 - hx0, brim - fx0), min(255 - hx1, 256 - brim - fx1)        # 1 mm inside the bed
        ylo, yhi = max(1 - hy0, brim - fy0), min(255 - hy1, 256 - brim - fy1)
        if xlo > xhi or ylo > yhi:
            return None
        best = None
        hx, hy = np.asarray(hull.buffer(gap).exterior.coords).T
        for ox in (xlo, xhi):
            for oy in (ylo, yhi):
                blk = np.zeros((n, n), bool)
                rr, cc = fill_poly((hx + ox) / res, (hy + oy) / res, (n, n))
                blk[rr, cc] = True
                fb = np.zeros((n, n), bool)
                ij = np.clip(((foot + [ox, oy]) / res).astype(int), 0, n - 1)
                fb[ij[:, 0], ij[:, 1]] = True
                blk |= ndimage.binary_dilation(fb, structure=disk)
                blk[:int(np.ceil(20.5 / res)), :] = True
                cd = ndimage.distance_transform_cdt(np.pad(~blk, 1), metric='chessboard')[1:-1, 1:-1]
                k = np.unravel_index(np.argmax(cd), cd.shape)
                side = (2 * cd[k] - 1) * res
                if best is None or side > best[0]:
                    c = ((k[0] + 0.5) * res - tower / 2, (k[1] + 0.5) * res - tower / 2)
                    best = (side, turn, np.array([ox, oy, 0.0]), c)
        return best

    found = [f for f in map(measure, (0, 90, 270, 180)) if f is not None]
    fit = [f for f in found if f[0] >= want]
    if not fit:
        found += [f for f in map(measure, [q + d for q in (0, 90, 270, 180) for d in range(-10, 11) if d])
                  if f is not None]
    side, turn, off, corner = fit[0] if fit else max(found, key=lambda f: (f[0], -abs((f[1] + 45) % 90 - 45)))
    return turn, off, (round(float(corner[0]), 1), round(float(corner[1]), 1)), round(float(side), 1)


# the project's title and print profile (Bambu Studio's Project tab); the template's are the Taipei lamp's
META = dict(stand={"Title": "Knit phone stand with photo light (personal print)", "ProfileTitle": "Stand, plug and photos",
                   "ProfileDescription": "Plate 1 the stand and its plug (gray, 0.20 mm, the stand with 2 walls and adaptive cubic inside, tree supports on the build plate "
                   "with a PETG interface on nozzle 2), plate 2 the photo, plate 3 the spare photos (white, 0.12 mm, "
                   "100%, standing)."},
            stand_only={"Title": "Knit phone stand with photo light (personal print)", "ProfileTitle": "Stand and plug",
                        "ProfileDescription": "The stand and its plug (gray, 0.20 mm, the stand with 2 walls and adaptive "
                        "cubic inside, tree supports on the build plate with a PETG interface on nozzle 2). The photos "
                        "are in knit-photos.3mf."},
            photos={"Title": "Knit phone stand: photos (personal print)", "ProfileTitle": "Photos, gentle moves",
                    "ProfileDescription": "Plate 1 the photo for the stand, plate 2 the two spare photos (white, 0.12 mm, "
                    "100%, 5 walls, standing, 15 mm brim; the photos sharpened). Gentler head moves for this file: "
                    "acceleration 2500 (outer wall and top 1500, travel 5000) and Avoid crossing walls on."},
            fit={"Title": "Knit phone stand: fit test (personal print)", "ProfileTitle": "Fit test",
                 "ProfileDescription": "Plate 1 the light's tunnel ring, a test plug and the photo seat's corner (gray); "
                 "plate 2 the photo's corner (white)."},
            photo_test={"Title": "Knit phone stand: photo sharpness test (personal print)",
                        "ProfileTitle": "Photo sharpness test",
                        "ProfileDescription": "The same two faces two ways, standing (white, 0.12 mm, 5 walls, gentle "
                        "moves). Marks in the top edge: 1 sharpened as in the new photos file, 2 sharpened more."},
            swatch={"Title": "Knit phone stand: knit swatch (personal print)", "ProfileTitle": "Knit swatch",
                    "ProfileDescription": "A piece of the stand's back at the stand's own tilt, with the stand's settings."})


def gentle_photos(cfg):
    for k, (a, b) in BP.gentle_moves(cfg, lift=None).items():
        print(f'photos: {k} {a} -> {b}')


if __name__ == '__main__':
    tpl = opt['template'] or None
    if opt['stage'] == 'photo_test':                     # three small pieces of the photo, side by side
        tags = opt['test_strips'].split(',')
        strips = [photo(t) for t in tags]
        widths = [s_.bounding_box()[3] - s_.bounding_box()[0] for s_ in strips]
        gap = 22.0                                       # 8 mm brims and room between them
        x = 128 - (sum(widths) + gap * (len(widths) - 1)) / 2
        objs = []
        for i, (t, s_, w_) in enumerate(zip(tags, strips, widths)):
            report(f'test piece {i + 1}', s_)
            objs.append(dict(name=f'photo-test-{i + 1}', plate=1, settings=PHOTO,
                             parts=[(f'photo-test-{i + 1}', on_bed(s_, x + w_ / 2, 128), WHITE)]))
            x += w_ + gap
        p = BP.write_project(objs, ['photo test (white)'], OUT + 'photo-sharpness-test.3mf', tpl,
                             project_edit=gentle_photos, meta=META['photo_test'] if tpl else None)
        print('wrote', p)
        sys.exit()
    rep = {}
    body, plug = stand_pieces()
    rep['body'] = report('stand body', body)
    if opt['stage'] == 'swatch':                          # the knit swatch only, turned as the stand is on its plate
        sw = swatch(body)
        report('knit swatch', sw)
        turn = tower_place(body)[0]
        sw_p = on_bed(sw, 128, 128, turn)
        from_manifold(sw_p).export(OUT + 'knit-swatch.stl')
        edit, plates = petg_setup(tpl)
        p = BP.write_project([dict(name='knit-swatch', plate=1, settings=STAND_BODY,
                                   parts=[('knit-swatch', sw_p, GRAY)])], ['knit swatch (gray)'],
                             OUT + 'knit-swatch.3mf', tpl, plate_settings=plates, project_edit=edit,
                             meta=META['swatch'] if tpl else None)
        print(f'swatch turned {turn} degrees like the stand; wrote', p)
        sys.exit()
    rep['plug'] = report('plug (with pocket)', plug)
    ring = tunnel_ring(body)
    tplug = test_plug(plug)
    corner = recess_corner(body)
    photos = [photo(n) for n in opt['photos'].split(',')]
    pcorner = photo_corner(photos[0])
    for n_, m_ in (('test: tunnel ring', ring), ('test: plug', tplug), ('test: seat corner', corner),
                   ('test: photo corner', pcorner)):
        rep[n_] = report(n_, m_)
    for n_, m_ in zip(opt['names'].split(','), photos):
        rep['photo ' + n_] = report('photo ' + n_, m_)
    for n_, m_ in (('tunnel-ring', ring), ('test-plug', tplug), ('seat-corner', corner), ('photo-corner', pcorner),
                   ('plug', plug)):
        from_manifold(m_).export(OUT + f'{n_}.stl')
    json.dump(rep, open(OUT + 'pieces.json', 'w'), indent=1)
    if opt['stage'] == 'pieces':
        sys.exit()
    if opt['stage'] != 'stand':                           # stage=stand skips the fit test file

        # ---- fit test file: plate 1 gray (ring, plug, seat corner), plate 2 white (photo corner)
        t1 = [dict(name='tunnel-ring', plate=1, settings=COUPON, parts=[('tunnel-ring', on_bed(ring, 80, 128), GRAY)]),
              dict(name='test-plug', plate=1, settings=STAND, parts=[('test-plug', on_bed(tplug, 175, 80), GRAY)]),
              dict(name='seat-corner', plate=1, settings=COUPON, parts=[('seat-corner', on_bed(corner, 175, 175), GRAY)]),
              dict(name='photo-corner', plate=2, settings=PHOTO, parts=[('photo-corner', on_bed(pcorner, 128, 128), WHITE)])]
        p = BP.write_project(t1, ['stand fit test (gray)', 'photo fit test (white)'], OUT + 'knit-stand-fit-test.3mf', tpl,
                             meta=META['fit'] if tpl else None)
        print('wrote', p)

    # ---- the stand: body (+ plug if it fits beside it), the tram photo, the two spares
    bb = body.bounding_box()
    # turned and placed so the prime tower gets a free corner (tower_place); the whole stand stays where his X2D's
    # second nozzle reaches (x >= 20.5), so the PETG interface on it reaches everything under the stand
    turn, off, spot, side = tower_place(body)
    body_p = body.rotate([0, 0, turn]).translate(off)
    tw = (spot[0] - 8.0, spot[1] - 8.0, spot[0] + 36.0 + 8.0, spot[1] + 36.0 + 8.0)       # tower with its brim
    best = plug_spot(body_p, plug, keep_out=tw)
    blocker_p = support_blocker().rotate([0, 0, turn]).translate(off)
    objs = [dict(name='knit-stand', plate=1, settings=STAND_BODY,
                 parts=[('knit-stand', body_p, GRAY), ('no-supports-inside', blocker_p, GRAY, 'support_blocker')])]
    names = ['stand (gray)']
    if best is not None:
        objs.append(dict(name='plug', plate=1, settings=STAND, parts=[('plug', best, GRAY)]))
        print('plug fits beside the stand, at', np.round(best.bounding_box(), 1))
    else:
        objs.append(dict(name='plug', plate=2, settings=STAND, parts=[('plug', on_bed(plug, 128, 128), GRAY)]))
        names.append('plug (gray)')
        print('plug gets a plate of its own')
    pnames = opt['names'].split(',')
    pobjs, pplates = [], []                              # the photos: own file (photo_file=1) or the stand's plates
    pn = 1 if opt['photo_file'] else len(names) + 1
    pobjs.append(dict(name=f'photo-{pnames[0]}', plate=pn, settings=PHOTO_TALL,
                      parts=[(f'photo-{pnames[0]}', on_bed(photos[0], 128, 128), WHITE)]))
    pplates.append(f'photo: {pnames[0]} (white)')
    for i, (n_, m_) in enumerate(zip(pnames[1:], photos[1:])):
        pobjs.append(dict(name=f'photo-{n_}', plate=pn + 1, settings=PHOTO_TALL,
                          parts=[(f'photo-{n_}', on_bed(m_, 128, 95 + 66 * i), WHITE)]))
    pplates.append('spare photos (white)')
    if not opt['photo_file']:
        objs += pobjs
        names += pplates
    print(f'stand turned {turn} degrees, on plate 1 at', np.round(body_p.bounding_box(), 1), '; prime tower corner at',
          spot, f'(36 mm, 52 with its brim) in a free {side} mm square clear of the stand\'s hull')
    edit, plates = petg_setup(tpl)
    p = BP.write_project(objs, names, OUT + 'knit-stand.3mf', tpl, wipe_tower={1: spot} if spot else None,
                         plate_settings=plates, project_edit=edit,
                         meta=(META['stand_only'] if opt['photo_file'] else META['stand']) if tpl else None)
    print('wrote', p, names)
    if opt['photo_file']:
        # Allen (2026-12-21), after "Multiple motion step loss detected" on the knit tray and stand: "Update the pen
        # holder and the photo part of the stand to decrease the risk of this happening (not sure if applicable to the
        # photos)". It is: a standing photo is as wiggly as the knit (PrusaSlicer: 224 turns sharper than 45 degrees
        # per metre of extrusion, the tray 190, the smooth plug 100). Accelerations, Avoid crossing walls and the lift
        # are project-wide, so the photos get a file of their own and the stand keeps its settings. The lift stays 0.4:
        # a standing photo has no bumps to clear, and 0.8 on its 30,000 travels cost 26 min in PrusaSlicer (tram photo:
        # 4 h 26 min as it was, 4 h 59 min gentle).
        p = BP.write_project(pobjs, pplates, OUT + 'knit-photos.3mf', tpl, project_edit=gentle_photos,
                             meta=META['photos'] if tpl else None)
        print('wrote', p, pplates)
