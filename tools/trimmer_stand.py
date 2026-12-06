"""A little drying stand for the nose hair trimmer's tips (Allen, 2026-12-06): "a small stand, shape like an oval
table with four legs. On the table there needs to be two holes, one 15.2mm in diameter and another 7.3mm in
diameter. The long part of the oval should be about 6cm. The two holes should be about 3cm a part. The table should
be about 3.2cm tall ... to [dry] the parts of the tips of my nose hair trimmer where I need to wash them after use".

Then his caliper photos: 15.2 and 7.3 mm are the parts themselves (the metal cutter head across its wide base, and a
small white plastic piece), so a hole that size would be too tight to take the part, and one a bit bigger would let it
fall straight through. Each hole is now a seat: 0.4 mm bigger than the part all round (the Taipei stand's tested light
pocket) and 2.5 mm deep, then a 45-degree funnel the part rests on, then a smaller drain hole, so the water runs out
of the part and down onto the counter.

An oval top 60 x 40 mm (the short side is my choice), the two seats on the long middle line 30 mm apart centre to
centre; a slim apron under the top's edge joins the four legs, which taper and lean out a little, like a table's.
32 mm tall. It prints upside down (the table's face on the plate), one filament, no supports: the funnels are the
only overhang, at 45 degrees.

    python -I tools/trimmer_stand.py [--template <his X2D .3mf>] [--out output/trimmer-stand]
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
ROUND = m3d.JoinType.Round
SEG = 256

P = dict(
    length=60.0, width=40.0,            # the oval top
    height=32.0, top=5.0,               # whole stand; thickness of the top (seat + funnel + 0.5 mm)
    face_chamfer=0.6, under_round=1.2,  # 45-degree edge on the face (it sits on the plate), rounded edge underneath
    parts=[(15.2, -15.0, 12.0), (7.3, 15.0, 5.0)],  # (part diameter, centre x, drain hole): 30 mm apart
    fit=0.4,                            # seat this much bigger than the part all round (Taipei light pocket: tested)
    seat_depth=2.5,                     # straight seat, then a 45-degree funnel down to the drain hole
    lead_in=0.6, drain_lead_in=0.3,     # 45-degree chamfers at the seat's mouth and the drain's bottom edge
    apron_k=0.847, apron_w=1.6, apron_h=5.0,   # a band under the top through the leg tops (the top's oval x 0.847)
    leg_at=(20.5, 10.0), leg_top=5.6, leg_foot=4.4, splay=1.07,   # leg top centres; diameters; feet 7% further out
)


def oval(a: float, b: float, inset: float = 0.0) -> CS:
    e = CS.circle(1.0, SEG).scale([a, b])
    return e.offset(-inset, ROUND, circular_segments=SEG) if inset else e


def _ring_points(cs: CS, z: float) -> list:
    return [(x, y, z) for poly in cs.to_polygons() for x, y in poly]


def table_top(p: dict = P) -> M:
    """The top in use position: underside at z = 0, face at z = top. Built as the hull of its edge profile."""
    a, b, t, c, r = p["length"] / 2, p["width"] / 2, p["top"], p["face_chamfer"], p["under_round"]
    pts = []
    for k in range(10):                                   # quarter round on the underside edge
        ang = math.pi / 2 * k / 9
        pts += _ring_points(oval(a, b, r * (1 - math.sin(ang))), r * (1 - math.cos(ang)))
    pts += _ring_points(oval(a, b), t - c)
    pts += _ring_points(oval(a, b, c), t)
    top = M.hull_points(pts)
    for d, x, drain in p["parts"]:
        top -= seat_cut(d, drain, p).translate([x, 0, 0])
    return top


def seat_cut(d: float, drain: float, p: dict = P) -> M:
    """What is cut from the top for one part (underside at z = 0, face at z = top): the seat, the 45-degree funnel
    the part rests on, the drain hole, and a lead-in at the seat's mouth and the drain's bottom edge."""
    t, li = p["top"], p["lead_in"]
    rs, rd = d / 2 + p["fit"], drain / 2
    funnel = rs - rd                                       # 45 degrees: as tall as it is wide
    z_seat = t - p["seat_depth"]
    assert z_seat - funnel >= p["drain_lead_in"] + 0.15, "top too thin for the seat and funnel"
    seat = M.cylinder(p["seat_depth"] + 1, rs, rs, SEG).translate([0, 0, z_seat])
    cone = M.cylinder(funnel + 0.01, rd, rs, SEG).translate([0, 0, z_seat - funnel])
    hole = M.cylinder(t + 2, rd, rd, SEG).translate([0, 0, -1])
    mouth = M.cylinder(li + 0.01, rs, rs + li + 0.01, SEG).translate([0, 0, t - li])
    lu = p["drain_lead_in"]
    under = M.cylinder(lu + 0.01, rd + lu + 0.01, rd, SEG).translate([0, 0, -0.01])
    return seat + cone + hole + mouth + under


def stand(p: dict = P) -> M:
    """The whole stand in use position: feet at z = 0, the table's face at z = height."""
    a, b, t, H = p["length"] / 2, p["width"] / 2, p["top"], p["height"]
    z0 = H - t
    k, w = p["apron_k"], p["apron_w"]
    band = oval(a * k, b * k).offset(w / 2, ROUND, circular_segments=SEG) - \
        oval(a * k, b * k).offset(-w / 2, ROUND, circular_segments=SEG)
    apron = M.extrude(band, p["apron_h"] + 0.3).translate([0, 0, z0 - p["apron_h"]])
    legs = []
    lx, ly = p["leg_at"]
    for sx in (-1, 1):
        for sy in (-1, 1):
            top_c = np.array([sx * lx, sy * ly])
            foot_c = top_c * p["splay"]
            rt, rf = p["leg_top"] / 2, p["leg_foot"] / 2
            pts = [(foot_c[0] + (rf - 0.4) * math.cos(q), foot_c[1] + (rf - 0.4) * math.sin(q), 0.0)
                   for q in np.linspace(0, 2 * math.pi, 64, endpoint=False)]
            pts += [(foot_c[0] + rf * math.cos(q), foot_c[1] + rf * math.sin(q), 0.4)
                    for q in np.linspace(0, 2 * math.pi, 64, endpoint=False)]
            pts += [(top_c[0] + rt * math.cos(q), top_c[1] + rt * math.sin(q), z0 + 0.3)
                    for q in np.linspace(0, 2 * math.pi, 64, endpoint=False)]
            legs.append(M.hull_points(pts))
    body = table_top(p).translate([0, 0, z0]) + apron + M.batch_boolean(legs, m3d.OpType.Add)
    for d, x, drain in p["parts"]:                         # nothing under the drains (the water drips straight down)
        body -= M.cylinder(z0 + 1, drain / 2 + 0.5, drain / 2 + 0.5, SEG).translate([x, 0, -1])
    return body


def upside_down(s: M) -> M:
    """As it prints: the table's face on the plate."""
    r = s.rotate([180, 0, 0])
    bb = r.bounding_box()
    return r.translate([-(bb[0] + bb[3]) / 2, -(bb[1] + bb[4]) / 2, -bb[2]])


def checks(s: M, p: dict = P) -> dict:
    bb = s.bounding_box()
    out = dict(size=(round(bb[3] - bb[0], 2), round(bb[4] - bb[1], 2), round(bb[5] - bb[2], 2)),
               volume_cm3=round(s.volume() / 1000, 2), pieces=len(s.decompose()), genus=s.genus())
    H = p["height"]
    out["seats"] = _holes(s.slice(H - p["seat_depth"] / 2))           # measured on slices of the finished stand
    out["drains"] = _holes(s.slice(H - p["top"] + p["drain_lead_in"] + 0.1))
    out["spacing"] = round(abs(out["seats"][-1][0] - out["seats"][0][0]), 2)
    # each part's wide end rests where the funnel is as wide as the part: how deep that is below the table's face
    out["rests"] = [(d, round(p["seat_depth"] + p["fit"], 2)) for d, _, _ in p["parts"]]
    for (x, ds), (_, dd), (d, _, drain) in zip(out["seats"], out["drains"], sorted(p["parts"], key=lambda q: q[1])):
        assert abs(ds - (d + 2 * p["fit"])) < 0.01 and abs(dd - drain) < 0.01, (ds, dd, d, drain)
    return out


def _holes(cs: CS) -> list:
    """(centre x, diameter of the same area) of every hole in a slice, left to right."""
    out = []
    for poly in cs.to_polygons():
        q = np.asarray(poly)
        area = 0.5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
        if area < 0:                                       # a hole (clockwise)
            out.append((round(float(q[:, 0].mean()), 2), round(2 * math.sqrt(-area / math.pi), 3)))
    return sorted(out)


def write_notes(out: Path, ck: dict, grams: float, minutes: float | None, template: Path | None) -> None:
    fil = BP.filament_names(template) if template else []
    t = f"about {round(minutes / 5) * 5:.0f} min" if minutes else "about half an hour (my guess)"
    lines = [
        "# Trimmer tip drying stand",
        "",
        "One plate, one filament, no supports. It prints **upside down**: the table's face is on the plate and the "
        "legs point up. Turn it over when it is done.",
        "",
        "## What to print",
        "",
        "1. Bambu Studio: **File > Open Project**, pick `trimmer-stand.3mf` (it opens with your printer and filaments"
        + (")." if template else "; if it asks, choose **Load geometry only**)."),
        "2. Filament: **1** (any PLA; white PLA Basic is fine)" + (f" ({fil[0]})." if fil else "."),
        "3. Layer height **0.2 mm** (set on the object), plate **Textured PEI**, supports **off**.",
        f"4. **Slice plate**, then **Print plate**. About {grams:.0f} g, {t} (PrusaSlicer here with Bambu-like speeds; "
        "Bambu Studio's time is the real one).",
        "",
        "## Sizes",
        "",
        f"- Stand {ck['size'][0]:.0f} x {ck['size'][1]:.0f} mm, {ck['size'][2]:.0f} mm tall.",
        f"- Two seats {ck['spacing']:.0f} mm apart centre to centre, one per part:",
        *[f"  - the {d:g} mm part: a {ds:.1f} mm seat ({P['fit']:g} mm of room all round), {P['seat_depth']:g} mm deep, "
          f"then a sloped funnel it rests on (its wide end sits about {r:g} mm below the table's face), "
          f"then a {dd:.0f} mm drain hole straight through."
          for (d, r), (_, ds), (_, dd) in zip(sorted(ck["rests"], reverse=True), ck["seats"], ck["drains"])],
        "- Put each part in wide end down: water runs out of it, down the funnel and through the drain onto the counter "
        "(a paper towel under the stand catches it).",
        f"- The {P['fit']:g} mm of room is what your Taipei 101 stand's light pocket has (it fit well); a printed hole "
        "this small can come out a little tighter, so if a part sticks, tell me.",
        "",
    ]
    (out / "PRINT_NOTES.md").write_text("\n".join(lines))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--template", type=Path, help="a project Allen saved in Bambu Studio (his X2D settings and filaments)")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "trimmer-stand")
    ap.add_argument("--minutes", type=float, default=30.0, help="print time from a slicer, for the notes (PrusaSlicer: 30 min)")
    ap.add_argument("--grams", type=float, default=9.5, help="filament from a slicer (PrusaSlicer: 7.7 cm3, 9.5 g)")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    s = stand()
    ck = checks(s)
    print("checks:", ck)
    assert ck["pieces"] == 1 and ck["genus"] == 2, ck
    printed = upside_down(s)
    sys.path.insert(0, str(ROOT / "tools"))
    import taipei101_gift_box as G                                 # noqa: E402
    thin = G.thin_starts(printed, 0.2, 0.2)
    print("spots over layers thinner than a line:", thin)
    assert not thin
    bb = printed.bounding_box()
    print("first layer area mm2:", round(printed.slice(0.1).area(), 1))

    import turkey_scepter as TS                                    # noqa: E402
    TS.to_glb({"stand": (s.rotate([-90, 0, 0]), "white")}, args.out / "mockup.glb")
    import trimesh                                                 # noqa: E402
    m = printed.to_mesh()
    trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts)).export(args.out / "trimmer-stand.stl")

    placed = printed.translate([BP.BED / 2, BP.BED / 2, 0])
    BP.write_project([dict(name="trimmer-stand", plate=1, settings={"layer_height": "0.2"},
                           parts=[("trimmer-stand", placed, 1)])], ["trimmer stand"],
                     args.out / "trimmer-stand.3mf", args.template)
    write_notes(args.out, ck, args.grams, args.minutes, args.template)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
