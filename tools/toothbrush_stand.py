"""A toothbrush stand for two (Allen, 2026-12-09): "a simple tooth brush stand for 2 ... minimalistic design, and it
cannot accumulate water at the bottom, we have a cup like thing that we use currently and after each use the
toothbrush is wet and our water is hard and its gross and has weird residual at the bottom".

So nothing of the stand is under the brushes. It is a slim arch: two legs and a bar across the top. Each brush hangs
by its neck in a slot in the bar (the head is wider than the slot, so it rests on the slot's two edges), the handle
hangs straight down inside the arch, and its wet end is in the air above the counter: the drips land on the counter,
which wipes clean, and there is no floor, cup or tray to collect water. The brushes hang 44 mm apart, so they never
touch. The legs widen toward the floor (front to back) so it stands steady.

Sized for ordinary manual toothbrushes (the slot takes necks up to 8 mm wide; heads are 10-14 mm wide): a brush
18-20 cm long ends about 1.5-4 cm above the counter. It prints upside down (the bar's top on the plate, the legs up),
one filament, no supports; every slope is 45 degrees or steeper, and the legs' flare leans at most about 20 degrees.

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

P = dict(
    height=185.0,           # floor to the bar's top (where the brush heads rest)
    bar=10.0,               # the bar's thickness (top to underside)
    bar_depth=22.0,         # front to back, at the bar
    foot_depth=84.0,        # front to back, at the floor (the legs flare toward it)
    flare_power=1.8,        # how the legs widen: 1 is a straight taper, higher widens more near the floor
    inner=42.0,             # half the opening's width (the legs' inner faces)
    leg=9.0,                # the legs' thickness, side to side
    inner_round=12.0,       # the opening's top corners (front view)
    outer_chamfer=6.0,      # the arch's outer top corners: a 45-degree cut (it prints upside down: no overhang)
    edge=2.0,               # rounded edges all over (the top face's edges get a small chamfer instead)
    top_chamfer=0.8,
    brush_x=22.0,           # each slot's centre, left and right of the middle (44 mm apart)
    slot=8.0,               # slot width: necks up to 8 mm go in, heads (10-14 mm) rest on its edges
    slot_end=-1.0,          # centre of the slot's round end (y; 0 is the middle of the bar, + is the front)
    slot_flare=1.5,         # 45-degree lead-in at the slot's mouth
    slot_chamfer=0.8,       # 45-degree edge round the slot on the top face
    grid=0.3,               # the body's mesh spacing
)


# ---------------------------------------------------------------- the body (a distance field, then a mesh)

def _depth(z, p=P):
    """Front-to-back depth of the legs at height z (mm above the floor), and its rate of change."""
    zt = p["height"] - p["bar"]
    u = np.clip(1.0 - z / zt, 0.0, 1.0)
    k, a = p["flare_power"], p["foot_depth"] - p["bar_depth"]
    return p["bar_depth"] + a * u ** k, -a * k * u ** (k - 1) / zt


def _round_int(a, b, r):
    """Intersection of two distance fields with the edge between them rounded to radius r."""
    qa, qb = a + r, b + r
    return np.sqrt(np.maximum(qa, 0) ** 2 + np.maximum(qb, 0) ** 2) + np.minimum(np.maximum(qa, qb), 0) - r


def _box2(ax, az):
    return np.sqrt(np.maximum(ax, 0) ** 2 + np.maximum(az, 0) ** 2) + np.minimum(np.maximum(ax, az), 0)


def body_field(x, y, z, p=P):
    """Signed distance (negative inside) of the stand without its slots, in use position: x right, y front, z up."""
    H, T, r = p["height"], p["bar"], p["edge"]
    xo = p["inner"] + p["leg"]
    ax = np.abs(x)
    # front view: two legs and the bar, the opening's top corners rounded (open above: the top is cut flat below)
    outer = _box2(ax - xo, -z)
    ri = p["inner_round"]
    opening = _box2(ax - (p["inner"] - ri), z - (H - T - ri)) - ri
    s2 = np.maximum(outer, -opening)
    d, dd = _depth(z, p)
    t = (np.abs(y) - d / 2) / np.sqrt(1 + (dd / 2) ** 2)
    f = _round_int(s2, t, r)
    corner = (ax + (z - H) - (xo - p["outer_chamfer"])) / math.sqrt(2)
    f = _round_int(f, corner, r)
    f = np.maximum(f, z - H)                                           # the flat top (it lies on the plate)
    c = p["top_chamfer"]
    f = np.maximum(f, (np.abs(y) + (z - H) - (p["bar_depth"] / 2 - c)) / math.sqrt(2))
    return f


def body(p=P) -> M:
    from skimage.measure import marching_cubes
    g = p["grid"]
    xo, H = p["inner"] + p["leg"], p["height"]
    xs = np.arange(-xo - 2, xo + 2 + g, g)
    ys = np.arange(-p["foot_depth"] / 2 - 2, p["foot_depth"] / 2 + 2 + g, g)
    zs = np.arange(-1.0, H + 1.0 + g, g)
    vol = np.empty((len(xs), len(ys), len(zs)), np.float32)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    for k, z in enumerate(zs):
        vol[:, :, k] = body_field(X, Y, np.full_like(X, z), p)
    v, f, _, _ = marching_cubes(vol, 0.0, spacing=(g, g, g))
    v += np.array([xs[0], ys[0], zs[0]])
    mesh = m3d.Mesh(vert_properties=np.ascontiguousarray(v, np.float32), tri_verts=np.ascontiguousarray(f[:, ::-1], np.uint32))
    s = M(mesh)
    if s.status() != m3d.Error.NoError or s.volume() <= 0:         # marching cubes' winding is the other way round
        mesh = m3d.Mesh(vert_properties=np.ascontiguousarray(v, np.float32), tri_verts=np.ascontiguousarray(f, np.uint32))
        s = M(mesh)
    assert s.status() == m3d.Error.NoError and s.volume() > 0, s.status()
    return s.simplify(0.01)


# ---------------------------------------------------------------- the slots

def _slot_pieces(xc: float, p=P, grow: float = 0.0) -> list[CS]:
    """One slot seen from above, as two convex pieces: the slot (a round end, straight sides to the bar's front) and
    the 45-degree lead-in at its mouth. grow widens both (for the chamfer round the top edge)."""
    w, y0, front, e = p["slot"] / 2 + grow, p["slot_end"], p["bar_depth"] / 2, p["slot_flare"]
    arc = [(xc + w * math.cos(a), y0 + w * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 33)]
    slot = CS([arc + [(xc + w, front + 3), (xc - w, front + 3)]])
    mouth = CS([[(xc - w, front - e), (xc + w, front - e), (xc + w + e + 3, front + 3), (xc - w - e - 3, front + 3)]])
    return [slot, mouth]


def slots(p=P) -> M:
    H, T, c = p["height"], p["bar"], p["slot_chamfer"]
    out = []
    for xc in (-p["brush_x"], p["brush_x"]):
        for k, piece in enumerate(_slot_pieces(xc, p)):
            out.append(M.extrude(piece, T + 4).translate([0, 0, H - T - 2]))
            a = M.extrude(piece, 0.01).translate([0, 0, H - c])
            b = M.extrude(_slot_pieces(xc, p, c + 0.02)[k], 0.01).translate([0, 0, H + 0.01])
            out.append(M.batch_hull([a, b]))
    return M.batch_boolean(out, m3d.OpType.Add)


def stand(p=P) -> M:
    return body(p) - slots(p)


# ---------------------------------------------------------------- checks and pictures

def checks(s: M, p=P) -> dict:
    bb = s.bounding_box()
    H, T = p["height"], p["bar"]
    out = dict(size=(round(bb[3] - bb[0], 1), round(bb[4] - bb[1], 1), round(bb[5] - bb[2], 1)),
               volume_cm3=round(s.volume() / 1000, 1), pieces=len(s.decompose()), genus=s.genus())
    # the slots, measured on a slice through the bar: plastic along a line across each slot's round end
    sl = s.slice(H - T / 2)
    widths = []
    for xc in (-p["brush_x"], p["brush_x"]):
        line = CS.square([20.0, 0.02], True).translate([xc, p["slot_end"]])
        widths.append(round(20.0 - (sl ^ line).area() / 0.02, 2))
    out["slot_widths"] = widths
    # nothing under the brushes: no plastic inside the opening below the bar
    lo = s.slice(1.0)
    out["floor_under_brushes_mm2"] = round((lo ^ CS.square([2 * (p["inner"] - 1), 200], True)).area(), 2)
    out["first_layer_mm2"] = round(s.slice(H - 0.1).area(), 0)
    out["feet_mm2"] = round(s.slice(0.1).area(), 0)
    return out


def tip_force(p=P, grams: float = 70.0, brush_g: float = 18.0) -> dict:
    """How hard a sideways pull at the bar (taking a brush out to the front) tips it over, in grams-force."""
    half = p["foot_depth"] / 2 - p["edge"]
    return {f"{n} brush(es) in": round((grams + n * brush_g) * half / p["height"], 1) for n in (0, 1, 2)}


def toothbrush(color_handle: str, length: float = 190.0) -> dict[str, M]:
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


def mockup(s: M, path: Path, p=P) -> None:
    import turkey_scepter as TS
    TS.COLORS.setdefault("bristle", ("#E9EEF2", False))
    TS.COLORS.setdefault("mint", ("#6FC3B2", False))
    scene = {"stand": (s, "white")}
    for xc, col, length in ((-p["brush_x"], "sapphire", 190.0), (p["brush_x"], "mint", 185.0)):
        tb = toothbrush(col, length)
        at = lambda m: m.translate([xc, p["slot_end"] - 0.3, p["height"]])
        scene[f"brush{xc:+.0f}"] = (at(tb["handle"]), col)
        scene[f"bristles{xc:+.0f}"] = (at(tb["bristles"]), "bristle")
    TS.to_glb({k: (v.rotate([-90, 0, 0]).rotate([0, 180, 0]), c) for k, (v, c) in scene.items()}, path)   # GLB: y up, front +z


def upside_down(s: M) -> M:
    """As it prints: the bar's top on the plate, the legs up."""
    r = s.rotate([180, 0, 0])
    bb = r.bounding_box()
    return r.translate([-(bb[0] + bb[3]) / 2, -(bb[1] + bb[4]) / 2, -bb[2]])


SETTINGS = {"layer_height": "0.2", "brim_type": "outer_only", "brim_width": "8", "wall_loops": "3",
            "sparse_infill_density": "25%"}


def write_notes(out: Path, ck: dict, tip: dict, grams: float, minutes: float | None, template: Path | None) -> None:
    fil = BP.filament_names(template) if template else []
    t = (f"about {minutes / 60:.0f} h {minutes % 60:.0f} min" if minutes and minutes >= 60 else
         f"about {minutes:.0f} min" if minutes else "about 3 hours (my guess)")
    lines = [
        "# Toothbrush stand for two",
        "",
        "One plate, one filament, no supports. It prints **upside down**: the top of the arch is on the plate and the "
        "two legs point up. Turn it over when it is done and peel off the brim.",
        "",
        "## What to print",
        "",
        "1. Bambu Studio: **File > Open Project**, pick `toothbrush-stand.3mf`"
        + (" (it opens with your printer and filaments)." if template else "; if it asks, choose **Load geometry only**."),
        "2. Filament: **1**, any PLA (white or a soft color looks best in a bathroom)" + (f" ({fil[0]})." if fil else "."),
        "3. Set on the object already: layer height **0.2 mm**, **Outer brim only** 8 mm (it is tall and stands on the "
        "narrow top of the arch while printing), 3 walls, 25% infill (a bit heavier, so it stands steadier).",
        "4. Plate **Textured PEI**, supports **off**. Wipe the plate with dish soap and warm water first.",
        f"5. **Slice plate**, then **Print plate**. About {grams:.0f} g, {t} (Bambu Studio's time is the real one).",
        "",
        "## How it works",
        "",
        "- Slide each brush in **from the front**, neck first, **bristles facing you**. The head is wider than the slot, "
        "so the brush hangs from its head; the handle hangs straight down inside the arch.",
        "- Nothing is under the brushes: the wet end of the handle is in the air, so the drips land on the counter "
        "(a quick wipe) and nothing collects water. Facing the bristles forward makes their drips fall in front of the "
        "bar too.",
        f"- The brushes hang {2 * P['brush_x']:.0f} mm apart and never touch.",
        "",
        "## Sizes",
        "",
        f"- {ck['size'][0]:.0f} mm wide, {ck['size'][1]:.0f} mm deep at the feet, {ck['size'][2]:.0f} mm tall.",
        f"- Slots {P['slot']:g} mm wide (most necks are 5-7 mm; heads are 10-14 mm wide and rest on the edges).",
        f"- Brushes up to about 20 cm long hang clear of the counter (an 18-19 cm brush ends about 3 cm above it).",
        "- Kids' brushes or very chunky necks wider than 8 mm will not slide in: tell me and I'll widen the slots.",
        f"- It tips over only if the top is pulled with about {tip['0 brush(es) in']:.0f} g of force (more with a brush "
        "in it), so slide a brush out gently, straight to the front.",
        "",
    ]
    (out / "PRINT_NOTES.md").write_text("\n".join(lines))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--template", type=Path, help="a project Allen saved in Bambu Studio (his X2D settings and filaments)")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "toothbrush-stand")
    ap.add_argument("--minutes", type=float, default=None, help="print time from a slicer, for the notes")
    ap.add_argument("--grams", type=float, default=70.0, help="filament from a slicer, for the notes")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    s = stand()
    ck = checks(s)
    print("checks:", ck)
    assert ck["pieces"] == 1 and ck["genus"] == 0, ck
    assert all(abs(w - P["slot"]) < 0.05 for w in ck["slot_widths"]), ck
    assert ck["floor_under_brushes_mm2"] == 0, ck
    tip = tip_force(grams=args.grams)
    print("tips over at (grams-force at the top):", tip)
    printed = upside_down(s)
    import taipei101_gift_box as G                                 # noqa: E402
    thin = G.thin_starts(printed, 0.2, 0.2)
    print("spots over layers thinner than a line:", thin)
    assert not thin

    mockup(s, args.out / "mockup.glb")
    import trimesh                                                 # noqa: E402
    m = printed.to_mesh()
    trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts)).export(args.out / "toothbrush-stand.stl")
    placed = printed.translate([BP.BED / 2, BP.BED / 2, 0])
    BP.write_project([dict(name="toothbrush-stand", plate=1, settings=SETTINGS,
                           parts=[("toothbrush-stand", placed, 1)])], ["toothbrush stand"],
                     args.out / "toothbrush-stand.3mf", args.template)
    write_notes(args.out, ck, tip, args.grams, args.minutes, args.template)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
