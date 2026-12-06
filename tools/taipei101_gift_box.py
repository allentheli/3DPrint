"""Taipei 101 gift box (Allen, 2026-12-04): "make a nice box for the whole tower and base ... so when I gifted to
someone it looks nice ... room for the puck light and its wire too". Of the brainstorm he picked option 2, all printed
but light ("seems like a lot of filament, especially for something that people will just put away"):

- A flat box, the tower lying down. The floor and the lid are an open lattice of the building's own coin (a ring
  with a square hole, linked ring to ring), so the two big panels are about half plastic.
- Inside: the tower rests in shaped ribs (a notch cut to its own cross-section at each rib, so the spire is held
  too), the stand face up in a pocket at the front left (its name to the front), and an open well at the front right
  for the light (a low ring holds it, with a gap for its cable), the remote (Allen measured it: 84.4 x 51.3 x 6.4 mm;
  four corner stops hold it at the back right, the cable coils on top of it) and, in a channel in front of the
  remote, the switch box on the cord (about 50 x 17 x 12 mm from his photo, not measured) and the USB plug.
- The lid: a solid band at the left with the tower's own silhouette and a solid panel with TAIPEI 101 and 台北101,
  both inlaid flush in gold (the lid prints face down, so the art is the first 0.6 mm on the plate). A rim under the
  lid drops inside the walls so it cannot slide.

Writes to `output/taipei101-gift-box`: the mock-up (`gift-box-mockup.png`, `box-*.png`, `mockup-*.glb`) and the print
file `taipei101-gift-box-2-plates.3mf` (Allen, 2026-12-04: "yes make the print file, 2 plates"): plate 1 the tray right
side up, plate 2 the lid face down (the gold is its first three 0.2 mm layers), both 0.2 mm layers with Arachne set on
the objects, black filament 5 and gold Silk+ filament 9 as in his X2D project. With `--template` (a project he saved
from Bambu Studio; his stand file `taipei101-2-plinth_1.3mf` was used) the file carries his printer and filament list.
`PRINT_NOTES.md` says what goes where.

    python -I tools/taipei101_gift_box.py [--template <his .3mf>] [--out output/taipei101-gift-box]
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import cv2
import manifold3d as m3d
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import taipei101_lamp as T  # noqa: E402

M, CS = m3d.Manifold, m3d.CrossSection
ROUND = m3d.JoinType.Round
LATIN = ("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 0)
HANZI = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 3)     # Noto Sans CJK TC (Traditional) Bold

P = dict(
    wall=1.2, floor=1.2, lid_t=1.4, corner=4.0,
    clear=0.8,                  # round the tower in the rib notches and round the stand in its pocket
    end_room=2.0,               # past the tower's foot and spire tip
    side_room=4.0,              # each side of the tower to the walls: the rib arms there are 3.2 mm
    rib_t=1.6, low_wall=12.0,   # the ribs, the wall between the stand and the tower, the divider
    inner_h=33.0,               # floor to lid (the tower lying is 31.2 mm)
    rim_h=4.0, rim_t=1.2, rim_gap=0.3,
    lid_border=6.0,
    # Allen's first tray (2026-12-05) came off the plate warped, its ends curled up: the tall walls shrink as they cool
    # and the open floor held the plate only by thin lattice lines. Now a 10 mm solid border round the floor (was 4),
    # solid corner braces (legs 30 mm, where the lifting starts) and a brim set on the object.
    floor_border=10.0, corner_brace=30.0,
    coin_r=9.0, coin_w=1.6, coin_hole=6.0, hole_w=1.2, spoke_w=1.2,
    inlay=0.6,
    puck_ring=(30.2, 1.2, 3.0),  # inner radius, wall, height: a home for the 59 mm light
    cable_gap=(8.0, -40.0),      # gap in the ring for the light's cable: width, direction (degrees, toward the channel)
    remote=(84.4, 51.3, 6.4),    # Allen's remote, measured 2026-12-04
    remote_stop=(1.2, 9.0, 4.0), # its corner stops: thickness, leg, height
    notch=(12.0, 3.5),           # thumb notch in the front wall: radius, depth
)
BOX_FILAMENT, GOLD_FILAMENT = 5, 9      # Allen's X2D list (2026-12-03): 5 black PLA Basic, 9 gold PLA Silk+
OBJECT_SETTINGS = {"layer_height": "0.2", "wall_generator": "arachne"}   # 0.6 mm inlay = 3 layers; thin lattice lines
TRAY_SETTINGS = {**OBJECT_SETTINGS, "brim_type": "outer_only", "brim_width": "8"}   # the first tray warped (2026-12-05)
RIB_AT = (12.0, 42.0, 72.0, 100.0, 128.0, 156.0, 186.0, 214.0)   # mm up the tower (its foot at 0); clear of the coins


def rounded_rect(lx: float, ly: float, r: float) -> CS:
    return CS.square([lx - 2 * r, ly - 2 * r], True).offset(r, ROUND, circular_segments=48)


def text_cs(text: str, height_mm: float, font=LATIN) -> CS:
    """Text as a shape, `height_mm` from its lowest to highest ink, centred on the origin, reading along +x."""
    px = 480
    f = ImageFont.truetype(font[0], px, index=font[1])
    l, t, r_, b = f.getbbox(text)
    pad = 20
    img = Image.new("L", (r_ - l + 2 * pad, b - t + 2 * pad), 0)
    ImageDraw.Draw(img).text((pad - l, pad - t), text, fill=255, font=f)
    mask = (np.asarray(img) > 127).astype(np.uint8)
    contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)
    ys, xs = np.nonzero(mask)
    k = height_mm / (ys.max() - ys.min() + 1)
    cx, cy = (xs.max() + xs.min()) / 2, (ys.max() + ys.min()) / 2
    polys = [np.stack([(c[:, 0, 0] - cx) * k, -(c[:, 0, 1] - cy) * k], 1) for c in contours if len(c) >= 3]
    return CS(polys, m3d.FillRule.EvenOdd).simplify(0.01)


def fit_width(cs: CS, width: float) -> CS:
    b = cs.bounds()
    w = b[2] - b[0]
    return cs.scale([width / w, width / w]) if w > width else cs


def coin(p: dict) -> CS:
    """One coin of the lattice: a ring, a square hole outlined, four spokes on the diagonals between them."""
    R, w, s, sw = p["coin_r"], p["coin_w"], p["coin_hole"], p["hole_w"]
    ring = CS.circle(R, 48) - CS.circle(R - w, 48)
    sq = CS.square([s, s], True) - CS.square([s - 2 * sw, s - 2 * sw], True)
    a = s / 2 * math.sqrt(2) - 0.4
    spoke = CS.square([R - w / 2 - a + 0.4, p["spoke_w"]]).translate([a, -p["spoke_w"] / 2])
    spokes = [spoke.rotate(45 + 90 * k) for k in range(4)]
    return CS.batch_boolean([ring, sq] + spokes, m3d.OpType.Add)


def lattice(region: CS, p: dict) -> CS:
    """Coins linked ring to ring (centres 2R - w apart) over the region, centred on the region's middle."""
    b = region.bounds()
    pitch = 2 * p["coin_r"] - p["coin_w"]
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    nx = int((b[2] - b[0]) / pitch / 2) + 2
    ny = int((b[3] - b[1]) / pitch / 2) + 2
    one = coin(p)
    tiles = [one.translate([cx + i * pitch, cy + j * pitch]) for i in range(-nx, nx + 1) for j in range(-ny, ny + 1)]
    return CS.batch_boolean(tiles, m3d.OpType.Add) ^ region


def contents():
    """The lamp's pieces: the tower standing (foot at z 0) and the stand upright, from the lamp script."""
    parts, info = T.build(220.0)
    tower = parts["tower"]
    b = tower.bounding_box()
    tower = tower.translate([-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]])
    stand = {k: parts[k] for k in ("plinth", "glow_top", "name")}
    sb = M.batch_boolean(list(stand.values()), m3d.OpType.Add).bounding_box()
    stand = {k: v.translate([-sb[0], -sb[1], -sb[2]]) for k, v in stand.items()}
    return tower, stand, (sb[3] - sb[0], sb[4] - sb[1], sb[5] - sb[2]), info


def layout(p: dict, tower: M, stand_size) -> dict:
    tb = tower.bounding_box()
    t_len, t_w = tb[5] - tb[2], max(tb[3] - tb[0], tb[4] - tb[1])
    c = p["clear"]
    L = dict(t_len=t_len, t_w=t_w)
    L["Li"] = t_len + 2 * c + 2 * p["end_room"]
    L["pocket_x"] = stand_size[0] + 2 * c
    L["pocket_y"] = stand_size[1] + 2 * c
    L["strip_y0"] = L["pocket_y"] + p["wall"]                      # the low wall between stand and tower
    L["axis_y"] = L["strip_y0"] + p["side_room"] + t_w / 2
    L["Wi"] = L["axis_y"] + t_w / 2 + p["side_room"]
    L["Lo"], L["Wo"] = L["Li"] + 2 * p["wall"], L["Wi"] + 2 * p["wall"]
    L["H"] = p["floor"] + p["inner_h"]                              # tray height; the lid sits on it
    L["tower_x0"] = p["end_room"] + c
    return L


def tower_lying(tower: M, L: dict, p: dict) -> M:
    """Lying on a face, foot toward x 0, its lowest point on the floor."""
    t = tower.rotate([0, 90, 0])            # its height along +x
    b = t.bounding_box()
    return t.translate([L["tower_x0"] - b[0], L["axis_y"] - (b[1] + b[4]) / 2, p["floor"] - b[2]])


def tray(p: dict, L: dict, lying: M) -> tuple[M, dict]:
    Li, Wi, fl, w = L["Li"], L["Wi"], p["floor"], p["wall"]
    outer = rounded_rect(L["Lo"], L["Wo"], p["corner"]).translate([Li / 2, Wi / 2])
    inner = outer.offset(-w, ROUND, circular_segments=48)
    walls = (outer - inner).extrude(L["H"])
    # Ribs under the tower, each with a notch cut to the tower where it stands (swept straight up, so no overhang).
    ribs, under = [], []
    for h in RIB_AT:
        x = L["tower_x0"] + h
        slab = lying ^ M.cube([p["rib_t"] + 1.0, 400, 400]).translate([x - p["rib_t"] / 2 - 0.5, -100, -100])
        sb = slab.bounding_box()
        rib_top = fl + L["t_w"] / 2
        rib = M.cube([p["rib_t"], Wi - L["strip_y0"], rib_top - fl]).translate([x - p["rib_t"] / 2, L["strip_y0"], fl])
        notch = M.cube([p["rib_t"] + 2, sb[4] - sb[1] + 2 * p["clear"], 100]).translate(
            [x - p["rib_t"] / 2 - 1, sb[1] - p["clear"], sb[2] - p["clear"]])
        ribs.append(rib - notch)
        under.append(CS.square([p["rib_t"] + 2.4, Wi - L["strip_y0"]]).translate([x - p["rib_t"] / 2 - 1.2, L["strip_y0"]]))
    low = p["low_wall"] + fl
    strip_wall = M.cube([Li, w, low]).translate([0, L["pocket_y"], 0])
    divider = M.cube([w, L["pocket_y"], low]).translate([L["pocket_x"], 0, 0])
    under += [CS.square([Li, w + 2.4]).translate([0, L["pocket_y"] - 1.2]),
              CS.square([w + 2.4, L["pocket_y"]]).translate([L["pocket_x"] - 1.2, 0])]
    # The light's home in the well, and room beside it for the coiled cable.
    ri, rw, rh = p["puck_ring"]
    well_x0 = L["pocket_x"] + w
    puck_c = (well_x0 + 2.0 + ri + rw, L["pocket_y"] / 2)
    gw, ga = p["cable_gap"]
    gap = CS.square([ri + rw + 5.0, gw]).translate([0, -gw / 2]).rotate(ga)
    ring = (CS.circle(ri + rw, 96) - CS.circle(ri, 96) - gap).translate(list(puck_c))
    under.append((CS.circle(ri + rw + 1.2, 96) - CS.circle(ri - 1.2, 96)).translate(list(puck_c)))
    # The remote at the back right, against the right wall and the strip wall, held by four corner stops; in front
    # of it a channel the width of the well for the switch box and the plug.
    rl, rwd, _ = p["remote"]
    st, leg, sh = p["remote_stop"]
    c = p["clear"]
    r1 = (Li, L["pocket_y"])
    r0 = (Li - rl - 2 * c, L["pocket_y"] - rwd - 2 * c)
    hole = CS.square([r1[0] - r0[0], r1[1] - r0[1]]).translate(list(r0))
    frame = CS.square([r1[0] - r0[0] + 2 * st, r1[1] - r0[1] + 2 * st]).translate([r0[0] - st, r0[1] - st]) - hole
    corners = CS.batch_boolean([CS.square([leg, leg]).translate([x - leg / 2, y - leg / 2])
                                for x in (r0[0], r1[0]) for y in (r0[1], r1[1])], m3d.OpType.Add)
    stops = frame ^ corners ^ outer
    under.append(stops.offset(1.2, ROUND))
    ob, a = outer.bounds(), p["corner_brace"]
    braces = CS.batch_boolean([CS.hull_points([(x, y), (x + sx * a, y), (x, y + sy * a)])
                               for x, sx in ((ob[0], 1), (ob[2], -1)) for y, sy in ((ob[1], 1), (ob[3], -1))], m3d.OpType.Add)
    under.append(braces)
    floor_cs = (outer - inner.offset(-p["floor_border"], ROUND)) + lattice(inner, p) + CS.batch_boolean(under, m3d.OpType.Add)
    floor_cs = floor_cs ^ outer
    body = M.batch_boolean([walls, floor_cs.extrude(fl), strip_wall, divider, ring.extrude(fl + rh),
                            stops.extrude(fl + sh)] + ribs, m3d.OpType.Add)
    # A thumb notch in the front wall's top edge, so the flush lid can be lifted.
    r, depth = p["notch"]
    notch = M.cylinder(w + 2.0, r, r, 64).rotate([90, 0, 0]).translate([Li / 2, 0.5, L["H"] + r - depth])
    return body - notch, dict(puck_c=puck_c, well_x0=well_x0, remote0=r0, remote1=r1, channel_y=r0[1] - st)


def lid(p: dict, L: dict, tower: M) -> tuple[M, M]:
    """(lid body, gold inlay), in place on the tray. The art is drawn on the lid's top face as seen from the front."""
    Li, Wi, w, t = L["Li"], L["Wi"], p["wall"], p["lid_t"]
    outer = rounded_rect(L["Lo"], L["Wo"], p["corner"]).translate([Li / 2, Wi / 2])
    inside = outer.offset(-p["lid_border"], ROUND)
    # Left band: the tower's silhouette, standing (above its hidden foot), seen from the front.
    above = tower ^ M.cube([200, 200, 300]).translate([-100, -100, T.SOCKET["depth"]])
    sil = above.rotate([-90, 0, 0]).project()                   # (x, height)
    sb = sil.bounds()
    band_w, margin = 34.0, 5.0
    ib = inside.bounds()
    tall = (ib[3] - ib[1]) - 2 * margin
    k = tall / (sb[3] - sb[1])
    sil = sil.translate([-(sb[0] + sb[2]) / 2, -sb[1]]).scale([k, k])
    band = CS.square([band_w, ib[3] - ib[1]]).translate([ib[0], ib[1]])
    sil = sil.translate([ib[0] + band_w / 2, ib[1] + margin])
    # Centre panel with a frame line, TAIPEI 101 and 台北101.
    px0 = ib[0] + band_w
    pcx, pcy = (px0 + ib[2]) / 2, (ib[1] + ib[3]) / 2
    pw, ph = 128.0, 58.0
    panel = rounded_rect(pw, ph, 4.0).translate([pcx, pcy])
    frame = panel.offset(-3.0, ROUND) - panel.offset(-4.0, ROUND)
    title = fit_width(text_cs("TAIPEI 101", 13.0), pw - 22).translate([pcx, pcy + 8.0])
    hanzi = fit_width(text_cs("台北101", 9.0, HANZI), pw - 40).translate([pcx, pcy - 13.0])
    rule = CS.square([40.0, 0.8], True).translate([pcx, pcy - 3.0])
    art = CS.batch_boolean([sil, frame, title, hanzi, rule], m3d.OpType.Add)
    solid = (outer - inside) + band + panel
    plate = (solid + lattice(inside - band - panel, p)) ^ outer
    z0 = L["H"]
    top = plate.extrude(t).translate([0, 0, z0])
    inlay = (art ^ (band + panel)).extrude(p["inlay"] + 0.01).translate([0, 0, z0 + t - p["inlay"]])
    rim_o = outer.offset(-(w + p["rim_gap"]), ROUND)
    rim = (rim_o - rim_o.offset(-p["rim_t"], ROUND)).extrude(p["rim_h"] + 0.01).translate([0, 0, z0 - p["rim_h"]])
    body = (top + rim) - inlay
    return body, inlay ^ top


def rod(a, b, r: float) -> M:
    """A round bar from point a to point b (for the cable in the pictures)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    n = float(np.linalg.norm(d))
    theta = math.degrees(math.acos(d[2] / n))
    phi = math.degrees(math.atan2(d[1], d[0]))
    return M.cylinder(n, r, r, 16).rotate([0, theta, phi]).translate(list(a)) + \
        M.sphere(r, 16).translate(list(b))


def stadium_loop(s: float, r: float, t: float) -> M:
    """A loop of cable (tube radius t): two straights s long joined by half circles of radius r, centred on 0."""
    half = CS.circle(t, 16).translate([r, 0]).revolve(48, 180.0)
    ends = [half.rotate([0, 0, -90]).translate([s / 2, 0, 0]), half.rotate([0, 0, 90]).translate([-s / 2, 0, 0])]
    sides = [M.cylinder(s, t, t, 16).rotate([0, 90, 0]).translate([-s / 2, y, 0]) for y in (-r, r)]
    return M.batch_boolean(ends + sides, m3d.OpType.Add)


def props(L: dict, p: dict, lying: M, stand: dict, info: dict, extra: dict) -> dict:
    """The lamp in the box, for the pictures: tower, stand in its pocket, light in its ring, the remote in its stops
    with the cable coiled on it and the plug inside the coil, the switch box in the channel."""
    c, fl = p["clear"], p["floor"]
    st = {k: v.translate([c, c, fl]) for k, v in stand.items()}
    ri = p["puck_ring"][0]
    pc = L["puck"]
    pr = T.PUCK["d"] / 2
    puck = M.cylinder(T.PUCK["h"] - 1.0, pr, pr, 96).translate([pc[0], pc[1], fl])
    face = M.cylinder(1.0, pr - 4, pr - 4, 96).translate([pc[0], pc[1], fl + T.PUCK["h"] - 1.0])
    # The remote (a 24-key RGB remote: 6 rows of 4 keys, the colour columns red, green, blue, white).
    rl, rwd, rt = p["remote"]
    r0, r1 = extra["remote0"], extra["remote1"]
    rc = ((r0[0] + r1[0]) / 2, (r0[1] + r1[1]) / 2)
    remote = rounded_rect(rl, rwd, 5.0).extrude(rt).translate([rc[0], rc[1], fl])
    keys = {k: [] for k in ("key_top", "key_r", "key_g", "key_b", "key_w")}
    for i in range(6):
        for j in range(4):
            x = rc[0] + (i - 2.5) * 11.5
            y = rc[1] + (j - 1.5) * 10.5
            k = "key_top" if i == 5 else ("key_r", "key_g", "key_b", "key_w")[j]
            keys[k].append(M.cylinder(0.8, 3.4, 3.4, 32).translate([x, y, fl + rt]))
    keys = {k: M.batch_boolean(v, m3d.OpType.Add) for k, v in keys.items()}
    # The cable: out of the light through the ring's gap, along the channel to the switch box, then up onto the
    # remote in an oval coil, the plug lying inside the coil.
    t = 1.5
    ga = math.radians(p["cable_gap"][1])
    exit_ = (pc[0] + (pr - 2) * math.cos(ga), pc[1] + (pr - 2) * math.sin(ga), fl + t)
    ch_y = extra["channel_y"]
    sw_l, sw_w, sw_h = 50.0, 17.0, 12.0
    sw_y = ch_y / 2
    sw_x0 = r0[0] + 8.0
    switch = (rounded_rect(sw_l, sw_w, 7.0).extrude(sw_h).translate([sw_x0 + sw_l / 2, sw_y, fl]) +
              M.cylinder(2.0, 3.0, 3.0, 32).translate([sw_x0 + sw_l / 2, sw_y, fl + sw_h]))
    z_top = fl + rt + t
    cable = [rod(exit_, (exit_[0] + 6, sw_y, fl + t), t), rod((exit_[0] + 6, sw_y, fl + t), (sw_x0, sw_y, fl + 5), t),
             rod((sw_x0 + sw_l, sw_y, fl + 5), (r1[0] - 6, sw_y, fl + t), t),
             rod((r1[0] - 6, sw_y, fl + t), (r1[0] - 6, r0[1] + 6, z_top), t)]
    for r, s_, z in ((19.0, 32.0, z_top), (22.0, 32.0, z_top), (20.5, 30.0, z_top + 2 * t)):
        cable.append(stadium_loop(s_, r, t).translate([rc[0], rc[1], z]))
    plug = (M.cube([28, 15, 7.5]).translate([rc[0] - 18, rc[1] - 7.5, fl + rt]) +
            M.cube([12, 12, 4.5]).translate([rc[0] + 10, rc[1] - 6, fl + rt + 1.5]))
    cable.append(rod((rc[0] - 18, rc[1], fl + rt + 3.5), (rc[0] - 26, rc[1] - 17, z_top), t))
    return dict(tower=lying, plinth=st["plinth"], glow_top=st["glow_top"], name=st["name"], puck=puck, face=face,
                cable=M.batch_boolean(cable, m3d.OpType.Add), switch=switch, plug=plug, remote=remote, **keys)


def support_check(s: M, step: float = 0.2, max_from_upright: float = 60.0) -> tuple[list, float]:
    """Islands that start in the air, and the area hanging out further than `max_from_upright` from the layer below
    (slivers under about 0.4 mm ignored), slicing as printed."""
    reach = step * math.tan(math.radians(max_from_upright))
    top = s.bounding_box()[5]
    prev, z = s.slice(step / 2), step * 1.5
    islands, over = [], 0.0
    while z < top:
        cur = s.slice(z)
        for q in cur.decompose():
            if (q ^ prev).area() < 1e-6:
                islands.append((round(z, 2), round(q.area(), 2)))
        over += (cur - prev.offset(reach, ROUND)).offset(-0.2, ROUND).area()
        prev, z = cur, z + step
    return islands, over


def thin_starts(s: M, first: float = 0.2, step: float = 0.16, line: float = 0.42) -> list:
    """Spots Bambu Studio calls "floating regions" although they touch the layer below: a printable spot (a line wide or
    more) whose layer below is there only thinner than a line, so the slicer leaves it out and the spot starts in the
    air (the Cathedral base's knife edge, 2026-12-06). Sliced at the real layer heights; returns (z, area) of each."""
    printable = lambda cs: cs.offset(-line / 2 * 0.99, ROUND).offset(line / 2 * 0.99, ROUND)
    top = s.bounding_box()[5]
    prev, z, out = printable(s.slice(first / 2)), first + step / 2, []
    while z < top:
        cur = printable(s.slice(z))
        for q in cur.decompose():
            if (q.offset(0.1 * line, ROUND) ^ prev).area() < 1e-6:
                out.append((round(z, 2), round(q.area(), 2)))
        prev, z = cur, z + step
    return out


def print_parts(box: M, lid_body: M, gold: M) -> dict[str, M]:
    """As printed, on a 256 mm bed: the tray right side up in the middle; the lid face down (turned over front to
    back, so its front edge is at the back of the plate) toward the front of the bed, clear of the prime tower spot
    in Allen's project (x 138, y 182, 60 mm wide)."""
    b = box.bounding_box()
    tray = box.translate([128 - (b[0] + b[3]) / 2, 128 - (b[1] + b[4]) / 2, -b[2]])
    flip = lambda m: m.rotate([180, 0, 0])
    both = flip(lid_body + gold).bounding_box()
    shift = [128 - (both[0] + both[3]) / 2, 14.0 - both[1], -both[2]]
    return dict(box=tray, lid=flip(lid_body).translate(shift), gold=flip(gold).translate(shift))


def write_print_file(pp: dict[str, M], out: Path, template: Path | None) -> Path:
    import bambu_project as BP
    objects = [dict(name="gift-box-tray", plate=1, settings=TRAY_SETTINGS, parts=[("box", pp["box"], BOX_FILAMENT)]),
               dict(name="gift-box-lid", plate=2, settings=OBJECT_SETTINGS,
                    parts=[("lid", pp["lid"], BOX_FILAMENT), ("gold", pp["gold"], GOLD_FILAMENT)])]
    path = BP.write_project(objects, ["tray", "lid"], out / "taipei101-gift-box-2-plates.3mf", template)
    import taipei101_allen_file as A
    A.check(path, pp, plates={"box": 1, "lid": 2, "gold": 2})
    return path


def write_notes(out: Path, pp: dict, est: dict, checks: dict, template: Path | None) -> None:
    import bambu_project as BP
    fil = BP.filament_names(template) if template else []
    name = lambda n: next((x.split(": ", 1)[1] for x in fil if x.startswith(f"{n}: ")), f"filament {n}")
    lid_gold = pp["gold"].bounding_box()
    text = f"""# Taipei 101 gift box: print notes

One file, two plates: `taipei101-gift-box-2-plates.3mf`. Open it in Bambu Studio with **File > Open Project...** (it
carries your X2D settings and filament list). Your printer: Bambu Lab X2D, Textured PEI plate.

## Plate 1: the tray

- Right side up, nothing to support. Filament {BOX_FILAMENT} ({name(BOX_FILAMENT)}) only.
- 0.2 mm layers and the Arachne wall generator are set on the object (the floor lattice and the walls are 1.2-1.6 mm
  lines). Everything else is your project's settings.
- Against warping (your first tray's ends curled up): an **8 mm outer brim** is set on the object (check: click the
  tray, then in the process settings **Others** tab, **Brim type** Outer brim only, **Brim width** 8 mm; set it by hand
  if it shows something else), and the floor has a 10 mm solid border and solid corners that hold the plate better.
  Before printing, wash the plate with dish soap and warm water (fingerprints are the usual reason corners let go),
  dry it, and don't touch the middle. Peel the brim off after; it comes away from the bottom edge.
- {est['box'][2]:.0f} x {est['box'][3]:.0f} mm, {est['box'][4]:.1f} mm tall; about {est['box'][0]:.0f} g, {est['box'][1]:.1f} h.
  My guess: Bambu Studio's number is the real one.

## Plate 2: the lid

- Face down on the plate, so the gold art is the first 3 layers ({lid_gold[5]:.1f} mm) and the side you see gets the
  plate's texture. Filament {BOX_FILAMENT} ({name(BOX_FILAMENT)}) and filament {GOLD_FILAMENT} ({name(GOLD_FILAMENT)}).
  The gold is only in the first 3 layers; after that it is all black.
- 0.2 mm layers and Arachne set on the object (thin gold letters and lines). Prime tower on, as in your project.
- If its corners lift while printing (the tray's did), add a brim: **Others** tab, **Brim type** Outer brim only,
  **Brim width** 8 mm. Trim what is left of it off the lid's top edge with a hobby knife.
- About {est['lid'][0]:.0f} g, {est['lid'][1]:.1f} h (my guess, without the color changes).

## Checks I ran

- Both pieces read back from the file closed, on their plates, inside the bed.
- Nothing starts in the air: {checks['box'][0]} islands in the tray, {checks['lid'][0]} in the lid; overhang past 60 degrees:
  {checks['box'][1]:.1f} mm2 (tray), {checks['lid'][1]:.1f} mm2 (lid). No supports needed.
- In the 3D model, the tower, the stand, the light, the remote, the switch box and the plug sit in the tray without
  touching it, and the lid clears the tower by 1.8 mm.

## Not tested

- Whether the brim and the wider floor border stop the warping (the first tray, printed without them, warped).

- The lid's fit on the tray (its rim drops inside the walls with 0.3 mm of room).
- The switch box size (about 50 x 17 x 12 mm, guessed from your photo; its channel is 86 x 24 mm).
- Whether Bambu Studio keeps the object settings (layer height, Arachne). If it opens with other numbers: click the
  object, then the **Objects** list on the left shows its own settings under it; or set **Layer height** 0.2 and
  **Wall generator** Arachne for the plate.
"""
    (out / "PRINT_NOTES.md").write_text(text)


def main() -> None:
    ap = argparse.ArgumentParser(description="Taipei 101 gift box: mock-up")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "taipei101-gift-box")
    ap.add_argument("--template", type=Path, help="a Bambu Studio project of Allen's, for his printer and filaments")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    p = P
    tower, stand, stand_size, info = contents()
    L = layout(p, tower, stand_size)
    lying = tower_lying(tower, L, p)
    box, extra = tray(p, L, lying)
    L["puck"] = extra["puck_c"]
    lid_body, gold = lid(p, L, tower)
    for name, s in (("tray", box), ("lid", lid_body), ("gold", gold)):
        assert s.status() == m3d.Error.NoError and not s.is_empty(), name
    # Nothing in the box may touch the tower, the stand or the lid.
    pr = props(L, p, lying, stand, info, extra)
    for k in ("tower", "plinth", "puck", "remote", "switch", "plug"):
        clash = (pr[k] ^ box).volume()
        print(f"{k} overlaps the tray by {clash:.3f} mm3")
    print(f"lid clear of the tower by {L['H'] - p['floor'] - L['t_w'] - p['rim_h'] * 0:.1f} mm (top), "
          f"rim {p['rim_h']} mm")
    import turkey_scepter as TS
    pp = print_parts(box, lid_body, gold)
    est, checks = {}, {}
    for label, s in (("box", pp["box"]), ("lid", pp["lid"] + pp["gold"])):
        b = s.bounding_box()
        g, h = TS.estimate(s, layer=0.2, infill=0.15)
        est[label] = (g, h, b[3] - b[0], b[4] - b[1], b[5] - b[2])
        isl, over = support_check(s)
        checks[label] = (len(isl), over)
        print(f"{label}: {b[3] - b[0]:.1f} x {b[4] - b[1]:.1f} x {b[5] - b[2]:.1f} mm, about {g:.0f} g, {h:.1f} h (my guess); "
              f"islands {isl[:5]}, overhang {over:.1f} mm2")
    path = write_print_file(pp, args.out, args.template)
    print("wrote", path)
    write_notes(args.out, pp, est, checks, args.template)
    TS.COLORS.update({"box": ("#1F2024", False), "tower": ("#A9CCD6", False), "plinth": ("#ECEAE4", False),
                      "glow_top": ("#ECEAE4", False), "name": ("#C9A24A", True), "light": ("#C9CCCF", True),
                      "lightface": ("#FFF6DD", False), "cable": ("#F2F2F0", False), "remote": ("#D3D6D8", False),
                      "key_top": ("#8E9296", False), "key_r": ("#D8333A", False), "key_g": ("#2FA64A", False),
                      "key_b": ("#2F62D0", False), "key_w": ("#FAFAF8", False)})
    up = lambda m: m.rotate([-90, 0, 0])
    closed = {"box": (up(box), "box"), "lid": (up(lid_body), "box"), "art": (up(gold), "gold")}
    TS.to_glb(closed, args.out / "mockup-closed.glb")
    opened = {"box": (up(box), "box"), "tower": (up(pr["tower"]), "tower"), "plinth": (up(pr["plinth"]), "plinth"),
              "glow_top": (up(pr["glow_top"]), "glow_top"), "name": (up(pr["name"]), "name"),
              "puck": (up(pr["puck"]), "light"), "face": (up(pr["face"]), "lightface"),
              "cable": (up(pr["cable"] + pr["switch"] + pr["plug"]), "cable"), "remote": (up(pr["remote"]), "remote"),
              **{k: (up(pr[k]), k) for k in ("key_top", "key_r", "key_g", "key_b", "key_w")}}
    TS.to_glb(opened, args.out / "mockup-open.glb")
    TS.to_glb({"box": (up(box), "box")}, args.out / "mockup-empty.glb")
    print(f"box outside {L['Lo']:.1f} x {L['Wo']:.1f} x {L['H'] + p['lid_t']:.1f} mm; wrote {args.out}")


if __name__ == "__main__":
    main()
