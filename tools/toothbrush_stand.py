"""A toothbrush stand for two (Allen, 2026-12-09): "a simple tooth brush stand for 2 ... minimalistic design, and it
cannot accumulate water at the bottom, we have a cup like thing that we use currently and after each use the
toothbrush is wet and our water is hard and its gross and has weird residual at the bottom".

My first try (the brushes hanging by their heads from slots in an arch) he turned down: "I dont like it when the
plastic touches the brush, its ok that the toothbrush touches the counter", with three sketches. From the mock-ups of
those he picked the first, rings on a post with rings at the foot ("so it wont slide around"), and asked for "little
ball feet to minimize the contact of the ring with the wet counter. I need it to be stable too though. u can modify
the design more".

So: each brush stands on the counter, inside a ring at the foot that keeps its end from sliding away, and leans
loosely in a ring at mid-height (95 mm). Both rings have a pointed inner edge, so the brush touches the plastic at one
small spot only, in the middle of the handle; everywhere else there is air. Nothing is under the brushes' ends: the
water runs to the counter (a quick wipe), not into a cup. The foot rings stand 4.5 mm above the counter on little ball
feet, so the wet spot does not reach them. For a steady stand, a bar runs front to back under the post, with a ball
foot at each end: four feet in a wide diamond (about 9 x 9 cm), the brushes well inside it, and the base printed solid
so the weight is low.

Two pieces, both printed upside down with no supports: the top (two rings and the post, the rings' top face on the
plate) and the base (two foot rings and the bar, its top face on the plate, the ball feet up). The post's end is a
rectangular peg that presses into the base's socket (gap 0.20 mm, crush ribs biting 0.10 mm: the Taipei stand's
tested numbers); being a rectangle, it only goes in with the rings lined up.

    python -I tools/toothbrush_stand.py [--template <his X2D .3mf>] [--out output/toothbrush-stand]
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import manifold3d as m3d
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import bambu_project as BP  # noqa: E402

M, CS = m3d.Manifold, m3d.CrossSection
SEG = 128

P = dict(
    brush_x=27.0,            # each brush's ring centre, left and right of the middle (54 mm apart)
    # the top rings: the brush leans in one at mid-height
    ring_z=95.0,             # height of the top rings' middle above the counter
    ring_in=30.0,            # opening at the pointed edge (handles are up to about 22 mm across)
    ring_band=6.0,           # from the pointed edge to the ring's outside
    ring_t=6.0,              # thickness
    # the foot rings: the brush's end stands on the counter inside one
    foot_in=26.0, foot_band=7.5, base_t=8.0,
    lift=4.5,                # the base's underside above the counter (on the ball feet)
    ball=2.75,               # ball feet radius (each ball reaches up into the base through a neck narrower than the
                             # ring's flat underside, and its sides lean at most 40 degrees as it prints)
    bar_reach=42.0,          # the bar's feet this far in front of and behind the post
    bar_w=14.0,
    edge_flat=0.6,           # the pointed inner edges end in a flat this tall (no knife edge)
    point_cut=1.2,           # the 45-degree cut above the pointed edge
    point_relief=2.0,        # below the point the opening is this much wider all round
    chamfer=0.8,             # outside edges
    # the post and its joint
    post_r=6.0, hub_r=10.0, base_hub_r=11.0, boss=2.5,     # the base's hub reaches this much below its underside
    peg=(10.0, 8.0),         # the post's end: a rectangle, so it only goes in one way (or turned half round)
    gap=0.20, bite=0.10,     # socket: Taipei stand's tested numbers (square socket, 2026-12-05)
    rib_base=1.6, rib_tip=0.4, rib_ramp=1.0,
)


# ---------------------------------------------------------------- shapes

def ring(r_in: float, band: float, z0: float, z1: float, p=P) -> M:
    """A ring with a pointed inner edge near its top and chamfered outer edges: a 45-degree cut of `point_cut` above
    the point, a small flat, then 45 degrees back out by `point_relief` and straight down to the underside. A brush
    leaning up to about 15 degrees touches only the point. The face that lies on the plate is a wide band (the rings
    print upside down)."""
    f, c, ct, cr = p["edge_flat"], p["chamfer"], p["point_cut"], p["point_relief"]
    ro = r_in + band
    zp = z1 - ct                                           # top of the pointed edge's flat
    prof = CS([[(r_in + cr, z0), (ro - c, z0), (ro, z0 + c), (ro, z1 - c), (ro - c, z1), (r_in + ct, z1),
                (r_in, zp), (r_in, zp - f), (r_in + cr, zp - f - cr)]])
    return M.revolve(prof, SEG)


def slab(cs: CS, z0: float, z1: float, c_bot: float, c_top: float) -> M:
    """A convex outline made solid from z0 to z1, its bottom and top edges cut at 45 degrees."""
    parts = [cs.offset(-c_bot).extrude(0.01).translate([0, 0, z0]),
             cs.extrude(0.01).translate([0, 0, z0 + c_bot]),
             cs.extrude(0.01).translate([0, 0, z1 - c_top - 0.01]),
             cs.offset(-c_top).extrude(0.01).translate([0, 0, z1 - 0.01])]
    return M.batch_hull(parts)


def stadium(a, b, r: float) -> CS:
    return CS.batch_hull([CS.circle(r, 64).translate(list(a)), CS.circle(r, 64).translate(list(b))])


def base_top(p=P) -> float:
    return p["lift"] + p["base_t"]


def top_piece(p=P) -> M:
    """The two rings the brushes lean in, and the post down to the base (its rectangular peg included). In use
    position: z is height above the counter."""
    zr0, zr1 = p["ring_z"] - p["ring_t"] / 2, p["ring_z"] + p["ring_t"] / 2
    rings = [ring(p["ring_in"] / 2, p["ring_band"], zr0, zr1).translate([x, 0, 0])
             for x in (-p["brush_x"], p["brush_x"])]
    hub = slab(CS.circle(p["hub_r"], SEG), zr0, zr1, 0.0, p["chamfer"])      # the flare meets its underside
    zb = base_top(p)
    post = M.cylinder(zr0 - zb + 0.01, p["post_r"], p["post_r"], SEG).translate([0, 0, zb])
    fl = p["hub_r"] - p["post_r"]                              # a 45-degree flare from the post into the hub
    flare = M.cylinder(fl + 0.01, p["post_r"], p["hub_r"], SEG).translate([0, 0, zr0 - fl])
    a, b = p["peg"]
    z_end = p["lift"] - p["boss"] + 0.4                       # 0.4 short of the socket's far end
    peg = slab(CS.square([a, b], True), z_end, zb, 0.5, 0.0)               # its corners reach past the post
    return M.batch_boolean(rings + [hub, post, flare, peg], m3d.OpType.Add)


def feet_at(p=P) -> list[tuple[float, float]]:
    xo = p["brush_x"] + (p["foot_in"] / 2 + p["point_relief"] + p["foot_in"] / 2 + p["foot_band"] - p["chamfer"]) / 2
    return [(0.0, p["bar_reach"]), (0.0, -p["bar_reach"]), (-xo, 0.0), (xo, 0.0)]


def base_piece(p=P) -> M:
    """The two foot rings, the bar front to back with a ball foot at each end, a ball foot outside each ring, and the
    socket for the post's peg. In use position."""
    z0, z1, c = p["lift"], base_top(p), p["chamfer"]
    rings = [ring(p["foot_in"] / 2, p["foot_band"], z0, z1).translate([x, 0, 0]) for x in (-p["brush_x"], p["brush_x"])]
    bar = slab(stadium((0, -p["bar_reach"]), (0, p["bar_reach"]), p["bar_w"] / 2), z0, z1, c, c)
    hub = slab(CS.circle(p["base_hub_r"], SEG), z0 - p["boss"], z1, c, c)
    r = p["ball"]
    balls = [M.sphere(r, 64).translate([x, y, r]) for x, y in feet_at(p)]
    body = M.batch_boolean(rings + [bar, hub] + balls, m3d.OpType.Add)
    return body - socket(p) + crush_ribs(p)


def socket(p=P) -> M:
    a, b = p["peg"]
    g = p["gap"]
    zs, zt = p["lift"] - p["boss"] - 1, base_top(p)
    hole = CS.square([a + 2 * g, b + 2 * g], True).extrude(zt - zs + 1).translate([0, 0, zs])
    mouth = M.batch_hull([CS.square([a + 2 * g, b + 2 * g], True).extrude(0.01).translate([0, 0, zt - 0.5]),
                          CS.square([a + 2 * g + 1.0, b + 2 * g + 1.0], True).extrude(0.01).translate([0, 0, zt + 0.01])])
    return hole + mouth


def crush_ribs(p=P) -> M:
    """One small ridge down the middle of each socket wall, standing in past the peg by `bite`, fading into the wall
    over the last mm toward the mouth (the Taipei stand's ribs, one per wall here: the peg is small)."""
    a, b = p["peg"]
    g, bite = p["gap"], p["bite"]
    z0, z1 = p["lift"] - p["boss"], base_top(p) - 0.5        # the socket's far end to just under the mouth chamfer
    out = []
    for half, ang in ((a / 2, 0), (b / 2, 90), (a / 2, 180), (b / 2, 270)):
        w = half + g
        prof = lambda s, w=w: CS([[(w + 0.1, -p["rib_base"] / 2), (w + 0.1, p["rib_base"] / 2),
                                   (w - s, p["rib_tip"] / 2), (w - s, -p["rib_tip"] / 2)]])
        full = prof(g + bite)
        body = full.extrude(z1 - p["rib_ramp"] - z0).translate([0, 0, z0])
        ramp = M.batch_hull([full.extrude(0.01).translate([0, 0, z1 - p["rib_ramp"] - 0.01]),
                             prof(-0.05).extrude(0.01).translate([0, 0, z1 - 0.01])])
        out.append((body + ramp).rotate([0, 0, ang]))
    return M.batch_boolean(out, m3d.OpType.Add)


# ---------------------------------------------------------------- checks

def _gap_x(cs: CS, x0: float, x1: float, y: float) -> float:
    """Empty length along a line from x0 to x1 at y, through a slice."""
    line = CS.square([x1 - x0, 0.02], True).translate([(x0 + x1) / 2, y])
    return (x1 - x0) - (cs ^ line).area() / 0.02


def overhang_area(s: M, limit_deg: float = 60.0, skip_below: float = 0.3) -> float:
    """Area (mm2) of faces that point down more than `limit_deg` from vertical, above the first layer: as printed."""
    m = s.to_mesh()
    v = np.asarray(m.vert_properties)[:, :3]
    t = np.asarray(m.tri_verts)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    n = np.cross(b - a, c - a)
    ln = np.maximum(np.linalg.norm(n, axis=1), 1e-12)
    area, nz = ln / 2, n[:, 2] / ln
    low = np.minimum(np.minimum(a[:, 2], b[:, 2]), c[:, 2])
    bad = (nz < -math.cos(math.radians(90 - limit_deg))) & (low > skip_below)
    return float(area[bad].sum())


def checks(top: M, base: M, p=P) -> dict:
    out = {}
    for name, s in (("top", top), ("base", base)):
        bb = s.bounding_box()
        out[name] = dict(size=tuple(round(bb[k + 3] - bb[k], 1) for k in range(3)), cm3=round(s.volume() / 1000, 1),
                         pieces=len(s.decompose()), genus=s.genus())
    # the openings, measured on slices through the pointed edges
    bx, zp = p["brush_x"], p["point_cut"] + p["edge_flat"] / 2
    out["top_opening"] = round(_gap_x(top.slice(p["ring_z"] + p["ring_t"] / 2 - zp), bx - 20, bx + 20, 0.0), 2)
    out["foot_opening"] = round(_gap_x(base.slice(base_top(p) - zp), bx - 20, bx + 20, 0.0), 2)
    # the joint, on a slice halfway down the socket: the gap beside a rib, and how far the ribs reach past the peg
    zj = (p["lift"] + base_top(p)) / 2
    sock, peg = base.slice(zj), top.slice(zj)
    a, b = p["peg"]
    pb = peg.bounds()
    out["peg"] = [round(pb[2] - pb[0], 2), round(pb[3] - pb[1], 2)]
    out["socket_wall_gap"] = round(_gap_x(sock, 0.0, a / 2 + 1.0, b / 2 - 0.3) - a / 2, 2)
    out["rib_bite"] = round(a / 2 - _gap_x(sock, 0.0, a / 2 + 1.0, 0.0), 2)
    out["only_ribs_touch_mm3"] = round((top ^ base).volume() - (top ^ crush_ribs(p)).volume(), 3)
    out["feet"] = len(base.slice(0.05).decompose())
    xs = [abs(x) for x, _ in feet_at(p)]
    out["footprint_mm"] = (round(2 * max(xs) + 2 * p["ball"]), round(2 * p["bar_reach"] + 2 * p["ball"]))
    out["height_mm"] = round(top.bounding_box()[5], 1)
    return out


def tip_force(grams: float, p=P) -> float:
    """Grams-force pushing sideways at the top rings that tips the stand over its nearest edge of feet (the diamond
    of four feet; the weight is over the post)."""
    x1, y0 = max(abs(x) for x, _ in feet_at(p)), p["bar_reach"]
    d = x1 * y0 / math.hypot(x1, y0)
    return round(grams * d / (p["ring_z"] + p["ring_t"] / 2), 1)


# ---------------------------------------------------------------- mock-up

def toothbrush(length: float = 190.0) -> dict[str, M]:
    """A plain manual toothbrush for the mock-up, hanging: the head's underside at z = 0, bristles to the front (+y)."""
    head_len, neck_len = 32.0, 30.0
    rr = lambda w, t: CS.square([w - 3, t - 3], True).offset(1.5, m3d.JoinType.Round)
    slices = []
    # (z, width, thickness) from the head down the neck to the handle's end
    prof = [(head_len, 11.5, 5.0), (3.0, 11.5, 5.0), (0.0, 8.0, 4.8), (-6.0, 5.8, 4.6), (-neck_len, 7.5, 6.0),
            (-neck_len - 25, 13.0, 11.0), (-neck_len - 70, 15.0, 13.0), (-length + head_len + 40, 13.0, 11.0),
            (-length + head_len + 3, 12.0, 9.5), (-length + head_len, 9.0, 7.0)]
    for (z1, w1, t1), (z2, w2, t2) in zip(prof, prof[1:]):
        a = M.extrude(rr(w1, t1), 0.01).translate([0, 0, z1])
        b = M.extrude(rr(w2, t2), 0.01).translate([0, 0, z2])
        slices.append(M.batch_hull([a, b]))
    handle = M.batch_boolean(slices, m3d.OpType.Add)
    tufts = []
    for i in range(7):
        for j in (-1, 0, 1):
            tufts.append(M.cylinder(10.5, 1.2, 1.2, 12).rotate([-90, 0, 0]).translate([j * 3.3, 2.4, 5.5 + i * 3.8]))
    return {"handle": handle, "bristles": M.batch_boolean(tufts, m3d.OpType.Add)}


def standing_brush(xb: float, length: float, p=P) -> tuple[M, M, float]:
    """A brush standing on the counter, its end forward in its foot ring, leaning back until its handle meets the
    back of the top ring's pointed edge. Returns handle, bristles and the lean in degrees."""
    tb = toothbrush(length)
    half_thick = 6.5                                           # the mock-up handle at the ring's height
    tip_y = p["foot_in"] / 2 - 4.5 - 4.0                       # the handle's end 4 mm from the front of its foot ring
    at_ring = -p["ring_in"] / 2 + half_thick
    lean = math.degrees(math.atan((tip_y - at_ring) / p["ring_z"]))
    f = lambda m: m.translate([0, 0, length - 32.0]).rotate([lean, 0, 0]).translate([xb, tip_y, 0])
    return f(tb["handle"]), f(tb["bristles"]), lean


def mockup(parts: dict[str, M], path: Path, brushes: bool = True, p=P) -> None:
    import turkey_scepter as TS
    TS.COLORS.setdefault("bristle", ("#E9EEF2", False))
    TS.COLORS.setdefault("mint", ("#6FC3B2", False))
    scene = {k: (v, "white") for k, v in parts.items()}
    if brushes:
        for xb, col, length in ((-p["brush_x"], "sapphire", 190.0), (p["brush_x"], "mint", 185.0)):
            h, b, _ = standing_brush(xb, length, p)
            scene[f"brush{xb:+.0f}"] = (h, col)
            scene[f"bristles{xb:+.0f}"] = (b, "bristle")
    TS.to_glb({k: (v.rotate([-90, 0, 0]).rotate([0, 180, 0]), c) for k, (v, c) in scene.items()}, path)


# ---------------------------------------------------------------- print file

def upside_down(s: M) -> M:
    r = s.rotate([180, 0, 0])
    bb = r.bounding_box()
    return r.translate([-(bb[0] + bb[3]) / 2, -(bb[1] + bb[4]) / 2, -bb[2]])


TOP_SETTINGS = {"layer_height": "0.2", "brim_type": "outer_only", "brim_width": "5", "wall_loops": "3",
                "sparse_infill_density": "100%"}                                          # solid: heavier, steadier
BASE_SETTINGS = {"layer_height": "0.2", "wall_loops": "3", "sparse_infill_density": "100%"}   # solid: weight low down


def write_notes(out: Path, ck: dict, grams: dict, minutes: float | None, template: Path | None, p=P) -> None:
    fil = BP.filament_names(template) if template else []
    t = (f"about {minutes // 60:.0f} h {minutes % 60:.0f} min" if minutes and minutes >= 60 else
         f"about {minutes:.0f} min" if minutes else "about 2 hours (my guess)")
    tot = grams["top"] + grams["base"]
    lines = [
        "# Toothbrush stand for two",
        "",
        "One plate, one filament, no supports. Two pieces, both printed **upside down**: the top (two rings and the "
        "post: rings on the plate, post pointing up) and the base (flat on the plate, the little ball feet pointing up).",
        "",
        "## What to print",
        "",
        "1. Bambu Studio: **File > Open Project**, pick `toothbrush-stand.3mf`"
        + (" (it opens with your printer and filaments)." if template else "; if it asks, choose **Load geometry only**."),
        "2. Filament: **1**, any PLA (white looks clean in a bathroom)" + (f" ({fil[0]})." if fil else "."),
        "3. Set on the pieces in the file: layer height **0.2 mm**; the top (the tall piece) gets a 5 mm **Outer brim "
        "only**; both print at **100% infill** (solid), so it is as heavy and steady as it can be."
        + ("" if template else " If Bambu Studio loaded geometry only, set them yourself: click each piece in the "
           "object list on the left, then on the right **Strength** tab, **Sparse infill density** = **100%**; for "
           "the tall piece also the **Others** tab, **Brim type** = **Outer brim only**, **Brim width** = **5 mm**."),
        "4. Plate **Textured PEI**, supports **off**.",
        f"5. **Slice plate**, then **Print plate**. About {tot:.0f} g, {t} (Bambu Studio's time is the real one).",
        "",
        "## Putting it together",
        "",
        "1. Peel the brim off the top piece.",
        "2. Turn the base over (ball feet down) and the top piece over (rings on top).",
        "3. Push the post's rectangular end straight down into the hole in the middle of the base, the rings lined up "
        "over the foot rings, until the post sits on the base. It is a tight push fit (small ribs in the hole grip it): "
        "push with the base on a table. A drop of super glue makes it permanent.",
        "   - Too tight: shave the ribs in the hole a little with a hobby knife. Loose: a drop of super glue.",
        "",
        "## How it works",
        "",
        "- Drop each brush, handle first, through a top ring into the foot ring below it. Its end stands on the counter; "
        "it leans in the top ring and touches it at one small spot (the rings' inner edges are pointed). Nothing else "
        "touches it.",
        f"- The foot rings stand {p['lift']:g} mm above the counter on little ball feet, so the drips stay on the "
        "counter and do not touch the plastic. Wipe the counter under it now and then; nothing collects water.",
        f"- The brushes stand {2 * p['brush_x']:.0f} mm apart and never touch.",
        "",
        "## Sizes",
        "",
        f"- {ck['footprint_mm'][0]:.0f} x {ck['footprint_mm'][1]:.0f} mm on the counter (four ball feet), "
        f"{ck['height_mm']:.0f} mm tall.",
        f"- Top rings {ck['top_opening']:.0f} mm across at the edge, {p['ring_z']:.0f} mm up (handles up to about "
        f"22 mm go through); foot rings {ck['foot_opening']:.0f} mm.",
        "",
    ]
    (out / "PRINT_NOTES.md").write_text("\n".join(lines))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--template", type=Path, help="a project Allen saved in Bambu Studio (his X2D settings and filaments)")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "toothbrush-stand")
    ap.add_argument("--minutes", type=float, default=104.0, help="print time from a slicer (PrusaSlicer, Bambu-like speeds: 60 + 43 min)")
    ap.add_argument("--grams-top", type=float, default=23.0, help="filament for the top from a slicer (PrusaSlicer: 18.7 cm3)")
    ap.add_argument("--grams-base", type=float, default=27.0, help="filament for the base from a slicer (PrusaSlicer: 21.8 cm3)")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    top, base = top_piece(), base_piece()
    ck = checks(top, base)
    print("checks:", ck)
    assert ck["top"]["pieces"] == 1 and ck["base"]["pieces"] == 1, ck
    assert abs(ck["top_opening"] - P["ring_in"]) < 0.1 and abs(ck["foot_opening"] - P["foot_in"]) < 0.1, ck
    assert abs(ck["socket_wall_gap"] - P["gap"]) < 0.02 and abs(ck["rib_bite"] - P["bite"]) < 0.02, ck
    assert ck["feet"] == 4 and ck["only_ribs_touch_mm3"] < 0.01, ck
    grams = dict(top=args.grams_top or round(top.volume() / 1000 * 1.24),
                 base=args.grams_base or round(base.volume() / 1000 * 1.24))
    print("grams:", grams, "tips over at (g-force at the top rings):", tip_force(grams["top"] + grams["base"]))

    import taipei101_gift_box as G                                 # noqa: E402
    pt, pb = upside_down(top), upside_down(base)
    for name, s in (("top", pt), ("base", pb)):
        thin = G.thin_starts(s, 0.2, 0.2)
        oh = overhang_area(s)
        print(f"{name}: spots over layers thinner than a line {thin}; faces past 60 degrees {oh:.1f} mm2")
        assert not thin and oh < 1.0, (name, thin, oh)

    assembled = dict(top=top, base=base)
    mockup(assembled, args.out / "mockup.glb")
    mockup(assembled, args.out / "mockup-empty.glb", brushes=False)
    import trimesh                                                 # noqa: E402
    for name, s in (("top", pt), ("base", pb)):
        m = s.to_mesh()
        trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts)).export(
            args.out / f"toothbrush-stand-{name}.stl")
    # side by side on the plate: the top behind, the base in front
    bt, bb = pt.bounding_box(), pb.bounding_box()
    gap = 15.0
    y_top = BP.BED / 2 + (bb[4] - bb[1] + gap) / 2
    y_base = BP.BED / 2 - (bt[4] - bt[1] + gap) / 2
    objects = [dict(name="toothbrush-stand-top", plate=1, settings=TOP_SETTINGS,
                    parts=[("top", pt.translate([BP.BED / 2, y_top, 0]), 1)]),
               dict(name="toothbrush-stand-base", plate=1, settings=BASE_SETTINGS,
                    parts=[("base", pb.translate([BP.BED / 2, y_base, 0]), 1)])]
    BP.write_project(objects, ["toothbrush stand"], args.out / "toothbrush-stand.3mf", args.template)
    write_notes(args.out, ck, grams, args.minutes, args.template)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
