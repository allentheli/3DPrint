"""A Bambu Studio project with several plates, for the one-off pieces in tools/.

Allen asked for one file with two plates (the Taipei 101 lamp, then its gift box, 2026-12-04). Bambu Studio lays its
plates side by side, 1.2 bed widths apart, and an object belongs to the plate it stands on. With `template` (a project
Allen saved from Bambu Studio: his printer, his filament list, his print settings) the file carries his settings and
opens with File > Open Project; without one it is geometry with filament numbers.

    objects = [dict(name="box", plate=1, settings={"layer_height": "0.2"},
                    parts=[("box", mesh, 5)]), ...]        # meshes placed on plate 1's bed (0..256 mm)

A part may carry a fourth item, its Bambu Studio volume type: "support_blocker" (no supports inside it, e.g. in a
hollow the tree supports would otherwise climb into), "support_enforcer", "modifier_part" or "negative_part";
the default is "normal_part" (printed). A fifth item, {Bambu key: value}, sets that part's own settings, e.g. a
"modifier_part" box with {"sparse_infill_density": "100%", "sparse_infill_pattern": "zig-zag"} prints solid where it is.
    write_project(objects, ["box", "lid"], out_path, template=allen_project)
"""

from __future__ import annotations

import datetime as dt
import json
import math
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
# Bambu Studio's volume types (ModelVolume::type_from_string in its src/libslic3r/Model.cpp)
VOLUME_TYPES = ("normal_part", "negative_part", "modifier_part", "support_enforcer", "support_blocker")


def gentle_moves(cfg: dict, accel: float = 2500, outer: float = 1500, travel: float = 5000, lift: float | None = 0.8,
                 avoid_walls: bool = True) -> dict:
    """Gentler head moves, for a print made of thousands of tiny wiggles (a knit or yarn surface, a lithophane).
    Allen's X2D warned "Multiple motion step loss detected" (HMS 0300-800C) on the knit tray and stand, never on his smooth
    prints with the same settings (2026-12-21). Bambu's own finest profiles (0.08 to 0.16 mm High Quality) use 4000
    printing, 2000 outer wall and top surface, 10000 travel; this lowers each nozzle variant's value to `accel`, `outer`
    and `travel` (never raises one, so the slower Bowden variants stay), lifts the nozzle `lift` mm when it travels (0.4
    before; None keeps it) and turns on Avoid crossing walls, so a travel goes round a textured outside instead of over it.
    PrusaSlicer, his 0.16 High Quality speeds: the skein pen holder 5.7 h -> 6.6 h (6.1 h with the travel changes only);
    the 85% tram photo 4.4 h -> 5.0 h without the higher lift (with it 5.4 h: 30,000 travels, and a standing photo has no
    bumps to lift over).
    These are project-wide in Bambu Studio (PrintConfig and the printer's z hop), so only for a file whose every piece
    wants them. Edits `cfg` (the project's parsed settings) in place; returns {key: (old, new)} for what changed."""
    changed = {}

    def lower(key, value):
        old = cfg.get(key)
        if old is None:
            return
        vals = old if isinstance(old, list) else [old]
        new = [v if v in ("nil", "") or v.endswith("%") or float(v) == 0 or float(v) <= value else f"{value:g}"
               for v in vals]
        if new != vals:
            cfg[key] = new if isinstance(old, list) else new[0]
            changed[key] = (old, cfg[key])

    def raise_(key, value):
        old = cfg.get(key)
        if old is None:
            return
        new = [v if v in ("nil", "") or float(v) >= value else f"{value:g}" for v in old]
        if new != old:
            cfg[key] = new
            changed[key] = (old, new)

    lower("default_acceleration", accel)                   # inner walls and infill follow it (0 and 100%)
    lower("internal_solid_infill_acceleration", accel)
    lower("outer_wall_acceleration", outer)
    lower("top_surface_acceleration", outer)
    lower("travel_acceleration", travel)
    lower("initial_layer_travel_acceleration", travel)
    if lift is not None:
        raise_("z_hop", lift)                              # the printer's lift; a filament may override it
        raise_("filament_z_hop", lift)
    if avoid_walls and cfg.get("reduce_crossing_wall") != "1":
        changed["reduce_crossing_wall"] = (cfg.get("reduce_crossing_wall"), "1")
        cfg["reduce_crossing_wall"] = "1"
    return changed


def _q(s: str) -> str:
    return escape(str(s), {'"': "&quot;"})


def _mesh(m: M, off: np.ndarray) -> tuple[str, int]:
    mm = m.to_mesh()
    v = np.asarray(mm.vert_properties)[:, :3] - off
    t = np.asarray(mm.tri_verts)
    vs = "".join(f'     <vertex x="{x:.9g}" y="{y:.9g}" z="{z:.9g}"/>\n' for x, y, z in v)
    ts = "".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in t)
    return f"   <mesh>\n    <vertices>\n{vs}    </vertices>\n    <triangles>\n{ts}    </triangles>\n   </mesh>\n", len(t)


def write_project(objects: list[dict], plate_names: list[str], path: Path, template: Path | None = None,
                  wipe_tower: dict[int, tuple[float, float]] | None = None,
                  plate_settings: dict[int, dict[str, str]] | None = None, project_edit=None,
                  meta: dict[str, str] | None = None) -> Path:
    """objects: dicts with name, plate (1-based), parts [(part name, mesh on that plate's bed, filament number)] and
    optional settings {Bambu key: value} set on the object. The meshes are moved to their plate here.
    wipe_tower: {plate: (x, y)} puts that plate's prime tower (its front-left corner) there instead of the template's
    spot, for a plate the pieces fill (it only prints when the plate uses more than one filament).
    plate_settings: {plate: {key: value}} replaces the template's plate keys (PLATE_KEYS) on that plate, e.g.
    {"filament_map_mode": "Manual", "filament_maps": "1 1 1 1 1 1 1 1 2"} to pin filaments to his X2D's nozzles.
    project_edit: a function given the template's project settings (parsed JSON) to change in place, e.g.
    bambu_filament.set_slot to put a PETG preset in a slot.
    meta: {name: value} for the project's own <metadata> entries that the template already has (Title, Description,
    ProfileTitle, ProfileDescription: Bambu Studio's Project tab, and what MakerWorld's upload reads), so a file built
    from another project's template does not carry that project's title."""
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
        for name, value in (meta or {}).items():
            pat = re.compile(rf'<metadata name="{name}">[^<]*</metadata>')
            assert pat.search(head), f"the template has no {name} metadata"
            head = pat.sub(lambda _: f'<metadata name="{name}">{escape(value)}</metadata>', head, count=1)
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
        for vi, part in enumerate(o["parts"]):
            pname, mesh, fil = part[:3]
            subtype = part[3] if len(part) > 3 else "normal_part"
            assert subtype in VOLUME_TYPES, subtype
            pset = "".join(f'      <metadata key="{k}" value="{_q(v)}"/>\n' for k, v in (part[4] if len(part) > 4 else {}).items())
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
            parts_cfg.append(f'    <part id="{mid}" subtype="{subtype}">\n      <metadata key="name" value="{_q(pname)}"/>\n'
                             f'      <metadata key="matrix" value="{m4}"/>\n      <metadata key="extruder" value="{fil}"/>\n{pset}'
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
    def meta_for(n):
        meta = plate_meta
        for k, v in (plate_settings or {}).get(n, {}).items():
            assert k in PLATE_KEYS, k
            line = f'<metadata key="{k}" value="{_q(v)}"/>'
            meta, hit = re.subn(rf'<metadata key="{k}" value="[^"]*"/>', lambda _m: line, meta)
            if not hit:
                meta += f"\n    {line}"
        return meta
    plates = "".join(f'  <plate>\n    <metadata key="plater_id" value="{n}"/>\n    <metadata key="plater_name" value="{_q(nm)}"/>'
                     f'{meta_for(n)}\n{"".join(instances[n])}  </plate>\n' for n, nm in enumerate(plate_names, start=1))
    files["Metadata/model_settings.config"] = (f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n{"".join(cfg_objs)}{plates}'
                                               f'  <assemble>\n{"".join(assemble)}  </assemble>\n</config>\n').encode()
    if tpl:
        # His prime tower spot, once per plate (Bambu Studio keeps one per plate), or the spot given for a plate.
        ps = tpl["Metadata/project_settings.config"].decode()
        for i, k in enumerate(("wipe_tower_x", "wipe_tower_y")):
            m = re.search(rf'("{k}": \[)(\s*)("[^"]*")(.*?)(\s*\])', ps, re.S)
            if m:
                vals = [f'"{(wipe_tower or {})[n][i]:.3f}"' if n in (wipe_tower or {}) else m.group(3)
                        for n in range(1, len(plate_names) + 1)]
                ps = ps.replace(m.group(0), m.group(1) + m.group(2) + ("," + m.group(2)).join(vals) + m.group(5))
        if project_edit:
            cfg = json.loads(ps)
            project_edit(cfg)
            ps = json.dumps(cfg, indent=4, ensure_ascii=False)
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


def plate_origin(index: int, count: int, width: float = BED, depth: float = BED) -> tuple[float, float]:
    """Where Bambu Studio puts plate `index` (0-based) of `count` on its canvas: plates fill a grid with
    ceil-ish(sqrt(count)) columns, 1.2 plate widths apart, rows going toward -y (PartPlateList::compute_colum_count
    and compute_shape_position in Bambu Studio's PartPlate.cpp/.hpp). 2 plates: one row; 3 or 4: two columns."""
    value = math.sqrt(count)
    cols = int(round(value)) + (1 if value > round(value) else 0)
    return (index % cols) * width * 1.2, -(index // cols) * depth * 1.2


def merge_projects(sources: list[Path], path: Path, plate_names: list[str] | None = None) -> Path:
    """Several Bambu Studio projects made from the same template (same printer, filaments and settings) in one
    project: the plates of the first, then the plates of the next, and so on. Object ids are renumbered, each
    project's object files renamed, and every object moved by the change in its plate's place on the canvas (one row
    of 2 plates becomes a 2 x 2 grid for 4). The first project's metadata, settings and other files are kept; the
    prime tower spot is listed once per plate."""
    zips = []
    for src in sources:
        with zipfile.ZipFile(src) as z:
            zips.append({n: z.read(n) for n in z.namelist()})
    first = zips[0]
    settings = json.loads(first["Metadata/project_settings.config"])
    xs = [float(p.split("x")[0]) for p in settings["printable_area"]]
    ys = [float(p.split("x")[1]) for p in settings["printable_area"]]
    width, depth = max(xs) - min(xs), max(ys) - min(ys)
    counts = [len(re.findall(r"<plate>", z["Metadata/model_settings.config"].decode())) for z in zips]
    total = sum(counts)

    head = re.search(r"(<\?xml.*?)\s*<resources>", first["3D/3dmodel.model"].decode(), re.S).group(1)
    files = {n: d for n, d in first.items() if not (n.startswith("3D/") or n in (
        "Metadata/model_settings.config", "Metadata/filament_sequence.json")) and not n.startswith("Metadata/plate_")}
    resources, items, rels, cfg_objs, plates, assemble = [], [], [], [], [], []
    wipe = {"wipe_tower_x": [], "wipe_tower_y": []}
    id_base, file_no, plate_no, ident = 0, 0, 0, 100
    for z, count in zip(zips, counts):
        top = z["3D/3dmodel.model"].decode()
        cfg = z["Metadata/model_settings.config"].decode()
        ids = [int(i) for i in re.findall(r'<object id="(\d+)"', top)]
        for name in sorted(n for n in z if n.startswith("3D/Objects/")):
            ids += [int(i) for i in re.findall(r'<object id="(\d+)"', z[name].decode())]
        new_id = {i: i + id_base for i in ids}
        id_base = max(new_id.values())
        renamed = {}
        for name in sorted(n for n in z if n.startswith("3D/Objects/")):
            file_no += 1
            renamed[name] = f"3D/Objects/object_{file_no}.model"
            body = re.sub(r'<object id="(\d+)"', lambda m: f'<object id="{new_id[int(m.group(1))]}"', z[name].decode())
            files[renamed[name]] = body.encode()
            rels.append(f' <Relationship Target="/{renamed[name]}" Id="rel-{file_no}" Type="{MODEL_REL}"/>\n')

        # Which of this project's plates each object stands on, and how far that plate moves.
        plate_of, shift = {}, {}
        for k, block in enumerate(re.findall(r"<plate>(.*?)</plate>", cfg, re.S)):
            old = plate_origin(k, count, width, depth)
            new = plate_origin(plate_no + k, total, width, depth)
            for oid in re.findall(r'<metadata key="object_id" value="(\d+)"/>', block):
                plate_of[int(oid)] = k
                shift[int(oid)] = (new[0] - old[0], new[1] - old[1])
            block = re.sub(r'(key="plater_id" value=")\d+', lambda m: f"{m.group(1)}{plate_no + k + 1}", block)
            if plate_names:
                block = re.sub(r'(key="plater_name" value=")[^"]*', lambda m: f"{m.group(1)}{_q(plate_names[plate_no + k])}",
                               block)
            block = re.sub(r'(key="object_id" value=")(\d+)', lambda m: f"{m.group(1)}{new_id[int(m.group(2))]}", block)

            def next_ident(m):
                nonlocal ident
                ident += 1
                return f"{m.group(1)}{ident}"
            block = re.sub(r'(key="identify_id" value=")\d+', next_ident, block)
            plates.append(f"  <plate>{block}</plate>\n")
        plate_no += count

        for obj in re.findall(r"(  <object id=\"\d+\".*?</object>\n)", top, re.S):
            obj = re.sub(r'<object id="(\d+)"', lambda m: f'<object id="{new_id[int(m.group(1))]}"', obj)
            obj = re.sub(r'p:path="(/3D/Objects/[^"]+)" objectid="(\d+)"',
                         lambda m: f'p:path="/{renamed[m.group(1)[1:]]}" objectid="{new_id[int(m.group(2))]}"', obj)
            resources.append(obj)
        for item in re.findall(r"(  <item [^>]*/>\n)", top):
            oid = int(re.search(r'objectid="(\d+)"', item).group(1))
            t = [float(v) for v in re.search(r'transform="([^"]+)"', item).group(1).split()]
            t[9] += shift[oid][0]
            t[10] += shift[oid][1]
            item = re.sub(r'transform="[^"]+"', 'transform="' + " ".join(f"{v:.9g}" for v in t) + '"', item)
            items.append(item.replace(f'objectid="{oid}"', f'objectid="{new_id[oid]}"'))
        for obj in re.findall(r"(  <object id=\"\d+\">.*?</object>\n)", cfg, re.S):
            obj = re.sub(r'<object id="(\d+)">', lambda m: f'<object id="{new_id[int(m.group(1))]}">', obj)
            cfg_objs.append(re.sub(r'<part id="(\d+)"', lambda m: f'<part id="{new_id[int(m.group(1))]}"', obj))
        asm = re.search(r"<assemble>\n(.*?)\s*</assemble>", cfg, re.S)
        if asm:
            assemble.append(re.sub(r'object_id="(\d+)"', lambda m: f'object_id="{new_id[int(m.group(1))]}"', asm.group(1)) + "\n")
        ps = json.loads(z["Metadata/project_settings.config"])
        for k in wipe:
            vals = ps.get(k, [])
            wipe[k] += (vals + [vals[-1]] * count)[:count] if vals else []

    files["3D/3dmodel.model"] = (f'{head}\n <resources>\n{"".join(resources)} </resources>\n'
                                 f' <build p:UUID="{uuid.uuid4()}">\n{"".join(items)} </build>\n</model>\n').encode()
    files["3D/_rels/3dmodel.model.rels"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.'
                                            f'openxmlformats.org/package/2006/relationships">\n{"".join(rels)}</Relationships>\n').encode()
    files["Metadata/model_settings.config"] = (f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n{"".join(cfg_objs)}'
                                               f'{"".join(plates)}  <assemble>\n{"".join(assemble)}  </assemble>\n</config>\n').encode()
    ps_text = first["Metadata/project_settings.config"].decode()
    for k, vals in wipe.items():
        m = re.search(rf'("{k}": \[)(\s*)("[^"]*")(.*?)(\s*\])', ps_text, re.S)
        if m and vals:
            ps_text = ps_text.replace(m.group(0), m.group(1) + m.group(2) + ("," + m.group(2)).join(
                f'"{v}"' for v in vals) + m.group(5))
    json.loads(ps_text)
    files["Metadata/project_settings.config"] = ps_text.encode()
    empty = {"nozzle_sequence": [], "optimal_assignment": [], "sequence": []}
    files["Metadata/filament_sequence.json"] = json.dumps({f"plate_{n}": empty for n in range(1, total + 1)}).encode()
    order = ["[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model", "3D/_rels/3dmodel.model.rels"]
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for n in order + sorted(n for n in files if n not in order):
            if n in files:
                z.writestr(n, files[n])
    return path
