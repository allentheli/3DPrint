"""Penguin keychains after a friend's plushes (Allen, 2026-12-23: "I want to make a 3d key chain of that business
penguin for him"; "no brief case or badge ... make it into a sphere with a flatter bottom so it can stand"; then, with a
photo of two more plushes, wings down by its side and more subtle, "kind of the arm like those two, and make the pink one
on the right also"; "Should it be more of a short capsule shape than a sphere? The forehead area doesn't seem right?").

Two of them share one body: a penguin chick like a short capsule (measured on the plushes: about as tall as it is wide,
a dome on straight sides) with a flat bottom, two soft round arms resting on its front, feet on the floor and a round key ring loop on top. `business` is gray with a tie; `pink` is pink with a scarf tied at the
side and a snowflake on its head. Modelled by hand from Allen's photos (never in git). The characters belong to their
maker: gifts for a friend, not for MakerWorld.

Our model: x right, y up, z toward the viewer, the face line near the origin. It prints standing, as it stands on a
desk: the flat bottom is where its underside reaches 48 degrees from upright, and what sticks out leans back into
the body underneath, so there are no supports. One solid piece; every color is its own part in the 3MF.

    python -I tools/business_penguin.py [--who business|pink] [--size 38] [--template <his X2D project .3mf>]

writes output/business-penguin/ and output/pink-penguin/: the .3mf, mockup.glb, one-color.obj, PRINT_NOTES.md.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import manifold3d as m3d
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

M, CS = m3d.Manifold, m3d.CrossSection
ROUND = m3d.JoinType.Round

R = 20.0                         # half its width; everything below is drawn for this size, then scaled to --size
SIZE = 38.0                      # its width in mm
TOP, LOW = 2.0, -4.5             # the body is a capsule: straight sides between these heights, a dome above, one below
FLOOR = LOW - R * math.sin(math.radians(48))
HOOD = 2.6                       # the belly ends and the dark hood starts at this height: one level line all round
# Allen, 2026-12-24: "those r not deep enough into the print that they may fall off". Every small color is a plug: as
# drawn on the skin, then from COVER below it wider all round, down to DEEP, so the color around it holds it in.
COVER, DEEP = 1.15, 2.65
WALLS = 6                        # 2.5 mm of solid walls: as deep as the plugs, so nothing starts over the infill
LAYER = 0.16
SETTINGS = {"layer_height": str(LAYER), "wall_loops": str(WALLS), "wall_generator": "arachne",
            "sparse_infill_density": "15%", "enable_support": "0"}
HOLE, HOLE_WALL = 4.5, 2.5       # config.yaml: keyring_hole_diameter (tested 2026-11-11), keyring_hole_min_wall

# For each penguin: part -> (mock-up color, filament number), and what each filament is.
WHO = {
    "business": dict(
        title="Business penguin",
        parts={"body": ("lightgray", 1), "hood": ("darkgray", 2), "feet": ("darkgray", 2), "beak": ("beakgray", 2),
               "eyes": ("black", 2), "face": ("white", 3), "tie": ("teal", 4), "cheeks": ("peach", 5)},
        spool={1: "light gray", 2: "dark gray or black", 3: "white", 4: "blue", 5: "orange or pink"}),
    "pink": dict(
        title="Pink penguin",
        parts={"body": ("palepink", 1), "hood": ("pink", 2), "beak": ("beakpink", 2), "face": ("white", 3),
               "snowflake": ("white", 3), "eyes": ("black", 4), "feet": ("darkgray", 4), "scarf": ("coral", 5),
               "cheeks": ("peach", 5)},
        spool={1: "pale pink", 2: "pink", 3: "white", 4: "black or dark gray", 5: "coral or red"}),
}
# For the mock-ups, darker than life: the renderer's bright light washes colors out.
COLORS = {"lightgray": "#8E9096", "darkgray": "#2C2D30", "beakgray": "#454A50", "black": "#050506", "white": "#EAE8E4",
          "teal": "#12708A", "peach": "#DE6A35", "palepink": "#CF9C92", "pink": "#D2565A", "beakpink": "#C93F42",
          "coral": "#C92F42"}


# ---------------------------------------------------------------- shapes

def chick(d: float = 0.0) -> M:
    """The body's shape, `d` mm bigger all round (not yet cut flat at the bottom)."""
    dome = M.sphere(R + d, 224)
    return M.batch_hull([dome.translate([0, TOP, 0]), dome.translate([0, LOW, 0])])


def outward(x: float, y: float) -> np.ndarray:
    """Which way the body's skin faces at (x, y) seen from the front."""
    up = y - min(max(y, LOW), TOP)
    return np.array([x, up, math.sqrt(R * R - x * x - up * up)]) / R


def on_skin(x: float, y: float) -> tuple[list[float], float, float]:
    """The skin's point at (x, y) seen from the front, and the pitch and yaw that turn z to face straight out there."""
    n = outward(x, y)
    at = n * (R - 0.02) + [0, min(max(y, LOW), TOP), 0]
    return list(at), -math.degrees(math.asin(n[1])), math.degrees(math.atan2(n[0], n[2]))


def ellipse(cx, cy, rx, ry, turn=0.0) -> CS:
    return CS.circle(1.0, 72).scale([rx, ry]).rotate(turn).translate([cx, cy])


def poly(pts) -> CS:
    return CS([np.array(pts, float)], m3d.FillRule.EvenOdd)       # either winding


def rounded(pts, r: float) -> CS:
    return poly(pts).offset(-r, ROUND, circular_segments=48).offset(r, ROUND, circular_segments=48)


def union(parts) -> M:
    parts = [p for p in parts if not p.is_empty()]
    return M.batch_boolean(parts, m3d.OpType.Add) if len(parts) > 1 else parts[0]


def clean(m: M, least: float = 0.02) -> M:
    """Drop the empty slivers that cutting leaves."""
    keep = [p for p in m.decompose() if p.volume() > least]
    return union(keep) if keep else M()


def front(cs: CS) -> M:
    """`cs` seen from the front, pushed through the front half of the body."""
    return cs.extrude(60.0)


def root(cs: CS, wider: float = 0.7, turn=(0.0, 0.0, 0.0), skin=None, cover: float = COVER, deep: float = DEEP) -> M:
    """The hidden part of `cs`: `wider` all round than what shows, from `cover` to `deep` mm under the skin."""
    skin = skin or chick
    return (front(cs.offset(wider, ROUND)).rotate(list(turn)) ^ skin(-cover)) - skin(-deep)


def raised(cs: CS, height: float, slope: float = 1.0, n: int = 10, azimuth: float = 0.0, skin=None,
           cover: float = COVER, deep: float = DEEP) -> M:
    """`cs` laid on the body: `height` mm proud, its edges sloping in (1: at 45 degrees), rooted `deep` mm into it.
    `azimuth` turns it round the body from the front; `skin(d)` is another surface to lie on, `d` mm out."""
    skin = skin or chick
    under = skin(-deep)
    layer = lambda i: front(cs.offset(-slope * height * i / n, ROUND)).rotate([0, azimuth, 0])
    return union([(layer(i) ^ skin(height * (i + 1) / n)) - under for i in range(n)]
                 + [root(cs, 0.7, (0, azimuth, 0), skin, cover, deep)])


def cap(x: float, y: float, rx: float, ry: float, height: float, lean: float = 0.0) -> M:
    """A dome on the body's skin at (x, y) seen from the front, rx by ry across and `height` proud: part of an egg set
    into the body, so its edge meets the skin at an angle and no ledge prints over air."""
    at, pitch, yaw = on_skin(x, y)
    rs = (1 + height * height / (ry * ry)) / (2 * height / ry)      # sphere radius for a cap 1 wide, height/ry tall
    egg = M.sphere(rs, 72).translate([0, 0, height / ry - rs]).scale([rx, ry, ry])
    return egg.rotate([0, 0, lean]).rotate([pitch, yaw, 0]).translate(at)


# ---------------------------------------------------------------- the penguin

EYE, EYES_AT, BEAK_AT = 7.9, HOOD + 4.4, HOOD + 4.2          # how far apart (half), and how high


def face_shape() -> CS:
    """Two white domes round the eyes, joined by a strip under the beak. Between them the head's color comes down to the
    beak as wide as the beak, as on the plushes."""
    dome = lambda s: CS.batch_hull([ellipse(s * 9.1, HOOD + 3.9, 5.6, 5.6), CS.square([11.0, 1.0], True).translate([s * 9.1, HOOD - 0.4])])
    strip = CS.square([12, 6], True).translate([0, HOOD - 0.1])
    return (dome(-1) + dome(1) + strip).offset(1.5, ROUND, circular_segments=48).offset(-1.5, ROUND, circular_segments=48)


def foot(side: int, height: float = 3.2, n: int = 20) -> M:
    """A flat little foot on the floor, three toes forward, its top rounded over. Inside the body it has a wider heel
    that does not show, under the skin and off the floor."""
    toes = [ellipse(dx, dz, 1.6, 1.8) for dx, dz in ((-2.6, 3.2), (0.0, 4.0), (2.6, 3.2))]
    s = CS.batch_boolean([ellipse(0, 0, 4.1, 4.2)] + toes, m3d.OpType.Add).offset(-0.3, ROUND).offset(0.3, ROUND)
    s = s.rotate(-side * 12.0).translate([side * 6.9, 14.0]).mirror([0, 1])
    steps = [(2.2 * (1 - math.sqrt(1 - (i / n) ** 2)), height * (i + 1) / n) for i in range(n)]
    stand = lambda m: m.rotate([-90, 0, 0]).translate([0, FLOOR, 0])
    heel = stand(ellipse(side * 6.6, -9.6, 4.9, 3.0).extrude(2.6).translate([0, 0, 1.0])) ^ chick(-COVER)
    return union([stand(s.offset(-inset, ROUND).extrude(h)) for inset, h in steps] + [heel])


def arm(side: int, who: str = "business", grow: float = 0.0) -> M:
    """A soft round mitt resting on the front of the belly, leaning in a little: just under the face, or coming out from
    under the scarf."""
    y, tall = (-4.0, 4.9) if who == "business" else (-5.5, 4.5)
    return cap(side * 13.4, y, 4.1 + grow, tall + grow, 2.3 + grow, side * -14.0)


def ring_loop(scale: float) -> M:
    """A round ring standing on top of the head, its bottom sunk into it, like the loop of a tree ornament; the hole
    runs front to back. The hole and wall stay the tested size whatever the penguin's size. The only bridge in the
    whole print is the roof of its hole, about 2.5 mm across."""
    k = 1 / scale
    tube = CS.circle(1.0, 48).scale([HOLE_WALL / 2 * k, 1.8 * k]).translate([(HOLE + HOLE_WALL) / 2 * k, 0])
    return tube.revolve(96).translate([0, TOP + R + 1.9 * k, 0])        # revolved around y, which revolve() lays along z


def tie() -> M:
    y = HOOD - 1.3
    knot = rounded([(-2.8, y), (2.8, y), (1.8, y - 2.9), (-1.8, y - 2.9)], 0.3)
    blade = rounded([(-1.6, y - 2.4), (1.6, y - 2.4), (3.2, y - 9.4), (0, y - 12.2), (-3.2, y - 9.4)], 0.3)
    return union([raised(blade, 0.6), raised(knot, 1.0, 0.55)])


SCARF = (-2.3, HOOD)             # its bottom and top; the body is scarf-colored all through there (fewer color changes)
KNOT = 41.0                      # degrees round from the front, toward the viewer's right


def scarf() -> M:
    """A soft band round the neck, tied at the side: a short end fanning back from the knot, a long one hanging down
    over the arm, its end cut in a zigzag."""
    lo, hi = SCARF
    out, n = 0.7, 14
    # Its outside bulges a little, leaning back into the body at the bottom.
    bulge = [(R + out * math.sin(math.pi * k / n) ** 0.6 - 0.1, lo + (hi - lo) * k / n) for k in range(n + 1)]
    band = poly([(0, lo)] + bulge + [(0, hi)]).revolve(256).rotate([-90, 0, 0])
    fan = poly([(0.4, 1.1), (6.4, 2.9), (5.9, 1.2), (6.6, 0.2), (6.0, -1.5), (0.4, -0.5)])
    fan = raised(fan.offset(0.2, ROUND), 0.8, azimuth=KNOT, skin=lambda d: chick(out + d))
    tail = poly([(-1.2, 0.6), (1.5, 0.6), (4.6, -6.3), (3.2, -6.0), (2.5, -7.6), (1.4, -6.5), (0.2, -7.4)])
    tail = raised(tail.offset(0.2, ROUND), 0.8, azimuth=KNOT, skin=lambda d: chick(d) + arm(1, "pink", d),
                  cover=0.9, deep=1.9)                              # the arm under it is only 2.3 thick
    knot = M.sphere(1.0, 64).scale([1.5, 1.9, 1.5]).translate([0, 0.3, R + out - 0.1]).rotate([0, KNOT, 0])
    return union([band, fan, tail, knot])


def snowflake() -> M:
    """Six arms with two pairs of twigs each, 0.9 mm strokes, on the side of the head."""
    bar = lambda a, b: CS.batch_hull([CS.circle(0.46, 24).translate(list(p)) for p in (a, b)])
    ray = [bar((0, 0), (0, 5.6))]
    for y, l in ((2.4, 1.5), (4.1, 1.5)):
        ray += [bar((0, y), (s * l * 0.82, y + l * 0.72)) for s in (-1, 1)]
    ray = CS.batch_boolean(ray, m3d.OpType.Add)
    flake = CS.batch_boolean([ray.rotate(60 * k + 12) for k in range(6)], m3d.OpType.Add)
    _, pitch, yaw = on_skin(-13.2, 15.0)
    lay = lambda d: front(flake.offset(-0.35 * d, ROUND)).rotate([pitch, yaw, 0])
    return union([(lay(d) ^ chick(0.3 + d * 0.5)) - chick(-DEEP) for d in (0.0, 0.3, 0.6)]
                 + [root(flake, 0.6, (pitch, yaw, 0))])


def build(who: str = "business", size: float = SIZE) -> tuple[dict[str, M], M]:
    """Every color's part (they share faces and never overlap), and the whole penguin joined before it is colored."""
    scale = size / (2 * R)
    base = chick().trim_by_plane([0, 1, 0], FLOOR)
    # The body is split, never rebuilt, so the colors meet on one clean line.
    head, belly = base.split_by_plane([0, 1, 0], HOOD)
    plug = lambda cs, wider: (front(cs) - chick(-DEEP)) + root(cs, wider)
    face, head = head.split(plug(face_shape(), 0.7))
    cheeks, face = face.split(union([plug(ellipse(s * 11.3, HOOD + 1.75, 1.8, 1.15, -s * 8), 0.4) for s in (-1, 1)]))
    arms = union([arm(-1, who), arm(1, who)])
    if who == "pink":                                               # they come out from under the scarf
        arms = arms.trim_by_plane([0, -1, 0], -(SCARF[0] + 0.7))
    # What is in front wins. The arms and the loop are one piece with the color they grow from.
    order = [("body", belly + arms), ("hood", head + ring_loop(scale)), ("face", face), ("cheeks", cheeks),
             ("beak", cap(0, BEAK_AT, 3.3, 2.35, 1.6) + root(ellipse(0, BEAK_AT, 3.3, 2.35), 0.7)),
             ("eyes", union([cap(s * EYE, EYES_AT, 1.4, 1.5, 0.65) for s in (-1, 1)])),
             ("feet", union([foot(-1), foot(1)]))]
    order += [("tie", tie())] if who == "business" else [("snowflake", snowflake()), ("scarf", scarf())]
    out = {}
    for i, (k, p) in enumerate(order):
        later = [q for _, q in order[i + 1:]]
        out[k] = clean(p - union(later) if later else p)
    whole = clean(union([base] + [p for k, p in order if k not in ("face", "cheeks")]))
    return {k: out[k].scale([scale] * 3) for k in WHO[who]["parts"]}, whole.scale([scale] * 3)


def as_printed(m: M, scale: float = 1.0) -> M:
    """Standing on the plate, facing the front of the printer."""
    return m.rotate([90, 0, 0]).translate([0, 0, -FLOOR * scale])


# ---------------------------------------------------------------- checks and files

def check(printed: dict[str, M], whole: M, who: str) -> dict:
    import taipei101_gift_box as G
    joined = union(list(printed.values()))
    islands, over = G.support_check(whole, LAYER, 55.0)
    b = whole.bounding_box()
    fil = {k: f for k, (_, f) in WHO[who]["parts"].items()}
    top = {f: 0 for f in fil.values()}
    layers, changes, before = {}, 0, set()
    n = math.ceil(b[5] / LAYER)
    for i in range(n):
        z = (i + 0.5) * LAYER
        here = {fil[k] for k, p in printed.items() if p.slice(z).area() > 0.02}
        for f in here:
            layers[f] = layers.get(f, 0) + 1
            top[f] = i + 1
        changes += len(here) - 1 + (0 if not before or before & here else 1)
        before = here
    c = whole.to_mesh()
    first = whole.slice(0.1)
    return dict(size=[round(b[i + 3] - b[i], 1) for i in range(3)], pieces=len(whole.decompose()), holes=whole.genus(),
                islands=islands, over=round(over, 2), thin=G.thin_starts(whole, 0.2, LAYER),
                overlap=round(sum(p.volume() for p in printed.values()) - joined.volume(), 3),
                missing=round((whole - joined).volume() + (joined - whole).volume(), 3),
                first_layer=round(first.area()), layers=n, layers_per_spool=dict(sorted(layers.items())), last_layer=top,
                changes=changes, volume=round(whole.volume() / 1000, 1), triangles=len(c.tri_verts))


def write_glb(parts: dict[str, M], path: Path, who: str) -> None:
    import turkey_scepter as TS
    scene = {}
    for k, p in parts.items():
        col = WHO[who]["parts"][k][0]
        TS.COLORS["c" + col] = (COLORS[col], False)                 # 'c...' keeps the renderer's own black/white away
        scene[k] = (p, "c" + col)
    TS.to_glb(scene, path)


FOUR_SLOTS = {
    "business": """The blue tie is finished before the cheeks start, so one slot can do both: set the cheeks to
filament 4 too, slice, and in **Preview** drag the layer slider to layer {pause}, right-click its **+** and pick **Add
Pause**. When the printer pauses, swap the blue spool for the orange one in that slot and press resume. (Not tried yet.)""",
    "pink": """Set the scarf and the cheeks to filament 2, the pink of the head. It then needs only four colors, and the
scarf still shows because it stands out from the body.""",
}


def write_notes(out: Path, ck: dict, minutes: float | None, grams: float | None, template: Path | None, who: str) -> None:
    w = WHO[who]
    rows = "\n".join(f"| {f} | {c} | {', '.join(k for k, v in w['parts'].items() if v[1] == f)} |" for f, c in w["spool"].items())
    time = (f"PrusaSlicer (Bambu-like speeds) says about {minutes / 60:.1f} h and {grams:.0f} g for the printing itself, "
            f"plus " if minutes else "")
    total = (minutes or 60) / 60 + ck["changes"] * 1.5 / 60
    how = ("**File > Open Project**" if template else
           "**File > Import > Import 3MF/STL/STEP/SVG/OBJ/AMF...**, pick the file, choose **Load geometry only** if asked")
    (out / "PRINT_NOTES.md").write_text(f"""# {w['title']} keychain: print notes

{ck['size'][0]} mm wide, {ck['size'][1]} mm front to back, {ck['size'][2]} mm tall with the loop. One solid piece, printed
standing. No supports.

1. In Bambu Studio: {how}.
2. Set the spools. Every color is its own part, so you can change any of them in the **Objects** list:

| Filament | Color | Parts |
| --- | --- | --- |
{rows}

3. Check these in the object's settings: **Layer height** {LAYER} mm, **Wall loops** {WALLS}, **Wall generator** Arachne,
   **Sparse infill density** 15%, **Enable support** off.
4. Every spool must be **PLA**. PETG does not stick to PLA: a PETG eye or tie would come off. Plate: textured PEI.
   Keep **Prime tower** on and **Print sequence** on **By layer** (both in the **Others** tab): By object leaves the tower
   out even with its box ticked. For one penguin at a time, give each its own plate.
5. Time: {time}about {ck['changes']} color changes at
   maybe 1.5 minutes each: roughly {total:.0f} h in all (my guess; Bambu Studio's number after slicing is the real one).
   A second one of the same penguin on the plate adds no color changes, only its own printing time.
6. After printing: a 25 mm split ring through the loop (4.5 mm hole, your tested size).

**Only 4 AMS slots free?** {FOUR_SLOTS[who].format(pause=ck['last_layer'][4] + 1)}

Both penguins printed well (2026-12-25). The character belongs to its maker: fine as a gift, not for MakerWorld.
""")


def make(who: str, a) -> None:
    out = a.out / f"{who}-penguin"
    out.mkdir(parents=True, exist_ok=True)
    fil = {k: f for k, (_, f) in WHO[who]["parts"].items()}
    parts, whole = build(who, a.size)
    whole = as_printed(whole, a.size / (2 * R))
    printed = {k: as_printed(p, a.size / (2 * R)) for k, p in parts.items()}
    ck = check(printed, whole, who)
    print(f"{who} checks:", ck)
    write_glb(parts, out / "mockup.glb", who)
    # The whole penguin in one color, for slicing here (an OBJ keeps its corners shared; an STL opened tiny gaps).
    m = whole.to_mesh()
    (out / "one-color.obj").write_text(
        "".join(f"v {x:.6f} {y:.6f} {z:.6f}\n" for x, y, z in np.asarray(m.vert_properties)[:, :3])
        + "".join(f"f {i + 1} {j + 1} {k + 1}\n" for i, j, k in np.asarray(m.tri_verts)))
    import bambu_project as BP
    b = whole.bounding_box()
    shift = [BP.BED / 2 - (b[0] + b[3]) / 2, BP.BED / 2 - (b[1] + b[4]) / 2, 0]
    placed = {k: p.translate(shift) for k, p in printed.items()}
    path = BP.write_project([dict(name=f"{who}-penguin", plate=1, settings=SETTINGS,
                                  parts=[(k, p, fil[k]) for k, p in placed.items()])],
                            [f"{who} penguin"], out / f"{who}-penguin.3mf", a.template)
    import taipei101_allen_file as A
    A.check(path, {k.replace("-", "_"): p for k, p in placed.items()})
    write_notes(out, ck, a.minutes, a.grams, a.template, who)
    assert ck["pieces"] == 1 and ck["holes"] == 1 and ck["over"] < 0.5 and not ck["islands"] and not ck["thin"] \
        and abs(ck["overlap"]) < 0.5 and ck["missing"] < 0.5, "see the checks above"
    print("wrote", out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--who", choices=list(WHO), help="one penguin (default: both)")
    ap.add_argument("--size", type=float, default=SIZE, help="its width in mm (the ring hole keeps its size)")
    ap.add_argument("--template", type=Path, help="a project Allen saved in Bambu Studio (his X2D settings and filaments)")
    ap.add_argument("--out", type=Path, default=ROOT / "output")
    ap.add_argument("--minutes", type=float, help="print time from a slicer, for the notes")
    ap.add_argument("--grams", type=float, help="filament from a slicer")
    a = ap.parse_args()
    for who in [a.who] if a.who else WHO:
        make(who, a)


if __name__ == "__main__":
    main()
