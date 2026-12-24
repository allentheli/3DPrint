"""Allen's own penguin file, kept up to date.

Allen put both penguins on one plate in Bambu Studio and picked the colors (2026-12-24, `business-penguin.3mf`; not in
git: a new session asks him to upload it again). This swaps the current shapes into it, so his colors, places, spools and
printer settings stay, and fixes two things:

- Everything prints in PLA (Allen: "it should all be PLA"). A part on a spool of another plastic moves to the PLA spool
  of the nearest color in his list: PETG does not stick to PLA, so a PETG tie or eye would come off.
- Both penguins get the print settings on the object (the pink one had lost them when it was added to his project).

    python -I tools/penguins_allen_file.py <his .3mf> [--out output/penguins-allen-colors.3mf]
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
from taipei101_allen_file import mesh_xml, read_zip, verts, write_zip  # noqa: E402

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


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path, help="his file, saved from Bambu Studio")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "penguins-allen-colors.3mf")
    a = ap.parse_args()
    files, log = splice(read_zip(a.project))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    write_zip(files, a.out)
    print("\n".join(log) or "every part was on PLA already")
    print("wrote", a.out)


if __name__ == "__main__":
    main()
