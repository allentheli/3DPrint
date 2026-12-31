"""Allen's two trophies with name plaques (made in another chat, 2026-12-31), as print files for his X2D.

    python -I tools/trophy_print_files.py <4_Trophies_2.3mf> [--out output/trophies]

Writes `1-trophies.3mf` (both trophies) and `2-plaques.3mf`. The shapes are his; the settings on the pieces and the
plates change, and a small slope goes under the tips of the heart and the star, which started in the air about 1 mm
out from the bowl (Bambu Studio then asked for supports, 2026-12-31). `--as-drawn` leaves the slopes out. One file per plate: without his project file as a template, Bambu Studio opens every
plate on one. Open with File > Open Project (importing as geometry only drops the settings on the pieces).
"""
from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path

import manifold3d as m3d
import numpy as np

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


def slope_under_tips(cup: m3d.Manifold, z0: float, dz: float = 0.04) -> tuple[m3d.Manifold, list[tuple]]:
    """The cup with a wedge under every spot of the front emblem that starts in the air: from the spot back into the
    bowl's wall at 45 degrees or steeper. Returns it and the spots (z, x, y, width)."""
    lo, hi = cup.bounding_box()[2], cup.bounding_box()[5]
    spots, prev, z = [], None, max(z0, lo) + dz / 2
    while z < hi:
        cs = cup.slice(z)
        if prev is not None:
            for e in cs.decompose():
                if e.area() > 1e-4 and (e.offset(0.04, m3d.JoinType.Square) ^ prev).area() < 1e-9:
                    spots.append((z, e))
        prev, z = cs, z + dz
    out, found = cup, []
    for z, e in spots:
        z1 = z + 0.12  # a little into the tip, where it is about a line wide
        c = np.vstack(e.to_polygons()).mean(0)
        near = m3d.CrossSection.square((6.0, 12.0), True).translate((float(c[0]), float(c[1])))
        below = cup.slice(z - 0.1)                  # the bowl just below the tip
        parts = ((cup.slice(z1) ^ near) - below.offset(0.35, m3d.JoinType.Round)).decompose()  # the emblem, no bowl
        p = np.vstack(next(q for q in parts if (q ^ e).area() > 0).to_polygons())
        w = np.vstack((below ^ m3d.CrossSection.square((0.2, 12.0), True).translate((float(p[:, 0].mean()), float(c[1])))).to_polygons())
        reach = w[:, 1].min() - p[:, 1].min() + 0.6  # ends 0.6 mm inside the wall as it is at the tip
        slope = 1.25                                # steeper than 45 degrees, as the bowl narrows below
        x0, x1 = p[:, 0].min(), p[:, 0].max()
        back = p[:, 1].min() + reach
        top = [(x, y, z1) for x, y in p] + [(x0, back, z1), (x1, back, z1)]
        low = [(x0, back, z1 - slope * reach), (x1, back, z1 - slope * reach)]
        out = out + m3d.Manifold.hull_points(np.array(top + low))
        found.append((round(z, 2), round(float(p[:, 0].mean()), 1), round(float(p[:, 1].mean()), 1), round(float(x1 - x0), 2)))
    return out, found


def mesh_xml(m: m3d.Manifold) -> str:
    mm = m.to_mesh()
    v = "".join('<vertex x="%.6f" y="%.6f" z="%.6f"/>' % tuple(a) for a in np.asarray(mm.vert_properties)[:, :3])
    t = "".join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(a) for a in np.asarray(mm.tri_verts))
    return f"<mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh>"


def ease_cups(model: str) -> str:
    def one(m: re.Match) -> str:
        v = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', m.group(3)), np.float32)
        t = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', m.group(3)), np.uint32)
        cup, spots = slope_under_tips(m3d.Manifold(m3d.Mesh(v, t)), SPLIT + 20)
        print(m.group(2), "slopes under", spots)
        return m.group(1) + mesh_xml(cup)
    return re.sub(r'(<object id="\d+" name="([^"]* cup)"[^>]*>)(<mesh>.*?</mesh>)', one, model, flags=re.S)


def build(src: Path, out: Path, names: list[str], ranges: bool, ease: bool = False) -> None:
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
    if ease:
        model = ease_cups(model)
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
    ap.add_argument("--as-drawn", action="store_true", help="no slopes under the emblems' tips")
    a = ap.parse_args()
    build(a.source, a.out / "1-trophies.3mf", ["Big plinth", "Small plinth"], True, not a.as_drawn)
    build(a.source, a.out / "2-plaques.3mf", ["Small plaque", "Big plaque"], False)
    print("wrote", a.out / "1-trophies.3mf", "and", a.out / "2-plaques.3mf")
