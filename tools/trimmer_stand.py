"""A little drying stand for the nose hair trimmer's tips (Allen, 2026-12-06): "a small stand, shape like an oval
table with four legs. On the table there needs to be two holes, one 15.2mm in diameter and another 7.3mm in
diameter. The long part of the oval should be about 6cm. The two holes should be about 3cm a part. The table should
be about 3.2cm tall ... to [dry] the parts of the tips of my nose hair trimmer where I need to wash them after use".

Then his caliper photos: 15.2 and 7.3 mm are the parts themselves (the metal cutter head across its wide base, and a
small white plastic piece). Then: "I need the hole holds it as it dries, and it should minimize the contact area so it
dries well". So each part stands in an opening well clear of it (2 mm all round), held by three thin ribs: each rib's
tip is 0.4 mm from the part (the Taipei stand's tested light-pocket room), 3 mm tall, then slopes inward at 45 degrees,
and the part's wide end rests on the three slopes. It touches the stand only at those three small spots; everywhere
else there is air, and under it the opening is open, so the water drips straight down onto the counter. (A close
ring all round, the version before, would have held water in its 0.4 mm gap.)

An oval top 60 x 40 mm (the short side is my choice), the two openings on the long middle line 30 mm apart centre to
centre; a slim apron under the top's edge joins the four legs (moved toward the long sides, clear of the openings),
which taper and lean out a little, like a table's. 32 mm tall. It prints upside down (the table's face on the plate),
one filament, no supports: the ribs' slopes are the only overhangs, at 45 degrees.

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
    height=32.0, top=5.0,               # whole stand; thickness of the top (the ribs are as tall)
    face_chamfer=0.6, under_round=1.2,  # 45-degree edge on the face (it sits on the plate), rounded edge underneath
    parts=[(15.2, -15.0, 0.0), (7.3, 15.0, 180.0)],   # (part diameter, centre x, angle of the rib toward the middle)
    fit=0.4,                            # rib tips this far from the part (Taipei light pocket's room: tested)
    gap=2.0,                            # the opening is this much wider than the rib tips all round (air, no wicking)
    ribs=3, rib_w=1.2,                  # thin ribs per opening (3 Arachne lines or fewer)
    guide=3.0,                          # rib tips straight down from the face, then a 45-degree slope the part rests on
    rib_in=1.0,                         # the slopes reach this far inside the part's rim
    lead_in=0.8, mouth=0.6, under=0.3,  # 45-degree chamfers: rib tops, opening's top edge, opening's bottom edge
    apron_k=0.847, apron_w=1.6, apron_h=5.0,   # a band under the top through the leg tops (the top's oval x 0.847)
    leg_angle=52.0,                     # legs stand on the apron's oval at +-52 and +-128 degrees (clear of the openings)
    leg_top=5.6, leg_foot=4.4, splay=1.07,   # leg diameters; feet 7% further out
)


def oval(a: float, b: float, inset: float = 0.0) -> CS:
    e = CS.circle(1.0, SEG).scale([a, b])
    return e.offset(-inset, ROUND, circular_segments=SEG) if inset else e


def _ring_points(cs: CS, z: float) -> list:
    return [(x, y, z) for poly in cs.to_polygons() for x, y in poly]


def radii(d: float, p: dict = P) -> dict:
    tip = d / 2 + p["fit"]
    return dict(tip=tip, open=tip + p["gap"], stop=d / 2 - p["rib_in"], rest=p["guide"] + p["fit"])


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
    for d, x, ang in p["parts"]:
        top = top - opening(d, p).translate([x, 0, 0]) + ribs(d, ang, p).translate([x, 0, 0])
    return top


def opening(d: float, p: dict = P) -> M:
    """The round opening for one part, through the top, with a small 45-degree edge at the face and underneath."""
    t, ro, m, u = p["top"], radii(d, p)["open"], p["mouth"], p["under"]
    return (M.cylinder(t + 2, ro, ro, SEG).translate([0, 0, -1])
            + M.cylinder(m + 0.01, ro, ro + m + 0.01, SEG).translate([0, 0, t - m])
            + M.cylinder(u + 0.01, ro + u + 0.01, ro, SEG).translate([0, 0, -0.01]))


def ribs(d: float, first_angle: float, p: dict = P) -> M:
    """The thin ribs that hold one part: from the opening's wall inward to 0.4 mm from the part, straight down from a
    lead-in at the face, then a 45-degree slope inward that the part's rim rests on (one small spot per rib)."""
    t, li, w = p["top"], p["lead_in"], p["rib_w"]
    r = radii(d, p)
    z1 = t - p["guide"]                                    # the slope starts here (underside at z = 0)
    z2 = z1 - (r["tip"] - r["stop"])                       # and ends here, 45 degrees
    assert z2 >= 0.3, "top too thin for the ribs"
    outer = r["open"] + 0.6                                # into the wall
    prof = CS([[(outer, 0.0), (r["stop"], 0.0), (r["stop"], z2), (r["tip"], z1), (r["tip"], t - li),
                (r["tip"] + li, t), (outer, t)][::-1]])     # counter-clockwise
    rib = M.extrude(prof, w).translate([0, 0, -w / 2]).rotate([90, 0, 0])   # (radial, z, across) -> x, z, y
    out = [rib.rotate([0, 0, first_angle + 360.0 * i / p["ribs"]]) for i in range(p["ribs"])]
    return M.batch_boolean(out, m3d.OpType.Add)


def leg_spots(p: dict = P) -> list:
    a, b, k, q = p["length"] / 2, p["width"] / 2, p["apron_k"], math.radians(p["leg_angle"])
    return [np.array([sx * a * k * math.cos(q), sy * b * k * math.sin(q)]) for sx in (-1, 1) for sy in (-1, 1)]


def stand(p: dict = P) -> M:
    """The whole stand in use position: feet at z = 0, the table's face at z = height."""
    a, b, t, H = p["length"] / 2, p["width"] / 2, p["top"], p["height"]
    z0 = H - t
    k, w = p["apron_k"], p["apron_w"]
    band = oval(a * k, b * k).offset(w / 2, ROUND, circular_segments=SEG) - \
        oval(a * k, b * k).offset(-w / 2, ROUND, circular_segments=SEG)
    apron = M.extrude(band, p["apron_h"] + 0.3).translate([0, 0, z0 - p["apron_h"]])
    legs = []
    rt, rf = p["leg_top"] / 2, p["leg_foot"] / 2
    for top_c in leg_spots(p):
        for d, x, _ in p["parts"]:                         # a leg never reaches into an opening
            assert np.hypot(top_c[0] - x, top_c[1]) - rt > radii(d, p)["open"] + 0.3, (top_c, d)
        foot_c = top_c * p["splay"]
        ring = np.linspace(0, 2 * math.pi, 64, endpoint=False)
        pts = [(foot_c[0] + (rf - 0.4) * math.cos(q), foot_c[1] + (rf - 0.4) * math.sin(q), 0.0) for q in ring]
        pts += [(foot_c[0] + rf * math.cos(q), foot_c[1] + rf * math.sin(q), 0.4) for q in ring]
        pts += [(top_c[0] + rt * math.cos(q), top_c[1] + rt * math.sin(q), z0 + 0.3) for q in ring]
        legs.append(M.hull_points(pts))
    body = table_top(p).translate([0, 0, z0]) + apron + M.batch_boolean(legs, m3d.OpType.Add)
    for d, x, _ in p["parts"]:                             # nothing under the openings (the water drips straight down)
        ro = radii(d, p)["open"]
        body -= M.cylinder(z0 + 1, ro, ro, SEG).translate([x, 0, -1])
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
    H, seats = p["height"], []
    for d, x, _ in p["parts"]:                             # measured on slices of the finished stand
        r = radii(d, p)
        near = lambda z: round(_nearest(s.slice(z), (x, 0.0)), 3)
        got = dict(part=d, x=x, tips=near(H - 1.5), rest=near(H - r["rest"]), below=near(H - p["top"] + 0.45),
                   opening=round(2 * r["open"], 2), rest_depth=r["rest"])
        assert abs(got["tips"] - r["tip"]) < 0.01 and abs(got["rest"] - d / 2) < 0.01 and \
            abs(got["below"] - r["stop"]) < 0.01, got
        seats.append(got)
    out["seats"] = seats
    out["spacing"] = round(abs(seats[1]["x"] - seats[0]["x"]), 2)
    return out


def _nearest(cs: CS, c) -> float:
    """Distance from c to the nearest edge of a slice."""
    best = 1e9
    for poly in cs.to_polygons():
        q = np.asarray(poly)
        a, b = q, np.roll(q, -1, axis=0)
        ab = b - a
        tt = np.clip(np.einsum("ij,ij->i", np.asarray(c) - a, ab) / np.maximum(np.einsum("ij,ij->i", ab, ab), 1e-12), 0, 1)
        best = min(best, float(np.min(np.hypot(*(a + ab * tt[:, None] - np.asarray(c)).T))))
    return best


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
        f"- Two openings {ck['spacing']:.0f} mm apart centre to centre, one per part, each with {P['ribs']} thin ribs "
        f"({P['rib_w']:g} mm) that hold the part:",
        *[f"  - the {q['part']:g} mm part: a {q['opening']:.1f} mm opening ({P['gap'] + P['fit']:g} mm of air between the part and the wall), "
          f"rib tips {P['fit']:g} mm from it; its wide end rests on the ribs' slopes about {q['rest_depth']:g} mm below "
          "the table's face." for q in ck["seats"]],
        "- The part touches the stand at three small spots only. Everywhere else there is air, and under it the "
        "opening is open, so the water drips straight down onto the counter (a paper towel under the stand catches it).",
        "- Put each part in wide end down.",
        f"- The {P['fit']:g} mm of room at the rib tips is what your Taipei 101 stand's light pocket has (it fit well). "
        "If a part sticks, shave the rib tips with a hobby knife, or tell me.",
        "",
    ]
    (out / "PRINT_NOTES.md").write_text("\n".join(lines))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--template", type=Path, help="a project Allen saved in Bambu Studio (his X2D settings and filaments)")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "trimmer-stand")
    ap.add_argument("--minutes", type=float, default=31.0, help="print time from a slicer, for the notes (PrusaSlicer: 31 min)")
    ap.add_argument("--grams", type=float, default=9.0, help="filament from a slicer (PrusaSlicer: 7.3 cm3, 9 g)")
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
