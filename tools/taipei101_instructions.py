"""Taipei 101 lamp: assembly instructions in the style of flat-pack furniture booklets (Allen, 2026-12-05: "an
instruction sheet like that of ikea furniture for assembling the lamp and include displaying the lid"). Mostly
pictures: line drawings of our own 3D models (`line_drawing.py`), big step numbers, arrows, close-up circles, check
and cross badges, very few words.

Pages (US Letter, printed at actual size; folded in thirds, 216 x 93 mm, it should lie on top of the things in the
gift box: not tried):
1. cover: the lamp with the box lid on its folding stand behind it;
2. what is in the box, one person, no tools, hold the tower low (not by the spire);
3. steps 1-4: open the box; the light into the stand, glowing side down; turn the stand over; the tower into the socket;
4. steps 5-7: plug in and switch on (the remote changes the colour); stand the lid in the folding stand behind the lamp;
   how it all goes back in the box.

The folding stand is drawn as a generic folding phone stand (Allen prints one from MakerWorld; not our model).

    python -I tools/taipei101_instructions.py [--out output/taipei101-lamp/instructions]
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
PAGE = (2550, 3300)                     # US Letter at 300 dpi
MARGIN = 150
BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
REG = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
HANZI = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 3)
BLACK = (20, 20, 20)
GRAYS = dict(white=255, light=232, alu=222, mid=160, dark=120)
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


def paste(page: Image.Image, pic: Image.Image, xy, scale=1.0):
    if scale != 1.0:
        pic = pic.resize((round(pic.width * scale), round(pic.height * scale)), Image.LANCZOS)
    page.alpha_composite(pic, (int(xy[0]), int(xy[1])))
    return (int(xy[0]), int(xy[1]))


def trim(pic: Image.Image, pad=6):
    a = np.asarray(pic)[..., 3]
    ys, xs = np.where(a > 8)
    box = (max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, pic.width), min(ys.max() + pad, pic.height))
    return pic.crop(box), (box[0], box[1])


def zoom_bubble(page: Image.Image, pic: Image.Image, src_c, bubble_c, r, src_r=None):
    """A close-up circle: `pic` (already drawn at the bigger scale, its centre on the point) cut to a circle at
    bubble_c, with a small circle round the point on the main drawing and lines joining the two."""
    d = ImageDraw.Draw(page)
    mask = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    tile = Image.new("RGBA", (2 * r, 2 * r), (255, 255, 255, 255))
    tile.alpha_composite(pic, (r - pic.width // 2, r - pic.height // 2))
    page.paste(tile, (bubble_c[0] - r, bubble_c[1] - r), mask)
    if src_r:
        ring(d, src_c, src_r, 6)
        v = np.subtract(bubble_c, src_c)
        L = np.linalg.norm(v)
        u = v / L
        n = np.array([-u[1], u[0]])
        for sgn in (-1, 1):
            # tangent-ish lines from the small circle to the big one
            p0 = np.asarray(src_c) + n * sgn * src_r
            p1 = np.asarray(bubble_c) + n * sgn * r
            d.line([tuple(p0), tuple(p1)], fill=BLACK, width=5)
        page.paste(tile, (bubble_c[0] - r, bubble_c[1] - r), mask)
    ring(d, bubble_c, r, 9)


def step_number(d, x, y, n):
    d.text((x, y), str(n), font=font(150), fill=BLACK)


# ----------------------------------------------------------------------------------------------- the drawings

def drawings(work: Path) -> dict:
    lamp, info = lamp_pieces()
    W, Wn, Wl = dict(tone=GRAYS["white"]), dict(tone=GRAYS["light"]), dict(tone=GRAYS["alu"])
    lid_body, lid_gold = lid_pieces()
    LID, GOLD = dict(tone=GRAYS["dark"], mode="outline"), dict(tone=GRAYS["light"], mode="none")
    pk = puck()
    items = []

    # Cover and step 6: the lamp, and behind it to the right the lid on its folding stand, by a wall.
    lid_x, lid_y = 110.0, 95.0
    fs = folding_stand(True)["stand"].translate([lid_x, lid_y, 0])
    lb, lg = lid_on_stand(lid_body, lid_gold, lid_x, lid_y)
    shown = {"tower": (lamp["tower"], W), "stand": (lamp["stand"], W), "name": (lamp["name"], Wn),
             "fstand": (fs, W), "lid": (lb, LID), "gold": (lg, GOLD)}
    items.append(("cover", shown, LD.View(az=-24, el=14, w=2400, h=2600, scale=8.6, center=(62, 40, 120))))
    wall = M.cube([400.0, 6.0, 250.0]).translate([-110.0, lid_y + 62.0, 0])
    items.append(("display", dict(shown, wall=(wall, W)),
                  LD.View(az=-30, el=20, w=1500, h=1400, scale=3.0, center=(60, 60, 115))))

    # Parts.
    items.append(("p_tower", {"tower": (lamp["tower"].translate([0, 0, -12.0]), W)},
                  LD.View(az=-30, el=14, w=420, h=1150, scale=4.5)))
    items.append(("p_stand", {"stand": (lamp["stand"], W), "name": (lamp["name"], Wn)},
                  LD.View(az=-30, el=26, w=640, h=480, scale=6.0)))
    cab = cable_from_puck([(0, 29.5, 1.6), (0, 55, 1.6), (25, 80, 1.6), (70, 80, 1.6), (95, 70, 1.6)])
    cab2 = cable_from_puck([(145, 70, 1.6), (175, 72, 1.6), (205, 60, 1.6), (225, 40, 1.6)])
    light = {"puck": (pk["puck"], Wl), "lens": (pk["lens"], W), "cable": (cab, W),
             "cable2": (cab2, W), "switch": (switch_box(120, 70, 0), W), "plug": (usb_plug(240, 25, 0, -60), W)}
    items.append(("p_light", light, LD.View(az=-20, el=42, w=1000, h=620, scale=3.6)))
    rb, rk = remote()
    items.append(("p_remote", {"remote": (rb, dict(tone=GRAYS["mid"])), "keys": (rk, W)},
                  LD.View(az=-20, el=50, w=440, h=520, scale=4.6)))
    items.append(("p_lid", {"lid": (lid_body, LID), "gold": (lid_gold, GOLD)},
                  LD.View(az=-15, el=48, w=1000, h=560, scale=3.6)))
    items.append(("p_fstand", {"fstand": (folding_stand(False)["stand"], W)},
                  LD.View(az=-30, el=30, w=440, h=380, scale=4.2)))

    # Hold it low: the tower alone, small.
    items.append(("hold", {"tower": (lamp["tower"].translate([0, 0, -12.0]), W)},
                  LD.View(az=-30, el=10, w=330, h=900, scale=3.6)))

    # Step 1: the box open, the lid lifted off from the front notch.
    bx = box_pieces()
    BOX = dict(tone=GRAYS["mid"])
    lb1 = M.batch_boolean([bx["lid"]], m3d.OpType.Add)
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
    items.append(("s1", dict(box1, lid=(lift(lb1), LID), gold=(lift(bx["gold"]), GOLD)),
                  LD.View(az=-22, el=34, w=1080, h=900, scale=3.6)))
    # Step 7: everything in its place, from above.
    items.append(("s7", box1, LD.View(az=0, el=89.9, w=1120, h=620, scale=4.5)))

    # Step 2: the stand upside down, the light above it, glowing side down, its notch toward the slot.
    flip = lambda s: s.rotate([0, 180, 0]).translate([0, 0, T.PH])
    pk_down = {k: v.rotate([0, 180, 0]).translate([0, 0, T.PH + 55.0]) for k, v in pk.items()}
    cab_up = cable_from_puck([(0, 27.5, T.PH + 55 + 6.3), (0, 44, T.PH + 55 + 6.3), (0, 62, T.PH + 40),
                              (0, 72, T.PH + 10)])
    s2 = {"stand": (flip(lamp["stand"]), W), "name": (flip(lamp["name"]), Wn), "puck": (pk_down["puck"], Wl),
          "spot": (pk_down["spot"], dict(tone=GRAYS["mid"])), "cable": (cab_up, W)}
    items.append(("s2", s2, LD.View(az=-28, el=34, w=1000, h=900, scale=6.2, center=(0, 10, 38))))
    # side views of the light for the right-way / wrong-way insets
    items.append(("puck_side", {"puck": (pk["puck"], Wl), "lens": (pk["lens"], W)},
                  LD.View(az=0, el=6, w=420, h=150, scale=5.6)))

    # Step 3: turned over, right side up, the cable out of the slot at the back.
    in_pocket = {k: v.translate([0, 0, 0.3]) for k, v in pk.items()}
    cab3 = cable_from_puck([(0, 27.5, 2.2), (0, 40.0, 2.2), (0, 52.0, 1.8), (6, 66.0, 1.6), (30, 76.0, 1.6),
                            (68, 80.0, 1.6)])
    up3 = {"stand": (lamp["stand"], W), "name": (lamp["name"], Wn), "cable": (cab3, W),
           "puck": (in_pocket["puck"], Wl)}
    items.append(("s3", up3, LD.View(az=-28, el=30, w=760, h=640, scale=6.0, center=(0, 20, 10))))
    items.append(("s3_flip", {"stand": (flip(lamp["stand"]), W), "name": (flip(lamp["name"]), Wn),
                              "puck": (in_pocket["puck"].rotate([0, 180, 0]).translate([0, 0, T.PH]), Wl),
                              "cable": (cab3.rotate([0, 180, 0]).translate([0, 0, T.PH]), W)},
                  LD.View(az=-28, el=30, w=520, h=440, scale=3.6, center=(0, 20, 10))))

    # Step 4: the tower lowered into the socket.
    s4 = {"tower": (lamp["tower"].translate([0, 0, 60.0]), W), "stand": (lamp["stand"], W),
          "name": (lamp["name"], Wn), "cable": (cab3, W)}
    items.append(("s4", s4, LD.View(az=-28, el=18, w=620, h=1480, scale=4.4, center=(0, 0, 150))))
    items.append(("s4_zoom", {"tower": (lamp["tower"].translate([0, 0, 14.0]), W), "stand": (lamp["stand"], W),
                              "name": (lamp["name"], Wn)},
                  LD.View(az=-28, el=40, w=600, h=600, scale=9.0, center=(0, 0, 26))))

    # Step 5: plugged in, switched on.
    cab5 = cable_from_puck([(0, 27.5, 2.2), (0, 40.0, 2.2), (0, 70.0, 2.2), (6, 92.0, 1.6), (40, 112, 1.6),
                            (90, 118, 1.6), (125, 112, 1.6)])
    cab5b = cable_from_puck([(175, 112, 1.6), (205, 110, 1.6), (232, 98, 1.6), (246, 86, 1.6)])
    s5 = {"tower": (lamp["tower"], W), "stand": (lamp["stand"], W), "name": (lamp["name"], Wn),
          "cable": (cab5 + cab5b, W), "switch": (switch_box(150, 112, 0), W),
          "plug": (usb_plug(244, 84, 0, -50), W), "adapter": (usb_adapter(282, 46, -50), W)}
    items.append(("s5", s5, LD.View(az=-26, el=18, w=1350, h=1250, scale=3.9, center=(110, 40, 112))))
    items.append(("s5_remote", {"remote": (rb, dict(tone=GRAYS["mid"])), "keys": (rk, W)},
                  LD.View(az=-25, el=40, w=360, h=430, scale=3.6)))

    # Step 6: unfold the stand; the lid into it.
    items.append(("s6_folded", {"fstand": (folding_stand(False)["stand"], W)},
                  LD.View(az=-35, el=28, w=360, h=300, scale=3.2)))
    items.append(("s6_open", {"fstand": (folding_stand(True)["stand"], W)},
                  LD.View(az=-35, el=20, w=380, h=380, scale=3.2)))
    lb6, lg6 = lid_on_stand(lid_body, lid_gold, 0, 0)
    up6 = lambda s: s.translate([0, -40.0 * math.cos(math.radians(STAND_ANGLE)), 40.0 * math.sin(math.radians(STAND_ANGLE))])
    tb = up6(lb6).bounding_box()
    slide = np.array([0.0, math.cos(math.radians(STAND_ANGLE)), -math.sin(math.radians(STAND_ANGLE))])
    top_edge = np.array([20.0, tb[4], tb[5]])
    s6_arrow = (tuple(top_edge - slide * 70), tuple(top_edge - slide * 14))
    items.append(("s6_lid", {"fstand": (folding_stand(True)["stand"], W), "lid": (up6(lb6), LID), "gold": (up6(lg6), GOLD)},
                  LD.View(az=-30, el=16, w=900, h=700, scale=2.9, center=(0, 0, 80))))
    return LD.draw_many(items, work), dict(lid_x=lid_x, lid_y=lid_y, s1_arrow=s1_arrow, s6_arrow=s6_arrow)


# ----------------------------------------------------------------------------------------------- pages

def new_page():
    return Image.new("RGBA", PAGE, (255, 255, 255, 255))


def page_number(d, n):
    f = font(46, REG)
    x = PAGE[0] - MARGIN - 40 if n % 2 else MARGIN
    d.text((x, PAGE[1] - MARGIN + 30), str(n), font=f, fill=BLACK)


def cover(dr, ex) -> Image.Image:
    pg = new_page()
    d = ImageDraw.Draw(pg)
    d.text((MARGIN, MARGIN - 10), "TAIPEI 101", font=font(190), fill=BLACK)
    d.text((MARGIN + 6, MARGIN + 215), "台北101", font=font(92, *HANZI), fill=BLACK)
    pic, proj = dr["cover"]
    pic, off = trim(pic)
    x = (PAGE[0] - pic.width) // 2
    y = PAGE[1] - MARGIN - 120 - pic.height
    paste(pg, pic, (x, y))
    page_number(d, 1)
    return pg


def parts_page(dr) -> Image.Image:
    pg = new_page()
    d = ImageDraw.Draw(pg)
    f1 = font(64)
    # Frame round the parts, like the parts list.
    top, bottom = MARGIN, 1960
    d.rounded_rectangle([MARGIN, top, PAGE[0] - MARGIN, bottom], radius=30, outline=BLACK, width=7)
    cells = [("p_tower", (MARGIN + 60, top + 60)), ("p_stand", (MARGIN + 520, top + 120)),
             ("p_remote", (MARGIN + 1380, top + 70)), ("p_fstand", (MARGIN + 1830, top + 120)),
             ("p_light", (MARGIN + 470, top + 650)), ("p_lid", (MARGIN + 520, top + 1190))]
    for name, (x, y) in cells:
        pic, _ = trim(dr[name][0])
        paste(pg, pic, (x, y + 70))
        d.text((x, y), "1x", font=f1, fill=BLACK)
    # One person, no tools.
    y0 = 2090
    d.rounded_rectangle([MARGIN, y0, MARGIN + 520, y0 + 470], radius=30, outline=BLACK, width=7)
    person(d, MARGIN + 170, y0 + 410, 1.05)
    d.text((MARGIN + 300, y0 + 190), "1x", font=font(80), fill=BLACK)
    d.rounded_rectangle([MARGIN + 580, y0, MARGIN + 1100, y0 + 470], radius=30, outline=BLACK, width=7)
    screwdriver(d, MARGIN + 840, y0 + 300, 1.4)
    badge(d, (MARGIN + 990, y0 + 110), False, 58)
    # Hold the tower low, not by the spire.
    hx = MARGIN + 1160
    d.rounded_rectangle([hx, y0, PAGE[0] - MARGIN, PAGE[1] - MARGIN - 60], radius=30, outline=BLACK, width=7)
    pic, proj = dr["hold"]
    tpic, off = trim(pic)
    for i, ok in enumerate((False, True)):
        px = hx + 90 + i * 560
        py = y0 + 110
        paste(pg, tpic, (px, py))
        if ok:
            c = (px + tpic.width // 2, py + int(tpic.height * 0.80))
            ring(d, c, 120, 8)
            badge(d, (c[0] + 200, c[1] - 40), True)
        else:
            c = (px + tpic.width // 2, py + int(tpic.height * 0.10))
            ring(d, c, 110, 8)
            badge(d, (c[0] + 190, c[1] + 20), False)
    page_number(d, 2)
    return pg


def steps_1_4(dr, ex) -> Image.Image:
    pg = new_page()
    d = ImageDraw.Draw(pg)
    mid_x, mid_y = PAGE[0] // 2, 1560
    d.line([(MARGIN, mid_y), (PAGE[0] - MARGIN, mid_y)], fill=BLACK, width=4)
    d.line([(mid_x, MARGIN), (mid_x, PAGE[1] - MARGIN - 60)], fill=BLACK, width=4)
    # 1: open the box.
    step_number(d, MARGIN, MARGIN - 20, 1)
    pic, proj = dr["s1"]
    tp, off = trim(pic)
    ox, oy = MARGIN + 20, MARGIN + 330
    paste(pg, tp, (ox, oy))
    a0, a1 = (np.add(proj(*p_), (ox - off[0], oy - off[1])) for p_ in ex["s1_arrow"])
    arrow(d, a0, a1)
    # 2: the light into the upside-down stand, glowing side down.
    step_number(d, mid_x + 40, MARGIN - 20, 2)
    pic, proj = dr["s2"]
    tp, off = trim(pic)
    ox, oy = mid_x + 140, MARGIN + 170
    paste(pg, tp, (ox, oy))
    top = np.add(proj(-48, 0, T.PH + 62), (ox - off[0], oy - off[1]))
    bot = np.add(proj(-48, 0, T.PH + 14), (ox - off[0], oy - off[1]))
    arrow(d, top, bot, w=24, head=64)
    # insets: glowing side down = right, up = wrong
    side, _ = trim(dr["puck_side"][0])
    for i, ok in enumerate((True, False)):
        bx_, by_ = mid_x + 120 + i * 560, 1150
        d.rounded_rectangle([bx_, by_, bx_ + 500, by_ + 340], radius=24, outline=BLACK, width=6)
        sx, sy = bx_ + (500 - side.width) // 2, by_ + (110 if ok else 190)
        paste(pg, side.transpose(Image.FLIP_TOP_BOTTOM) if ok else side, (sx, sy))
        cx = sx + side.width // 2
        if ok:
            rays(d, (cx, sy + side.height - 6), 20, 95, [55, 75, 90, 105, 125], 8)
        else:
            rays(d, (cx, sy + 6), 20, 95, [-55, -75, -90, -105, -125], 8)
        badge(d, (bx_ + 500 - 30, by_ + 30), ok, 50)
    # 3: turn it over, the name to the front.
    step_number(d, MARGIN, mid_y + 40, 3)
    small, _ = trim(dr["s3_flip"][0])
    paste(pg, small, (MARGIN + 30, mid_y + 300))
    curved_arrow(d, (MARGIN + 30 + small.width // 2 + 20, mid_y + 300 + small.height + 40), 230, 160, 20, w=22, head=60)
    big, off3 = trim(dr["s3"][0])
    paste(pg, big, (mid_x - big.width - 40, mid_y + 650))
    # 4: the tower straight down into the socket.
    step_number(d, mid_x + 40, mid_y + 40, 4)
    pic, proj = dr["s4"]
    tp, off = trim(pic)
    ox, oy = mid_x + 180, mid_y + 60
    tp_s = 0.94
    paste(pg, tp, (ox, oy), tp_s)
    q = lambda *p: np.add(np.multiply(np.subtract(proj(*p), off), tp_s), (ox, oy))
    a0, a1 = q(-60, 0, 120), q(-60, 0, 60)
    arrow(d, a0, a1, w=24, head=64)
    zp, zo = dr["s4_zoom"]
    sock = q(0, 0, 20)
    zoom_bubble(pg, zp[0] if isinstance(zp, tuple) else zp, (int(sock[0]), int(sock[1])),
                (PAGE[0] - MARGIN - 300, 2230), 270, 70)
    bx0, by0 = PAGE[0] - MARGIN - 300 + 175, 2230
    arrow(d, (bx0, by0 - 150), (bx0, by0 + 40), w=20, head=54)
    page_number(d, 3)
    return pg


def steps_5_7(dr, ex) -> Image.Image:
    pg = new_page()
    d = ImageDraw.Draw(pg)
    y1, y2 = 1180, 2420
    for y in (y1, y2):
        d.line([(MARGIN, y), (PAGE[0] - MARGIN, y)], fill=BLACK, width=4)
    # 5: plug in, switch on, the remote changes the colour.
    step_number(d, MARGIN, MARGIN - 20, 5)
    pic, proj = dr["s5"]
    tp, off = trim(pic)
    s5 = 0.78
    ox, oy = MARGIN + 160, MARGIN + 30
    paste(pg, tp, (ox, oy), s5)
    q = lambda *p: np.add(np.multiply(np.subtract(proj(*p), off), s5), (ox, oy))
    # glow round the tower
    for z in (70, 120, 170):
        c = q(0, 0, z)
        rays(d, c, 90, 150, [180, 200, 160], 7)
    # press the switch
    sw = q(150, 112, 14)
    arrow(d, (sw[0] + 10, sw[1] - 190), (sw[0] + 2, sw[1] - 22), w=20, head=56)
    # the remote, its signal and the colours
    rp, _ = trim(dr["s5_remote"][0])
    rx, ry = PAGE[0] - MARGIN - rp.width - 60, MARGIN + 250
    paste(pg, rp, (rx, ry))
    tipx, tipy = rx + rp.width // 2 - 30, ry - 10
    for k, rr in enumerate((40, 80, 120)):
        d.arc([tipx - rr, tipy - rr, tipx + rr, tipy + rr], 225, 315, fill=BLACK, width=9)
    for k, col in enumerate(((220, 40, 40), (40, 170, 70), (40, 90, 220), (250, 250, 250))):
        cx, cy = rx - 70, ry + 90 + k * 95
        d.ellipse([cx - 32, cy - 32, cx + 32, cy + 32], fill=col, outline=BLACK, width=5)
    # 6: the lid on the folding stand, behind the lamp.
    step_number(d, MARGIN, y1 + 40, 6)
    f_, _ = trim(dr["s6_folded"][0])
    o_, _ = trim(dr["s6_open"][0])
    paste(pg, f_, (MARGIN + 60, y1 + 270))
    arrow(d, (MARGIN + 80 + f_.width, y1 + 270 + f_.height // 2), (MARGIN + 260 + f_.width, y1 + 270 + f_.height // 2),
          w=22, head=58)
    paste(pg, o_, (MARGIN + 300 + f_.width, y1 + 200))
    lp, lproj = dr["s6_lid"]
    lt, loff = trim(lp)
    ls = 0.78
    lx, ly = MARGIN + 150, y1 + 660
    paste(pg, lt, (lx, ly), ls)
    ql = lambda *p: np.add(np.multiply(np.subtract(lproj(*p), loff), ls), (lx, ly))
    a0, a1 = (ql(*p_) for p_ in ex["s6_arrow"])
    arrow(d, a0, a1, w=22, head=58)
    dp, dproj = dr["display"]
    dt, doff = trim(dp)
    ds = 0.80
    dx, dy = PAGE[0] - MARGIN - int(dt.width * ds) - 10, y1 + 60
    paste(pg, dt, (dx, dy), ds)
    # 7: back in the box.
    step_number(d, MARGIN, y2 + 40, 7)
    sp, _ = trim(dr["s7"][0])
    paste(pg, sp, (MARGIN + 260, y2 + 60), 0.86)
    cp, cproj = dr["s1"]
    ct, coff = trim(cp)
    cs = 0.62
    cx_, cy_ = PAGE[0] - MARGIN - int(ct.width * cs) - 10, y2 + 70
    paste(pg, ct, (cx_, cy_), cs)
    qc = lambda *p: np.add(np.multiply(np.subtract(cproj(*p), coff), cs), (cx_, cy_))
    a1, a0 = (qc(*p_) for p_ in ex["s1_arrow"])
    arrow(d, a0, a1, w=20, head=54)
    page_number(d, 4)
    return pg


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "taipei101-lamp" / "instructions")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    work = args.out / "work"
    dr, ex = drawings(work)
    pages = [cover(dr, ex), parts_page(dr), steps_1_4(dr, ex), steps_5_7(dr, ex)]
    rgb = [p.convert("RGB") for p in pages]
    for i, p in enumerate(rgb, 1):
        p.save(args.out / f"page-{i}.png")
    pdf = args.out / "taipei101-lamp-instructions.pdf"
    rgb[0].save(pdf, save_all=True, append_images=rgb[1:], resolution=DPI)
    print("wrote", pdf)


if __name__ == "__main__":
    main()
