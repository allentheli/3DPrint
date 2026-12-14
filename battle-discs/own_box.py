#!/usr/bin/env python3
"""Flick Clash 彈指之鬥: our own storage box and lid, for sharing on MakerWorld.

Allen (2026-12-14): "I am thinking whether we should share the box, I am concern about the license on it", then "ok
design it so it looks similar enough that I dont need to print another box". His box came from a MakerWorld
customizer (model 1613400), so it is a remix of someone else's model and may not be shareable. This one is drawn here
from scratch, with our own numbers, to the same outside size and the same look as his printed box, so the photos of
his box still show what people get:

- the box: 120 x 105 x 30 mm outside, 4 mm walls, a 2 mm floor, rounded upright corners, a chamfered bottom edge, a
  2 mm divider across the middle (one team each side), and a dovetail track along the top of the two long walls and
  the closed end; the open end's wall stops below the track so the lid slides in;
- the lid: a dovetail tongue that slides in the track, a 1 mm plate over the whole box, and a 2 mm rim round a recess.
  The art is the lid art `box_lid.py` made for his lid (FLICK CLASH, 彈指之鬥, 現代鬥片 and two cat-cats), inlaid flush
  0.6 mm in the recess floor in a second colour; the recess floor is the same size as his, so the art is the same.

The slide's play is his box's: 0.2 mm a side (measured on his customizer file, which he has printed), so his print is
the test of the fit; ours has 0.2 mm more under the tongue (his has none) and the track's angle is ours. Prints like his: the
box upright with no supports (the track's undercut leans 33 degrees from upright), the lid tongue down with supports
under the plate's ledge.

    python battle-discs/own_box.py [--cutouts output/battle-discs/cat-tops]

writes output/battle-discs/own-box/: box.stl, lid.stl, lid-art.stl, lid.png and checks.json. `makerworld_set.py` puts
the box and lid on plates 3 and 4 of the MakerWorld file.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import manifold3d as m3d
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import box_lid as BL  # noqa: E402

M, CS = m3d.Manifold, m3d.CrossSection
ROUND = m3d.JoinType.Round
OUT = ROOT / "output" / "battle-discs" / "own-box"

LENGTH, WIDTH, HEIGHT = 120.0, 105.0, 30.0   # outside; the lid slides out at the +x end
WALL, FLOOR = 4.0, 2.0
CORNER = 3.0                                 # upright corners rounded
CHAMFER = 2.5                                # bottom edge, 45 degrees
DIVIDER = 2.0                                # across the middle
TONGUE = 3.5                                 # the lid's tongue: this deep into the box
NECK = 1.0                                   # its straight top part, the width of the opening
FLARE = 1.6                                  # how far its bottom reaches under the walls, each side
CLEAR = 0.2                                  # the track is this much bigger than the tongue, each side (his box's play)
CLEAR_DOWN = 0.2                             # and this much deeper
PLATE, RIM_H, RIM_W = 1.0, 2.0, 2.9          # the lid above the box: plate, rim round the recess
DIVIDER_GAP = 0.5                            # the divider stops this far under the tongue
INLAY = BL.INLAY                             # the art, 0.6 mm deep


def rounded_rect(x0, y0, x1, y1, r) -> CS:
    """A rectangle with its corners rounded r (r 0: square)."""
    if r <= 0:
        return CS.square((x1 - x0, y1 - y0)).translate((x0, y0))
    return CS.square((x1 - x0 - 2 * r, y1 - y0 - 2 * r)).translate((x0 + r, y0 + r)).offset(r, ROUND)


def slab(cs: CS, z0: float, z1: float) -> M:
    return M.extrude(cs, z1 - z0).translate((0, 0, z0))


def frustum(lower: CS, z0: float, upper: CS, z1: float) -> M:
    """The hull of two flat shapes at two heights (both convex here)."""
    t = 1e-3
    return M.batch_hull([slab(lower, z0, z0 + t), slab(upper, z1 - t, z1)])


def tongue(grow: float = 0.0, down: float = 0.0, x_end: float = LENGTH) -> M:
    """The lid's tongue as it sits in the box (box coordinates), grown `grow` each side and `down` deeper: the
    track is the tongue grown by the clearance."""
    top = HEIGHT
    neck_z = top - NECK
    bottom = top - TONGUE - down
    flare = FLARE + grow + down * FLARE / (TONGUE - NECK)       # the same slope, carried down
    neck = CS.square((x_end - (WALL - grow), WIDTH - 2 * (WALL - grow))).translate((WALL - grow, WALL - grow))
    foot = CS.square((x_end - (WALL - flare), WIDTH - 2 * (WALL - flare))).translate((WALL - flare, WALL - flare))
    return frustum(foot, bottom, neck, neck_z) + slab(neck, neck_z - 1e-3, top + (0.01 if grow else 0.0))


def box() -> M:
    outline = rounded_rect(0, 0, LENGTH, WIDTH, CORNER)
    shell = slab(outline, CHAMFER, HEIGHT)
    shell += frustum(outline.offset(-CHAMFER, ROUND), 0.0, outline, CHAMFER)
    cavity = slab(rounded_rect(WALL, WALL, LENGTH - WALL, WIDTH - WALL, 1.0), FLOOR, HEIGHT + 1)
    track = tongue(CLEAR, CLEAR_DOWN, x_end=LENGTH + 5)
    # the open end: its wall stops at the track's floor, so the tongue slides over it
    track += slab(CS.square((WALL + 1, WIDTH - 2 * WALL)).translate((LENGTH - WALL - 0.5, WALL)),
                  HEIGHT - TONGUE - CLEAR_DOWN, HEIGHT + 1)
    divider = slab(CS.square((DIVIDER, WIDTH - 2 * WALL + 0.2)).translate(((LENGTH - DIVIDER) / 2, WALL - 0.1)),
                   FLOOR - 0.1, HEIGHT - TONGUE - CLEAR_DOWN - DIVIDER_GAP)
    return (shell - cavity - track) + divider


def lid() -> tuple[M, CS, float]:
    """The lid as it sits on the box (box coordinates), its recess floor's shape and height."""
    outline = rounded_rect(0, 0, LENGTH, WIDTH, CORNER)
    floor_z = HEIGHT + PLATE
    plate = slab(outline, HEIGHT, floor_z)
    floor = rounded_rect(RIM_W, RIM_W, LENGTH - RIM_W, WIDTH - RIM_W, max(CORNER - RIM_W, 0.5))
    rim = slab(outline - floor, floor_z - 1e-3, floor_z + RIM_H)
    return tongue() + plate + rim, floor, floor_z


def lid_parts(cutouts: Path) -> dict:
    """The same keys as `box_lid.lid_parts`, for `makerworld_set.py`: the box, the lid with the art pocketed out
    (`lid_body`) and the art; all as the lid prints (tongue down), the box as it prints (upright)."""
    b = box()
    lid_m, floor, floor_z = lid()
    shape, info = BL.art(floor.offset(-BL.MARGIN, ROUND), BL.cat_outline(cutouts))
    pocket = slab(shape ^ floor.offset(-0.5, ROUND), floor_z - INLAY, floor_z + 0.01)
    down = HEIGHT - TONGUE                                   # tongue end on the plate
    lid_body, art = (lid_m - pocket).translate((0, 0, -down)), (pocket ^ lid_m).translate((0, 0, -down))
    return dict(bodies=dict(box=b), lid=lid_m.translate((0, 0, -down)), lid_body=lid_body, art=art, floor=floor,
                floor_z=floor_z - down, info=info, assembled=dict(box=b, lid=lid_m - pocket, art=pocket ^ lid_m))


def checks(P: dict) -> list[str]:
    """Each part one good solid; the lid in the box touches only where its plate rests on the walls' top; the
    tongue has its clearance; the art is inside the recess; the box's overhangs print without supports."""
    problems = []
    a = P["assembled"]
    for name, m in (("box", a["box"]), ("lid", a["lid"]), ("art", a["art"])):
        if m.status() != m3d.Error.NoError or m.is_empty() or len(m.decompose()) != 1 and name != "art":
            problems.append(f"{name}: not one good solid")
    lid_all = a["lid"] + a["art"]
    clash = (a["box"] ^ lid_all).volume()
    if clash > 1e-3:
        problems.append(f"the lid and the box overlap ({clash:.3f} mm3)")
    # the tongue grown by just under the clearance must still miss the box (the plate rests on the top: left out)
    t = tongue(CLEAR - 0.05) - slab(CS.square((LENGTH + 20, WIDTH + 20)).translate((-10, -10)), HEIGHT - 0.05, HEIGHT + 5)
    if (t ^ a["box"]).volume() > 1e-3:
        problems.append("the tongue has less than its clearance in the track")
    # it slides: the tongue, moved out of the open end 2 mm at a time, meets nothing
    t = tongue()
    if any((t.translate((dx, 0, 0)) ^ a["box"]).volume() > 1e-3 for dx in np.arange(1.0, LENGTH + 1, 2.0)):
        problems.append("the lid cannot slide out")
    # and the dovetail holds it down: lifted 1 mm, the tongue would hit the track's lips
    if (tongue().translate((0, 0, 1.0)) ^ a["box"]).volume() < 1.0:
        problems.append("the lid can lift out of the track")
    floor = P["floor"]
    if (a["art"].project() - floor).area() > 1e-3:
        problems.append("the art reaches past the recess floor")
    if P["info"]["thin_area_mm2"] > 1.0:
        problems.append("lid art: strokes too thin")
    if P["info"]["crowded"]:
        problems.append(f"lid art: pieces closer than 1.5 mm: {P['info']['crowded']}")
    # box overhangs: no downward face steeper than 60 degrees from upright above the plate
    mesh = a["box"].to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]
    f = np.asarray(mesh.tri_verts)
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    area = np.linalg.norm(n, axis=1)
    n = n / np.maximum(area, 1e-12)[:, None]
    zmin = v[f].min(axis=1)[:, 2]
    steep = (n[:, 2] < -np.cos(np.radians(30))) & (zmin > 0.05)        # within 30 degrees of facing straight down
    if area[steep].sum() / 2 > 1.0:
        problems.append(f"box: {area[steep].sum() / 2:.1f} mm2 of overhang needs supports")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cutouts", type=Path, default=ROOT / "output" / "battle-discs" / "cat-tops")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    P = lid_parts(a.cutouts)
    problems = checks(P)
    import trimesh
    for name, m in (("box", P["bodies"]["box"]), ("lid", P["lid_body"]), ("lid-art", P["art"])):
        mm = m.to_mesh()
        trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts)).export(a.out / f"{name}.stl")
    BL.picture(P["lid"], P["art"], P["floor"], a.out / "lid.png")
    density = 1.24e-3
    report = dict(box_g=round(P["bodies"]["box"].volume() * density, 1), lid_g=round(P["lid_body"].volume() * density, 1),
                  art_g=round(P["art"].volume() * density, 2), art=P["info"], problems=problems)
    (a.out / "checks.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    print(f"box {report['box_g']} g, lid {report['lid_g']} g, art {report['art_g']} g at full density")
    print("problems:", "; ".join(problems) if problems else "none")
    return report


if __name__ == "__main__":
    main()
