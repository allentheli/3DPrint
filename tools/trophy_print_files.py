"""Allen's two trophies with name plaques (made in another chat, 2026-12-31), as print files for his X2D.

    python -I tools/trophy_print_files.py <4_Trophies_2.3mf> [--out output/trophies]

Writes `1-trophies.3mf` (both trophies) and `2-plaques.3mf`. The shapes are his, untouched; only the settings on the
pieces and the plates change. One file per plate: without his project file as a template, Bambu Studio opens every
plate on one. Open with File > Open Project (importing as geometry only drops the settings on the pieces).
"""
from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path

SPLIT = 39.0  # mm: the plinths end and the cups start here, on both trophies (the only color change)
# On the object: what Bambu Studio keeps per object. On the parts: walls and fill, so the cup and plinth can differ.
TROPHY = {"layer_height": "0.2", "wall_generator": "arachne", "seam_position": "back", "enable_support": "0",
          "brim_type": "outer_only", "brim_width": "5"}
PLINTH = {"wall_loops": "3", "sparse_infill_density": "15%"}
CUP = {"wall_loops": "4", "sparse_infill_density": "20%", "top_shell_layers": "6", "bottom_shell_layers": "4"}
CUP_LAYER = 0.16
# The plaques' letters are 0.6 mm deep: three 0.2 mm layers exactly.
PLAQUE = {"layer_height": "0.2", "wall_generator": "arachne", "enable_support": "0", "brim_type": "no_brim",
          "wall_loops": "3", "sparse_infill_density": "30%"}


def meta(d: dict) -> str:
    return "".join(f'<metadata key="{k}" value="{v}"/>' for k, v in d.items())


def build(src: Path, out: Path, names: list[str], ranges: bool) -> None:
    with zipfile.ZipFile(src) as z:
        model = z.read("3D/3dmodel.model").decode()
        cfg = z.read("Metadata/model_settings.config").decode()
        rest = {n: z.read(n) for n in ("[Content_Types].xml", "_rels/.rels")}
    model = re.sub(r"<metadatagroup>.*?</metadatagroup>", "", model, flags=re.S)
    objs, tops, keep = [], [], set()
    for oid, body in re.findall(r'<object id="(\d+)">(.*?)</object>', cfg, re.S):
        name = re.search(r'key="name" value="([^"]+)"', body).group(1)
        if name not in names:
            continue
        ext = re.search(r'key="extruder" value="(\d+)"', body).group(1)
        parts = ""
        for pid, pb in re.findall(r'<part id="(\d+)"[^>]*>(.*?)</part>', body, re.S):
            pname = re.search(r'key="name" value="([^"]+)"', pb).group(1)
            pext = re.search(r'key="extruder" value="(\d+)"', pb).group(1)
            extra = CUP if pname.endswith("cup") else PLINTH if pname.endswith("plinth") else {}
            parts += f'<part id="{pid}" subtype="normal_part">{meta({"name": pname, "extruder": pext, **extra})}</part>'
            keep.add(pid)
        objs.append(f'<object id="{oid}">{meta({"name": name, "extruder": ext, **(TROPHY if ranges else PLAQUE)})}{parts}</object>')
        tops.append(oid)
        keep.add(oid)
    assert len(objs) == len(names), (len(objs), names)
    model = re.sub(r'<object id="(\d+)".*?</object>', lambda m: m.group(0) if m.group(1) in keep else "", model, flags=re.S)
    model = re.sub(r'<item objectid="(\d+)"[^>]*/>', lambda m: m.group(0) if m.group(1) in tops else "", model)
    files = {**rest, "3D/3dmodel.model": model,
             "Metadata/model_settings.config": f'<?xml version="1.0" encoding="UTF-8"?><config>{"".join(objs)}</config>'}
    if ranges:
        def rng(a, b, h):
            return (f'<range min_z="{a:g}" max_z="{b:g}"><option opt_key="extruder">0</option>'
                    f'<option opt_key="layer_height">{h:g}</option></range>')
        # The same ranges on both trophies: the prime tower needs every object on the plate to share its layer heights.
        both = "".join(f'<object id="{i}">{rng(0, SPLIT, 0.2)}{rng(SPLIT, 201, CUP_LAYER)}</object>' for i in (1, 2))
        files["Metadata/layer_config_ranges.xml"] = f'<?xml version="1.0" encoding="UTF-8"?><objects>{both}</objects>'
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for n, b in files.items():
            z.writestr(n, b)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("source", type=Path)
    ap.add_argument("--out", type=Path, default=Path("output/trophies"))
    a = ap.parse_args()
    build(a.source, a.out / "1-trophies.3mf", ["Big plinth", "Small plinth"], True)
    build(a.source, a.out / "2-plaques.3mf", ["Small plaque", "Big plaque"], False)
    print("wrote", a.out / "1-trophies.3mf", "and", a.out / "2-plaques.3mf")
