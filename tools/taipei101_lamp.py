"""Taipei 101 lamp (Allen, 2026-12-01: "Taipei 101 3d model lamp. Do a mock up").

The tower from its published design: 508 m to the tip (roof 449 m); a 25-floor base leaning inward about 5 degrees;
where the base meets the tower, a band with a coin disc (round, square hole) on each face; eight "pagoda" sections of
eight floors each, every one flaring outward 7 degrees; the stepped top floors; a 60 m spire. Every corner is the
"double stair-step" notch. Floor lines are shallow grooves (eight to a section).

As a lamp: a hollow shell (1.2 mm walls) to print in translucent filament, standing on a plinth that holds the LED
Lamp Kit 001 disc (about 59 x 8 mm) shining up into the tower. Inside, where each section starts narrower than the
one below, the ceiling slopes at 45 degrees so nothing prints over air; those shelves glow darker, like the real
tower's bands at every eighth floor.

    python -I tools/taipei101_lamp.py [--height 220] [--out output/taipei101-lamp]
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import manifold3d as m3d
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
M, CS = m3d.Manifold, m3d.CrossSection

# Heights (m above ground) and half-widths (m) of the main shapes; widths from photos and the published floor plates
# (about 4,300 m2 at the base down to 2,500 m2 in the sections).
FLOOR = 4.2
BASE = dict(z0=0.0, z1=109.0, w0=36.0, w1=27.5)            # leans inward ~5 degrees
BAND = dict(z0=109.0, z1=118.0, w=29.0)                    # where the coins are
SECTION = dict(h=8 * FLOOR, w0=25.0, flare=math.radians(7.0))
TOP = [(386.8, 391.0, 20.0, 18.0), (391.0, 421.0, 14.0, 13.5), (421.0, 438.0, 12.0, 11.5), (438.0, 449.0, 9.0, 7.0)]   # from the top of section 8
SPIRE = dict(z0=449.0, z1=508.0, r0=4.0, r1=0.8)
WALL = 1.2                                                 # mm


def plan(a: float, s: float | None = None) -> CS:
    """A square of half-width a with each corner notched in two steps (the 'double stair-step' corners)."""
    s = 0.075 * a if s is None else s
    pts = []
    for k in range(4):
        c, d = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)
        rot = lambda x, y: (c * x - d * y, d * x + c * y)
        for x, y in ((a, -a + 2 * s), (a, a - 2 * s), (a - s, a - 2 * s), (a - s, a - s), (a - 2 * s, a - s), (a - 2 * s, a)):
            pts.append(rot(x, y))
    return CS([pts], m3d.FillRule.NonZero)


def frustum(z0: float, z1: float, a0: float, a1: float) -> M:
    """Between plan(a0) at z0 and plan(a1) at z1 (scaled copies, so the corner notches scale too)."""
    base = plan(a0)
    return base.extrude(z1 - z0, scale_top=[a1 / a0, a1 / a0]).translate([0, 0, z0])


def build(height_mm: float = 220.0) -> tuple[dict[str, M], dict]:
    s = height_mm / SPIRE["z1"]                            # mm per metre
    w = WALL / s                                           # wall in metres
    pieces: list[tuple[float, float, float, float]] = []   # (z0, z1, half-width at z0, at z1)
    pieces.append((BASE["z0"], BASE["z1"], BASE["w0"], BASE["w1"]))
    pieces.append((BAND["z0"], BAND["z1"], BAND["w"], BAND["w"]))
    z = BAND["z1"]
    a_top = SECTION["w0"] + SECTION["h"] * math.tan(SECTION["flare"])
    for _ in range(8):
        pieces.append((z, z + SECTION["h"], SECTION["w0"], a_top))
        z += SECTION["h"]
    assert abs(z - TOP[0][0]) < 1e-6, (z, TOP[0][0])                      # the top floors start where section 8 ends
    pieces += TOP
    outer = M.batch_boolean([frustum(*p) for p in pieces], m3d.OpType.Add)

    # The hollow, worked from the top down: inside each piece by the wall, and never shrinking faster than 45 degrees
    # going up (so every ceiling inside slopes at 45 degrees or steeper). Open at the bottom for the light.
    hollow = []
    above = (TOP[-1][0], 0.0)                              # the hollow ends in a 45-degree point under the solid roof
    for z0, z1, a0, a1 in reversed(pieces[:-1]):           # the last top tier stays solid (the spire stands on it)
        i0, i1 = a0 - w, a1 - w
        if above is not None:
            za, aa = above
            # at height z the hollow may be at most aa + (za - z) wide (45-degree shelf up to the next one)
            lim0, lim1 = aa + (za - z0), aa + (za - z1)
            i0, i1 = min(i0, lim0), min(i1, lim1)
        if i0 > 1:
            z0e = z0 - (2.0 if z0 == 0 else 0.0)
            hollow.append(frustum(z0e, z1 + 0.02, i0, max(i1, 0.3)))     # a point at the top: a 45-degree roof
            above = (z0, i0)
    inner = M.batch_boolean(hollow, m3d.OpType.Add)
    tower = outer - inner

    # Floor lines: shallow grooves on the sections (eight to a section) and the base.
    grooves = []
    gd = 0.2 / s
    for z0, z1, a0, a1 in pieces[2:10]:
        for k in range(1, 8):
            zz = z0 + k * FLOOR
            a = a0 + (a1 - a0) * (zz - z0) / (z1 - z0)
            ring = plan(a + 1) - plan(a - gd)
            grooves.append(ring.extrude(0.3 / s).translate([0, 0, zz - 0.15 / s]))
    for k in range(2, 26):
        zz = k * FLOOR
        a = BASE["w0"] + (BASE["w1"] - BASE["w0"]) * zz / BASE["z1"]
        ring = plan(a + 1) - plan(a - gd)
        grooves.append(ring.extrude(0.3 / s).translate([0, 0, zz - 0.15 / s]))
    tower = tower - M.batch_boolean(grooves, m3d.OpType.Add)

    # Coins on the band, one on each face: a disc with a square hole.
    coins = []
    zc = (BAND["z0"] + BAND["z1"]) / 2
    for k in range(4):
        disc = M.cylinder(0.8 / s, 7.5, 7.5, 64).rotate([0, 90, 0]).translate([BAND["w"] - 0.2, 0, zc])
        disc = disc + M.cylinder(0.5 / s, 8.3, 8.3, 64).rotate([0, 90, 0]).translate([BAND["w"] - 0.2, 0, zc]) - M.cylinder(2 / s, 6.6, 6.6, 64).rotate([0, 90, 0]).translate([BAND["w"] + 0.5 / s, 0, zc])
        disc = disc + M.cylinder(0.8 / s, 6.6, 6.6, 64).rotate([0, 90, 0]).translate([BAND["w"] - 0.2, 0, zc])
        hole = M.cube([2 / s, 4.0, 4.0], center=True).translate([BAND["w"] + 0.6 / s, 0, zc])
        coins.append((disc - hole).rotate([0, 0, 90 * k]))
    coin = M.batch_boolean(coins, m3d.OpType.Add)

    # Spire with a few rings.
    spire = M.cylinder(SPIRE["z1"] - SPIRE["z0"], SPIRE["r0"], SPIRE["r1"], 32).translate([0, 0, SPIRE["z0"]])
    spire = spire + M.sphere(6.0, 48).translate([0, 0, SPIRE["z0"] + 4.0]) + M.cylinder(4.0, 7.0, 4.0, 48).translate([0, 0, SPIRE["z0"] - 0.5])
    for f in (0.15, 0.35, 0.55):
        zr = SPIRE["z0"] + f * (SPIRE["z1"] - SPIRE["z0"])
        rr = SPIRE["r0"] + (SPIRE["r1"] - SPIRE["r0"]) * f
        spire = spire + M.cylinder(1.2, rr + 1.2, rr + 1.2, 32).translate([0, 0, zr])
    top = M.batch_boolean([frustum(*TOP[-1]), spire], m3d.OpType.Add)

    tower = (tower + coin + spire).scale([s, s, s])
    # Plinth (ours): holds the LED disc facing up under the open bottom of the tower; cable notch at the back.
    pw, ph = 76.0, 20.0
    plinth = M.batch_hull([M.cube([pw, pw, ph - 2], center=True).translate([0, 0, (ph - 2) / 2]),
                           M.cube([pw - 4, pw - 4, ph], center=True).translate([0, 0, ph / 2])])
    plinth = plinth - M.cylinder(10.0, 30.0, 30.0, 96).translate([0, 0, ph - 10.0])        # the disc (60 x 9 mm)
    plinth = plinth - M.cube([12, pw, 7]).translate([-6, 0, -1])                             # cable notch
    light = plan(BASE["w0"] * s - WALL - 0.3).extrude(ph + 1).translate([0, 0, -0.5])
    plinth = plinth - light                                                                   # open into the tower
    from star_topper import text_outline
    cs = text_outline("TAIPEI 101", 7.0)
    bb = cs.bounds()
    cs = cs.translate([-(bb[0] + bb[2]) / 2, -(bb[1] + bb[3]) / 2])
    m = np.array([[1, 0, 0, 0], [0, 0, -1, -pw / 2 + 0.02], [0, 1, 0, (ph - 2) / 2]], float)
    name = cs.extrude(0.7).transform(m)
    out = {"tower": tower.translate([0, 0, ph]), "plinth": plinth, "name": name}
    info = dict(scale=1000.0 / s, height=out["tower"].bounding_box()[5], base_mm=2 * BASE["w0"] * s,
                section_mm=(2 * SECTION["w0"] * s, 2 * a_top * s))
    return out, info


def main() -> None:
    ap = argparse.ArgumentParser(description="Taipei 101 lamp mock-up")
    ap.add_argument("--height", type=float, default=220.0, help="tower height in mm, spire included")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "taipei101-lamp")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    parts, info = build(args.height)
    for k, v in parts.items():
        assert v.status() == m3d.Error.NoError and not v.is_empty(), k
    import turkey_scepter as TS
    TS.COLORS.update({"tower": ("#5E9C93", False), "plinth": ("#2E3437", False), "glow": ("#FFE2A8", False),
                      "name": ("#C9A24A", True)})
    up = lambda m: m.rotate([-90, 0, 0])
    TS.to_glb({k: (up(v), k) for k, v in parts.items()}, args.out / "mockup.glb")
    TS.to_glb({"tower": (up(parts["tower"]), "glow"), "plinth": (up(parts["plinth"]), "plinth"),
               "name": (up(parts["name"]), "name")}, args.out / "mockup-lit.glb")
    over = TS.unsupported(parts["tower"].translate([0, 0, -parts["tower"].bounding_box()[2]]), step=0.2)
    print("tower: spots over air", len(over), over[:5])
    print({k: round(v, 1) if isinstance(v, float) else tuple(round(x, 1) for x in v) for k, v in info.items()})
    b = M.batch_boolean(list(parts.values()), m3d.OpType.Add).bounding_box()
    print(f"lamp {b[3] - b[0]:.0f} x {b[4] - b[1]:.0f} x {b[5] - b[2]:.0f} mm; wrote {args.out}")


if __name__ == "__main__":
    main()
