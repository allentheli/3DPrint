#!/usr/bin/env python3
"""Flick Clash 彈指之鬥: the storage box's lid art.

Allen, 2026-12-13: "make a storage box for it ... two compartments that would fit the 14 pieces (two identical teams)";
he made the box himself with MakerWorld's customizable slide-lid box (model 1613400, its Parametric Model Maker) and
sent the file: 120 x 105 x 30 mm outside, 4 mm walls, a 2 mm floor, a dovetail slide lid, and a 2 mm divider across the
middle (the customizer's own), so each team gets 55 x 97 mm, 24 mm deep under the lid. "then once we have it then you
can design the top"; the name he picked: "lets go with Flick Clash 彈指之鬥".

The lid as his file has it: a 3.5 mm tongue that slides in the box's track, a 1 mm plate on top, and on that a 2 mm
rim round a recess (another box stacks in it). The art goes in the recess floor, inlaid flush 0.6 mm in a second
colour (the lid prints tongue down, so the art is its top three 0.2 mm layers): FLICK CLASH, 彈指之鬥, 現代鬥片 and two
cat-cats facing each other (the cat-cat top's own outline, from `cat_tops_3d.py`). Everything else is his file
untouched: the box and divider are one object, the lid and the art another, with his object settings (no brim,
zig-zag infill), 0.2 mm layers and Arachne walls for the letters; supports on the lid only (its plate overhangs its
tongue by 4 mm; the box has nothing past 60 degrees). `makerworld_set.py` puts them on plates 3 and 4 of the
MakerWorld file.

    python battle-discs/box_lid.py <his box .3mf> [--cutouts output/battle-discs/cat-tops] [--template his X2D .3mf]

writes output/battle-discs/box/: `flick-clash-box.3mf` (box and lid on one plate, clear of the prime tower), the lid
STLs, `lid.png` (the art seen from above), a mock-up picture and checks.json. His box file comes from MakerWorld and
stays out of git, like every download.
"""

from __future__ import annotations

import argparse
import json
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import manifold3d as m3d
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))
import cat_tops_3d as CT  # noqa: E402
import taipei101_gift_box as G  # noqa: E402

M, CS = m3d.Manifold, m3d.CrossSection
ROUND = m3d.JoinType.Round
OUT = ROOT / "output" / "battle-discs" / "box"
INLAY = 0.6
MARGIN = 4.0                 # art kept this far in from the recess wall
CAT_SCALE = 1.3              # the cat-cats on the lid, 1.3 times the top (34 x 42 mm)
MIN_STROKE = 0.45            # as on the printed cat tops: thinner strokes are widened to this
BOX_FILAMENT, ART_FILAMENT = 1, 5   # his X2D project's list: 1 white, 5 black; he picks the real ones in Bambu Studio
NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02",
      "p": "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"}


def matrix(s: str | None) -> np.ndarray:
    """A 3MF transform (12 numbers, points as rows: p' = p @ A + t) as a 4x4 for column points."""
    if not s:
        return np.eye(4)
    v = [float(x) for x in s.split()]
    out = np.eye(4)
    out[:3, :3] = np.array(v[:9]).reshape(3, 3).T
    out[:3, 3] = v[9:12]
    return out


def read_meshes(path: Path) -> list[trimesh.Trimesh]:
    """Every mesh of the file's build, in plate coordinates (components and their transforms followed)."""
    z = zipfile.ZipFile(path)
    models = {}

    def model(name):
        if name not in models:
            models[name] = ET.fromstring(z.read(name.lstrip("/")))
        return models[name]

    def obj(name, oid):
        for o in model(name).iter(f"{{{NS['m']}}}object"):
            if o.get("id") == oid:
                return o

    def collect(name, oid, T):
        o = obj(name, oid)
        mesh = o.find("m:mesh", NS)
        if mesh is not None:
            V = np.array([[float(v.get(a)) for a in "xyz"] for v in mesh.iter(f"{{{NS['m']}}}vertex")])
            F = np.array([[int(t.get(a)) for a in ("v1", "v2", "v3")] for t in mesh.iter(f"{{{NS['m']}}}triangle")])
            Vh = np.c_[V, np.ones(len(V))] @ T.T
            yield trimesh.Trimesh(Vh[:, :3], F, process=False)
        comps = o.find("m:components", NS)
        for c in ([] if comps is None else comps):
            sub = c.get(f"{{{NS['p']}}}path") or name
            yield from collect(sub, c.get("objectid"), T @ matrix(c.get("transform")))

    top = "3D/3dmodel.model"
    out = []
    for item in model(top).iter(f"{{{NS['m']}}}item"):
        out += list(collect(top, item.get("objectid"), matrix(item.get("transform"))))
    return out


def to_m(t: trimesh.Trimesh) -> M:
    return M(m3d.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))


def bodies(path: Path) -> dict[str, M]:
    """His box file's three bodies: the box (tallest), the lid (wide and flat) and the divider(s) (thin)."""
    parts = []
    for t in read_meshes(path):
        parts += t.split(only_watertight=False)
    parts = [to_m(p) for p in parts]
    size = lambda m: np.subtract(m.bounding_box()[3:], m.bounding_box()[:3])
    box = max(parts, key=lambda m: size(m)[2])
    rest = [p for p in parts if p is not box]
    lid = max(rest, key=lambda m: size(m)[0] * size(m)[1])
    others = [p for p in rest if p is not lid]
    return dict(box=M.batch_boolean([box] + others, m3d.OpType.Add), lid=lid, dividers=len(others),
                box_alone=box, divider=M.batch_boolean(others, m3d.OpType.Add) if others else M())


def recess(lid: M) -> tuple[float, CS]:
    """(height of the recess floor, the floor's shape): the lid's top face at its middle, and what is open there."""
    b = lid.bounding_box()
    mid = ((b[0] + b[3]) / 2, (b[1] + b[4]) / 2)
    lo, hi = b[2], b[5]
    # the topmost z where the middle is solid (the slice there holds the middle point)
    zs = np.arange(lo + 0.05, hi, 0.05)
    solid = [z for z in zs if _covers(lid.slice(float(z)), mid)]
    floor = max(solid) + 0.025
    floor = round(floor / 0.05) * 0.05
    above = lid.slice(floor + 0.1)
    footprint = lid.project()
    hole = footprint - above
    parts = [p for p in hole.decompose() if _covers(p, mid)]
    return floor, parts[0]



def _covers(cs: CS, pt) -> bool:
    return (cs ^ CS.square((0.02, 0.02), True).translate(pt)).area() > 1e-5


def text_cs(text: str, height_mm: float, font=G.LATIN) -> CS:
    """`taipei101_gift_box.text_cs`, read even-odd in either manifold3d (4.0 dropped FillRule for CrossSection.even_odd)."""
    from PIL import Image, ImageDraw, ImageFont
    import cv2
    f = ImageFont.truetype(font[0], 480, index=font[1])
    l, t, r_, b = f.getbbox(text)
    pad = 20
    img = Image.new("L", (r_ - l + 2 * pad, b - t + 2 * pad), 0)
    ImageDraw.Draw(img).text((pad - l, pad - t), text, fill=255, font=f)
    mask = (np.asarray(img) > 127).astype(np.uint8)
    contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)
    ys, xs = np.nonzero(mask)
    k = height_mm / (ys.max() - ys.min() + 1)
    cx, cy = (xs.max() + xs.min()) / 2, (ys.max() + ys.min()) / 2
    polys = [np.stack([(c[:, 0, 0] - cx) * k, -(c[:, 0, 1] - cy) * k], 1) for c in contours if len(c) >= 3]
    cs = CS.even_odd(polys) if hasattr(CS, "even_odd") else CS(polys, m3d.FillRule.EvenOdd)
    return cs.simplify(0.01)


def cat_outline(cutouts: Path) -> CS:
    """The cat-cat top's outline as seen from above (its outline part), centred."""
    solid, parts, info = CT.build(cutouts, "catcat")
    line = parts[0][2]
    cs = line.project()
    b = cs.bounds()
    return cs.translate((-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2))


def art(floor: CS, cat: CS) -> tuple[CS, dict]:
    """The lid art in the recess floor, centred in it, reading along the box's length (x)."""
    fb = floor.bounds()
    cx, cy = (fb[0] + fb[2]) / 2, (fb[1] + fb[3]) / 2
    w, h = fb[2] - fb[0], fb[3] - fb[1]
    # The lid as handed over on 2026-12-13 and printed (Allen, 2026-12-14: "don't change the lid, since I already am
    # printing it so it needs to match"): FLICK CLASH, 彈指之鬥, 現代鬥片, then the two cat-cats. No BATTLE DISC GAME.
    title = G.fit_width(text_cs("FLICK CLASH", 11.0), w - 6)
    hanzi = G.fit_width(text_cs("彈指之鬥", 14.0, G.HANZI), w - 6)
    sub = text_cs("現代鬥片", 8.0, G.HANZI)
    cat = cat.scale((CAT_SCALE, CAT_SCALE))         # its strokes at least as wide as on the printed tops
    cw, ch = np.subtract(cat.bounds()[2:], cat.bounds()[:2])
    tb, hb, sb = title.bounds(), hanzi.bounds(), sub.bounds()
    y_title = h / 2 - (tb[3] - tb[1]) / 2
    y_hanzi = y_title - (tb[3] - tb[1]) / 2 - 4.5 - (hb[3] - hb[1]) / 2
    y_sub = y_hanzi - (hb[3] - hb[1]) / 2 - 3.5 - (sb[3] - sb[1]) / 2
    y_cats = -h / 2 + ch / 2
    dx = w / 2 - cw / 2
    left = cat.translate((-dx, y_cats))
    right = cat.mirror((1, 0)).translate((dx, y_cats))     # the two teams, face to face
    pieces = [title.translate((0, y_title)), hanzi.translate((0, y_hanzi)), sub.translate((0, y_sub)), left, right]
    # nothing may touch: every two pieces at least 1.5 mm apart
    crowded = [(i, j) for i in range(len(pieces)) for j in range(i + 1, len(pieces))
               if not (pieces[i].offset(0.75, ROUND) ^ pieces[j].offset(0.75, ROUND)).is_empty()]
    out = CS.batch_boolean(pieces, m3d.OpType.Add).translate((cx, cy))
    # strokes thinner than MIN_STROKE (what an opening by half of it takes away) widened, as on the tops
    # (only bits of some size: an opening also nibbles every sharp corner, by hundredths of a mm2)
    opened = lambda cs: cs.offset(-MIN_STROKE / 2, ROUND).offset(MIN_STROKE / 2, ROUND)
    thin_bits = lambda cs: [p for p in (cs - opened(cs)).decompose() if p.area() > 0.05]
    bits = thin_bits(out)
    if bits:
        out = out + CS.batch_boolean([p.offset(0.15, ROUND) for p in bits], m3d.OpType.Add)
    thin = CS.batch_boolean(thin_bits(out), m3d.OpType.Add) if thin_bits(out) else CS()
    info = dict(art_mm=[round(v, 1) for v in np.subtract(out.bounds()[2:], out.bounds()[:2])],
                floor_mm=[round(fb[2] - fb[0], 1), round(fb[3] - fb[1], 1)], widened=len(bits),
                thin_area_mm2=round(thin.area(), 2), art_area_mm2=round(out.area(), 1), crowded=crowded)
    return out, info


def picture(lid: M, inlay: M, floor: CS, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.path import Path as MPath
    from matplotlib.patches import PathPatch
    fig, ax = plt.subplots(figsize=(7, 6.2))
    for cs, fc, ec in ((lid.project(), "#e8e2d4", "#555"), (floor, "#f6f1e6", "#999"), (inlay.project(), "#222", "none")):
        # one compound path, so the holes (letter counters, the cats' insides) stay open
        mp = MPath.make_compound_path(*[MPath(np.vstack([q, q[:1]]), closed=True) for q in map(np.asarray, cs.to_polygons())])
        ax.add_patch(PathPatch(mp, fc=fc, ec=ec, lw=0.6))
    b = lid.bounding_box()
    ax.set_xlim(b[0] - 3, b[3] + 3)
    ax.set_ylim(b[1] - 3, b[4] + 3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Lid seen from above (as printed and as it sits on the box)", fontsize=10)
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def lid_parts(box: Path, cutouts: Path) -> dict:
    """His box file's bodies, his lid with the art pocketed out (`lid_body`) and the art itself, as in his file."""
    B = bodies(box)
    lid = B["lid"]
    floor_z, floor = recess(lid)
    shape, info = art(floor.offset(-MARGIN, ROUND), cat_outline(cutouts))
    pocket = (shape ^ floor.offset(-0.5, ROUND)).extrude(INLAY + 0.01).translate((0, 0, floor_z - INLAY))
    return dict(bodies=B, lid=lid, lid_body=lid - pocket, art=pocket ^ lid, floor=floor, floor_z=floor_z, info=info)


# His box needs no supports (nothing past 60 degrees, checked); the lid does, under the 4 mm ledge where its plate
# overhangs the tongue. Otherwise his object settings: no brim, zig-zag infill; 0.2 mm and Arachne for the letters.
BOX_SETTINGS = {"enable_support": "0", "sparse_infill_pattern": "zig-zag", "brim_type": "no_brim",
                "layer_height": "0.2", "wall_generator": "arachne"}
LID_SETTINGS = {**BOX_SETTINGS, "enable_support": "1"}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("box", type=Path, help="his slide-lid box file from MakerWorld's customizer (.3mf)")
    ap.add_argument("--cutouts", type=Path, default=ROOT / "output" / "battle-discs" / "cat-tops")
    ap.add_argument("--template", type=Path, help="his X2D project, for his printer and filament list")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    P = lid_parts(a.box, a.cutouts)
    B, lid, lid_body, inlay, floor, floor_z, info = (P[k] for k in ("bodies", "lid", "lid_body", "art", "floor",
                                                                      "floor_z", "info"))
    # on the plate: box at the back left, lid at the front left, clear of the prime tower (x 185-245, y 10-70)
    lb, bb = lid.bounding_box(), B["box"].bounding_box()
    to_lid = (10 - lb[0], 10 - lb[1], -lb[2])
    to_box = (10 - bb[0], 256 - 10 - bb[4], -bb[2])
    placed = dict(box=B["box"].translate(to_box), lid=lid_body.translate(to_lid), art=inlay.translate(to_lid))
    for n, m in placed.items():
        mm = m.to_mesh()
        trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts)).export(a.out / f"{n}.stl")
    # checks
    problems = []
    for n, m in placed.items():
        if m.status() != m3d.Error.NoError or m.is_empty():
            problems.append(f"{n}: not a good solid")
    if len(lid_body.decompose()) != 1:
        problems.append("lid: more than one piece")
    if abs(lid_body.volume() + inlay.volume() - lid.volume()) > 0.05:
        problems.append("lid and art do not add up to his lid")
    if info["thin_area_mm2"] > 1.0:
        problems.append(f"art: {info['thin_area_mm2']} mm2 of strokes under {MIN_STROKE} mm")
    if info["crowded"]:
        problems.append(f"art: pieces closer than 1.5 mm: {info['crowded']}")
    pb = [m.bounding_box() for m in placed.values()]
    if min(b[0] for b in pb) < 0 or min(b[1] for b in pb) < 0 or max(b[3] for b in pb) > 256 or max(b[4] for b in pb) > 256:
        problems.append("off the plate")
    if any(b[3] > 185 and b[1] < 75 for b in pb):
        problems.append("on the prime tower's spot")
    info.update(floor_z=round(floor_z, 2), lid_g=round(lid_body.volume() * 1.24e-3, 1),
                art_g=round(inlay.volume() * 1.24e-3, 2), box_g=round(B["box"].volume() * 1.24e-3, 1),
                dividers=B["dividers"], problems=problems)
    picture(lid_body, inlay, floor, a.out / "lid.png")
    import bambu_project as BP
    objects = [dict(name="flick-clash-box", plate=1, settings=BOX_SETTINGS, parts=[("box", placed["box"], BOX_FILAMENT)]),
               dict(name="flick-clash-lid", plate=1, settings=LID_SETTINGS,
                    parts=[("lid", placed["lid"], BOX_FILAMENT), ("art", placed["art"], ART_FILAMENT)])]
    meta = {"Title": "Flick Clash storage box", "ProfileTitle": "Flick Clash storage box"} if a.template else None
    path = BP.write_project(objects, ["Flick Clash box"], a.out / "flick-clash-box.3mf", a.template, metadata=meta,
                            wipe_tower=[(185.0, 10.0)] if a.template else None)
    info["file"] = str(path)
    (a.out / "checks.json").write_text(json.dumps(info, indent=1, ensure_ascii=False))
    print(json.dumps(info, indent=1, ensure_ascii=False))
    return info


if __name__ == "__main__":
    main()
