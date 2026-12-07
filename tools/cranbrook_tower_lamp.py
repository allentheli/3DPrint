"""Cranbrook tower lamp (Allen, 2026-12-04): "Few friends and I have connection to Cranbrook Kingswood school in
Michigan ... make a model mock up, I want to make a lamp of it as gifts for them".

The tower: Hoey Hall's octagonal brick tower on the Cranbrook School quadrangle, Bloomfield Hills (Eliel Saarinen,
school opened 1927; built as an observatory for a telescope, where the estate's grain silo stood: Cranbrook Center for
Collections and Research). No published height or width, so the shape comes from photos: Allen's (the 2005 Commons photo
by Bradley Portnoy, green copper dome) and two from 2022 (Trevorwelsh, Commons, CC BY-SA 4.0: the dome re-clad in new
copper and a railing added round the ledge). Kept in `photos/cranbrook-tower/`, never in git. Measured on the photos
(fractions of the height, ground to dome top): the brick shaft to the stone ledge 0.757, the upper stage's cornice 0.91;
shaft width (across flats) 1/4.05 of the height, upper stage 0.77 of the shaft, the dome 0.82 of the upper stage, a
hemisphere whose foot flares out to the cornice's edge (a first try with a wide bell skirt looked like a mushroom next
to the photos). From the doors beside it the real tower is about 24 m tall (my estimate), so 190 mm is about 1:125.

Faces (k, seen from the quad): 0 the bronze plaque at the foot, a tall arched window above it and the door to the
ledge up top (rectangular); +1 (to its left) a tall arched window and a little half-round grille at its foot; -1 a
small arched slit; +2 and -2 a higher arched window each, small arched windows low down on both, and on +2 a slit and a
little round window (+2's openings sit toward the back corner). Allen asked (2026-12-05) whether the windows were right
and for more detail: checked against seven photos, Commons 2005 to 2022 (the 2006 one from the +1 side, a 2008
close-up of the dome, and one from the playing field behind, which shows the back), all kept in `photos/cranbrook-tower/`.
Up the back (face 4) runs a square brick shaft, likely a chimney, 6 mm proud, past the ledge to about 161 mm, with
three slits, a stone band at the ledge and a small hipped cap; the railing stops at it. Lower down the back is hidden
by the school's roofs in every photo, so it is plain here. Every face of the upper stage has a shallow arched panel and
a stone block; a row of small blind arches runs under the ledge; brick arches ring the arched windows' heads and the
door. The dome has the observatory's shutter (a raised band over the crown; the dome turns, so it is shown facing
+1). The 2005 dome is green copper in stepped rings; today's (`mockup-today.glb`) is new copper in courses with standing
seams, and a black railing runs round the ledge. `windows-check.png` sets photos beside the model, side by side.

The lamp: the tower is a hollow shell (1.2 mm walls; its floor, hidden in the socket, open in the middle) for white
filament, windows recessed to a 0.45 mm skin so they glow brighter, brick courses as shallow grooves (they glow a little too); inside, every step in narrows at 45
degrees and the dome has a pointed roof inside, so it prints standing with no supports. It stands in an octagonal
socket in the stand (0.20 mm gap and eight crush ribs biting 0.10 mm, the test ring Allen picked for his Taipei 101
tower; this octagonal socket itself is untested), 8 mm deep like the Taipei's, and rests on a 45-degree
seat; the light lies face up under it in a pocket from below, its cable out the back. Allen (2026-12-05): the Taipei 101
stand "allows more light to shine through, this one doesnt", so as there a round hollow over the light reaches up to a
1 mm top skin that glows in a 68 mm ring round the tower; the socket is a 2 mm tube in it, tied to the rest of the stand
by eight 3 mm ribs (Allen: "Needs to be strong too"). `light-before-after.png`.

    python -I tools/cranbrook_tower_lamp.py [--height 190] [--name "CRANBROOK 2006"] [--back "KEEP AIMING HIGH"]
        [--template <his .3mf>]

writes output/cranbrook-tower-lamp/: mockup-2005.glb, mockup-today.glb, mockup-night.glb (lit), and the print file
(Allen, 2026-12-04: one filament that glows): cranbrook-lamp-2-plates.3mf (plate 1 the tower standing, plate 2 the
stand upside down with the name in gold) and PRINT_NOTES.md. `--template <his X2D project .3mf>` carries his settings.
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
ROUND = m3d.JoinType.Round
C8 = math.cos(math.radians(22.5))
T8 = math.tan(math.radians(22.5))

H_REF = 190.0                       # the proportions below are in mm for a 190 mm tower (ground to dome top)
WALL, FLOOR = 1.2, 0.6
# Windows recessed to a 0.45 mm skin (one printed line), so they glow brighter than the walls: the Cathedral of
# Learning's windows, printed in white PLA and lit (Allen, 2026-12-07: "White does look nice when there r windows").
# Was 0.6 mm.
WIN_DEPTH = WALL - 0.45
# The floor (at the bottom of the hidden foot) is open in the middle, so the light shines straight in (in white PLA a
# floor dims everything; the Cathedral's open bottom, Allen's ask there). A ring of floor this wide stays round the
# opening, inside the walls: the tower's first layer, about 780 mm2 (the Cathedral stood on 1,013 mm2, both with an
# 8 mm brim). The opening is about 33 mm across.
FLOOR_RING = 6.0
PUCK = dict(d=59.0, h=7.9)          # Allen's LED light (measured 2026-12-03); pocket 0.4 mm bigger all round (tested)
POCKET_GAP = 0.4
SOCKET = dict(gap=0.20, depth=8.0, chamfer=1.0)    # gap as the Taipei 101 socket (tested there 2026-12-05, square);
# 8 mm deep like that one (was 5; Allen asked for the bottom "the same as taipei 101", 2026-12-05)
RIBS = dict(bite=0.10, base=1.6, tip=0.4, ramp=1.0)   # crush ribs, as on the Taipei 101 stand: stand in gap + bite
STAND = dict(w=80.0, h=20.0, edge=2.0, name_h=6.5, name_sink=6.0, name_proud=0.0)   # name inlaid flush, 6 mm deep
# The glowing ring round the tower (Allen, 2026-12-05: the Taipei 101 stand "allows more light to shine through, this one
# doesnt"): as on that stand, a round hollow over the light up to a 1 mm top skin, round a tube that holds the socket.
# Allen (same day): "Is the connection thick enough? Needs to be strong too": the tube 2.0 mm (Taipei's 1.6) and eight
# 3 mm ribs, one behind every face of the socket (Taipei's four 2 mm): three times the ribs' cross-section, every face
# backed, for about 14% less glow (1,240 mm2 instead of 1,440).
GLOW = dict(r=34.0, skin=1.0, ledge=1.5, flare_from=10.0, tube=2.0, rib=3.0, rib_angles=(0, 45, 90, 135))


def g(v: float, H: float) -> float:
    return v * H / H_REF


def octagon(a: float) -> CS:
    """Regular octagon with apothem a, face 0 facing -y (the front)."""
    return CS.circle(a / C8, 8).rotate(22.5)


def oct_prism(a0: float, z0: float, z1: float, a1: float | None = None) -> M:
    a1 = a0 if a1 is None else a1
    return octagon(a0).extrude(z1 - z0, scale_top=(a1 / a0, a1 / a0)).translate([0, 0, z0])


def face_frame(k: int) -> tuple[np.ndarray, np.ndarray]:
    th = math.radians(-90.0 - 45.0 * k)
    return np.array([math.cos(th), math.sin(th), 0.0]), np.array([-math.sin(th), math.cos(th), 0.0])


def on_face(cs: CS, k: int, a: float, t0: float, t1: float, bevel_z: float | None = None) -> M:
    """A shape drawn on face k as (u across the face, seen from outside left to right; z up), made solid from t0 to
    t1 along the face's outward normal (t = 0 on the face, apothem a). bevel_z: cut its underside at 45 degrees from
    that height, so a raised piece prints without hanging over air."""
    m = cs.extrude(t1 - t0).translate([0, 0, t0])                 # (u, z, t)
    if bevel_z is not None:
        s = 1 / math.sqrt(2)
        m = m.trim_by_plane([0.0, s, -s], bevel_z * s)             # keep z - t >= bevel_z
    return face_solid(m, k, a)


def face_solid(m: M, k: int, a: float) -> M:
    """A solid given in (u across face k, z up, t out from the face) put on face k (apothem a)."""
    N, T = face_frame(k)
    mat = np.array([[T[0], 0.0, N[0], a * N[0]], [T[1], 0.0, N[1], a * N[1]], [0.0, 1.0, 0.0, 0.0]])
    return m.transform(mat)


def arched(w: float, z0: float, z1: float, u: float = 0.0, segs: int = 32) -> CS:
    """A round-arched opening w wide from z0 to z1 (the arch's top), nothing below z0 (a half-round one, z1 - z0 = w / 2,
    used to be a whole circle: the grille at the foot of face +1 cut 3 mm down into the hidden foot)."""
    r = w / 2
    body = CS.square([w, max(z1 - z0 - r, 0.01)]).translate([u - r, z0])
    return (body + CS.circle(r, segs).translate([u, z1 - r])) ^ CS.square([w + 2, z1 - z0]).translate([u - r - 1, z0])


def segmental(w: float, z0: float, z1: float, rise: float, u: float = 0.0) -> CS:
    """A panel w wide from z0 up to z1 at its sides, with a shallow arch rising `rise` above that."""
    R = (w * w / 4 + rise * rise) / (2 * rise)
    cap = CS.circle(R, 96).translate([u, z1 + rise - R]) ^ CS.square([w, rise + 1]).translate([u - w / 2, z1])
    return CS.square([w, z1 - z0]).translate([u - w / 2, z0]) + cap


def dims(H: float) -> dict:
    d = dict(H=H)
    d["a"] = g(23.5, H)                    # shaft apothem (across flats 47 mm at 190)
    d["au"] = g(18.1, H)                   # upper stage
    d["z_ledge"] = g(143.8, H)             # top of the brick shaft
    d["z_fascia"] = d["z_ledge"] + g(1.2, H)
    d["z_up"] = d["z_fascia"] + g(0.9, H)  # the ledge slopes up to the upper stage
    d["z_eave"] = g(173.3, H)              # top of the upper stage's cornice (0.91 H in both photos)
    d["skirt"] = g(2.4, H)                 # the dome's foot flares out to the cornice's edge
    d["r_dome"] = g(15.0, H)               # 0.82 of the upper stage's width (2022 photo, front on)
    # How far the tower goes down into the stand: the socket, then its chamfered foot on the 45-degree seat.
    d["foot"] = SOCKET["depth"] + SOCKET["chamfer"] + SOCKET["gap"]
    return d


# ----------------------------------------------------------------------------------------------------- the tower

def window_bars(w: float, z0: float, z1: float, cols: int, rows: int, bar: float = 0.5, tr: float = 0.48) -> CS:
    """Mullions (cols - 1 vertical) and transoms (rows - 1 horizontal) left standing in a recessed window."""
    out = []
    for i in range(1, cols):
        u = -w / 2 + w * i / cols
        out.append(CS.square([bar, z1 - z0]).translate([u - bar / 2, z0]))
    straight = z1 - w / 2 - z0
    for j in range(1, rows):
        z = z0 + straight * j / rows
        out.append(CS.square([w, tr]).translate([-w / 2, z - tr / 2]))
    return CS.batch_boolean(out, m3d.OpType.Add) if out else CS()


def tower(H: float, look: str, courses: bool = True) -> tuple[dict[str, M], dict]:
    d = dims(H)
    a, au = d["a"], d["au"]
    zf = -d["foot"]
    ch = SOCKET["chamfer"]
    # Brick: the shaft (its foot chamfered to sit on the stand's 45-degree seat) and the upper stage.
    shaft = oct_prism(a - ch, zf, zf + ch, a) + oct_prism(a, zf + ch, d["z_ledge"])
    upper = oct_prism(au, d["z_fascia"], d["z_eave"] - g(1.4, H) - g(0.6, H) + 0.01)
    body = shaft + upper
    # Stone: the ledge (a fascia with a 45-degree underside, then a gentle slope up to the upper stage).
    fa = a + g(0.4, H)
    stone = (oct_prism(a, d["z_ledge"] - (fa - a), d["z_ledge"], fa) + oct_prism(fa, d["z_ledge"], d["z_fascia"]) +
             oct_prism(fa, d["z_fascia"], d["z_up"], au))
    # The dome: an octagonal copper cornice (45-degree underside) round the top of the upper stage, the dome's foot
    # flaring out to the cornice's edge, then the dome itself: in 2005 green copper laid in stepped rings; today new
    # copper with standing seams.
    ov = g(0.6, H)
    ze, zd = d["z_eave"], d["z_eave"] + d["skirt"]
    cornice = oct_prism(au, ze - g(1.4, H) - ov, ze - g(1.4, H), au + ov) + oct_prism(au + ov, ze - g(1.4, H), ze)
    rb, rd = (au + ov) / C8, d["r_dome"]
    prof = [(0.0, ze - 0.01), (rb, ze - 0.01)]
    for i in range(1, 9):
        u = i / 8
        prof.append((rd + (rb - rd) * (1 - u) ** 2, ze + d["skirt"] * u))
    skirt = CS([prof + [(0.0, zd)]]).revolve(128) ^ oct_prism(au + ov, ze - 0.02, zd + 0.01)
    hd = H - zd
    prof = [(0.0, zd - 0.01)]
    # Copper laid in horizontal courses, each stepping out over the one above: green in 2005 (5 visible), today's
    # new copper (2008 close-up: about 7, with staggered seams).
    n_course, step = (5, g(0.25, H)) if look == "2005" else (7, g(0.15, H))
    for c in range(n_course):
        p0, p1 = math.pi / 2 * c / n_course, math.pi / 2 * (c + 1) / n_course
        for i in range(0, 13):
            ph = p0 + (p1 - p0) * i / 12
            off = step * (1 - i / 12) if c > 0 else 0.0
            prof.append((max(rd * math.cos(ph) + off, 0.0), zd + hd * math.sin(ph)))
    prof.append((0.0, H))
    clean = []
    for pt in prof:
        if not clean or abs(pt[0] - clean[-1][0]) > 1e-6 or abs(pt[1] - clean[-1][1]) > 1e-6:
            clean.append(pt)
    cap = CS([clean]).revolve(128)
    pieces = [cornice, skirt, cap]
    shell = lambda off: CS([[(max(x + off, 0.0) if x > 0 else 0.0, z) for x, z in clean]]).revolve(128)
    if look != "2005":
        # Standing seams: 24 thin ribs over the new dome.
        outer = shell(g(0.2, H))
        for i in range(24):
            wedge = M.cube([g(0.25, H), 60, H]).translate([-g(0.25, H) / 2, 0, zd]).rotate([0, 0, 360.0 * i / 24])
            pieces.append(outer ^ wedge)
    # The observatory's shutter: a raised band from the dome's foot up over the crown, rails along its edges (2006 and
    # 2008 photos). The dome turns, so where it points changes; here it faces front left, toward face +1.
    ws, rail = g(8.5, H), g(0.6, H)
    band = shell(g(0.35, H)) ^ M.cube([ws, 60, H], True).translate([0, -30 + g(2.0, H), zd + H / 2])
    rails = shell(g(0.6, H)) ^ (M.cube([ws, 60, H], True) - M.cube([ws - 2 * rail, 61, H + 1], True)).translate(
        [0, -30 + g(2.0, H), zd + H / 2])
    pieces.append((band + rails).rotate([0, 0, -45.0]))
    dome = M.batch_boolean(pieces, m3d.OpType.Add)

    # The hollow: walls 1.2 mm, a 0.6 mm floor open in the middle, 45-degree steps in, a pointed roof under the dome.
    ai, aui = a - WALL, au - WALL
    zt0 = d["z_up"] - g(0.5, H) - (ai - aui)
    z_roof = d["z_eave"] - g(4.0, H)
    hollow = M.batch_boolean([oct_prism(a - ch - FLOOR_RING, zf - 1, zf + FLOOR + 0.01),
                              oct_prism(ai, zf + FLOOR, zt0), oct_prism(ai, zt0, zt0 + (ai - aui), aui),
                              oct_prism(aui, zt0 + (ai - aui), z_roof),
                              octagon(aui).extrude(aui, scale_top=(0.001, 0.001)).translate([0, 0, z_roof])],
                             m3d.OpType.Add)

    # Brick courses: shallow grooves every 1.2 mm (10 layers at 0.12 mm).
    if courses:
        pitch, gh, gd = 1.2, 0.24, 0.25
        rings = []
        z = 0.6
        while z < d["z_ledge"] - g(3.2, H):
            rings.append(octagon(a + 1).extrude(gh).translate([0, 0, z]))
            z += pitch
        sh = M.batch_boolean(rings, m3d.OpType.Add) - oct_prism(a - gd, -10, H)
        rings = []
        z = d["z_up"] + 0.6
        while z < d["z_eave"] - g(4.6, H):
            rings.append(octagon(au + 1).extrude(gh).translate([0, 0, z]))
            z += pitch
        up = M.batch_boolean(rings, m3d.OpType.Add) - oct_prism(au - gd, -10, H)
        body = body - sh - up

    # Windows and openings, recessed to a 0.45 mm skin, with their bars left standing.
    s, su = 2 * a * T8, 2 * au * T8
    cut, keep, panes = [], [], []

    def window(k, w, z0, z1, cols, rows, depth=WIN_DEPTH, wall_a=a, u=0.0, ring=False):
        hole = arched(w, z0, z1, u)
        bars = window_bars(w, z0, z1, cols, rows).translate([u, 0]) if (cols > 1 or rows > 1) else CS()
        cut.append(on_face(hole - bars, k, wall_a, -depth, 1.0))
        panes.append(on_face(hole - bars, k, wall_a, -depth, -depth + 0.05))
        if ring:   # the brick arch round the window's head, a little proud (2022 close-up)
            r, spring = g(0.8, H), z1 - w / 2
            band = (arched(w + 2 * r, z0, z1 + r, u) - arched(w, z0 - 1, z1, u)) ^ \
                CS.square([w + 2 * r + 2, z1 + r - spring + 1]).translate([u - w / 2 - r - 1, spring])
            rings.append(on_face(band, k, wall_a, -0.3, g(0.25, H), bevel_z=spring))

    # Face by face, checked against seven photos (Allen's 2005, Commons 2005, 2006, 2008, two from 2022, and one from
    # the playing field behind): 0 the plaque and a tall window; +1 a tall window and a half-round grille at its foot;
    # -1 a small slit; +2 and -2 a higher window each, +2's (and its small openings) toward the back corner, as the
    # stair inside climbs; small arched windows low on +-2, a slit and a little round window on +2.
    rings = []
    tall = (g(37.0, H), g(68.4, H))
    window(0, g(5.2, H), *tall, cols=3, rows=5, ring=True)
    window(1, g(5.2, H), *tall, cols=3, rows=5, ring=True)
    window(-1, g(1.2, H), g(38.0, H), g(47.0, H), 1, 1)
    window(-2, g(3.9, H), g(92.0, H), g(109.0, H), cols=2, rows=3, ring=True)
    u2 = -0.2 * s
    window(2, g(3.9, H), g(94.0, H), g(111.0, H), cols=2, rows=3, u=u2, ring=True)
    window(2, g(1.2, H), g(32.0, H), g(39.5, H), 1, 1, u=u2)
    window(2, g(2.0, H), g(12.5, H), g(19.5, H), 1, 1, u=u2)
    window(-2, g(2.0, H), g(11.0, H), g(18.5, H), 1, 1, u=0.2 * s)
    oc = CS.circle(g(1.1, H), 32).translate([u2, g(67.0, H)])
    cut.append(on_face(oc, 2, a, -WIN_DEPTH, 1.0))
    panes.append(on_face(oc, 2, a, -WIN_DEPTH, -WIN_DEPTH + 0.05))
    window(1, g(7.0, H), g(0.4, H), g(3.9, H), cols=4, rows=1)          # the half-round grille at the foot
    # Sills under the tall windows (brick, a little proud).
    sills = [on_face(CS.square([g(6.4, H), g(0.8, H)]).translate([-g(3.2, H), tall[0] - g(0.9, H)]), k, a, -0.3,
                     g(0.35, H), bevel_z=tall[0] - g(0.9, H) + 0.1) for k in (0, 1)]
    # A row of small blind arches under the ledge on every face.
    for k in range(8):
        n = 5
        w_arch = (s - g(2.4, H)) / n
        for i in range(n):
            u = -s / 2 + g(1.2, H) + w_arch * (i + 0.5)
            cut.append(on_face(arched(w_arch - g(0.5, H), d["z_ledge"] - g(2.6, H), d["z_ledge"] - g(0.5, H), u, 16),
                               k, a, -0.3, 1.0))
    # Upper stage: a shallow arched panel on every face, the door on face 0, slits on +-2, a stone block on each face.
    blocks = []
    zp0, zp1 = d["z_up"] + g(0.6, H), d["z_eave"] - g(5.4, H)
    for k in range(8):
        cut.append(on_face(segmental(su - g(3.2, H), zp0, zp1, g(1.0, H)), k, au, -0.3, 1.0))
        zb = d["z_up"] + 0.72 * (d["z_eave"] - d["z_up"])
        blocks.append(on_face(CS.square([g(1.4, H), g(1.4, H)]).translate([-g(0.7, H), zb]), k, au, -0.4, g(0.35, H),
                              bevel_z=zb))
    # The door out to the ledge: rectangular, 0.44 of the stage tall (both photos).
    door = CS.square([g(5.0, H), 0.44 * (d["z_eave"] - d["z_up"]) - g(0.3, H)]).translate([-g(2.5, H), d["z_up"] + g(0.3, H)])
    cut.append(on_face(door, 0, au, -WIN_DEPTH, 1.0))
    panes.append(on_face(door, 0, au, -WIN_DEPTH, -WIN_DEPTH + 0.05))
    # A shallow brick arch over the door (2022 close-up).
    zdt, r = d["z_up"] + 0.44 * (d["z_eave"] - d["z_up"]), g(0.8, H)
    band = (segmental(g(5.0, H) + 2 * r, zdt - 0.5, zdt, g(0.9, H) + r) - segmental(g(5.0, H), zdt - 1.0, zdt, g(0.9, H))) ^ \
        CS.square([20, 10]).translate([-10, zdt])
    rings.append(on_face(band, 0, au, -0.3, g(0.25, H), bevel_z=zdt))
    for k in (2, -2):
        hole = arched(g(1.0, H), d["z_up"] + g(8.0, H), d["z_up"] + g(14.0, H))
        cut.append(on_face(hole, k, au, -WIN_DEPTH, 1.0))
        panes.append(on_face(hole, k, au, -WIN_DEPTH, -WIN_DEPTH + 0.05))
    # The bronze plaque on face 0: a raised panel with a small round top in the middle and lines for its text.
    pw, pz0, ph = g(10.3, H), g(10.5, H), g(16.5, H)
    pcs = CS.square([pw, ph]).translate([-pw / 2, pz0]) + CS.circle(g(1.5, H), 32).translate([0, pz0 + ph])
    plaque = on_face(pcs, 0, a, -0.3, g(0.6, H), bevel_z=pz0)
    lines = [CS.square([pw * (0.7 if i % 3 else 0.5), g(0.45, H)]).translate([-pw * (0.35 if i % 3 else 0.25),
             pz0 + ph - g(2.4, H) - i * g(1.25, H)]) for i in range(10)]
    plaque = plaque + on_face(CS.batch_boolean(lines, m3d.OpType.Add), 0, a, g(0.5, H), g(0.75, H),
                              bevel_z=pz0 + g(1.0, H))

    # The square brick shaft on the back (likely a chimney; seen from the playing field and from the court on the +2
    # side, hidden from the quad): about 15 mm wide, 6 mm proud of the shaft, up past the ledge to about 161 mm, with
    # a stone band at the ledge, a small hipped cap, three slits up its back and little blind arches under the cap.
    bp = back_pier(d, H, courses)
    body = body + bp["solid"] - bp["cut"]
    hollow = hollow + bp["hollow"]
    stone = stone - bp["solid"] + bp["stone"]
    panes.append(bp["panes"])
    pier_keepout = bp["keepout"]
    holes = M.batch_boolean(cut, m3d.OpType.Add) - bp["solid"]   # the back face's panel and arches stop at the pier
    body = (body - holes) + M.batch_boolean(sills + rings, m3d.OpType.Add)
    stone = stone + M.batch_boolean(blocks, m3d.OpType.Add)
    # Each piece its own part (no overlaps), the hollow cut from all.
    dome = dome - hollow
    stone = stone - dome - hollow
    plaque = plaque - hollow
    body = body - stone - dome - plaque - hollow
    parts = dict(body=body, stone=stone, dome=dome, plaque=plaque)
    if look == "today":
        parts["railing"] = railing(d, H) - pier_keepout
    extra = dict(panes=M.batch_boolean(panes, m3d.OpType.Add), dims=d)
    return parts, extra


PIER = dict(k=4, u=2.0, w=15.0, out=6.0, z_cap=158.6, slits=(102.5, 116.6, 132.3))   # mm at 190 (the field photo)


def back_pier(d: dict, H: float, courses: bool) -> dict[str, M]:
    """The square brick shaft up the back (face 4), hollow like the tower (its slits glow). Its foot slopes in at 45
    degrees to the tower's ground, so it prints without supports."""
    a, au, k = d["a"], d["au"], PIER["k"]
    u0, w2, out = g(PIER["u"], H), g(PIER["w"], H) / 2, g(PIER["out"], H)
    t_in = au - a - 0.5                                     # just inside the upper stage's wall
    z_c0 = g(PIER["z_cap"], H)
    N, T = face_frame(k)
    P = lambda u, t, z: [u * T[0] + (a + t) * N[0], u * T[1] + (a + t) * N[1], z]
    rect = lambda du, t0, t1, z0, z1: on_face(CS.square([2 * du, z1 - z0]).translate([u0 - du, z0]), k, a, t0, t1)

    # Keep z - t >= 0 (t measured out from the shaft's face): the 45-degree foot.
    s2 = 1 / math.sqrt(2)
    solid = rect(w2, t_in, out, 0.0, z_c0 + 0.01)
    solid = solid.trim_by_plane([-N[0] * s2, -N[1] * s2, s2], -a * s2)
    # The cap: flares out 0.5 mm at 45 degrees, a 0.4 mm edge, then a low hipped top up against the upper stage.
    o, e, rise = g(0.5, H), g(0.4, H), g(1.5, H)
    pts = []
    for su in (-1, 1):
        for t in (t_in, out):
            pts.append(P(u0 + su * w2, t, z_c0))
        for t in (t_in, out + o):
            pts += [P(u0 + su * (w2 + o), t, z_c0 + o), P(u0 + su * (w2 + o), t, z_c0 + o + e)]
        pts.append(P(u0 + su * (w2 + o - rise), t_in, z_c0 + o + e + rise))
    cap = M.hull_points(pts)
    # The stone band at the ledge, round the three outer sides (45-degree chamfer under it).
    zl, zf = d["z_ledge"], d["z_fascia"]
    b = g(0.4, H)
    bpts = []
    for su in (-1, 1):
        bpts += [P(u0 + su * w2, t_in, zl - b), P(u0 + su * w2, out, zl - b)]
        bpts += [P(u0 + su * (w2 + b), t_in, zl), P(u0 + su * (w2 + b), out + b, zl)]
        bpts += [P(u0 + su * (w2 + b), t_in, zf), P(u0 + su * (w2 + b), out + b, zf)]
    band = M.hull_points(bpts)

    # Hollow inside, walls as thick as the tower's; a 45-degree floor at the foot and a pointed roof.
    wi = w2 - WALL
    z_roof = z_c0 - WALL - wi
    hol = rect(wi, au - a, out - WALL, d["foot"] * -1 + FLOOR, z_roof + 0.01)
    hol = hol.trim_by_plane([-N[0] * s2, -N[1] * s2, s2], -a * s2 + WALL)     # z - t >= WALL * sqrt(2)
    roof = M.hull_points([P(u0 + su * wi, t, z_roof) for su in (-1, 1) for t in (au - a, out - WALL)] +
                         [P(u0, t, z_roof + wi) for t in (au - a, out - WALL)])
    hollow = hol + roof

    # Cut into it: brick courses on its outer faces (outside the tower only), three slits up the back (to a 0.45 mm
    # skin, so they glow), and little blind arches under the cap on the back and both sides.
    cuts, panes = [], []
    if courses:
        pitch, gh, gd = 1.2, 0.24, 0.25
        rings, z = [], 0.6
        while z < z_c0 - g(1.0, H):
            rings.append(rect(w2 + 1, t_in - 1, out + 1, z, z + gh) - rect(w2 - gd, t_in - 2, out - gd, z - 1, z + gh + 1))
            z += pitch
        grooves = M.batch_boolean(rings, m3d.OpType.Add)
        grooves = grooves - oct_prism(a + 0.05, -10, d["z_up"]) - oct_prism(au + 0.1, -10, H)
        cuts.append(grooves)
    for zc in PIER["slits"]:
        sl = arched(g(1.2, H), g(zc - 1.75, H), g(zc + 1.75, H), u0)
        cuts.append(on_face(sl, k, a + out, -WIN_DEPTH, 1.0))
        panes.append(on_face(sl, k, a + out, -WIN_DEPTH, -WIN_DEPTH + 0.05))
    zn0, zn1 = z_c0 - g(3.4, H), z_c0 - g(0.9, H)
    for du in (-0.22, 0.22):
        cuts.append(on_face(arched(g(1.6, H), zn0, zn1, u0 + du * 2 * w2), k, a + out, -0.3, 1.0))
    # Side faces: x = const planes, seen as faces -2 (normal +x) and 2 (normal -x) at their distance from the axis.
    for side in (-1, 1):
        xs = P(u0 + side * w2, 0, 0)[0]
        ks = -2 if xs > 0 else 2
        Ns, Ts = face_frame(ks)
        for f in (0.3, 0.72):
            y = a + au - a + f * (out - (au - a))
            us = y * Ts[1]
            cuts.append(on_face(arched(g(1.6, H), zn0, zn1, us), ks, abs(xs), -0.3, 1.0))
    keepout = rect(w2 + 0.3, t_in, out + 0.3, 0.0, z_c0 + 1)
    return dict(solid=solid + cap, hollow=hollow, cut=M.batch_boolean(cuts, m3d.OpType.Add),
                stone=band + cap, panes=M.batch_boolean(panes, m3d.OpType.Add), keepout=keepout)


def railing(d: dict, H: float) -> M:
    """Today's railing round the ledge (added since 2005): posts, top and bottom rails and thin bars. For the picture;
    bars this thin would not print."""
    a = d["a"] + g(0.4, H) - g(0.5, H)
    z0, h = d["z_fascia"], g(8.5, H)
    t = g(0.5, H)
    rails = [(octagon(a) - octagon(a - t)).extrude(t).translate([0, 0, z0 + zz]) for zz in (g(0.6, H), h - t)]
    bars = []
    s = 2 * a * T8
    for k in range(8):
        n = int(s / g(1.0, H))
        for i in range(n + 1):
            u = -s / 2 + s * i / n
            w = g(0.5, H) if i in (0, n) else g(0.22, H)
            bars.append(on_face(CS.square([w, h]).translate([u - w / 2, z0]), k, a, -t, 0.0))
    return M.batch_boolean(rails + bars, m3d.OpType.Add)


# ----------------------------------------------------------------------------------------------------- the stand

def glow_window(d: dict) -> M:
    """The round hollow over the light, up to the top skin (before the tube and ribs are left standing in it). It
    starts just inside the light's pocket (the light rests on a GLOW['ledge'] ring), rises straight past the name's
    height (the gold letters keep at least 1.6 mm of white behind them), then widens at 45 degrees to the full circle:
    upside down, as it prints, that is a roof narrowing at 45 degrees, so no supports."""
    h, R = STAND["h"], GLOW["r"]
    z0, z1 = PUCK["h"] + 0.6, h - GLOW["skin"]
    r0 = PUCK["d"] / 2 + POCKET_GAP - GLOW["ledge"]
    zf = GLOW["flare_from"]
    straight = M.cylinder(zf - z0 + 0.01, r0, r0, 160).translate([0, 0, z0])
    cone = M.cylinder(z1 - zf, r0, r0 + (z1 - zf), 160).translate([0, 0, zf]) ^ \
        M.cylinder(z1 - zf, R, R, 160).translate([0, 0, zf])
    return straight + cone


def glow_hollow(d: dict) -> M:
    """The hollow less the octagonal tube round the socket and the ribs (one behind each face of the socket) that tie
    the tube to the rest of the stand all the way up (Allen found the Taipei tube held by the skin alone "unstable",
    and asked for this one to be strong)."""
    win = glow_window(d)
    b = win.bounding_box()
    tube = oct_prism(d["a"] + SOCKET["gap"] + GLOW["tube"], b[2] - 1, b[5] + 1)
    L = 2 * GLOW["r"] + 6
    bars = M.batch_boolean([M.cube([L, GLOW["rib"], b[5] - b[2] + 2], True).rotate([0, 0, ang])
                            for ang in GLOW["rib_angles"]], m3d.OpType.Add).translate([0, 0, (b[2] + b[5]) / 2])
    return win - tube - bars


def glow_lit(d: dict) -> M:
    """The part of the top skin that glows (over the hollow, between the ribs), for the lit pictures."""
    h = STAND["h"]
    ring = glow_hollow(d).slice(h - GLOW["skin"] - 0.05)
    return ring.extrude(GLOW["skin"] + 0.02).translate([0, 0, h - GLOW["skin"] - 0.01])


def stand(d: dict, name: str, back: str = "", left: str = "", right: str = "") -> tuple[M, M]:
    """(stand, letters), the stand's bottom at z 0, top at STAND['h']; the tower's ground is the stand's top. `name` on
    the front face, `back` on the back face, `left` and `right` on the sides (as seen from the front), any of them may be
    empty; all inlaid gold (one part), all at one letter height."""
    import taipei101_gift_box as G
    W, h, e = STAND["w"], STAND["h"], STAND["edge"]
    a, gap, ch = d["a"], SOCKET["gap"], SOCKET["chamfer"]
    block = CS.square([W, W], True).extrude(h - e) + \
        CS.square([W, W], True).extrude(e, scale_top=((W - 2 * e) / W,) * 2).translate([0, 0, h - e])
    # Socket: straight down from the top, then a 45-degree seat that the tower's chamfered foot rests on, then the
    # opening the light shines up through (the tower's own inside).
    z_seat = h - SOCKET["depth"]
    ai = a - WALL
    socket = oct_prism(a + gap, z_seat, h + 1) + oct_prism(ai, z_seat - (a + gap - ai), z_seat, a + gap)
    opening = oct_prism(ai, 0, z_seat)
    # Crush ribs, one on each socket wall, shaped as on the Taipei 101 stand (whose test ring Allen fitted): full height
    # from the seat, fading back into the wall over the last RIBS['ramp'] mm under the mouth, sunk 0.1 mm into the wall.
    # (They used to fade all the way from the seat, so only their lowest 1.4 mm bit; Allen, 2026-12-05: "the same as
    # taipei 101".)
    ribs = []
    si = SOCKET["gap"] + RIBS["bite"]
    prof = lambda s: CS([[(-RIBS["base"] / 2, -0.1), (RIBS["base"] / 2, -0.1), (RIBS["tip"] / 2, s), (-RIBS["tip"] / 2, s)]])
    z1, ramp = h - 0.7, RIBS["ramp"]
    for k in range(8):
        # (u, depth into the socket) extruded up the wall
        r = prof(si).extrude(z1 - ramp - z_seat).translate([0, 0, z_seat]) + \
            M.batch_hull([prof(si).extrude(0.01).translate([0, 0, z1 - ramp - 0.01]),
                          prof(-0.05).extrude(0.01).translate([0, 0, z1 - 0.01])])
        N, T = face_frame(k)
        mat = np.array([[T[0], -N[0], 0.0, (a + gap) * N[0]], [T[1], -N[1], 0.0, (a + gap) * N[1]], [0.0, 0.0, 1.0, 0.0]])
        ribs.append(r.transform(mat))
    # The light: a pocket from below, face up under the opening; the cable out the back along the bottom.
    pd, pdepth = PUCK["d"] + 2 * POCKET_GAP, PUCK["h"] + 0.6
    pocket = M.cylinder(pdepth, pd / 2, pd / 2, 128)
    slot = M.cube([5.0, W, 4.0]).translate([-2.5, 0, 0])
    body = block - glow_hollow(d) - socket - opening - pocket - slot
    body = body + M.batch_boolean(ribs, m3d.OpType.Add) - pocket
    # The name on the front face, the motto on the back (Allen, 2026-12-05: "one side front says Cranbrook 2006, the
    # back says Keep Aiming High"), a friend's name on the right side (2026-12-07, "Names would be nice"; the left side
    # stays blank unless asked: Allen dropped "20 YEARS"): all
    # at one letter height, the longest line shrunk to fit and the others to match (one name is not bigger than the
    # rest). Inlaid flush: the stand prints upside down, so raised letters' tops would print first, in mid-air (raised
    # letters came out blobby and lost the T and A on Allen's Taipei stands, 2026-12-04).
    import taipei101_lamp as TL
    lines = [(words, k) for words, k in ((name, 0), (back, 4), (left, 2), (right, 6)) if words]
    fit = W - 16
    widths = [G.text_cs(words, STAND["name_h"]).bounds() for words, _ in lines]
    scale = min([1.0] + [fit / (b[2] - b[0]) for b in widths])
    txt = []
    for words, k in lines:
        letters = G.text_cs(words, STAND["name_h"]).scale([scale, scale])
        nb = letters.bounds()
        letters = letters.translate([-(nb[0] + nb[2]) / 2, (h - e) / 2 - (nb[1] + nb[3]) / 2])
        txt.append(face_solid(TL.relief(letters, STAND["name_sink"], STAND["name_proud"]), k, W / 2))
    txt = M.batch_boolean(txt, m3d.OpType.Add)
    body = body - txt
    return body, txt


# ----------------------------------------------------------------------------------------------------- pictures

COLORS = {
    "brick": ("#8E472B", False), "stone": ("#DDD5C3", False), "patina": ("#6A9E8B", False),
    "newcopper": ("#5E4430", True), "plaque": ("#34322C", False), "glass": ("#2E353C", False),
    "railing": ("#1B1B1B", False), "standwhite": ("#ECE9E3", False), "letters": ("#C9A24A", True),
    "glowbrick": ("#E07A3E", False), "glowwin": ("#FFE3B0", False), "darkstand": ("#3A3B3E", False),
    "darkdome": ("#2F4A43", False), "darkstone": ("#6D665B", False),
}


def place(parts: dict, d: dict) -> dict:
    """The tower on the stand: its ground at the stand's top."""
    return {k: v.translate([0, 0, STAND["h"]]) for k, v in parts.items()}


# ----------------------------------------------------------------------------------------------------- print file

# Allen picked one filament that glows, white or clear (2026-12-04, "Do A"): the tower is one solid.
TOWER_FILAMENT, STAND_FILAMENT, GOLD_FILAMENT = 1, 2, 9     # his project: 1 and 2 white, 9 gold Silk+
GLOW_TOP_FILAMENT = 2    # the stand's top 1 mm: white like the base by default; it stays white if the base changes
TOWER_SETTINGS = {"layer_height": "0.12", "brim_type": "outer_only", "brim_width": "8",   # 196 mm tall on 47 mm
                  # The Taipei tower's lesson: in clear filament infill in the thick spots shows through; 8 walls
                  # fill them (the ledge's inside step, the dome) with wall lines instead.
                  "wall_loops": "8", "wall_generator": "arachne", "seam_position": "back"}   # the plain back faces
STAND_SETTINGS = {"layer_height": "0.16", "wall_generator": "arachne"}


def print_parts(parts: dict, st: M, txt: M) -> dict[str, M]:
    """As printed on a 256 mm bed: the tower standing (its hidden foot on the plate, front toward the front of the bed);
    the stand upside down (top on the plate: the socket, the seat and the light's pocket then all print without
    supports), name still toward the front, clear of the prime tower spot in Allen's project (x 138, y 182)."""
    tower = M.batch_boolean(list(parts.values()), m3d.OpType.Add)
    b = tower.bounding_box()
    tower = tower.translate([128 - (b[0] + b[3]) / 2, 120 - (b[1] + b[4]) / 2, -b[2]])
    flip = lambda m: m.rotate([0, 180, 0])
    sb = flip(st + txt).bounding_box()
    shift = [128 - (sb[0] + sb[3]) / 2, 100 - (sb[1] + sb[4]) / 2, -sb[2]]
    # The stand as three parts, so each can take its own color (Allen, 2026-12-05: "make it easy so I can change the
    # color of the text and the base separately ... I may change it into the school color"): the base, its top 1 mm
    # (the skin the light glows through: keep it white), and the words. As on the Taipei 101 stand's glow-top.
    W, h, skin = STAND["w"], STAND["h"], GLOW["skin"]
    slab = M.cube([W + 2, W + 2, skin + 1], True).translate([0, 0, h - skin + (skin + 1) / 2])
    return dict(tower=tower, base=flip(st - slab).translate(shift), glow_top=flip(st ^ slab).translate(shift),
                words=flip(txt).translate(shift))


def write_print_file(pp: dict[str, M], out: Path, template: Path | None, stem: str = "cranbrook-lamp-2-plates") -> Path:
    import bambu_project as BP
    objects = [dict(name="cranbrook-tower", plate=1, settings=TOWER_SETTINGS, parts=[("tower", pp["tower"], TOWER_FILAMENT)]),
               dict(name="cranbrook-stand", plate=2, settings=STAND_SETTINGS,
                    parts=[("glow-top", pp["glow_top"], GLOW_TOP_FILAMENT), ("base", pp["base"], STAND_FILAMENT),
                           ("words", pp["words"], GOLD_FILAMENT)])]
    path = BP.write_project(objects, ["tower", "stand"], out / f"{stem}.3mf", template)
    import taipei101_allen_file as A
    A.check(path, pp, plates={"tower": 1, "base": 2, "glow_top": 2, "words": 2})
    return path


def write_notes(out: Path, pp: dict, checks: dict, template: Path | None, name: str, back: str,
                friend_files: list | None = None, left: str = "") -> None:
    import bambu_project as BP
    fil = BP.filament_names(template) if template else []
    fname = lambda n: next((x.split(": ", 1)[1] for x in fil if x.startswith(f"{n}: ")), f"filament {n}")
    tb, sb = pp["tower"].bounding_box(), (pp["base"] + pp["glow_top"]).bounding_box()
    tg = pp["tower"].volume() / 1000 * 1.24
    open_how = ("**File > Open Project**, pick `cranbrook-lamp-2-plates.3mf` (it carries your X2D settings and filament "
                "list from the Taipei 101 stand file)." if template else
                "**File > Import > Import 3MF/STL/STEP/SVG/OBJ/AMF...**, pick `cranbrook-lamp-2-plates.3mf`.")
    friends = ""
    if friend_files:
        rows = "\n".join(f"- **{f}**: `{fn}`" for f, fn in friend_files)
        friends = f"""
## One lamp per friend

Each friend has a file of their own: the same tower, and a stand with their name on its right side (as you face the
front){f" and {left} on its left side" if left else ""}, in gold like the other words, at the same letter height.
Open each one the same way and print both plates.

{rows}

The plain `cranbrook-lamp-2-plates.3mf` has no names on the sides.
"""
    text = f"""# Cranbrook tower lamp: print notes

Open it: {open_how} One file, two plates.
{friends}

## Plate 1: the tower

- **Filament {TOWER_FILAMENT}**: **white PLA** (Allen, 2026-12-07, after the Cathedral lit up: the windows glow brighter
  than the walls, and switched off it looks like an architect's model). One filament, no color changes.
- The tower is open underneath (its hidden floor is a {FLOOR_RING:.0f} mm ring with an opening about 33 mm across), so
  the light shines straight in, like the Cathedral's. It stands on that ring ({checks['tower_first']:.0f} mm2) plus the brim.
- Standing up, {tb[5] - tb[2]:.0f} mm tall, {tb[3] - tb[0]:.0f} x {tb[4] - tb[1]:.0f} mm. **No supports.**
- Set on the object already (check under **Objects**, right-click the tower, or its settings icon):
  layer height **0.12 mm**, **Wall loops 8**, wall generator **Arachne**, **Seam position Back**,
  **Brim type Outer brim only**, **Brim width 8 mm** (tall and narrow). If any of these show different, set them by hand.
- About {tg:.0f} g of plastic at most (solid); about 3 h 40 min in PrusaSlicer here with Bambu-like speeds (Bambu
  Studio's time is the real one).
- Checked here: one solid, closed; nothing starts in mid-air or on a layer thinner than a line;
  {checks['tower_over']:.1f} mm2 hangs out past 60 degrees
  (not counting ledges under 0.4 mm: the undersides of the window bars, the plaque's text lines and the brick grooves).

## Plate 2: the stand

- Three parts, each its own color: **base** and **glow-top** (its top 1 mm) on **filament {STAND_FILAMENT}**
  ({fname(STAND_FILAMENT)}), **words** on **filament {GOLD_FILAMENT}** ({fname(GOLD_FILAMENT)}), inlaid flush:
  {name} on the front{f', {back} on the back' if back else ''}. To change a color, see below.
- Prints **upside down** (its top on the plate), so the socket, the seat, the light's pocket and the round hollow over
  the light need no supports.
- The top is a 1 mm skin over that hollow, so a ring glows round the tower (like your Taipei 101 stand). The socket
  is a 2 mm wall held by eight 3 mm ribs (the thin dark lines in the glow), one behind every face.
  {sb[3] - sb[0]:.0f} x {sb[4] - sb[1]:.0f} x {sb[5] - sb[2]:.0f} mm.
- Set on the object: layer height **0.16 mm**, **Arachne**. The gold letters are on the front{' and back' if back else ''}, so the
  printer swaps filament on the layers that have letters (like your Taipei stand).
- The letters are inlaid 6 mm deep (gold right into the wall), flush with the sides: nothing sticks out, so nothing prints over air (raised
  letters came out blobby and lost the T and A on your Taipei stands). Arachne is set on the stand for the thin
  strokes.
- Checked here: {checks['stand_islands']} spots in mid-air, none on a layer thinner than a line,
  {checks['stand_over']:.1f} mm2 hanging past 60 degrees. About 1 h 45 min in PrusaSlicer here.

## Changing the colors (a school color, for example)

Each part of the stand takes its own filament, so the base and the words can change separately:

1. In the **Objects** list on the left, click the little arrow beside **cranbrook-stand**: it opens into
   **glow-top**, **base** and **words**.
2. Each row has a small numbered filament box at its right. Click it on **base** and pick the spool you want
   (say, the school color). Do the same on **words** for the letters.
3. Leave **glow-top** white: it is the 1 mm top that the light shines through, so it makes the glowing ring round
   the tower. With a dark base only that ring glows; with a white base the whole stand glows softly.

Change the part, not the filament's own color in the list on the left: base and glow-top share filament
{STAND_FILAMENT}, so changing that would change both.

## Putting it together

1. Push the light into the pocket under the stand, **face up**, its cable along the slot to the back.
2. Turn the tower so the **plaque faces the front** (the side with the name) and push it into the socket on top.
   Its hidden foot goes 8 mm in, as deep as the Taipei 101's.
   Eight small ridges inside the socket grip it. If it is too tight, shave the ridges with a hobby knife;
   if loose, a drop of glue. The gap and ribs are the ones your Taipei 101 tower fitted (its test rings); this
   octagonal socket itself is untested.
3. Switch on. The windows are thinner (0.45 mm, one printed line, like the Cathedral's) than the walls (1.2 mm), so
   they glow brighter, and the ring round the tower glows through the stand's 1 mm top.

Not tested: the socket fit, how bright it looks (depends on the filament), and how stiff the ribbed socket feels.
"""
    (out / "PRINT_NOTES.md").write_text(text)



def main() -> None:
    ap = argparse.ArgumentParser(description="Cranbrook tower lamp: mock-up")
    ap.add_argument("--height", type=float, default=H_REF, help="tower height above the stand, mm")
    ap.add_argument("--name", default="CRANBROOK 2006", help="the words on the stand's front")
    ap.add_argument("--back", default="KEEP AIMING HIGH", help="the words on the stand's back ('' for none)")
    ap.add_argument("--for", dest="friends", nargs="*", default=[],
                    help="one lamp per name: the name on the stand's right side, a print file each")
    ap.add_argument("--left", default="", help="words for the left side of a --for stand (Allen, 2026-12-07: none)")
    ap.add_argument("--no-courses", action="store_true")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "cranbrook-tower-lamp")
    ap.add_argument("--template", type=Path, help="a project Allen saved in Bambu Studio (his X2D settings and filaments)")
    ap.add_argument("--no-print-file", action="store_true", help="pictures only")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    import turkey_scepter as TS
    TS.COLORS.update(COLORS)
    up = lambda m: m.rotate([-90, 0, 0])
    for look in ("2005", "today"):
        parts, extra = tower(args.height, look, not args.no_courses)
        d = extra["dims"]
        for k, v in parts.items():
            assert v.status() == m3d.Error.NoError and not v.is_empty(), k
        st, txt = stand(d, args.name, args.back)
        tw = place(parts, d)
        panes = extra["panes"].translate([0, 0, STAND["h"]])
        dome_col = "patina" if look == "2005" else "newcopper"
        scene = {"stand": (up(st), "standwhite"), "name": (up(txt), "letters"), "body": (up(tw["body"]), "brick"),
                 "stone": (up(tw["stone"]), "stone"), "dome": (up(tw["dome"]), dome_col),
                 "plaque": (up(tw["plaque"]), "plaque"), "panes": (up(panes), "glass")}
        if "railing" in tw:
            scene["railing"] = (up(tw["railing"]), "railing")
        TS.to_glb(scene, args.out / f"mockup-{look}.glb")
        if look == "2005":
            lit = glow_lit(d)
            night = {"stand": (up(st - lit), "darkstand"), "ring": (up(st ^ lit), "glowwin"),
                     "name": (up(txt), "letters"), "body": (up(tw["body"]), "glowbrick"),
                     "stone": (up(tw["stone"]), "darkstone"), "dome": (up(tw["dome"]), "darkdome"),
                     "plaque": (up(tw["plaque"]), "plaque"), "panes": (up(panes), "glowwin")}
            TS.to_glb(night, args.out / "mockup-night.glb")
            b = M.batch_boolean(list(parts.values()), m3d.OpType.Add).bounding_box()
            vol = sum(v.volume() for v in parts.values())
            print(f"tower {b[3] - b[0]:.1f} x {b[4] - b[1]:.1f} mm, {b[5] - b[2]:.1f} mm tall "
                  f"({d['foot']:.2f} mm of it in the stand); {vol / 1000:.1f} cm3 "
                  f"(about {vol / 1000 * 1.24:.0f} g of PLA); stand {STAND['w']:.0f} x {STAND['w']:.0f} x {STAND['h']:.0f} mm, "
                  f"{st.volume() / 1000:.1f} cm3")
            for k, v in parts.items():
                print(f"  {k}: {v.volume():.0f} mm3, genus {v.genus()}")
            clash = (M.batch_boolean(list(tw.values()), m3d.OpType.Add) ^ st).volume()
            print(f"tower and stand overlap: {clash:.3f} mm3 (the crush ribs bite in by design)")
            ring = glow_lit(d).slice(STAND["h"] - 0.5).area()
            gap_txt = txt.min_gap(glow_window(d), 5.0)
            print(f"glowing ring round the tower: {ring:.0f} mm2 (between the ribs); gold letters to the hollow: "
                  f"{gap_txt:.2f} mm of white")
            assert gap_txt >= 1.6, gap_txt
    if not args.no_print_file:
        import taipei101_gift_box as G
        parts, extra = tower(args.height, "2005", not args.no_courses)
        st, txt = stand(extra["dims"], args.name, args.back)
        pp = print_parts(parts, st, txt)
        # One solid (a closed room inside would come back as a second, inside-out shell).
        tw = [p for p in pp["tower"].decompose() if p.volume() > 0]
        assert len(tw) == 1, f"the tower is {len(tw)} pieces"
        isl, over = G.support_check(pp["tower"], step=0.12)
        stand_all = pp["base"] + pp["glow_top"] + pp["words"]
        sisl, sover = G.support_check(stand_all, step=0.16)
        # Spots over layers thinner than a printed line (Bambu Studio's "floating regions"; the Cathedral base's lesson).
        tthin = G.thin_starts(pp["tower"], first=0.2, step=0.12)
        sthin = G.thin_starts(stand_all, first=0.2, step=0.16)
        first = pp["tower"].slice(0.1).area()
        print(f"tower: genus {pp['tower'].genus()}, islands {isl}, thin starts {tthin}, past 60 degrees {over:.1f} mm2, "
              f"first layer {first:.0f} mm2; stand: islands {sisl}, thin starts {sthin}, past 60 degrees {sover:.1f} mm2")
        assert not isl and not sisl and not tthin and not sthin
        checks = dict(tower_over=over, stand_islands=len(sisl), stand_over=sover, tower_first=first)
        path = write_print_file(pp, args.out, args.template)
        print("wrote", path)
        # A lamp for each friend: the same tower, the stand with their name on its right side (Allen, 2026-12-07).
        friend_files = []
        for friend in args.friends:
            fst, ftxt = stand(extra["dims"], args.name, args.back, args.left, friend)
            fpp = print_parts(parts, fst, ftxt)
            fall = fpp["base"] + fpp["glow_top"] + fpp["words"]
            fisl, _ = G.support_check(fall, step=0.16)
            fthin = G.thin_starts(fall, first=0.2, step=0.16)
            gap = ftxt.min_gap(glow_window(extra["dims"]), 5.0)
            assert not fisl and not fthin and gap >= 1.6, (friend, fisl, fthin, gap)
            slug = "-".join("".join(ch for ch in w.lower() if ch.isalnum()) for w in friend.split())
            fpath = write_print_file(fpp, args.out, args.template, stem=f"cranbrook-lamp-{slug}")
            friend_files.append((friend, fpath.name))
            print(f"wrote {fpath} ({friend}: islands {fisl}, thin starts {fthin}, {gap:.2f} mm of white behind the gold)")
        write_notes(args.out, pp, checks, args.template, args.name, args.back, friend_files, args.left)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
