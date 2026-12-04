"""A Bambu Studio project with several plates, for the one-off pieces in tools/.

Allen asked for one file with two plates (the Taipei 101 lamp, then its gift box, 2026-12-04). Bambu Studio lays its
plates side by side, 1.2 bed widths apart, and an object belongs to the plate it stands on. With `template` (a project
Allen saved from Bambu Studio: his printer, his filament list, his print settings) the file carries his settings and
opens with File > Open Project; without one it is geometry with filament numbers.

    objects = [dict(name="box", plate=1, settings={"layer_height": "0.2"},
                    parts=[("box", mesh, 5)]), ...]        # meshes placed on plate 1's bed (0..256 mm)
    write_project(objects, ["box", "lid"], out_path, template=allen_project)
"""

from __future__ import annotations

import datetime as dt
import json
import re
import uuid
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

import manifold3d as m3d
import numpy as np

M = m3d.Manifold
BED = 256.0
PLATE_STRIDE = 1.2 * BED
NS_HEAD = ('<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
           'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
           'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">')
MODEL_REL = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"
PLATE_KEYS = ("locked", "filament_map_mode", "filament_maps", "filament_volume_maps")


def _q(s: str) -> str:
    return escape(str(s), {'"': "&quot;"})


def _mesh(m: M, off: np.ndarray) -> tuple[str, int]:
    mm = m.to_mesh()
    v = np.asarray(mm.vert_properties)[:, :3] - off
    t = np.asarray(mm.tri_verts)
    vs = "".join(f'     <vertex x="{x:.7g}" y="{y:.7g}" z="{z:.7g}"/>\n' for x, y, z in v)
    ts = "".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in t)
    return f"   <mesh>\n    <vertices>\n{vs}    </vertices>\n    <triangles>\n{ts}    </triangles>\n   </mesh>\n", len(t)


def write_project(objects: list[dict], plate_names: list[str], path: Path, template: Path | None = None) -> Path:
    """objects: dicts with name, plate (1-based), parts [(part name, mesh on that plate's bed, filament number)] and
    optional settings {Bambu key: value} set on the object. The meshes are moved to their plate here."""
    tpl = {}
    if template:
        with zipfile.ZipFile(template) as z:
            tpl = {n: z.read(n) for n in z.namelist()}
    today = dt.date.today().isoformat()
    files: dict[str, bytes] = {}
    if tpl:
        top_tpl = tpl["3D/3dmodel.model"].decode()
        head = re.search(r"(<\?xml.*?)\s*<resources>", top_tpl, re.S).group(1)
        head = re.sub(r'(<metadata name="(?:CreationDate|ModificationDate)">)[^<]*', rf"\g<1>{today}", head)
        files["[Content_Types].xml"] = tpl["[Content_Types].xml"]
    else:
        head = (f'<?xml version="1.0" encoding="UTF-8"?>\n{NS_HEAD}\n <metadata name="Application">CharmMaker</metadata>\n'
                ' <metadata name="BambuStudio:3mfVersion">1</metadata>')
        files["[Content_Types].xml"] = (
            '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
            ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
            ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
            ' <Default Extension="config" ContentType="text/xml"/>\n</Types>').encode()
    files["_rels/.rels"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/'
                            f'package/2006/relationships">\n <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="{MODEL_REL}"/>\n'
                            "</Relationships>").encode()
    plate_meta = '\n    <metadata key="locked" value="false"/>'
    if tpl:
        cfg_tpl = tpl["Metadata/model_settings.config"].decode()
        first = re.search(r"<plate>(.*?)</plate>", cfg_tpl, re.S).group(1).split("<model_instance>")[0]
        plate_meta = "".join(f"\n    {m}" for m in re.findall(r'<metadata key="[^"]+" value="[^"]*"/>', first)
                             if re.search(r'key="([^"]+)"', m).group(1) in PLATE_KEYS)

    next_id = 1
    resources, items, rels, cfg_objs, assemble = [], [], [], [], []
    instances: dict[int, list[str]] = {n: [] for n in range(1, len(plate_names) + 1)}
    for i, o in enumerate(objects, start=1):
        sub = f"3D/Objects/object_{i}.model"
        shift = [(o["plate"] - 1) * PLATE_STRIDE, 0, 0]
        meshes, comps, parts_cfg, vols = [], [], [], []
        total = 0
        for vi, (pname, mesh, fil) in enumerate(o["parts"]):
            mesh = mesh.translate(shift)
            b = mesh.bounding_box()
            off = np.array([(b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2])
            body, nf = _mesh(mesh, off)
            total += nf
            mid = next_id
            next_id += 1
            meshes.append(f'  <object id="{mid}" p:UUID="{uuid.uuid4()}" type="model">\n{body}  </object>\n')
            t = " ".join(f"{v:.9g}" for v in off)
            comps.append(f'    <component p:path="/{sub}" objectid="{mid}" p:UUID="{uuid.uuid4()}" '
                         f'transform="1 0 0 0 1 0 0 0 1 {t}"/>\n')
            m4 = f"1 0 0 {off[0]:.9g} 0 1 0 {off[1]:.9g} 0 0 1 {off[2]:.9g} 0 0 0 1"
            parts_cfg.append(f'    <part id="{mid}" subtype="normal_part">\n      <metadata key="name" value="{_q(pname)}"/>\n'
                             f'      <metadata key="matrix" value="{m4}"/>\n      <metadata key="extruder" value="{fil}"/>\n'
                             f'      <mesh_stat face_count="{nf}" edges_fixed="0" degenerate_facets="0" facets_removed="0" '
                             'facets_reversed="0" backwards_edges="0"/>\n    </part>\n')
            vols.append(f'   <assemble_item object_id="{{oid}}" volume_id="{vi}" transform="1 0 0 0 1 0 0 0 1 {t}" />\n')
        oid = next_id
        next_id += 1
        files[sub] = (f'<?xml version="1.0" encoding="UTF-8"?>\n{NS_HEAD}\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
                      f' <resources>\n{"".join(meshes)} </resources>\n <build/>\n</model>\n').encode()
        rels.append(f' <Relationship Target="/{sub}" Id="rel-{i}" Type="{MODEL_REL}"/>\n')
        resources.append(f'  <object id="{oid}" p:UUID="{uuid.uuid4()}" type="model">\n   <components>\n'
                         f'{"".join(comps)}   </components>\n  </object>\n')
        items.append(f'  <item objectid="{oid}" p:UUID="{uuid.uuid4()}" transform="1 0 0 0 1 0 0 0 1 0 0 0" printable="1"/>\n')
        settings = "".join(f'\n    <metadata key="{k}" value="{_q(v)}"/>' for k, v in o.get("settings", {}).items())
        cfg_objs.append(f'  <object id="{oid}">\n    <metadata key="name" value="{_q(o["name"])}"/>\n'
                        f'    <metadata key="extruder" value="{o["parts"][0][2]}"/>\n    <metadata face_count="{total}"/>'
                        f'{settings}\n{"".join(parts_cfg)}  </object>\n')
        assemble.append(f'   <assemble_item object_id="{oid}" instance_id="0" transform="1 0 0 0 1 0 0 0 1 0 0 0" offset="0 0 0" />\n'
                        + "".join(v.replace("{oid}", str(oid)) for v in vols))
        instances[o["plate"]].append(f'    <model_instance>\n      <metadata key="object_id" value="{oid}"/>\n'
                                     '      <metadata key="instance_id" value="0"/>\n'
                                     f'      <metadata key="identify_id" value="{100 + i}"/>\n    </model_instance>\n')
    files["3D/3dmodel.model"] = (f'{head}\n <resources>\n{"".join(resources)} </resources>\n'
                                 f' <build p:UUID="{uuid.uuid4()}">\n{"".join(items)} </build>\n</model>\n').encode()
    files["3D/_rels/3dmodel.model.rels"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.'
                                            f'openxmlformats.org/package/2006/relationships">\n{"".join(rels)}</Relationships>\n').encode()
    plates = "".join(f'  <plate>\n    <metadata key="plater_id" value="{n}"/>\n    <metadata key="plater_name" value="{_q(nm)}"/>'
                     f'{plate_meta}\n{"".join(instances[n])}  </plate>\n' for n, nm in enumerate(plate_names, start=1))
    files["Metadata/model_settings.config"] = (f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n{"".join(cfg_objs)}{plates}'
                                               f'  <assemble>\n{"".join(assemble)}  </assemble>\n</config>\n').encode()
    if tpl:
        # His prime tower spot, once per plate (Bambu Studio keeps one per plate).
        ps = tpl["Metadata/project_settings.config"].decode()
        for k in ("wipe_tower_x", "wipe_tower_y"):
            m = re.search(rf'("{k}": \[)(\s*)("[^"]*")(.*?)(\s*\])', ps, re.S)
            if m:
                ps = ps.replace(m.group(0), m.group(1) + m.group(2) +
                                ("," + m.group(2)).join([m.group(3)] * len(plate_names)) + m.group(5))
        json.loads(ps)
        files["Metadata/project_settings.config"] = ps.encode()
        empty = {"nozzle_sequence": [], "optimal_assignment": [], "sequence": []}
        files["Metadata/filament_sequence.json"] = json.dumps({f"plate_{n}": empty
                                                               for n in range(1, len(plate_names) + 1)}).encode()
        if "Metadata/slice_info.config" in tpl:
            files["Metadata/slice_info.config"] = tpl["Metadata/slice_info.config"]
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for n, data in files.items():
            z.writestr(n, data)
    return path


def filament_names(template: Path) -> list[str]:
    """'1: Bambu PLA Basic #FFFFFF', ... from a project's settings, for the print notes."""
    with zipfile.ZipFile(template) as z:
        ps = json.loads(z.read("Metadata/project_settings.config"))
    return [f"{i}: {s.split(' @')[0]} {c}" for i, (s, c) in
            enumerate(zip(ps["filament_settings_id"], ps["filament_colour"]), start=1)]
