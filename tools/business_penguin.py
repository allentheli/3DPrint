"""A business penguin keychain, after a friend's plush (Allen, 2026-12-23: "I want to make a 3d key chain of that
business penguin for him"; then "The key chain hole tab is weird, no brief case or badge, just make two small flappy
wings and make it into a sphere with a flatter bottom so it can stand").

A ball of a penguin chick in a tie: gray belly, dark hood, white face, rosy cheeks, two small wings flapping up, feet
on the floor, a round key ring loop on top. Modelled by hand from Allen's photo (never in git). The character belongs to
its maker: a gift for a friend, not for MakerWorld.

Our model: x right, y up, z toward the viewer, the ball's middle at the origin. It prints standing, as it stands on a
desk: the flat bottom is where the ball's underside reaches 48 degrees from upright, and the wings, beak and loop stay
steeper than that too, so there are no supports. One solid piece; every color is its own part in the 3MF.

    python -I tools/business_penguin.py [--size 40] [--template <his X2D project .3mf>]

writes output/business-penguin/: business-penguin.3mf, mockup.glb, one-color.obj, PRINT_NOTES.md.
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

R = 20.0                         # the ball; everything below is drawn for this size
FLOOR = -R * math.sin(math.radians(48))
HOOD = 2.6                       # the belly ends and the dark hood starts at this height: one level line all round
SKIN = 1.4                       # how deep the face's white goes
LAYER = 0.16
HOLE, HOLE_WALL = 4.5, 2.5       # config.yaml: keyring_hole_diameter (tested 2026-11-11), keyring_hole_min_wall

# part -> (mock-up color, filament number)
PARTS = {"body": ("lightgray", 1), "hood-and-feet": ("darkgray", 2), "beak": ("beakgray", 2), "eyes": ("black", 2),
         "face": ("white", 3), "tie": ("teal", 4), "cheeks": ("peach", 5)}
SPOOL = {1: "light gray", 2: "dark gray or black", 3: "white", 4: "blue", 5: "orange or pink"}
# For the mock-ups, darker than life: the renderer's bright light washes colors out.
COLORS = {"lightgray": "#8E9096", "darkgray": "#2C2D30", "beakgray": "#454A50", "black": "#050506", "white": "#EAE8E4",
          "teal": "#12708A", "peach": "#DE6A35", "spool1": "#8E9096", "spool2": "#1E1F22", "spool3": "#EAE8E4",
          "spool4": "#0B5C93", "spool5": "#C4520C"}


# ---------------------------------------------------------------- shapes

def ball(d: float = 0.0) -> M:
    return M.sphere(R + d, 224)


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
    """`cs` seen from the front, pushed through the front half of the ball."""
    return cs.extrude(60.0)


def raised(cs: CS, height: float, depth: float, slope: float = 1.0, n: int = 10) -> M:
    """`cs` laid on the ball: `depth` mm into it, `height` mm proud, its edges sloping in (1: at 45 degrees)."""
    under = ball(-depth)
    return union([(front(cs.offset(-slope * height * i / n, ROUND)) ^ ball(height * (i + 1) / n)) - under for i in range(n)])


def cap(x: float, y: float, rx: float, ry: float, height: float) -> M:
    """A dome on the ball's skin at (x, y) seen from the front, rx by ry across and `height` proud: part of an egg set
    into the ball, so its edge meets the skin at an angle and no ledge prints over air."""
    n = np.array([x, y, math.sqrt(R * R - x * x - y * y)]) / R
    rs = (1 + height * height / (ry * ry)) / (2 * height / ry)      # sphere radius for a cap 1 wide, height/ry tall
    egg = M.sphere(rs, 72).translate([0, 0, height / ry - rs]).scale([rx, ry, ry])
    yaw, pitch = math.degrees(math.atan2(n[0], n[2])), -math.degrees(math.asin(n[1]))
    return egg.rotate([pitch, yaw, 0]).translate(list(n * (R - 0.02)))


# ---------------------------------------------------------------- the penguin

def face_shape() -> CS:
    """Two white lobes, the dark hood dipping between them to the beak."""
    y = HOOD
    lobes = ellipse(-6.6, y + 3.4, 7.6, 6.2, 24) + ellipse(6.6, y + 3.4, 7.6, 6.2, -24)
    lobes += CS.square([14, 6], True).translate([0, y + 0.8])
    dip = poly([(-4.2, y + 11.5), (4.2, y + 11.5), (1.5, y + 3.6), (-1.5, y + 3.6)])
    soft = (lobes - dip).offset(-2.0, ROUND, circular_segments=48).offset(2.6, ROUND, circular_segments=48)
    return soft.offset(-0.6, ROUND, circular_segments=48)


def foot(side: int, height: float = 3.2, n: int = 20) -> M:
    """A flat little foot on the floor, three toes forward, its top rounded over."""
    toes = [ellipse(dx, dz, 1.6, 1.8) for dx, dz in ((-2.6, 3.2), (0.0, 4.0), (2.6, 3.2))]
    s = CS.batch_boolean([ellipse(0, 0, 4.1, 4.2)] + toes, m3d.OpType.Add).offset(-0.3, ROUND).offset(0.3, ROUND)
    s = s.rotate(-side * 12.0).translate([side * 6.9, 14.0]).mirror([0, 1])
    steps = [(2.2 * (1 - math.sqrt(1 - (i / n) ** 2)), height * (i + 1) / n) for i in range(n)]
    return union([s.offset(-inset, ROUND).extrude(h) for inset, h in steps]).rotate([-90, 0, 0]).translate([0, FLOOR, 0])


def wing(side: int) -> M:
    """A small flipper flapping up and out; its underside climbs at 45 degrees or steeper."""
    p0, p1, p2 = np.array([14.6, -7.6]), np.array([21.6, -3.9]), np.array([24.4, 1.0])
    ts = np.linspace(0, 1, 13)
    path = [((1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t * t * p2, 3.9 - 2.3 * t ** 1.4, 2.5 - 1.1 * t) for t in ts]
    blob = lambda c, r, t: M.sphere(1.0, 64).scale([r, r, t]).translate([c[0], c[1], 0])
    s = union([M.batch_hull([blob(*a), blob(*b)]) for a, b in zip(path, path[1:])])
    return s if side > 0 else s.mirror([1, 0, 0])


def ring_loop(scale: float) -> M:
    """A round ring standing on top of the head, its bottom sunk into it, like the loop of a tree ornament; the hole
    runs front to back. The hole and wall stay the tested size whatever the penguin's size. The only bridge in the
    whole print is the roof of its hole, about 2.5 mm across."""
    k = 1 / scale
    tube = CS.circle(1.0, 48).scale([HOLE_WALL / 2 * k, 1.8 * k]).translate([(HOLE + HOLE_WALL) / 2 * k, 0])
    return tube.revolve(96).translate([0, R + 1.9 * k, 0])        # revolved around y, which revolve() lays along z


def tie() -> M:
    y = HOOD - 1.3
    knot = rounded([(-2.8, y), (2.8, y), (1.8, y - 2.9), (-1.8, y - 2.9)], 0.3)
    blade = rounded([(-1.6, y - 2.4), (1.6, y - 2.4), (3.1, y - 8.6), (0, y - 11.2), (-3.1, y - 8.6)], 0.3)
    return union([raised(blade, 0.6, 0.9), raised(knot, 1.0, 0.9, 0.55)])


def build(size: float = 2 * R) -> dict[str, M]:
    """Every color's part; they share faces and never overlap."""
    scale = size / (2 * R)
    base = ball().trim_by_plane([0, 1, 0], FLOOR)
    # The ball is split, never rebuilt, so the colors meet on one clean line.
    head, belly = base.split_by_plane([0, 1, 0], HOOD)
    face, head = head.split(front(face_shape()) - ball(-SKIN))
    cheeks, face = face.split(union([front(ellipse(s * 10.3, HOOD + 1.75, 1.8, 1.15, -s * 8)) for s in (-1, 1)]) - ball(-1.0))
    order = [("body", belly), ("hood", head), ("face", face), ("cheeks", cheeks),
             ("loop", ring_loop(scale) - ball(-0.8)), ("wings", union([wing(-1), wing(1)]) - ball(-0.8)),
             ("beak", cap(0, HOOD + 4.6, 3.1, 2.15, 1.45)),
             ("eyes", union([cap(s * 7.0, HOOD + 4.3, 1.4, 1.45, 0.65) for s in (-1, 1)])),
             ("feet", union([foot(-1), foot(1)])), ("tie", tie())]
    out = {}
    for i, (k, p) in enumerate(order):
        later = [q for _, q in order[i + 1:]]
        out[k] = clean(p - union(later) if later else p)
    out["body"] = clean(out["body"] + out.pop("wings"))
    out["hood-and-feet"] = clean(union([out.pop("hood"), out.pop("loop"), out.pop("feet")]))
    return {k: out[k].scale([scale] * 3) for k in PARTS}


def as_printed(m: M, scale: float = 1.0) -> M:
    """Standing on the plate, facing the front of the printer."""
    return m.rotate([90, 0, 0]).translate([0, 0, -FLOOR * scale])


# ---------------------------------------------------------------- checks and files

def check(printed: dict[str, M]) -> dict:
    import taipei101_gift_box as G
    whole = clean(union(list(printed.values())))
    islands, over = G.support_check(whole, LAYER, 55.0)
    b = whole.bounding_box()
    top = {f: 0.0 for f in SPOOL}
    layers, changes, before = {}, 0, set()
    n = math.ceil(b[5] / LAYER)
    for i in range(n):
        z = (i + 0.5) * LAYER
        here = {PARTS[k][1] for k, p in printed.items() if p.slice(z).area() > 0.02}
        for f in here:
            layers[f] = layers.get(f, 0) + 1
            top[f] = i + 1
        changes += len(here) - 1 + (0 if not before or before & here else 1)
        before = here
    c = whole.to_mesh()
    first = whole.slice(0.1)
    return dict(size=[round(b[i + 3] - b[i], 1) for i in range(3)], pieces=len(whole.decompose()), holes=whole.genus(),
                islands=islands, over=round(over, 2), thin=G.thin_starts(whole, 0.2, LAYER),
                overlap=round(sum(p.volume() for p in printed.values()) - whole.volume(), 3),
                first_layer=round(first.area()), layers=n, layers_per_spool=dict(sorted(layers.items())), last_layer=top,
                changes=changes, volume=round(whole.volume() / 1000, 1), triangles=len(c.tri_verts), whole=whole)


def write_glb(parts: dict[str, M], path: Path, spools: bool = False) -> None:
    import turkey_scepter as TS
    scene = {}
    for k, p in parts.items():
        col = f"spool{PARTS[k][1]}" if spools else PARTS[k][0]
        TS.COLORS["c" + col] = (COLORS[col], False)                 # 'c...' keeps the renderer's own black/white away
        scene[k] = (p, "c" + col)
    TS.to_glb(scene, path)


def write_notes(out: Path, ck: dict, minutes: float | None, grams: float | None, template: Path | None) -> None:
    rows = "\n".join(f"| {f} | {w} | {', '.join(k for k, v in PARTS.items() if v[1] == f)} |" for f, w in SPOOL.items())
    time = (f"PrusaSlicer (Bambu-like speeds) says about {minutes / 60:.1f} h and {grams:.0f} g for the printing itself, "
            f"plus " if minutes else "")
    total = (minutes or 60) / 60 + ck["changes"] * 1.5 / 60
    how = ("**File > Open Project**" if template else
           "**File > Import > Import 3MF/STL/STEP/SVG/OBJ/AMF...**, pick the file, choose **Load geometry only** if asked")
    pause = ck["last_layer"][4] + 1
    (out / "PRINT_NOTES.md").write_text(f"""# Business penguin keychain: print notes

{ck['size'][0]} mm wide with its wings, {ck['size'][1]} mm front to back, {ck['size'][2]} mm tall with the loop. One solid
piece, printed standing. No supports.

1. In Bambu Studio: {how}.
2. Set the spools. Every color is its own part, so you can change any of them in the **Objects** list:

| Filament | Color | Parts |
| --- | --- | --- |
{rows}

3. Check these in the object's settings: **Layer height** {LAYER} mm, **Wall loops** 4, **Wall generator** Arachne,
   **Sparse infill density** 15%, **Enable support** off.
4. Plate: textured PEI, as usual for PLA.
5. Time: {time}about {ck['changes']} color changes at
   maybe 1.5 minutes each: roughly {total:.0f} h in all (my guess; Bambu Studio's number after slicing is the real one).
   A second penguin on the same plate adds no color changes, only its own printing time.
6. After printing: a 25 mm split ring through the loop (4.5 mm hole, your tested size).

**Only 4 AMS slots free?** The blue tie is finished before the cheeks start, so one slot can do both: set the cheeks to
filament 4 too, slice, and in **Preview** drag the layer slider to layer {pause}, right-click its **+** and pick **Add
Pause**. When the printer pauses, swap the blue spool for the orange one in that slot and press resume. (Not tried yet.)

Not printed yet. The character belongs to its maker: fine as a gift, not for MakerWorld.
""")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--size", type=float, default=2 * R, help="the ball's width in mm (the ring hole keeps its size)")
    ap.add_argument("--template", type=Path, help="a project Allen saved in Bambu Studio (his X2D settings and filaments)")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "business-penguin")
    ap.add_argument("--minutes", type=float, help="print time from a slicer, for the notes")
    ap.add_argument("--grams", type=float, help="filament from a slicer")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)

    parts = build(a.size)
    printed = {k: as_printed(p, a.size / (2 * R)) for k, p in parts.items()}
    ck = check(printed)
    whole = ck.pop("whole")
    print("checks:", ck)
    write_glb(parts, a.out / "mockup.glb")
    write_glb(parts, a.out / "mockup-spools.glb", spools=True)

    # The whole penguin in one color, for slicing here (an OBJ keeps its corners shared; an STL opened tiny gaps).
    m = whole.to_mesh()
    (a.out / "one-color.obj").write_text(
        "".join(f"v {x:.6f} {y:.6f} {z:.6f}\n" for x, y, z in np.asarray(m.vert_properties)[:, :3])
        + "".join(f"f {i + 1} {j + 1} {k + 1}\n" for i, j, k in np.asarray(m.tri_verts)))
    import bambu_project as BP
    b = whole.bounding_box()
    shift = [BP.BED / 2 - (b[0] + b[3]) / 2, BP.BED / 2 - (b[1] + b[4]) / 2, 0]
    settings = {"layer_height": str(LAYER), "wall_loops": "4", "wall_generator": "arachne", "sparse_infill_density": "15%",
                "enable_support": "0"}
    placed = {k: p.translate(shift) for k, p in printed.items()}
    path = BP.write_project([dict(name="business-penguin", plate=1, settings=settings,
                                  parts=[(k, p, PARTS[k][1]) for k, p in placed.items()])],
                            ["business penguin"], a.out / "business-penguin.3mf", a.template)
    import taipei101_allen_file as A
    A.check(path, {k.replace("-", "_"): p for k, p in placed.items()})
    write_notes(a.out, ck, a.minutes, a.grams, a.template)
    assert ck["pieces"] == 1 and ck["holes"] == 1 and ck["over"] < 0.5 and not ck["islands"] and not ck["thin"] \
        and abs(ck["overlap"]) < 0.5, "see the checks above"
    print("wrote", a.out)


if __name__ == "__main__":
    main()
