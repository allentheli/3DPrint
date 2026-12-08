"""Taipei 101 lamp (Allen, 2026-12-01: "Taipei 101 3d model lamp. Do a mock up").

The tower from its published design: 508 m to the tip (roof 449 m); a 25-floor base leaning inward about 5 degrees;
where the base meets the tower, a band with a coin disc (round, square hole) on each face; eight "pagoda" sections of
eight floors each, every one flaring outward 7 degrees; the stepped top floors; a 60 m spire. Every corner is the
"double stair-step" notch. Floor lines are shallow grooves (eight to a section).

As a lamp: a hollow shell (1.2 mm walls) to print in white or translucent filament, standing on a plinth that holds
the LED Lamp Kit 001 light (Allen measured his: 59.0 mm across, 7.9 mm thick, the cable leaving the back at the edge)
shining up into the tower. Inside, where each section starts narrower than the one below, the ceiling slopes at 45
degrees so nothing prints over air; those shelves glow darker, like the real tower's bands at every eighth floor.

The light goes into the plinth from below, face up, under a square opening into the tower; its cable runs out the back
in a slot along the bottom. The tower is only 31 mm wide at its foot, so the rest of the 59 mm light shines up through
a thin top skin round it (Allen, 2026-12-03: the stand "covers a lot of the light"): a glowing circle round the tower,
printed in white as the first 1 mm of the upside-down plinth (one color change to the body's color). Four short
diagonal ribs under it join the square that holds the tower to the rest of the stand. The tower has a thin 0.6 mm floor
(light passes through; it gives the tall, thin tower a whole footprint on the plate).

The tower holds in the stand by a hidden straight foot (Allen printed it on 2026-12-03: in the first 1.5 mm recess it
"needs glue to fit the base ... and is not very secure at all"). The base leans inward, so a deep socket round the
base itself would only touch at the bottom; instead the tower's walls go straight down 8 mm below its ground line
into a square socket of the same shape (`--gap` all round, chamfered mouth), and its chamfered bottom edge rests on a
45-degree seat (no flat ceiling when the stand prints upside down). The walls of the square tube round the socket are
1.6 mm. Eight crush ribs in the socket bite into the foot. Allen skipped the fit test at first (2026-12-04: "just make
sure its a snug fit"), but his printed tower did not go into the socket at 0.15 mm with ribs biting 0.20 mm ("The hole
appears not big enough"). `--fit-test` writes three cut stand tops round the socket, gaps 0.20, 0.25, 0.30 mm with ribs
biting 0.10 mm (1, 2, 3 dots); his printed tower went into all three (2026-12-05). He first picked the middle, then,
after trying again, the 1-dot ring ("the one with one dot is better"): 0.20 mm with 0.10 mm ribs (tested). `--template` puts the test rings in his Bambu Studio project.

    python -I tools/taipei101_lamp.py [--height 220] [--gap 0.20] [--fit-test [--template <his .3mf>]] [--out ...]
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
FLOOR = 0.6                                                # mm, the tower's floor (light shines through it)
PUCK = dict(d=59.0, h=7.9)                                 # Allen's LED light, measured 2026-12-03
POCKET_GAP = 0.4                                           # mm round the light (Allen, 2026-12-03: "fits the base well")
# The tower's hidden foot and its socket. Gap and ribs tested (Allen, 2026-12-05): his printed tower went into the test
# rings at 0.20, 0.25 and 0.30 mm with ribs biting 0.10 mm; after trying them again he picked 0.20 ("the one with one
# dot is better"). (0.15 mm with ribs biting 0.20 mm did not go in at all, 2026-12-04.)
SOCKET = dict(depth=8.0, gap=0.20, tube=1.6, chamfer=0.5)
# Crush ribs: two small ridges on each wall of the socket, standing in past the foot by `bite`, so only they touch and
# the foot squeezes them going in. Too tight: shave a rib with a hobby knife.
RIBS = dict(bite=0.10, base=1.6, tip=0.4, at=7.0, ramp=1.0)   # mm: the ribs stand in gap + bite from the wall
TOWER_SETTINGS = {"brim_type": "outer_only", "brim_width": "8",       # tall and only 31 mm wide
                  # Allen's print (2026-12-03): in clear filament the sparse infill inside the thick spots (the 45-degree
                  # ledges at the top of each section, the solid top) showed through as V marks. Enough walls to fill
                  # them with wall lines instead (PrusaSlicer 2.7, Arachne, 0.12 mm: 3 walls leave sparse and solid
                  # infill in them, 8 walls leave none but the floor).
                  "wall_loops": "8", "wall_generator": "arachne"}
GLOW = dict(r=26.0, skin=1.0)   # the round window over the light's glowing face (about 50 mm) and the top skin over it
RIB = 2.0                       # mm: four diagonal ribs tie the square tube to the rest of the stand
# TAIPEI 101 on the stand's front: 7 mm letters, half sunk into the wall and half standing out, the standing half
# sloped back at 45 degrees where it prints first (see name_part).
# The letters are inlaid flush (Allen, 2026-12-04: "a sure fix"): nothing stands out, so nothing prints over air or
# can be caught by the nozzle. 6 mm deep, like his first stand: there he painted the letters gold, and the slicer
# ran painted gold into the wall on its own (about 8-10 mm in a test slice); his failed stands, same paint, show
# white where the T and A came off, so it did not there. Built as a part, the depth no longer depends on that; 6 mm
# leaves at least 1.6 mm of white round the gold before the hollows inside. proud > 0 gives raised letters with
# 45-degree tops instead (see relief).
NAME = dict(height=7.0, sink=6.0, proud=0.0, steps=10)
STAND_SETTINGS = {"wall_generator": "arachne"}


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


def window_cs(a_foot: float, gap: float) -> CS:
    """The glowing window in plan: the circle over the light's face, less the square tube round the tower's socket."""
    return CS.circle(GLOW["r"], 160) - plan(a_foot + gap + SOCKET["tube"])


def lit_cs(a_foot: float, gap: float) -> CS:
    """Where the top skin glows: the window less the ribs under it (for the lit pictures)."""
    bar = lambda ang: CS.square([2 * GLOW["r"] + 6, RIB], center=True).rotate(ang)
    return window_cs(a_foot, gap) - bar(45) - bar(135)


PW, PH = 76.0, 20.0                                        # the stand: 76 mm square, 20 mm tall


def crush_ribs(a_foot: float, gap: float, z0: float, z1: float, bite: float | None = None) -> M:
    """Two ridges on each wall of the socket, from the seat (z0) up to z1, fading back into the wall over the last
    `ramp` mm toward the mouth so the foot finds them gently. Each stands in gap + bite from the wall, so it reaches
    `bite` (RIBS['bite'] unless given) past the foot's face (a trapezoid: `base` wide on the wall, `tip` wide at its
    edge), sunk 0.1 mm into the wall."""
    w = a_foot + gap
    r = RIBS
    stand_in = gap + (r["bite"] if bite is None else bite)
    def profile(stand_in: float) -> CS:
        return CS([[(w + 0.1, -r["base"] / 2), (w + 0.1, r["base"] / 2), (w - stand_in, r["tip"] / 2),
                    (w - stand_in, -r["tip"] / 2)]])
    ribs = []
    for k in range(4):
        for y in (-r["at"], r["at"]):
            full = profile(stand_in).translate([0, y])
            body = full.extrude(z1 - r["ramp"] - z0).translate([0, 0, z0])
            ramp = M.batch_hull([full.extrude(0.01).translate([0, 0, z1 - r["ramp"] - 0.01]),
                                 profile(-0.05).translate([0, y]).extrude(0.01).translate([0, 0, z1 - 0.01])])
            ribs.append((body + ramp).rotate([0, 0, 90 * k]))
    return M.batch_boolean(ribs, m3d.OpType.Add)


def stand(a_foot: float, gap: float, bite: float | None = None) -> tuple[M, M]:
    """The stand (ours), as it stands: the body and its glowing top skin. The LED light goes in from below, face up,
    under a square opening into the tower; its cable runs out the back (+y) in a slot along the bottom. On top, the
    square socket for the tower's foot."""
    pw, ph = PW, PH
    plinth = M.batch_hull([M.cube([pw, pw, ph - 2], center=True).translate([0, 0, (ph - 2) / 2]),
                           M.cube([pw - 4, pw - 4, ph], center=True).translate([0, 0, ph / 2])])
    pd, pdepth = PUCK["d"] + 2 * POCKET_GAP, PUCK["h"] + 0.6
    plinth = plinth - M.cylinder(pdepth + 1, pd / 2, pd / 2, 160).translate([0, 0, -1])     # the light's pocket
    plinth = plinth - M.cube([6, pw, 6]).translate([-3, 0, -1])                              # cable slot, 5 mm tall
    d, c = SOCKET["depth"], SOCKET["chamfer"]

    def socket(p: M) -> M:
        p = p - plan(a_foot - WALL - 0.3).extrude(ph + 2).translate([0, 0, -1])            # opening into the tower
        p = p - plan(a_foot).offset(gap, m3d.JoinType.Miter).extrude(d + 1).translate([0, 0, ph - d + c + gap])
        # The seat: 45 degrees from the opening out to the socket, through the foot's chamfered bottom edge, so the
        # tower's ground line sits level with the stand's top (and nothing is a flat ceiling upside down).
        p = p - frustum(ph - d - (1.5 - c), ph - d + c + gap + 0.01, a_foot - 1.5, a_foot + gap + 0.01)
        return p - frustum(ph - c, ph + 0.01, a_foot + gap, a_foot + gap + c + 0.01)           # chamfered mouth

    plinth = socket(plinth)
    # The rest of the light (Allen: the stand "covers a lot of the light"): a round hollow over the light's face up to a
    # thin top skin, round a square tube that holds the tower's foot; the skin glows round the tower.
    zw0, zw1 = pdepth - 0.01, ph - GLOW["skin"]
    plinth = plinth - window_cs(a_foot, gap).extrude(zw1 - zw0).translate([0, 0, zw0])
    # Allen (2026-12-03): with only the 1 mm skin joining it, the square tube that holds the tower "seems unstable" (a
    # bump to the tall tower levers on that skin). Four short ribs on the diagonals, where the gap is narrowest, join
    # the tube to the rest of the stand all the way down the window; then the light's opening and the socket again.
    bars = M.batch_boolean([M.cube([2 * GLOW["r"] + 6, RIB, zw1 - zw0], center=True).rotate([0, 0, ang])
                            for ang in (45, 135)], m3d.OpType.Add).translate([0, 0, (zw0 + zw1) / 2])
    plinth = socket(plinth + (bars ^ window_cs(a_foot, gap).extrude(zw1 - zw0 + 0.02).translate([0, 0, zw0 - 0.01])))
    plinth = plinth + crush_ribs(a_foot, gap, ph - d + c + gap, zw1 - 0.2, bite)
    skin = M.cube([pw + 2, pw + 2, GLOW["skin"] + 1], center=True).translate([0, 0, zw1 + (GLOW["skin"] + 1) / 2])
    return plinth - skin, plinth ^ skin


def name_outline() -> CS:
    from star_topper import text_outline
    cs = text_outline("TAIPEI 101", NAME["height"])
    bb = cs.bounds()
    return cs.translate([-(bb[0] + bb[2]) / 2, -(bb[1] + bb[3]) / 2])


def name_frame(pw: float = PW, ph: float = PH, inset: float = 0.0) -> np.ndarray:
    """Text (x, y) and depth out from the front face (z, 0 on the face, or `inset` inside it) to the stand: y up the
    front, z toward the viewer."""
    return np.array([[1, 0, 0, 0], [0, 0, -1, -pw / 2 + inset], [0, 1, 0, (ph - 2) / 2]], float)


def name_part_v1() -> M:
    """The first name (printed 2026-12-03 and 12-04): 0.7 mm proud of the front face. Kept to find the stand's place
    in Allen's own file, which still has it."""
    return name_outline().extrude(0.7).transform(name_frame(inset=0.02))


def relief(cs: CS, sink: float, proud: float, steps: int = 10) -> M:
    """Letters for a face that prints upside down, as a solid in (x, y, t): y is up the face as the piece stands, t
    out from the face (0 on it). From t = -sink to 0 the whole letter, sunk into the wall and held all round; from 0
    to `proud` the part that stands out, stepped back to the wall at 45 degrees under every edge that prints first
    (the letters' tops): at t = d only the points with letter d mm above them are kept. A plain relief started each
    letter's top as a ledge in mid-air beside the wall, and in silk PLA those curled and tore off (Allen's second
    and third Taipei stands, 2026-12-04: blobby tops, T and A gone). proud = 0: flush with the face, an inlay."""
    slabs = [cs.extrude(sink).translate([0, 0, -sink])]
    for k in range(steps if proud > 0 else 0):
        d0, d1 = proud * k / steps, proud * (k + 1) / steps
        slabs.append((cs ^ cs.translate([0, -d1])).extrude(d1 - d0 + 0.01).translate([0, 0, d0]))
    return M.batch_boolean(slabs, m3d.OpType.Add)


def name_part() -> M:
    """TAIPEI 101 on the front, inlaid flush (see NAME and relief)."""
    return relief(name_outline(), NAME["sink"], NAME["proud"], NAME["steps"]).transform(name_frame())


def build(height_mm: float = 220.0, gap: float = SOCKET["gap"], grooves: bool = True) -> tuple[dict[str, M], dict]:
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
    # The band sticks out past the top of the base: a 45-degree bevel under it instead of a flat ledge.
    lip = BAND["w"] - BASE["w1"]
    a_lip = BASE["w1"] + (BASE["w0"] - BASE["w1"]) * lip / (BASE["z1"] - BASE["z0"])
    bevel = frustum(BAND["z0"] - lip, BAND["z0"] + 0.01, a_lip, BAND["w"])
    outer = M.batch_boolean([frustum(*p) for p in pieces] + [bevel], m3d.OpType.Add)

    # The hollow, worked from the top down: inside each piece by the wall, and never shrinking faster than 45 degrees
    # going up (so every ceiling inside slopes at 45 degrees or steeper). Down into the foot, over a thin floor.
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
            hollow.append(frustum(z0 - 0.01, z1 + 0.02, i0, max(i1, 0.3)))      # a point at the top: a 45-degree roof
            above = (z0, i0)
    # The hidden foot (Allen: the tower in a 1.5 mm recess "is not very secure at all"): the base's walls go straight
    # down into the stand's socket, with a chamfered bottom edge (it also keeps the first layers' squash out of the
    # fit) and the thin floor at its bottom.
    fd, fc = SOCKET["depth"] / s, SOCKET["chamfer"] / s
    a0 = BASE["w0"]
    outer = outer + frustum(-fd, -fd + fc, a0 - fc, a0) + frustum(-fd + fc - 0.01, 0.01, a0, a0)
    hollow.append(frustum(-fd + FLOOR / s, 0.0, above[1], above[1]))
    inner = M.batch_boolean(hollow, m3d.OpType.Add)
    tower = outer - inner

    # Floor lines: shallow grooves on the sections (eight to a section) and the base.
    want_grooves, grooves = grooves, []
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
    if want_grooves:                                       # (left off for line drawings: too many lines)
        tower = tower - M.batch_boolean(grooves, m3d.OpType.Add)

    # Coins on the band, one on each face: a disc with a square hole.
    coins = []
    zc = (BAND["z0"] + BAND["z1"]) / 2
    for k in range(4):
        disc = M.cylinder(0.8 / s, 7.5, 7.5, 64).rotate([0, 90, 0]).translate([BAND["w"] - 0.2, 0, zc])
        disc = disc + M.cylinder(0.5 / s, 8.3, 8.3, 64).rotate([0, 90, 0]).translate([BAND["w"] - 0.2, 0, zc]) - M.cylinder(2 / s, 6.6, 6.6, 64).rotate([0, 90, 0]).translate([BAND["w"] + 0.5 / s, 0, zc])
        disc = disc + M.cylinder(0.8 / s, 6.6, 6.6, 64).rotate([0, 90, 0]).translate([BAND["w"] - 0.2, 0, zc])
        hole = M.cube([2 / s, 4.0, 4.0], center=True).translate([BAND["w"] + 0.6 / s, 0, zc])
        # Each coin is taller than the band, so its bottom hangs below it, clear of the base wall: Bambu Studio saw
        # it start in mid-air and asked for supports (Allen, 2026-12-03). A 45-degree chin behind and under the coin
        # runs it back into the wall (swept 4 m in and down), keeping the coin's own face as it is.
        env = M.cylinder(0.8 / s, 8.3, 8.3, 64).rotate([0, 90, 0]).translate([BAND["w"] - 0.2, 0, zc])
        chin = M.batch_hull([env, env.translate([-4.0, 0, -4.0])])
        chin = chin - M.cylinder(10.0, 8.3, 8.3, 64).rotate([0, 90, 0]).translate([BAND["w"] - 0.2, 0, zc])
        coins.append((chin + (disc - hole)).rotate([0, 0, 90 * k]))
    coin = M.batch_boolean(coins, m3d.OpType.Add) - inner        # never into the hollow

    # Spire with a few rings; its tip no thinner than 1.2 mm (the real one would be 0.7 mm here: too thin to print).
    spire = M.cylinder(SPIRE["z1"] - SPIRE["z0"], SPIRE["r0"], max(SPIRE["r1"], 0.6 / s), 32).translate([0, 0, SPIRE["z0"]])
    spire = spire + M.sphere(6.0, 48).translate([0, 0, SPIRE["z0"] + 4.0]) + M.cylinder(4.0, 7.0, 4.0, 48).translate([0, 0, SPIRE["z0"] - 0.5])
    for f in (0.15, 0.35, 0.55):
        zr = SPIRE["z0"] + f * (SPIRE["z1"] - SPIRE["z0"])
        rr = SPIRE["r0"] + (SPIRE["r1"] - SPIRE["r0"]) * f
        spire = spire + M.cylinder(1.2, rr + 1.2, rr + 1.2, 32).translate([0, 0, zr]) \
            + M.cylinder(1.2, rr, rr + 1.2, 32).translate([0, 0, zr - 1.2])                 # 45 degrees underneath
    top = M.batch_boolean([frustum(*TOP[-1]), spire], m3d.OpType.Add)

    tower = (tower + coin + spire).scale([s, s, s])
    pw, ph = PW, PH
    a_foot = BASE["w0"] * s
    plinth, glow_top = stand(a_foot, gap)
    name = name_part()
    plinth = plinth - name                                 # the sunk half of the letters sits in a pocket of its own
    out = {"tower": tower.translate([0, 0, ph]), "plinth": plinth, "glow_top": glow_top, "name": name}
    info = dict(scale=1000.0 / s, height=out["tower"].bounding_box()[5], base_mm=2 * BASE["w0"] * s, plinth_h=ph,
                section_mm=(2 * SECTION["w0"] * s, 2 * a_top * s), gap=gap)
    return out, info


WHITE, GRAY = (240, 238, 232), (60, 64, 68)


def write_print_files(parts: dict[str, M], info: dict, out: Path, bed: float = 256.0) -> None:
    """Two plates: the tower standing (brim set on it), and the plinth upside down (its top on the plate, so the
    light's pocket opens upward with nothing to bridge): the glowing top skin in white (slot 1) first, then the body
    and the name (slot 2): one color change."""
    import trimesh
    import turkey_scepter as TS
    from astoria_column import object_settings
    from charm_maker.bambu3mf import write_bambu_3mf

    def centred(m: M) -> M:
        b = m.bounding_box()
        return m.translate([bed / 2 - (b[0] + b[3]) / 2, bed / 2 - (b[1] + b[4]) / 2, -b[2]])

    tower = centred(parts["tower"])
    flip = lambda m: m.rotate([180, 0, 0])
    both = flip(M.batch_boolean([parts["plinth"], parts["glow_top"], parts["name"]], m3d.OpType.Add))
    b = both.bounding_box()
    shift = [bed / 2 - (b[0] + b[3]) / 2, bed / 2 - (b[1] + b[4]) / 2, -b[2]]
    plinth, glow_top, name = (flip(parts[k]).translate(shift) for k in ("plinth", "glow_top", "name"))
    write_bambu_3mf([("taipei101-tower", [("tower", tower, 1, WHITE)])], out / "taipei101-1-tower.3mf",
                    plate_name="taipei101-tower")
    object_settings(out / "taipei101-1-tower.3mf", "taipei101-tower", TOWER_SETTINGS)
    write_bambu_3mf([("taipei101-plinth", [("glow-top", glow_top, 1, WHITE), ("plinth", plinth, 2, GRAY),
                                           ("name", name, 2, GRAY)])],
                    out / "taipei101-2-plinth.3mf", plate_name="taipei101-plinth")
    # Arachne for the inlaid name: with Classic walls a test slice (PrusaSlicer 2.7) left ~0.5 mm pits in the white
    # inside the letters (the 0, P, A); with Arachne none.
    object_settings(out / "taipei101-2-plinth.3mf", "taipei101-plinth", STAND_SETTINGS)

    report = {}
    for label, pieces, layer, infill in (("tower", {"tower": tower}, 0.12, 0.15),
                                         ("plinth", {"plinth": plinth, "glow-top": glow_top, "name": name}, 0.20, 0.15)):
        whole = M.batch_boolean(list(pieces.values()), m3d.OpType.Add)
        odd = 0
        for v in pieces.values():
            m = v.to_mesh()
            t = trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), process=False)
            _, c = np.unique(np.sort(t.edges, axis=1), axis=0, return_counts=True)
            odd += int((c != 2).sum())
        over = TS.unsupported(whole, step=0.2)
        g, h = TS.estimate(whole, layer=layer, infill=infill)
        wb = whole.bounding_box()
        assert wb[0] > 2 and wb[3] < bed - 2 and wb[1] > 2 and wb[4] < bed - 2 and wb[5] < 255, label
        solids = sum(q.volume() > 0 for q in whole.decompose())    # the tower's sealed hollow counts as a hole
        report[label] = dict(size=(wb[3] - wb[0], wb[4] - wb[1], wb[5] - wb[2]), grams=g, hours=h, odd=odd, over=over,
                             solids=solids)
        print(f"{label}: {wb[3] - wb[0]:.1f} x {wb[4] - wb[1]:.1f} x {wb[5] - wb[2]:.1f} mm, {solids} solid(s), "
              f"odd edges {odd}, spots over air {len(over)} {over[:4]}; about {g:.0f} g, {h:.1f} h at {layer} mm (my guess)")
    write_notes(out, info, report)


# Allen's printed tower did not go into the stand's socket at 0.15 mm (2026-12-04), so he tried it in these: it went
# into all three (2026-12-05), and the stand now uses the 1-dot one (SOCKET, RIBS).
FIT_GAPS = (0.20, 0.25, 0.30)
FIT_BITE = 0.10


def write_fit_test(info: dict, out: Path, template: Path | None = None, bed: float = 256.0) -> Path:
    """A small plate to pick the socket gap: three tops cut from the real stand round its socket (upside down, as the
    stand prints: the top skin, the square tube, the socket with its seat and ribs) with gaps FIT_GAPS and ribs biting
    FIT_BITE, marked with 1, 2 and 3 dots on the tube's end. Allen's printed tower is the other half of the test. With
    `template` (his Bambu Studio project) the rings carry his printer and print settings, white (filament 2, the stand's
    body), 0.16 mm like his stand, Arachne as set on the stand."""
    import turkey_scepter as TS
    ph, d = PH, SOCKET["depth"]
    a_foot = info["base_mm"] / 2
    z_cut = ph - d - 2.0                                  # just under the seat
    tube_mid = (a_foot - WALL - 0.3 + a_foot + 1.6) / 2   # the middle of the tube's end, below the socket
    pieces = []
    for k, gap in enumerate(FIT_GAPS):
        body, skin = stand(a_foot, gap, FIT_BITE)
        top = (body + skin) ^ M.cube([40, 40, ph - z_cut], center=True).translate([0, 0, (ph + z_cut) / 2])
        dots = [M.cylinder(0.6, 0.9, 0.9, 24).translate([tube_mid, y, z_cut - 0.6]) for y in (0, -4, 4)[:k + 1]]
        top = M.batch_boolean([top] + dots, m3d.OpType.Add).rotate([180, 0, 0])
        b = top.bounding_box()
        x, y = bed / 2 + 50 * (k - 1), bed / 2
        pieces.append((f"socket-gap-{gap:.2f}", top.translate([x - (b[0] + b[3]) / 2, y - (b[1] + b[4]) / 2, -b[2]])))
    for name, m in pieces:
        assert m.status() == m3d.Error.NoError and sum(q.volume() > 0 for q in m.decompose()) == 1, name
        b = m.bounding_box()
        assert b[0] > 2 and b[3] < bed - 2 and b[1] > 2 and b[4] < bed - 2, name
    path = out / "taipei101-socket-test.3mf"
    if template:
        import bambu_project as BP
        BP.write_project([dict(name=n, plate=1, settings=STAND_SETTINGS, parts=[(n, m, 2)]) for n, m in pieces],
                         ["socket-test"], path, template)
    else:
        from astoria_column import object_settings
        from charm_maker.bambu3mf import write_bambu_3mf
        write_bambu_3mf([(n, [(n, m, 1, WHITE)]) for n, m in pieces], path, plate_name="socket-test")
        for n, _ in pieces:
            object_settings(path, n, STAND_SETTINGS)
    whole = M.batch_boolean([m for _, m in pieces], m3d.OpType.Add)
    g, h = TS.estimate(whole, layer=0.16, infill=0.15)
    print(f"socket test: {len(pieces)} rings (gaps {', '.join(f'{g_:.2f}' for g_ in FIT_GAPS)} mm, ribs bite "
          f"{FIT_BITE} mm), spots over air {len(TS.unsupported(whole, step=0.2))}, about {g:.0f} g, {h * 60:.0f} min "
          f"at 0.16 mm (my guess); wrote {path}")
    return path


def write_notes(out: Path, info: dict, r: dict) -> None:
    t, p = r["tower"], r["plinth"]
    fmt = lambda h: f"{int(h)} h {round((h - int(h)) * 60):02d} min" if h >= 1 else f"{round(h * 60)} min"
    text = f"""# Taipei 101 lamp: print notes

Two plates. Times and grams are my rough guesses; Bambu Studio's estimate after slicing is the real one.

**One file, both plates (Allen, 2026-12-04):** `taipei101-lamp-2-plates.3mf`, made from his own stand file by
`python -I tools/taipei101_allen_file.py <his stand .3mf>`: plate 1 the tower (filament 1; 0.12 mm layers, 8 wall
loops, Arachne and an 8 mm outer brim set on the tower object), plate 2 his stand (white, gold letters, his 0.16 mm
settings). Open it with **File > Open Project...** (not Import: that can drop the plates and settings).

The separate files below are the same pieces. Open each in Bambu Studio: **File > Import > Import
3MF/STL/STEP/SVG/OBJ/AMF...**, pick the file, choose **Load geometry only** if asked.

## Plate 1: `taipei101-1-tower.3mf` (the tower)

- {t['size'][0]:.0f} x {t['size'][1]:.0f} mm, {t['size'][2]:.0f} mm tall, standing (fits the X2D's 256 mm height). The bottom
  {SOCKET['depth']:.0f} mm is the hidden foot that goes into the stand.
- Filament: **clear, translucent or white PLA** (the light shines through it). Slot 1.
- Layer height: **0.12 mm** (Process > Layer height, or pick the 0.12mm Fine profile): the floor lines are 0.3 mm tall.
- Set in the file on the tower (click the object; the Objects list on the left shows them under it; if not, set them
  by hand in Process):
  - **Wall loops 8** (Strength > Walls) and wall generator **Arachne**: in clear filament the infill inside the
    thick spots showed through as V marks at the top of each section; 8 walls fill those spots with wall lines
    instead (checked in another slicer: no infill left but the floor).
  - Brim: **Outer brim only**, **8** mm (Others), because the tower is tall and only 31 mm wide.
- No supports. Smooth PEI or textured plate both fine.
- About {t['grams']:.0f} g, {fmt(t['hours'])}.

## Plate 2: `taipei101-2-plinth.3mf` (the stand)

- {p['size'][0]:.0f} x {p['size'][1]:.0f} mm, {p['size'][2]:.0f} mm tall, printed **upside down** (top on the plate) so the
  light's pocket opens upward.
- Two filaments, one color change: **slot 1 white** (the same as the tower) for the top 1 mm, which glows round the
  tower's foot, then **slot 2** any color for the rest (dark gray or black looks like the mock-up). The top prints
  first because the stand is upside down. All white works too: set the part "plinth" and "name" to slot 1.
- The name TAIPEI 101 is its own part on the front, set to the body's filament; for gold letters, set the part
  "name" to another filament (adds a color change every layer for about 7 mm of height). The letters are inlaid
  6 mm deep (gold right into the wall, like your first stand), flush with the front: nothing sticks out, so nothing prints over air (the stand prints upside down, so
  raised letters' tops print first, in mid-air: on your stands of 2026-12-04 they came out blobby and the T and A tore
  off; `letters-before-after.png`).
- Layer height **0.20 mm**, no supports. **Arachne** walls (set on the stand in the file; check it before slicing:
  in the **Process** panel, **Quality** tab, **Wall generator** shows **Arachne** when the stand is selected; if it
  says Classic, pick Arachne). With Classic, tiny pits can show in the white inside the letters.
- About {p['grams']:.0f} g, {fmt(p['hours'])}.
- Your own colors (all white, gold letters, your 0.16 mm settings): `taipei101-2-plinth-allen-colors.3mf`, the same
  new stand in your file.

## Putting it together

1. Pull the brim off the tower.
2. Turn the plinth over. Lay the light in the round pocket underneath, **glowing side up** (toward the square
   opening and the thin round window), turned so its cable lines up with the slot at the back.
3. Press the cable into the slot so the plinth sits flat on the table.
4. Push the tower's foot into the square socket on top, the coins facing the sides, until the tower's base sits
   on the stand. It is a press fit: eight small ribs inside the socket grip the foot, so push firmly and straight
   down. If it will not go all the way, shave the ribs a little with a hobby knife (two on each inside wall) and
   try again; no glue needed.

Tested: the light's pocket (0.4 mm round a 59.0 mm light, Allen 2026-12-03: "fits the base well") and the socket
({info['gap']:.2f} mm gap, the ribs bite {RIBS['bite']:.2f} mm into the foot: your tower went into the test ring with
these numbers, 2026-12-05). Not printed yet: this stand, and the 8 wall loops in Bambu Studio.
"""
    (out / "PRINT_NOTES.md").write_text(text)


def main() -> None:
    ap = argparse.ArgumentParser(description="Taipei 101 lamp: mock-up and print files")
    ap.add_argument("--height", type=float, default=220.0, help="tower height in mm, spire included")
    ap.add_argument("--gap", type=float, default=SOCKET["gap"], help="mm all round the tower's foot in its socket")
    ap.add_argument("--fit-test", action="store_true", help="also write the socket test plate (three rings)")
    ap.add_argument("--template", type=Path, help="Allen's Bambu Studio project, for the socket test plate's settings")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "taipei101-lamp")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    parts, info = build(args.height, args.gap)
    if args.fit_test:
        write_fit_test(info, args.out, args.template)
    for k, v in parts.items():
        assert v.status() == m3d.Error.NoError and not v.is_empty(), k
    import turkey_scepter as TS
    TS.COLORS.update({"tower": ("#5E9C93", False), "plinth": ("#2E3437", False), "glow": ("#FFE2A8", False),
                      "name": ("#C9A24A", True), "light": ("#C9CCCF", True), "lightface": ("#FFF6DD", False),
                      "glow_top": ("#ECEAE4", False)})
    up = lambda m: m.rotate([-90, 0, 0])
    TS.to_glb({k: (up(v), k) for k, v in parts.items()}, args.out / "mockup.glb")
    lit_ring = parts["glow_top"] ^ lit_cs(info["base_mm"] / 2, info["gap"]).extrude(info["plinth_h"] + 1)
    TS.to_glb({"tower": (up(parts["tower"]), "glow"), "plinth": (up(parts["plinth"]), "plinth"),
               "glow_top": (up(parts["glow_top"] - lit_ring), "glow_top"), "ring": (up(lit_ring), "glow"),
               "name": (up(parts["name"]), "name")}, args.out / "mockup-lit.glb")
    # How it goes together: tower lifted, the light below the plinth with its cable heading for the slot.
    lift = 45.0
    puck = M.cylinder(PUCK["h"] - 1.0, PUCK["d"] / 2, PUCK["d"] / 2, 120).translate([0, 0, -35.0])
    face = M.cylinder(1.0, PUCK["d"] / 2 - 4, PUCK["d"] / 2 - 4, 120).translate([0, 0, -35.0 + PUCK["h"] - 1.0])
    cable = M.cylinder(60, 1.5, 1.5, 24).rotate([-90, 0, 0]).translate([0, PUCK["d"] / 2 - 3, -35.0 + 1.5])
    TS.to_glb({"tower": (up(parts["tower"].translate([0, 0, lift])), "tower"), "plinth": (up(parts["plinth"]), "plinth"),
               "glow_top": (up(parts["glow_top"]), "glow_top"),
               "name": (up(parts["name"]), "name"), "light": (up(puck + cable), "light"), "face": (up(face), "lightface")},
              args.out / "how-it-goes-together.glb")
    print({k: round(v, 2) if isinstance(v, float) else tuple(round(x, 1) for x in v) for k, v in info.items()})
    b = M.batch_boolean(list(parts.values()), m3d.OpType.Add).bounding_box()
    print(f"lamp {b[3] - b[0]:.0f} x {b[4] - b[1]:.0f} x {b[5] - b[2]:.0f} mm")
    write_print_files(parts, info, args.out)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
