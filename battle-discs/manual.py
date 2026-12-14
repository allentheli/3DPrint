"""Flick Clash 彈指之鬥 (Battle Disc Game 現代鬥片): the game manual, a printable PDF (Allen, 2026-12-14: "Once those r
all done, make a game manual. And we also need to say battle disc game, and also the color is colored after it's
printed by acrylic marker and user can do what they want").

Then (Allen, 2026-12-14): "each get seven, but only one piece from each team play first while the others r on standby
off the field / more than 2 people can play at a time, each controlling their own piece / and also encourage people
to come up with their own house rules etc / and write another section that is a little more nostalgic for this
tradition".

Six Letter pages, everything inside 196 x 262 mm, so it also prints on A4 at actual size:
1. the cover: the name, the two teams (the MakerWorld render), what is in the box, the game in one breath, a
   little history
2. the seven cats (top views of the real pieces) and setting up: one cat each on the table, six on standby
3. how to play: the flicks, captures and outs (side views cut through the real cat-cat on its round base), next cat
   in, winning
4. more players (everyone for themselves, one cat each on the table) and house rules (ideas, several from his
   research brief: the burrow rule, for keeps, small hands, the grown-up handicap; lines to write their own)
5. making a set: printing, colouring with acrylic markers (any way you like), gluing each cat on its base, the box
6. remember 鬥片? (a nostalgic page, every detail from his research brief), in English and in Traditional
   Chinese (his ask), both read from the MakerWorld page text; the little history is on the cover

The drawings are SVG made from the real pieces (projections and sections of the printed parts), so they print sharp;
a cat that rests on another rests where the shapes really meet (the lowest pose that touches both). Colours in the
drawings are examples only. The page is HTML made into a PDF with the preinstalled Chromium.

    python battle-discs/manual.py [--cutouts output/battle-discs/cat-tops] [--out output/battle-discs/manual]

Run `makerworld_set.py` first: the cover and the box come from its pictures (teams.png, box.png). Writes
flick-clash-manual.pdf, and page-1.png to page-6.png to look at.
"""

from __future__ import annotations

import argparse
import html
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT), str(ROOT / "tools")]
import cat_tops_3d as CT  # noqa: E402
import makerworld_set as MS  # noqa: E402

OUT = ROOT / "output" / "battle-discs" / "manual"
PICS = ROOT / "output" / "battle-discs" / "makerworld"
INK = "#1d1d1f"
GREY = "#8a8a8a"
ACCENT = "#d9480f"                     # arrows
CORAL, MINT = ("#%02x%02x%02x" % c for c in MS.TEAM_COLOURS)
WOOD, WOOD_EDGE = "#ead9bd", "#c9ad83"
SKIN, SKIN_EDGE, NAIL = "#f2c7a5", "#b9805b", "#fbe6d6"
# Example colourings for "any way you like": the regions between the lines, biggest first.
RAINBOW = ["#ffd166", "#ef8fb3", "#7cc6fe", "#9be39b", "#c3a6f2", "#ffad66", "#7fd8d2"]
SHAPE_NAME = {"R7": "Round", "H6": "Hexagon", "S7": "Star", "F8": "Flower"}
TEXT = ROOT / "docs" / "makerworld" / "flick-clash.txt"   # the MakerWorld page: the manual takes its story from it
CAT_ORDER = ["catcat", "unicorn", "princess", "wizard", "mermaid", "fairy", "shield"]
CAT_LINE = {
    "catcat": "The plain cat, the everyday fighter.",
    "unicorn": "Its long horn reaches out past the base.",
    "princess": "A smooth dome right to the edge: hard to land on.",
    "wizard": "A sloped hat that attackers slide off, and a staff that reaches out.",
    "mermaid": "Its long tail reaches out past the base.",
    "fairy": "Four wings that reach out all round.",
    "shield": "A tall wall along one edge blocks attacks from that side.",
}


# ------------------------------------------------------------------------------------------------- geometry

def shape(cs) -> Polygon:
    """A manifold3d CrossSection as a shapely shape (even-odd: holes stay holes)."""
    g = Polygon()
    for p in cs.to_polygons():
        if len(p) >= 3:
            g = g.symmetric_difference(Polygon(np.asarray(p)).buffer(0))
    # (a projection can leave hairline slivers and pinholes where faces meet: drop them)
    keep = []
    for poly in getattr(g, "geoms", [g]):
        if poly.geom_type == "Polygon" and poly.area > 0.05:
            keep.append(Polygon(poly.exterior, [r for r in poly.interiors if Polygon(r).area > 0.5]))
    return unary_union(keep) if keep else Polygon()


def parts_of(key: str, tops: dict, bases: dict) -> dict:
    """The finished piece as it lies on the table: 'base', 'top' (everything above it) and 'outline' meshes."""
    named = MS.assembled(key, tops, bases)
    base = [m for n, m in named if n == "base"][0]
    top = [m for n, m in named if n != "base"]
    outline = [m for n, m in named if n == "outline"]
    union = top[0]
    for m in top[1:]:
        union = union + m
    lines = outline[0] if outline else None
    for m in outline[1:]:
        lines = lines + m
    return dict(base=base, top=union, outline=lines)


def top_view(P: dict) -> dict:
    """Seen from above, in model mm (y up): the base, the top's whole shape and its lines."""
    return {n: shape(m.project()) for n, m in P.items() if m is not None}


def side_view(P: dict) -> dict:
    """Cut through the middle (the plane y = 0), seen from the front: x right, z up."""
    return {n: affinity.scale(shape(m.rotate((90, 0, 0)).slice(0)), 1, -1, origin=(0, 0))
            for n, m in P.items() if m is not None}


def band_angle(S: dict) -> float:
    """How far the piece tips when its back edge is pressed to the table: the slope of the band under the base."""
    pts = np.vstack([np.asarray(g.exterior.coords) for g in getattr(S["base"], "geoms", [S["base"]])])
    back = pts[pts[:, 0] < 0]
    foot = back[back[:, 1] < 0.02][:, 0].min()                  # where the flat footprint ends, at the back
    xmin = back[:, 0].min()
    rim = back[np.abs(back[:, 0] - xmin) < 0.05][:, 1].min()    # the bottom of the rim, at the band's lift
    return math.degrees(math.atan2(rim, foot - xmin))


class Pose:
    """One piece in a side view: its shapes turned by `turn` degrees (nose up is positive) about its centre on the
    table, then moved by (dx, dz); `flip` turns it upside down first."""

    def __init__(self, S: dict, colour: str, turn=0.0, dx=0.0, dz=0.0, flip=False, ghost=False):
        self.S, self.colour, self.turn, self.dx, self.dz, self.flip, self.ghost = S, colour, turn, dx, dz, flip, ghost

    def place(self, g):
        if self.flip:
            g = affinity.scale(g, 1, -1, origin=(0, 0))
        g = affinity.rotate(g, self.turn, origin=(0, 0))
        return affinity.translate(g, self.dx, self.dz)

    def body(self):
        return self.place(unary_union([self.S["base"], self.S["top"]]))


def drop(S: dict, others: list[Pose], dx: float, turns, flip=False) -> Pose:
    """Lay a piece at dx so it rests on the table and on the others: for each tilt, lower it until it touches,
    and keep the tilt that leaves its middle lowest (how a piece settles)."""
    best = None
    blocks = [o.body() for o in others]
    for t in turns:
        p = Pose(S, "", t, dx, 0.0, flip)
        b = p.body()
        lo = -b.bounds[1]                                         # resting on the table
        if any(b2.intersection(affinity.translate(b, 0, lo)).area > 1e-4 for b2 in blocks):
            a, z = lo, lo + 30
            for _ in range(40):
                m = (a + z) / 2
                if any(b2.intersection(affinity.translate(b, 0, m)).area > 1e-4 for b2 in blocks):
                    a = m
                else:
                    z = m
            lo = z
        cz = b.centroid.y + lo
        if best is None or cz < best[0] - 1e-9:
            best = (cz, t, lo)
    return Pose(S, "", best[1], dx, best[2], flip)


# --------------------------------------------------------------------------------------------------- SVG

def path_d(g, sx=1.0, sy=-1.0) -> str:
    """SVG path data for a shapely shape; model y (or z) up becomes SVG y down."""
    out = []
    for poly in getattr(g, "geoms", [g]):
        if poly.is_empty or poly.geom_type != "Polygon":
            continue
        for ring in [poly.exterior, *poly.interiors]:
            pts = np.asarray(ring.coords)
            out.append("M" + " L".join(f"{x * sx:.2f},{y * sy:.2f}" for x, y in pts) + "Z")
    return " ".join(out)


def svg(view: tuple, body: str, width_mm: float) -> str:
    """An inline SVG drawing: view (xmin, ymin, xmax, ymax) in SVG units (mm, y down), shown width_mm wide."""
    x0, y0, x1, y1 = view
    h = width_mm * (y1 - y0) / (x1 - x0)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.2f} {y0:.2f} {x1 - x0:.2f} {y1 - y0:.2f}" '
            f'style="width:{width_mm:.1f}mm;height:{h:.1f}mm">'
            '<defs><marker id="ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="3.2" markerHeight="3.2" '
            f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 Z" fill="{ACCENT}"/></marker></defs>'
            f"{body}</svg>")


def draw_top(T: dict, fill: str | list, at=(0.0, 0.0), turn=0.0, base_fill="#ffffff", mirror=False,
             base=True) -> str:
    """A piece seen from above. `fill` one colour, or a list: the regions between the lines coloured in turn."""
    def put(g):
        if mirror:
            g = affinity.scale(g, -1, 1, origin=(0, 0))
        return affinity.translate(affinity.rotate(g, turn, origin=(0, 0)), *at)
    s = [f'<path d="{path_d(put(T["base"]))}" fill="{base_fill}" stroke="{GREY}" stroke-width="0.35" '
         'fill-rule="evenodd"/>'] if base else []
    if isinstance(fill, str):
        s.append(f'<path d="{path_d(put(T["top"]))}" fill="{fill}" fill-rule="evenodd"/>')
    else:
        s.append(f'<path d="{path_d(put(T["top"]))}" fill="#ffffff" fill-rule="evenodd"/>')
        regions = T["top"].difference(T["outline"]) if "outline" in T else T["top"]
        regions = sorted(getattr(regions, "geoms", [regions]), key=lambda g: -g.area)
        k = 0
        for g in regions:
            if g.area < 4.0:                       # eyes and little gaps stay white
                continue
            s.append(f'<path d="{path_d(put(g))}" fill="{fill[k % len(fill)]}" fill-rule="evenodd"/>')
            k += 1
    if "outline" in T:
        s.append(f'<path d="{path_d(put(T["outline"]))}" fill="{INK}" fill-rule="evenodd"/>')
    return "".join(s)


def draw_side(p: Pose) -> str:
    op = ' opacity="0.3"' if p.ghost else ""
    s = [f'<g{op}>',
         f'<path d="{path_d(p.place(p.S["base"]))}" fill="#ffffff" stroke="{GREY}" stroke-width="0.3" '
         'stroke-linejoin="round" fill-rule="evenodd"/>',
         f'<path d="{path_d(p.place(p.S["top"]))}" fill="{p.colour}" stroke="{INK}" stroke-width="0.25" '
         'stroke-linejoin="round" fill-rule="evenodd"/>']
    if "outline" in p.S:
        s.append(f'<path d="{path_d(p.place(p.S["outline"]))}" fill="{INK}" fill-rule="evenodd"/>')
    s.append("</g>")
    return "".join(s)


def table(x0: float, x1: float, edge_at: float | None = None) -> str:
    """The table top from x0 to x1 (z = 0 is its surface); edge_at ends it there with a corner."""
    end = x1 if edge_at is None else edge_at
    return (f'<rect x="{x0:.1f}" y="0" width="{end - x0:.1f}" height="4" fill="{WOOD}"/>'
            f'<line x1="{x0:.1f}" y1="0" x2="{end:.1f}" y2="0" stroke="{WOOD_EDGE}" stroke-width="0.5"/>'
            + (f'<line x1="{end:.1f}" y1="0" x2="{end:.1f}" y2="4" stroke="{WOOD_EDGE}" stroke-width="0.5"/>'
               if edge_at is not None else ""))


def finger(tip: tuple, toward: float, nail_side: int = 1, length: float = 34.0, r: float = 7.0) -> str:
    """A fingertip touching `tip` (side view, model mm, z up), the hand off at angle `toward` (degrees)."""
    u = np.array([math.cos(math.radians(toward)), math.sin(math.radians(toward))])
    n = np.array([-u[1], u[0]]) * nail_side
    t = np.array(tip, float)
    body = LineString([t + u * r, t + u * length]).buffer(r)
    nail = LineString([t + u * (r * 0.9) + n * r * 0.5, t + u * (r * 2.4) + n * r * 0.5]).buffer(r * 0.38)
    nail = nail.intersection(body.buffer(-0.6))
    return (f'<path d="{path_d(body)}" fill="{SKIN}" stroke="{SKIN_EDGE}" stroke-width="0.45"/>'
            f'<path d="{path_d(nail)}" fill="{NAIL}" stroke="{SKIN_EDGE}" stroke-width="0.3"/>')


def arrow(pts: list, curve: bool = False, width: float = 1.1) -> str:
    """An arrow through model points (z up): straight, or a smooth curve through three points."""
    q = [(x, -y) for x, y in pts]
    if curve and len(q) == 3:
        (ax, ay), (bx, by), (cx, cy) = q
        d = f"M{ax:.1f},{ay:.1f} Q{2 * bx - (ax + cx) / 2:.1f},{2 * by - (ay + cy) / 2:.1f} {cx:.1f},{cy:.1f}"
    else:
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in q)
    return (f'<path d="{d}" fill="none" stroke="{ACCENT}" stroke-width="{width}" stroke-linecap="round" '
            'marker-end="url(#ah)"/>')


def mark(at: tuple, ok: bool, size: float = 7.0) -> str:
    """A round tick (ok) or cross badge at a model point (z up)."""
    x, y = at[0], -at[1]
    colour = "#2b9348" if ok else "#c92a2a"
    r = size / 2
    sym = (f"M{x - r * 0.45:.2f},{y:.2f} L{x - r * 0.1:.2f},{y + r * 0.38:.2f} L{x + r * 0.5:.2f},{y - r * 0.4:.2f}"
           if ok else f"M{x - r * 0.4:.2f},{y - r * 0.4:.2f} L{x + r * 0.4:.2f},{y + r * 0.4:.2f} "
                      f"M{x + r * 0.4:.2f},{y - r * 0.4:.2f} L{x - r * 0.4:.2f},{y + r * 0.4:.2f}")
    return (f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{colour}"/>'
            f'<path d="{sym}" fill="none" stroke="#fff" stroke-width="{size * 0.13:.2f}" stroke-linecap="round" '
            'stroke-linejoin="round"/>')


def motion(x: float, z: float, n: int = 3, length: float = 7.0) -> str:
    """Speed lines behind a moving piece (model point, z up)."""
    return "".join(f'<line x1="{x - length:.1f}" y1="{-(z + i * 1.6):.1f}" x2="{x:.1f}" y2="{-(z + i * 1.6):.1f}" '
                   f'stroke="{GREY}" stroke-width="0.4" stroke-linecap="round"/>' for i in range(n))


# ------------------------------------------------------------------------------------------------ pictures

def flick_pictures(S: dict, width: float) -> dict:
    """The four flicks, as side views (model mm, z up), each `width` mm wide on the page."""
    ang = band_angle(S)
    hw = 21.0
    out = {}
    view = (-36, -30, 92, 6)
    # Straight push: the finger behind, the cat slides on (a faded copy where it goes).
    body = [table(-36, 92), draw_side(Pose(S, CORAL, 0, 38, 0, ghost=True)), motion(-hw - 1, 2.0),
            draw_side(Pose(S, CORAL)), finger((-hw, 2.6), 180 - 8, 1), arrow([(-2, 13), (40, 13)])]
    out["push"] = svg(view, "".join(body), width)
    # Down and forward on the back edge: the back of the band presses on the table, the front lifts, it rides up.
    target = Pose(S, MINT, 0, 62, 0)
    tilted = Pose(S, CORAL, ang, 0, 0)
    tb = tilted.body()
    tilted.dz = -tb.bounds[1]
    rest = drop(S, [target], 34, np.arange(0, 30.01, 0.5))
    rest.colour, rest.ghost = CORAL, True
    back = tilted.place(Point(-hw + 1.5, S_top_z(S)))
    body = [table(-36, 92), draw_side(target), draw_side(rest), draw_side(tilted),
            finger((back.x - 0.5, back.y + 0.4), 125, 1), arrow([(4, 14), (26, 21), (44, 22)], curve=True)]
    out["tip"] = svg(view, "".join(body), width)
    # A quick, sharp flick down on the edge: the cat hops, and may flip.
    air = Pose(S, CORAL, 30, 22, 12)
    body = [table(-36, 92), draw_side(Pose(S, CORAL, 0, 0, 0, ghost=True)), draw_side(air),
            finger((-hw + 0.5, S_top_z(S) + 0.3), 95, -1), arrow([(-4, 9), (24, 34), (50, 18)], curve=True)]
    out["hop"] = svg(view, "".join(body), width)
    # A small touch when the target is close.
    near = Pose(S, MINT, 0, 47, 0)
    body = [table(-36, 92), draw_side(near), draw_side(Pose(S, CORAL)), finger((-hw, 2.6), 180 - 8, 1),
            arrow([(-1, 13), (10, 13)])]
    out["touch"] = svg(view, "".join(body), width)
    return out


def S_top_z(S: dict) -> float:
    """The height of the base's deck (its flat top), where a finger presses the edge."""
    return S["base"].bounds[3]


def rule_pictures(S: dict, width: float) -> dict:
    """Captures and outs, as side views."""
    out = {}
    view = (-30, -32, 82, 6)
    low = (-30, -32, 82, 16)                       # the second row reaches below the table top
    turns = np.arange(0, 30.01, 0.5)
    # Land on top: capture.
    enemy = Pose(S, MINT, 0, 48, 0)
    top = drop(S, [enemy], 18, turns)
    top.colour = CORAL
    out["capture"] = svg(view, table(-30, 82) + draw_side(enemy) + draw_side(top) + mark((24, 22), True), width)
    # Under is out: the flicked cat slid in under the other one.
    under = Pose(S, CORAL, 0, 6, 0)
    over = drop(S, [under], 38, -turns)
    over.colour = MINT
    out["under"] = svg(view, table(-30, 82) + draw_side(Pose(S, CORAL, 0, -14, 0, ghost=True)) + draw_side(under)
                       + draw_side(over) + mark((6, 22), False), width)
    # Off the table: out.
    fall = Pose(S, CORAL, -40, 58, -4)
    out["off"] = svg(low, table(-30, 82, edge_at=40) + draw_side(Pose(S, CORAL, 0, 10, 0, ghost=True))
                     + draw_side(fall) + arrow([(32, 9), (58, 13), (74, -8)], curve=True)
                     + mark((72, 18), False), width)
    # Upside down: still in play.
    flipped = Pose(S, CORAL, 0, 24, 0, flip=True)
    flipped.dz = -flipped.body().bounds[1]
    out["flip"] = svg(low, table(-30, 82) + draw_side(flipped) + mark((52, 18), True), width)
    return out


def band_picture(S: dict, width: float) -> str:
    """The round base cut through the middle, band down, its right half: the band's lift and width marked."""
    g = S["base"]
    pts = np.vstack([np.asarray(q.exterior.coords) for q in getattr(g, "geoms", [g])])
    right = pts[pts[:, 0] > 0]
    foot = right[right[:, 1] < 0.02][:, 0].max()                # where the flat footprint ends
    xmax = right[:, 0].max()
    lift = right[np.abs(right[:, 0] - xmax) < 0.05][:, 1].min()  # the bottom of the rim
    top = g.bounds[3]
    half = g.intersection(Polygon([(0, -1), (40, -1), (40, 10), (0, 10)]))
    fs = 1.5
    t = lambda x, y, text, anchor="middle": (f'<text x="{x:.2f}" y="{-y:.2f}" font-size="{fs}" font-family="Inter" '
                                            f'font-weight="700" fill="{INK}" text-anchor="{anchor}" '
                                            f'dominant-baseline="middle">{esc(text)}</text>')
    dim = lambda x0, y0, x1, y1: (f'<line x1="{x0:.2f}" y1="{-y0:.2f}" x2="{x1:.2f}" y2="{-y1:.2f}" stroke="{GREY}" '
                                  'stroke-width="0.15"/>')
    body = [f'<rect x="2" y="0" width="30" height="1.6" fill="{WOOD}"/>',
            f'<line x1="2" y1="0" x2="32" y2="0" stroke="{WOOD_EDGE}" stroke-width="0.2"/>',
            f'<path d="{path_d(half)}" fill="#ffffff" stroke="{GREY}" stroke-width="0.15" stroke-linejoin="round" '
            'fill-rule="evenodd"/>',
            f'<line x1="{foot:.2f}" y1="0" x2="{xmax:.2f}" y2="{-lift:.2f}" stroke="{ACCENT}" stroke-width="0.45" '
            'stroke-linecap="round"/>',
            dim(xmax + 1, 0, xmax + 1, lift), dim(xmax + 0.5, lift, xmax + 1.5, lift), dim(xmax + 0.5, 0, xmax + 1.5, 0),
            t(xmax + 1.8, lift / 2, f"{lift:.1f} mm lift", "start"),
            dim(foot, top + 1.6, xmax, top + 1.6), dim(foot, top + 1.1, foot, top + 2.1), dim(xmax, top + 1.1, xmax, top + 2.1),
            t((foot + xmax) / 2, top + 2.9, f"band {xmax - foot:.0f} mm")]
    return svg((2, -(top + 4), 40, 2.0), "".join(body), width)


def glue_picture(S: dict, width: float) -> str:
    """The cat lifted over its base (cut through the middle), a drop of glue in the hole, an arrow down."""
    lift = 16.0
    base_only = dict(base=S["base"], top=Polygon())
    up = dict(base=Polygon(), top=S["top"], **({"outline": S["outline"]} if "outline" in S else {}))
    deck = S_top_z(S)
    drop_ = Point(0, deck - 0.9).buffer(1.5).union(
        Polygon([(-1.3, deck - 0.2), (1.3, deck - 0.2), (0, deck + 2.6)]))
    body = [table(-30, 30), draw_side(Pose(base_only, "#ffffff")),
            f'<path d="{path_d(drop_)}" fill="#bfe3ff" stroke="#3b82c4" stroke-width="0.3"/>',
            draw_side(Pose(up, CORAL, 0, 0, lift)), arrow([(25, lift + 4), (25, deck + 2)])]
    return svg((-30, -(lift + 10), 30, 6), "".join(body), width)


def top_pictures(T: dict) -> dict:
    out = {}
    for k in CAT_ORDER:
        b = unary_union([T[k]["base"], T[k]["top"]]).bounds
        pad = 1.5
        view = (b[0] - pad, -b[3] - pad, b[2] + pad, -b[1] + pad)
        out[k] = (view, draw_top(T[k], CORAL))
    return out


def turned_bounds(T: dict, turn: float) -> tuple:
    g = affinity.rotate(unary_union([T["base"], T["top"]]), turn, origin=(0, 0))
    return g.bounds


def grid_of(T: dict, keys: list, colour: str, turn: float, cols: int, at: tuple, gap: float = 5.0) -> tuple:
    """Cats in a grid of `cols` columns, each centred in its cell, the block centred on `at` (model mm, y up).
    Returns (svg, the block's (xmin, ymin, xmax, ymax))."""
    bs = [turned_bounds(T[k], turn) for k in keys]
    cw = max(b[2] - b[0] for b in bs) + gap
    ch = max(b[3] - b[1] for b in bs) + gap
    rows = -(-len(keys) // cols)
    x0, y1 = at[0] - cols * cw / 2, at[1] + rows * ch / 2
    out = []
    for n, (k, b) in enumerate(zip(keys, bs)):
        cx = x0 + (n % cols + 0.5) * cw - (b[0] + b[2]) / 2
        cy = y1 - (n // cols + 0.5) * ch - (b[1] + b[3]) / 2
        out.append(draw_top(T[k], colour, at=(cx, cy), turn=turn))
    return "".join(out), (x0, y1 - rows * ch, x0 + cols * cw, y1)


def label(x: float, y: float, text: str, size: float = 7.0, colour: str = "#6b6b6b", anchor: str = "middle") -> str:
    """Text at a model point (y up)."""
    return (f'<text x="{x:.1f}" y="{-y:.1f}" font-size="{size}" font-family="Inter" font-weight="700" fill="{colour}" '
            f'text-anchor="{anchor}" dominant-baseline="middle">{esc(text)}</text>')


def setup_picture(T: dict, width: float) -> str:
    """Setting up, from above: one cat each on the table, facing each other, and each player's other six on standby
    beside their end of it, off the field."""
    first = "catcat"
    rest = [k for k in CAT_ORDER if k != first]
    tx, ty = 70.0, 0.0
    left, lb = grid_of(T, rest, CORAL, -90, 2, (0, 0))
    w = lb[2] - lb[0]
    left, lb = grid_of(T, rest, CORAL, -90, 2, (-tx - 10 - w / 2, 0))
    right, rb = grid_of(T, rest, MINT, 90, 2, (tx + 10 + w / 2, 0))
    ty = (lb[3] - lb[1]) / 2
    body = [f'<rect x="{-tx}" y="{-ty:.1f}" width="{2 * tx}" height="{2 * ty:.1f}" rx="5" fill="{WOOD}"/>',
            f'<line x1="0" y1="{-ty + 6:.1f}" x2="0" y2="{ty - 6:.1f}" stroke="{WOOD_EDGE}" stroke-width="0.8" '
            'stroke-dasharray="4 3"/>',
            draw_top(T[first], CORAL, at=(-tx / 2, 0), turn=-90), draw_top(T[first], MINT, at=(tx / 2, 0), turn=90)]
    for b in (lb, rb):
        body.append(f'<rect x="{b[0]:.1f}" y="{-b[3]:.1f}" width="{b[2] - b[0]:.1f}" height="{b[3] - b[1]:.1f}" '
                    'rx="5" fill="none" stroke="#b9b2a6" stroke-width="0.6" stroke-dasharray="3 2.5"/>')
    body += [left, right]
    top = ty + 7
    body += [label((lb[0] + lb[2]) / 2, top, "YOUR STANDBY", 7.5), label(0, top, "THE TABLE", 7.5, "#9c8463"),
             label((rb[0] + rb[2]) / 2, top, "THEIR STANDBY", 7.5)]
    return svg((lb[0] - 2, -(top + 6), rb[2] + 2, ty + 2), "".join(body), width)


def players_picture(T: dict, width: float) -> str:
    """Four players round a table, from above: a cat each, turns going round."""
    seats = [("catcat", CORAL, 0, (0, -50)), ("princess", "#c3a6f2", 90, (50, 0)),
             ("shield", MINT, 180, (0, 50)), ("mermaid", "#ffd166", 270, (-50, 0))]
    body = [f'<rect x="-90" y="-90" width="180" height="180" rx="8" fill="{WOOD}"/>']
    for k, colour, turn, at in seats:
        body.append(draw_top(T[k], colour, at=at, turn=turn))
    r = 17.0
    for a0 in (20, 110, 200, 290):                          # turns go round the table
        a1 = a0 + 55
        x0, y0 = r * math.cos(math.radians(a0)), -r * math.sin(math.radians(a0))
        x1, y1 = r * math.cos(math.radians(a1)), -r * math.sin(math.radians(a1))
        body.append(f'<path d="M{x0:.1f},{y0:.1f} A{r},{r} 0 0 0 {x1:.1f},{y1:.1f}" fill="none" stroke="{ACCENT}" '
                    'stroke-width="1.3" stroke-linecap="round" marker-end="url(#ah)"/>')
    return svg((-92, -92, 92, 92), "".join(body), width)


def two_cats(T: dict, width: float) -> str:
    """Two cat-cats face to face, as on the lid, line only."""
    b = turned_bounds(T["catcat"], 0)
    w = b[2] - b[0]
    body = (draw_top(T["catcat"], "#ffffff", at=(-6 - b[2], 0), base=False)
            + draw_top(T["catcat"], "#ffffff", at=(6 + b[2], 0), mirror=True, base=False))
    return svg((-w - 14, -b[3] - 2, w + 14, -b[1] + 2), body, width)


def base_icons(bases: dict, width: float) -> dict:
    out = {}
    for name in SHAPE_NAME:
        g = shape(bases[name].rotate((0, 0, MS.BASE_TURN)).project())
        out[name] = svg((-21, -21, 21, 21), f'<path d="{path_d(g)}" fill="#ffffff" stroke="{INK}" stroke-width="0.6" '
                                            'fill-rule="evenodd"/>', width)
    return out


def colour_pictures(T: dict, width: float) -> list[tuple[str, str]]:
    def one(k, fill):
        b = unary_union([T[k]["base"], T[k]["top"]]).bounds
        return svg((b[0] - 1, -b[3] - 1, b[2] + 1, -b[1] + 1), draw_top(T[k], fill), width)
    return [(one("catcat", "#ffffff"), "As it comes off the printer"),
            (one("catcat", "#f6a04d"), "One colour"),
            (one("catcat", RAINBOW), "Any colours you like"),
            (one("mermaid", ["#7cc6fe", "#9be39b", "#c3a6f2", "#ffd166", "#ef8fb3"]), "Stripes, scales, spots...")]


# --------------------------------------------------------------------------------------------------- page

CSS = """
@page { size: Letter; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font-family: Inter, "Noto Sans CJK TC", sans-serif; color: #1d1d1f; font-size: 9.6pt;
       line-height: 1.38; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 215.9mm; height: 279.4mm; padding: 10mm 10mm 8mm; position: relative; page-break-after: always;
        overflow: hidden; display: flex; flex-direction: column; }
.page:last-child { page-break-after: auto; }
.foot { position: absolute; left: 10mm; right: 10mm; bottom: 7mm; font-size: 7.5pt; color: #8a8a8a;
        display: flex; justify-content: space-between; border-top: 0.3mm solid #e2ddd3; padding-top: 1.5mm; }
h1 { margin: 0; font-weight: 800; letter-spacing: 0.02em; }
h2 { font-size: 15pt; margin: 0 0 2.2mm; font-weight: 800; letter-spacing: 0.02em; }
h2 small { font-size: 10pt; font-weight: 600; color: #8a8a8a; margin-left: 2mm; letter-spacing: 0; }
h3 { font-size: 10.5pt; margin: 0 0 1mm; font-weight: 700; }
p { margin: 0 0 1.8mm; }
ol, ul { margin: 0 0 1.8mm; padding-left: 5mm; }
li { margin-bottom: 0.8mm; }
.band { background: #f4efe6; border-radius: 3mm; padding: 4mm 5mm; }
.cover-title { text-align: center; margin-top: 4mm; }
.cover-title .en { font-size: 40pt; line-height: 1; letter-spacing: 0.06em; }
.cover-title .zh { font-size: 34pt; line-height: 1.15; margin-top: 2mm; font-weight: 900; letter-spacing: 0.12em; }
.cover-title .sub { font-size: 13pt; font-weight: 700; letter-spacing: 0.18em; margin-top: 2mm; color: #444; }
.cover-title .tag { font-size: 11pt; margin-top: 3mm; color: #333; }
.cover-img { width: 136mm; display: block; margin: 3mm auto 3mm; border-radius: 3mm; }
.cols { display: flex; gap: 6mm; align-items: flex-start; }
.cols > div { flex: 1; }
.cats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 3mm 4mm; }
.cat { text-align: center; }
.cat .pic { height: 34mm; display: flex; align-items: center; justify-content: center; }
.cat .pic svg { max-width: 100%; max-height: 34mm; }
.cat b { display: block; font-size: 10pt; margin-top: 1mm; }
.cat .base { font-size: 8pt; color: #8a8a8a; }
.cat .what { font-size: 8.4pt; line-height: 1.3; margin-top: 0.6mm; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 3mm 6mm; }
.fig { text-align: left; }
.fig .cap { font-size: 8.6pt; line-height: 1.3; margin-top: 0.5mm; }
.fig .cap b { font-size: 9.4pt; }
.note { font-size: 8.6pt; color: #555; }
.step { display: flex; gap: 3mm; margin-bottom: 2.6mm; }
.step .n { flex: 0 0 7mm; height: 7mm; border-radius: 50%; background: #1d1d1f; color: #fff; font-weight: 800;
           display: flex; align-items: center; justify-content: center; font-size: 10pt; }
.step .t { flex: 1; }
.chips { display: flex; gap: 3mm; flex-wrap: wrap; align-items: flex-start; }
.chip { text-align: center; font-size: 8.2pt; line-height: 1.25; width: 42mm; }
.chip b { display: block; font-size: 9pt; }
.icons { display: grid; grid-template-columns: repeat(4, 1fr); gap: 2mm; text-align: center; font-size: 8.2pt; }
.icons b { display: block; font-size: 9pt; margin-top: 0.8mm; }
.win { font-size: 13pt; font-weight: 800; text-align: center; margin: 1mm 0 1mm; }
.ideas { display: grid; grid-template-columns: 1fr 1fr; gap: 2mm 6mm; }
.idea { font-size: 9pt; line-height: 1.32; padding-left: 3.5mm; border-left: 1mm solid #f0b48f; }
.idea b { display: block; font-size: 9.6pt; }
.lines div { border-bottom: 0.3mm solid #c9c1b3; height: 8mm; }
.nost { columns: 2; column-gap: 7mm; font-size: 9.8pt; line-height: 1.5; }
.nost.zh { font-size: 10.2pt; line-height: 1.72; text-align: justify; }
.nost p { margin: 0 0 2.2mm; }
.closing { text-align: center; font-size: 15pt; font-weight: 800; letter-spacing: 0.12em; margin-top: 3mm; }
.closing span { display: block; font-size: 9pt; letter-spacing: 0.04em; font-weight: 600; color: #8a8a8a;
                margin-top: 0.5mm; }
"""


def story() -> dict:
    """The nostalgic passage in English and Chinese, and the little history, from the MakerWorld page text, so the
    two never drift apart: lists of paragraphs."""
    s = TEXT.read_text(encoding="utf-8")
    part = lambda a, b: [p.strip() for p in s[s.index(a) + len(a):s.index(b)].strip().split("\n\n") if p.strip()]
    return dict(en=part("REMEMBER 鬥片?\n", "還記得鬥片嗎？\n"), zh=part("還記得鬥片嗎？\n", "把童年的遊戲"),
                history=part("A LITTLE HISTORY\n", "THE CATS"))


def esc(s: str) -> str:
    return html.escape(s, quote=False)


PAGES = 6


def page(body: str, n: int) -> str:
    return (f'<section class="page">{body}<div class="foot"><span>Flick Clash 彈指之鬥 · Battle Disc Game 現代鬥片'
            f"</span><span>{n} / {PAGES}</span></div></section>")


def step(n, text: str) -> str:
    return f'<div class="step"><div class="n">{n}</div><div class="t">{text}</div></div>'


def build_html(T: dict, S: dict, bases: dict, pics: Path) -> str:
    flicks = flick_pictures(S, 90)
    rules = rule_pictures(S, 90)
    tale = story()
    tops = top_pictures(T)
    icons = base_icons(bases, 17)

    # Page 1: the cover.
    p1 = f"""
<div class="cover-title">
  <h1 class="en">FLICK CLASH</h1>
  <div class="zh">彈指之鬥</div>
  <div class="sub">BATTLE DISC GAME · 現代鬥片</div>
  <div class="tag">A flicking game for two or more players. Flick your cat, land on top, capture the others.</div>
</div>
<img class="cover-img" src="{(pics / 'teams.png').as_uri()}">
<div class="cols">
  <div class="band">
    <h3>In the box</h3>
    <ul>
      <li>14 cats in costume: two identical teams of seven, each cat on its own base.</li>
      <li>A storage box with a sliding lid, one side for each team.</li>
      <li>This manual.</li>
    </ul>
  </div>
  <div class="band">
    <h3>The game in one breath</h3>
    <p style="margin:0">Each player has seven cats, but only one is on the table at a time: the rest wait on
    standby. Take turns flicking your cat with one finger. Land on top of another cat and you capture it, and its
    owner sends in the next one. Whoever runs out of cats first loses.</p>
  </div>
</div>
<div class="band" style="margin-top:4mm">
  <h3>A little history <small style="color:#8a8a8a;font-weight:600">由來</small></h3>
  {"".join(f"<p>{esc(t)}</p>" for t in tale["history"])}
  <p class="note" style="margin:0">Sources: the National Museum of Taiwan History, the Taiwan Toy Museum, and
  players' own memories, in blogs, forums and news round-ups. More on page 6.</p>
</div>"""

    # Page 2: the cats and setting up.
    cells = []
    for k in CAT_ORDER:
        view, body = tops[k]
        cells.append(f'<div class="cat"><div class="pic">{svg(view, body, 34)}</div><b>{esc(CT.TITLES[k])}</b>'
                     f'<span class="base">{SHAPE_NAME[MS.BASE_FOR[k]]} base</span>'
                     f'<div class="what">{esc(CAT_LINE[k])}</div></div>')
    cells.append('<div class="cat" style="display:flex;align-items:center"><div class="what note" '
                 'style="text-align:left">Both teams have the same seven cats. Parts that reach past the base hang a '
                 'little lower than its top, so they bump into other cats instead of gliding over them.<br><br>Under '
                 'every base is a slope, the band, that lets the cat tip up and ride onto others: worked out over three '
                 'rounds of test prints (page 5). The four base shapes slide and tip a little differently.</div></div>')
    p2 = f"""
<h2>The cats <small>貓咪戰隊</small></h2>
<div class="cats">{''.join(cells)}</div>
<div style="height:3mm"></div>
<h2>Setting up <small>開局</small></h2>
<div class="grid2">
  <div>
    {step(1, "You need a table: a smooth wooden one is best. Each player takes a team of seven cats. Tell the "
             "teams apart by their colours (page 5).")}
    {step(2, "Choose one cat to start and put it on your own end of the table, facing the other player.")}
  </div>
  <div>
    {step(3, "Your other six wait beside the table on <b>standby</b>, off the field. You choose which one comes "
             "in next.")}
    {step(4, "The youngest player goes first. More than two players? See page 4.")}
  </div>
</div>
<div style="text-align:center;margin-top:1mm">{setup_picture(T, 176)}</div>"""

    # Page 3: how to play.
    fig = lambda svg_, title, text: (f'<div class="fig">{svg_}<div class="cap"><b>{esc(title)}</b> {esc(text)}</div>'
                                     "</div>")
    p3 = f"""
<h2>How to play <small>玩法</small></h2>
<p>Take turns. On your turn, flick your cat on the table: <b>one finger, one motion</b>. Your finger touches only
that cat. Then wait until everything has stopped moving.</p>
<h3>The flicks</h3>
<div class="grid2">
  {fig(flicks['push'], 'Straight push.', 'Push the back edge: the cat slides.')}
  {fig(flicks['tip'], 'Down and forward on the back edge.', 'The front tips up and the cat slides nose-high, up onto its target.')}
  {fig(flicks['hop'], 'A quick, sharp flick down on the edge.', 'The cat hops, and it may flip.')}
  {fig(flicks['touch'], 'A small touch.', 'When the target is close.')}
</div>
<div style="height:2mm"></div>
<h3>Captures and outs</h3>
<div class="grid2">
  {fig(rules['capture'], 'On top captures.', 'A cat resting even partly on top of another cat captures it: the cat underneath leaves the game, and the winner stays where it is. Not sure? Lift the lower cat a little: if the top one moves, it is a capture.')}
  {fig(rules['under'], 'Under is out.', 'A cat that ends up underneath another cat is out, whoever flicked.')}
  {fig(rules['off'], 'Off the table is out,', 'even your own cat on your own flick.')}
  {fig(rules['flip'], 'Upside down plays on.', 'A cat that lands upside down stays in the game.')}
</div>
<div style="height:2mm"></div>
<div class="band">
  <p style="text-align:center;margin:0 0 1.5mm"><b>Next cat in.</b> When your cat is captured or out, choose your
  next cat from standby and put it on your own end of the table, ready for your next turn.</p>
  <div class="win">Whoever runs out of cats first loses.</div>
</div>"""

    # Page 4: more players and house rules.
    house = [
        ("Burrow", "Sliding under another cat captures it, instead of being out. An old schoolyard rule, "
                      "agreed before the game."),
        ("All in", "Two cats each on the table at once, or all seven for a big battle."),
        ("Secret lineup", "Before the game, write down the order your seven cats will come in."),
        ("Tag team", "Two against two: partners take turns flicking their team's cat."),
        ("Best of three", "The first player to win two games wins."),
        ("For keeps 賭真的, printer edition", "The winner keeps one captured cat as a trophy, and the loser "
                                            "prints a new one."),
        ("Small hands", "Little ones may push instead of flick, and may try again after a complete miss."),
        ("Grown-up handicap", "Grown-ups flick with their little finger, or their other hand."),
    ]
    ideas = "".join(f'<div class="idea"><b>{esc(t)}</b> {esc(d)}</div>' for t, d in house)
    p4 = f"""
<h2>More players <small>多人混戰</small></h2>
<div class="cols">
  <div style="flex:0 0 70mm">{players_picture(T, 70)}</div>
  <div>
    <p>Three or more can play, everyone for themselves, each with their own cat on the table.</p>
    {step(1, "Share out the 14 cats: three players take four each, four players three each, up to seven players "
             "two each. Lots of people? Up to fourteen can play with one cat each.")}
    {step(2, "Everyone puts one cat on the table near their own seat. The rest wait on standby.")}
    {step(3, "Take turns going round the table. Land on top of anyone's cat to capture it.")}
    {step(4, "Out of cats, out of the game. The last player with a cat left wins.")}
  </div>
</div>
<div style="height:5mm"></div>
<h2>Make it your own: house rules <small>自訂規則</small></h2>
<p>In the schoolyard, every game of 鬥片 came with its own rules, argued out before the first flick, and they were
different in every school. Do the same: make up your own, agree on them before you start, and write your favourites
below. Some ideas to begin with:</p>
<div class="ideas">{ideas}</div>
<div class="band" style="margin-top:4mm">
  <h3>Our house rules</h3>
  <div class="lines"><div></div><div></div><div></div><div></div><div></div></div>
</div>"""

    # Page 5: making a set.
    colours = "".join(f'<div class="chip">{s}<b>{esc(c)}</b></div>' for s, c in colour_pictures(T, 40))
    icon_cells = "".join(
        f'<div>{icons[n]}<b>{SHAPE_NAME[n]}</b>'
        + ", ".join(esc(CT.TITLES[k]) for k in CAT_ORDER if MS.BASE_FOR[k] == n) + "</div>" for n in SHAPE_NAME)
    box = pics / "box.png"
    box_img = f'<img src="{box.as_uri()}" style="width:62mm;border-radius:2mm">' if box.exists() else ""
    p5 = f"""
<h2>Making your set <small>製作</small></h2>
{step(1, "<b>Print.</b> The file has four plates, all PLA: 1 one team's cat tops, 2 one team's bases, 3 the box, "
         "4 its lid. Print plates 1 and 2 twice, once for each team, and plates 3 and 4 once. Peel the supports off "
         "the cat tops.")}
{step(2, "<b>Colour.</b> The cats come off the printer black and white. Colour the white parts with acrylic paint "
         "markers, any way you like: one colour, every cat different, stripes, spots, rainbows. Make the two teams "
         "easy to tell apart, for example a set of colours for each team. Let them dry.")}
<div class="chips" style="margin:0 0 3mm 10mm">{colours}</div>
{step(3, "<b>Glue each cat on its base</b> (a grown-up's job). Find its base:")}
<div class="icons" style="margin:0 0 3mm 10mm">{icon_cells}</div>
<div class="cols" style="margin-left:10mm">
  <div style="flex:0 0 58mm">{glue_picture(S, 58)}</div>
  <div><p>Put a small drop of super glue in the six-sided hole, on the base's <b>flat side</b> (the side with the
  letters). Push the cat's plug into the hole until the cat sits flat, and hold it a few seconds.</p>
  <p>The sloped side of the base faces the table. The plug fits six ways round, and any of them is right.</p></div>
</div>
<div style="height:2mm"></div>
{step(4, "<b>Store.</b> Each team goes in its own side of the box. Lay the cats in flat, in two piles a side, then "
         "slide the lid on (tossed in, they may not let the lid close).")}
<div class="cols" style="margin-left:10mm">
  <div style="flex:0 0 62mm">{box_img}</div>
  <div class="band" style="padding:3mm 4mm">
    <h3>The bases: built to lift</h3>
    <p style="font-size:8.8pt;line-height:1.32">The old 鬥片 were flat, so kids curled and sanded them to make them
    climb. These bases have it built in: under the edge, the band slopes up to 2.6 mm off the table, almost to the
    top, so the nose rides up over other pieces instead of bumping into them. It took three rounds of test prints to
    get right. Round and star bases have an 8 mm band, the hexagon 5 mm (the steepest), the flower 11 mm (the
    gentlest).</p>
    {band_picture(S, 92)}
  </div>
</div>"""

    # Page 6: remember 鬥片?, in English and in Chinese (Allen: "love the remember passage, do it in traditional
    # chinese too").
    p6 = f"""
<h2>Remember 鬥片?</h2>
<div class="nost">{"".join(f"<p>{esc(t)}</p>" for t in tale["en"])}</div>
<h2 lang="zh-Hant" style="margin-top:2mm">還記得鬥片嗎？</h2>
<div class="nost zh" lang="zh-Hant">{"".join(f"<p>{esc(t)}</p>" for t in tale["zh"])}</div>
<div class="closing" lang="zh-Hant">把童年的遊戲，傳給下一代。<span>Pass the game on.</span></div>
<div style="text-align:center;margin-top:2mm">{two_cats(T, 64)}</div>"""

    pages = [page(p, n) for n, p in enumerate([p1, p2, p3, p4, p5, p6], 1)]
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(pages)}'
            "</body></html>")


PDF_JS = """
const { chromium } = require('playwright');
(async () => {
  const [src, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + src, { waitUntil: 'networkidle' });
  await p.pdf({ path: out, preferCSSPageSize: true, printBackground: true });
  await b.close();
})();
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cutouts", type=Path, default=ROOT / "output" / "battle-discs" / "cat-tops")
    ap.add_argument("--pictures", type=Path, default=PICS, help="makerworld_set.py's pictures (teams.png, box.png)")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    if not (a.pictures / "teams.png").exists():
        sys.exit(f"no {a.pictures / 'teams.png'}: run battle-discs/makerworld_set.py first")
    a.out.mkdir(parents=True, exist_ok=True)
    tops = MS.printable_tops(a.cutouts)
    bases = dict(CT.final_bases())
    T = {k: top_view(parts_of(k, tops, bases)) for k in CAT_ORDER}
    S = side_view(parts_of("catcat", tops, bases))
    S = {n: affinity.translate(g, 0, 0) for n, g in S.items()}
    doc = a.out / "flick-clash-manual.html"
    doc.write_text(build_html(T, S, bases, a.pictures), encoding="utf-8")
    js = a.out / "pdf.cjs"
    js.write_text(PDF_JS)
    pdf = a.out / "flick-clash-manual.pdf"
    subprocess.run(["node", str(js), str(doc.resolve()), str(pdf.resolve())], check=True, cwd=a.out)
    js.unlink()
    import pymupdf
    d = pymupdf.open(pdf)
    sizes = []
    for i, pg in enumerate(d):
        pg.get_pixmap(dpi=110).save(a.out / f"page-{i + 1}.png")
        sizes.append([round(pg.rect.width / 72 * 25.4, 1), round(pg.rect.height / 72 * 25.4, 1)])
    report = dict(pdf=str(pdf), pages=len(d), page_mm=sizes, band_angle=round(band_angle(S), 1))
    (a.out / "checks.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report))
    return report


if __name__ == "__main__":
    main()
