#!/usr/bin/env python3
"""Battle discs: a plug test plate, printed exactly as the cat tops print, before a whole set.

Allen, 2026-12-13: "I am worried about printing another plate of the topper set and it wont fit, since the test plug
fits but the topper didnt for some reason". The fit tiles printed tile-down, plug up; the tops print upright, plug-down,
on supports. So these are small round tops (a 26 mm cap, 1.6 mm thick like the flat cats, the top edge rounded 0.6 mm)
with the cat tops' own plug, supports and settings (`cat_tops_3d.SUPPORTS`, also as the file's Global settings), each
with its letter engraved on top:

    A  11.85 mm, 2.5 mm long   the plug of the tops he printed (a few loose): the control
    B  11.85 mm, 3.2 mm long   the new tops' plug (reaches the hole's tighter band end)
    C  11.88 mm, 3.2 mm long   B a little fatter
    D  11.82 mm, 3.2 mm long   B a little thinner

He pushes each into the deck side of his job 3 bases (the way the tops go in) and says which letter holds best; the
tops then get that plug.

    python -I battle-discs/plug_test.py [--template his.3mf]

writes output/battle-discs/plug-test/: battle-discs-plug-test.3mf, one STL per piece, checks.json.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import manifold3d as m3d
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "tools"))
import cat_tops_3d as CT  # noqa: E402
import job2 as J2  # noqa: E402

M, CS = m3d.Manifold, m3d.CrossSection
OUT = HERE.parent / "output" / "battle-discs" / "plug-test"
PIECES = [("A", 11.85, 2.5), ("B", 11.85, 3.2), ("C", 11.88, 3.2), ("D", 11.82, 3.2)]
CAP = 26.0          # across: about a cat-cat (26 x 33 mm)
LETTER = 9.0        # mm tall, engraved J2.DEPTH deep


def piece(letter: str, flats: float, length: float) -> M:
    """As it sits on a base: the cap's underside at z = 0, the plug below, corners on the ports like the tops'."""
    disc = CS.circle(CAP / 2, 180)
    cap = CT.flat_top(disc, disc, 0.0, CT.TOP, CT.EDGE_ROUND)
    plug = J2.plug(flats, -length, J2.PLUG_BURIED).rotate((0, 0, 30))
    marks = J2.id_marks(letter, False, (0.0, 0.0), LETTER)
    return (cap + plug) - M.extrude(marks, 1.0).translate((0, 0, CT.TOP - J2.DEPTH))


def across_flats(mesh: trimesh.Trimesh, z: float) -> float:
    pts = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).vertices[:, :2]
    return min(float(np.ptp(pts @ [np.cos(np.radians(a)), np.sin(np.radians(a))])) for a in (0, 60, 120))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--template", type=Path, help="Allen's Bambu Studio project (his X2D settings)")
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    import bambu_project as BP
    report, objects, boxes = {}, [], []
    fils = CT.filaments(a.template)
    white = CT.nearest_filament((250, 250, 250), fils)
    for k, (letter, flats, length) in enumerate(PIECES):
        s = piece(letter, flats, length).translate((0, 0, length))      # prints plug-down: the plug's end on the plate
        mm = s.to_mesh()
        mesh = trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts))
        mesh.export(a.out / f"{letter}.stl")
        b = s.bounding_box()
        r = {"flats_mm": flats, "length_mm": length, "mass_g": round(s.volume() / 1000 * J2.DENSITY, 2),
             "solids": len(s.decompose()), "watertight": bool(mesh.is_watertight),
             "measured_flats": round(across_flats(mesh, length / 2 + 0.15), 3),
             "height": round(b[5] - b[2], 2), "problems": []}
        if r["solids"] != 1 or not r["watertight"]:
            r["problems"].append("not one closed solid")
        if abs(r["measured_flats"] - flats) > 0.005:
            r["problems"].append(f"plug {r['measured_flats']} across the flats, want {flats}")
        if abs(r["height"] - (length + CT.TOP)) > 0.01:
            r["problems"].append(f"height {r['height']}, want {length + CT.TOP}")
        report[letter] = r
        # a row across the front of the bed, clear of the prime tower (back right)
        x, y = 40 + k * (CAP + 12), 40
        placed = s.translate((x, y, -b[2]))
        boxes.append(placed.bounding_box())
        objects.append(dict(name=f"plug test {letter}", plate=1, settings=CT.SUPPORTS,
                            parts=[(f"plug test {letter}", placed, white)]))
        print(f"{letter}: plug {flats} x {length} mm (measured {r['measured_flats']}), {r['mass_g']} g"
              + ("; " + "; ".join(r["problems"]) if r["problems"] else ""))
    problems = []
    for i, p in enumerate(boxes):
        if p[0] < 5 or p[1] < 5 or p[3] > BP.BED - 5 or p[4] > BP.BED - 5:
            problems.append(f"piece {PIECES[i][0]} near the bed's edge")
        for q in boxes[i + 1:]:
            if max(q[0] - p[3], p[0] - q[3], q[1] - p[4], p[1] - q[4]) < 5:
                problems.append("two pieces under 5 mm apart")
        x, y = J2.WIPE_TOWER
        if max(x - p[3], p[0] - (x + J2.WIPE_TOWER_SIZE), y - p[4], p[1] - (y + J2.WIPE_TOWER_SIZE)) < 5:
            problems.append(f"piece {PIECES[i][0]} near the prime tower")
    meta = {**J2.PROJECT_METADATA, "Title": "Battle discs: plug test"}
    BP.write_project(objects, ["plug test (supports)"], a.out / "battle-discs-plug-test.3mf", a.template,
                     metadata=meta, wipe_tower=[J2.WIPE_TOWER] if a.template else None, project_settings=CT.SUPPORTS)
    report["plate"] = problems
    (a.out / "checks.json").write_text(json.dumps(report, indent=1))
    print("plate:", "; ".join(problems) if problems else "ok")
    bad = [k for k, v in report.items() if k != "plate" and v["problems"]]
    return 1 if bad or problems else 0


if __name__ == "__main__":
    sys.exit(main())
