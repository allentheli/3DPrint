"""Allen's own Taipei 101 stand file, kept up to date, and the whole lamp in one file.

Allen exported his stand from Bambu Studio on 2026-12-03 (`taipei101-2-plinth_1.3mf`: everything white, filament 2,
the letters painted gold Silk+, filament 9; his X2D settings, 0.16 mm, prime tower). It is not in git: a new session
asks him to upload it again. This swaps the current stand body, glow top and name into it (his name part's mesh is
checked against the first name first, so the frame is right; the new name gets his paint's filament as its own) and
writes:

- `taipei101-2-plinth-allen-colors.3mf`: his file, the stand only.
- `taipei101-lamp-2-plates.3mf` (Allen, 2026-12-04: "put it on one file 2 plate"): his file with the tower added on
  plate 1 (filament 1, its own settings set on the object: 0.12 mm layers, 8 wall loops, Arachne, 8 mm outer brim)
  and his stand moved to plate 2. Bambu Studio lays plates out side by side, 1.2 bed widths apart (his downloads
  put plate 2's objects 307.2 mm to the right on a 256 mm bed).

    python -I tools/taipei101_allen_file.py <his stand .3mf> [--out output/taipei101-lamp]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import uuid
import zipfile
from pathlib import Path

import manifold3d as m3d
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import taipei101_lamp as T  # noqa: E402

M = m3d.Manifold
BED = 256.0
PLATE_STRIDE = 1.2 * BED          # Bambu Studio: plate width x (1 + 1/5)
TOWER_OBJECT = {"name": "taipei101-tower", "filament": 1, "layer_height": "0.12", **T.TOWER_SETTINGS}
STAND_XML = '\n    <metadata key="wall_generator" value="arachne"/>'
THUMBNAIL_KEYS = ("thumbnail_file", "thumbnail_no_light_file", "top_file", "pick_file")


def read_zip(path: Path) -> dict[str, bytes]:
    with zipfile.ZipFile(path) as z:
        return {n: z.read(n) for n in z.namelist()}


def write_zip(files: dict[str, bytes], path: Path) -> None:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for n, data in files.items():
            z.writestr(n, data)


def world_parts(height_mm: float = 220.0) -> tuple[M, dict[str, M]]:
    """The tower standing at the bed's middle, and the stand's three parts upside down at the bed's middle: the same
    places `taipei101_lamp.write_print_files` puts them (and Allen's file kept)."""
    parts, _ = T.build(height_mm)
    b = parts["tower"].bounding_box()
    tower = parts["tower"].translate([BED / 2 - (b[0] + b[3]) / 2, BED / 2 - (b[1] + b[4]) / 2, -b[2]])
    flip = lambda m: m.rotate([180, 0, 0])
    # Placed as when Allen's file was made (with the first, 0.7 mm name), so his file's frame still fits.
    both = flip(M.batch_boolean([parts["plinth"], parts["glow_top"], T.name_part_v1()], m3d.OpType.Add))
    b = both.bounding_box()
    shift = [BED / 2 - (b[0] + b[3]) / 2, BED / 2 - (b[1] + b[4]) / 2, -b[2]]
    world = {k: flip(parts[k]).translate(shift) for k in ("plinth", "glow_top", "name")}
    world["name_v1"] = flip(T.name_part_v1()).translate(shift)
    return tower, world


def verts(obj_text: str) -> np.ndarray:
    return np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', obj_text), float)


def mesh_xml(m: M, off: np.ndarray, indent: str = "    ") -> tuple[str, int]:
    mm = m.to_mesh()
    v = np.asarray(mm.vert_properties)[:, :3] - off
    t = np.asarray(mm.tri_verts)
    vs = "".join(f'{indent} <vertex x="{x:.7g}" y="{y:.7g}" z="{z:.7g}"/>\n' for x, y, z in v)
    ts = "".join(f'{indent} <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in t)
    return (f"<mesh>\n{indent}<vertices>\n{vs}{indent}</vertices>\n{indent}<triangles>\n{ts}{indent}</triangles>\n"
            f"{indent[:-1]}</mesh>"), len(t)


def paint_filament(code: str) -> int:
    """Bambu Studio's paint code for one filament: "4" is filament 1, "8" filament 2, then "0C", "1C", ... for 3 on."""
    return {"4": 1, "8": 2}.get(code) or int(code[:-1], 16) + 3


def stand_layout(files: dict[str, bytes]) -> dict:
    """Where Allen's file keeps the stand: the part ids by name, their offsets and the sub-model file."""
    top = files["3D/3dmodel.model"].decode()
    cfg = files["Metadata/model_settings.config"].decode()
    comps = re.findall(r'<component p:path="([^"]+)" objectid="(\d+)"[^>]*transform="([^"]+)"', top)
    offs = {int(i): np.array([float(v) for v in t.split()[9:12]]) for _, i, t in comps}
    names = {n: int(i) for i, n in re.findall(r'<part id="(\d+)"[^>]*>\s*<metadata key="name" value="([^"]+)"/>', cfg)}
    paths = {p for p, _, _ in comps}
    assert len(paths) == 1 and {"glow-top", "plinth", "name"} <= names.keys(), (paths, names)
    obj = re.search(r'<object id="(\d+)"[^>]*>\s*<components>', top).group(1)
    return dict(offs=offs, ids=names, sub=paths.pop().lstrip("/"), object=int(obj))


def splice(files: dict[str, bytes], world: dict[str, M]) -> dict[str, bytes]:
    """Allen's file with the current plinth, glow top and name (in the filament his name was painted with)."""
    files = dict(files)
    lay = stand_layout(files)
    model = files[lay["sub"]].decode()
    objs = {int(m.group(1)): m.group(0) for m in re.finditer(r'<object id="(\d+)".*?</object>', model, re.S)}
    nid = lay["ids"]["name"]
    mine = np.asarray(world["name_v1"].to_mesh().vert_properties)[:, :3]
    from scipy.spatial import cKDTree
    d, _ = cKDTree(mine).query(verts(objs[nid]) + lay["offs"][nid])
    assert d.max() < 1e-3, f"his name part is {d.max():.3f} mm off ours: the stand has moved in his file"
    cfg = files["Metadata/model_settings.config"].decode()
    # His name is painted (all its painted faces one filament, his gold); the new name gets that filament as the
    # part's own filament instead, so the whole part, the half sunk into the wall included, prints in it.
    paints = set(re.findall(r'paint_color="([^"]+)"', objs[nid]))
    assert len(paints) == 1, paints
    gold = paint_filament(paints.pop())
    i = cfg.index('<metadata key="name" value="name"/>')
    j = cfg.index('<metadata key="matrix"', i)
    j = cfg.index("/>", j) + 2
    assert '<metadata key="extruder"' not in cfg[i:cfg.index("</part>", i)]
    cfg = cfg[:j] + f'\n      <metadata key="extruder" value="{gold}"/>' + cfg[j:]
    for part, key in (("glow-top", "glow_top"), ("plinth", "plinth"), ("name", "name")):
        pid = lay["ids"][part]
        assert part == "name" or "paint_color" not in objs[pid], part
        new_mesh, nf = mesh_xml(world[key], lay["offs"][pid])
        model = model.replace(objs[pid], re.sub(r"<mesh>.*?</mesh>", lambda _: new_mesh, objs[pid], flags=re.S))
        i = cfg.index(f'<metadata key="name" value="{part}"/>')
        j = cfg.index('<mesh_stat face_count="', i) + len('<mesh_stat face_count="')
        cfg = cfg[:j] + str(nf) + cfg[cfg.index('"', j):]
    # Arachne walls on the stand (his project uses Classic): the inlaid letters' strokes are 1.1-1.4 mm wide and the
    # white between and inside them thinner; Arachne fills both with whole lines instead of dropping slivers.
    head = re.search(r'(<object id="\d+">\s*<metadata key="name" value="[^"]+"/>)', cfg).group(1)
    if 'key="wall_generator"' not in cfg.split("<part ")[0]:
        cfg = cfg.replace(head, head + STAND_XML, 1)
    obj_cfg = re.search(r'<object id="\d+">.*?</object>', cfg, re.S).group(0)
    total = sum(int(x) for x in re.findall(r'<mesh_stat face_count="(\d+)"', obj_cfg))
    cfg = cfg.replace(obj_cfg, re.sub(r'<metadata face_count="\d+"/>', f'<metadata face_count="{total}"/>', obj_cfg, count=1))
    files[lay["sub"]] = model.encode()
    files["Metadata/model_settings.config"] = cfg.encode()
    return files


def two_plates(files: dict[str, bytes], tower: M) -> dict[str, bytes]:
    """Plate 1: the tower (a new object, filament 1, its settings on it). Plate 2: Allen's stand, moved one plate to
    the right. Old thumbnails and slice results go (Bambu Studio makes new ones when it saves)."""
    files = dict(files)
    lay = stand_layout(files)
    stand_id = lay["object"]
    top = files["3D/3dmodel.model"].decode()
    cfg = files["Metadata/model_settings.config"].decode()
    ids = [int(x) for x in re.findall(r'(?:object id|objectid)="(\d+)"', top + files[lay["sub"]].decode())]
    mesh_id, obj_id = max(ids) + 1, max(ids) + 2
    b = tower.bounding_box()
    off = np.array([(b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2])
    mesh, nf = mesh_xml(tower, off)
    sub = "3D/Objects/object_2.model"
    assert sub not in files
    head = files[lay["sub"]].decode().split("<resources>")[0]
    files[sub] = (f'{head}<resources>\n  <object id="{mesh_id}" p:UUID="{uuid.uuid4()}" type="model">\n   {mesh}\n'
                  "  </object>\n </resources>\n <build/>\n</model>\n").encode()
    rels = files["3D/_rels/3dmodel.model.rels"].decode()
    files["3D/_rels/3dmodel.model.rels"] = rels.replace(
        "</Relationships>", f' <Relationship Target="/{sub}" Id="rel-{rels.count("<Relationship ") + 1}" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>').encode()
    t = " ".join(f"{v:.6g}" for v in off)
    top = top.replace("</resources>", f' <object id="{obj_id}" p:UUID="{uuid.uuid4()}" type="model">\n   <components>\n'
                      f'    <component p:path="/{sub}" objectid="{mesh_id}" p:UUID="{uuid.uuid4()}" '
                      f'transform="1 0 0 0 1 0 0 0 1 {t}"/>\n   </components>\n  </object>\n </resources>')
    item = re.search(rf'<item objectid="{stand_id}"[^>]*transform="([^"]+)"', top)
    tr = [float(v) for v in item.group(1).split()]
    tr[9] += PLATE_STRIDE
    top = top.replace(item.group(0), item.group(0).replace(item.group(1), " ".join(f"{v:.9g}" for v in tr)))
    top = top.replace("</build>", f' <item objectid="{obj_id}" p:UUID="{uuid.uuid4()}" '
                      'transform="1 0 0 0 1 0 0 0 1 0 0 0" printable="1"/>\n </build>')
    files["3D/3dmodel.model"] = top.encode()

    o = TOWER_OBJECT
    settings = "".join(f'\n    <metadata key="{k}" value="{v}"/>' for k, v in o.items() if k not in ("name", "filament"))
    m4 = f"1 0 0 {off[0]:.9g} 0 1 0 {off[1]:.9g} 0 0 1 {off[2]:.9g} 0 0 0 1"
    tower_cfg = (f'  <object id="{obj_id}">\n    <metadata key="name" value="{o["name"]}"/>\n'
                 f'    <metadata key="extruder" value="{o["filament"]}"/>\n    <metadata face_count="{nf}"/>{settings}\n'
                 f'    <part id="{mesh_id}" subtype="normal_part">\n      <metadata key="name" value="tower"/>\n'
                 f'      <metadata key="matrix" value="{m4}"/>\n'
                 f'      <mesh_stat face_count="{nf}" edges_fixed="0" degenerate_facets="0" facets_removed="0" '
                 'facets_reversed="0" backwards_edges="0"/>\n    </part>\n  </object>\n')
    plate = re.search(r"\s*<plate>.*?</plate>", cfg, re.S).group(0)
    assert cfg.count("<plate>") == 1 and f'"object_id" value="{stand_id}"' in plate
    keep = "".join(f"\n    {m}" for m in re.findall(r'<metadata key="[^"]+" value="[^"]*"/>', plate.split("<model_instance>")[0])
                   if not any(f'"{k}"' in m for k in THUMBNAIL_KEYS + ("plater_id", "plater_name")))
    identify = re.search(r'"identify_id" value="(\d+)"', plate).group(1)

    def plate_xml(n: int, name: str, oid: int, ident: int) -> str:
        return (f'\n  <plate>\n    <metadata key="plater_id" value="{n}"/>\n    <metadata key="plater_name" value="{name}"/>'
                f'{keep}\n    <model_instance>\n      <metadata key="object_id" value="{oid}"/>\n'
                f'      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{ident}"/>\n'
                "    </model_instance>\n  </plate>")
    plates = plate_xml(1, "tower", obj_id, int(identify) + 1) + plate_xml(2, "stand", stand_id, int(identify))
    cfg = cfg.replace(plate, plates)
    cfg = cfg.replace("  <plate>", tower_cfg + "  <plate>", 1)
    cfg = cfg.replace("  </assemble>", f'   <assemble_item object_id="{obj_id}" instance_id="0" '
                      'transform="1 0 0 0 1 0 0 0 1 0 0 0" offset="0 0 0" />\n'
                      f'   <assemble_item object_id="{obj_id}" volume_id="0" transform="1 0 0 0 1 0 0 0 1 {t}" />\n  </assemble>')
    files["Metadata/model_settings.config"] = cfg.encode()

    # The prime tower's place is kept per plate: Allen's spot for both (the tower's plate is one filament: none there).
    ps = files["Metadata/project_settings.config"].decode()
    for k in ("wipe_tower_x", "wipe_tower_y"):
        m = re.search(rf'("{k}": \[)(\s*)("[^"]*")(\s*\])', ps)
        if m:
            ps = ps.replace(m.group(0), m.group(1) + m.group(2) + m.group(3) + "," + m.group(2) + m.group(3) + m.group(4))
    json.loads(ps)
    files["Metadata/project_settings.config"] = ps.encode()
    if "Metadata/filament_sequence.json" in files:
        seq = json.loads(files["Metadata/filament_sequence.json"])
        empty = {"nozzle_sequence": [], "optimal_assignment": [], "sequence": []}
        files["Metadata/filament_sequence.json"] = json.dumps({"plate_1": empty, "plate_2": seq.get("plate_1", empty)}).encode()
    for n in [n for n in files if re.fullmatch(r"Metadata/(plate|plate_no_light|top|pick)_\d+(_small)?\.(png|json)", n)]:
        del files[n]
    files["_rels/.rels"] = re.sub(r'\s*<Relationship Target="/Metadata/[^"]+\.png"[^>]*/>', "",
                                  files["_rels/.rels"].decode()).encode()
    return files


def check(path: Path, expect: dict[str, M], plates: dict[str, int] | None = None) -> None:
    """Read the file back: every part closed and the same volume as ours, each object on its plate."""
    import trimesh
    files = read_zip(path)
    top = files["3D/3dmodel.model"].decode()
    cfg = files["Metadata/model_settings.config"].decode()
    names = {int(i): n for i, n in re.findall(r'<part id="(\d+)"[^>]*>\s*<metadata key="name" value="([^"]+)"/>', cfg)}
    items = {int(o): [float(v) for v in t.split()] for o, t in re.findall(r'<item objectid="(\d+)"[^>]*transform="([^"]+)"', top)}
    where = {}
    for obj, comps in re.findall(r'<object id="(\d+)"[^>]*>\s*<components>(.*?)</components>', top, re.S):
        item = items[int(obj)]
        for p, i, t in re.findall(r'p:path="/([^"]+)" objectid="(\d+)"[^>]*transform="([^"]+)"', comps):
            o = re.search(rf'<object id="{i}".*?</object>', files[p].decode(), re.S).group(0)
            v = verts(o) + np.array([float(x) for x in t.split()[9:12]]) + np.array(item[9:12])
            tri = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', o), int)
            tm = trimesh.Trimesh(v, tri, process=False)
            _, c = np.unique(np.sort(tm.edges, axis=1), axis=0, return_counts=True)
            key = names[int(i)].replace("-", "_")
            ok = bool((c == 2).all()) and abs(tm.volume - expect[key].volume()) < 0.01 * expect[key].volume()
            lo, hi = v.min(0), v.max(0)
            plate = int(lo[0] // PLATE_STRIDE) + 1
            inside = lo[0] - (plate - 1) * PLATE_STRIDE > 0 and hi[0] - (plate - 1) * PLATE_STRIDE < BED \
                and lo[1] > 0 and hi[1] < BED and lo[2] > -1e-6
            where[key] = plate
            print(f"  {names[int(i)]}: closed {bool((c == 2).all())}, {tm.volume:.0f} mm3 (ours {expect[key].volume():.0f}), "
                  f"on plate {plate} {'inside the bed' if inside else 'OFF THE BED'}, painted {o.count('paint_color')}")
            assert ok and inside, names[int(i)]
    fil = []
    for n, body in re.findall(r'<part id="\d+"[^>]*>\s*<metadata key="name" value="([^"]+)"/>(.*?)</part>', cfg, re.S):
        ext = re.search(r'<metadata key="extruder" value="(\d+)"/>', body)
        fil.append(f"{n} {ext.group(1) if ext else 'object default'}")
    print(f"  part filaments: {', '.join(fil)}")
    if plates:
        cfg_plates = {int(n): [int(x) for x in re.findall(r'"object_id" value="(\d+)"', body)]
                      for n, body in re.findall(r'<plate>\s*<metadata key="plater_id" value="(\d+)"/>(.*?)</plate>', cfg, re.S)}
        for key, n in plates.items():
            assert where[key] == n, (key, where[key], n)
        print("  plates in the file:", cfg_plates)


def main() -> None:
    ap = argparse.ArgumentParser(description="Allen's Taipei 101 stand file, updated, and the lamp on two plates")
    ap.add_argument("allen_file", type=Path, help="his stand .3mf from Bambu Studio")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "taipei101-lamp")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    tower, world = world_parts()
    files = splice(read_zip(args.allen_file), world)
    one = args.out / "taipei101-2-plinth-allen-colors.3mf"
    write_zip(files, one)
    print("wrote", one)
    check(one, world)
    both = args.out / "taipei101-lamp-2-plates.3mf"
    write_zip(two_plates(files, tower), both)
    print("wrote", both)
    check(both, {**world, "tower": tower}, plates={"tower": 1, "plinth": 2, "glow_top": 2, "name": 2})


if __name__ == "__main__":
    main()
