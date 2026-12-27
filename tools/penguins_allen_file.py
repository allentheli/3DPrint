"""Allen's own penguin file, kept up to date.

Allen put both penguins on one plate in Bambu Studio and picked the colors (2026-12-24, `business-penguin.3mf`; not in
git: a new session asks him to upload it again). This swaps the current shapes into it, so his colors, places, spools and
printer settings stay, and fixes two things:

- Everything prints in PLA (Allen: "it should all be PLA"). A part on a spool of another plastic moves to the PLA spool
  of the nearest color in his list: PETG does not stick to PLA, so a PETG tie or eye would come off.
- Both penguins get the print settings on the object (the pink one had lost them when it was added to his project).
- Each penguin gets its own plate, printed By layer with the prime tower on (his print By object had no tower, and the
  tie came out "all messed up"). One penguin at a time also needs about 100 fewer color changes. `--one-plate` keeps
  his layout.

    python -I tools/penguins_allen_file.py <his .3mf> [--one-plate] [--out output/penguins-smooth-top.3mf]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import manifold3d as m3d
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import business_penguin as P  # noqa: E402
from taipei101_allen_file import BED, PLATE_STRIDE, THUMBNAIL_KEYS, mesh_xml, read_zip, verts, write_zip  # noqa: E402

M = m3d.Manifold


def pla_for(project: dict) -> dict[int, int]:
    """Filament number -> the filament to use: itself if it is PLA, else the PLA spool nearest in color."""
    rgb = [np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) for c in project["filament_colour"]]
    kind = project["filament_type"]
    pla = [i for i, t in enumerate(kind) if t == "PLA"]
    assert pla, "his file has no PLA spool"
    return {i + 1: 1 + (i if i in pla else min(pla, key=lambda j: np.linalg.norm(rgb[i] - rgb[j]))) for i in range(len(kind))}


def splice(files: dict[str, bytes]) -> tuple[dict[str, bytes], list[str]]:
    files, log = dict(files), []
    top = files["3D/3dmodel.model"].decode()
    cfg = files["Metadata/model_settings.config"].decode()
    project = json.loads(files["Metadata/project_settings.config"])
    use = pla_for(project)
    comps = {int(i): (p.lstrip("/"), np.array([float(v) for v in t.split()[9:12]])) for p, i, t in
             re.findall(r'<component p:path="([^"]+)" objectid="(\d+)"[^>]*transform="([^"]+)"', top)}
    for obj in re.findall(r'<object id="\d+">.*?</object>', cfg, re.S):
        who = re.search(r'<metadata key="name" value="(\w+)-penguin"/>', obj).group(1)
        parts, whole = P.build(who)
        printed = {k: P.as_printed(p, P.SIZE / (2 * P.R)) for k, p in parts.items()}
        b = P.as_printed(whole, P.SIZE / (2 * P.R)).bounding_box()
        shift = [128 - (b[0] + b[3]) / 2, 128 - (b[1] + b[4]) / 2, 0]   # as business_penguin.make places it
        new, seen, faces = obj, set(), 0
        for part in re.findall(r'<part id="\d+".*?</part>', obj, re.S):
            pid = int(re.search(r'id="(\d+)"', part).group(1))
            name = re.search(r'key="name" value="([^"]+)"', part).group(1)
            fil = int(re.search(r'key="extruder" value="(\d+)"', part).group(1))
            path, off = comps[pid]
            model = files[path].decode()
            old = re.search(rf'<object id="{pid}".*?</object>', model, re.S).group(0)
            assert "paint_" not in old, f"{who} {name} is painted in his file"
            mine = printed[name].translate(shift)
            # Same frame: what shows on the outside has not moved, only the hidden roots are new.
            v, bb = verts(old) + off, np.array(mine.bounding_box())
            if name in ("hood", "body"):
                was = np.r_[v.min(0), v.max(0)]
                assert np.abs(was - bb).max() < 0.02, (who, name, was, bb)
            mesh, n = mesh_xml(mine, off)
            files[path] = model.replace(old, re.sub(r"<mesh>.*?</mesh>", lambda _: mesh, old, flags=re.S)).encode()
            fixed = re.sub(r'(<mesh_stat face_count=")\d+', rf"\g<1>{n}", part)
            if use[fil] != fil:
                fixed = fixed.replace(f'key="extruder" value="{fil}"', f'key="extruder" value="{use[fil]}"')
                log.append(f"{who} {name}: filament {fil} ({project['filament_type'][fil - 1]}) -> filament {use[fil]} (PLA)")
            new = new.replace(part, fixed)
            seen.add(name)
            faces += n
        assert seen == printed.keys(), (who, seen ^ printed.keys())
        head, rest = new.split("<part ", 1)
        for k, val in P.SETTINGS.items():
            line = f'<metadata key="{k}" value="{val}"/>'
            head, had = re.subn(rf'<metadata key="{k}" value="[^"]*"/>', line, head)
            if not had:
                head = head.replace("<metadata face_count=", line + "\n    <metadata face_count=", 1)
        head = re.sub(r'<metadata face_count="\d+"/>', f'<metadata face_count="{faces}"/>', head)
        cfg = cfg.replace(obj, head + "<part " + rest)
    files["Metadata/model_settings.config"] = cfg.encode()
    return files, log


# The dome's top in thinner layers, only above the last small color, so it adds no color changes (Allen, 2026-12-24:
# "make the top smoother since its a dome?"): Bambu Studio's Height range Modifier, in mm from the plate.
SMOOTH = {"business": (31, 40), "pink": (36, 40)}
SMOOTH_LAYER = 0.08
RANGES = "Metadata/layer_config_ranges.xml"


def smooth_top(files: dict[str, bytes]) -> dict[str, bytes]:
    names = re.findall(r'<object id="\d+">\s*<metadata key="name" value="(\w+)-penguin"/>', files["Metadata/model_settings.config"].decode())
    rows = "".join(f'  <object id="{i + 1}">\n   <range min_z="{SMOOTH[w][0]}" max_z="{SMOOTH[w][1]}">\n'
                   f'    <option opt_key="extruder">0</option>\n    <option opt_key="layer_height">{SMOOTH_LAYER}</option>\n'
                   "   </range>\n  </object>\n" for i, w in enumerate(names))
    return {**files, RANGES: f'<?xml version="1.0" encoding="utf-8"?>\n<objects>\n{rows}</objects>\n'.encode()}


SPOT = (150.0, 115.0)            # the penguin's middle on its plate: in front of his prime tower (125-184 x 163-221)


def two_plates(files: dict[str, bytes]) -> dict[str, bytes]:
    """The business penguin on plate 1, the pink one on plate 2, each in front of the prime tower."""
    files = dict(files)
    top = files["3D/3dmodel.model"].decode()
    cfg = files["Metadata/model_settings.config"].decode()
    ids = {w: int(i) for i, w in re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="(\w+)-penguin"/>', cfg)}
    plate = re.search(r"\s*<plate>.*?</plate>", cfg, re.S).group(0)
    assert cfg.count("<plate>") == 1 and ids.keys() == {"business", "pink"}, ids
    keep = "".join(f"\n    {m}" for m in re.findall(r'<metadata key="[^"]+" value="[^"]*"/>|<metadata key="[^"]+" value="[^"]*" />',
                                                    plate.split("<model_instance>")[0])
                   if not any(f'"{k}"' in m for k in THUMBNAIL_KEYS + ("plater_id", "plater_name", "print_sequence")))
    plates = ""
    for n, who in enumerate(("business", "pink")):
        # Its middle on the bed is 128, 128 before the item's own move (see splice).
        item = re.search(rf'<item objectid="{ids[who]}"[^>]*transform="([^"]+)"', top)
        tr = item.group(1).split()
        tr[9:11] = [f"{SPOT[0] - BED / 2 + n * PLATE_STRIDE:.9g}", f"{SPOT[1] - BED / 2:.9g}"]
        top = top.replace(item.group(0), item.group(0).replace(item.group(1), " ".join(tr)))
        inst = [m for m in re.findall(r"<model_instance>.*?</model_instance>", plate, re.S) if f'"object_id" value="{ids[who]}"' in m]
        plates += (f'\n  <plate>\n    <metadata key="plater_id" value="{n + 1}"/>\n    <metadata key="plater_name" value="{who} penguin"/>'
                   f"{keep}\n    {inst[0]}\n  </plate>")
    files["3D/3dmodel.model"] = top.encode()
    files["Metadata/model_settings.config"] = cfg.replace(plate, plates).encode()
    ps = files["Metadata/project_settings.config"].decode()
    for k in ("wipe_tower_x", "wipe_tower_y"):                      # the tower's place is kept per plate: his spot on both
        ps, n = re.subn(rf'("{k}": \[)(\s*)("[^"]*")(\s*\])', r"\1\2\3,\2\3\4", ps)
        assert n == 1, k
    files["Metadata/project_settings.config"] = ps.encode()
    if "Metadata/filament_sequence.json" in files:
        empty = {"nozzle_sequence": [], "optimal_assignment": [], "sequence": []}
        files["Metadata/filament_sequence.json"] = json.dumps({"plate_1": empty, "plate_2": empty}).encode()
    for n in [n for n in files if re.fullmatch(r"Metadata/(plate|plate_no_light|top|pick)_\d+(_small)?\.(png|json)", n)]:
        del files[n]                                                # old pictures; Bambu Studio makes new ones
    files["_rels/.rels"] = re.sub(r'\s*<Relationship Target="/Metadata/[^"]+\.png"[^>]*/>', "", files["_rels/.rels"].decode()).encode()
    return files


def check(path: Path, plates: int) -> None:
    """Read the file back: every part closed, ours and on PLA, each penguin inside its plate, By layer, tower on."""
    files = read_zip(path)
    top, cfg = files["3D/3dmodel.model"].decode(), files["Metadata/model_settings.config"].decode()
    ps = json.loads(files["Metadata/project_settings.config"])
    assert ps["enable_prime_tower"] == "1" and ps["print_sequence"] == "by layer" and "print_sequence" not in cfg
    assert len(ps["wipe_tower_x"]) == len(ps["wipe_tower_y"]) == plates == cfg.count("<plate>")
    comps = {int(i): (p, np.array([float(v) for v in t.split()[9:12]])) for p, i, t in
             re.findall(r'<component p:path="/([^"]+)" objectid="(\d+)"[^>]*transform="([^"]+)"', top)}
    items = {int(i): np.array([float(v) for v in t.split()[9:12]]) for i, t in re.findall(r'<item objectid="(\d+)"[^>]*transform="([^"]+)"', top)}
    on = {int(o): int(n) for n, body in re.findall(r'<plate>\s*<metadata key="plater_id" value="(\d+)" ?/>(.*?)</plate>', cfg, re.S)
          for o in re.findall(r'"object_id" value="(\d+)"', body)}
    for obj in re.findall(r'<object id="\d+">.*?</object>', cfg, re.S):
        oid, who = int(re.search(r'id="(\d+)"', obj).group(1)), re.search(r'value="(\w+)-penguin"', obj).group(1)
        ours, box, spools = P.build(who)[0], [], set()
        for pid, name, body in re.findall(r'<part id="(\d+)"[^>]*>\s*<metadata key="name" value="([^"]+)"/>(.*?)</part>', obj, re.S):
            o = re.search(rf'<object id="{pid}".*?</object>', files[comps[int(pid)][0]].decode(), re.S).group(0)
            v = verts(o) + comps[int(pid)][1] + items[oid]
            g = m3d.Mesh(v.astype(np.float32), np.array(re.findall(r'v1="(\d+)" v2="(\d+)" v3="(\d+)"', o), np.uint32))
            g.merge()
            m = M(g)
            assert m.status() == m3d.Error.NoError and abs(m.volume() - ours[name].volume()) < 0.5, (who, name, m.status())
            fil = int(re.search(r'"extruder" value="(\d+)"', body).group(1))
            assert ps["filament_type"][fil - 1] == "PLA", (who, name, fil)
            box += [v.min(0), v.max(0)]
            spools.add(fil)
        lo, hi = np.min(box, 0) - [(on[oid] - 1) * PLATE_STRIDE, 0, 0], np.max(box, 0) - [(on[oid] - 1) * PLATE_STRIDE, 0, 0]
        assert lo[0] > 0 and lo[1] > 0 and hi[0] < BED and hi[1] < BED and abs(lo[2]) < 0.01, (who, lo, hi)
        print(f"  {who}: plate {on[oid]}, x {lo[0]:.0f}-{hi[0]:.0f}, y {lo[1]:.0f}-{hi[1]:.0f}, every part closed, PLA filaments {sorted(spools)}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path, help="his file, saved from Bambu Studio")
    ap.add_argument("--one-plate", action="store_true", help="keep his layout, both penguins on one plate")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    a.out = a.out or ROOT / "output" / ("penguins-allen-colors.3mf" if a.one_plate else "penguins-smooth-top.3mf")
    files, log = splice(read_zip(a.project))
    if not a.one_plate:
        files = smooth_top(two_plates(files))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    write_zip(files, a.out)
    check(a.out, 1 if a.one_plate else 2)
    print("\n".join(log) or "every part was on PLA already")
    print("wrote", a.out)


if __name__ == "__main__":
    main()
