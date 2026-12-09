"""Pop lids: fidget toys that look like the top of a disposable cup lid, with buttons that click down and stay down
(Allen, 2026-12-08: "a fidget toy, like the top of a disposable cup lid that has those parts that you can press
down/pop, and use mechanism similar to this toy. come up with a few design that would be fun for kids"; he sent a
picture of a soda lid, COLA / DIET / OTHER / RB round a straw slot, and Starnest Engineering's "Infinite Bubble Wrap
Fidget Toy" from MakerWorld).

The click (studied on that toy; its file is under MakerWorld's Standard license: kept in the scratchpad, nothing of
it copied, so these are for Allen's own printing): every button is a little spool printed in place in a round hole.
Round its middle runs a small ridge; inside the lid, either side of the hole, a thin bar crosses a hidden slot. The
bars sit 0.17 mm inside the ridge's reach, so the ridge has to spring them apart to get past: click. A button
prints up (4 mm proud of the face, its foot flush with the back); pressed, it sits flush with the face and stands
4 mm out of the back; press it from the back to pop it up again. Between clicks a button is loose by about 2 mm (the
bars ride in the spool's neck), as on the toy. The sizes that make the click are the toy's, measured: 12 mm button
in a 12.4 mm hole, neck 9.5, ridge 10.84, bars 1.8 x 1.3 mm and 11 mm long, lid 12.5 mm thick.

Designs (`--designs`, default all): `soda` (the lid in his picture: four words, a straw button), `smiley` (eyes
that wink, a smile that pops), `ladybug` (seven spots), `cookie` (chocolate chips, a bite gone), `clock` (twelve
numbered buttons round a straw button), `test` (two buttons in a small pill, to try the click before a lid), and
`soda-cup` (Allen, 2026-12-09: "a soda lid that would fit on an actual size of a cup"): the soda lid sized for a real
cup (`--cup <mm across the top> --cup-rim <mm rolled edge>`). The back has to stay on the plate (the buttons start
there), so the cup's rim goes into a channel cut up into the back under the lid's raised rim, as on a real lid: a
45-degree roof (no supports), a wall outside the rim with six snap bumps that catch under the rolled edge, and the
middle of the lid sitting about 4.6 mm down inside the cup. `pop-cup-ring.3mf` is only that edge, to try on the cup.

    python -I tools/pop_lid.py [--designs soda smiley ...] [--pictures] [--template <his X2D .3mf>] [--out output/pop-lid]

writes output/pop-lid/<design>/: `pop-<design>.3mf` (as it prints: back on the plate, every button up, one object
whose parts are the lid, the buttons and the second-color details), `mockup.glb` (some buttons pressed) and, with
`--pictures`, `<design>.png`; output/pop-lid/: `designs.png` (all of them), `how-it-clicks.png` (the test piece cut
open) and `PRINT_NOTES.md`.
"""

from __future__ import annotations

import argparse
import math
import subprocess
import sys
from pathlib import Path

import cv2
import manifold3d as m3d
import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Point, Polygon
from shapely.geometry import box as sbox
from shapely import affinity
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import bambu_project as BP  # noqa: E402

M, CS = m3d.Manifold, m3d.CrossSection
ROUND = m3d.JoinType.Round
SEG = 128
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"

P = dict(
    thick=12.5,                          # the lid's body, back to face
    proud=4.0,                           # a button up stands this far above the face; pressed, as far out of the back
    cap_r=5.98, foot_round=2.0, top_round=2.5,   # button; the rounded foot keeps its first layers clear of the hole
    hole_r=6.2, hole_chamfer=0.75,       # hole through the lid; a 45-degree edge at the face
    neck_r=4.75, cone_from=2.45, cone_to=3.95,  # the spool's neck, and where it widens to the caps (from the middle)
    ridge_r=5.42, ridge_half=0.7,        # the click ridge round the middle of the neck
    bar_at=6.16, bar_w=1.82, bar_h=1.32, bar_chamfer=0.375, bar_len=11.0,   # spring bars (inner face 5.25 from the axis)
    slot_in=4.6, slot_out=7.63, slot_h=2.4,     # the hidden slot each bar crosses, at half the lid's thickness
    wall=1.2,                            # least plastic between two buttons' slots (the toy has 1.0)
    edge=1.5,                            # least plastic between a slot and the lid's edge
    lip=1.5, lip_h=2.4,                  # round lids: a lip at the back like a cup lid's, joined by a 45-degree slope
    rim_w=3.5, rim_h=3.5,                # round lids: the raised rim round the face (half-round top)
    raised=0.6, inlay=0.6,               # second-color details: raised on the face, or let in flush
    text=5.0,                            # height of the words on the soda lid
    # the soda lid that goes on a real cup (`soda-cup`): the cup's rim sits in a channel under the lid's raised rim
    cup_d=90.0, cup_rim=3.0,             # the cup: across the top outside edge to outside edge; its rolled edge's thickness
    cup_clear=0.25,                      # room between the rim and the channel's outer wall, each side
    cup_skirt=2.4,                       # the wall outside the cup's rim
    cup_inside=1.0, cup_lean=1.2,        # room inside the rim; the part inside the cup narrows this much toward the back
    cup_bead=0.4, cup_play=0.3,          # snap bumps reach this far under the rolled edge; up-and-down play once on
    cup_bumps=6, cup_bump_deg=24.0,      # bumps, not a full ring: the cup's rim can give between them
    cup_lead=0.6,                        # 45-degree lead-in at the channel's mouth
)

COLORS = {"white": "#F3F1EA", "red": "#D5322B", "black": "#1B1B1B", "yellow": "#F7C92B", "tan": "#D9A968",
          "brown": "#5A341E", "blue": "#2F6FD0", "light blue": "#58B6E8", "cut": "#8FA3B5", "kraft": "#C8A26E"}


# ------------------------------------------------------------------ shapes

def revolve(points: list[tuple[float, float]]) -> M:
    """Revolve an (r, z) outline round the z axis."""
    cs = CS([points], m3d.FillRule.Positive)
    if cs.area() < 1e-6:
        cs = CS([points[::-1]], m3d.FillRule.Positive)
    return M.revolve(cs, SEG)


def union(items: list[M]) -> M:
    return M.batch_boolean(items, m3d.OpType.Add) if items else M()


def button(p: dict = P, cross: bool = False) -> M:
    """One button as it prints: axis z, foot on the plate at z = 0, top at thick + proud."""
    H = p["thick"] + p["proud"]
    c, R, rf, rt, n = H / 2, p["cap_r"], p["foot_round"], p["top_round"], p["neck_r"]
    q = [(0.0, 0.0)]
    q += [(R - rf + rf * math.sin(a), rf - rf * math.cos(a)) for a in np.linspace(0, math.pi / 2, 9)]
    q += [(R, c - p["cone_to"]), (n, c - p["cone_from"])]
    q += [(n + (p["ridge_r"] - n) * math.sin(t), c - p["ridge_half"] * math.cos(t)) for t in np.linspace(0, math.pi, 15)]
    q += [(n, c + p["cone_from"]), (R, c + p["cone_to"])]
    q += [(R - rt + rt * math.cos(a), H - rt + rt * math.sin(a)) for a in np.linspace(0, math.pi / 2, 9)]
    q += [(0.0, H)]
    b = revolve(q)
    if cross:                                               # the straw slot's cross, cut into the flat of the top
        arm = M.cube([2 * (R - rt) - 0.6, 0.9, 1.0], True).translate([0, 0, H])
        b -= arm + arm.rotate([0, 0, 90])
    return b


def socket(p: dict = P) -> tuple[M, M]:
    """What one button needs from the lid, at the origin, bars along y: (what to cut away, the two bars to add back)."""
    T, ch = p["thick"], p["hole_chamfer"]
    cut = M.cylinder(T + 2, p["hole_r"], p["hole_r"], SEG).translate([0, 0, -1])
    cut += M.cylinder(ch + 6, p["hole_r"], p["hole_r"] + ch + 6, SEG).translate([0, 0, T - ch])
    w, h, k, L = p["bar_w"], p["bar_h"], p["bar_chamfer"], p["bar_len"]
    octagon = CS([[(-w / 2 + k, -h / 2), (w / 2 - k, -h / 2), (w / 2, -h / 2 + k), (w / 2, h / 2 - k),
                   (w / 2 - k, h / 2), (-w / 2 + k, h / 2), (-w / 2, h / 2 - k), (-w / 2, -h / 2 + k)]])
    bar = M.extrude(octagon, L + 1.0).rotate([90, 0, 0]).translate([0, (L + 1.0) / 2, T / 2])
    bars = M()
    for s in (1, -1):
        slot = M.cube([p["slot_out"] - p["slot_in"], L, p["slot_h"]], True)
        cut += slot.translate([s * (p["slot_out"] + p["slot_in"]) / 2, 0, T / 2])
        bars += bar.translate([s * p["bar_at"], 0, 0])
    return cut, bars


def footprint(x: float, y: float, angle: float, p: dict = P):
    """Where a button's hole and slots are, seen from above (shapely)."""
    f = unary_union([sbox(-p["slot_out"], -p["bar_len"] / 2, p["slot_out"], p["bar_len"] / 2),
                     Point(0, 0).buffer(p["hole_r"] + p["hole_chamfer"], 64)])
    return affinity.translate(affinity.rotate(f, angle, origin=(0, 0)), x, y)


def lid_body(R: float, p: dict = P) -> M:
    """A round cup lid: lip at the back, 45-degree slope to the skirt, half-round rim round the flat face."""
    T, ro, rr = p["thick"], R - p["lip"], p["rim_w"] / 2
    q = [(0, 0), (R - 0.6, 0), (R, 0.6), (R, p["lip_h"]), (ro, p["lip_h"] + p["lip"])]
    q += [(ro - rr + rr * math.cos(a), T + p["rim_h"] - rr + rr * math.sin(a)) for a in np.linspace(0, math.pi, 17)]
    q += [(ro - p["rim_w"], T), (0, T)]
    return revolve(q)


def cup_fit(p: dict = P) -> dict:
    """Where everything sits for a lid that goes on a cup, heights from the lid's back (the plate). The rolled edge is
    taken as round, `cup_rim` across. Pushed on, it passes the snap bumps and rests against the 45-degree roof of the
    channel on its outer side; the bumps then sit under it with `cup_play` to spare."""
    D, t = p["cup_d"], p["cup_rim"]
    ri = D / 2 + p["cup_clear"]                                   # channel's outer wall
    R = ri + p["cup_skirt"]                                       # the lid's edge
    rg = D / 2 - t - p["cup_inside"]                              # channel's inner wall at the top
    reach = p["cup_bead"] + p["cup_clear"]                        # a bump stands this far out of the outer wall
    z0 = p["cup_lead"] + 0.4                                      # bump: 45 degrees up to its tip, 0.2 flat, 45 back
    z1, z2, z3 = z0 + reach, z0 + reach + 0.2, z0 + 2 * reach + 0.2
    zc = (z1 + z2) / 2 + math.sqrt((t / 2) ** 2 - (t / 2 - p["cup_bead"]) ** 2) + p["cup_play"]   # the roll's middle
    zw = zc - (p["cup_clear"] + t / 2) + t / 2 * math.sqrt(2)     # where the roof starts on the outer wall
    apex = ((ri + rg) / 2, zw + (ri - rg) / 2)
    assert zw >= z3 and apex[1] <= p["thick"] - 2.0, (zw, z3, apex)
    return dict(D=D, t=t, ri=ri, R=R, rg=rg, rg0=rg - p["cup_lean"], tip=ri - reach, z=(z0, z1, z2, z3), zc=zc, zw=zw,
                apex=apex, in_cup=round(zc + t / 2, 2))


def cup_lid_body(p: dict = P) -> M:
    """The round lid for a cup: the part inside the cup, the channel for the rim with its 45-degree roof (no
    supports), the wall outside the rim with its snap bumps, and the half-round rim on the face over the channel."""
    c, T, rr = cup_fit(p), p["thick"], p["rim_w"] / 2
    R, ri, L = c["R"], c["ri"], p["cup_lead"]
    q = [(0, 0), (c["rg0"], 0), (c["rg"], c["zw"]), c["apex"], (ri, c["zw"]), (ri, L), (ri + L, 0), (R - 0.4, 0), (R, 0.4)]
    q += [(R - rr + rr * math.cos(a), T + p["rim_h"] - rr + rr * math.sin(a)) for a in np.linspace(0, math.pi, 17)]
    q += [(R - p["rim_w"], T), (0, T)]
    z0, z1, z2, z3 = c["z"]
    bump = CS([[(ri + 0.05, z0), (ri + 0.05, z3), (c["tip"], z2), (c["tip"], z1)]], m3d.FillRule.Positive)
    if bump.area() < 1e-6:
        bump = CS([[(ri + 0.05, z0), (c["tip"], z1), (c["tip"], z2), (ri + 0.05, z3)]], m3d.FillRule.Positive)
    seg = M.revolve(bump, SEG, p["cup_bump_deg"]).rotate([0, 0, -p["cup_bump_deg"] / 2])
    return revolve(q) + union([seg.rotate([0, 0, k * 360.0 / p["cup_bumps"]]) for k in range(p["cup_bumps"])])


def cup_model(p: dict = P, height: float = 48.0, wall: float = 0.7, slope_deg: float = 6.0) -> M:
    """A stand-in cup for the pictures and the fit check: a thin sloping wall with a round rolled edge, placed where
    it sits in the lid (the lid's back at z = 0)."""
    c = cup_fit(p)
    D, t, zc = c["D"], c["t"], c["zc"]
    r_in, dr = D / 2 - t, height * math.tan(math.radians(slope_deg))
    side = [(r_in, zc), (r_in + wall, zc), (r_in + wall - dr, zc - height), (r_in - dr, zc - height)]
    roll = [(D / 2 - t / 2 + t / 2 * math.cos(a), zc + t / 2 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    floor = M.cylinder(wall, r_in + wall - dr, r_in + wall - dr, SEG).translate([0, 0, zc - height])
    return revolve(side) + revolve(roll) + floor


def cup_ring(p: dict = P) -> M:
    """Only the lid's edge, to try on the cup before printing a whole lid: the channel, its roof and the snap bumps."""
    c = cup_fit(p)
    keep = M.cylinder(c["apex"][1] + 1.6, c["R"] + 1, c["R"] + 1, SEG) - M.cylinder(40, c["rg0"] - 2.5, c["rg0"] - 2.5, SEG).translate([0, 0, -1])
    return cup_lid_body(p) ^ keep


def cup_checks(p: dict = P) -> dict:
    """The lid's body against the stand-in cup: seated without overlap, held by the bumps, room all round."""
    c, lid, cup = cup_fit(p), cup_lid_body(p), cup_model(p)
    seated = (lid ^ cup).volume()
    lifted = (lid ^ cup.translate([0, 0, -(p["cup_play"] + 0.4)])).volume()       # the lid 0.7 mm up: the bumps bite
    out = dict(lid_d=round(2 * c["R"], 1), in_cup=c["in_cup"], seated_overlap=round(seated, 3), lifted_overlap=round(lifted, 2),
               room_outside=p["cup_clear"], room_inside=p["cup_inside"], bump_reach=p["cup_bead"],
               roof_top=round(c["apex"][1], 2), plug_d=round(2 * c["rg0"], 1))
    assert seated < 0.05 and lifted > 0.2, out
    return out


def slab(outline: CS, p: dict = P, chamfer: float = 0.6, top_round: float = 2.0, step: float = 0.1) -> M:
    """Any outline as a lid without a rim: 45-degree edge at the back, rounded edge at the face (0.1 mm steps)."""
    T, layers, lap = p["thick"], [], 0.01                                  # layers overlap a hair, so they join
    for i in range(round(chamfer / step)):
        layers.append(M.extrude(outline.offset(-(chamfer - (i + 0.5) * step), ROUND, circular_segments=SEG), step + lap)
                      .translate([0, 0, i * step]))
    layers.append(M.extrude(outline, T - chamfer - top_round).translate([0, 0, chamfer]))
    for i in range(round(top_round / step)):
        h = (i + 0.5) * step
        layers.append(M.extrude(outline.offset(-(top_round - math.sqrt(top_round ** 2 - h ** 2)), ROUND,
                                               circular_segments=SEG), step + lap).translate([0, 0, T - top_round + i * step - lap]))
    return union(layers)


def text_shape(text: str, height: float, font: str = FONT) -> CS:
    """The text as a shape, `height` mm from its lowest to its highest ink, centred on the origin (drawn large, traced)."""
    f = ImageFont.truetype(font, 400)
    l, t, r, b = f.getbbox(text)
    img = Image.new("L", (r - l + 40, b - t + 40), 0)
    ImageDraw.Draw(img).text((20 - l, 20 - t), text, fill=255, font=f)
    mask = (np.asarray(img) > 127).astype(np.uint8)
    contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)
    ys, xs = np.nonzero(mask)
    k = height / (ys.max() - ys.min() + 1)
    cx, cy = (xs.max() + xs.min()) / 2, (ys.max() + ys.min()) / 2
    polys = [np.stack([(c[:, 0, 0] - cx) * k, -(c[:, 0, 1] - cy) * k], 1) for c in contours if len(c) >= 3]
    return CS(polys, m3d.FillRule.EvenOdd).simplify(0.01)


def circle(r: float, x: float = 0.0, y: float = 0.0) -> CS:
    return CS.circle(r, SEG).translate([x, y])


def ring(r_out: float, r_in: float, x: float = 0.0, y: float = 0.0) -> CS:
    return circle(r_out, x, y) - circle(r_in, x, y)


def pill(length: float, width: float) -> CS:
    """A rounded bar along x, centred."""
    return CS.square([length - width, 1e-3], True).offset(width / 2, ROUND, circular_segments=SEG)


def polar(r: float, deg: float) -> tuple[float, float]:
    return r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg))


def to_shapely(cs: CS):
    return unary_union([Polygon(q) for q in cs.to_polygons() if len(q) >= 3 and Polygon(q).area > 0]) \
        if all(_ccw(q) for q in cs.to_polygons()) else _with_holes(cs)


def _ccw(q) -> bool:
    q = np.asarray(q)
    return float(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])) > 0


def _with_holes(cs: CS):
    outer = unary_union([Polygon(q) for q in cs.to_polygons() if _ccw(q)])
    holes = unary_union([Polygon(q) for q in cs.to_polygons() if not _ccw(q)])
    return outer.difference(holes)


# ------------------------------------------------------------------ designs
# A design gives: body (the lid before the buttons' holes), outline (what the slots must stay inside), spots
# [(x, y, kind)] with kind "" or "cross" (optionally a 4th value: the bars' angle), raised {color: CS on the face},
# inlay {color: CS let into the face}, split {color: region of the body in another color}, colors, pressed.

def soda(p: dict = P, cup: bool = False) -> dict:
    """The lid in Allen's picture. With `cup`, sized to go on a real cup (`cup_d`, `cup_rim`): everything on the face
    is laid out for a 38 mm clear face and grows with the lid."""
    if cup:
        c = cup_fit(p)
        R, rim_in, edge = c["R"], c["R"] - p["rim_w"], c["rg0"]
        k = rim_in / 38.0
        assert k >= 0.97, f"a {p['cup_d']:g} mm cup is too small for the soda lid's five buttons"
        body, title = cup_lid_body(p), f"Soda lid for a {p['cup_d']:g} mm cup"
    else:
        R, k = 43.0, 1.0
        rim_in, edge = R - p["lip"] - p["rim_w"], R - p["lip"]
        body, title = lid_body(R, p), "Soda lid"
    spots = [(-21.0 * k, 1.0 * k, ""), (21.0 * k, 1.0 * k, ""), (-13.5 * k, -19.5 * k, ""), (13.5 * k, -19.5 * k, ""),
             (0.0, 0.0, "cross")]
    h = p["text"] * k
    words = [("COLA", -21.5, 11.8), ("OTHER", 21.5, 11.8), ("DIET", -16.0, -9.2), ("RB", 15.5, -9.2)]
    art = CS()
    for w, x, y in words:
        art += text_shape(w, h).translate([x * k, y * k + (k - 1) * 2.0])
    art += ring(9.3, 8.3)                                                    # the straw slot's ring
    art += (CS.circle(1, SEG).scale([10.5 * k, 4.6 * k]) - CS.circle(1, SEG).scale([10.5 * k - 0.9, 4.6 * k - 0.9])).translate([0, 25.5 * k])
    art += text_shape("POP!", 3.6 * k).translate([0, 25.5 * k])              # the maker's oval: a name fits here too
    tab = pill(9.0, 2.2) - pill(7.4, 0.7)
    for ang in (90, 40, 140, 222, 318):                                     # the little vent tabs
        art += tab.rotate(ang - 90).translate(list(polar(33.3 * k, ang)))
    return dict(title=title, body=body, outline=circle(edge), rim_in=rim_in,
                spots=spots, raised={"red": art}, colors=dict(lid="white", button="white"), pressed=[1, 2])


def smiley(p: dict = P) -> dict:
    R = 42.0
    spots = [(-11.5, 13.5, ""), (11.5, 13.5, "")]
    cx, cy, r = 0.0, 11.0, 28.0
    step = 2 * math.degrees(math.asin(8.5 / r))                              # 17 mm between the smile's buttons
    for k in (-2, -1, 0, 1, 2):
        x, y = polar(r, 270 + k * step)
        spots.append((cx + x, cy + y, "", 270 + k * step))                   # bars across the smile's line
    brow = CS()
    for s in (1, -1):                                                        # eyebrows
        arc = ring(11.0, 9.2, s * 11.5, 13.5) ^ CS([[(0, 0), polar(30, 58), polar(30, 122)]]).translate([s * 11.5, 13.5])
        brow += arc
    return dict(title="Winking smiley", body=lid_body(R, p), outline=circle(R - p["lip"]),
                rim_in=R - p["lip"] - p["rim_w"], spots=spots, raised={"black": brow},
                colors=dict(lid="yellow", button="black"), pressed=[0, 4])


def ladybug(p: dict = P) -> dict:
    R = 38.0
    body_cs, head_cs = circle(R), circle(14.0, 0, 40.0)
    outline = body_cs + head_cs
    spots = [(0.0, 17.0, ""), (-19.0, 9.0, ""), (19.0, 9.0, ""), (-22.0, -12.0, ""), (22.0, -12.0, ""),
             (-8.5, -25.5, ""), (8.5, -25.5, "")]
    line = CS.square([1.6, 2 * R - 8], True).translate([0, -2.0])           # the line between the wings
    eyes = circle(2.6, -6.0, 46.5) + circle(2.6, 6.0, 46.5)
    return dict(title="Ladybug", body=slab(outline, p), outline=outline, spots=spots,
                split={"black": head_cs - body_cs.offset(0.01, ROUND)}, inlay={"black": line}, raised={"white": eyes},
                colors=dict(lid="red", button="black"), pressed=[2, 5])


def cookie(p: dict = P) -> dict:
    pts = []
    for t in np.linspace(0, 2 * math.pi, 360, endpoint=False):
        r = 42.0 + 1.3 * math.sin(5 * t + 0.6) + 0.8 * math.sin(9 * t + 2.0)
        pts.append((r * math.cos(t), r * math.sin(t)))
    outline = CS([pts])
    for ang, rr in ((28, 7.5), (42, 8.5), (57, 7.0)):                        # a bite out of the edge
        outline -= circle(rr, *polar(45.5, ang))
    outline = outline.offset(-1.0, ROUND, circular_segments=SEG).offset(1.0, ROUND, circular_segments=SEG)
    spots = [(-3.0, 3.0, ""), (-22.0, 11.0, ""), (-7.0, 23.5, ""), (13.5, 13.0, ""), (22.5, -5.0, ""),
             (6.0, -17.0, ""), (-15.0, -12.5, ""), (-30.0, -6.5, ""), (-9.0, -28.5, ""), (22.0, -21.5, "")]
    crumbs = CS()
    for x, y, r in ((9, 28, 1.6), (-19, 26, 1.3), (-32, 10, 1.5), (34, 8, 1.4), (5, -3, 1.2), (-21, -26, 1.5),
                    (10, -31, 1.3), (33, -12, 1.5), (-1, -11, 1.1), (-14, 1, 1.2)):
        crumbs += circle(r, x, y)
    return dict(title="Cookie", body=slab(outline, p, top_round=2.5), outline=outline, spots=spots,
                raised={"brown": crumbs}, colors=dict(lid="tan", button="brown"), pressed=[3, 6, 8])


def clock(p: dict = P) -> dict:
    R, rb, rn = 46.0, 31.5, 20.3
    spots, nums = [], CS()
    for n in range(1, 13):
        ang = 90 - 30 * n
        spots.append((*polar(rb, ang), "", ang))                             # bars across the ring: slots point in and out
        nums += text_shape(str(n), 4.4).translate(list(polar(rn, ang)))
    spots.append((0.0, 0.0, "cross"))
    return dict(title="Clock lid", body=lid_body(R, p), outline=circle(R - p["lip"]), rim_in=R - p["lip"] - p["rim_w"],
                spots=spots, raised={"white": nums + ring(9.3, 8.3)}, colors=dict(lid="blue", button="yellow"),
                pressed=[2, 5, 8, 11])


def test(p: dict = P) -> dict:
    outline = pill(40.0, 22.0)
    return dict(title="Click test piece", body=slab(outline, p, top_round=1.5), outline=outline,
                spots=[(-8.5, 0.0, "", 90), (8.5, 0.0, "", 90)], colors=dict(lid="light blue", button="white"), pressed=[1])


DESIGNS = dict(soda=soda, smiley=smiley, ladybug=ladybug, cookie=cookie, clock=clock, test=test)
DESIGNS["soda-cup"] = lambda p=P: soda(p, cup=True)
PLAY = dict(
    soda="the lid in your picture: four words to pop and a straw button in the middle (the oval can carry a name)",
    smiley="press an eye and it winks; pop the smile one tooth at a time",
    ladybug="seven spots to pop; press them back from the belly",
    cookie="ten chocolate chips, and somebody already took a bite",
    clock="twelve numbered buttons: count, set the hour, or roll two dice and pop the number",
    test="two buttons, to feel the click before printing a whole lid",
)
PLAY["soda-cup"] = "the soda lid, sized to snap onto a real cup"


# One color, 0.2 mm, 2 walls, 15% infill, sliced with PrusaSlicer at Bambu-like speeds (2026-12-08): (minutes, grams).
SLICED = dict(soda=(115, 36), smiley=(140, 37), ladybug=(135, 34), cookie=(180, 40), clock=(235, 52), test=(36, 7))
SLICED["soda-cup"] = (130, 45)                 # for a 90 mm cup; its fit ring: 27 min, 13 g


# ------------------------------------------------------------------ building and checking

def orient(d: dict, p: dict = P) -> list[tuple[float, float, float, str]]:
    """Each button's bar angle: the one given, or the one that leaves the most plastic round its slots."""
    out = to_shapely(d["outline"])
    spots = [(s[0], s[1], s[3] if len(s) > 3 else None, s[2]) for s in d["spots"]]
    holes = [Point(x, y).buffer(p["hole_r"] + p["hole_chamfer"], 48) for x, y, *_ in spots]
    chosen: list = [None] * len(spots)
    for sweep in range(2):
        for i, (x, y, given, kind) in enumerate(spots):
            if given is not None:
                chosen[i] = given
                continue
            best = None
            for ang in range(0, 180, 15):
                f = footprint(x, y, ang, p)
                room = out.exterior.distance(f) if out.contains(f) else -1.0
                for j in range(len(spots)):
                    if j != i:
                        other = footprint(spots[j][0], spots[j][1], chosen[j], p) if chosen[j] is not None else holes[j]
                        room = min(room, f.distance(other))
                if best is None or room > best[0] + 1e-9:
                    best = (room, ang)
            chosen[i] = best[1]
    return [(x, y, float(a), kind) for (x, y, _, kind), a in zip(spots, chosen)]


def build(name: str, p: dict = P, d: dict | None = None) -> dict:
    d = d or DESIGNS[name](p)
    T = p["thick"]
    spots = orient(d, p)
    cut, bars = socket(p)
    place = lambda m, x, y, a: m.rotate([0, 0, a]).translate([x, y, 0])
    case = d["body"] - union([place(cut, x, y, a) for x, y, a, _ in spots]) + union([place(bars, x, y, a) for x, y, a, _ in spots])
    keep = CS()
    for x, y, *_ in spots:
        keep += circle(p["hole_r"] + p["hole_chamfer"] + 0.5, x, y)
    parts: dict[str, tuple[M, str]] = {}
    for col, cs in d.get("split", {}).items():                               # a region of the lid in another color
        piece = case ^ M.extrude(cs, T + 20).translate([0, 0, -1])
        case -= piece
        parts[f"lid-{col}"] = (piece, col)
    for col, cs in d.get("inlay", {}).items():
        piece = M.extrude(cs - keep, p["inlay"]).translate([0, 0, T - p["inlay"]]) ^ (case + union([v[0] for v in parts.values()]))
        for k in list(parts):
            parts[k] = (parts[k][0] - piece, parts[k][1])
        case -= piece
        parts[f"inlay-{col}"] = (piece, col)
    for col, cs in d.get("raised", {}).items():
        parts[f"raised-{col}"] = (M.extrude(cs - keep, p["raised"]).translate([0, 0, T]), col)
    buttons = [(button(p, kind == "cross").translate([x, y, 0]), d["colors"]["button"]) for x, y, a, kind in spots]
    return dict(name=name, design=d, spots=spots, case=case, parts=parts, buttons=buttons)


def click_travel(p: dict = P, step: float = 0.05) -> dict:
    """One button in a plain block, pushed from above its printed place to below its pressed place: where it is free,
    where the ridge is squeezing past the bars, and where the caps stop it. Heights are the button's move from its
    printed place (0 = as printed, -proud = pressed flush)."""
    T = p["thick"]
    cut, bars = socket(p)
    block = M.cube([24, 24, T], True).translate([0, 0, T / 2]) - cut + bars
    b = button(p)
    ss = np.round(np.arange(2.0, -p["proud"] - 2.0 - 1e-9, -step), 3)
    vol = np.array([(block ^ b.translate([0, 0, s])).volume() for s in ss])
    free = vol < 1e-5
    runs, start = [], None
    for i, f in enumerate(free):
        if f and start is None:
            start = i
        if not f and start is not None:
            runs.append((float(ss[start]), float(ss[i - 1])))
            start = None
    assert len(runs) == 2, runs                                              # free when up, free when down
    (up_hi, up_lo), (dn_hi, dn_lo) = runs
    click = vol[(ss < up_lo) & (ss > dn_hi)]
    stop_up = vol[ss > up_hi]
    return dict(up=(up_hi, up_lo), down=(dn_hi, dn_lo), click_from=round(up_lo - step, 2), click_to=round(dn_hi + step, 2),
                squeeze_mm=round(p["ridge_r"] - (p["bar_at"] - p["bar_w"] / 2), 3), click_volume=round(float(click.max()), 3),
                stop_volume=round(float(stop_up.max()), 3), gap_as_printed=round(block.min_gap(b, 2.0), 3))


def checks(b: dict, p: dict = P) -> dict:
    d, case, T = b["design"], b["case"], p["thick"]
    solid = case + union([v[0] for v in b["parts"].values()])
    out = dict(buttons=len(b["buttons"]), lid_pieces=len(solid.decompose()))
    bb = solid.bounding_box()
    out["size"] = (round(bb[3] - bb[0], 1), round(bb[4] - bb[1], 1), round(p["thick"] + p["proud"], 1))
    assert out["lid_pieces"] == 1, out
    gaps = []
    for btn, _ in b["buttons"]:
        assert len(btn.decompose()) == 1
        assert (solid ^ btn).volume() < 1e-6 and (solid ^ btn.translate([0, 0, -p["proud"]])).volume() < 1e-6
        gaps.append(solid.min_gap(btn, 1.5))
    out["least_gap"] = round(min(gaps), 3)
    assert out["least_gap"] > 0.19, out
    # plastic between slots, and between slots and the edge
    fp = [footprint(x, y, a, p) for x, y, a, _ in b["spots"]]
    shape = to_shapely(d["outline"])
    walls = [fp[i].distance(fp[j]) for i in range(len(fp)) for j in range(i)]
    out["least_wall"] = round(min(walls), 2) if walls else None
    out["least_edge"] = round(min(shape.exterior.distance(f) if shape.contains(f) else -1 for f in fp), 2)
    assert (not walls or out["least_wall"] >= p["wall"]) and out["least_edge"] >= p["edge"], out
    if "rim_in" in d:                                                        # room for a fingertip inside the rim
        out["button_to_rim"] = round(min(d["rim_in"] - math.hypot(x, y) - p["cap_r"] for x, y, *_ in b["spots"]), 2)
        assert out["button_to_rim"] > 1.5, out
    # every second-color detail sits on (or in) the lid and clear of every hole
    for k, (m, _) in b["parts"].items():
        assert m.volume() > 0, k
        for btn, _ in b["buttons"]:
            assert m.min_gap(btn, 1.0) > 0.4, k
    sys.path.insert(0, str(ROOT / "tools"))
    import taipei101_gift_box as G                                           # noqa: E402
    printed = solid + union([btn for btn, _ in b["buttons"]])
    out["thin_starts"] = G.thin_starts(printed, 0.2, 0.2)
    out["volume_cm3"] = round(printed.volume() / 1000, 1)
    return out


# ------------------------------------------------------------------ files

def to_glb(scene: dict[str, tuple[M, str]], path: Path) -> None:
    sc = trimesh.Scene()
    for name, (s, col) in scene.items():
        m = s.to_mesh()
        t = trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), process=False)
        hexc = COLORS[col]
        rgb = [int(hexc[i:i + 2], 16) for i in (1, 3, 5)]
        t.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
            baseColorFactor=rgb + [255], metallicFactor=0.0, roughnessFactor=0.55))
        sc.add_geometry(t, node_name=f"{col}__{name}", geom_name=f"{col}__{name}")
    sc.export(str(path))


def mockup(b: dict, path: Path, p: dict = P) -> None:
    """Face toward the viewer; the design's `pressed` buttons are down."""
    scene = {"lid": (b["case"], b["design"]["colors"]["lid"])}
    scene.update({k: v for k, v in b["parts"].items()})
    for i, (btn, col) in enumerate(b["buttons"]):
        scene[f"button-{i}"] = (btn.translate([0, 0, -p["proud"] if i in b["design"].get("pressed", []) else 0]), col)
    to_glb(scene, path)


def cutaway(path: Path, p: dict = P) -> None:
    """Two buttons in a small block cut through the middle, one up and one pressed: the spool, its ridge, and the
    bars (red) seen end on, either side of each neck."""
    outline = pill(46.0, 22.0)
    d = dict(title="cut open", body=slab(outline, p, top_round=1.5), outline=outline,
             spots=[(-9.5, 0.0, "", 0), (9.5, 0.0, "", 0)], colors=dict(lid="light blue", button="white"))
    b = build("cut", p, d)
    half = M.cube([200, 100, 100], True).translate([0, 50, 0])               # keep y >= 0; the cut face looks toward -y
    up = lambda m: (m ^ half).rotate([-90, 0, 0])                            # model z up, cut face toward the viewer
    bars = union([socket(p)[1].translate([x, y, 0]) for x, y, *_ in b["spots"]])
    scene = {"lid": (up(b["case"] - bars), "light blue"), "bars": (up(bars), "red")}
    for i, (btn, _) in enumerate(b["buttons"]):
        scene[f"button-{i}"] = (up(btn.translate([0, 0, -p["proud"] if i == 1 else 0])), "white" if i == 0 else "yellow")
    to_glb(scene, path)


def print_file(b: dict, path: Path, template: Path | None, p: dict = P) -> None:
    """One object on the plate: the lid, each button, each second-color detail as parts with filament numbers."""
    cols = [b["design"]["colors"]["lid"]]
    for col in [b["design"]["colors"]["button"]] + [c for _, c in b["parts"].values()]:
        if col not in cols:
            cols.append(col)
    at = lambda m: m.translate([BP.BED / 2, BP.BED / 2, 0])
    parts = [("lid", at(b["case"]), 1)]
    parts += [(k, at(m), cols.index(c) + 1) for k, (m, c) in b["parts"].items()]
    parts += [(f"button-{i + 1}", at(m), cols.index(c) + 1) for i, (m, c) in enumerate(b["buttons"])]
    settings = {"layer_height": "0.2", "wall_loops": "2", "sparse_infill_density": "15%", "brim_type": "no_brim",
                "enable_support": "0"}
    BP.write_project([dict(name=f"pop-{b['name']}", plate=1, settings=settings, parts=parts)], [f"pop {b['name']}"],
                     path, template)
    b["filaments"] = cols


def render(glb: Path, png: Path, az: float, el: float, w: int = 1100, h: int = 1000, focus: str = "") -> None:
    subprocess.run(["node", str(ROOT / "tools" / "render3d" / "render.mjs"), str(glb), str(png), str(az), str(el),
                    str(w), str(h), focus], check=True, capture_output=True)


def cup_scenes(b: dict, folder: Path, p: dict = P) -> None:
    """The cup lid on the stand-in cup: whole (`on-a-cup.glb`) and cut through the middle (`on-a-cup-cut.glb`)."""
    cup = cup_model(p)
    half = M.cube([300, 150, 300], True).translate([0, 75, 0])               # keep y >= 0; the cut face looks toward -y
    for name, cut in (("on-a-cup", False), ("on-a-cup-cut", True)):
        up = lambda m: ((m ^ half) if cut else m).rotate([-90, 0, 0])        # the lid's face up
        scene = {"lid": (up(b["case"]), b["design"]["colors"]["lid"]), "cup": (up(cup), "kraft")}
        scene.update({k: (up(m), c) for k, (m, c) in b["parts"].items()})
        for i, (btn, col) in enumerate(b["buttons"]):
            down = -p["proud"] if i in b["design"].get("pressed", []) else 0
            scene[f"button-{i}"] = (up(btn.translate([0, 0, down])), "yellow" if cut and down else col)
        to_glb(scene, folder / f"{name}.glb")


def cup_notes(ck: dict, p: dict = P) -> list[str]:
    return [
        "## The soda lid that goes on a cup",
        "",
        f"`soda-cup/pop-soda-cup.3mf` is the soda lid made for a cup **{p['cup_d']:g} mm** across the top (outside edge to "
        f"outside edge) with a rolled edge about **{p['cup_rim']:g} mm** thick. These two numbers are my starting guess "
        "for a common cup, not your cup: measure yours and tell me, and I will remake it.",
        "",
        f"- The lid is {ck['lid_d']:.1f} mm across. The cup's rim goes into a channel under the lid's raised rim, as on "
        f"a real lid; the middle of the lid sits {ck['in_cup']:.1f} mm down inside the cup.",
        f"- {p['cup_bumps']} small bumps inside the channel snap under the cup's rolled edge (each reaches "
        f"{ck['bump_reach']:g} mm under it). Room round the rim: {ck['room_outside']:g} mm outside, {ck['room_inside']:g} mm inside.",
        "- **Print the ring first:** `soda-cup/pop-cup-ring.3mf` is only the lid's edge (about half an hour, 13 g). Push it onto "
        "the cup. Tell me: goes on and stays, too tight to get on, or falls off.",
        "- It prints like the other lids (back on the plate, same settings, no supports).",
        "- A pressed button pokes 4 mm down into the cup. It is a toy lid: it is not watertight and not for drinking through.",
        "- Not printed, and not tried on a real cup.",
        "",
    ]


def _hm(minutes: float) -> str:
    h, m = divmod(round(minutes / 5) * 5, 60)
    return (f"{h} h {m} min" if m else f"{h} h") if h else f"{m} min"


def write_notes(out: Path, built: dict, travel: dict, template: Path | None, p: dict = P, cup: dict | None = None) -> None:
    lines = [
        "# Pop lids",
        "",
        "Fidget toys shaped like a cup lid. Every button clicks down and stays down; press it from the back to pop it "
        "up again. Each file is one piece that prints with its buttons already inside (nothing to put together).",
        "",
        "**Not printed yet.** The click copies the sizes of the bubble toy you sent, but this is my own build of it, so "
        "print `pop-test.3mf` first (two buttons, small) and tell me how the click feels.",
        "",
        "## How to print (every file)",
        "",
        "1. Bambu Studio: **File > " + ("Open Project**" if template else "Import > Import 3MF/STL/STEP/SVG/OBJ/AMF...**")
        + ", pick the file" + ("." if template else "; choose **Load geometry only** if asked."),
        "2. Do not turn the piece over and do not press **Arrange** on its parts: the back is on the plate and the "
        "buttons stand up out of the face.",
        "3. Layer height **0.2 mm**, **2** wall loops, **15%** infill, supports **off**, brim **off** (a brim would glue "
        "the buttons to the lid). Plate: **Textured PEI**. These are the bubble toy's own settings.",
        "4. One color works for everything. For more colors, the lid, the buttons and the details are separate parts "
        "in the object list: click a part and pick its filament. Details in a second color cost only a few color "
        "changes (they are in the top three layers); buttons in a second color change color on every layer "
        "(about 80 changes), which adds a lot of time and waste.",
        "5. When it is done, press every button down and up a few times; the first clicks are the stiffest.",
        "",
        "## The click, in numbers",
        "",
        f"- Button 12 mm in a {2 * p['hole_r']:g} mm hole ({travel['gap_as_printed']:.2f} mm from the lid everywhere as "
        "printed); lid 12.5 mm thick; a button stands 4 mm proud when up.",
        f"- The ridge has to push each bar {travel['squeeze_mm']:.2f} mm aside to pass (the toy: 0.17 mm).",
        f"- Pressing from up, a button is loose for {abs(travel['up'][1]):.2f} mm, clicks over the next "
        f"{abs(travel['click_to'] - travel['click_from']):.2f} mm, and is loose again until flush. It cannot come out "
        "either way (the caps are wider than the gap between the bars).",
        "",
        "## The designs",
        "",
    ]
    for name, (b, ck) in built.items():
        fil = ", ".join(f"{i + 1} {c}" for i, c in enumerate(b.get("filaments", [])))
        lines.append(f"- **{b['design']['title']}** (`{name}/pop-{name}.3mf`): {ck['size'][0]:.0f} x {ck['size'][1]:.0f} mm, "
                     f"{ck['size'][2]:.1f} mm tall as printed, {ck['buttons']} buttons; in one color about "
                     f"{_hm(SLICED[name][0])}, {SLICED[name][1]} g (PrusaSlicer here; Bambu Studio's time is the real one). "
                     f"Colors in the picture: {fil}. {PLAY[name][0].upper() + PLAY[name][1:]}.")
    lines += [""] + (cup_notes(cup, p) if cup else [])
    lines += ["The bubble toy's file is MakerWorld's Standard license (your own printing only). These lids use the "
              "same kind of click, so keep them for your own printing too.", ""]
    (out / "PRINT_NOTES.md").write_text("\n".join(lines))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--designs", nargs="+", default=list(DESIGNS), choices=list(DESIGNS))
    ap.add_argument("--template", type=Path, help="a project Allen saved in Bambu Studio (his X2D settings and filaments)")
    ap.add_argument("--pictures", action="store_true", help="render each design, the sheet of all and the cut-open view")
    ap.add_argument("--cup", type=float, help="soda-cup: the cup across its top, outside edge to outside edge (mm)")
    ap.add_argument("--cup-rim", type=float, help="soda-cup: how thick the cup's rolled edge is (mm)")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "pop-lid")
    args = ap.parse_args()
    if args.cup:
        P["cup_d"] = args.cup
    if args.cup_rim:
        P["cup_rim"] = args.cup_rim
    args.out.mkdir(parents=True, exist_ok=True)

    travel = click_travel()
    print("click:", travel)
    assert travel["up"][0] > 0 > travel["up"][1] and travel["down"][0] > -P["proud"] > travel["down"][1], travel
    assert 0.1 < travel["squeeze_mm"] < 0.25 and travel["gap_as_printed"] > 0.19, travel

    built, cup = {}, None
    for name in args.designs:
        b = build(name)
        ck = checks(b)
        print(name, ck, "angles", [round(a) for *_, a, _ in b["spots"]])
        assert not ck["thin_starts"], ck
        folder = args.out / name
        folder.mkdir(exist_ok=True)
        mockup(b, folder / "mockup.glb")
        print_file(b, folder / f"pop-{name}.3mf", args.template)
        built[name] = (b, ck)
        if name == "soda-cup":
            cup = cup_checks()
            print("cup:", cup)
            ring_piece = cup_ring()
            assert len(ring_piece.decompose()) == 1
            BP.write_project([dict(name="pop-cup-ring", plate=1, parts=[("ring", ring_piece.translate([BP.BED / 2, BP.BED / 2, 0]), 1)],
                                   settings={"layer_height": "0.2", "brim_type": "no_brim", "enable_support": "0"})],
                             ["cup ring"], folder / "pop-cup-ring.3mf", args.template)
            cup_scenes(b, folder)
    write_notes(args.out, built, travel, args.template, cup=cup)

    if args.pictures:
        import picture_sheet as PS                                           # noqa: E402
        cells = []
        for name, (b, ck) in built.items():
            png = args.out / name / f"{name}.png"
            render(args.out / name / "mockup.glb", png, -24, 22)
            if name != "test":
                cells.append((str(png), f"{b['design']['title']}: {ck['size'][0]:.0f} mm, {ck['buttons']} buttons"))
        if cells:
            PS.sheet(cells, 3 if len(cells) > 4 else 2, 760, 690, "Pop lids: press a button, it clicks down and stays",
                     str(args.out / "designs.png"))
        if cup:
            folder, c = args.out / "soda-cup", cup_fit()
            render(folder / "on-a-cup.glb", folder / "on-a-cup-whole.png", -24, 30, 1000, 900)
            render(folder / "on-a-cup-cut.glb", folder / "on-a-cup-edge.png", -6, 6, 1000, 900,
                   f"{c['R'] - 24:.1f},{-13:.1f},{c['R'] + 3:.1f},{P['thick'] + 8:.1f}")
            PS.sheet([(str(folder / "on-a-cup-whole.png"), f"On a {P['cup_d']:g} mm cup"),
                      (str(folder / "on-a-cup-edge.png"), "Cut open at the edge: the cup's rim in the lid's channel")],
                     2, 1000, 900, f"Soda pop lid on a real cup ({cup['lid_d']:.0f} mm lid)", str(args.out / "on-a-cup.png"))
        cutaway(args.out / "how-it-clicks.glb")
        raw = args.out / "how-it-clicks-view.png"
        render(args.out / "how-it-clicks.glb", raw, -10, 10, 1400, 700)
        PS.sheet([(str(raw), "White: up (as it prints). Yellow: pressed. Red: the springy bars the ridge squeezes past.")],
                 1, 1400, 700, "How a button clicks (cut through the middle)", str(args.out / "how-it-clicks.png"))
        raw.unlink()
    print("wrote", args.out)


if __name__ == "__main__":
    main()
