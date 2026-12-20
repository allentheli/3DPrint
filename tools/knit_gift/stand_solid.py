"""Printable stand from the simulated cloth (lounge_F4): one solid with the knit baked in, the photo window, the
lithophane seat and the tunnel behind it, plus the parts that close it: the white light tube and the knit back plug
that holds the LED puck.

Pipeline: the bag is split into its two chambers (roll, back cushion), each Loop-subdivided (uv carried along),
voxelised by ray parity, given an exact signed distance near its surface (nearest dense vertex, point-to-plane),
then joined with a smooth union (radius k: the stitch becomes a solid neck), cut (window, seat + tunnel, flat base),
meshed by marching cubes and displaced along the normals by the knit tile in the fabric's own coordinates.
    python stand_solid.py [src=lounge_F4.npz] [pitch=0.5] [k=8] [stage=all]"""
import sys, os, json, time, numpy as np, trimesh
from scipy.spatial import cKDTree
from scipy import ndimage
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
opt = dict(src='lounge_F4.npz', press='press_U1h.json', pitch=0.5, k=8.0, zcut=3.0, amp=0.75, out='stand1', loops=3,
           litho_t=3.0, litho_front=0.5, rec_w=152.6, rec_h=102.6, rec_r=10.0, gap_litho=0.3, litho_bite=0.1,
           ch_w=146.6, ch_h=96.6, ch_r=7.0, ch_back=-45.0, ch_wall=2.0, skin=3.0,
           puck_d=59.8, puck_h=8.5, puck_lt=-3.0, puck_back=-53.5, puck_tilt=0.29, gap=0.2, rib_bite=0.1, win_w=146.0, win_h=96.0, win_r=9.0, extra='', cable='slot', ch_lim_t0=-10.0, ch_lim_n0=0.0, ch_lim_t1=-45.0, ch_lim_n1=-40.0, ceil45=0,
           flat_mid=0.0, flat_back=0.0, flat_r=40.0, flat_k=2.0, flat_inset=12.0, flat_round=4.0,
           tile='knit_tile.png', sw=4.2, sh=3.4, refine=0, settle=0, simplify=0.0, underfill=0.0, cable_ramp=0.0,
           bump_t=28.0, bump_x=45.0, cable_ramp_len=8.0)
# the bold knit (Allen, 2026-12-19, after the tray): tile=knit_tile_bold.png sw=5.4 sh=3.9 amp=1.4 refine=1 settle=1 --
# refine splits the knit's faces 1-to-4 before the knit goes on (0.25 mm, so the deeper stitches are not blocky; the
# shape is unchanged), settle smooths the few folds the deeper knit makes at marching cubes' slivers; simplify=0.004
# then merges triangles where that moves the surface no more than about 0.03 mm (5.5 to 2.2 million faces, so the
# slicer copes; Allen: "simplify without loosing detail"); underfill=57 fills each stitch's underside where the
# surface faces down, so the deep knit adds no spots past 60 degrees for supports to grow to (solidlib.underfill)
# cable_ramp=6 (Allen, 2026-12-20: "is there enough space for the puck light's wire to come out?"): the cable slot's floor
# slopes down to the back at 45 degrees from the slot's inner end, down to 6 mm deeper, until 8 mm behind the light, so
# the cord out of the light's notch bends gently (a 3 mm cord: about 9 mm bend radius, was 2.8) instead of folding at
# a right angle in the 4.4 mm under the light's rim. cable_ramp_len: how far behind the light the deeper floor runs (8 mm;
# the 85% stand, stand15, needs it to run on out over the bolster's top, which sits right behind the slot there)
opt['ledge'] = opt['litho_front'] - opt['litho_t']
for a in sys.argv[1:]:
    k, v = a.split('='); opt[k] = type(opt[k])(v) if k in opt else v
T0 = time.time()
def log(*a):
    print('[%5.0f s]' % (time.time() - T0), *a, flush=True)

NX, NY, SW, SH = 8, 10, opt['sw'], opt['sh']              # knit tile (stitches, mm) as in knit_tile.py / renders

d = np.load(W + opt['src']); V0, F0, uv0, panel0 = d['V'], d['F'], d['uv'], d['panel']
uvk0 = d['uvk'] if 'uvk' in d.files else uv0                # knit coordinates (iron.py takes a fold's extra fabric out)
cfg = json.loads(str(d['cfg'])); RL, BL, BW = cfg['RL'], cfg['BL'], cfg['BW']; L = RL + BL
pj = json.load(open(W + opt['press'])); C, e_up, e_n = map(np.array, (pj['C'], pj['e_up'], pj['e_n'])); po = pj['opt']
RC = float(po.get('RC', 250.0))                             # the pressed plate's curve (250 mm; smaller in a scaled copy)
front = C - po['depth'] * e_n; ex = np.array([1.0, 0, 0])


def frame(P):
    """plate frame: across, up the photo, out of the photo; lnc = height above the curved plate front"""
    rel = P - front
    lx, lt, ln = rel @ ex, rel @ e_up, rel @ e_n
    return lx, lt, ln, ln + lx ** 2 / (2 * RC)


def puck_frame(lt, ln):
    """the puck's own frame, tilted to follow the sloping back (top edge forward by puck_tilt per mm up):
    pu = up its face, pa = along its axis toward the photo, 0 at its back face (the plug's face)"""
    s = opt['puck_tilt']; nr = np.hypot(1.0, s)
    du, dn = lt - opt['puck_lt'], ln - opt['puck_back']
    return (du + s * dn) / nr, (-s * du + dn) / nr


def sd_rr(x, y, w, h, r):
    qx, qy = np.abs(x) - (w / 2 - r), np.abs(y) - (h / 2 - r)
    return np.hypot(np.clip(qx, 0, None), np.clip(qy, 0, None)) + np.minimum(np.maximum(qx, qy), 0) - r


# ---------------------------------------------------------------- dense chambers
def chambers():
    vm = uv0[F0][:, :, 1].mean(1)
    out = []
    for name, sel in (('roll', vm < RL), ('back', vm > RL)):
        Fs = F0[sel]; used = np.unique(Fs); remap = -np.ones(len(V0), int); remap[used] = np.arange(len(used))
        Fs = remap[Fs]; Vs = V0[used]; As = np.c_[uv0[used], panel0[used].astype(float)]
        Vd, Fd = Vs, Fs; Ad = As; Kd = np.c_[uvk0[used], np.zeros(len(used))]   # (subdivision takes 3 columns)
        for _ in range(opt['loops']):
            Vd2, Fd2 = trimesh.remesh.subdivide_loop(Vd, Fd, iterations=1)
            Ad2, Fd3 = trimesh.remesh.subdivide_loop(Ad, Fd, iterations=1)
            Kd2, Fd4 = trimesh.remesh.subdivide_loop(Kd, Fd, iterations=1)
            assert (Fd2 == Fd3).all() and (Fd2 == Fd4).all()
            Vd, Fd, Ad, Kd = Vd2, Fd2, Ad2, Kd2
        m = trimesh.Trimesh(Vd, Fd, process=False)
        log(name, 'dense', len(Vd), 'verts', len(Fd), 'faces', 'watertight', m.is_watertight, 'vol %.2f L' % (m.volume / 1e6))
        lim = (BW / 2, 0.0, RL) if name == 'roll' else (BW / 2, RL, L)     # seams in the flat pattern
        out.append(dict(name=name, V=Vd, F=Fd, uv=Kd[:, :2], uvs=Ad[:, :2], panel=Ad[:, 2], N=m.vertex_normals.copy(),
                        lim=np.tile(lim, (len(Vd), 1))))       # uv: knit texture, uvs: the flat pattern (seam fades)
    if opt['extra']:                                      # the back bolster (make_bolster.py): a scaled copy of the roll
        e = np.load(W + opt['extra'], allow_pickle=True); eo = json.loads(str(e['cfg']))['opt']
        Vd, Fd, Ad = e['V'].astype(float), e['F'], np.c_[e['uv'], e['panel'].astype(float)]
        Kd = np.c_[e['uvk'] if 'uvk' in e.files else e['uv'], np.zeros(len(Vd))]   # knit coordinates (scale_stand.py)
        for _ in range(opt['loops']):
            Vd2, Fd2 = trimesh.remesh.subdivide_loop(Vd, Fd, iterations=1)
            Ad2, _ = trimesh.remesh.subdivide_loop(Ad, Fd, iterations=1)
            Kd2, _ = trimesh.remesh.subdivide_loop(Kd, Fd, iterations=1)
            Vd, Fd, Ad, Kd = Vd2, Fd2, Ad2, Kd2
        m = trimesh.Trimesh(Vd, Fd, process=False)
        log('bolster dense', len(Vd), 'verts, watertight', m.is_watertight, 'vol %.2f L' % (m.volume / 1e6))
        lim = (BW / 2 * eo['sx'], 0.0, RL * eo['s'])
        out.append(dict(name='bolster', V=Vd, F=Fd, uv=Kd[:, :2], uvs=Ad[:, :2], panel=Ad[:, 2], N=m.vertex_normals.copy(),
                        lim=np.tile(lim, (len(Vd), 1))))
    return out


# ---------------------------------------------------------------- voxels
def grid_setup(Vall):
    h = opt['pitch']
    lo = Vall.min(0) - 3 * h - opt['k']; hi = Vall.max(0) + 3 * h + opt['k']
    lo[2] = max(lo[2], opt['zcut'] - 2 * h)
    n = np.ceil((hi - lo) / h).astype(int)
    return lo, h, n


def occupancy(V, F, lo, h, n):
    """inside test at voxel centres by ray parity along +z (winding sum, robust at the stitch)"""
    tri = V[F]; a = tri[:, :, :2]
    e1, e2 = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]
    det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
    ok = np.abs(det) > 1e-12
    tri, a, e1, e2, det = tri[ok], a[ok], e1[ok], e2[ok], det[ok]
    ox, oy = lo[0] + 1.2345e-4 * h, lo[1] + 2.3456e-4 * h
    i0 = np.ceil((a[:, :, 0].min(1) - ox) / h - 0.5).astype(int); i1 = np.floor((a[:, :, 0].max(1) - ox) / h - 0.5).astype(int)
    j0 = np.ceil((a[:, :, 1].min(1) - oy) / h - 0.5).astype(int); j1 = np.floor((a[:, :, 1].max(1) - oy) / h - 0.5).astype(int)
    D = np.zeros((n[0], n[1], n[2] + 1), np.int16)
    K = int(max((i1 - i0).max(), (j1 - j0).max())) + 1
    sgn = np.where(det < 0, 1, -1).astype(np.int16)      # outward normal down: entering the solid going up
    for di in range(K):
        for dj in range(K):
            i, j = i0 + di, j0 + dj
            s = (i <= i1) & (j <= j1)
            if not s.any():
                continue
            px = ox + (i[s] + 0.5) * h; py = oy + (j[s] + 0.5) * h
            A0 = a[s, 0]; E1, E2, De = e1[s], e2[s], det[s]
            l1 = ((px - A0[:, 0]) * E2[:, 1] - (py - A0[:, 1]) * E2[:, 0]) / De
            l2 = ((py - A0[:, 1]) * E1[:, 0] - (px - A0[:, 0]) * E1[:, 1]) / De
            inside = (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
            if not inside.any():
                continue
            Tz = tri[s][:, :, 2]
            z = Tz[:, 0] + l1 * (Tz[:, 1] - Tz[:, 0]) + l2 * (Tz[:, 2] - Tz[:, 0])
            k = np.floor((z - lo[2]) / h - 0.5).astype(int) + 1
            ii, jj, kk = i[s][inside], j[s][inside], np.clip(k[inside], 0, n[2])
            good = (ii >= 0) & (ii < n[0]) & (jj >= 0) & (jj < n[1])
            np.add.at(D, (ii[good], jj[good], kk[good]), sgn[s][inside][good])
    occ = np.cumsum(D, axis=2, dtype=np.int16)[:, :, :n[2]] > 0
    return occ


def sdf_chamber(ch, lo, h, n, band):
    occ = occupancy(ch['V'], ch['F'], lo, h, n)
    log(ch['name'], 'occupancy', int(occ.sum()) * h ** 3 / 1e6, 'L')
    # band: voxels near the surface (from the occupancy boundary)
    edge = occ ^ ndimage.binary_erosion(occ)
    nb = ndimage.distance_transform_edt(~edge, return_distances=True).astype(np.float32) * h <= band + h
    idx = np.nonzero(nb)
    P = lo + (np.stack(idx, 1) + 0.5) * h
    tree = cKDTree(ch['V'])
    dist = np.empty(len(P), np.float32)
    for c0 in range(0, len(P), 4_000_000):
        Pc = P[c0:c0 + 4_000_000]
        dd, ii = tree.query(Pc, workers=4)
        pp = np.abs(np.einsum('ij,ij->i', Pc - ch['V'][ii], ch['N'][ii]))
        dist[c0:c0 + 4_000_000] = np.minimum(dd, pp)        # point-to-plane near the surface
    S = np.full(n, band, np.float32)
    S[idx] = np.minimum(dist, band)
    S[occ] *= -1
    log(ch['name'], 'sdf band voxels', len(P))
    return S


def smin(a, b, k):
    hh = np.clip(k - np.abs(a - b), 0, None) / k
    return np.minimum(a, b) - hh * hh * k * 0.25


# ---------------------------------------------------------------- cutters (analytic, evaluated per voxel / vertex)
# The lithophane goes in from the front: a recess the photo plate sits in (front 0.3 mm under the pressed cloth), a
# 3 mm ledge behind its border, the light chamber behind it (stopping 3 mm short of the outer skin), and the LED puck
# from the back through a round tunnel, held against the chamber's back wall by a round knit plug.
def tear(lx, pu, R):
    """teardrop: the circle's top closed by a 45-degree roof (a printable sideways hole), apex at pu = R*sqrt2"""
    return np.minimum(np.hypot(lx, pu) - R, np.maximum((pu + np.abs(lx)) / np.sqrt(2) - R, R / np.sqrt(2) - pu))


def ribs_on(depth, lat, stand):
    """crush rib cross-section: stands `stand` in from the wall, 1.6 mm wide at the wall, 0.4 at the tip"""
    hw = 0.8 - 0.6 * np.clip(depth / stand, 0, 1)
    return np.maximum(depth - stand, lat - hw)


def cutters(P, Sb):
    """fields (negative inside) of everything removed from the stand body: recess, chamber + light hole, puck tunnel"""
    lx, lt, ln, lnc = frame(P)
    o = opt
    rec2d = sd_rr(lx, lt, o['rec_w'], o['rec_h'], o['rec_r'])
    rec = np.maximum.reduce([rec2d, o['ledge'] - lnc, lnc - 40.0])
    # bumps on the recess's side walls and bottom so the plate stays put (stand gap + bite in from the wall)
    st = o['gap_litho'] + o['litho_bite']; dep = -rec2d
    bump = np.full(len(P), 1e3)
    for t_i in (-o['bump_t'], o['bump_t']):
        bump = np.minimum(bump, np.where(np.abs(lx) > o['rec_w'] / 2 - 2, ribs_on(dep, np.abs(lt - t_i), st), 1e3))
    for x_i in (-o['bump_x'], o['bump_x']):
        bump = np.minimum(bump, np.where(lt < -(o['rec_h'] / 2 - 2), ribs_on(dep, np.abs(lx - x_i), st), 1e3))
    rec = np.maximum(rec, -bump)
    pu, pa = puck_frame(lt, ln)
    wall_f = o['puck_h'] + o['ch_wall']                   # chamber's back wall front face, in the puck frame
    cham = np.maximum.reduce([sd_rr(lx, lt, o['ch_w'], o['ch_h'], o['ch_r']), lnc - o['ledge'] - 0.01,
                              -(pa - wall_f), Sb + o['skin']])
    if o['ch_lim_n0'] < 0:                                # keep the chamber's lower part shallow: the back cushion is
        k_ = (o['ch_lim_n1'] - o['ch_lim_n0']) / (o['ch_lim_t1'] - o['ch_lim_t0'])     # thin there (sturdy bottom)
        cham = np.maximum(cham, (o['ch_lim_n0'] + k_ * (lt - o['ch_lim_t0'])) - ln)
    if o['ceil45']:                                      # the chamber's ceiling sloped down to the back at 45 degrees
        # (it was 57 past vertical and would sag), through the chamber's top front edge, so no light is lost
        tcap, ncap = o['ch_h'] / 2, o['ledge'] - lx ** 2 / (2 * RC)
        K = (front[2] + front[1]) + tcap * (e_up[2] + e_up[1]) + ncap * (e_n[2] + e_n[1])
        cham = np.maximum(cham, (P[:, 2] + P[:, 1] - K) / np.sqrt(2))
    r = np.hypot(lx, pu)
    hole = np.maximum.reduce([r - 27.5, pa - (wall_f + 1), (o['puck_h'] - 1) - pa])
    tun = np.maximum(tear(lx, pu, o['puck_d'] / 2), pa - o['puck_h'])
    # four crush ribs on the tunnel's round part (below the roof) where the plug sits
    dep = -(r - o['puck_d'] / 2); ang = np.arctan2(pu, lx)
    rib = np.full(len(P), 1e3)
    for a0 in np.radians([20, 160, 235, 305]):        # clear of the roof and of the cable groove at the bottom
        lat = np.abs((ang - a0 + np.pi) % (2 * np.pi) - np.pi) * o['puck_d'] / 2
        rib = np.minimum(rib, ribs_on(dep, lat, o['gap'] + o['rib_bite']))
    rib = np.maximum(rib, pa + 2.0)
    tun = np.maximum(tun, -rib)
    if o['cable'] == 'slot':                              # the Taipei/Cranbrook lamps' cable slot (6 x 5 mm, tested):
        R = o['puck_d'] / 2                               # along the tunnel's bottom from the puck's back face out
        slot = np.maximum.reduce([np.abs(lx) - 3.0, -(pu + R + 4.0), pu + R - 1.0, pa - 4.0])
        if o['cable_ramp'] > 0:                           # the floor sloping down to the back (45 degrees), see opt
            D = o['cable_ramp']
            ramp = np.maximum.reduce([np.abs(lx) - 3.0, -(pu + R + 4.0 + (4.0 - pa)) / np.sqrt(2.0),
                                      -(pu + R + 4.0 + D), pu + R - 1.0, pa - 4.0, -(pa + o['cable_ramp_len'])])
            slot = np.minimum(slot, ramp)
        tun = np.minimum(tun, slot)
    return rec, np.minimum(cham, hole), tun


def plug_shape(P, Sb):
    """the round back plug behind the puck, with a cable groove along its bottom"""
    lx, lt, ln, lnc = frame(P)
    o = opt
    pu, pa = puck_frame(lt, ln)
    r = np.hypot(lx, pu)
    cyl = np.maximum(tear(lx, pu, o['puck_d'] / 2 - o['gap']), pa)
    if o['cable'] == 'slot':                              # the cable runs in the stand's slot under the plug
        return cyl
    groove = np.maximum.reduce([np.abs(lx) - 3.0, pu - (-o['puck_d'] / 2 + 6.0), pa - 2.0])
    return np.maximum(cyl, -groove)


# ---------------------------------------------------------------- knit
def knit_tile():
    im = np.asarray(Image.open(W + opt['tile'])).astype(np.float32) / 65535.0
    return im[::-1]                                       # row 0 = bottom, as Blender reads UVs


def sample_tile(tile, u, v):
    Hp, Wp = tile.shape
    x = (u / (NX * SW)) % 1.0 * Wp - 0.5; y = (v / (NY * SH)) % 1.0 * Hp - 0.5
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = x - x0; fy = y - y0
    x0 %= Wp; y0 %= Hp; x1 = (x0 + 1) % Wp; y1 = (y0 + 1) % Hp
    return (tile[y0, x0] * (1 - fx) * (1 - fy) + tile[y0, x1] * fx * (1 - fy) + tile[y1, x0] * (1 - fx) * fy
            + tile[y1, x1] * fx * fy)


def uv_jacobians(ch):
    V, F, uv = ch['V'], ch['F'], ch['uv']
    E1, E2 = V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]
    D1, D2 = uv[F[:, 1]] - uv[F[:, 0]], uv[F[:, 2]] - uv[F[:, 0]]
    E = np.stack([E1, E2], 2)                             # (m,3,2)
    Dm = np.stack([D1, D2], 2)                            # (m,2,2)
    G = np.einsum('mji,mjk->mik', E, E)                   # E^T E
    Gi = np.linalg.inv(G + np.eye(2) * 1e-12)
    Jf = np.einsum('mab,mbc,mdc->mad', Dm, Gi, E)         # D (E^T E)^-1 E^T : (m,2,3)
    J = np.zeros((len(V), 2, 3)); cnt = np.zeros(len(V))
    for c in range(3):
        np.add.at(J, F[:, c], Jf); np.add.at(cnt, F[:, c], 1)
    return J / cnt[:, None, None]


def knit_displace(Vm, Fm, chs, Sfields, tile, parts=False):
    """displace marching-cubes vertices along their normals by the knit, in the fabric's own coordinates (parts: return
    the normals and heights instead of the moved vertices)"""
    m = trimesh.Trimesh(Vm, Fm, process=False); Nm = m.vertex_normals
    allV = np.concatenate([c['V'] for c in chs]); allUV = np.concatenate([c['uv'] for c in chs])
    allJ = np.concatenate([c['J'] for c in chs]); allP = np.concatenate([c['panel'] for c in chs])
    allL = np.concatenate([c['lim'] for c in chs]); allS = np.concatenate([c['uvs'] - c['uv'] for c in chs])
    tree = cKDTree(allV)
    dd, ii = tree.query(Vm, workers=4)
    uv = allUV[ii] + np.einsum('mij,mj->mi', allJ[ii], Vm - allV[ii])
    # fades: seams in the flat pattern, the photo window, cut faces and the stitch neck (off the cloth surface)
    lim = allL[ii]; us = uv + allS[ii]                    # seams fade by the flat pattern's coordinates
    ds = np.minimum.reduce([lim[:, 0] - np.abs(us[:, 0]), us[:, 1] - lim[:, 1], lim[:, 2] - us[:, 1]])
    fade = np.clip((ds - 1.5) / 3.5, 0, 1)
    lx, lt, ln, lnc = frame(Vm)
    dwin = sd_rr(lx, lt, opt['rec_w'], opt['rec_h'], opt['rec_r'])
    near = (allP[ii] >= -0.5) & (lnc < 14) & (lnc > -10) & (dwin < 10)
    fade *= np.where(near, np.clip(dwin / 4.0, 0, 1) ** 1.5, 1.0)
    fade *= np.clip(1 - (dd - 0.3) / 1.0, 0, 1)           # only on the cloth surface (not on cut faces, not the neck)
    Sv = Sbase_at(Vm)
    rec, cham, tun = cutters(Vm, Sv)
    dcut = np.minimum.reduce([np.abs(rec), np.abs(tun), np.abs(plug_shape(Vm, Sv))])
    fade *= np.clip((dcut - 0.4) / 1.5, 0, 1)
    fade *= np.clip((Vm[:, 2] - opt['zcut'] - 0.3) / 2.0, 0, 1)
    if opt['underfill']:                                   # each stitch's underside filled where the surface faces down
        import solidlib as SL
        Jt = np.einsum('mij,mj->mi', allJ[ii], SL.uphill(Nm))
        hgt = SL.underfill(lambda u, v: sample_tile(tile, u, v), uv, Jt, Nm, fade * opt['amp'], limit=opt['underfill'])
    else:
        hgt = sample_tile(tile, uv[:, 0], uv[:, 1]) * fade * opt['amp']
    if parts:
        return Nm, hgt, fade, uv
    return Vm + Nm * hgt[:, None], fade, uv


SB = {}
def Sbase_at(P):
    from scipy.ndimage import map_coordinates
    g = ((P - SB['lo']) / SB['h'] - 0.5).T
    return map_coordinates(SB['S'], g, order=1, mode='nearest')


def flat_fill(S, lo, h, X, Y):
    """Allen (2026-12-13): "the bottom can be completely flat actually since we wont see that anyway and could be more
    stable?" Fill the hollows under the stand straight down to the table where nobody sees them: between the front roll's
    and the back bolster's contact strips (a closing of radius flat_r over the strips, where the cloth is at most
    flat_mid mm up), and, with flat_back, under the bolster's back curl up to flat_back mm (it moves the edge it would
    tip over backward, but shows as a plain band from behind; the front roll keeps its round look). Returns the fill as (2D signed distance, top z): the fill reaches
    1.5 mm into the cloth above it, so the smooth union leaves no seam; its faces are plain (no knit, off the cloth)."""
    zc = opt['zcut']
    z = lo[2] + (np.arange(S.shape[2]) + 0.5) * h
    k0 = int(np.searchsorted(z, zc)); nz = int(60 / h)
    occ = S[:, :, k0:k0 + nz] < 0
    anyo = occ.any(2)
    gap = np.where(anyo, occ.argmax(2) * h, 1e9)
    base = anyo & (gap == 0)
    r = int(round(opt['flat_r'] / h)); disk = np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r
    closed = ndimage.binary_closing(np.pad(base, r), structure=disk)[r:-r, r:-r]
    yb = Y[base]; ymid = np.median(yb[yb > np.median(yb)])          # the middle of the bolster's contact strip
    # kept flat_inset mm in from the ends of the contact strips: the rolls' ends keep their curl (a fill there shows as a
    # plain block from the side: stand9's renders), and the middle fill's end faces stay in the shadow under the neck
    front_x, back_x = X[base & (Y < np.median(yb))], X[base & (Y > np.median(yb))]
    xin = (X > max(front_x.min(), back_x.min()) + opt['flat_inset']) & (X < min(front_x.max(), back_x.max()) - opt['flat_inset'])
    xb = (X > back_x.min() + opt['flat_inset']) & (X < back_x.max() - opt['flat_inset'])
    fill = (closed & (gap <= opt['flat_mid']) & xin) | ((gap <= opt['flat_back']) & (Y > ymid) & xb)
    rr = int(round(opt['flat_round'] / h)); dk = np.hypot(*np.mgrid[-rr:rr + 1, -rr:rr + 1]) <= rr
    fill = ndimage.binary_opening(ndimage.binary_closing(np.pad(fill, rr), structure=dk), structure=dk)[rr:-rr, rr:-rr]
    region = base | (fill & (gap <= max(opt['flat_mid'], opt['flat_back'])))   # rounded outline, still under the cloth
    region = ndimage.binary_opening(region, structure=np.ones((3, 3)))   # no single-voxel slivers
    sd = (ndimage.distance_transform_edt(~region) - ndimage.distance_transform_edt(region)) * h
    top = zc + np.where(region, gap, 0) + 1.5
    log('flat bottom: %.0f cm2 on the table (was %.0f), bolster strip middle y %.1f' % (region.sum() * h * h / 100,
                                                                                         base.sum() * h * h / 100, ymid))
    return sd, top


def mc(S, lo, h, level=0.0):
    from skimage.measure import marching_cubes
    Vm, Fm, _, _ = marching_cubes(S, level=level, spacing=(h, h, h), allow_degenerate=False)
    Vm += lo + 0.5 * h
    pass                                                   # skimage winding is outward for negative-inside fields
    return Vm, Fm


if __name__ == '__main__':
    tag = opt['out']
    chs = chambers()
    for c in chs:
        c['J'] = uv_jacobians(c)
    lo, h, n = grid_setup(np.concatenate([c['V'] for c in chs]))
    log('grid', n, 'voxels %.0f M' % (n.prod() / 1e6))
    band = opt['k'] + 2.0
    S = sdf_chamber(chs[0], lo, h, n, band)
    for c in chs[1:]:
        S = smin(S, sdf_chamber(c, lo, h, n, band), opt['k'])
    log('union done')
    # analytic cutters, evaluated slab by slab in z
    Sbody = np.empty_like(S); Splug = np.empty_like(S)
    xs = lo[0] + (np.arange(n[0]) + 0.5) * h; ys = lo[1] + (np.arange(n[1]) + 0.5) * h
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    flat = flat_fill(S, lo, h, X, Y) if (opt['flat_mid'] > 0 or opt['flat_back'] > 0) else None
    for kz in range(n[2]):
        z = lo[2] + (kz + 0.5) * h
        P = np.stack([X.ravel(), Y.ravel(), np.full(X.size, z)], 1)
        s = S[:, :, kz].ravel()
        rec, cham, tun = cutters(P, s)
        base = opt['zcut'] - z
        sb = s if flat is None else smin(s, np.maximum(flat[0], z - flat[1]).ravel(), opt['flat_k'])
        Sbody[:, :, kz] = np.maximum.reduce([sb, -rec, -cham, -tun, np.full_like(s, base)]).reshape(X.shape)
        Splug[:, :, kz] = np.maximum.reduce([s, plug_shape(P, s), np.full_like(s, base)]).reshape(X.shape)
    log('cuts done')
    np.save(W + f'{tag}_S.npy', S)
    SB.update(S=S, lo=lo, h=h)
    tile = knit_tile()
    meta = dict(lo=lo.tolist(), h=h, n=n.tolist(), opt=opt)
    for name, F_ in (('body', Sbody), ('plug', Splug)):
        Vm, Fm = mc(F_, lo, h)
        log(name, 'marching cubes', len(Vm), 'verts', len(Fm), 'faces')
        if opt['refine']:                                  # finer where the knit goes (shape unchanged, stays closed)
            import solidlib as SL
            _, fade0, _ = knit_displace(Vm, Fm, chs, None, tile)
            Vm, Fm = SL.refine(Vm, Fm, (fade0[Fm] > 0).any(1))
            log(name, 'refined where the knit goes:', len(Fm), 'faces')
        if opt['settle']:
            import solidlib as SL
            Nm, hgt, fade, uv = knit_displace(Vm, Fm, chs, None, tile, parts=True)
            Vk, flip, nfix = SL.settle(Vm, Fm, Nm, hgt)
            log(name, 'knit: %d faces folded at slivers, smoothed; %d left' % (nfix, len(flip)))
        else:
            Vk, fade, uv = knit_displace(Vm, Fm, chs, None, tile)
        Vk[:, 2] -= opt['zcut']                            # stand on z = 0
        Vall, fall = Vk.copy(), fade
        mk = trimesh.Trimesh(Vk, Fm, process=False)
        comps = mk.split(only_watertight=False)                # drop dust-sized specks marching cubes leaves
        mk = max(comps, key=lambda c: abs(c.volume)); Vk, Fm = mk.vertices, mk.faces
        log(name, 'kept the main piece of', len(comps))
        if opt['simplify']:                                # fewer triangles, same shape (to about 0.03 mm)
            import solidlib as SL
            n0 = len(Fm); Vk, Fm = SL.simplify(Vk, Fm, opt['simplify'])
            mk = trimesh.Trimesh(Vk, Fm, process=False)
            log(name, 'simplified: %d faces (was %d)' % (len(Fm), n0))
        from scipy.spatial import cKDTree
        fade = fall[cKDTree(Vall).query(Vk)[1]]            # the knit's strength per vertex, for renders
        log(name, 'watertight', mk.is_watertight, 'winding', mk.is_winding_consistent, 'vol %.3f L' % (mk.volume / 1e6),
            'bounds', np.round(mk.bounds, 1).tolist())
        np.savez_compressed(W + f'{tag}_{name}.npz', V=Vk.astype(np.float32), F=Fm.astype(np.int32), fade=fade.astype(np.float16))
    json.dump(meta, open(W + f'{tag}_meta.json', 'w'))
    log('done')
