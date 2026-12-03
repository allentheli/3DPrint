"""Mount Hood night light (Allen, 2026-12-01: "Can we make a mount hood night light?").

The picture is ours, rendered from real elevation data (AWS Terrain Tiles, from USGS 3DEP and other public sources;
cached in photos/mount-hood/tiles, not in git): Mount Hood seen across Trillium Lake from its south end, the classic
postcard view, with the mountain mirrored in the lake. The elevation data is bare ground, so conifers are added as
small cones on the forested slopes below 1,650 m (not on the lake). Snow above about 1,750 m on slopes under ~50 degrees.

The lamp: a lantern 110 mm across and about 120 mm tall. The front 150 degrees is a lithophane of that picture (thin
where it is bright, thick where it is dark, printed standing), the back is a plain white wall, a cap on top, and a base
with a pocket for the LED Lamp Kit 001 light (Allen measured his: 59.0 mm across, 7.9 mm thick, the cable leaving the
back at the edge) facing up, and a slot under it for the cable to the back. The front and back print as one shade
that sits in a groove in the base; the cap sits on its top rim the same way.

    python -I tools/mount_hood_light.py [--out output/mount-hood-light]
"""

from __future__ import annotations

import argparse
import math
import subprocess
import sys
from pathlib import Path

import manifold3d as m3d
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, grey_dilation, label, map_coordinates

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
M = m3d.Manifold

Z, TX0, TX1, TY0, TY1 = 13, 1323, 1330, 2931, 2939          # tiles covering 45.24-45.47 N, 121.53-121.86 W
TILES = ROOT / "photos" / "mount-hood" / "tiles"
SUMMIT = (45.3735, -121.6959)
VIEW = dict(lat=45.26776, lon=-121.74139, fov=34.0, aim=1530.0)  # the south end of Trillium Lake, looking at Hood
LAMP = dict(r=55.0, height=96.0, arc=150.0, t_min=0.8, t_max=3.0, wall=2.4, base_h=16.0, cap_h=8.0,
            puck_d=59.0, puck_h=7.9,                       # Allen's LED light, measured 2026-12-03
            pocket_gap=0.4, rim=1.5, rim_gap=0.3)          # mm round the light; the shade's rims in grooves (untested)


# ---------------------------------------------------------------- elevation

def elevation() -> tuple[np.ndarray, float]:
    """Metres above sea level on the tile grid, and metres per pixel."""
    TILES.mkdir(parents=True, exist_ok=True)
    rows = []
    for y in range(TY0, TY1 + 1):
        row = []
        for x in range(TX0, TX1 + 1):
            p = TILES / f"{Z}_{x}_{y}.png"
            if not p.exists():
                subprocess.run(["curl", "-sS", "-m", "30", "-o", str(p),
                                f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png"], check=True)
            row.append(np.asarray(Image.open(p).convert("RGB")).astype(np.float64))
        rows.append(np.hstack(row))
    a = np.vstack(rows)
    elev = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    lat0 = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (TY0 + elev.shape[0] / 512) / 2 ** Z))))
    mpp = 40075016.686 * math.cos(math.radians(lat0)) / (256 * 2 ** Z)
    return elev, mpp


def ll2px(lat: float, lon: float) -> tuple[float, float]:
    n = 2 ** Z
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return (x - TX0) * 256, (y - TY0) * 256


# ---------------------------------------------------------------- the picture

def render_view(Wi: int = 1200, Hi: int = 800, v: dict = VIEW) -> np.ndarray:
    """Grey picture (0 dark .. 1 bright) of Mount Hood across Trillium Lake, by marching rays over the terrain."""
    elev, mpp = elevation()
    H, W = elev.shape
    h_at = lambda px, py: map_coordinates(elev, [py, px], order=1, mode="nearest")
    cpx, cpy = ll2px(v["lat"], v["lon"])
    yy_, xx_ = np.mgrid[0:H, 0:W]
    dist_cam = np.hypot((xx_ - cpx) * mpp, (yy_ - cpy) * mpp)
    ground = float(h_at(np.array([cpx]), np.array([cpy]))[0])
    # the lake: the flat, low water surface next to the camera
    gyy, gxx = np.gradient(elev)
    wet = (np.hypot(gxx, gyy) < 0.15) & (elev < ground + 2) & (dist_cam < 1500)
    lab, nl = label(wet)
    if nl:
        sizes = np.bincount(lab.ravel()); sizes[0] = 0
        wet = lab == sizes.argmax()
    lake = float(np.median(elev[wet])) if wet.any() else ground - 0.5
    # conifers on the forested slopes (not on the lake, not right at the camera)
    rng = np.random.default_rng(3)
    imp = np.zeros_like(elev)
    k = (rng.random(elev.shape) < 0.35) & (elev < 1650)
    imp[k] = rng.uniform(22, 42, int(k.sum()))
    cone = -np.array([[30, 18, 12, 18, 30], [18, 8, 3, 8, 18], [12, 3, 0, 3, 12], [18, 8, 3, 8, 18], [30, 18, 12, 18, 30]], float)
    trees = np.clip(grey_dilation(imp, structure=cone), 0, None)
    trees[wet] = 0
    trees[dist_cam < 45] = 0
    gy, gx = np.gradient(gaussian_filter(elev, 0.7), mpp)
    elev = elev + trees

    cam = np.array([cpx * mpp, -cpy * mpp, max(lake + 2.0, ground + 2.0)])
    ppx, ppy = ll2px(*SUMMIT)
    target = np.array([ppx * mpp, -ppy * mpp, v["aim"]])
    fov = math.radians(v["fov"])
    fwd = target - cam; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 0, 1.0]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    u = (np.arange(Wi) + 0.5) / Wi * 2 - 1
    w = 1 - (np.arange(Hi) + 0.5) / Hi * 2
    U, V = np.meshgrid(u * math.tan(fov / 2), w * math.tan(fov / 2) * Hi / Wi)
    dirs = fwd[None, None, :] + U[..., None] * right + V[..., None] * up
    dirs = (dirs / np.linalg.norm(dirs, axis=-1, keepdims=True)).reshape(-1, 3)

    def march(origin, d, max_t=32000.0):
        N = len(d)
        t = np.full(N, 3.0); hit = np.zeros(N, bool); alive = np.ones(N, bool)
        for _ in range(1400):
            idx = np.where(alive)[0]
            if len(idx) == 0:
                break
            p = origin[idx] + d[idx] * t[idx, None]
            px, py = p[:, 0] / mpp, -p[:, 1] / mpp
            inside = (px > 0) & (px < W - 1) & (py > 0) & (py < H - 1)
            dz = p[:, 2] - h_at(px, py)
            below = (dz < 0) & inside
            hit[idx[below]] = True
            alive[idx[below]] = False
            alive[idx[(~inside | (t[idx] > max_t)) & ~below]] = False
            t[idx[~below]] += np.clip(dz * 0.4, 4.0, 400.0)[~below]
        idx = np.where(hit)[0]
        lo, hi = t[idx] - np.clip(t[idx] * 0.02, 4, 400), t[idx]
        for _ in range(18):
            mid = (lo + hi) / 2
            p = origin[idx] + d[idx] * mid[:, None]
            below = p[:, 2] < h_at(p[:, 0] / mpp, -p[:, 1] / mpp)
            hi = np.where(below, mid, hi); lo = np.where(below, lo, mid)
        t[idx] = hi
        return hit, t

    sun = np.array([-0.45, -0.55, 0.70]); sun /= np.linalg.norm(sun)          # mid-afternoon, from the south-west

    def shade(p, d, t, hit):
        out = 0.80 + 0.17 * (1 - np.exp(-np.clip(d[:, 2], 0, 1) * 6))          # sky, lighter higher up
        i = np.where(hit)[0]
        q = p[i]
        px, py = q[:, 0] / mpp, -q[:, 1] / mpp
        sx = map_coordinates(gx, [py, px], order=1, mode="nearest")
        sy = -map_coordinates(gy, [py, px], order=1, mode="nearest")
        nrm = np.stack([-sx, -sy, np.ones_like(sx)], 1); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
        lam = np.clip(nrm @ sun, 0, 1)
        slope = np.degrees(np.arccos(np.clip(nrm[:, 2], -1, 1)))
        snow = np.clip((q[:, 2] - 1750) / 350, 0, 1) * np.clip((52 - slope) / 12, 0, 1)
        forest = np.clip((1650 - q[:, 2]) / 250, 0, 1)
        albedo = 0.95 * snow + (1 - snow) * (0.50 * (1 - forest) + 0.26 * forest)
        g = albedo * (0.30 + 0.78 * lam)
        haze = 1 - np.exp(-t[i] / 13000.0)
        out[i] = g * (1 - haze) + 0.88 * haze
        return out

    origin = np.broadcast_to(cam, dirs.shape).copy()
    hit, t = march(origin, dirs)
    p = origin + dirs * t[:, None]
    img = shade(p, dirs, t, hit)
    water = hit & (np.abs(p[:, 2] - lake) < 1.5) & (t < 2500)
    if water.any():
        i = np.where(water)[0]
        d2 = dirs[i].copy(); d2[:, 2] *= -1
        o2 = p[i] + np.array([0, 0, 0.6])
        h2, t2 = march(o2, d2)
        img[i] = 0.82 * shade(o2 + d2 * t2[:, None], d2, t2, h2) + 0.03
    return np.clip(img.reshape(Hi, Wi), 0, 1)


# ---------------------------------------------------------------- the lamp

def lantern(picture: np.ndarray, L: dict = LAMP, grid: float = 0.25) -> dict[str, M]:
    """Front lithophane (relief on the inside, smooth outside), back wall, base with the LED pocket, cap."""
    r, h, arc = L["r"], L["height"], math.radians(L["arc"])
    zb = L["base_h"]
    na, nz = int(r * arc / grid), int(h / grid)
    th = -arc / 2 + arc * (np.arange(na + 1) / na)               # 0 = front (-y)
    zz = zb + h * (np.arange(nz + 1) / nz)
    # picture: columns left->right as seen from outside the front; rows top->bottom
    Hi, Wi = picture.shape
    cols = (th + arc / 2) / arc * (Wi - 1)
    rows = (1 - (zz - zb) / h) * (Hi - 1)
    C, R = np.meshgrid(cols, rows, indexing="ij")
    g = map_coordinates(gaussian_filter(picture, 0.6), [R, C], order=1)
    t = thickness(g, L)
    border = 3.0                                                   # a solid rim round the picture
    edge = np.minimum.reduce([np.broadcast_to((th + arc / 2)[:, None] * r, t.shape),
                              np.broadcast_to((arc / 2 - th)[:, None] * r, t.shape),
                              np.broadcast_to((zz - zb)[None, :], t.shape), np.broadcast_to((zb + h - zz)[None, :], t.shape)])
    t = np.where(edge < border, L["t_max"], t)
    ang = th - math.pi / 2                                         # theta 0 faces -y
    Zg = np.broadcast_to(zz[None, :], t.shape)
    outer = np.stack([r * np.cos(ang)[:, None] * np.ones_like(t), r * np.sin(ang)[:, None] * np.ones_like(t), Zg], -1)
    inner = np.stack([(r - t) * np.cos(ang)[:, None], (r - t) * np.sin(ang)[:, None], Zg], -1)
    litho = _slab(outer, inner)

    back = M.cylinder(h, r, r, 180).translate([0, 0, zb]) - M.cylinder(h + 2, r - L["wall"], r - L["wall"], 180).translate([0, 0, zb - 1])
    keep_back = _sector(r + 5, zb - 1, zb + h + 1, start=arc / 2 + 0.002, span=2 * math.pi - arc - 0.004)
    back = back ^ keep_back
    # One shade: the picture and the back wall, with a full rim below and above that sits in a groove (1.5 mm).
    tm, rim, gap = L["t_max"], L["rim"], L["rim_gap"]
    ring = lambda z0, z1: (M.cylinder(z1 - z0, r, r, 180) - M.cylinder(z1 - z0 + 2, r - tm, r - tm, 180).translate([0, 0, -1])).translate([0, 0, z0])
    shade = M.batch_boolean([litho, back, ring(zb - rim, zb + 0.5), ring(zb + h - 0.5, zb + h + rim)], m3d.OpType.Add)
    def groove(z0: float, z1: float, roof: bool = False) -> M:
        """A ring groove for a shade rim; with `roof`, its top comes to a 45-degree point (the cap prints groove-down)."""
        a, b = r - tm - gap, r + gap
        pts = [(a, z0), (b, z0), (b, z1)] + ([((a + b) / 2, z1 + (b - a) / 2)] if roof else []) + [(a, z1)]
        return M.revolve(m3d.CrossSection([pts]), 180)
    # Base: the light in a pocket on top, glowing side up; its cable drops into a slot and runs out the back (+y).
    pd, pdepth = L["puck_d"] + 2 * L["pocket_gap"], L["puck_h"] + 0.6
    base = M.cylinder(zb, r + 2.0, r + 2.0, 180) - M.cylinder(pdepth + 1, pd / 2, pd / 2, 160).translate([0, 0, zb - pdepth])
    zs = zb - pdepth + 0.01                                         # the slot reaches the pocket floor; 45-degree roof
    ls = r + 6 - (pd / 2 - 6)
    slot = m3d.CrossSection([[(-3, -1), (3, -1), (3, zs), (0, zs + 3), (-3, zs)]]).extrude(ls).rotate([90, 0, 0])
    base = base - slot.translate([0, pd / 2 - 6 + ls, 0])
    base = base - groove(zb - rim - 0.2, zb + 1)
    cap = M.cylinder(L["cap_h"] * 0.5, r + 2.0, r + 2.0, 180).translate([0, 0, zb + h]) + \
        M.cylinder(L["cap_h"] * 0.5, r + 2.0, r * 0.75, 180).translate([0, 0, zb + h + L["cap_h"] * 0.5])
    cap = cap - groove(zb + h - 1, zb + h + rim + 0.2, roof=True)
    glow = np.exp(-1.1 * (t - L["t_min"]))
    return {"shade": shade, "base": base, "cap": cap}, (outer, glow)


def _sector(rad, z0, z1, start, span, n=90):
    pts = [(0.0, 0.0)] + [(rad * math.cos(start + span * i / n - math.pi / 2), rad * math.sin(start + span * i / n - math.pi / 2)) for i in range(n + 1)]
    return m3d.CrossSection([pts], m3d.FillRule.NonZero).extrude(z1 - z0).translate([0, 0, z0])


def _slab(outer: np.ndarray, inner: np.ndarray) -> M:
    """A closed solid between two (na x nz) point grids (outer and inner surfaces)."""
    na, nz, _ = outer.shape
    v = np.vstack([outer.reshape(-1, 3), inner.reshape(-1, 3)])
    off = na * nz
    idx = lambda i, j: i * nz + j
    tris = []
    I, J = np.meshgrid(np.arange(na - 1), np.arange(nz - 1), indexing="ij")
    a, b, c, d = idx(I, J), idx(I + 1, J), idx(I + 1, J + 1), idx(I, J + 1)
    tris += [np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)]               # outer
    tris += [np.stack([a + off, c + off, b + off], -1).reshape(-1, 3), np.stack([a + off, d + off, c + off], -1).reshape(-1, 3)]
    def strip(e0, e1):                                     # the four edges: outer -> inner
        e0, e1 = np.asarray(e0), np.asarray(e1)
        return [np.stack([e0, e1, e1 + off], -1), np.stack([e0, e1 + off, e0 + off], -1)]
    i = np.arange(na - 1); j = np.arange(nz - 1)
    tris += strip(idx(i + 1, 0), idx(i, 0))                # bottom
    tris += strip(idx(i, nz - 1), idx(i + 1, nz - 1))      # top
    tris += strip(idx(0, j), idx(0, j + 1))                # one end
    tris += strip(idx(na - 1, j + 1), idx(na - 1, j))      # the other
    f = np.vstack([np.asarray(x).reshape(-1, 3) for x in tris]).astype(np.uint32)
    s = M(m3d.Mesh(vert_properties=v.astype(np.float32), tri_verts=f))
    if s.status() != m3d.Error.NoError or s.volume() < 0:
        f = f[:, [0, 2, 1]]
        s = M(m3d.Mesh(vert_properties=v.astype(np.float32), tri_verts=f))
    assert s.status() == m3d.Error.NoError, s.status()
    return s


def thickness(g: np.ndarray, L: dict = LAMP) -> np.ndarray:
    """Plastic thickness for a grey level: thin where bright. The dark forest is lifted a little (g ** 0.75) so it
    still glows faintly instead of going black."""
    return L["t_min"] + (1 - np.clip(g, 0, 1) ** 0.75) * (L["t_max"] - L["t_min"])


def lit_preview(picture: np.ndarray, L: dict = LAMP) -> np.ndarray:
    """How the lithophane looks with the light on (warm light through plastic of the thickness we print)."""
    t = thickness(gaussian_filter(picture, 0.8), L)
    trans = np.exp(-1.1 * (t - L["t_min"]))
    warm = np.array([255, 196, 128]) / 255.0
    rgb = (trans[..., None] * warm) ** 0.9
    return (np.clip(rgb, 0, 1) * 255).astype(np.uint8)


def main() -> None:
    ap = argparse.ArgumentParser(description="Mount Hood night light")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "mount-hood-light")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    pic = render_view()
    Image.fromarray((pic * 255).astype(np.uint8)).save(args.out / "view.png")
    Image.fromarray(lit_preview(pic)).save(args.out / "lit-preview.png")
    parts, (outer, glow) = lantern(pic)
    for k, v in parts.items():
        assert v.status() == m3d.Error.NoError and not v.is_empty(), k
    import turkey_scepter as TS
    TS.COLORS.update({"shade": ("#F4F1EA", False), "base": ("#DCD6CA", False), "cap": ("#DCD6CA", False),
                      "light": ("#8F969C", True)})
    TS.to_glb({k: (v.rotate([-90, 0, 0]), k) for k, v in parts.items()}, args.out / "mockup.glb")
    # the same lantern with the light on: the picture glowing on the front
    import trimesh
    sc = trimesh.load(args.out / "mockup.glb")
    na, nz, _ = outer.shape
    v = outer.reshape(-1, 3) * np.array([1.003, 1.003, 1.0])
    I, J = np.meshgrid(np.arange(na - 1), np.arange(nz - 1), indexing="ij")
    a, b_, c, d = I * nz + J, (I + 1) * nz + J, (I + 1) * nz + J + 1, I * nz + J + 1
    f = np.vstack([np.stack([a, b_, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
    warm = np.array([255, 196, 128]) / 255.0
    col = (np.clip(glow.reshape(-1, 1) * warm, 0, 1) ** 0.9) ** 2.2
    m = trimesh.Trimesh(v, f, process=False)
    m.apply_transform(trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0]))
    m.visual.vertex_colors = np.hstack([(col * 255).astype(np.uint8), np.full((len(col), 1), 255, np.uint8)])
    sc.add_geometry(m, node_name="vc__glow", geom_name="vc__glow")
    sc.export(str(args.out / "mockup-lit.glb"))
    # How it goes together: cap and shade lifted, the light above its pocket with the cable heading for the slot.
    L = LAMP
    zl = L["base_h"] + 12.0
    puck = M.cylinder(L["puck_h"], L["puck_d"] / 2, L["puck_d"] / 2, 120).translate([0, 0, zl])
    cable = M.cylinder(L["r"] + 10, 1.5, 1.5, 24).rotate([-90, 0, 0]).translate([0, L["puck_d"] / 2 - 3, zl + 1.5])
    TS.to_glb({"cap": (parts["cap"].translate([0, 0, 95]).rotate([-90, 0, 0]), "cap"),
               "shade": (parts["shade"].translate([0, 0, 55]).rotate([-90, 0, 0]), "shade"),
               "base": (parts["base"].rotate([-90, 0, 0]), "base"), "light": ((puck + cable).rotate([-90, 0, 0]), "light")},
              args.out / "how-it-goes-together.glb")
    b = M.batch_boolean(list(parts.values()), m3d.OpType.Add).bounding_box()
    print(f"lamp {b[3] - b[0]:.0f} x {b[4] - b[1]:.0f} x {b[5] - b[2]:.0f} mm")
    write_print_files(parts, args.out)
    print("wrote", args.out)


WHITE = (240, 238, 232)
# Per-object settings stored in the 3MF (checked in Bambu Studio by hand: the notes say how).
SHADE_SETTINGS = {"sparse_infill_density": "100%", "wall_generator": "arachne", "seam_position": "back"}


def write_print_files(parts: dict[str, M], out: Path, bed: float = 256.0) -> None:
    """Two plates: the shade standing (a lithophane: 0.12 mm, 100% infill), and the base and cap side by side."""
    import trimesh
    import turkey_scepter as TS
    from astoria_column import object_settings
    from charm_maker.bambu3mf import write_bambu_3mf

    def place(m: M, x: float) -> M:
        b = m.bounding_box()
        return m.translate([x - (b[0] + b[3]) / 2, bed / 2 - (b[1] + b[4]) / 2, -b[2]])

    shade = place(parts["shade"], bed / 2)
    w = parts["base"].bounding_box()[3] - parts["base"].bounding_box()[0]
    base, cap = place(parts["base"], bed / 2 - w / 2 - 5), place(parts["cap"], bed / 2 + w / 2 + 5)
    write_bambu_3mf([("mount-hood-shade", [("shade", shade, 1, WHITE)])], out / "mount-hood-1-shade.3mf",
                    plate_name="mount-hood-shade")
    object_settings(out / "mount-hood-1-shade.3mf", "mount-hood-shade", SHADE_SETTINGS)
    write_bambu_3mf([("mount-hood-base", [("base", base, 1, WHITE)]), ("mount-hood-cap", [("cap", cap, 1, WHITE)])],
                    out / "mount-hood-2-base-cap.3mf", plate_name="mount-hood-base-cap")
    report = {}
    for label, pieces, layer, infill in (("shade", {"shade": shade}, 0.12, 1.0),
                                         ("base and cap", {"base": base, "cap": cap}, 0.20, 0.15)):
        whole = M.batch_boolean(list(pieces.values()), m3d.OpType.Add)
        odd = 0
        for v in pieces.values():
            m = v.to_mesh()
            t = trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), process=False)
            _, c = np.unique(np.sort(t.edges, axis=1), axis=0, return_counts=True)
            odd += int((c != 2).sum())
        over = TS.unsupported(whole, step=0.2)
        g, h = TS.estimate(whole, layer=layer, infill=infill)
        wb = whole.bounding_box()
        assert wb[0] > 2 and wb[3] < bed - 2 and wb[1] > 2 and wb[4] < bed - 2, label
        solids = sum(q.volume() > 0 for q in whole.decompose())
        report[label] = dict(size=(wb[3] - wb[0], wb[4] - wb[1], wb[5] - wb[2]), grams=g, hours=h)
        print(f"{label}: {wb[3] - wb[0]:.1f} x {wb[4] - wb[1]:.1f} x {wb[5] - wb[2]:.1f} mm, {solids} solid(s), odd edges {odd}, "
              f"spots over air {len(over)} {over[:4]}; about {g:.0f} g, {h:.1f} h at {layer} mm (my guess)")
    fmt = lambda h: f"{int(h)} h {round((h - int(h)) * 60):02d} min" if h >= 1 else f"{round(h * 60)} min"
    sh, bc = report["shade"], report["base and cap"]
    (out / "PRINT_NOTES.md").write_text(f"""# Mount Hood night light: print notes

Two plates, all in **white PLA** (the shade must be white or natural: colored plastic hides the picture). Times and
grams are my rough guesses; Bambu Studio's estimate after slicing is the real one.

Open each file in Bambu Studio: **File > Import > Import 3MF/STL/STEP/SVG/OBJ/AMF...**, pick the file, choose
**Load geometry only** if asked.

## Plate 1: `mount-hood-1-shade.3mf` (the picture and the back, one piece)

- {sh['size'][0]:.0f} x {sh['size'][1]:.0f} mm, {sh['size'][2]:.0f} mm tall, standing. No supports, no brim needed.
- Layer height **0.12 mm** (the 0.12mm Fine profile).
- A lithophane must be solid: the file sets **Sparse infill density 100%**, **Wall generator Arachne** and **Seam
  position Back** on this object. Check: click the object in the Objects list on the left; the changed settings show
  under it. If they are not there, set them by hand (Process > Strength > Sparse infill density 100%, Process >
  Strength > Walls > Wall generator Arachne, Process > Quality > Seam position Back).
- About {sh['grams']:.0f} g, {fmt(sh['hours'])}.

## Plate 2: `mount-hood-2-base-cap.3mf` (base and cap)

- Side by side, each {bc['size'][1]:.0f} mm across. Layer height **0.20 mm**, no supports.
- About {bc['grams']:.0f} g, {fmt(bc['hours'])} together.

## Putting it together

1. Lay the light in the round pocket on the base, **glowing side up**, turned so its cable drops into the slot at
   the back. Run the cable out under the base.
2. Set the shade's bottom rim into the groove on the base, the picture facing front (the slot is at the back).
3. Set the cap on top, its groove over the shade's top rim.
4. Plug in. The lithophane only shows the picture with the light on; with it off it looks plain white.

Not tested yet: how snug the light's pocket is (0.4 mm round a 59.0 mm light) and the two grooves (0.3 mm each side).
""")


if __name__ == "__main__":
    main()
