#!/usr/bin/env python3
"""Flick Clash 彈指之鬥 for MakerWorld: the whole game in one Bambu Studio file, four plates.

Allen, 2026-12-14: "I want to publish it on makerworld. Organize it into 4 plates. One is the top and the other is the
base and there should be a few extra round ones so the numbers match. And the box on the 3rd plate all in one file.
Look at the pictures to figure out which base goes into which character top, and they should be glued."

- Plate 1, one team's cat tops: the seven tops of `cat_tops_3d.py` exactly as handed over (two colours, outline and
  fill; upright, plug down, on supports).
- Plate 2, one team's bases: seven of the final bases (job 3's), each named after its cat and laid out like the tops on
  plate 1. From his photo of the finished set (2026-12-13): cat-cat, shield cat, princess cat and mermaid cat on round
  bases (so four round), unicorn cat on the hexagon, fairy cat on the flower, wizard cat on the star.
- Plate 3, the storage box with its divider; plate 4 its lid with the name and the two cat-cats inlaid. Our own box
  (`own_box.py`, drawn to look like his printed one: Allen, 2026-12-14, worried about sharing the customizer box's
  licence: "ok design it so it looks similar enough that I dont need to print another box"); `--box <his file>` puts
  his customizer box (`box_lid.py`) there instead, for his own use only. Box and lid apart: the box prints in one colour
  with no prime tower. No supports on plates 2 to 4: our lid prints face down (Allen, 2026-12-16: "I want to do the box
  without support"); his customizer lid, with `--box`, prints tongue down on supports.

Plates 1 and 2 make one team: print them once per team. Bambu Studio puts four plates in a 2 x 2 grid, so the file is
two 2-plate projects (tops and bases; box and lid) merged (`bambu_project.merge_projects`). The page text is
`docs/makerworld/flick-clash.txt`; `tools/makerworld_pack.py --model flick-clash` copies this file with the page title
and print profile filled in, plus the pictures, into `output/makerworld-flick-clash/`.

    python battle-discs/makerworld_set.py --template <his X2D project> [--cutouts output/battle-discs/cat-tops]

writes output/battle-discs/makerworld/: `flick-clash.3mf`, the pictures (`teams.png`: two teams facing each other,
`which-base.png`: each cat over its base, `box.png`: the box with its lid slid half open) and checks.json.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
import zipfile
from pathlib import Path

import manifold3d as m3d

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))
import bambu_project as BP  # noqa: E402
import box_lid as BL  # noqa: E402
import own_box as OB  # noqa: E402
import cat_tops_3d as CT  # noqa: E402
import job2 as J2  # noqa: E402

M, CS = m3d.Manifold, m3d.CrossSection
OUT = ROOT / "output" / "battle-discs" / "makerworld"
# Which base each cat stands on (his photo of the finished set, 2026-12-13); four round, so "the numbers match".
BASE_FOR = {"catcat": "R7", "unicorn": "H6", "princess": "R7", "wizard": "S7", "mermaid": "R7", "fairy": "F8",
            "shield": "R7"}
SHAPE = {"R7": "round", "H6": "hexagon", "S7": "star", "F8": "flower"}
PLATES = ["1 - cat tops, one team (supports)", "2 - bases, one team", "3 - storage box", "4 - box lid"]
TITLE = "Flick Clash 彈指之鬥: Battle Disc Game 現代鬥片"
# The base's hexagon hole has its corners at 0 + 60k degrees, the tops' plugs at 30 + 60k (their front is +y).
BASE_TURN = 30.0
TEAM_COLOURS = [(242, 128, 112), (102, 205, 170)]     # coral and mint, the team rings of his concept sheet


def printable_tops(cutouts: Path) -> dict:
    """Each cat's top as it prints (plug end on the plate), as `cat_tops_3d.main` builds it."""
    out = {}
    for key in CT.CATS:
        solid, parts, _ = CT.build(cutouts, key)
        lift = (0, 0, CT.PLUG_LENGTH)
        out[key] = (solid.translate(lift), [(n, c, p.translate(lift)) for n, c, p in parts])
    return out


def bases_plate(template: Path | None, plate: int = 2) -> tuple[list[dict], list[str]]:
    """Seven bases, one per cat, in the tops' rows (unicorn, mermaid, wizard / fairy, princess / cat-cat, shield)."""
    built = dict(CT.final_bases())
    rows = [["unicorn", "mermaid", "wizard"], ["fairy", "princess"], ["catcat", "shield"]]
    boxes = {}
    for k in CT.CATS:
        b = built[BASE_FOR[k]].bounding_box()
        boxes[k] = (b[3] - b[0], b[4] - b[1])
    pos = J2.layout(rows, boxes)
    fill = CT.nearest_filament(CT.TWO_TONE[1][1], CT.filaments(template))
    objects, problems, shadows = [], [], []
    for k in CT.CATS:
        s = built[BASE_FOR[k]].translate((*pos[k], 0))
        name = f"{CT.TITLES[k]} base ({SHAPE[BASE_FOR[k]]})"
        objects.append(dict(name=name, plate=plate, settings=CT.BASE_SETTINGS, parts=[(name, s, fill)]))
        shadows.append((name, s.project()))
        b = s.bounding_box()
        if b[0] < 5 or b[1] < 5 or b[3] > BP.BED - 5 or b[4] > BP.BED - 5:
            problems.append(f"{name} is within 5 mm of the bed's edge")
    for i, (na, a) in enumerate(shadows):
        for nb, b in shadows[i + 1:]:
            if not (a.offset(2.5, m3d.JoinType.Round) ^ b.offset(2.5, m3d.JoinType.Round)).is_empty():
                problems.append(f"{na} and {nb} are under 5 mm apart")
    return objects, problems


def box_plates(box: Path | None, cutouts: Path) -> tuple[list[dict], list[str], dict]:
    """Plate 1 the box with its divider (one colour, no supports), plate 2 the lid with its art, clear of the prime
    tower. Our own box (`own_box.py`: the lid face down, no supports), or his customizer box if `box` is given (his lid
    tongue down, supports under its ledge)."""
    P = OB.lid_parts(cutouts) if box is None else BL.lid_parts(box, cutouts)
    B = P["bodies"]
    lid_print, art_print = (P["print"]["lid"], P["print"]["art"]) if box is None else (P["lid_body"], P["art"])
    lid_settings = BL.BOX_SETTINGS if box is None else BL.LID_SETTINGS
    bb, lb = B["box"].bounding_box(), (lid_print + art_print).bounding_box()
    to_box = (BP.BED / 2 - (bb[0] + bb[3]) / 2, BP.BED / 2 - (bb[1] + bb[4]) / 2, -bb[2])
    to_lid = (90 - (lb[0] + lb[3]) / 2, 150 - (lb[1] + lb[4]) / 2, -lb[2])
    box_m, lid_m, art_m = B["box"].translate(to_box), lid_print.translate(to_lid), art_print.translate(to_lid)
    objects = [dict(name="Flick Clash box", plate=1, settings=BL.BOX_SETTINGS,
                    parts=[("box", box_m, BL.BOX_FILAMENT)]),
               dict(name="Flick Clash lid", plate=2, settings=lid_settings,
                    parts=[("lid", lid_m, BL.BOX_FILAMENT), ("name and cats", art_m, BL.ART_FILAMENT)])]
    problems = OB.checks(P) if box is None else []
    for name, m in (("box", box_m), ("lid", lid_m), ("art", art_m)):
        b = m.bounding_box()
        if m.status() != m3d.Error.NoError or m.is_empty():
            problems.append(f"{name}: not a good solid")
        if b[0] < 5 or b[1] < 5 or b[3] > BP.BED - 5 or b[4] > BP.BED - 5:
            problems.append(f"{name} is within 5 mm of the bed's edge")
    x, y = J2.WIPE_TOWER
    for name, m in (("lid", lid_m),):
        b = m.bounding_box()
        if max(x - b[3], b[0] - (x + J2.WIPE_TOWER_SIZE), y - b[4], b[1] - (y + J2.WIPE_TOWER_SIZE)) < 5:
            problems.append(f"the {name} is near the prime tower's spot")
    if P["info"]["thin_area_mm2"] > 1.0:
        problems.append("lid art: strokes too thin")
    if P["info"]["crowded"]:
        problems.append(f"lid art: pieces closer than 1.5 mm: {P['info']['crowded']}")
    return objects, problems, P


def read_back(path: Path) -> dict:
    """What Bambu Studio will read: each plate's name and objects, each object's parts with their filament."""
    z = zipfile.ZipFile(path)
    cfg = z.read("Metadata/model_settings.config").decode()
    objs = {}
    for o in re.findall(r'<object id="(\d+)">(.*?)</object>', cfg, re.S):
        name = re.search(r'key="name" value="([^"]*)"', o[1]).group(1)
        sets = dict(re.findall(r'<metadata key="([a-z_]+)" value="([^"]*)"/>', o[1].split("<part")[0]))
        parts = [(re.search(r'key="name" value="([^"]*)"', p).group(1), re.search(r'key="extruder" value="([^"]*)"',
                                                                                    p).group(1))
                 for p in re.findall(r"<part .*?</part>", o[1], re.S)]
        objs[o[0]] = dict(name=name, parts=parts, support=sets.get("enable_support"), layer=sets.get("layer_height"))
    plates = []
    for blk in re.findall(r"<plate>(.*?)</plate>", cfg, re.S):
        pname = re.search(r'key="plater_name" value="([^"]*)"', blk).group(1)
        ids = re.findall(r'key="object_id" value="(\d+)"', blk)
        plates.append(dict(name=pname, objects=[objs[i] for i in ids]))
    return dict(plates=plates)


def assembled(key: str, tops: dict, bases: dict) -> list[tuple[str, M]]:
    """A finished piece as it lies on the table: its base band down (turned so the hole meets the plug), its top's
    underside on the deck. Parts named 'base', 'outline', 'fill'."""
    base = bases[BASE_FOR[key]].rotate((0, 0, BASE_TURN)).mirror((0, 0, 1))
    bb = base.bounding_box()
    base = base.translate((0, 0, -bb[2]))
    h = base.bounding_box()[5]
    solid, parts = tops[key]
    up = (0, 0, h - CT.PLUG_LENGTH)
    return [("base", base)] + [(n, p.translate(up)) for n, _, p in parts]


def glb(named: list[tuple[str, tuple, M]], path: Path) -> None:
    CT.to_glb([(n, c, m.rotate((-90, 0, 0))) for n, c, m in named], path)     # the renderer's y is up


def render(glb_path: Path, png: Path, az: float, el: float, w: int, h: int, focus: str = "") -> None:
    import subprocess
    subprocess.run(["node", str(ROOT / "tools/render3d/render.mjs"), str(glb_path), str(png), str(az), str(el), str(w),
                    str(h), focus], check=True, capture_output=True)


def pictures(out: Path, tops: dict, P: dict) -> list[Path]:
    """teams.png (two teams facing each other), which-base.png (each cat lifted over its base, named) and box.png."""
    bases = dict(CT.final_bases())
    colour = lambda n, team: (25, 25, 25) if n == "outline" else (250, 250, 250) if n == "base" else TEAM_COLOURS[team]
    # Two teams facing each other: each in two rows on its side of the table, the far team turned to face the near one.
    order = [["unicorn", "mermaid", "wizard", "fairy"], ["catcat", "princess", "shield"]]
    scene = []
    for team, turn, y0, dy in ((0, 0, -40, -52), (1, 180, 40, 52)):
        for r, row in enumerate(order):
            for i, k in enumerate(row):
                x = (i - (len(row) - 1) / 2) * 58
                for n, m in assembled(k, tops, bases):      # (each mesh its own name: same names overwrite in a GLB)
                    scene.append((f"{n}-{team}-{k}", colour(n, team),
                                  m.rotate((0, 0, turn)).translate((x if team == 0 else -x, y0 + r * dy, 0))))
    pics = []
    glb(scene, out / "teams.glb")
    render(out / "teams.glb", out / "teams.png", -15, 50, 1600, 1200)
    pics.append(out / "teams.png")
    # Each cat over its base, the base below and the top lifted, in one row of seven, with names under them.
    row = ["catcat", "shield", "princess", "mermaid", "unicorn", "fairy", "wizard"]
    singles = []
    for k in row:
        named = [(n, colour(n, 0), m.translate((0, 0, 14 if n != "base" else 0))) for n, m in assembled(k, tops, bases)]
        glb(named, out / f"pair-{k}.glb")
        # (the renderer frames width and height only: a horn pointing away from it needs a frame given)
        render(out / f"pair-{k}.glb", out / f"pair-{k}.png", -20, 28, 900, 760, "-34,-14,34,30")
        singles.append(out / f"pair-{k}.png")
    import subprocess
    caps = [f"{CT.TITLES[k]}: {SHAPE[BASE_FOR[k]]} base" for k in row]
    args = [sys.executable, str(ROOT / "tools/picture_sheet.py"), str(out / "which-base.png"),
            "Which base goes under which cat (glue each top on its base)"]
    for p, c in zip(singles, caps):
        args += [str(p), c]
    subprocess.run(args, check=True, capture_output=True)
    pics.append(out / "which-base.png")
    # The box with its lid slid half open.
    B = P["bodies"]
    box, lid, art = B["box"], P["lid_body"], P["art"]
    bb, lb = box.bounding_box(), lid.bounding_box()
    sh = (bb[0] - lb[0] + 75, bb[1] - lb[1], bb[5] - 3.5 - lb[2])
    white = (236, 233, 226)
    glb([("box", white, box), ("lid", white, lid.translate(sh)), ("art", (30, 30, 30), art.translate(sh))],
        out / "box.glb")
    render(out / "box.glb", out / "box.png", -20, 50, 1400, 1000)
    pics.append(out / "box.png")
    return pics


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--box", type=Path, help="his customizer box file instead of our own box (his use only: not ours "
                    "to share)")
    ap.add_argument("--template", type=Path, required=True, help="his X2D project (four plates need its settings)")
    ap.add_argument("--cutouts", type=Path, default=ROOT / "output" / "battle-discs" / "cat-tops")
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--no-pictures", action="store_true")
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    tops = printable_tops(a.cutouts)
    team, problems = CT.tops_objects(tops, a.template, plate=1)
    for o in team:
        o.pop("key", None), o.pop("plug_at", None)
    base_objs, p2 = bases_plate(a.template, plate=2)
    box_objs, p3, P = box_plates(a.box, a.cutouts)
    problems += p2 + p3
    meta = {**J2.PROJECT_METADATA, "Title": TITLE}
    wipe = [J2.WIPE_TOWER] * 2
    path = a.out / "flick-clash.3mf"
    with tempfile.TemporaryDirectory() as tmp:
        t1, t2 = Path(tmp) / "team.3mf", Path(tmp) / "box.3mf"
        BP.write_project(team + base_objs, PLATES[:2], t1, a.template, metadata=meta, wipe_tower=wipe,
                         project_settings=CT.SUPPORTS)
        BP.write_project(box_objs, PLATES[2:], t2, a.template, metadata=meta, wipe_tower=wipe,
                         project_settings=CT.SUPPORTS)
        BP.merge_projects([t1, t2], path, PLATES)
    back = read_back(path)
    want = [7, 7, 1, 1]
    got = [len(p["objects"]) for p in back["plates"]]
    if got != want:
        problems.append(f"objects per plate {got}, not {want}")
    for p in back["plates"][:1]:
        if any(o["support"] != "1" for o in p["objects"]):
            problems.append("a top without supports")
    for p in back["plates"][1:3 if a.box else 4]:
        if any(o["support"] != "0" for o in p["objects"]):
            problems.append(f"supports on {p['name']}")
    report = dict(file=str(path), plates=back["plates"], problems=problems,
                  bases={CT.TITLES[k]: SHAPE[BASE_FOR[k]] for k in CT.CATS})
    if not a.no_pictures:
        report["pictures"] = [str(p) for p in pictures(a.out, tops, P)]
    (a.out / "checks.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    for p in back["plates"]:
        print(p["name"] + ":", ", ".join(f"{o['name']} {[f for _, f in o['parts']]}" for o in p["objects"]))
    print("problems:", "; ".join(problems) if problems else "none")
    return report


if __name__ == "__main__":
    main()
