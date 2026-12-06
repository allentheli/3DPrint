"""Cranbrook keepsake box (Allen, 2026-12-05): a box to ship the Cranbrook tower lamp "safely to them across the country",
that they keep; on the lid "the archer on one side and the kingswood crowned tree on the other and the letter C overlap
with K in the middle", so it "can be displayed nicely" (standing behind the lamp, like the Taipei 101 lid).

The box holds every piece still; a cardboard box with 5 cm of padding round it takes the knocks in the mail.

- The tower lies on its side (face -2 down, the chimney toward the back), out of the stand, so a drop can't lever it in
  its socket. Five ribs from the floor hold its sides, each notched to the tower's own outline 0.6 mm clear, at heights
  that miss the windows; the last sits just above the stone ledge, notched to the narrower top stage, so the ledge
  can't pass it: with the left wall at the foot the tower can't slide more than about 1.7 mm either way. Five matching
  ribs under the lid come down over its top. Nothing touches the dome.
- The stand lies right way up in a pocket at the front left, the light already in its own pocket under it (a tested fit),
  the cable out of its slot toward the well (so the stand is turned: its name faces the left wall). Four posts under
  the lid stop 0.6 mm over the stand's top corners, so it can't jump.
- The well at the front right: the remote (Allen measured it: 84.4 x 51.3 x 6.4 mm) in four corner stops at the back,
  the switch box and the plug in front of it, the cable coiled over the remote. Some tissue paper on top for the mail.
- A full-height wall between the front row and the tower, so nothing loose reaches the tower.
- The floor is an open brick-bond lattice like the tower's brickwork, with a 10 mm solid border, solid corners and a
  brim (the Taipei tray's lesson: it warped without them).
- The lid: solid, its emblems inlaid flush (it prints face down, so they are its first 0.6 mm on the plate): the archer
  medallion left, CK in the middle, the Kingswood tree medallion right, the motto under them, a gold frame line. Each
  element is its own part so Allen can give it any spool (school colors: the C and the archer navy, the K and the tree
  green, the crown, rings and frame gold). How the emblems were traced: `cranbrook_emblems.py`.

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
    wall=1.6, floor=1.2, lid_t=1.4, corner=4.0,
    clear=0.6,                   # round the tower in the rib notches (floor and lid)
    stand_clear=0.8,             # round the stand in its pocket
    foot_room=2.1, dome_room=2.0,   # past the tower's hidden foot (0.6 mm past the lid's rim, which stops it) and the dome
    side_room=4.0,               # each side of the tower to the walls: the ribs' arms
    top_room=1.2,                # over the tower to the lid
    rib_t=1.6, lid_rib_depth=14.0,
    low_wall=14.0,               # between the stand and the well
    cable_notch=(6.0, 5.0),      # in the low wall, where the light's cable leaves the stand: width, height
    rim_h=4.0, rim_t=1.2, rim_gap=0.3,
    floor_border=10.0, corner_brace=30.0,
    brick=(12.0, 4.4, 1.6),      # floor lattice: opening length, opening height, mortar line
    post=6.0, post_at=33.0,      # lid posts over the stand's corners: size, from the stand's middle
    inlay=0.6,
    remote=(84.4, 51.3, 6.4), remote_stop=(1.2, 9.0, 4.0), remote_clear=0.8,
    notch=(12.0, 3.5),           # thumb notch in the front wall
    # The lid's art (mm): medallions across, CK height, frame line inset and width, words' height.
    medal=54.0, ck=50.0, frame=(4.0, 1.0), title_h=7.0, words_h=6.0, ring=1.4,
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


def tray(p: dict, L: dict) -> tuple[M, dict]:
    Li, Wi, fl, w, H = L["Li"], L["Wi"], p["floor"], p["wall"], L["H"]
    outer = G.rounded_rect(L["Lo"], L["Wo"], p["corner"]).translate([Li / 2, Wi / 2])
    inner = outer.offset(-w, ROUND, circular_segments=48)
    walls = (outer - inner).extrude(H)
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
    # The low wall between the stand's pocket and the well, with a notch at the floor for the light's cable.
    sw = L["pocket"]
    cw, ch = p["cable_notch"]
    low = M.cube([w, sw + 0.25, fl + p["low_wall"]]).translate([sw, -0.25, 0]) - \
        M.cube([w + 2, cw, ch]).translate([sw - 1, L["stand_c"][1] - cw / 2, fl])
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


def lid(p: dict, L: dict, art_cs: dict[str, CS]) -> tuple[M, dict[str, M]]:
    """(lid body, {art part: solid}) in place on the tray."""
    Li, Wi, w, t, H = L["Li"], L["Wi"], p["wall"], p["lid_t"], L["H"]
    outer = G.rounded_rect(L["Lo"], L["Wo"], p["corner"]).translate([Li / 2, Wi / 2])
    plate = outer.extrude(t).translate([0, 0, H])
    rim_o = outer.offset(-(w + p["rim_gap"]), ROUND)
    rim = (rim_o - rim_o.offset(-p["rim_t"], ROUND)).extrude(p["rim_h"] + 0.01).translate([0, 0, H - p["rim_h"]])
    # The rim steps over the divider's ends.
    g = p["rim_gap"]
    rim = rim - M.cube([Li + 10, w + 2 * g, p["rim_h"] + 1]).translate([-5, L["div_y"] - g, H - p["rim_h"] - 0.5])
    # Ribs down over the tower's top, notched to its outline swept straight down, and posts over the stand's corners.
    c, depth = p["clear"], p["lid_rib_depth"]
    y0, y1 = L["div_y"] + w + g + 0.2, Wi - g
    ribs = []
    for h in RIB_AT:
        x = L["ground_x"] + h
        prof = section(L["lying"], x, p["rib_t"] / 2 + 0.5).offset(c, ROUND)
        notch = (prof + prof.translate([100, 0])).hull()
        rib = M.cube([p["rib_t"], y1 - y0, depth + 0.01]).translate([x - p["rib_t"] / 2, y0, H - depth])
        ribs.append(rib - along_x(notch, x - p["rib_t"], x + p["rib_t"]))
    sx, sy = L["stand_c"]
    z_post = p["floor"] + C.STAND["h"] + c
    posts = [G.rounded_rect(p["post"], p["post"], 1.0).extrude(H - z_post + 0.01).translate([sx + i * p["post_at"], sy + j * p["post_at"], z_post])
             for i in (-1, 1) for j in (-1, 1)]
    body = M.batch_boolean([plate, rim] + ribs + posts, ADD)
    parts = {}
    z_art = H + t - p["inlay"]
    for k, cs in art_cs.items():
        s = cs.translate([Li / 2, Wi / 2]) ^ outer
        parts[k] = s.extrude(p["inlay"] + 0.01).translate([0, 0, z_art]) ^ plate
    body = body - M.batch_boolean(list(parts.values()), ADD)
    return body, parts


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


def write_notes(out: Path, est: dict, checks: dict, L: dict, p: dict, template: Path | None,
                stem: str = "cranbrook-gift-box", bw: bool = False) -> None:
    import bambu_project as BP
    fil = BP.filament_names(template) if template else []
    name = lambda n: next((x.split(": ", 1)[1] for x in fil if x.startswith(f"{n}: ")), f"filament {n}")
    parts = "\n".join(f"  - **{k}**: filament {v} ({name(v)})" for k, v in FIL.items() if k not in ("tray",))
    colors_line = (f"  Black and white: the box white, every emblem black. Where the K crosses the C a {KEYLINE} mm white\n"
                   f"  line keeps them apart; the tree's crown is white with a black outline. 2 filaments; the black is\n"
                   f"  only in the lid's first 3 layers." if bw else
                   "  The school's colors are navy and green; your nearest spools are the ones above. 4 filaments, so a prime tower.")
    text = f"""# Cranbrook keepsake box: print notes

One file, two plates: `{stem}-2-plates.3mf`. Open it in Bambu Studio with **File > Open Project...** (it
carries your X2D settings and filament list). Box outside: {L['Lo']:.0f} x {L['Wo']:.0f} x {L['H'] + p['lid_t']:.0f} mm.

## Plate 1: the tray

- Right side up, no supports. Filament {FIL['tray']} ({name(FIL['tray'])}).
- 0.2 mm layers, Arachne and an **8 mm outer brim** are set on the object (the Taipei tray warped without a brim).
  Check: click the tray, **Others** tab, **Brim type** Outer brim only, **Brim width** 8 mm. Wash the plate with dish
  soap first.
- About {est['tray'][0]:.0f} g, {est['tray'][1]:.1f} h (my guess; Bambu Studio's number is the real one).

## Plate 2: the lid

- Face down: the emblems are its first 3 layers (0.6 mm) and the side you see gets the plate's texture.
- Every element is its own part, so you can give each any spool (click the part in the **Objects** list, then pick
  the filament):
{parts}
{colors_line}
- 0.2 mm layers and Arachne set on the object (thin bow strings, 0.8 mm).
- About {est['lid'][0]:.0f} g, {est['lid'][1]:.1f} h plus the color changes in the first 3 layers (my guess).

## Packing it

1. Put the light into the stand's pocket (as when you use it), then the stand right way up into its pocket in the
   tray, turned so its name faces the left wall: the cable slot then faces the well, and the cable goes out through
   the notch in the low wall.
2. The remote in its corner stops, the switch box and plug in front of it, the cable coiled on the remote. A sheet of
   tissue paper on top so nothing rattles.
3. The tower on its side in the ribs, dome to the right, the brick shaft up its back toward the back of the box.
4. Lid on, then a strip of tape round the box.
5. Into a sturdy cardboard box about 14 x 12 x 8 inches with 2 inches (5 cm) of bubble wrap or crumpled paper on
   every side. Shake it: if anything moves, add padding.

## Checks I ran

- Both pieces read back from the file closed, on their plates, inside the bed.
- Nothing starts in the air: {checks['tray'][0]} islands in the tray, {checks['lid'][0]} in the lid; overhang past
  60 degrees: {checks['tray'][1]:.1f} mm2 (tray), {checks['lid'][1]:.1f} mm2 (lid).
- In the 3D model the tower, the stand, the remote, the switch box and the plug don't touch the tray or the lid.

## Not tested

- The lid's fit on the tray (its rim drops inside the walls with 0.3 mm of room).
- The switch box size (about 50 x 17 x 12 mm from your Taipei photo).
- Whether Bambu Studio keeps the object settings (layer height, Arachne, brim).
"""
    (out / "PRINT_NOTES.md").write_text(text)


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
    ap.add_argument("--no-print-file", action="store_true")
    args = ap.parse_args()
    bw = args.colors == "bw"
    stem = "cranbrook-gift-box-bw" if bw else "cranbrook-gift-box"
    args.out = args.out or ROOT / "output" / stem
    args.out.mkdir(parents=True, exist_ok=True)
    if bw:
        FIL.update(FIL_BW)
        FIL.pop("crown")
        ART_COLOR.update({k: "black" for k in ART_COLOR})
    p = P
    tower, st, txt, d = contents(args.name, args.back)
    L = layout(p, tower)
    box, extra = tray(p, L)
    art_cs = art(p, L, args.top, args.bottom, KEYLINE if bw else 0.0)
    lid_body, art_parts = lid(p, L, art_cs)
    for k, s in [("tray", box), ("lid", lid_body)] + list(art_parts.items()):
        assert s.status() == m3d.Error.NoError and not s.is_empty(), k
    pr = props(p, L, st, txt, extra)
    lid_all = lid_body + M.batch_boolean(list(art_parts.values()), ADD)
    for k in ("tower", "stand", "puck", "remote", "switch", "plug"):
        print(f"{k}: overlaps the tray {(pr[k] ^ box).volume():.3f} mm3, the lid {(pr[k] ^ lid_all).volume():.3f} mm3")
        assert (pr[k] ^ box).volume() < 1e-3 and (pr[k] ^ lid_all).volume() < 1e-3, k
    print(f"box outside {L['Lo']:.1f} x {L['Wo']:.1f} x {L['H'] + p['lid_t']:.1f} mm")
    import turkey_scepter as TS
    TS.COLORS.update(COLORS)
    up = lambda m: m.rotate([-90, 0, 0])
    art_scene = {k: (up(v), ART_COLOR[k]) for k, v in art_parts.items()}
    TS.to_glb({"box": (up(box), "box"), "lid": (up(lid_body), "lidwhite"), **art_scene}, args.out / "mockup-closed.glb")
    # The lid standing as displayed, its face to the front (its back edge up), the lamp beside it (in front of it the
    # tower, taller than the lid, hides the CK).
    lb = lid_body.bounding_box()
    stand_up = lambda m, tilt=0.0: m.translate([-(lb[0] + lb[3]) / 2, -(lb[1] + lb[4]) / 2, -(L["H"] + p["lid_t"])]) \
        .rotate([90 - tilt, 0, 0])
    TS.to_glb({"lid": (up(stand_up(lid_body)), "lidwhite"), **{k: (up(stand_up(v)), ART_COLOR[k]) for k, v in art_parts.items()}},
              args.out / "mockup-lid.glb")
    tilt = 12.0
    lean = lambda m: stand_up(m, tilt).translate([0, 70.0, L["Wo"] / 2 * math.cos(math.radians(tilt))])
    easel = M.hull(M.batch_boolean([M.cube([60, 1, 1]).translate([-30, 70 + L["Wo"] / 2 * math.sin(math.radians(tilt)) + 2, 0]),
                                    M.cube([60, 1, 1]).translate([-30, 70 + 22, 0]),
                                    M.cube([60, 1, 1]).translate([-30, 70 + 0.4 * L["Wo"] * math.sin(math.radians(tilt)) + 2,
                                                                  0.8 * L["Wo"] / 2 * math.cos(math.radians(tilt))])], ADD))
    parts_t, extra_t = C.tower(C.H_REF, "2005", True)
    lamp_tower = M.batch_boolean(list(C.place(parts_t, d).values()), ADD)
    shown = {"lid": (up(lean(lid_body)), "lidwhite"), "easel": (up(easel), "remote"),
             **{k: (up(lean(v)), ART_COLOR[k]) for k, v in art_parts.items()},
             **{k: (up(v.translate([L["Lo"] / 2 + 55.0, 25.0, 0])), col) for k, v, col in
                ((("lamp", lamp_tower, "tower"), ("lampstand", st, "standwhite"), ("lampwords", txt, "letters")))}}
    TS.to_glb(shown, args.out / "mockup-display.glb")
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
        checks[label] = (len(isl), over)
        print(f"{label}: {b[3] - b[0]:.1f} x {b[4] - b[1]:.1f} x {b[5] - b[2]:.1f} mm, about {g:.0f} g, {h:.1f} h (my guess); "
              f"islands {isl[:5]}, overhang {over:.1f} mm2")
    path = write_print_file(pp, args.out, args.template, stem)
    write_notes(args.out, est, checks, L, p, args.template, stem, bw)
    print("wrote", path)


if __name__ == "__main__":
    main()
