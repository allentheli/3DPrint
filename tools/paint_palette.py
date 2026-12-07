"""A paint palette with a twist-lock lid (Allen, 2026-12-07, from a product picture: 90 mm round, 24 mm tall, eight
18 mm wells round a 28 mm mixing well, a plain lid, a quarter-turn lock). His answers: twist lock, no O-ring (a tight
plastic fit), the wells part of the base, a plain lid. He also sent TuTu's "Standard Palette - 8 Wells" from MakerWorld
(Standard Digital File License: not copied, never in git) as inspiration: its lid screws down until its flat underside
presses on the flat top of the wells, which seals each well on its own. Ours does the same with a quarter turn.

Two pieces, one filament, no supports:

- the base, printed standing: 90 mm across, its grip band knurled (diamonds, like the picture), a shoulder at 15 mm and
  a neck above it whose top holds the wells: eight 18 mm wells 11 mm deep on a 55 mm circle round a 28 mm mixing well
  8 mm deep, all with rounded bottoms (easy to clean), each ringed by a rim 1 mm wide standing 0.5 mm proud (its top at
  20 mm). Round the neck three hooks, each 85 degrees long, their undersides sloping down gently toward the closed end,
  with a stop block there;
- the lid, printed upside down (its smooth top on the plate): 4 mm top, a knurled skirt that covers the neck, and three
  tabs inside the skirt. Drop the lid on with the tabs in the gaps between the hooks and turn it clockwise about a
  quarter turn: the tabs slide under the hooks, whose undersides pull the lid down until its flat underside presses on
  the wells' rims. Like a screw it stops wherever it gets tight (the slope is gentle enough to hold by itself), so the
  printer's tolerances do not decide how tight it is; the stop block only ends the turn.

Allen, 2026-12-07: "doesnt seem it will be very tight". Two weak spots of the first version: it was meant to tighten 27
degrees before the stop, so a print about 0.4 mm looser than drawn would reach the stop barely touching; and the lid
pressed flat on the whole deck (about 2,340 mm2), so the squeeze was spread thin and any warp left gaps. Now the slope
pulls 1.6 mm over the turn (press 1.0): it tightens about 50 degrees before the stop and still gets tight with a print
1.0 mm looser (0.6 mm tighter still goes on); and the lid presses only on the rims' flat tops (about 470 mm2), about 5 times
the pressure for the same squeeze, on each well's own seal. The skirt's bottom now stays 0.8 mm over the shoulder
(it was 0.3: a print slightly off in height could have bottomed the skirt out first, tight but not sealing).

The tabs and hooks meet on 45-degree faces (each prints on the one below it with no supports) and are 0.3 mm apart
radially. Untested: how tight it closes and whether it keeps wet paint from drying (no O-ring, by choice).

    python -I tools/paint_palette.py [--template <his X2D .3mf>] [--out output/paint-palette]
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
SEG = 360

P = dict(
    d=90.0, height=24.0,                 # the closed palette (Allen's picture)
    shoulder=15.0, deck=20.0,            # the base's shoulder and the seal: the wells' rims and the lid's underside
    wells=8, well_d=18.0, well_ring=27.5, well_depth=11.0, well_round=4.0,   # eight paint wells round the middle
    centre_d=28.0, centre_depth=8.0, centre_round=6.0,                         # the mixing well
    well_edge=0.2,                       # 45-degree edge round each well's mouth (on the rim's inner top edge)
    rim_w=1.0, rim_h=0.5,                # a rim round every well, its flat top the seal (outside flank at 45 degrees);
    #                                      `deck` is the rims' top (the lid's underside), the neck's top is rim_h lower
    skirt=2.2, clear=0.3, engage=1.5,    # radial: the lid's skirt wall, the play between tabs and hooks, their depth
    lift=0.8,                            # the skirt's bottom stays this far over the shoulder, so the rims, not the
    #                                      skirt, take the squeeze even if heights print a little off (it was 0.3)
    lugs=3, lug_w=25.0, hook_w=85.0, stop_w=4.0,   # degrees: three tabs and hooks, 120 degrees apart
    lug_t=1.0,                           # a tab's height at its inner edge (its top rises outward at 45 degrees)
    entry_gap=0.6,                       # at the start of the turn a tab clears its hook by this much (a print up to
    #                                      0.6 mm tighter than drawn still goes on)...
    press=1.0,                           # ...and at the stop it would be this far into it: it tightens about 50 degrees
    #                                      before the stop (a 0.2 mm error moves that by about 10 degrees), and a print
    #                                      up to 1.0 mm looser still gets tight (it was 0.4 mm, 27 degrees)
    knurl_n=80, knurl_depth=0.6,         # diamond knurl: grooves each way, 0.6 mm deep, at 45 degrees
    bottom_edge=0.6, top_edge=0.8, shoulder_edge=0.5, neck_edge=0.3, skirt_edge=0.4,
)


def derived(p: dict = P) -> dict:
    R = p["d"] / 2
    rs = R - p["skirt"]                              # the skirt's inside
    rn = rs - p["engage"] - p["clear"]               # the neck
    zb = p["shoulder"] + p["lift"]                   # the skirt's bottom (and the tabs')
    zl = zb + p["lug_t"]                             # a tab's top at its inner edge, at its leading end
    slope = (p["entry_gap"] + p["press"]) / (p["hook_w"] - p["stop_w"])   # mm per degree, hooks and tabs alike
    zu_stop = zl - p["clear"] - p["press"]           # a hook's underside at the neck where the closed tab's lead is
    return dict(R=R, rs=rs, rn=rn, zb=zb, zl=zl, slope=slope, zu_stop=zu_stop,
                neck_top=p["deck"] - p["rim_h"], hook_top=p["deck"] - p["rim_h"] - p["neck_edge"], lid_top=p["height"],
                tighten_at=(p["hook_w"] - p["stop_w"]) * p["press"] / (p["entry_gap"] + p["press"]))


def revolve(points: list[tuple[float, float]]) -> M:
    """Revolve an (r, z) outline round the z axis."""
    cs = CS([points], m3d.FillRule.Positive)
    if cs.area() < 1e-6:
        cs = CS([points[::-1]], m3d.FillRule.Positive)
    return M.revolve(cs, SEG)


def loft(section, t0: float, t1: float, per_deg: float = 2.0) -> M:
    """Sweep a convex (r, z) quadrilateral that changes with the angle (`section(t)`, degrees) round the z axis from t0
    to t1 degrees."""
    n = max(2, int(abs(t1 - t0) * per_deg) + 1)
    ts = np.linspace(t0, t1, n)
    rings = []
    for t in ts:
        a = math.radians(t)
        rings.append([(r * math.cos(a), r * math.sin(a), z) for r, z in section(t)])
    k = len(rings[0])
    verts = np.array([q for ring in rings for q in ring], dtype=np.float32)
    tris = []
    for i in range(n - 1):
        for j in range(k):
            a, b = i * k + j, i * k + (j + 1) % k
            c, d = (i + 1) * k + (j + 1) % k, (i + 1) * k + j
            tris += [(a, b, c), (a, c, d)]
    e = (n - 1) * k
    for j in range(1, k - 1):
        tris += [(0, j + 1, j), (e, e + j, e + j + 1)]
    tris = np.array(tris, dtype=np.uint32)
    m = M(m3d.Mesh(vert_properties=verts, tri_verts=tris))
    if m.status() != m3d.Error.NoError or m.volume() < 0:
        m = M(m3d.Mesh(vert_properties=verts, tri_verts=tris[:, ::-1].copy()))
    assert m.status() == m3d.Error.NoError and m.volume() > 0, m.status()
    return m


def knurl(R: float, z1: float, z2: float, p: dict = P) -> M:
    """Diamond knurl grooves for a cylinder of radius R between z1 and z2: V grooves (90 degrees) on 45-degree helices
    both ways, running out at 45 degrees at both ends (no ledge over air)."""
    dep, n = p["knurl_depth"], p["knurl_n"]
    h = z2 - z1 + 2.0
    tri = []
    for k in range(n):
        a = 2 * math.pi * k / n
        u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        apex, w = (R - dep) * u, dep + 0.5
        tri.append([tuple(apex), tuple((R + 0.5) * u + w * v), tuple((R + 0.5) * u - w * v)][::-1])
    cs = CS(tri, m3d.FillRule.Positive)
    if cs.area() < 1e-6:
        cs = CS([t[::-1] for t in tri], m3d.FillRule.Positive)
    twist = math.degrees(h / R)
    grooves = M.batch_boolean([M.extrude(cs, h, 64, s * twist).translate([0, 0, z1 - 1.0]) for s in (1, -1)],
                              m3d.OpType.Add)
    ring = revolve([(R + 1, z1), (R + 1, z2), (R, z2), (R - dep - 0.1, z2 - dep - 0.1), (R - dep - 0.1, z1 + dep + 0.1),
                    (R, z1)])
    return grooves ^ ring


def well(d: float, depth: float, rnd: float, top: float, edge: float) -> M:
    """A round well, its bottom edge rounded, its mouth's edge cut at 45 degrees (a solid to subtract)."""
    a, z0 = d / 2, top - depth
    pts = [(0.0, z0)]
    for i in range(13):                                         # the rounded bottom edge
        t = math.pi / 2 * i / 12
        pts.append((a - rnd + rnd * math.sin(t), z0 + rnd - rnd * math.cos(t)))
    pts += [(a, top - edge), (a + edge, top), (a + edge, top + 1.0), (0.0, top + 1.0)]
    return revolve(pts)


def well_spots(p: dict = P) -> list[tuple[float, float, float]]:
    """(x, y, diameter) of the mixing well and the eight paint wells."""
    out = [(0.0, 0.0, p["centre_d"])]
    for k in range(p["wells"]):
        a = 2 * math.pi * (k + 0.5) / p["wells"]
        out.append((p["well_ring"] * math.cos(a), p["well_ring"] * math.sin(a), p["well_d"]))
    return out


def wells(p: dict = P) -> M:
    top = p["deck"]
    out = []
    for x, y, d in well_spots(p):
        dep, rnd = (p["centre_depth"], p["centre_round"]) if d == p["centre_d"] else (p["well_depth"], p["well_round"])
        out.append(well(d, dep, rnd, top, p["well_edge"]).translate([x, y, 0]))
    return M.batch_boolean(out, m3d.OpType.Add)


def rims(p: dict = P) -> M:
    """A rim round every well (solid discs; the wells are cut out of them afterwards): flat top rim_w wide at the
    deck, its outside flank down at 45 degrees to the neck's top."""
    top, h, w = p["deck"], p["rim_h"], p["rim_w"]
    out = []
    for x, y, d in well_spots(p):
        a = d / 2 + w
        out.append(revolve([(0.0, top - h - 0.2), (a + h + 0.2, top - h - 0.2), (a + h, top - h), (a, top), (0.0, top)])
                   .translate([x, y, 0]))
    return M.batch_boolean(out, m3d.OpType.Add)


def hooks(p: dict = P, q: dict | None = None) -> M:
    """The three hooks round the neck (base), each with its stop block at the closed end (low angles)."""
    q = q or derived(p)
    rn, e, top = q["rn"], p["engage"], q["hook_top"]
    zu = lambda t: q["zu_stop"] + q["slope"] * (t - p["stop_w"])
    out = []
    for k in range(p["lugs"]):
        t0 = 360.0 * k / p["lugs"]
        sec = lambda t, t0=t0: [(rn - 0.5, zu(t - t0) - 0.5), (rn + e, zu(t - t0) + e), (rn + e, top), (rn - 0.5, top)]
        out.append(loft(sec, t0, t0 + p["hook_w"]))
        z0, z1 = p["shoulder"] - 0.1, zu(0) + e + 0.2
        out.append(loft(lambda t: [(rn - 0.5, z0), (rn + e, z0), (rn + e, z1), (rn - 0.5, z1)], t0, t0 + p["stop_w"]))
    return M.batch_boolean(out, m3d.OpType.Add)


def tabs(p: dict = P, q: dict | None = None) -> M:
    """The lid's three tabs, placed as when it is closed against the stops (leading ends at stop_w degrees); their
    tops rise toward the trailing end with the hooks' slope, so a tab bears on its hook along its whole length."""
    q = q or derived(p)
    rs, e, zb = q["rs"], p["engage"], q["zb"]
    out = []
    for k in range(p["lugs"]):
        t0 = 360.0 * k / p["lugs"] + p["stop_w"]
        zl = lambda t, t0=t0: q["zl"] + q["slope"] * (t - t0)
        sec = lambda t, zl=zl: [(rs - e, zb), (rs + 0.5, zb), (rs + 0.5, zl(t) + e + 0.5), (rs - e, zl(t))]
        out.append(loft(sec, t0, t0 + p["lug_w"]))
    return M.batch_boolean(out, m3d.OpType.Add)


def base(p: dict = P) -> M:
    q = derived(p)
    R, rn, sh, dk = q["R"], q["rn"], p["shoulder"], p["deck"]
    be, se, ne = p["bottom_edge"], p["shoulder_edge"], p["neck_edge"]
    nt = q["neck_top"]
    body = revolve([(0.0, 0.0), (R - be, 0.0), (R, be), (R, sh - se), (R - se, sh), (rn, sh), (rn, nt - ne),
                    (rn - ne, nt), (0.0, nt)])
    body = body + rims(p) + hooks(p, q)
    body = body - knurl(R, be + 0.6, sh - se - 0.4, p)
    return body - wells(p)


def lid(p: dict = P) -> M:
    """The lid as it sits closed on the base (its underside on the deck)."""
    q = derived(p)
    R, rs, zb, dk, top = q["R"], q["rs"], q["zb"], p["deck"], q["lid_top"]
    te, ke = p["top_edge"], p["skirt_edge"]
    body = revolve([(0.0, dk), (rs, dk), (rs, zb), (R - ke, zb), (R, zb + ke), (R, top - te), (R - te, top), (0.0, top)])
    body = body + tabs(p, q)
    return body - knurl(R, zb + ke + 0.3, top - te - 0.4, p)


def paint(p: dict = P) -> M:
    """Paint in the eight wells, for the mock-up only."""
    level = p["deck"] - 4.0
    cut = M.cube([200, 200, level], True).translate([0, 0, level / 2])
    out = []
    for k in range(p["wells"]):
        a = 2 * math.pi * (k + 0.5) / p["wells"]
        w = well(p["well_d"] - 0.02, p["well_depth"] - 0.01, p["well_round"], p["deck"], 0.0)
        out.append((w ^ cut).translate([p["well_ring"] * math.cos(a), p["well_ring"] * math.sin(a), 0]))
    return out


def turn_check(b: M, l: M, p: dict = P) -> dict:
    """Simulate closing: the lid dropped straight down into the gaps, then turned clockwise to the stop. Returns the
    overlap (mm3) at each step: none while dropping, none until the tabs tighten, a little after (the press)."""
    q = derived(p)
    # the open position: the tabs centred in the gaps (hook ends at hook_w, the next stop at 360/lugs)
    gap0, gap1 = p["hook_w"], 360.0 / p["lugs"]
    entry = (gap0 + gap1) / 2 - p["lug_w"] / 2 - p["stop_w"]       # how far the lid is turned from closed
    drop = {h: (l.rotate([0, 0, entry]).translate([0, 0, h]) ^ b).volume() for h in (12.0, 8.0, 5.0, 3.0, 1.0, 0.0)}
    turn = {}
    for a in np.arange(entry, -0.01, -2.0):
        turn[round(float(a), 1)] = (l.rotate([0, 0, float(a)]) ^ b).volume()
    return dict(entry=entry, drop=drop, turn=turn, tighten_at=q["tighten_at"])


def write_notes(out: Path, info: dict, template: Path | None) -> None:
    fil = BP.filament_names(template) if template else []
    f1 = fil[0].split(": ", 1)[1] if fil else "filament 1"
    open_how = ("**File > Open Project**, pick `paint-palette.3mf` (your X2D settings and filament list)." if template
                else "**File > Import > Import 3MF/STL/STEP/SVG/OBJ/AMF...**, pick `paint-palette.3mf`.")
    text = f"""# Paint palette: print notes

Open it: {open_how} One plate, two pieces, one filament (**filament 1**, {f1}), **no supports**.

- **Base** (standing, wells up) and **lid** (upside down, its plain top on the plate): {P['d']:.0f} mm across,
  {P['height']:.0f} mm tall closed. Eight 18 mm wells and a 28 mm mixing well.
- Set on the objects: layer height **0.16 mm** (the hooks and tabs slide on 45-degree faces; thinner layers make them
  smoother), **Wall loops 3** (the wells' walls; paint water should not soak into the infill), **Arachne**.
- About {info['grams']:.0f} g; about {info['time']} in a slice here (Bambu Studio's number is the real one).
- White or any light color shows paint colors truly. PLA is fine with watercolor and gouache; wash by hand in warm
  (not hot) water, not in the dishwasher.

## Closing it

1. Put the lid on so its three tabs (inside the skirt) drop into the three gaps between the hooks on the base's neck:
   turn it gently until it drops the last few mm.
2. Turn the lid **clockwise** about a quarter turn. It slides freely, then gets tight somewhere past the first third
   of the turn: the hooks pull it down onto the rims round the wells. Turn until it is firmly tight; it holds by
   itself. If it is hard to turn from the start, the print came out tight: it still closes, just earlier in the turn.
3. To open: counterclockwise, then lift.

The lid's flat underside presses on a thin raised rim round every well (1 mm wide, 0.5 mm tall), so each well is
closed on its own (no O-ring, as you chose) and the squeeze is on the rims only. It gets tight even if the print comes
out up to about 1 mm looser than drawn. Untested: how tight it closes, whether wet paint stays wet for days, and the
print time. If paint dries out or water creeps between wells, turn on **Ironing** for the lid (right-click it,
**Quality**, **Ironing type: Top surfaces**): its underside, the face that seals, comes out flatter (adds roughly 20
minutes). Don't sand the rims.
"""
    (out / "PRINT_NOTES.md").write_text(text)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--template", type=Path, help="a project Allen saved in Bambu Studio (his X2D settings and filaments)")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "paint-palette")
    ap.add_argument("--time", default="3 h 15 min: base 2 h 22 min, lid 54 min (about 2 h 50 min at 0.20 mm)",
                    help="print time from a slicer, for the notes (PrusaSlicer 2.7 here, Bambu-like speeds)")
    ap.add_argument("--grams", type=float, default=64.0, help="filament from a slicer (PrusaSlicer: 52.0 cm3)")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    b, l = base(), lid()
    for name, m in (("base", b), ("lid", l)):
        assert m.status() == m3d.Error.NoError, name
        parts = [x for x in m.decompose() if x.volume() > 0]
        print(f"{name}: {len(parts)} solid(s), {m.volume() / 1000:.1f} cm3, genus {m.genus()}")
        assert len(parts) == 1, name
    tc = turn_check(b, l)
    print(f"dropping the lid in (turned {tc['entry']:.0f} degrees from closed):",
          {h: round(v, 3) for h, v in tc["drop"].items()})
    print("turning clockwise (degrees from closed: overlap mm3):", {a: round(v, 2) for a, v in tc["turn"].items()})
    print(f"it should start to tighten about {tc['tighten_at']:.0f} degrees before the stop")
    assert all(v < 1e-6 for v in tc["drop"].values())

    import taipei101_gift_box as G                                 # noqa: E402
    pb = b                                                         # standing
    pl = l.rotate([180, 0, 0])
    pl = pl.translate([0, 0, -pl.bounding_box()[2]])
    for name, m in (("base", pb), ("lid", pl)):
        isl, over = G.support_check(m, step=0.16)
        thin = G.thin_starts(m, 0.2, 0.16)
        print(f"{name} as printed: islands {isl}, past 60 degrees {over:.1f} mm2, thin starts {thin}, "
              f"first layer {m.slice(0.1).area():.0f} mm2")
        assert not isl and not thin

    import turkey_scepter as TS                                    # noqa: E402
    TS.COLORS.update({"palette": ("#F4F1EA", False), "yellow": ("#F6C945", False), "orange": ("#F08A2C", False),
                      "pink": ("#EE6F86", False), "purple": ("#9B5CC4", False), "blue": ("#2F62C8", False),
                      "teal": ("#1FA59A", False), "green": ("#3E9B3E", False), "lime": ("#9CCB3B", False)})
    up = lambda m: m.rotate([-90, 0, 0])
    TS.to_glb({"base": (up(b), "palette"), "lid": (up(l), "palette")}, args.out / "mockup-closed.glb")
    cols = ["yellow", "orange", "pink", "purple", "blue", "teal", "green", "lime"]
    open_lid = l.rotate([180, 0, 0])
    open_lid = open_lid.translate([100, 0, -open_lid.bounding_box()[2]])
    scene = {"base": (up(b), "palette"), "lid": (up(open_lid), "palette")}
    for k, m in enumerate(paint()):
        scene[f"paint{k}"] = (up(m), cols[k])
    TS.to_glb(scene, args.out / "mockup-open.glb")

    import trimesh                                                 # noqa: E402
    for name, m in (("base", pb), ("lid", pl)):
        mm = m.to_mesh()
        trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts)).export(
            args.out / f"paint-palette-{name}.stl")
    settings = {"layer_height": "0.16", "wall_loops": "3", "wall_generator": "arachne"}
    c = BP.BED / 2
    BP.write_project([dict(name="palette-base", plate=1, settings=settings,
                           parts=[("base", pb.translate([c - 50, c, 0]), 1)]),
                      dict(name="palette-lid", plate=1, settings=settings,
                           parts=[("lid", pl.translate([c + 50, c, 0]), 1)])],
                     ["paint palette"], args.out / "paint-palette.3mf", args.template)
    write_notes(args.out, dict(grams=args.grams, time=args.time), args.template)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
