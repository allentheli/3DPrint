"""Taipei 101 lamp: assembly instructions in the style of flat-pack furniture booklets (Allen, 2026-12-05: "an
instruction sheet like that of ikea furniture for assembling the lamp and include displaying the lid"), on a card
that goes with the gift box (Allen: "shrink the whole thing down so it can fit inside a smaller card that can fit on
the box"). Pictures only: line drawings of our own 3D models (`line_drawing.py`), step numbers, arrows, a close-up
circle, check and cross badges.

The card is 215.9 x 108 mm (the width of a Letter sheet; the box is 236 x 120 mm, and inside the lid's rim there is
about 230 x 115 mm with 1.8 mm over the lying tower). One Letter page printed on one side holds both faces: cut on the
lower dashed line, fold on the middle one with the print outside. Front: the lamp on display, what is in the box, one
person, no tools. Back: steps 1-7 (open the box; the light into the upside-down stand, glowing side down; turn it over;
the tower into the socket; plug in, switch on, the remote; unfold the stand and stand the lid in it behind the lamp;
everything back in the box).

The folding stand is drawn as a generic folding phone stand (Allen prints one from MakerWorld; not our model).

    python -I tools/taipei101_instructions.py [--out output/taipei101-lamp/instructions]

writes `taipei101-lamp-instructions-card.pdf` (the page to print), `print-sheet.png`, `card-front.png`, `card-back.png`.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import manifold3d as m3d
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import line_drawing as LD  # noqa: E402
import taipei101_gift_box as G  # noqa: E402
import taipei101_lamp as T  # noqa: E402

M, CS = m3d.Manifold, m3d.CrossSection
DPI = 300
SHEET = (2550, 3300)                    # US Letter at 300 dpi
CARD = (2550, 1276)                     # 215.9 x 108 mm
M0 = 90                                 # margin inside the card (7.6 mm: printers leave 3-6 mm unprinted)
GAP = 24
ROW = 638                               # back: the line between the two rows of steps
LINE, OUTLINE = 1.8, 3.2                # line widths, px (0.15 and 0.27 mm)
BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
REG = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
HANZI = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 3)
SYMBOLS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BLACK = (20, 20, 20)
GRAYS = dict(white=255, light=232, alu=222, mid=160, dark=120)
# Where things go on the card faces (x0, y0, x1, y1), px.
BOX = dict(
    cover=(M0, 300, 840, CARD[1] - M0), parts=(880, M0, 2460, CARD[1] - M0),
    p_tower=(910, 110, 1150, 1166), p_stand=(1180, 110, 1600, 620), p_light=(1620, 110, 2160, 620),
    p_remote=(2180, 110, 2440, 620), p_lid=(1180, 650, 1900, 1166), p_fstand=(1920, 650, 2180, 1000),
    icons=(2200, 650, 2440, 1166),
    s1=(M0, M0, 730, ROW - 18), s2=(754, M0, 1354, ROW - 18), s3=(1378, M0, 1946, ROW - 18),
    s4=(1970, M0, 2460, CARD[1] - M0),
    s5=(M0, ROW + 18, 640, CARD[1] - M0), s6=(664, ROW + 18, 1546, CARD[1] - M0), s7=(1570, ROW + 18, 1946, CARD[1] - M0),
)
# The size each drawing is rendered at, px.
CELL = dict(cover=(750, 886), display=(400, 530),
            **{k: (BOX[k][2] - BOX[k][0], BOX[k][3] - BOX[k][1] - 58)
               for k in ("p_tower", "p_stand", "p_light", "p_remote", "p_lid", "p_fstand")},
            s1=(640, 460), s7=(376, 190), s7_lid=(376, 230), s2=(540, 360), puck_side=(200, 56),
            s3=(380, 300), s3_flip=(230, 190), s4=(300, 1006), s5=(550, 400), s5_remote=(120, 150),
            s6_folded=(150, 110), s6_open=(150, 150), s6_lid=(430, 340))
STAND_ANGLE = 62.0                      # the lid leans back this far from the table on the folding stand


def font(size, path=BOLD, index=0):
    return ImageFont.truetype(path, size, index=index)


# ----------------------------------------------------------------------------------------------- 3D pieces

def lamp_pieces():
    parts, info = T.build(220.0, grooves=False)
    return dict(tower=parts["tower"], stand=parts["plinth"] + parts["glow_top"], name=parts["name"]), info


def tube(points, r):
    pts = [np.asarray(p, float) for p in points]
    segs = [G.rod(tuple(a), tuple(b), r) for a, b in zip(pts, pts[1:])]
    balls = [M.sphere(r, 24).translate(list(p)) for p in pts[1:-1]]
    return M.batch_boolean(segs + balls, m3d.OpType.Add)


def smooth(points, n=8):
    """Catmull-Rom through the points, for cables."""
    P = [np.asarray(p, float) for p in points]
    P = [P[0]] + P + [P[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t +
                              (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return out


def puck():
    """The LED light, glowing face up: back at z 0, face at the top; the cable leaves through a notch toward +y."""
    r, h = T.PUCK["d"] / 2, T.PUCK["h"]
    body = M.cylinder(h, r, r, 128)
    body = body - M.cylinder(1.0, r - 3.5, r - 3.5, 128).translate([0, 0, h - 0.6])      # the lens sits in a rim
    lens = M.cylinder(0.4, r - 3.5, r - 3.5, 128).translate([0, 0, h - 0.6])
    body = body - M.cube([6.0, 6.0, 3.0]).translate([-3.0, r - 4.0, -0.01])               # cable notch at the back
    holes = M.batch_boolean([M.cylinder(1.2, 1.4, 1.4, 24).translate([x, 0, -0.2]) for x in (-14, 14)], m3d.OpType.Add)
    body = body - holes
    spot = M.cylinder(0.3, 5.0, 5.0, 48).translate([0, 0, -0.05])
    return dict(puck=body, lens=lens, spot=spot)


def cable_from_puck(points, r=1.5):
    return tube(smooth(points), r)


def switch_box(x, y, z=0.0, ang=0.0):
    b = G.rounded_rect(50.0, 17.0, 7.0).extrude(12.0) + M.cylinder(1.6, 4.0, 4.0, 32).translate([0, 0, 12.0])
    return b.rotate([0, 0, ang]).translate([x, y, z])


def usb_plug(x, y, z=0.0, ang=0.0):
    """Housing 28 x 15 x 7.5 mm and the metal tip (12 x 4.5) pointing along +x."""
    housing = G.rounded_rect(28.0, 15.0, 3.0).extrude(7.5).translate([0, 0, 0])
    tip = M.cube([12.0, 12.0, 4.5]).translate([14.0, -6.0, 1.5])
    tip = tip - M.cube([11.0, 10.0, 2.5]).translate([15.5, -5.0, 2.5])
    return (housing + tip).rotate([0, 0, ang]).translate([x, y, z])


def usb_adapter(x, y, ang=0.0):
    """A small USB wall adapter, its socket facing -x."""
    box = G.rounded_rect(26.0, 26.0, 4.0).extrude(30.0)
    slot = M.cube([3.0, 12.5, 5.0]).translate([-13.5, -6.25, 12.0])
    prongs = M.batch_boolean([M.cube([10.0, 1.6, 6.0]).translate([13.0, yy - 0.8, 12.0]) for yy in (-6.0, 6.0)],
                             m3d.OpType.Add)
    return (box - slot + prongs).rotate([0, 0, ang]).translate([x, y, 0])


def remote(x=0.0, y=0.0, ang=0.0):
    rl, rw, rt = G.P["remote"]
    body = G.rounded_rect(rw, rl, 5.0).extrude(rt)
    keys = []
    for i in range(6):
        for j in range(4):
            keys.append(M.cylinder(0.8, 3.4, 3.4, 32).translate([(j - 1.5) * 10.5, (i - 2.5) * 11.5, rt]))
    keys = M.batch_boolean(keys, m3d.OpType.Add)
    f = lambda m: m.rotate([0, 0, ang]).translate([x, y, 0])
    return f(body), f(keys)


def folding_stand(open_: bool = True):
    """A folding phone stand like Allen's (a generic one, not the downloaded model): open, the base on the table
    toward the front (-y), a lip near the hinge, the back support leaning back from the hinge."""
    w = 62.0
    base = G.rounded_rect(w, 76.0, 5.0).extrude(4.0).translate([0, -38.0, 0])
    base = base - M.batch_boolean([M.cube([18.0, 26.0, 2.0]).translate([x - 9.0, -64.0, 3.0]) for x in (-15.0, 15.0)],
                                  m3d.OpType.Add)
    hinge = M.cylinder(w, 4.5, 4.5, 48).rotate([0, 90, 0]).translate([-w / 2, 0, 4.5])
    if not open_:
        top = G.rounded_rect(w, 76.0, 5.0).extrude(4.0).translate([0, -38.0, 5.0])
        return dict(stand=base + hinge + top)
    lip = M.cube([w, 4.0, 7.0]).translate([-w / 2, -12.0, 2.0])
    support = M.cube([w, 4.0, 64.0]).translate([-w / 2, -2.0, 0]).rotate([-25.0, 0, 0]).translate([0, 0, 4.5])
    return dict(stand=base + hinge + lip + support)


def lid_pieces():
    tower, stand, size, info = G.contents()
    p = G.P
    L = G.layout(p, tower, size)
    body, gold = G.lid(p, L, tower)
    b = body.bounding_box()
    c = [-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[5]]                 # face at z 0, rim below
    return body.translate(c), gold.translate(c)


def lid_on_stand(body, gold, x, y):
    """The lid stood on its long front edge, leaning back on the folding stand placed at (x, y)."""
    pieces = [s.rotate([STAND_ANGLE, 0, 0]) for s in (body, gold)]
    bb = M.batch_boolean(pieces, m3d.OpType.Add).bounding_box()
    t = [x - (bb[0] + bb[3]) / 2, y - 7.8 - bb[1], 4.0 - bb[2]]
    return [s.translate(t) for s in pieces]


def box_pieces():
    """The gift box (tray, its contents and the lid) as the gift box script lays it out, with the plain tower."""
    parts, info = T.build(220.0, grooves=False)
    tower = parts["tower"]
    b = tower.bounding_box()
    tower = tower.translate([-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]])
    stand = {k: parts[k] for k in ("plinth", "glow_top", "name")}
    sb = M.batch_boolean(list(stand.values()), m3d.OpType.Add).bounding_box()
    stand = {k: v.translate([-sb[0], -sb[1], -sb[2]]) for k, v in stand.items()}
    size = (sb[3] - sb[0], sb[4] - sb[1], sb[5] - sb[2])
    p = G.P
    L = G.layout(p, tower, size)
    lying = G.tower_lying(tower, L, p)
    tray, extra = G.tray(p, L, lying)
    L["puck"] = extra["puck_c"]
    lid, gold = G.lid(p, L, tower)
    pr = G.props(L, p, lying, stand, info, extra)
    return dict(tray=tray, lid=lid, gold=gold, L=L, **pr)


# ----------------------------------------------------------------------------------------------- 2D drawing aids

def arrow(d: ImageDraw.ImageDraw, a, b, w=26, head=70, fill=BLACK, outline=None):
    """A straight solid arrow from a to b (the point at b)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    v = b - a
    L = np.linalg.norm(v)
    u = v / L
    n = np.array([-u[1], u[0]])
    hb = b - u * head
    poly = [a + n * w / 2, hb + n * w / 2, hb + n * head * 0.62, b, hb - n * head * 0.62, hb - n * w / 2, a - n * w / 2]
    d.polygon([tuple(p) for p in poly], fill=fill, outline=outline)


def curved_arrow(d: ImageDraw.ImageDraw, c, r, a0, a1, w=24, head=66, fill=BLACK):
    """An arc arrow round centre c, radius r, from angle a0 to a1 (degrees, screen: 0 = right, 90 = down)."""
    n = 60
    angs = np.radians(np.linspace(a0, a1, n))
    sgn = 1 if a1 > a0 else -1
    # stop the band short of the end, where the head goes
    stop = np.radians(a1) - sgn * head / r
    angs = angs[(angs - stop) * sgn <= 0]
    outer = [(c[0] + (r + w / 2) * math.cos(t), c[1] + (r + w / 2) * math.sin(t)) for t in angs]
    inner = [(c[0] + (r - w / 2) * math.cos(t), c[1] + (r - w / 2) * math.sin(t)) for t in angs[::-1]]
    d.polygon(outer + inner, fill=fill)
    t = stop
    base = np.array([c[0] + r * math.cos(t), c[1] + r * math.sin(t)])
    tip_t = math.radians(a1)
    tip = np.array([c[0] + r * math.cos(tip_t), c[1] + r * math.sin(tip_t)])
    nrm = np.array([math.cos(t), math.sin(t)])
    d.polygon([tuple(base + nrm * head * 0.62), tuple(tip), tuple(base - nrm * head * 0.62)], fill=fill)


def badge(d: ImageDraw.ImageDraw, c, ok: bool, r=62):
    """A round check or cross badge."""
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=BLACK, width=8)
    if ok:
        d.line([(x - r * 0.5, y + r * 0.02), (x - r * 0.12, y + r * 0.42), (x + r * 0.55, y - r * 0.42)], fill=BLACK,
               width=int(r * 0.22), joint="curve")
    else:
        k = r * 0.42
        d.line([(x - k, y - k), (x + k, y + k)], fill=BLACK, width=int(r * 0.22))
        d.line([(x - k, y + k), (x + k, y - k)], fill=BLACK, width=int(r * 0.22))


def ring(d, c, r, width=7):
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=BLACK, width=width)


def rays(d, c, r0, r1, angles, width=8):
    for a in angles:
        t = math.radians(a)
        d.line([(c[0] + r0 * math.cos(t), c[1] + r0 * math.sin(t)), (c[0] + r1 * math.cos(t), c[1] + r1 * math.sin(t))],
               fill=BLACK, width=width)


def person(d, x, y, s=1.0):
    """A plain person outline standing at (x, y) (feet), about 300*s px tall."""
    k = lambda v: v * s
    d.ellipse([x - k(40), y - k(300), x + k(40), y - k(220)], outline=BLACK, width=int(k(9)))
    d.rounded_rectangle([x - k(62), y - k(205), x + k(62), y - k(95)], radius=int(k(34)), outline=BLACK, width=int(k(9)))
    for x0, x1 in ((-k(52), -k(6)), (k(6), k(52))):
        d.rounded_rectangle([x + x0, y - k(95), x + x1, y], radius=int(k(16)), outline=BLACK, width=int(k(9)))


def screwdriver(d, x, y, s=1.0):
    k = lambda v: v * s
    d.rounded_rectangle([x - k(26), y - k(150), x + k(26), y - k(55)], radius=int(k(20)), outline=BLACK, width=int(k(9)))
    d.line([(x, y - k(55)), (x, y + k(40))], fill=BLACK, width=int(k(12)))
    d.line([(x - k(14), y + k(40)), (x + k(14), y + k(40))], fill=BLACK, width=int(k(8)))


def trim(pic: Image.Image, pad=6):
    a = np.asarray(pic)[..., 3]
    ys, xs = np.where(a > 8)
    box = (max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, pic.width), min(ys.max() + pad, pic.height))
    return pic.crop(box), (box[0], box[1])


# ----------------------------------------------------------------------------------------------- the drawings

def view(parts, az, el, w, h, pad=10.0, **kw):
    return LD.fit(parts, az, el, w, h, pad, line=LINE, outline=OUTLINE, **kw)


def drawings(work: Path):
    lamp, info = lamp_pieces()
    W, Wn, Wl = dict(tone=GRAYS["white"]), dict(tone=GRAYS["light"]), dict(tone=GRAYS["alu"])
    lid_body, lid_gold = lid_pieces()
    LID, GOLD = dict(tone=GRAYS["dark"], mode="outline", thin=True), dict(tone=GRAYS["light"], mode="none")
    pk = puck()
    items = []
    add = lambda name, parts, az, el, box, **kw: items.append((name, parts, view(parts, az, el, *box, **kw)))

    # The lamp with the lid on its folding stand behind it, a little to the right (cover and step 6).
    lid_x, lid_y = 110.0, 95.0
    fs = folding_stand(True)["stand"].translate([lid_x, lid_y, 0])
    lb, lg = lid_on_stand(lid_body, lid_gold, lid_x, lid_y)
    shown = {"tower": (lamp["tower"], W), "stand": (lamp["stand"], W), "name": (lamp["name"], Wn),
             "fstand": (fs, W), "lid": (lb, LID), "gold": (lg, GOLD)}
    add("cover", shown, -24, 14, CELL["cover"])
    add("display", shown, -30, 16, CELL["display"])

    # Parts.
    add("p_tower", {"tower": (lamp["tower"], W)}, -30, 14, CELL["p_tower"])
    add("p_stand", {"stand": (lamp["stand"], W), "name": (lamp["name"], Wn)}, -30, 26, CELL["p_stand"])
    cab = cable_from_puck([(0, 29.5, 1.6), (0, 55, 1.6), (25, 80, 1.6), (70, 80, 1.6), (95, 70, 1.6)])
    cab2 = cable_from_puck([(145, 70, 1.6), (175, 72, 1.6), (205, 60, 1.6), (225, 40, 1.6)])
    light = {"puck": (pk["puck"], Wl), "lens": (pk["lens"], W), "cable": (cab, W), "cable2": (cab2, W),
             "switch": (switch_box(120, 70, 0), W), "plug": (usb_plug(240, 25, 0, -60), W)}
    add("p_light", light, -20, 42, CELL["p_light"])
    rb, rk = remote()
    rem = {"remote": (rb, dict(tone=GRAYS["mid"])), "keys": (rk, W)}
    add("p_remote", rem, -20, 50, CELL["p_remote"])
    add("p_lid", {"lid": (lid_body, LID), "gold": (lid_gold, GOLD)}, -15, 48, CELL["p_lid"])
    add("p_fstand", {"fstand": (folding_stand(False)["stand"], W)}, -30, 30, CELL["p_fstand"])

    # Step 1: the box open, the lid lifted off, tilted toward the reader.
    bx = box_pieces()
    BOX = dict(tone=GRAYS["mid"])
    lbb = bx["lid"].bounding_box()
    lc = [(lbb[0] + lbb[3]) / 2, (lbb[1] + lbb[4]) / 2, (lbb[2] + lbb[5]) / 2]
    lift = lambda s: s.translate([-v for v in lc]).rotate([14, 0, 0]).translate([lc[0], lc[1] + 6, lc[2] + 85])
    BL = bx["L"]
    ax_ = BL["Li"] + G.P["wall"] + 16                         # just past the box's right end
    s1_arrow = ((ax_, BL["Wi"] * 0.3, BL["H"] - 6), (ax_, BL["Wi"] * 0.3, BL["H"] + 58))
    box1 = {"tray": (bx["tray"], BOX), "tower": (bx["tower"], W), "stand": (bx["plinth"] + bx["glow_top"], W),
            "name": (bx["name"], Wn), "puck": (bx["puck"], Wl), "face": (bx["face"], W), "cable": (bx["cable"], W),
            "switch": (bx["switch"], W), "plug": (bx["plug"], W), "remote": (bx["remote"], BOX)}
    keys = M.batch_boolean([bx[k] for k in ("key_top", "key_r", "key_g", "key_b", "key_w")], m3d.OpType.Add)
    box1["keys"] = (keys, W)
    opened = dict(box1, lid=(lift(bx["lid"]), LID), gold=(lift(bx["gold"]), GOLD))
    add("s1", opened, -22, 34, CELL["s1"])
    # Step 7: everything in its place, from above; then the lid on.
    add("s7", box1, 0, 89.9, CELL["s7"])
    add("s7_lid", opened, -22, 34, CELL["s7_lid"])

    # Step 2: the stand upside down, the light above it, glowing side down, its notch toward the slot.
    flip = lambda s: s.rotate([0, 180, 0]).translate([0, 0, T.PH])
    pk_down = {k: v.rotate([0, 180, 0]).translate([0, 0, T.PH + 55.0]) for k, v in pk.items()}
    cab_up = cable_from_puck([(0, 27.5, T.PH + 55 + 6.3), (0, 44, T.PH + 55 + 6.3), (0, 62, T.PH + 40),
                              (0, 72, T.PH + 10)])
    s2 = {"stand": (flip(lamp["stand"]), W), "name": (flip(lamp["name"]), Wn), "puck": (pk_down["puck"], Wl),
          "spot": (pk_down["spot"], dict(tone=GRAYS["mid"])), "cable": (cab_up, W)}
    add("s2", s2, -28, 34, CELL["s2"])
    add("puck_side", {"puck": (pk["puck"], Wl), "lens": (pk["lens"], W)}, 0, 18, CELL["puck_side"], pad=4)

    # Step 3: turned over, right side up, the cable out of the slot at the back and off to the side.
    in_pocket = {k: v.translate([0, 0, 0.3]) for k, v in pk.items()}
    cab3 = cable_from_puck([(0, 27.5, 2.2), (0, 40.0, 2.2), (0, 52.0, 1.8), (6, 66.0, 1.6), (30, 76.0, 1.6),
                            (68, 80.0, 1.6)])
    up3 = {"stand": (lamp["stand"], W), "name": (lamp["name"], Wn), "cable": (cab3, W),
           "puck": (in_pocket["puck"], Wl)}
    add("s3", up3, -28, 30, CELL["s3"])
    add("s3_flip", {"stand": (flip(lamp["stand"]), W), "name": (flip(lamp["name"]), Wn),
                    "puck": (in_pocket["puck"].rotate([0, 180, 0]).translate([0, 0, T.PH]), Wl),
                    "cable": (cab3.rotate([0, 180, 0]).translate([0, 0, T.PH]), W)}, -28, 30, CELL["s3_flip"])

    # Step 4: the tower lowered into the socket.
    s4 = {"tower": (lamp["tower"].translate([0, 0, 60.0]), W), "stand": (lamp["stand"], W),
          "name": (lamp["name"], Wn), "cable": (cab3, W)}
    add("s4", s4, -28, 18, CELL["s4"])

    # Step 5: plugged in, switched on.
    cab5 = cable_from_puck([(0, 27.5, 2.2), (0, 40.0, 2.2), (0, 70.0, 2.2), (6, 92.0, 1.6), (40, 112, 1.6),
                            (90, 118, 1.6), (125, 112, 1.6)])
    cab5b = cable_from_puck([(175, 112, 1.6), (205, 110, 1.6), (232, 98, 1.6), (246, 86, 1.6)])
    s5 = {"tower": (lamp["tower"], W), "stand": (lamp["stand"], W), "name": (lamp["name"], Wn),
          "cable": (cab5 + cab5b, W), "switch": (switch_box(150, 112, 0), W),
          "plug": (usb_plug(244, 84, 0, -50), W), "adapter": (usb_adapter(282, 46, -50), W)}
    add("s5", s5, -26, 18, CELL["s5"])
    add("s5_remote", rem, -25, 40, CELL["s5_remote"], pad=4)

    # Step 6: unfold the stand; the lid into it.
    add("s6_folded", {"fstand": (folding_stand(False)["stand"], W)}, -35, 28, CELL["s6_folded"], pad=4)
    add("s6_open", {"fstand": (folding_stand(True)["stand"], W)}, -35, 20, CELL["s6_open"], pad=4)
    lb6, lg6 = lid_on_stand(lid_body, lid_gold, 0, 0)
    up6 = lambda s: s.translate([0, -40.0 * math.cos(math.radians(STAND_ANGLE)), 40.0 * math.sin(math.radians(STAND_ANGLE))])
    tb = up6(lb6).bounding_box()
    slide = np.array([0.0, math.cos(math.radians(STAND_ANGLE)), -math.sin(math.radians(STAND_ANGLE))])
    top_edge = np.array([20.0, tb[4], tb[5]])
    s6_arrow = (tuple(top_edge - slide * 70), tuple(top_edge - slide * 14))
    add("s6_lid", {"fstand": (folding_stand(True)["stand"], W), "lid": (up6(lb6), LID), "gold": (up6(lg6), GOLD)},
        -30, 16, CELL["s6_lid"], pad=60)                      # room above the lid for the arrow
    return LD.draw_many(items, work), dict(s1_arrow=s1_arrow, s6_arrow=s6_arrow)


# ----------------------------------------------------------------------------------------------- the card

def place(pg: Image.Image, item, box, align="cc"):
    """Paste a drawing (trimmed) into box (x0, y0, x1, y1); align: two letters, l/c/r then t/c/b.
    Returns q(x, y, z): the page pixel of a model point."""
    pic, proj = item
    tp, off = trim(pic)
    x0, y0, x1, y1 = box
    ax = {"l": x0, "c": (x0 + x1 - tp.width) // 2, "r": x1 - tp.width}[align[0]]
    ay = {"t": y0, "c": (y0 + y1 - tp.height) // 2, "b": y1 - tp.height}[align[1]]
    pg.alpha_composite(tp, (int(ax), int(ay)))
    return lambda *p: np.add(np.subtract(proj(*p), off), (ax, ay))


def face() -> Image.Image:
    return Image.new("RGBA", CARD, (255, 255, 255, 255))


def card_front(dr) -> Image.Image:
    """Title and the lamp on display; what is in the box; one person, no tools."""
    pg = face()
    d = ImageDraw.Draw(pg)
    d.text((M0, M0 - 14), "TAIPEI 101", font=font(104), fill=BLACK)
    d.text((M0 + 4, M0 + 112), "台北101", font=font(58, *HANZI), fill=BLACK)
    place(pg, dr["cover"], BOX["cover"], "cc")
    fx0, fy0, fx1, fy1 = BOX["parts"]
    d.rounded_rectangle([fx0, fy0, fx1, fy1], radius=22, outline=BLACK, width=4)
    f1 = font(46)
    for name in ("p_tower", "p_stand", "p_light", "p_remote", "p_lid", "p_fstand"):
        x0, y0, x1, y1 = BOX[name]
        d.text((x0, y0), "1x", font=f1, fill=BLACK)
        place(pg, dr[name], (x0, y0 + 58, x1, y1), "cc")
    # one person, no tools
    x0, y0, x1, y1 = BOX["icons"]
    mid = (y0 + y1) // 2
    for yy0, yy1 in ((y0, mid - 10), (mid + 10, y1)):
        d.rounded_rectangle([x0, yy0, x1, yy1], radius=16, outline=BLACK, width=4)
    person(d, x0 + 70, mid - 28, 0.62)
    d.text((x0 + 128, y0 + 86), "1x", font=font(52), fill=BLACK)
    screwdriver(d, x0 + 90, y1 - 60, 0.82)
    badge(d, (x1 - 52, mid + 62), False, 30)
    return pg


def card_back(dr, ex) -> Image.Image:
    """Steps 1-7."""
    pg = face()
    d = ImageDraw.Draw(pg)
    # separators
    gray = (150, 150, 150)
    d.line([(M0, ROW), (BOX["s4"][0] - GAP // 2, ROW)], fill=gray, width=3)
    for k in ("s2", "s3", "s4"):
        x = BOX[k][0] - GAP // 2
        d.line([(x, M0), (x, ROW - 8 if k != "s4" else CARD[1] - M0)], fill=gray, width=3)
    for k in ("s6", "s7"):
        x = BOX[k][0] - GAP // 2
        d.line([(x, ROW + 8), (x, CARD[1] - M0)], fill=gray, width=3)
    fn = font(84)
    for n, k in enumerate(("s1", "s2", "s3", "s4", "s5", "s6", "s7"), 1):
        d.text((BOX[k][0], BOX[k][1] - 16), str(n), font=fn, fill=BLACK)
    aw, ah = 14, 38                                             # arrow width and head

    # 1: open the box.
    x0, y0, x1, y1 = BOX["s1"]
    q = place(pg, dr["s1"], (x0, y0 + 70, x1, y1), "cc")
    a0, a1 = (q(*p_) for p_ in ex["s1_arrow"])
    arrow(d, a0, a1, w=aw, head=ah)
    # 2: the light into the upside-down stand, glowing side down; right and wrong.
    x0, y0, x1, y1 = BOX["s2"]
    q = place(pg, dr["s2"], (x0 + 60, y0, x1, y0 + CELL["s2"][1]), "ct")
    arrow(d, q(-48, 0, T.PH + 62), q(-48, 0, T.PH + 14), w=aw, head=ah)
    side, _ = trim(dr["puck_side"][0])
    iw, ih = (x1 - x0 - 30) // 2, 150
    for i, ok in enumerate((True, False)):
        bx_, by_ = x0 + i * (iw + 30), y1 - ih
        d.rounded_rectangle([bx_, by_, bx_ + iw, by_ + ih], radius=14, outline=BLACK, width=4)
        sx, sy = bx_ + (iw - side.width) // 2, by_ + (34 if ok else 84)
        pg.alpha_composite(side.transpose(Image.FLIP_TOP_BOTTOM) if ok else side, (sx, sy))
        cx = sx + side.width // 2
        if ok:
            rays(d, (cx, sy + side.height - 2), 10, 46, [55, 75, 90, 105, 125], 4)
        else:
            rays(d, (cx, sy + 2), 10, 46, [-55, -75, -90, -105, -125], 4)
        badge(d, (bx_ + iw - 18, by_ + 18), ok, 26)
    # 3: turn it over, the name to the front.
    x0, y0, x1, y1 = BOX["s3"]
    place(pg, dr["s3_flip"], (x0 + 90, y0 + 10, x0 + 90 + CELL["s3_flip"][0], y0 + 10 + CELL["s3_flip"][1]), "lt")
    place(pg, dr["s3"], (x1 - CELL["s3"][0], y1 - CELL["s3"][1], x1, y1), "rb")
    curved_arrow(d, (x0 + 380, y0 + 190), 100, -100, 75, w=12, head=34)
    # 4: the tower straight down into the socket, held low, not by the spire.
    x0, y0, x1, y1 = BOX["s4"]
    q = place(pg, dr["s4"], (x0, y0 + 90, x0 + CELL["s4"][0], y1), "cb")
    arrow(d, q(-45, 0, 150), q(-45, 0, 80), w=aw, head=ah)
    for z, r, ok in ((282.0, 58, False), (118.0, 80, True)):
        c = q(0, 0, z)
        ring(d, c, r, 4)
        badge(d, (c[0] + r + 44, c[1]), ok, 28)
    # 5: plug in, switch on; the remote changes the colour.
    x0, y0, x1, y1 = BOX["s5"]
    q = place(pg, dr["s5"], (x0, y1 - CELL["s5"][1], x1, y1), "lb")
    for z in (70, 120, 170):
        rays(d, q(0, 0, z), 40, 66, [180, 200, 160], 4)
    sw = q(150, 112, 14)
    arrow(d, (sw[0] + 4, sw[1] - 100), (sw[0] + 1, sw[1] - 10), w=12, head=32)
    rp, _ = trim(dr["s5_remote"][0])
    rx, ry = x1 - rp.width - 6, y0 + 60
    pg.alpha_composite(rp, (rx, ry))
    tipx, tipy = rx + rp.width // 2 - 10, ry - 6
    for rr in (18, 36, 54):
        d.arc([tipx - rr, tipy - rr, tipx + rr, tipy + rr], 225, 315, fill=BLACK, width=5)
    for k, col in enumerate(((220, 40, 40), (40, 170, 70), (40, 90, 220), (250, 250, 250))):
        cx, cy = rx - 40, ry + 12 + k * 46
        d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=col, outline=BLACK, width=3)
    # 6: unfold the stand, the lid into it, behind the lamp.
    x0, y0, x1, y1 = BOX["s6"]
    fz, oz = CELL["s6_folded"], CELL["s6_open"]
    place(pg, dr["s6_folded"], (x0 + 80, y0 + 10, x0 + 80 + fz[0], y0 + 10 + fz[1]), "cc")
    arrow(d, (x0 + 90 + fz[0], y0 + 10 + fz[1] // 2), (x0 + 170 + fz[0], y0 + 10 + fz[1] // 2), w=12, head=32)
    place(pg, dr["s6_open"], (x0 + 180 + fz[0], y0, x0 + 180 + fz[0] + oz[0], y0 + oz[1]), "cc")
    lz = CELL["s6_lid"]
    q = place(pg, dr["s6_lid"], (x0, y1 - lz[1], x0 + lz[0], y1), "lb")
    a0, a1 = (q(*p_) for p_ in ex["s6_arrow"])
    arrow(d, a0, a1, w=12, head=32)
    place(pg, dr["display"], (x1 - CELL["display"][0], y0, x1, y1), "rc")
    # 7: back in the box, the lid on.
    x0, y0, x1, y1 = BOX["s7"]
    place(pg, dr["s7"], (x0, y0 + 90, x1, y0 + 90 + CELL["s7"][1]), "ct")
    q = place(pg, dr["s7_lid"], (x0, y1 - CELL["s7_lid"][1], x1, y1), "cb")
    a1, a0 = (q(*p_) for p_ in ex["s1_arrow"])
    arrow(d, a0, a1, w=12, head=32)
    return pg


def print_sheet(front: Image.Image, back: Image.Image) -> Image.Image:
    """One Letter page, printed on one side: the back of the card on top, the front below. Cut on the lower dashed
    line, fold on the middle one with the print outside: the fold is the card's top edge, and turning the card over
    top to bottom shows the back the right way up."""
    pg = Image.new("RGBA", SHEET, (255, 255, 255, 255))
    pg.alpha_composite(back, (0, 0))
    pg.alpha_composite(front, (0, CARD[1]))
    d = ImageDraw.Draw(pg)
    for y, col, dash in ((CARD[1], (190, 190, 190), 18), (2 * CARD[1], (60, 60, 60), 30)):
        for x in range(0, SHEET[0], 2 * dash):
            d.line([(x, y), (x + dash, y)], fill=col, width=3)
    d.text((M0, 2 * CARD[1] + 24), "✂", font=ImageFont.truetype(SYMBOLS, 70), fill=(60, 60, 60))
    return pg


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "taipei101-lamp" / "instructions")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    dr, ex = drawings(args.out / "work")
    front, back = card_front(dr), card_back(dr, ex)
    front.convert("RGB").save(args.out / "card-front.png")
    back.convert("RGB").save(args.out / "card-back.png")
    sheet = print_sheet(front, back).convert("RGB")
    sheet.save(args.out / "print-sheet.png")
    pdf = args.out / "taipei101-lamp-instructions-card.pdf"
    sheet.save(pdf, resolution=DPI)
    print("wrote", pdf)


if __name__ == "__main__":
    main()
