"""Cranbrook keepsake box (Allen, 2026-12-05): a box to ship the Cranbrook tower lamp "safely to them across the country",
that they keep; on the lid "the archer on one side and the kingswood crowned tree on the other and the letter C overlap
with K in the middle", so it "can be displayed nicely" (standing behind the lamp, like the Taipei 101 lid).

The box holds every piece still; a cardboard box with 5 cm of padding round it takes the knocks in the mail.

- The tower lies on its side (face -2 down, the chimney toward the back), out of the stand, so a drop can't lever it in
  its socket. Five ribs from the floor hold its sides, each notched to the tower's own outline 0.6 mm clear, at heights
  that miss the windows; the last sits just above the stone ledge, notched to the narrower top stage, so the ledge
  can't pass it: with the left wall at the foot the tower can't slide more than about 1.7 mm either way. The lid's flat
  underside comes down to 0.6 mm over its top (2026-12-07: no ribs under the lid any more). Nothing touches the dome.
- The stand lies right way up in a pocket at the front left, the light already in its own pocket under it (a tested fit),
  the cable out of its slot toward the well (so the stand is turned: its name faces the left wall), laid down into an
  open slot in the low wall (Allen, 2026-12-10: "so I dont have to snake it through"). Two of the lid's
  fins stop 0.6 mm over the stand's top along its side borders (outside its glowing ring), so it can't jump.
- The well at the front right: the remote (Allen measured it: 84.4 x 51.3 x 6.4 mm) in four corner stops at the back,
  the switch box and the plug in front of it, the cable coiled over the remote. Some tissue paper on top for the mail.
- A full-height wall between the front row and the tower, so nothing loose reaches the tower.
- The tray's outside is brick like the tower (V-grooved courses and joints in running bond), 2 mm walls.
- The floor is an open brick-bond lattice like the tower's brickwork, with a 10 mm solid border, solid corners and a
  brim (the Taipei tray's lesson: it warped without them).
- The lid: solid, its emblems inlaid flush (it prints face down, so they are its first 0.6 mm on the plate): the archer
  medallion left, CK in the middle, the Kingswood tree medallion right, the motto under them, a gold frame line. Each
  element is its own part so Allen can give it any spool (school colors: the C and the archer navy, the K and the tree
  green, the crown, rings and frame gold). How the emblems were traced: `cranbrook_emblems.py`. Its face edge is
  bevelled like a picture frame, and three thin fins on its back are its stand: off the box it stands on its bottom
  edge and the fins, leaning back 12 degrees (Allen, 2026-12-07: "a stand build into the lid so they can just stand it
  up like a photo frame"). Two are over the stand; the third hugs the lid's rim along the right wall, so the well keeps
  its room (Allen: "we may need the extra space on the remote and lamp side").

    python -I tools/cranbrook_gift_box.py [--template <his .3mf>] [--top "..."] [--bottom "KEEP AIMING HIGH"]
        [--colors bw]

`--colors bw` (Allen, 2026-12-05): a black and white alternative, the box white and every emblem black, with a thin
white keyline where the K crosses the C and the crown left white with a black outline; it writes output/cranbrook-gift-box-bw/
with `cranbrook-gift-box-bw-2-plates.3mf`.

writes output/cranbrook-gift-box/: mock-up pictures' GLBs (`mockup-closed.glb`, `mockup-open.glb`, `mockup-lid.glb`),
the print file `cranbrook-gift-box-2-plates.3mf` (plate 1 the tray, plate 2 the lid face down) and PRINT_NOTES.md.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import manifold3d as m3d
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import cranbrook_emblems as E          # noqa: E402
import cranbrook_tower_lamp as C       # noqa: E402
import taipei101_gift_box as G         # noqa: E402

M, CS = m3d.Manifold, m3d.CrossSection
ROUND = m3d.JoinType.Round
ADD = m3d.OpType.Add

P = dict(
    # 2026-12-07 (Allen: "redesign the box to make it nicer, and withstand the shipping"): walls 2.0 (were 1.6) with a
    # brick face like the tower's, the lid 1.6 thick (was 1.4) with a bevelled face edge, its rim 7 mm deep (was 4).
    wall=2.0, floor=1.2, lid_t=1.6, corner=4.0, bevel=1.0,
    clear=0.6,                   # round the tower in the rib notches (floor and lid)
    stand_clear=0.8,             # round the stand in its pocket
    foot_room=2.1, dome_room=2.0,   # past the tower's hidden foot (0.6 mm past the lid's rim, which stops it) and the dome
    side_room=4.0,               # each side of the tower to the walls: the ribs' arms
    top_room=0.6,                # over the tower to the lid's flat underside, which holds it down (no ribs under the lid)
    rib_t=1.6,
    low_wall=14.0,               # between the stand and the well
    # In the low wall where the light's cable leaves the stand: a slot open from the top down to the floor, so the cable
    # drops in from above (Allen, 2026-12-10: "make the door/window that goes all the way to the top, so I dont have to
    # snake it through"; it was a 6 x 5 mm hole at the floor). Its width.
    cable_slot=8.0,
    rim_h=7.0, rim_t=1.2, rim_gap=0.3,
    floor_border=10.0, corner_brace=30.0,
    brick=(12.0, 4.4, 1.6),      # floor lattice: opening length, opening height, mortar line
    # The lid's built-in stand (Allen, 2026-12-07: the lid's columns "would make display hard ... a stand build into the
    # lid so they can just stand it up like a photo frame"): thin fins on its back, over the front row: two over the
    # stand's side borders (outside its glowing ring), whose flat bottoms stop 0.6 mm over the stand in the box, holding
    # it down, and one against the lid's rim along the right wall (Allen: "the fins on the stand side is nice but we may
    # need the extra space on the remote and lamp side"; with the stand's two alone the lid would tip to the right,
    # 5.8 mm from its edge). Out of the box the lid stands on its front edge and the fins' front corners, leaning back
    # `lean` degrees like a photo frame.
    fin=dict(t=2.0, lean=12.0, at=36.0, flat_to=62.0),
    # Brick on the tray's outside (the tower's own brickwork, bigger): V grooves, so nothing overhangs.
    brick_face=dict(course=3.2, length=9.6, depth=0.4, groove=0.8, band_bottom=3.0, band_top=7.0),
    inlay=0.6,
    remote=(84.4, 51.3, 6.4), remote_stop=(1.2, 9.0, 4.0), remote_clear=0.8,
    notch=(12.0, 3.5),           # thumb notch in the front wall
    # The lid's art (mm): medallions across, CK height, frame line inset and width, words' height.
    medal=54.0, ck=50.0, frame=(4.0, 1.0), title_h=7.0, words_h=6.0, ring=1.4,
    # The plain lid (`--lid archer`, Allen 2026-12-07: "just have the outline of the archer and the words keep aiming
    # high"): the archer's height from the ground line to the bow's top, its line width, the motto's letter height and
    # spacing (a share of the letter height between letters), the gap between them.
    # `--archer`: outline, drawing (the outline plus the plaque's creases, `detail` wide) or solid (the figure filled,
    # the creases cut out of it in white, `detail` wide) (Allen, 2026-12-08: "it doesnt need to be just the outline").
    archer_lid=dict(height=86.0, line=1.0, motto_h=5.6, track=0.45, gap=13.0, lift=3.0,
                    detail=dict(drawing=0.7, solid=0.8)),
)
RIB_AT = (-5.0, 26.0, 80.0, 124.0, 147.5)   # mm up the tower from its ground (its hidden foot is -9.2..0); no windows
SHOULDER = 147.5                            # just above the stone ledge: notched to the top stage
# Allen's X2D list (2026-12-03): 2 white, 6 Matte green, 8 Silk blue, 9 Silk+ gold. The school's navy and green are not
# among his spools; these are the nearest. Every element is its own part, so any can be changed in Bambu Studio.
FIL = dict(tray=2, lid=2, archer=8, C=8, title=8, K=6, tree=6, crown=9, rings=9, frame=9, motto=9)
# Black and white (Allen, 2026-12-05: "an alternative single black and white version", `--colors bw`): the box white,
# every emblem part black (5, Bambu PLA Basic black). In one color the K would melt into the C it crosses, so a
# KEYLINE of white (0.8 mm: two lines with Arachne) is cut round the K; the crown, black on the black tree, read as a
# jumble, so it is left white (the lid showing) with a black KEYLINE round it and the tree showing through its holes.
FIL_BW = dict(tray=2, lid=2, archer=5, C=5, title=5, K=5, tree=5, rings=5, frame=5, motto=5)
KEYLINE = 0.8
OBJECT_SETTINGS = {"layer_height": "0.2", "wall_generator": "arachne"}
TRAY_SETTINGS = {**OBJECT_SETTINGS, "brim_type": "outer_only", "brim_width": "8"}


# ------------------------------------------------------------------------------------------------- the contents

def contents(name: str, back: str) -> tuple[M, M, M, dict]:
    """(tower standing, its ground at z 0 and hidden foot below; stand; stand's words), stand centred, bottom at z 0."""
    parts, extra = C.tower(C.H_REF, "2005", True)
    d = extra["dims"]
    tower = M.batch_boolean(list(parts.values()), ADD)
    st, txt = C.stand(d, name, back)
    return tower, st, txt, d


def layout(p: dict, tower: M) -> dict:
    """The inside measured from its front left corner on the floor's top: x along the box, y front to back."""
    t = tower.rotate([0, 90, 0])                     # the tower's height along +x, face -2 down, the chimney to +y
    b = t.bounding_box()
    L = dict(t_len=b[3] - b[0], t_h=b[5] - b[2], t_y0=b[1], t_y1=b[4])
    sw = C.STAND["w"] + 2 * p["stand_clear"]
    L["pocket"] = sw                                 # the stand's pocket, square, at the front left
    L["div_y"] = sw                                  # the full-height wall behind the front row
    y0 = sw + p["wall"]
    L["tower_y0"] = y0
    L["axis_y"] = y0 + p["side_room"] - b[1]
    L["Wi"] = L["axis_y"] + b[4] + p["side_room"]
    L["Li"] = p["foot_room"] + L["t_len"] + p["dome_room"]
    L["Lo"], L["Wo"] = L["Li"] + 2 * p["wall"], L["Wi"] + 2 * p["wall"]
    L["H"] = p["floor"] + L["t_h"] + p["top_room"]   # the tray's height; the lid sits on it
    L["ground_x"] = p["foot_room"] - b[0]            # where the tower's ground (height 0) lies along x
    L["lying"] = t.translate([L["ground_x"], L["axis_y"], p["floor"] - b[2]])
    L["stand_c"] = (sw / 2, sw / 2)
    return L


def section(lying: M, x: float, half: float) -> CS:
    """The tower's outline seen along x over [x - half, x + half], in (u = -z, v = y)."""
    slab = lying ^ M.cube([2 * half, 500, 500]).translate([x - half, -250, -250])
    return slab.rotate([0, -90, 0]).project()


def along_x(cs: CS, x0: float, x1: float) -> M:
    """A (u = -z, v = y) shape made solid from x0 to x1."""
    return cs.extrude(x1 - x0).translate([0, 0, x0]).rotate([0, 90, 0])


# ------------------------------------------------------------------------------------------------- the tray

def brick_lattice(region: CS, p: dict) -> CS:
    """Open bricks in running bond (the tower's own brickwork), mortar lines left solid."""
    lx, ly, m = p["brick"]
    b = region.bounds()
    holes = []
    row = 0
    y = b[1]
    while y < b[3]:
        x = b[0] + (0 if row % 2 == 0 else -(lx + m) / 2)
        while x < b[2]:
            holes.append(CS.square([lx, ly]).translate([x + m / 2, y + m / 2]))
            x += lx + m
        y += ly + m
        row += 1
    return region - CS.batch_boolean(holes, ADD)


def brick_face(outer: CS, H: float, p: dict) -> M:
    """The grooves to cut into the tray's outside: brick courses (V grooves all round) and head joints in running bond
    on the four flat sides (V grooves, so neither prints over air), between a plain band at the bottom (where the brim
    is) and one at the top (under the lid)."""
    bf = p["brick_face"]
    d, gh = bf["depth"], bf["groove"]
    z0, z1 = bf["band_bottom"], H - bf["band_top"]
    n = max(1, round((z1 - z0) / bf["course"]))
    course = (z1 - z0) / n
    slab = lambda cs, z, h: cs.extrude(h).translate([0, 0, z])
    grooves = []
    for i in range(n + 1):
        z = z0 + i * course
        # 45-degree sides carried 0.3 mm past the face, so no cut face lies on the wall's own face.
        e = 0.3
        bottom = outer.offset(-d, ROUND, circular_segments=48)
        out_e = outer.offset(e, ROUND, circular_segments=48)
        inner = M.batch_hull([slab(out_e, z - gh / 2 - e, 0.001), slab(bottom, z, 0.001)]) + \
            M.batch_hull([slab(bottom, z - 0.001, 0.001), slab(out_e, z + gh / 2 + e - 0.001, 0.001)])
        grooves.append(slab(outer.offset(1.0, ROUND), z - gh / 2 - e, gh + 2 * e) - inner)
    # Head joints on the flat sides, away from the rounded corners.
    b = outer.bounds()
    r = p["corner"]
    e = 0.3
    v = CS([[(-gh / 2 - e, e), (0.0, -d), (gh / 2 + e, e)]])   # a V (along the side, into the wall), 0.3 mm past the face
    for side in range(4):
        horiz = side in (0, 1)
        lo, hi = (b[0], b[2]) if horiz else (b[1], b[3])
        for i in range(n):
            za = z0 + i * course + gh / 2
            off = 0.0 if i % 2 == 0 else bf["length"] / 2
            pos = lo + r + 1.5 + off
            while pos < hi - r - 1.5:
                prism = v.extrude(course - gh)
                if side == 0:     # front, y = b[1], inward +y
                    m = prism.mirror([0, 1, 0]).translate([pos, b[1], za])
                elif side == 1:   # back
                    m = prism.translate([pos, b[3], za])
                elif side == 2:   # left, x = b[0], inward +x
                    m = prism.rotate([0, 0, 90]).translate([b[0], pos, za])
                else:             # right
                    m = prism.rotate([0, 0, -90]).translate([b[2], pos, za])
                grooves.append(m)
                pos += bf["length"]
    return M.batch_boolean(grooves, ADD)


def tray(p: dict, L: dict) -> tuple[M, dict]:
    Li, Wi, fl, w, H = L["Li"], L["Wi"], p["floor"], p["wall"], L["H"]
    outer = G.rounded_rect(L["Lo"], L["Wo"], p["corner"]).translate([Li / 2, Wi / 2])
    inner = outer.offset(-w, ROUND, circular_segments=48)
    walls = (outer - inner).extrude(H) - brick_face(outer, H, p)
    under = []                       # solid floor under everything standing on it
    # The ribs under the tower: from the divider to the back wall, up to the tower's middle, each notched to the
    # tower's outline (0.6 mm clear) swept straight up, so it lifts out.
    ribs, c = [], p["clear"]
    for h in RIB_AT:
        x = L["ground_x"] + h
        prof = section(L["lying"], x, p["rib_t"] / 2 + 0.5).offset(c, ROUND)
        notch = (prof + prof.translate([-100, 0])).hull()
        top = fl + L["t_h"] / 2
        rib = M.cube([p["rib_t"], Wi - L["tower_y0"] + 0.5, top - fl]).translate([x - p["rib_t"] / 2, L["tower_y0"] - 0.25, fl])
        ribs.append(rib - along_x(notch, x - p["rib_t"], x + p["rib_t"]))
        under.append(CS.square([p["rib_t"] + 2.4, Wi - L["tower_y0"]]).translate([x - p["rib_t"] / 2 - 1.2, L["tower_y0"]]))
    divider = M.cube([Li + 0.5, w, H]).translate([-0.25, L["div_y"], 0])
    under.append(CS.square([Li, w + 2.4]).translate([0, L["div_y"] - 1.2]))
    # The low wall between the stand's pocket and the well, with a slot open from the top to the floor for the light's
    # cable (laid in from above).
    sw = L["pocket"]
    cw = p["cable_slot"]
    low = M.cube([w, sw + 0.25, fl + p["low_wall"]]).translate([sw, -0.25, 0]) - \
        M.cube([w + 2, cw, p["low_wall"] + 1]).translate([sw - 1, L["stand_c"][1] - cw / 2, fl])
    under.append(CS.square([w + 2.4, sw]).translate([sw - 1.2, 0]))
    # The remote at the back right of the well, in four corner stops.
    rl, rwd, _ = p["remote"]
    st, leg, sh = p["remote_stop"]
    rc = p["remote_clear"]
    r1 = (Li, L["div_y"])
    r0 = (Li - rl - 2 * rc, L["div_y"] - rwd - 2 * rc)
    hole = CS.square([r1[0] - r0[0], r1[1] - r0[1]]).translate(list(r0))
    frame = CS.square([r1[0] - r0[0] + 2 * st, r1[1] - r0[1] + 2 * st]).translate([r0[0] - st, r0[1] - st]) - hole
    corners = CS.batch_boolean([CS.square([leg, leg]).translate([x - leg / 2, y - leg / 2])
                                for x in (r0[0], r1[0]) for y in (r0[1], r1[1])], ADD)
    stops = frame ^ corners ^ inner
    under.append(stops.offset(1.2, ROUND))
    ob, a = outer.bounds(), p["corner_brace"]
    under.append(CS.batch_boolean([CS.hull_points([(x, y), (x + sx * a, y), (x, y + sy * a)])
                                   for x, sx in ((ob[0], 1), (ob[2], -1)) for y, sy in ((ob[1], 1), (ob[3], -1))], ADD))
    floor_cs = (outer - inner.offset(-p["floor_border"], ROUND)) + brick_lattice(inner, p) + CS.batch_boolean(under, ADD)
    floor_cs = floor_cs ^ outer
    body = M.batch_boolean([walls, floor_cs.extrude(fl), divider, low, stops.extrude(fl + sh)] + ribs, ADD) ^ \
        outer.extrude(H + 1)
    r, depth = p["notch"]
    notch = M.cylinder(w + 2.0, r, r, 64).rotate([90, 0, 0]).translate([Li / 2, 0.5, H + r - depth])
    return body - notch, dict(remote0=r0, remote1=r1, channel_y=r0[1] - st)


# ------------------------------------------------------------------------------------------------- the lid

def art(p: dict, L: dict, top: str, bottom: str, keyline: float = 0.0) -> dict[str, CS]:
    """The lid's art, centred on the lid, as seen from the front (x right, y toward the back = up when it stands).
    keyline > 0 (one-color art): a line of the lid's color that wide between the K and the C under it; the crown left in
    the lid's color, outlined that wide in the art's (no "crown" part)."""
    D, ring = p["medal"], p["ring"]
    a = E.archer(D, ring)
    t = E.tree(D, ring)
    ck = E.ck(p["ck"])
    ckb = (ck["C"] + ck["K"]).bounds()
    ck_w = ckb[2] - ckb[0]
    inset, fw = p["frame"]
    W, Hh = L["Lo"], L["Wo"]
    inner_w = W - 2 * (inset + fw)
    gap = (inner_w - 2 * D - ck_w) / 4
    xa = -(ck_w / 2 + gap + D / 2)
    th, wh, sp = p["title_h"], p["words_h"], 7.0
    # The row of emblems in the middle; the school's name above it and the motto under it, the group centred.
    row_h = max(D, p["ck"])
    above, below = (th + sp) if top else 0.0, (wh + sp) if bottom else 0.0
    y_row = (above + row_h + below) / 2 - row_h / 2 - above
    out = dict(
        archer=(a["figure"] + a["lines"]).translate([xa, y_row]),
        rings=(a["ring"].translate([xa, y_row]) + t["ring"].translate([-xa, y_row])),
        tree=(t["tree"] + t["lines"]).translate([-xa, y_row]),
        crown=t["crown"].translate([-xa, y_row]),
        C=ck["C"].translate([-(ckb[0] + ckb[2]) / 2, y_row - (ckb[1] + ckb[3]) / 2]),
        K=ck["K"].translate([-(ckb[0] + ckb[2]) / 2, y_row - (ckb[1] + ckb[3]) / 2]),
    )
    if keyline:
        out["C"] = E.drop_specks(E.clean(out["C"] - out["K"].offset(keyline, ROUND)), 1.0)
        crown = out.pop("crown")
        out["tree"] = E.drop_specks((out["tree"] + crown.offset(keyline, ROUND)) - crown, 0.2)
    if top:
        out["title"] = G.fit_width(G.text_cs(top, th), inner_w - 20).translate([0, y_row + row_h / 2 + sp + th / 2])
    if bottom:
        out["motto"] = G.fit_width(G.text_cs(bottom, wh), inner_w - 20).translate([0, y_row - row_h / 2 - sp - wh / 2])
    face = G.rounded_rect(W, Hh, p["corner"])
    out["frame"] = face.offset(-inset, ROUND) - face.offset(-(inset + fw), ROUND)
    return out


def tracked_text(text: str, height_mm: float, track: float, font=None) -> CS:
    """Like `G.text_cs`, with `track` x the letter height of extra room after every letter (spaced-out capitals)."""
    from PIL import Image, ImageDraw, ImageFont
    import cv2
    font = font or G.LATIN
    px = 480
    f = ImageFont.truetype(font[0], px, index=font[1])
    cap = f.getbbox("H")[3] - f.getbbox("H")[1]
    adv = [f.getlength(ch) + (track * cap if i < len(text) - 1 else 0) for i, ch in enumerate(text)]
    pad = 40
    img = Image.new("L", (int(sum(adv)) + 2 * pad, int(px * 1.6)), 0)
    d, x = ImageDraw.Draw(img), pad
    for ch, a in zip(text, adv):
        d.text((x, pad), ch, fill=255, font=f)
        x += a
    mask = (np.asarray(img) > 127).astype(np.uint8)
    contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)
    ys, xs = np.nonzero(mask)
    k = height_mm / (ys.max() - ys.min() + 1)
    cx, cy = (xs.max() + xs.min()) / 2, (ys.max() + ys.min()) / 2
    polys = [np.stack([(c[:, 0, 0] - cx) * k, -(c[:, 0, 1] - cy) * k], 1) for c in contours if len(c) >= 3]
    return CS(polys, m3d.FillRule.EvenOdd).simplify(0.01)


def art_archer(p: dict, L: dict, bottom: str, style: str = "outline") -> dict[str, CS]:
    """The plain lid: the archer (`E.archer_art`: outline, drawing or solid) over the motto in spaced-out capitals,
    nothing else; the group centred, `lift` mm above the middle (it looks low when exactly centred)."""
    q = p["archer_lid"]
    fig = E.archer_art(q["height"], style, w=q["line"], detail_w=q["detail"].get(style, 0.8))
    fh = fig.bounds()[3] - fig.bounds()[1]
    out = {}
    if bottom:
        words = G.fit_width(tracked_text(bottom, q["motto_h"], q["track"]), L["Lo"] - 50)
        wh = words.bounds()[3] - words.bounds()[1]
        total = fh + q["gap"] + wh
        top = total / 2 + q["lift"]
        out["archer"] = fig.translate([0, top - fh / 2])
        out["motto"] = words.translate([0, top - total + wh / 2])
    else:
        out["archer"] = fig.translate([0, q["lift"]])
    return out


def fin_geometry(p: dict, L: dict) -> dict:
    """The fins' size and place: protrusion (from the lid's underside down to 0.6 mm over the stand), the front face's
    distance from the lid's front edge (so the lid leans `lean` degrees standing on its back-bottom edge and the fins'
    front corners), and their x positions."""
    f = p["fin"]
    depth = L["H"] - (p["floor"] + C.STAND["h"] + p["clear"])
    u_f = depth * math.tan(math.radians(f["lean"]))
    sx = L["stand_c"][0]
    # Two over the stand; one fused to the inside of the lid's rim along the right wall (it overlaps the rim 0.05 mm).
    x_wall = L["Li"] - p["rim_gap"] - p["rim_t"] - f["t"] / 2 + 0.05
    xs = (sx - f["at"], sx + f["at"], x_wall)
    y_f = u_f - p["wall"]                                   # in the box: the lid's outer front edge is at y = -wall
    y_end = L["div_y"] - p["clear"]                         # stops short of the divider
    return dict(depth=depth, u_f=u_f, y_f=y_f, y_flat=min(f["flat_to"], y_end - 10.0), y_end=y_end, xs=xs)


def lid(p: dict, L: dict, art_cs: dict[str, CS]) -> tuple[M, dict[str, M]]:
    """(lid body, {art part: solid}) in place on the tray."""
    Li, Wi, w, t, H = L["Li"], L["Wi"], p["wall"], p["lid_t"], L["H"]
    outer = G.rounded_rect(L["Lo"], L["Wo"], p["corner"]).translate([Li / 2, Wi / 2])
    c = p["bevel"]
    # The face's edge bevelled 45 degrees (a picture frame's edge; it prints face down, so the bevel is a 45-degree
    # overhang at the plate, which prints clean).
    plate = M.batch_hull([outer.extrude(t - c).translate([0, 0, H]),
                          outer.offset(-c, ROUND, circular_segments=48).extrude(c).translate([0, 0, H + t - c])])
    rim_o = outer.offset(-(w + p["rim_gap"]), ROUND)
    rim = (rim_o - rim_o.offset(-p["rim_t"], ROUND)).extrude(p["rim_h"] + 0.01).translate([0, 0, H - p["rim_h"]])
    # The rim steps over the divider's ends.
    g = p["rim_gap"]
    rim = rim - M.cube([Li + 10, w + 2 * g, p["rim_h"] + 1]).translate([-5, L["div_y"] - g, H - p["rim_h"] - 0.5])
    # The fins: in (y, z), a trapezoid hanging from the underside, front face straight, flat bottom over the stand, then
    # sloping back up to the underside just before the divider.
    fg = fin_geometry(p, L)
    ft = p["fin"]["t"]
    prof = [(fg["y_f"], H + 0.01), (fg["y_f"], H - fg["depth"]), (fg["y_flat"], H - fg["depth"]), (fg["y_end"], H + 0.01)]
    fins = [M.hull_points([(x + s * ft / 2, y, z) for s in (-1, 1) for y, z in prof]) for x in fg["xs"]]
    body = M.batch_boolean([plate, rim] + fins, ADD)
    parts = {}
    z_art = H + t - p["inlay"]
    for k, cs in art_cs.items():
        s = cs.translate([Li / 2, Wi / 2]) ^ outer
        parts[k] = s.extrude(p["inlay"] + 0.01).translate([0, 0, z_art]) ^ plate
    body = body - M.batch_boolean(list(parts.values()), ADD)
    return body, parts


def displayed(m: M, p: dict, L: dict) -> M:
    """A lid piece as the lid stands on a table: its back-bottom edge (the underside's front edge) on the table at the
    origin, leaning back `lean` degrees, its fins' front corners on the table behind; x across, y back, z up."""
    a = p["fin"]["lean"]
    return m.translate([-L["Li"] / 2, p["wall"], -L["H"]]).rotate([90.0 - a, 0, 0])


# ------------------------------------------------------------------------------------------------- the pictures

def props(p: dict, L: dict, st: M, txt: M, extra: dict) -> dict[str, M]:
    """The lamp in the box: the stand turned so its cable slot faces the well, the light in its pocket, the remote in
    its stops with the cable coiled on it, the switch box and plug in the channel in front."""
    fl = p["floor"]
    sx, sy = L["stand_c"]
    turn = lambda m: m.rotate([0, 0, -90]).translate([sx, sy, fl])
    pr = C.PUCK["d"] / 2
    puck = turn(M.cylinder(C.PUCK["h"], pr, pr, 96))
    rl, rwd, rt = p["remote"]
    r0, r1 = extra["remote0"], extra["remote1"]
    rc = ((r0[0] + r1[0]) / 2, (r0[1] + r1[1]) / 2)
    remote = G.rounded_rect(rl, rwd, 5.0).extrude(rt).translate([rc[0], rc[1], fl])
    keys = {k: [] for k in ("key_top", "key_r", "key_g", "key_b", "key_w")}
    for i in range(6):
        for j in range(4):
            k = "key_top" if i == 5 else ("key_r", "key_g", "key_b", "key_w")[j]
            keys[k].append(M.cylinder(0.8, 3.4, 3.4, 32).translate([rc[0] + (i - 2.5) * 11.5, rc[1] + (j - 1.5) * 10.5, fl + rt]))
    t = 1.5
    ch_y = extra["channel_y"]
    sw_l, sw_w, sw_h = 50.0, 17.0, 12.0
    sw_y = ch_y / 2
    sw_x0 = r0[0] + 6.0
    switch = (G.rounded_rect(sw_l, sw_w, 7.0).extrude(sw_h).translate([sw_x0 + sw_l / 2, sw_y, fl]) +
              M.cylinder(2.0, 3.0, 3.0, 32).translate([sw_x0 + sw_l / 2, sw_y, fl + sw_h]))
    exit_ = (L["pocket"] - 4.0, sy, fl + t)
    z_top = fl + rt + t
    cable = [G.rod(exit_, (L["pocket"] + 6, sy, fl + t), t), G.rod((L["pocket"] + 6, sy, fl + t), (sw_x0, sw_y, fl + 5), t),
             G.rod((sw_x0 + sw_l, sw_y, fl + 5), (r1[0] - 6, sw_y, fl + t), t),
             G.rod((r1[0] - 6, sw_y, fl + t), (r1[0] - 6, r0[1] + 6, z_top), t)]
    for r, s_, z in ((19.0, 32.0, z_top), (22.0, 32.0, z_top), (20.5, 30.0, z_top + 2 * t)):
        cable.append(G.stadium_loop(s_, r, t).translate([rc[0], rc[1], z]))
    plug = (M.cube([28, 15, 7.5]).translate([rc[0] - 18, rc[1] - 7.5, fl + rt]) +
            M.cube([12, 12, 4.5]).translate([rc[0] + 10, rc[1] - 6, fl + rt + 1.5]))
    return dict(tower=L["lying"], stand=turn(st), words=turn(txt), puck=puck, remote=remote,
                cable=M.batch_boolean(cable, ADD), switch=switch, plug=plug,
                **{k: M.batch_boolean(v, ADD) for k, v in keys.items()})


COLORS = {
    "box": ("#F1EEE8", False), "traygray": ("#A7ADB6", False), "lidwhite": ("#F4F2EE", False), "navy": ("#1C2752", False), "green": ("#1F5A32", False),
    "gold": ("#C39A3C", False), "tower": ("#F3E9D8", False), "standwhite": ("#ECE9E3", False), "letters": ("#C9A24A", True),
    "light": ("#C9CCCF", True), "cable": ("#F2F2F0", False), "remote": ("#D3D6D8", False), "key_top": ("#8E9296", False),
    "key_r": ("#D8333A", False), "key_g": ("#2FA64A", False), "key_b": ("#2F62D0", False), "key_w": ("#FAFAF8", False),
}
ART_COLOR = dict(archer="navy", C="navy", title="navy", K="green", tree="green", crown="gold", rings="gold", frame="gold",
                 motto="gold")
COLORS["black"] = ("#1D1D1F", False)


# ------------------------------------------------------------------------------------------------- print file

def print_parts(box: M, lid_body: M, art_parts: dict[str, M]) -> dict[str, M]:
    """On a 256 mm bed: the tray right side up in the middle; the lid face down (turned over front to back) toward
    the front, clear of the prime tower spot in Allen's project (x 138, y 182)."""
    b = box.bounding_box()
    out = dict(tray=box.translate([128 - (b[0] + b[3]) / 2, 128 - (b[1] + b[4]) / 2, -b[2]]))
    flip = lambda m: m.rotate([180, 0, 0])
    lb = flip(lid_body).bounding_box()
    shift = [128 - (lb[0] + lb[3]) / 2, 12.0 - lb[1], -lb[2]]
    out["lid"] = flip(lid_body).translate(shift)
    for k, v in art_parts.items():
        out[k] = flip(v).translate(shift)
    return out


def write_print_file(pp: dict[str, M], out: Path, template: Path | None, stem: str = "cranbrook-gift-box") -> Path:
    import bambu_project as BP
    import taipei101_allen_file as A
    art_keys = [k for k in pp if k not in ("tray", "lid")]
    objects = [dict(name="cranbrook-box-tray", plate=1, settings=TRAY_SETTINGS, parts=[("tray", pp["tray"], FIL["tray"])]),
               dict(name="cranbrook-box-lid", plate=2, settings=OBJECT_SETTINGS,
                    parts=[("lid", pp["lid"], FIL["lid"])] + [(k, pp[k], FIL[k]) for k in art_keys])]
    path = BP.write_project(objects, ["tray", "lid"], out / f"{stem}-2-plates.3mf", template)
    A.check(path, pp, plates={"tray": 1, "lid": 2, **{k: 2 for k in art_keys}})
    return path


# Sliced in PrusaSlicer 2.7 here (Bambu-like speeds, 0.2 mm, 3 walls, 15% infill, Arachne; the tray with its 8 mm brim),
# 2026-12-07 (the lid with its three fins). Rerun the slice if the shapes change much; Bambu Studio's number is the one
# to trust.
SLICED = dict(tray=(139, "5 h 40 min"), lid=(82, "1 h 50 min"))


def write_notes(out: Path, est: dict, checks: dict, L: dict, p: dict, template: Path | None,
                stem: str = "cranbrook-gift-box", bw: bool = False, plain: bool = False) -> None:
    import bambu_project as BP
    fil = BP.filament_names(template) if template else []
    name = lambda n: next((x.split(": ", 1)[1] for x in fil if x.startswith(f"{n}: ")), f"filament {n}")
    parts = "\n".join(f"  - **{k}**: filament {v} ({name(v)})" for k, v in FIL.items() if k not in ("tray",))
    colors_line = (f"  Black and white: the box white, every emblem black. Where the K crosses the C a {KEYLINE} mm white\n"
                   f"  line keeps them apart; the tree's crown is white with a black outline. 2 filaments; the black is\n"
                   f"  only in the lid's first 3 layers." if bw else
                   "  The school's colors are navy and green; your nearest spools are the ones above. 4 filaments, so a prime tower.")
    if plain:
        colors_line = ("  One color for the drawing and the words (2 filaments with the white), only in the lid's first 3 "
                       "layers.\n  For navy instead of gold, give both parts filament 8 (Silk blue).")
    text = f"""# Cranbrook keepsake box: print notes

One file, two plates: `{stem}-2-plates.3mf`. Open it in Bambu Studio with **File > Open Project...** (it
carries your X2D settings and filament list). Box outside: {L['Lo']:.0f} x {L['Wo']:.0f} x {L['H'] + p['lid_t']:.0f} mm.

## Plate 1: the tray

- Right side up, no supports. Filament {FIL['tray']} ({name(FIL['tray'])}).
- 0.2 mm layers, Arachne and an **8 mm outer brim** are set on the object (the Taipei tray warped without a brim).
  Check: click the tray, **Others** tab, **Brim type** Outer brim only, **Brim width** 8 mm. Wash the plate with dish
  soap first.
- About {SLICED['tray'][0]} g, {SLICED['tray'][1]} (PrusaSlicer here with Bambu-like speeds; Bambu Studio's number is the real one).

## Plate 2: the lid

- Face down: the {"drawing and the words" if plain else "emblems"} are its first 3 layers (0.6 mm) and the side you see gets the plate's texture. Its three
  fins (its stand) print standing up from its back, no supports: two over the lamp's stand, one along the right
  edge, against the rim, so the well for the remote and cables stays open.
- Every element is its own part, so you can give each any spool (click the part in the **Objects** list, then pick
  the filament):
{parts}
{colors_line}
- 0.2 mm layers and Arachne set on the object (thin bow strings, 0.8 mm).
- About {SLICED['lid'][0]} g, {SLICED['lid'][1]} plus the color changes in the first 3 layers (PrusaSlicer, one color).

## Packing it

1. Put the light into the stand's pocket (as when you use it), then the stand right way up into its pocket in the
   tray, turned so its name faces the left wall: the stand's cable slot then faces the well. Lay the cable down into
   the open slot in the low wall.
2. The remote in its corner stops, the switch box and plug in front of it, the cable coiled on the remote. A sheet of
   tissue paper over them (in the well only) so nothing rattles.
3. The tower on its side in the ribs, dome to the right, the brick shaft up its back toward the back of the box.
   Nothing on top of it: the lid comes down to 0.6 mm over it and holds it.
4. Lid on, the words the right way up as you face the front (the thumb notch). Two of its fins come down onto the
   stand and hold it. Then a strip of tape round the box.
5. Into a sturdy cardboard box about 14 x 12 x 8 inches with 2 inches (5 cm) of bubble wrap or crumpled paper on
   every side. Shake it: if anything moves, add padding.

## Standing the lid up

Take the lid off and stand it on its bottom edge (under KEEP AIMING HIGH) with the three fins behind it: it leans back
{p['fin']['lean']:.0f} degrees like a photo frame, {L['Wo'] * math.cos(math.radians(p['fin']['lean'])):.0f} mm tall
and about 40 mm deep. {"Put it behind the lamp or beside it." if plain else "Put it beside the lamp (in front of it, the tower would hide the CK)."}

## Checks I ran

- Both pieces read back from the file closed, on their plates, inside the bed.
- Nothing starts in the air: {checks['tray'][0]} islands in the tray, {checks['lid'][0]} in the lid; overhang past
  60 degrees: {checks['tray'][1]:.1f} mm2 (tray), {checks['lid'][1]:.1f} mm2 (lid).
- In the 3D model the tower, the stand, the remote, the switch box and the plug don't touch the tray or the lid; the
  lid's underside is 0.6 mm over the tower's highest ledge (about 1 mm over the rest of it) and the fins 0.6 mm
  over the stand. `box-cut-through.png` shows both.
- No spot starts on a layer thinner than a printed line (the Cathedral base's lesson).
- Standing, the lid rests on its bottom edge and the three fins' corners; its weight sits {checks['stand'][0]:.1f} mm
  behind the front edge and at least {checks['stand'][1]:.0f} mm inside the edges of what it stands on, so it won't
  tip from a light touch.

## Not tested

- The lid's fit on the tray (its rim, now 7 mm deep, drops inside the walls with 0.3 mm of room).
- How the lid stands (worked out on the model, not tried).
- The switch box size (about 50 x 17 x 12 mm from your Taipei photo).
- Whether Bambu Studio keeps the object settings (layer height, Arachne, brim).
"""
    (out / "PRINT_NOTES.md").write_text(text)


def tray_only(args) -> None:
    """The tray alone, checked against everything that goes in it and against the lid's shape (its art is inlaid flush,
    so the plain lid has the same shape), written as a one-plate file."""
    import bambu_project as BP
    import taipei101_allen_file as A
    import turkey_scepter as TS
    out = args.out or ROOT / "output" / "cranbrook-gift-box-tray"
    out.mkdir(parents=True, exist_ok=True)
    p = P
    tower, st, txt, d = contents(args.name, args.back)
    L = layout(p, tower)
    box, extra = tray(p, L)
    lid_body, _ = lid(p, L, {})
    assert box.status() == m3d.Error.NoError and not box.is_empty()
    pr = props(p, L, st, txt, extra)
    for k in ("tower", "stand", "puck", "remote", "switch", "plug", "cable"):
        a, b = (pr[k] ^ box).volume(), (pr[k] ^ lid_body).volume()
        print(f"{k}: overlaps the tray {a:.3f} mm3, the lid {b:.3f} mm3")
        assert a < 1e-3 and b < 1e-3, k
    assert (box ^ lid_body).volume() < 1e-3
    TS.COLORS.update(COLORS)
    up = lambda m: m.rotate([-90, 0, 0])
    TS.to_glb({"box": (up(box), "traygray"), "tower": (up(pr["tower"]), "tower"), "stand": (up(pr["stand"]), "standwhite"),
               "puck": (up(pr["puck"]), "light"), "words": (up(pr["words"]), "letters"),
               "remote": (up(pr["remote"]), "remote"), "cable": (up(pr["cable"] + pr["switch"] + pr["plug"]), "cable"),
               **{k: (up(pr[k]), k) for k in ("key_top", "key_r", "key_g", "key_b", "key_w")}}, out / "mockup-open.glb")
    TS.to_glb({"box": (up(box), "traygray")}, out / "mockup-tray.glb")
    if args.no_print_file:
        return
    t = print_parts(box, lid_body, {})["tray"]
    isl, over = G.support_check(t)
    thin = G.thin_starts(t, first=0.2, step=0.2)
    assert not isl and not thin, (isl[:5], thin[:5])
    b = t.bounding_box()
    print(f"tray: {b[3] - b[0]:.1f} x {b[4] - b[1]:.1f} x {b[5] - b[2]:.1f} mm; islands 0, thin starts 0, "
          f"overhang past 60 degrees {over:.1f} mm2")
    path = BP.write_project([dict(name="cranbrook-box-tray", plate=1, settings=TRAY_SETTINGS,
                                  parts=[("tray", t, FIL["tray"])])], ["tray"], out / "cranbrook-box-tray.3mf",
                            args.template)
    A.check(path, {"tray": t}, plates={"tray": 1})
    fil = BP.filament_names(args.template) if args.template else []
    spool = next((x.split(": ", 1)[1] for x in fil if x.startswith(f"{FIL['tray']}: ")), "white")
    how = ("**File > Open Project...** (it carries your X2D settings and filament list)" if args.template else
           "**File > Import > Import 3MF/STL/STEP/SVG/OBJ/AMF...** (no X2D settings in it: made without your project)")
    (out / "PRINT_NOTES.md").write_text(f"""# Cranbrook keepsake box: the tray only

`cranbrook-box-tray.3mf`, one plate. Open it in Bambu Studio with {how}.
The lid has not changed: print it from plate 2 of the file you already have
(`cranbrook-gift-box-archer-solid-2-plates.3mf`).

What changed: the slot in the low wall next to the stand, where the light's cable goes, is open from the top down to
the floor ({p['cable_slot']:.0f} mm wide), so the cable is laid in from above instead of threaded through a hole.

- Right side up, no supports. Filament {FIL['tray']} ({spool}).
- 0.2 mm layers, Arachne and an **8 mm outer brim** are set on the object (the Taipei tray warped without a brim).
  Check: click the tray, **Others** tab, **Brim type** Outer brim only, **Brim width** 8 mm. Wash the plate with dish
  soap first.
- About {SLICED['tray'][0]} g, {SLICED['tray'][1]} (PrusaSlicer here before the slot change, which is tiny; Bambu
  Studio's number is the real one).

## Packing the light and the remote

1. Push the light into the pocket under the stand, face up, as when you use it.
2. The stand right way up into its pocket at the front left, its name toward the left wall: its cable slot then faces
   the well. Lay the cable down into the open slot in the low wall.
3. The remote in its corner stops at the back of the well, the switch box and plug in front of it, the cable coiled on
   the remote, a sheet of tissue paper over them.

## Checked in the 3D model, not tried

- The tower, stand, light, remote, switch box, plug and cable touch neither the tray nor the lid.
- The light: 59.0 mm in the stand's 59.8 mm pocket. The remote: 84.4 x 51.3 mm in stops 86.0 x 52.9 mm.
  The well: 48 mm tall to the lid, a 27.5 mm channel in front of the remote.
- Nothing starts in the air, no thin starts, nothing past 60 degrees.
- Not measured: the switch box (about 50 x 17 x 12 mm from your Taipei photo) and the cable's thickness.
""")
    print("wrote", path)


def main() -> None:
    ap = argparse.ArgumentParser(description="Cranbrook keepsake box")
    ap.add_argument("--out", type=Path, help="default output/cranbrook-gift-box (with --colors bw: ...-bw)")
    ap.add_argument("--colors", choices=("school", "bw"), default="school",
                    help="school: navy, green and gold emblems; bw: a white box with black emblems")
    ap.add_argument("--template", type=Path, help="a Bambu Studio project of Allen's, for his printer and filaments")
    ap.add_argument("--top", default="CRANBROOK KINGSWOOD", help="a line of words over the emblems ('' for none)")
    ap.add_argument("--bottom", default="KEEP AIMING HIGH", help="a line of words under the emblems ('' for none)")
    ap.add_argument("--name", default="CRANBROOK 2006", help="the stand's front words (pictures only)")
    ap.add_argument("--back", default="KEEP AIMING HIGH", help="the stand's back words (pictures only)")
    ap.add_argument("--lid", choices=("emblems", "archer"), default="emblems",
                    help="emblems: the school's name, archer, CK and tree, the motto, a frame; archer: only the archer as "
                         "an outline over the motto (--bottom), in gold (black with --colors bw)")
    ap.add_argument("--archer", choices=("outline", "drawing", "solid"), default="outline",
                    help="with --lid archer: the figure as an outline, an outline with the plaque's creases drawn in, "
                         "or filled with the creases cut out")
    ap.add_argument("--no-print-file", action="store_true")
    ap.add_argument("--tray-only", action="store_true",
                    help="only the tray (plate 1), for a tray change when the lid is already printed or handed over; "
                         "needs none of the emblem photos. Writes output/cranbrook-gift-box-tray/")
    args = ap.parse_args()
    if args.tray_only:
        return tray_only(args)
    bw = args.colors == "bw"
    plain = args.lid == "archer"
    stem = (("cranbrook-gift-box-bw" if bw else "cranbrook-gift-box") + ("-archer" if plain else "") +
            (f"-{args.archer}" if plain and args.archer != "outline" else ""))
    args.out = args.out or ROOT / "output" / stem
    args.out.mkdir(parents=True, exist_ok=True)
    if bw:
        FIL.update(FIL_BW)
        FIL.pop("crown")
        ART_COLOR.update({k: "black" for k in ART_COLOR})
    if plain:                       # one color: gold Silk+ (black in bw) for the line drawing and the words
        one = 5 if bw else 9
        for k in [k for k in FIL if k not in ("tray", "lid")]:
            FIL.pop(k)
        FIL.update(archer=one, motto=one)
        ART_COLOR.update(archer="black" if bw else "gold", motto="black" if bw else "gold")
    p = P
    tower, st, txt, d = contents(args.name, args.back)
    L = layout(p, tower)
    box, extra = tray(p, L)
    art_cs = art_archer(p, L, args.bottom, args.archer) if plain else art(p, L, args.top, args.bottom, KEYLINE if bw else 0.0)
    lid_body, art_parts = lid(p, L, art_cs)
    for k, s in [("tray", box), ("lid", lid_body)] + list(art_parts.items()):
        assert s.status() == m3d.Error.NoError and not s.is_empty(), k
    pr = props(p, L, st, txt, extra)
    lid_all = lid_body + M.batch_boolean(list(art_parts.values()), ADD)
    for k in ("tower", "stand", "puck", "remote", "switch", "plug"):
        print(f"{k}: overlaps the tray {(pr[k] ^ box).volume():.3f} mm3, the lid {(pr[k] ^ lid_all).volume():.3f} mm3")
        assert (pr[k] ^ box).volume() < 1e-3 and (pr[k] ^ lid_all).volume() < 1e-3, k
    lid_tray = (box ^ lid_all).volume()
    print(f"the lid overlaps the tray {lid_tray:.3f} mm3; box outside {L['Lo']:.1f} x {L['Wo']:.1f} x "
          f"{L['H'] + p['lid_t']:.1f} mm")
    assert lid_tray < 1e-3, lid_tray
    import turkey_scepter as TS
    TS.COLORS.update(COLORS)
    up = lambda m: m.rotate([-90, 0, 0])
    art_scene = {k: (up(v), ART_COLOR[k]) for k, v in art_parts.items()}
    TS.to_glb({"box": (up(box), "box"), "lid": (up(lid_body), "lidwhite"), **art_scene}, args.out / "mockup-closed.glb")
    # The lid standing on its own fins as displayed (face to the front, -y), the lamp beside it (in front of it the tower,
    # taller than the lid, hides the CK). Check that it rests on its bottom edge and the fins' front corners, and that
    # its weight sits well inside what it stands on (front to back and side to side).
    lid_all = lid_body + M.batch_boolean(list(art_parts.values()), ADD)
    shown_lid = displayed(lid_all, p, L)
    sb = shown_lid.bounding_box()
    assert abs(sb[2]) < 1e-3, f"the standing lid dips {sb[2]:.3f} mm under the table"
    touch = shown_lid ^ M.cube([400, 400, 0.05]).translate([-200, -200, sb[2]])
    feet = [q.bounding_box() for q in touch.decompose()]
    back = max(f[4] for f in feet)
    vol_c = shown_lid.volume()
    # centre of mass from slices (manifold has no direct call): along y, 1 mm slabs
    ys = np.arange(sb[1], sb[4], 0.5)
    cm = sum((shown_lid ^ M.cube([400, 0.5, 400]).translate([-200, y, -10])).volume() * (y + 0.25) for y in ys) / vol_c
    xs_ = np.arange(sb[0], sb[3], 1.0)
    cmx = sum((shown_lid ^ M.cube([1.0, 400, 400]).translate([x, -200, -10])).volume() * (x + 0.5) for x in xs_) / vol_c
    # What it stands on: the hull of the spots it touches the table with. Its weight must sit inside, well clear of
    # every edge (a tipping edge close to the weight tips over at a light touch).
    pts = np.concatenate([q for q in touch.slice(sb[2] + 0.025).to_polygons()])
    hull = CS.hull_points([tuple(v) for v in pts])
    ring = np.array(hull.to_polygons()[0])
    inside = (hull ^ CS.circle(0.01, 16).translate([cmx, cm])).area() > 0
    seg = lambda a, b, q: np.linalg.norm(q - (a + np.clip(np.dot(q - a, b - a) / np.dot(b - a, b - a), 0, 1) * (b - a)))
    margin = min(seg(ring[i], ring[(i + 1) % len(ring)], np.array([cmx, cm])) for i in range(len(ring)))
    print(f"lid standing: leans {p['fin']['lean']:.0f} degrees, rests on {len(feet)} spots from y 0 to {back:.1f} mm "
          f"behind its front edge; its weight sits {cm:.1f} mm behind and {cmx:+.1f} mm across, {margin:.1f} mm inside "
          f"the nearest edge of what it stands on; {sb[5]:.0f} mm tall, {sb[4]:.0f} mm deep")
    assert inside and margin > 8.0, (inside, margin)
    stand_check = (cm, margin)
    lean = lambda m: displayed(m, p, L).translate([0, 40.0, 0])
    parts_t, extra_t = C.tower(C.H_REF, "2005", True)
    lamp_tower = M.batch_boolean(list(C.place(parts_t, d).values()), ADD)
    shown = {"lid": (up(lean(lid_body)), "lidwhite"),
             **{k: (up(lean(v)), ART_COLOR[k]) for k, v in art_parts.items()},
             **{k: (up(v.translate([L["Lo"] / 2 + 55.0, 25.0, 0])), col) for k, v, col in
                ((("lamp", lamp_tower, "tower"), ("lampstand", st, "standwhite"), ("lampwords", txt, "letters")))}}
    TS.to_glb(shown, args.out / "mockup-display.glb")
    TS.to_glb({"lid": (up(displayed(lid_body, p, L)), "lidwhite"),
               **{k: (up(displayed(v, p, L)), ART_COLOR[k]) for k, v in art_parts.items()}}, args.out / "mockup-lid.glb")
    # Open, the tray shown gray so the white pieces in it read (it prints in whatever spool Allen picks).
    opened = {"box": (up(box), "traygray"), "tower": (up(pr["tower"]), "tower"), "stand": (up(pr["stand"]), "standwhite"),
              "puck": (up(pr["puck"]), "light"),
              "words": (up(pr["words"]), "letters"), "remote": (up(pr["remote"]), "remote"),
              "cable": (up(pr["cable"] + pr["switch"] + pr["plug"]), "cable"),
              **{k: (up(pr[k]), k) for k in ("key_top", "key_r", "key_g", "key_b", "key_w")}}
    TS.to_glb(opened, args.out / "mockup-open.glb")
    if args.no_print_file:
        return
    pp = print_parts(box, lid_body, art_parts)
    est, checks = {}, {}
    for label, s in (("tray", pp["tray"]), ("lid", pp["lid"] + M.batch_boolean([pp[k] for k in art_parts], ADD))):
        b = s.bounding_box()
        g, h = TS.estimate(s, layer=0.2, infill=0.15)
        est[label] = (g, h)
        isl, over = G.support_check(s)
        thin = G.thin_starts(s, first=0.2, step=0.2)      # spots over layers thinner than a line (the Cathedral base)
        assert not isl and not thin, (label, isl[:5], thin[:5])
        checks[label] = (len(isl), over)
        print(f"{label}: {b[3] - b[0]:.1f} x {b[4] - b[1]:.1f} x {b[5] - b[2]:.1f} mm, about {g:.0f} g, {h:.1f} h (my guess); "
              f"islands {isl[:5]}, thin starts {thin[:5]}, overhang {over:.1f} mm2")
    checks["stand"] = stand_check
    path = write_print_file(pp, args.out, args.template, stem)
    write_notes(args.out, est, checks, L, p, args.template, stem, bw, plain)
    print("wrote", path)


if __name__ == "__main__":
    main()
