"""Battle discs: the cat tops (Allen's concept sheet "Cat tops", second pass, 2026-12-12), drawn from above.

Each top is the cat itself: one body, seven costumes, no round background. Coordinates in mm on the piece, the base's
centre at (0, 0), the cat's front (the top of his drawings) towards +y. The hexagon plug's corners, and so the base's
ports when it is plugged in, point at 90 degrees (the front) and every 60 degrees from there: 30, 90, 150, 210, 270
and 330: the front, the back and four diagonals.

Weapons (Allen: "the weapons of those need to come out more"): every part that sticks out past the 40 mm circle points
at a port and reaches REACH mm from the centre (14 mm past the base, like C6, the longest arm he flicked and called
fine). The concept drawings reach 23 to 28 mm.

This file draws the tops (the proposal sheet). Each part carries a colour and a mound height for the 3D tops.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import shapely.affinity as sa
import shapely.geometry as sg
from shapely.ops import unary_union

R_BASE = 20.0             # the shared 40 mm circle
REACH = 34.0              # weapon tips, mm from the centre (14 mm past the base)
PLUM = "#3a2e4c"          # one plum outline everywhere
OUTLINE = 0.6             # mm, the plum outline as drawn on the sheet

COAT = {"catcat": "#f6ad4f", "unicorn": "#fbfbfd", "princess": "#fbeccb", "wizard": "#625b78",
        "mermaid": "#fdf6ea", "fairy": "#f9e38f", "shield": "#c99868"}
COLOURS = dict(white="#ffffff", pink="#f7a8bf", gold="#f6c945", purple="#8a6fd8", teal="#3cc0ad", teal_dark="#2a9d8f",
               wing="#cfe6fa", steel="#a6b6d6", brown="#a5703f", orb="#7fd4f5", dress="#f7b8d0", orange="#e98a3a",
               coral="#f38b6c", rainbow=["#f7a8bf", "#f9e38f", "#9fe0c8", "#a9c8f5"], calico="#e5a25d")


@dataclass
class Shape:
    name: str
    geom: sg.base.BaseGeometry
    colour: str
    height: float            # top of the mound above the base's top, mm (1 to 5)
    weapon: bool = False     # sticks out past the 40 mm circle (drops 1.0 mm from 20.4 mm out)


def ellipse(cx, cy, rx, ry, rot=0.0):
    e = sa.scale(sg.Point(0, 0).buffer(1.0, quad_segs=32), rx, ry)
    return sa.translate(sa.rotate(e, rot, origin=(0, 0)), cx, cy)


def stroke(points, width):
    return sg.LineString(points).buffer(width / 2, quad_segs=16)


def curve(p0, p1, p2, p3, n=40):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = map(np.array, (p0, p1, p2, p3))
    return ((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3).tolist()


def polar(r, deg):
    return (r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)))


def taper(deg, r0, r1, w0, w1, tip_round=None):
    """A straight part along the direction deg, from r0 to r1 (its far end, round included), width w0 to w1."""
    tr = w1 / 2 if tip_round is None else tip_round
    a = math.radians(deg)
    u, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    c1 = (r1 - tr) * u
    pts = [r0 * u + n * w0 / 2, c1 + n * w1 / 2, c1 - n * w1 / 2, r0 * u - n * w0 / 2]
    return unary_union([sg.Polygon(pts), sg.Point(*c1).buffer(tr, quad_segs=24)])


# --- the one body -------------------------------------------------------------------------------------------------

HEAD = (0.0, 7.0, 9.0, 8.0)      # centre x, y, radius x, y
BODY = (0.0, -6.5, 10.0, 8.5)


def ears(colour, inner="#f7b3c4"):
    out = []
    for s in (-1, 1):
        ear = sg.Polygon([(s * 8.4, 9.0), (s * 6.8, 17.6), (s * 1.6, 13.6)]).buffer(0.9, quad_segs=12)
        inside = sg.Polygon([(s * 7.2, 10.6), (s * 6.6, 15.4), (s * 3.6, 13.2)]).buffer(0.4, quad_segs=8)
        out += [Shape(f"ear {'lr'[s > 0]}", ear, colour, 3.5), Shape(f"ear inside {'lr'[s > 0]}", inside, inner, 3.6)]
    return out


def face(eyes="smile", eye_colour="#3fae5a"):
    """Eyes, nose, mouth and blush, as small shapes on the head (plum, pink)."""
    hx, hy = HEAD[0], HEAD[1]
    out = []
    for s in (-1, 1):
        if eyes == "smile":                              # closed happy eyes: little arches
            arc = [(hx + s * 3.6 + 1.5 * math.cos(t), hy + 0.6 + 1.1 * math.sin(t)) for t in np.linspace(0.2, math.pi - 0.2, 12)]
            out.append(Shape("eye", stroke(arc, 0.7), PLUM, 4.2))
        else:
            out.append(Shape("eye", ellipse(hx + s * 3.6, hy + 0.8, 1.5, 1.8), PLUM, 4.2))
            out.append(Shape("iris", ellipse(hx + s * 3.6, hy + 0.8, 1.0, 1.3), eye_colour, 4.25))
            out.append(Shape("pupil", ellipse(hx + s * 3.6, hy + 0.8, 0.35, 0.9), PLUM, 4.3))
        out.append(Shape("blush", ellipse(hx + s * 5.4, hy - 1.6, 1.3, 0.8), "#f7a8bf", 4.15))
        whisk = [stroke([(hx + s * 6.0, hy - 0.4 + k * 0.9), (hx + s * 10.0, hy + k * 1.4)], 0.35) for k in (-1, 0)]
        out.append(Shape("whiskers", unary_union(whisk), PLUM, 4.2))
    out.append(Shape("nose", sg.Polygon([(hx - 0.9, hy - 1.0), (hx + 0.9, hy - 1.0), (hx, hy - 2.0)]).buffer(0.2),
                     "#f27fa0", 4.3))
    mouth = [(hx - 1.8 + 0.9 * math.cos(t), hy - 2.6 + 0.8 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 10)]
    mouth += [(hx + 0.9 * math.cos(t), hy - 2.6 + 0.8 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 10)]
    out.append(Shape("mouth", stroke(mouth, 0.5), PLUM, 4.2))
    return out


def body(kind, tail=True, tail_colour=None, belly=True):
    coat = COAT[kind]
    out = []
    if tail:
        t = stroke(curve((7.0, -11.5), (16.5, -10.0), (16.5, -3.0), (12.2, 0.5)), 3.6)
        out.append(Shape("tail", t, tail_colour or coat, 2.5))
    if belly:
        out.append(Shape("body", ellipse(*BODY), coat, 3.0))
    out.append(Shape("head", ellipse(*HEAD), coat, 4.0))
    for s in (-1, 1):
        out.append(Shape("paw", ellipse(s * 3.4, -1.4, 2.2, 1.7), COLOURS["white"], 3.4))
    return out


# --- seven costumes -----------------------------------------------------------------------------------------------

def catcat():
    out = body("catcat", tail_colour="#f7c27c")
    out += [Shape("collar", stroke(curve((-5.5, -1.0), (-2.0, -2.6), (2.0, -2.6), (5.5, -1.0)), 1.4), COLOURS["coral"], 3.3),
            Shape("bell", sg.Point(0, -2.9).buffer(1.1), COLOURS["gold"], 3.5),
            Shape("heart", sg.Polygon([(0, -13.0), (-2.6, -10.0), (-1.6, -8.6), (0, -9.4), (1.6, -8.6), (2.6, -10.0)])
                  .buffer(0.5), "#e98a3a", 3.1)]
    out += ears(COAT["catcat"]) + face("open", "#3fae5a")
    return out, "Pawn: nothing past the base, a bare ledge all round"


def unicorn():
    out = body("unicorn", tail_colour=COLOURS["rainbow"][1])
    horn = taper(90, 10.5, REACH, 6.0, 3.0)                       # out the front port, 14 mm past the base
    out += ears(COAT["unicorn"]) + face("smile")
    out.append(Shape("horn", horn, COLOURS["gold"], 2.0, weapon=True))
    for k in range(4):                                             # the horn's twist lines
        y = 14.0 + k * 4.6
        out.append(Shape("horn line", stroke([(-1.6 + 0.05 * k, y), (1.6 - 0.05 * k, y + 1.4)], 0.45), PLUM, 2.05))
    return out, "Horn out the front, 14 mm past the base"


def princess():
    dress = sg.Point(0, 0).buffer(R_BASE + 0.4, quad_segs=64)      # a dome to the edge, ending in the 1 mm lip
    out = [Shape("dress", dress, COLOURS["dress"], 2.2),
           Shape("dress trim", sg.Point(0, 0).buffer(17.0).exterior.buffer(0.3), "#ffffff", 2.0)]
    out += [Shape("head", ellipse(*HEAD), COAT["princess"], 4.0)]
    out += ears(COAT["princess"]) + face("open", "#5aa7e8")
    crown = sg.Polygon([(-4.0, 13.0), (-4.2, 17.0), (-2.0, 15.2), (0, 18.0), (2.0, 15.2), (4.2, 17.0), (4.0, 13.0)])
    out.append(Shape("crown", crown.buffer(0.4), COLOURS["gold"], 4.6))
    bow = unary_union([sg.Polygon([(0, -15.0), (-3.6, -13.2), (-3.6, -16.8)]), sg.Polygon([(0, -15.0), (3.6, -13.2), (3.6, -16.8)])])
    out.append(Shape("bow", bow.buffer(0.5), "#ef6f9a", 2.6))
    return out, "Dome to the edge all round, ending in the lip"


def wizard():
    out = body("wizard", tail_colour="#ece6da")
    # a lever out the front-right port: held by the right paw, between the head and the body as in his drawing, out
    # through the port at 30 degrees; the orb's far side 34 mm from the centre
    grip, port = np.array([5.0, -2.6]), np.array(polar(R_BASE, 30))
    u = (port - grip) / np.hypot(*(port - grip))
    t = next(t for t in np.arange(0, 30, 0.01) if np.hypot(*(port + (t + 4.0) * u)) >= REACH)
    orb_c = port + t * u
    staff = stroke([tuple(grip - 3.0 * u), tuple(orb_c)], 3.4)
    orb = sg.Point(*orb_c).buffer(4.0, quad_segs=24)
    out.append(Shape("staff", staff, COLOURS["brown"], 2.0, weapon=True))
    out.append(Shape("orb", orb, COLOURS["orb"], 2.0, weapon=True))
    out += ears(COAT["wizard"]) + face("open", "#f5c542")
    hat = unary_union([ellipse(0, 12.0, 8.6, 3.6),
                       sg.Polygon(curve((-6.0, 12.0), (-4.0, 19.0), (2.0, 17.5), (7.5, 19.6)) + [(5.5, 12.0)])])
    out.append(Shape("hat", hat.buffer(0.3), COLOURS["purple"], 5.0))
    out.append(Shape("hat band", stroke(curve((-7.2, 11.4), (-3.0, 10.2), (3.0, 10.2), (7.2, 11.4)), 1.3), COLOURS["gold"], 5.0))
    return out, "Staff out the front-right port, orb 14 mm past the base"


def mermaid():
    out = [Shape("tail", unary_union([ellipse(0, -7.0, 9.6, 8.8), taper(270, 8.0, REACH - 5.0, 11.0, 4.6)]),
                 COLOURS["teal"], 3.0, weapon=True)]
    fin = unary_union([ellipse(-5.2, -REACH + 4.6, 6.2, 3.0, -28), ellipse(5.2, -REACH + 4.6, 6.2, 3.0, 28)])
    out.append(Shape("fin", fin, "#7fdccb", 2.0, weapon=True))
    for k in range(3):                                             # scales: little waves
        y = -6.0 - k * 3.0
        wave = [(x, y + 0.45 * math.sin(x * 1.6)) for x in np.linspace(-6.5 + k, 6.5 - k, 30)]
        out.append(Shape("scales", stroke(wave, 0.45), "#ffffff", 3.05))
    out.append(Shape("waist", stroke([(-8.6, -1.8), (8.6, -1.8)], 1.2), COLOURS["gold"], 3.2))
    out += [Shape("head", ellipse(*HEAD), COAT["mermaid"], 4.0),
            Shape("patch", ellipse(-4.6, 12.0, 3.4, 2.4, 20).intersection(ellipse(*HEAD)), COLOURS["calico"], 4.05),
            Shape("patch", ellipse(5.8, 12.4, 2.4, 2.0).intersection(ellipse(*HEAD)), "#6b4a3a", 4.05)]
    for s in (-1, 1):
        out.append(Shape("paw", ellipse(s * 3.4, -0.6, 2.2, 1.7), "#ffffff", 3.4))
    out += ears(COAT["mermaid"]) + face("smile")
    return out, "Tail fin out the back port, 14 mm past the base"


def fairy():
    out = []
    # wings at the four diagonal ports, 30 and 150 (upper), 210 and 330 (lower): opposite pairs through the centre,
    # so she stays balanced when she spins
    for deg, reach, w in ((30, REACH, 12.0), (150, REACH, 12.0), (210, REACH - 3.0, 9.5), (330, REACH - 3.0, 9.5)):
        c = polar((reach + 8.0) / 2 + 1.0, deg)
        wing = unary_union([ellipse(c[0], c[1], (reach - 8.0) / 2 - 1.0, w / 2, deg), taper(deg, 7.0, 16.0, 6.0, 6.0)])
        vein = stroke([polar(12.0, deg), polar(reach - 4.0, deg)], 0.45)
        out += [Shape("wing", wing, COLOURS["wing"], 2.0, weapon=True), Shape("wing vein", vein, "#ffffff", 2.05, weapon=True)]
    out += body("fairy", tail_colour="#fff4cc")
    out += ears(COAT["fairy"]) + face("smile")
    for x, col in ((-3.2, COLOURS["pink"]), (0.0, "#ffffff"), (3.2, "#b59cf0")):
        out.append(Shape("flower", sg.Point(x, 15.2).buffer(1.5), col, 4.4))
        out.append(Shape("flower middle", sg.Point(x, 15.2).buffer(0.6), COLOURS["gold"], 4.45))
    return out, "Four wings at the diagonal ports, 14 and 11 mm past the base"


def shield():
    out = body("shield", tail_colour="#f2e3cf")
    ring = sg.Point(0, 0).buffer(R_BASE + 0.4, quad_segs=64).difference(sg.Point(0, 0).buffer(17.5, quad_segs=64))
    wedge = sg.Polygon([(0, 0), polar(40, 30), polar(40, 60), polar(40, 90), polar(40, 120), polar(40, 150)])
    wall = ring.intersection(wedge)
    ends = unary_union([sg.Point(*polar(18.95, a)).buffer(1.45) for a in (30, 150)]).intersection(ring)
    out.append(Shape("wall", unary_union([wall, ends]), COLOURS["steel"], 5.0))
    for a in (45, 65, 90, 115, 135):
        out.append(Shape("rivet", sg.Point(*polar(18.9, a)).buffer(0.55), "#ffffff", 5.05))
    out += ears(COAT["shield"]) + face("open", "#e0a030")
    helmet = ellipse(0, 12.4, 7.6, 3.6).union(sg.box(-7.6, 10.4, 7.6, 12.4))
    out.append(Shape("helmet", helmet.intersection(ellipse(*HEAD).buffer(0.6)), "#b7c3dc", 4.4))
    return out, "Wall flush with the edge across the front, 30 to 150 degrees"


KINDS = {"catcat": ("Cat-cat", catcat), "unicorn": ("Unicorn cat", unicorn), "princess": ("Princess cat", princess),
         "wizard": ("Wizard cat", wizard), "mermaid": ("Mermaid cat", mermaid), "fairy": ("Fairy cat", fairy),
         "shield": ("Shield cat", shield)}
PORTS = [30 + 60 * k for k in range(6)]


def reach(shapes) -> float:
    pts = np.vstack([np.asarray(s.geom.exterior.coords) if s.geom.geom_type == "Polygon" else
                     np.vstack([np.asarray(g.exterior.coords) for g in s.geom.geoms]) for s in shapes])
    return float(np.hypot(pts[:, 0], pts[:, 1]).max())


def sheet(out_png: str):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path

    def patch(geom, **kw):
        polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
        verts, codes = [], []
        for pg in polys:
            for ring in [pg.exterior, *pg.interiors]:
                c = np.asarray(ring.coords)
                verts += c.tolist()
                codes += [Path.MOVETO] + [Path.LINETO] * (len(c) - 2) + [Path.CLOSEPOLY]
        return PathPatch(Path(verts, codes), **kw)

    fig, axes = plt.subplots(2, 4, figsize=(16, 8.6))
    for ax, (key, (title, make)) in zip(axes.flat, KINDS.items()):
        shapes, note = make()
        ax.add_patch(plt.Circle((0, 0), R_BASE, fc="#ecebe8", ec="#9b9b9b", lw=0.8))
        ax.add_patch(plt.Circle((0, 0), REACH, fill=False, ec="#c9c9c9", lw=0.6, ls=":"))
        for a in PORTS:
            x0, y0 = polar(R_BASE, a)
            ax.plot([x0], [y0], "o", ms=3, color="#9b9b9b")
        for s in sorted(shapes, key=lambda s: s.height):
            ax.add_patch(patch(s.geom, fc=s.colour, ec=PLUM, lw=1.1, joinstyle="round"))
        ax.set_xlim(-38, 38); ax.set_ylim(-38, 38); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(f"{title}\n{note}", fontsize=9.5)
    ax = axes.flat[-1]
    ax.axis("off")
    ax.text(0.0, 0.95, "Cat tops, from above, true scale", fontsize=12, weight="bold", va="top", transform=ax.transAxes)
    ax.text(0.0, 0.82, "Grey disc: the base (40 mm). Grey dots: the six\nports. Dotted circle: 34 mm from the centre,\n"
            "14 mm past the base, the reach of every\nweapon (C6's arm, the longest you flicked).\n\n"
            "The top of each drawing is the front.\nEvery weapon tip is rounded (no points).",
            fontsize=9.5, va="top", transform=ax.transAxes)
    fig.tight_layout()
    fig.savefig(out_png, dpi=150)
    return out_png


if __name__ == "__main__":
    import sys
    print(sheet(sys.argv[1] if len(sys.argv) > 1 else "cat-tops.png"))
