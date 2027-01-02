"""Clip-on hooks for the staircase railing (Allen, 2027-01-02): "I want to make something that I can place on the
staircase railing/fence so I can hang Chinese new year decorations or decorations in general on it".

His caliper photos: the flat black steel bars are 25.7 mm deep (25.6-25.7) and 12.9 mm tall (12.8-12.9), with 96.0 mm of
open gap above one. Their long edges are rounded, about 2 mm by eye (not measured).

One piece, no tools, nothing stuck to the paint: the clip goes over the top of a bar and is pushed down; its back leg
springs over the bar's lower back edge and a 45-degree face under that edge pulls it snug (so a little more or less
than 25.7 x 12.9 still grips). Pulling the small tab at the back outward lets go. In front, an open hook 10 mm wide
carries a loop of string, a garland or a wire of lights about 8 mm clear of the bars, so a long decoration hangs in
front of the bars below. It works either way round (toward the room or toward the stairs).

Then (same day, a photo with 75.8 mm on the calipers): "It's gotta clear the floor too so it can hang lower. Or does
it?" The 75.8 mm is from a bar's room-side face to the outer edge of the white ledge the railing stands on (checked
against the post, 38 mm wide from the 96 mm gap: room face to edge comes out about 70 mm, stair face about 96). So two
hooks with the same clip: a **short** one for anything that ends above the ledge, and a **long** one whose string hangs
96 mm out, 20 mm past the ledge's edge, so a decoration can hang down over the white wall.

Both print lying on their side, so every layer runs along the whole hook: the spring bends and the hook pulls along the
layers, never between them. No supports: the same outline all the way up, 45-degree edges.

The fit is UNTESTED until Allen tries the three test hooks (1, 2 or 3 little ridges on top: snug, medium, easy).

    python -I tools/railing_hooks.py [--size 2] [--short 9] [--long 6] [--template <his X2D .3mf>] [--out output/railing-hooks]
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import manifold3d as m3d
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import bambu_project as BP  # noqa: E402

M, CS = m3d.Manifold, m3d.CrossSection

P = dict(
    bar_d=25.7, bar_h=12.9, bar_r=2.0,   # Allen's calipers (front to back, top to bottom); the corner radius by eye
    gap_above=96.0,                      # his calipers: open gap over a bar
    width=12.0,                          # along the bar
    top=3.0, front=3.2, back=3.0,        # thickness of the clip over, in front of and behind the bar
    lip=2.2,                             # the catch reaches this far in under the bar
    lead=35.0,                           # the catch's lower slope, degrees from upright (pushed on from above)
    tab=8.5, tab_t=2.8,                  # that slope runs on into a finger tab: its length and thickness
    hook_r=5.0, hook_t=3.2,              # inside radius and thickness of the hook
    hook_y=-13.0, tip=5.5, tip_out=0.8,  # hook's centre height (bar's top = 0), its tip's height and lean
    knob=2.3,                            # rounded end, so loops stay on
    ledge=75.8, past=20.0,               # his calipers: bar's room face to the ledge's outer edge; the string past it
    long_width=14.0, long_top=3.2, long_front=5.0,                      # the long hook's clip is stouter in front
    arm_root=12.0, arm_end=5.0, arm_drop=4.0, seat_r=4.0, arm_tip=5.0,  # its arm: depth at the clip and the end, fall
    fillet=0.8, edge=0.6,                # inside corners; 45-degree edges on both sides
)
# ridges on top -> (room on each side of the bar, how far the catch's face presses into the bar's edge)
SIZES = {1: (0.10, 0.50), 2: (0.20, 0.35), 3: (0.35, 0.20)}


def bar_profile(p: dict = P, r: float | None = None) -> Polygon:
    """The steel bar seen from its end: front is +x, its top is y = 0."""
    d, h, r = p["bar_d"] / 2, p["bar_h"], p["bar_r"] if r is None else r
    return box(-d + r, -h + r, d - r, -r).buffer(r, quad_segs=32)


def profile(size: int = 2, ridges: bool = False, long: bool = False, p: dict = P) -> Polygon:
    """The hook seen from the side, sitting on the bar."""
    room, press = SIZES[size]
    xi = p["bar_d"] / 2 + room
    tt, tf, tb = (p["long_top"], p["long_front"], p["back"]) if long else (p["top"], p["front"], p["back"])
    over = box(-xi - tb, -6, xi + tf, tt).buffer(-2.5).buffer(2.5, quad_segs=24)            # rounded outside corners
    over = over.difference(box(-xi, -20, xi, 0))
    front = box(xi, -12.0 if long else p["hook_y"], xi + tf, -1)
    # The back leg and its catch: a 45-degree face tangent to the bar's rounded lower back edge, pressed in by `press`.
    k = -(p["bar_d"] / 2 + p["bar_h"]) + (2 - math.sqrt(2)) * p["bar_r"] + press * math.sqrt(2)     # the line x + y = k
    nose = (-xi + p["lip"], k + xi - p["lip"])
    q = math.radians(p["lead"])
    end = (nose[0] - p["tab"] * math.sin(q), nose[1] - p["tab"] * math.cos(q))              # one slope from nose to tab end
    far = (end[0] - p["tab_t"] * math.cos(q), end[1] + p["tab_t"] * math.sin(q))
    back = Polygon([(-xi, -1), (-xi, k + xi), nose, end, far, (-xi - tb, nose[1]), (-xi - tb, -1)])
    back = back.buffer(-0.5).buffer(0.5, quad_segs=16).union(box(-xi - tb, -4, -xi, -1))
    back = back.buffer(2.0, quad_segs=24).buffer(-2.0, quad_segs=24).difference(box(-xi, k + xi, 0, 1))
    if long:
        # The arm: deep at the clip, thinner toward the end, falling a little so the string slides out to the seat.
        xs, t, r = p["bar_d"] / 2 + p["ledge"] + p["past"], p["arm_end"], p["seat_r"]
        y0 = -4.5                                                                           # the arm's top edge at the clip
        ys = y0 - p["arm_drop"]                                                             # and at the seat
        q = np.linspace(0, 1, 41)
        x = xi + (xs - xi) * q
        upper = y0 + (ys - y0) * (1 - (1 - q) ** 2)                                         # level where the string rests
        lower = upper - t - (p["arm_root"] - t) * (1 - q) ** 1.6
        arm = Polygon(list(zip(x, upper)) + list(zip(x, lower))[::-1]).buffer(-2).buffer(2, quad_segs=24)
        rm = r + t / 2
        pts = [(xs + rm * math.sin(a), ys + r - rm * math.cos(a)) for a in np.linspace(0, math.pi / 2, 33)]
        end = (pts[-1][0] + 0.5, pts[-1][1] + p["arm_tip"])
        hook = arm.union(LineString([(xs - 1, ys - t / 2)] + pts + [end]).buffer(t / 2, quad_segs=24))
        knob = Point(end).buffer(p["knob"] + 0.6, quad_segs=24)
        corner = front.union(arm).intersection(box(xi + 1, -40, xs - 20, 20))               # a big fillet over the arm
        hook = hook.union(corner.buffer(5, quad_segs=32).buffer(-5, quad_segs=32).intersection(box(xi + 1, -12, xs - 30, -1)))
    else:
        # The hook: half a ring, then the tip leaning out a little.
        r, t = p["hook_r"] + p["hook_t"] / 2, p["hook_t"]
        cx, cy = xi + tf + p["hook_r"], p["hook_y"]
        arc = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 65)]
        tip = [(cx + r + p["tip_out"] * (s ** 2), cy + p["tip"] * s) for s in np.linspace(0, 1, 9)[1:]]
        hook = LineString([(xi + tf - t / 2, cy + 1)] + arc + tip).buffer(t / 2, quad_segs=24)
        knob = Point(tip[-1][0] - 0.2, tip[-1][1]).buffer(p["knob"], quad_segs=24)
    hook = hook.union(knob.union(hook.intersection(knob.buffer(4))).buffer(6, quad_segs=32).buffer(-6, quad_segs=32))
    s = unary_union([over, front, back, hook])
    s = s.buffer(p["fillet"], quad_segs=16).buffer(-p["fillet"], quad_segs=16)              # fillets in inside corners
    if ridges:                                                                              # 1, 2 or 3 on top: which size
        s = s.union(unary_union([Point((i - (size - 1) / 2) * 4.0, tt - 0.2).buffer(1.0, quad_segs=16) for i in range(size)]))
    s = s.simplify(0.004)
    assert s.geom_type == "Polygon" and not s.interiors, s.geom_type
    return s


def solid(poly: Polygon, width: float, edge: float = 0.0, step: float = 0.1) -> M:
    """The outline made `width` thick, lying on its side, with 45-degree edges on both faces (in 0.1 mm steps)."""
    cs = lambda q: CS([np.asarray(orient(g).exterior.coords)[:-1] for g in getattr(q, "geoms", [q])])
    if not edge:
        return M.extrude(cs(poly), width)
    n = round(edge / step)
    out = [M.extrude(cs(poly), width - 2 * edge).translate([0, 0, edge])]
    for i in range(n):
        ring = M.extrude(cs(poly.buffer(-(edge - (i + 0.5) * step), quad_segs=8)), step + 0.001)
        out += [ring.translate([0, 0, i * step]), ring.translate([0, 0, width - (i + 1) * step - 0.001])]
    return M.batch_boolean(out, m3d.OpType.Add)


def hook(size: int = 2, ridges: bool = False, long: bool = False, p: dict = P) -> M:
    """One hook as it prints: on its side."""
    return solid(profile(size, ridges, long, p), p["long_width" if long else "width"], p["edge"])


def spring(size: int, long: bool = False, p: dict = P, e_mpa: float = 2600.0) -> dict:
    """Rough beam numbers (PLA 2600 MPa, solid) for pushing a hook on: how far the back leg springs open, the stretch
    in the plastic, the push it takes and the pull straight up that frees it. Worked out, not measured."""
    room = SIZES[size][0]
    b, tt, tb = p["long_width" if long else "width"], p["long_top" if long else "top"], p["back"]
    a, L = p["bar_d"] + 2 * room + 1.5, p["bar_h"] + 2.0
    opens = p["lip"] - 2 * room                                    # bar depth less the mouth at the catch
    i_top, i_back = b * tt ** 3 / 12, b * tb ** 3 / 12
    side = opens * e_mpa / (L ** 3 / (3 * i_back) + a * L ** 2 / i_top)
    strain = side * L * max(tt / 2 / i_top, tb / 2 / i_back) / e_mpa
    s, mu = math.tan(math.radians(p["lead"])), 0.3
    return dict(opens_mm=round(opens, 2), strain_pct=round(100 * strain, 2),
                push_on_kg=round(side * (s + mu) / (1 - mu * s) / 9.81, 1), pull_off_kg=round(side * (1 + mu) / (1 - mu) / 9.81, 1))


def checks(size: int, long: bool = False, p: dict = P) -> dict:
    import taipei101_gift_box as G                                 # noqa: E402
    poly, s = profile(size, False, long, p), hook(size, False, long, p)
    bb = s.bounding_box()
    out = dict(size=tuple(round(bb[i + 3] - bb[i], 1) for i in range(3)), pieces=len(s.decompose()), genus=s.genus(),
               volume_cm3=round(s.volume() / 1000, 2))
    # Against the bar: the only overlap is the catch's press on the lower back edge, whatever the edge's rounding is.
    for r in (1.0, 1.5, 2.0, 2.5, 3.0):
        hit = poly.intersection(bar_profile(p, r)).buffer(-0.004).buffer(0.004)              # resting on it is not a hit
        depth = 0.0
        while not hit.is_empty and not hit.buffer(-depth - 0.01).is_empty:
            depth += 0.01
        out[f"press_r{r}"] = round(2 * depth, 2)
        if hit.area > 1e-3:
            x0, y0, x1, y1 = hit.bounds
            assert x1 < -p["bar_d"] / 2 + 3.2 and y1 < -p["bar_h"] + 3.2, ("touches the bar somewhere else", r, hit.bounds)
    above, below = poly.bounds[3], -p["bar_h"] - poly.bounds[1]
    out.update(above_bar=round(above, 1), below_bar=round(below, 1), string_in_front=round(
        p["ledge"] + p["past"] if long else SIZES[size][0] + p["front"] + p["hook_r"], 1))
    assert above + 40 < p["gap_above"] and below + 40 < p["gap_above"]
    thinnest = 0.0
    while poly.buffer(-thinnest - 0.05).geom_type == "Polygon" and not poly.buffer(-thinnest - 0.05).is_empty:
        thinnest += 0.05
    out["thinnest"] = round(2 * thinnest, 1)
    out["islands"], out["overhang_mm2"] = G.support_check(s)
    out["thin_starts"] = G.thin_starts(s, 0.2, 0.2)
    assert out["pieces"] == 1 and out["genus"] == 0 and not out["islands"] and not out["thin_starts"], out
    assert out["overhang_mm2"] < 0.5, out
    return out


def spread(pieces: list[M], cols: int, centre: tuple[float, float], gap: float = 6.0) -> list[M]:
    """The pieces in rows round `centre` on the bed, `gap` between their boxes."""
    boxes = [s.bounding_box() for s in pieces]
    w = max(b[3] - b[0] for b in boxes) + gap
    d = max(b[4] - b[1] for b in boxes) + gap
    n = math.ceil(len(pieces) / cols)
    return [s.translate([centre[0] + (i % cols - (cols - 1) / 2) * w - (b[0] + b[3]) / 2,
                         centre[1] + ((n - 1) / 2 - i // cols) * d - (b[1] + b[4]) / 2, 0])
            for i, (s, b) in enumerate(zip(pieces, boxes))]


def _fits(pieces: list[M]) -> list[M]:
    for i, a in enumerate(pieces):
        q = a.bounding_box()
        assert min(q[0], q[1]) > 10 and max(q[3], q[4]) < BP.BED - 10, q
        assert all(a.min_gap(b, 5.0) > 3.0 for b in pieces[:i])
    return pieces


def test_plate() -> list[tuple[str, M]]:
    """Three short hooks (1, 2, 3 ridges: snug, medium, easy) and one long one (medium)."""
    c = BP.BED / 2
    ps = spread([hook(n, True) for n in SIZES], 3, (c, c + 20)) + spread([hook(2, True, True)], 1, (c, c - 20))
    return list(zip([f"short-{n}-ridge{'s' if n > 1 else ''}" for n in SIZES] + ["long-2-ridges"], _fits(ps)))


def full_plate(size: int, short: int, long: int) -> list[tuple[str, M]]:
    """Long hooks in one column, short ones standing on end beside them."""
    c, lw = BP.BED / 2, 137.0
    ls = spread([hook(size, False, True)] * long, 1, (c - 46.0, c), 5.0)
    ss = spread([hook(size).rotate([0, 0, 90])] * short, 3, (c - 46.0 + lw / 2 + 8 + 43.0, c), 4.5)
    return list(zip([f"long-{i + 1}" for i in range(long)] + [f"short-{i + 1}" for i in range(short)], _fits(ls + ss)))


SETTINGS = {"layer_height": "0.2", "wall_loops": "5", "enable_support": "0"}


def write_files(size: int, short: int, long: int, out: Path, template: Path | None) -> list[Path]:
    obj = lambda plate: lambda q: dict(name=q[0], plate=plate, settings=SETTINGS, parts=[(q[0], q[1], 1)])
    test, full = test_plate(), full_plate(size, short, long)
    names = ["test: 3 short, 1 long", f"{short} short, {long} long (size {size})"]
    if template:                                                   # his printer and filaments: one file, two plates
        return [BP.write_project([*map(obj(1), test), *map(obj(2), full)], names, out / "railing-hooks.3mf", template)]
    return [BP.write_project([*map(obj(1), test)], names[:1], out / "1-railing-hooks-test.3mf"),
            BP.write_project([*map(obj(1), full)], names[1:], out / f"2-railing-hooks-set-size-{size}.3mf")]


def write_notes(out: Path, size: int, short: int, long: int, files: list[Path], template: Path | None) -> None:
    p, two = P, len(files) == 2
    fil = BP.filament_names(template) if template else []
    spring2, springl = spring(size), spring(size, True)
    lines = [
        "# Railing hooks",
        "",
        "Two hooks with the same clip. Both push down over a bar, click under it, and come off again. No tools, no tape.",
        "",
        f"- **Short hook:** the string hangs about {p['front'] + p['hook_r']:.0f} mm in front of the bars. For anything that ends above the white ledge.",
        f"- **Long hook:** the string hangs {p['ledge'] + p['past']:.0f} mm in front of the bars, {p['past']:.0f} mm past the ledge's edge "
        f"(your {p['ledge']:g} mm), so a long decoration can hang down over the wall. Things up to about {2 * p['past']:.0f} mm thick hang free; "
        "a fatter lantern will rest against the edge.",
        "",
        "## Print the test first",
        "",
        f"1. Bambu Studio: **File > Open Project**, pick `{files[0].name}`" + ("." if two else ". Plate 1 is the test."),
        "2. At the top left pick your printer (**Bambu Lab X2D**) and the **0.20mm Standard** preset; plate **Textured PEI**." if two else
        "2. Plate **Textured PEI**. Your printer and filaments are already in the file.",
        "3. One filament, on the **Main** nozzle. Black PLA disappears against the railing" + (f" (yours: {'; '.join(fil)})." if fil else
                                                                                       "; red or gold is festive.")
        + " The hooks carry their own settings (0.2 mm layers, 5 walls, no supports). If Bambu Studio only loads the shapes, "
        "set **Wall loops** to 5 yourself.",
        "4. They print lying on their side. Leave them that way: standing up, the hooks would snap along the layers.",
        "5. About 55 min, 27 g (PrusaSlicer here with Bambu-like speeds; Bambu Studio's number is the real one).",
        "",
        "## Try it on a bar",
        "",
        "1. Hook in front, little tab at the back. Set it on top of a bar and push straight down until it clicks.",
        "2. Try the three short hooks. The little ridges on top say which: **1 = snug, 2 = medium, 3 = easy**.",
        "3. The right one clicks on with a firm push, does not rattle, and comes off when you pull the back tab outward and lift.",
        "4. Put the long one (2 ridges) on the lowest bar and check that its string clears the ledge.",
        "5. Tell me the number.",
        "",
        "## Then the full set",
        "",
        f"`{files[1].name}`" if two else "Plate 2",
        f"{short} short and {long} long hooks, size {size} (no ridges), same settings. About 3 h 30 min, 120 g. Print it only if **{size}** fit best; "
        "if 1 or 3 did, tell me and I will make that set. To change how many: click a hook and press **Delete**, or right-click it and pick **Clone**.",
        "",
        "## Good to know",
        "",
        f"- Worked out, not tested: 1 kg on the long hook's end bends it about 1.3 mm and stays well under what PLA takes. I would keep it to "
        f"500 g each. Pushing on takes roughly {spring2['push_on_kg']:g} kg (short) to {springl['push_on_kg']:g} kg (long) of push.",
        f"- The long hook sticks out about 10 cm. Keep it off spots where people brush past or where it is at a child's eye level.",
        "- Hooks go on the thin bars only, not on the thick handrail, and not right beside a post (the weld is in the way).",
        "- The clip's fit is for 25.7 x 12.9 mm bars. The rounding of the bar's edges is my guess from the photo (2 mm); the test tells.",
        "",
    ]
    (out / "PRINT_NOTES.md").write_text("\n".join(lines))


# ---- the mock-up ---------------------------------------------------------------------------------------------------

COLORS = {"steel": "#26282B", "clip": "#3A3D42", "red": "#A5101A", "gold": "#D9A83A", "wood": "#5A2A22",
          "cord": "#B01E28", "paint": "#CFCBC1", "orangeclip": "#F07F1E"}


def _standing(s: M, width: float = P["width"]) -> M:
    """From the printed position to the railing: x along the bar, y up, z toward the viewer."""
    return s.rotate([0, -90, 0]).translate([width / 2, 0, 0])


def _ball(r: float, at, squash=(1, 1, 1)) -> M:
    return M.sphere(r, 64).scale(squash).translate(at)


def _tube(pts: list, r: float) -> M:
    return M.batch_boolean([M.hull(_ball(r, a) + _ball(r, b)) if r > 1.5 else
                            M.hull(M.sphere(r, 10).translate(a) + M.sphere(r, 10).translate(b))
                            for a, b in zip(pts, pts[1:])], m3d.OpType.Add)


def _lantern(x: float, y: float, z: float, r: float) -> dict:
    """A red lantern with a tassel, hanging from (x, y)."""
    c = (x, y - 26 - r * 0.8, z)
    ribs = [M.sphere(r * 0.52, 40).scale([1, 1.55, 1]).translate([r * 0.5 * math.cos(a), 0, r * 0.5 * math.sin(a)])
            for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)]
    cap = lambda yy, h: M.cylinder(h, r * 0.42, r * 0.42, 48).rotate([-90, 0, 0]).translate([x, yy, z])
    top, bot = c[1] + r * 0.72, c[1] - r * 0.72 - 5
    tassel = [_tube([(x + q * 3.4 * math.cos(a), bot - 10, z + q * 3.4 * math.sin(a)),
                     (x + q * 4.6 * math.cos(a), bot - 46, z + q * 4.6 * math.sin(a))], 0.9)
              for q, n in ((0, 1), (0.55, 5), (1, 9)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    return {"red": M.batch_boolean(ribs, m3d.OpType.Add).translate(c) + M.batch_boolean(tassel, m3d.OpType.Add),
            "gold": cap(top, 5) + cap(bot, 5) + _ball(4.2, (x, bot - 7, z)),
            "cord": _loop(x, y, z, top + 5) + _tube([(x, bot, z), (x, bot - 12, z)], 0.8)}


def _loop(x: float, y: float, z: float, down_to: float) -> M:
    """A string loop over the hook (the hook is 12 mm wide) down to the decoration."""
    w = P["width"] / 2 + 0.9
    return _tube([(x, down_to, z), (x - w, y - 1.5, z), (x - w, y + 0.9, z), (x + w, y + 0.9, z), (x + w, y - 1.5, z),
                  (x, down_to, z)], 0.8)


def _fu(x: float, y: float, z: float, side: float) -> dict:
    """A red diamond with a gold fu (good fortune)."""
    import taipei101_gift_box as G                                 # noqa: E402
    half = side / math.sqrt(2)
    cy = y - 14 - half
    plate = M.extrude(CS.square([side, side], True).offset(2, m3d.JoinType.Round, circular_segments=48).rotate(45), 3)
    rim = CS.square([side - 5, side - 5], True).rotate(45) - CS.square([side - 7.4, side - 7.4], True).rotate(45)
    ch = G.text_cs("\u798f", side * 0.62, G.HANZI)
    b = ch.bounds()
    ch = ch.translate([-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2])
    return {"red": plate.translate([x, cy, z - 1.5]), "gold": M.extrude(rim + ch, 1).translate([x, cy, z + 1.5]),
            "cord": _loop(x, y, z, cy + half)}


def _ovals(x: float, y: float, z: float, n: int = 3) -> dict:
    """Like the string of wooden ovals with red cushions already at the end of Allen's railing."""
    wood, red, cord = [], [], [_loop(x, y, z, y - 16)]
    ring = CS.circle(1, 96).scale([17, 23]) - CS.circle(1, 96).scale([10, 15.5])
    holes = [CS.circle(1.3, 16).translate([13.6 * math.cos(a), 19.3 * math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
    ring -= CS.batch_boolean(holes, m3d.OpType.Add)
    for i in range(n):
        cy = y - 16 - 23 - i * 50
        wood.append(M.extrude(ring, 3).translate([x, cy, z - 1.5]))
        red.append(_ball(1, (x, cy, z), (10.4, 15.9, 4)))
        cord.append(_tube([(x, cy - 22, z), (x, cy - 28, z)], 0.8))
    end = y - 16 - n * 50
    tas = [_tube([(x + q, end + 2, z), (x + q * 1.35, end - 36, z)], 0.9) for q in np.linspace(-4, 4, 7)]
    return {"wood": M.batch_boolean(wood, m3d.OpType.Add), "red": M.batch_boolean(red + tas, m3d.OpType.Add),
            "cord": M.batch_boolean(cord, m3d.OpType.Add)}


def scene(p: dict = P) -> dict:
    """The lower part of the railing on its white ledge, with short hooks on an upper bar and long ones on the lowest."""
    pitch, L = p["gap_above"] + p["bar_h"], 640.0
    tops = [0.0, -pitch, -2 * pitch, -3 * pitch]
    shelf = tops[-1] - p["bar_h"] - 98.0                           # the ledge's top (about 98 mm under the lowest bar)
    edge = p["bar_d"] / 2 + p["ledge"]
    bar = _standing(solid(bar_profile(p), L), L)
    parts: dict[str, list] = {
        "steel": [bar.translate([0, y, 0]) for y in tops]
        + [M.cube([38, 80 - shelf, 38]).translate([L / 2, shelf, -19]), M.cube([66, 6, 66]).translate([L / 2 - 14, shelf, -33])],
        "paint": [M.cube([L + 110, 26, 145]).translate([-L / 2, shelf - 26, edge - 145]),
                  M.cube([L + 110, 270, 110]).translate([-L / 2, shelf - 296, edge - 125])]}
    zs, ys = p["bar_d"] / 2 + SIZES[2][0] + p["front"] + p["hook_r"], p["hook_y"] - p["hook_r"] + 0.8
    zl, yl = edge + p["past"], -4.5 - p["arm_drop"] + 0.8          # where a 1.6 mm string rests in each hook
    short, long = _standing(hook(2)), _standing(hook(2, False, True), p["long_width"])
    parts["clip"] = []
    for x, y, far, kind in [(-240, 0, 0, "lantern"), (-120, 0, 0, "ovals"), (0, 0, 0, "fu"), (120, 0, 0, "ovals"),
                            (240, 0, 0, "lantern"), (-240, 3, 1, "ovals"), (0, 3, 1, "fu"), (240, 3, 1, "ovals")]:
        parts["clip"].append((long if far else short).translate([x, tops[y], 0]))
        at = (x, tops[y] + (yl if far else ys), zl if far else zs)
        d = _lantern(*at, 30) if kind == "lantern" else _fu(*at, 150 if far else 84) if kind == "fu" else _ovals(*at, 5 if far else 2)
        for k, q in d.items():
            parts.setdefault(k, []).append(q)
    return {k: M.batch_boolean(v, m3d.OpType.Add) for k, v in parts.items()}


def write_mockups(out: Path) -> None:
    import turkey_scepter as TS                                    # noqa: E402
    TS.COLORS.update({k: (v, False) for k, v in COLORS.items() if k != "gold"})
    sc = scene()
    TS.to_glb({k: (q, k) for k, q in sc.items()}, out / "mockup-railing.glb")
    bar = _standing(solid(bar_profile(), 120.0), 120.0)
    TS.to_glb({"bar": (bar, "steel"), "short": (_standing(hook(2)).translate([-30, 0, 0]), "orangeclip"),
               "long": (_standing(hook(2, False, True), P["long_width"]).translate([28, 0, 0]), "orangeclip")},
              out / "mockup-close.glb")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--size", type=int, choices=sorted(SIZES), default=2, help="the test hook that fit best (ridges on top)")
    ap.add_argument("--short", type=int, default=9, help="short hooks on the full plate")
    ap.add_argument("--long", type=int, default=6, help="long hooks on the full plate")
    ap.add_argument("--template", type=Path, help="a project Allen saved in Bambu Studio (his X2D settings and filaments)")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "railing-hooks")
    ap.add_argument("--no-mockup", action="store_true")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for n, long in [(1, False), (2, False), (3, False), (2, True)] + ([(args.size, True)] if args.size != 2 else []):
        print("long" if long else "short", "size", n, checks(n, long), spring(n, long))
    files = write_files(args.size, args.short, args.long, args.out, args.template)
    write_notes(args.out, args.size, args.short, args.long, files, args.template)
    for f in files:
        print("wrote", f)
    import trimesh                                                 # noqa: E402
    for name, s in (("short-hook", hook(args.size)), ("long-hook", hook(args.size, False, True)),
                    ("plate-test", M.batch_boolean([q for _, q in test_plate()], m3d.OpType.Add)),
                    ("plate-set", M.batch_boolean([q for _, q in full_plate(args.size, args.short, args.long)], m3d.OpType.Add))):
        m = s.to_mesh()
        trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts)).export(args.out / f"{name}.stl")
    if not args.no_mockup:
        write_mockups(args.out)


if __name__ == "__main__":
    main()
