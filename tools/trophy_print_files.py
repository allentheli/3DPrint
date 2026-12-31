"""Allen's two trophies with name plaques (made in another chat, 2026-12-31), as print files for his X2D.

    python -I tools/trophy_print_files.py <4_Trophies_2.3mf> [--out output/trophies]

Writes `1-trophies.3mf` (both trophies) and `2-plaques.3mf`. The shapes are his; the settings on the pieces and the
plates change, and a small slope goes under the tips of the heart and the star, which started in the air about 1 mm
out from the bowl (Bambu Studio then asked for supports, 2026-12-31). `--as-drawn` leaves the slopes out.

    ... <his .3mf> --name "<name>" --font <Poppins 700 .woff2>

also writes `2-plaques-<name>.3mf`: the name as a new top line on both plaques, in the plaques' own font (Poppins Bold,
OFL: `npm pack @fontsource/poppins`; needs `pip install fonttools brotli`). The plaque keeps its size and its slot fit, so
the other lines shrink a little (`NAME_ROWS`) and move down; the letters are his own shapes, scaled.

    ... --name "<name>" --font <...> --awards "BOOK PRINCESS|BEST IDEAS|MOST ORIGINAL/JOKES" "..."

makes more small trophies (Allen, 2026-12-31: "4 more small trophies"), one per award text: `3-small-trophies.3mf` with
the trophies, and `4-plaques.3mf` with their new plaques plus the two old ones (named if `--name` is given). Each
plaque is a list with a red star as the bullet: `|` starts the next award, `/` breaks a line (needs `pip install uharfbuzz`).

One file per plate: without his project file as a template, Bambu Studio opens every plate on one. Open with File > Open
Project (importing as geometry only drops the settings on the pieces).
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


# With a name on top: letter height of each line from the top (mm; the name first), and the bare edge above and below.
NAME_ROWS = {"Big": ((6.4, 5.6, 6.2, 5.2), 1.9), "Small": ((5.4, 4.4, 6.4, 4.4, 4.0), 1.6)}
LETTER_DEPTH = 0.6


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


def text_line(text: str, font_path: Path) -> m3d.CrossSection:
    """`text` in a font file, letters one unit tall (the height of an H), left edge and baseline at 0."""
    from fontTools.pens.basePen import BasePen
    from fontTools.ttLib import TTFont

    class Flat(BasePen):
        def __init__(self, glyphs):
            super().__init__(glyphs)
            self.loops = []

        def _moveTo(self, p):
            self.loops.append([p])

        def _lineTo(self, p):
            self.loops[-1].append(p)

        def _curveToOne(self, a, b, c):
            p, a, b, c = (np.array(q, float) for q in (self._getCurrentPoint(), a, b, c))
            self.loops[-1] += [tuple((1 - t) ** 3 * p + 3 * (1 - t) ** 2 * t * a + 3 * (1 - t) * t * t * b + t ** 3 * c)
                               for t in np.linspace(0, 1, 13)[1:]]

    font = TTFont(font_path)
    glyphs, names, x, out = font.getGlyphSet(), font.getBestCmap(), 0.0, m3d.CrossSection()
    for ch in text:
        g = glyphs[names[ord(ch)]]
        pen = Flat(glyphs)
        g.draw(pen)
        loops = [np.array(c, float) for c in pen.loops]
        turn = sum((np.roll(c[:, 0], 1) * c[:, 1] - c[:, 0] * np.roll(c[:, 1], 1)).sum() for c in loops)
        if loops:
            out = out + m3d.CrossSection([c[::-1] if turn < 0 else c for c in loops]).translate((x, 0))
        x += g.width
    cap = 1 / font["OS/2"].sCapHeight
    return out.translate((-out.bounds()[0], 0)).scale((cap, cap))


def rows(cs: m3d.CrossSection) -> list[m3d.CrossSection]:
    """The letters of a plaque grouped into its lines, first line first (the plaque lies face down, top at low y)."""
    parts = sorted(((c.bounds()[1] + c.bounds()[3]) / 2, i, c) for i, c in enumerate(cs.decompose()))
    out, last = [], None
    for y, _, c in parts:
        if last is None or y - last > 2.5:
            out.append(c)
        else:
            out[-1] = out[-1] + c
        last = y
    return out


def name_on_plaque(size: str, meshes: list[m3d.Manifold], name: str, font: Path) -> list[m3d.Manifold]:
    """[plate, blue letters, red marks] of one plaque with `name` as a new top line."""
    plate, blue, red = meshes
    full = plate + blue + red
    x0, y0, _, x1, y1, _ = full.bounding_box()
    heights, edge = NAME_ROWS[size]
    old, marks = rows(blue.slice(LETTER_DEPTH / 2)), red.slice(LETTER_DEPTH / 2)
    assert len(old) == len(heights) - 1, (size, len(old))
    gap = (y1 - y0 - 2 * edge - sum(heights)) / (len(heights) - 1)
    y, mid = y0 + edge, (x0 + x1) / 2
    top = text_line(name, font).scale((heights[0], -heights[0]))
    b = top.bounds()
    new = top.translate((mid - (b[0] + b[2]) / 2, y + heights[0]))  # capitals fill the line's height
    new_marks = m3d.CrossSection()
    mark_y = (marks.bounds()[1] + marks.bounds()[3]) / 2
    y += heights[0] + gap
    for line, h in zip(old, heights[1:]):
        b = line.bounds()
        tall = b[3] - b[1]
        s = h / tall
        at = lambda c: c.translate((-mid, -b[1])).scale((s, s)).translate((mid, y))
        new = new + at(line)
        if b[1] < mark_y < b[3]:
            new_marks = at(marks)
        y += h + gap
    cut = lambda c: c.extrude(LETTER_DEPTH)
    pocket = (new + new_marks).extrude(LETTER_DEPTH + 1).translate((0, 0, -1))
    return [full - pocket, cut(new), cut(new_marks)]


def named_plaques(model: str, name: str, font: Path) -> str:
    pat = r'(<object id="\d+" name="%s"[^>]*>)<mesh>(.*?)</mesh>'
    for size in NAME_ROWS:
        keys = [f"{size} plaque", f"{size} plaque blue", f"{size} plaque red"]
        found = [re.search(pat % k, model, re.S) for k in keys]
        meshes = [m3d.Manifold(m3d.Mesh(
            np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', f.group(2)), np.float32),
            np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', f.group(2)), np.uint32))) for f in found]
        for k, m in zip(keys, name_on_plaque(size, meshes, name, font)):
            xml = mesh_xml(m)
            model = re.sub(pat % k, lambda f: f.group(1) + xml, model, count=1, flags=re.S)
    return model


def read_mesh(model: str, name: str) -> m3d.Manifold:
    body = re.search(r'<object id="\d+" name="%s"[^>]*><mesh>(.*?)</mesh>' % name, model, re.S).group(1)
    return m3d.Manifold(m3d.Mesh(
        np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', body), np.float32),
        np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', body), np.uint32)))


def kerned_line(text: str, font_path: Path) -> m3d.CrossSection:
    """`text_line` with the font's own spacing between letter pairs (AT, VP, MA): letters one unit tall."""
    import io

    import uharfbuzz as hb
    from fontTools.ttLib import TTFont

    font = TTFont(font_path)
    font.flavor = None
    raw = io.BytesIO()
    font.save(raw)
    shaper = hb.Font(hb.Face(raw.getvalue()))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(shaper, buf, {"kern": True})
    cap, x, out = font["OS/2"].sCapHeight, 0.0, m3d.CrossSection()
    for ch, pos in zip(text, buf.glyph_positions):
        if ch != " ":
            left = font["hmtx"][font.getBestCmap()[ord(ch)]][1]
            g = text_line(ch, font_path)
            out = out + g.translate(((x + pos.x_offset + left) / cap, 0))
        x += pos.x_advance
    return out.translate((-out.bounds()[0], 0))


# New plaques: a list, one of his red stars as the bullet of each award (Allen: "like bullet points for each, so it's not
# reading like it's one thing"). Star size, space after it, widest star + words, tallest and smallest letters, edge (mm).
BULLET, BULLET_SPACE, LIST_WIDTH, LETTERS_MAX, LETTERS_MIN, AWARD_EDGE = 3.7, 1.1, 42.4, 3.9, 3.3, 2.1
LINE_GAP, AWARD_GAP = 1.05, 2.6  # mm at least: between the lines of one award, and between two awards


def award_plaque(meshes: list[m3d.Manifold], text: str, font: Path) -> list[m3d.Manifold]:
    """[plate, blue letters, red stars] of a small plaque with a list of awards, all letters the same size."""
    plate, blue, red = meshes
    full = plate + blue + red
    x0, y0, _, x1, y1, _ = full.bounding_box()
    star = red.slice(LETTER_DEPTH / 2).decompose()[0]
    sb = star.bounds()
    star = star.translate((-(sb[0] + sb[2]) / 2, -(sb[1] + sb[3]) / 2)).scale((BULLET / (sb[3] - sb[1]),) * 2)
    lines = [(i, k == 0, kerned_line(w.strip(), font))
             for i, award in enumerate(text.split("|")) for k, w in enumerate(award.split("/"))]
    widest = max(cs.bounds()[2] for *_, cs in lines)
    gaps = [AWARD_GAP if a[0] != b[0] else LINE_GAP for a, b in zip(lines, lines[1:])]
    room = y1 - y0 - 2 * AWARD_EDGE
    h = min(LETTERS_MAX, (LIST_WIDTH - BULLET - BULLET_SPACE) / widest, (room - sum(gaps)) / len(lines))
    assert h >= LETTERS_MIN, (text, h)
    spare = room - sum(gaps) - h * len(lines)             # what is left goes mostly between the awards
    awards = lines[-1][0]
    inner = min(spare * 0.2 / max(1, len(gaps) - awards), 0.5) if len(gaps) > awards else 0.0
    outer = min((spare - inner * (len(gaps) - awards)) / awards, 2.0)
    gaps = [g + (outer if g == AWARD_GAP else inner) for g in gaps]
    y = (y0 + y1 - h * len(lines) - sum(gaps)) / 2
    left = (x0 + x1 - BULLET - BULLET_SPACE - widest * h) / 2
    new, stars = m3d.CrossSection(), m3d.CrossSection()
    for (_, first, cs), gap in zip(lines, gaps + [0]):
        new = new + cs.scale((h, -h)).translate((left + BULLET + BULLET_SPACE, y + h))
        if first:
            stars = stars + star.translate((left + BULLET / 2, y + h / 2))
        y += h + gap
    print(text, "letters %.1f mm, gaps" % h, [round(g, 1) for g in gaps])
    cut = lambda c: c.extrude(LETTER_DEPTH)
    pocket = (new + stars).extrude(LETTER_DEPTH + 1).translate((0, 0, -1))
    return [full - pocket, cut(new), cut(stars)]


def ranges_xml(count: int) -> str:
    """The same layer heights on every object of the plate: the prime tower needs that."""
    def rng(a, b, h):
        return (f'<range min_z="{a:g}" max_z="{b:g}"><option opt_key="extruder">0</option>'
                f'<option opt_key="layer_height">{h:g}</option></range>')
    body = "".join(f'<object id="{i + 1}">{rng(0, SPLIT, 0.2)}{rng(SPLIT, 201, CUP_LAYER)}</object>' for i in range(count))
    return f'<?xml version="1.0" encoding="UTF-8"?><objects>{body}</objects>'


def place(parts: list[m3d.Manifold], x: float, y: float) -> list[m3d.Manifold]:
    """The parts of one piece moved together, so its middle is at x, y."""
    b = np.array([p.bounding_box() for p in parts])
    cx, cy = (b[:, 0].min() + b[:, 3].max()) / 2, (b[:, 1].min() + b[:, 4].max()) / 2
    return [p.translate((x - cx, y - cy, 0)) for p in parts]


def write_plate(out: Path, rest: dict, pieces: list[tuple], settings: dict, ranges: bool) -> None:
    """One plate. Every piece: (name, [(part name, filament, settings, shape)]); each piece has its own shapes."""
    objs, tops, items, cfg, n = "", "", "", "", 1
    for name, parts in pieces:
        comps, pcfg = "", ""
        for pname, ext, extra, shape in parts:
            objs += f'<object id="{n}" name="{pname}" type="model">{mesh_xml(shape)}</object>'
            comps += f'<component objectid="{n}"/>'
            pcfg += f'<part id="{n}" subtype="normal_part">{meta({"name": pname, "extruder": ext, **extra})}</part>'
            n += 1
        objs += f'<object id="{n}" name="{name}" type="model"><components>{comps}</components></object>'
        items += f'<item objectid="{n}"/>'
        cfg += f'<object id="{n}">{meta({"name": name, "extruder": parts[0][1], **settings})}{pcfg}</object>'
        n += 1
    files = {**rest, "3D/3dmodel.model": '<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>'
             f'{objs}</resources><build>{items}</build></model>',
             "Metadata/model_settings.config": f'<?xml version="1.0" encoding="UTF-8"?><config>{cfg}</config>'}
    if ranges:
        files["Metadata/layer_config_ranges.xml"] = ranges_xml(len(pieces))
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f, b in files.items():
            z.writestr(f, b)


def more_small_trophies(src: Path, out: Path, awards: list[str], name: str, font: Path) -> list[Path]:
    with zipfile.ZipFile(src) as z:
        model = z.read("3D/3dmodel.model").decode()
        rest = {n: z.read(n) for n in ("[Content_Types].xml", "_rels/.rels")}
    model = re.sub(r"<metadatagroup>.*?</metadatagroup>", "", model, flags=re.S)
    plinth = read_mesh(model, "Small plinth")
    cup, spots = slope_under_tips(read_mesh(model, "Small cup"), SPLIT + 20)
    print("Small cup slopes under", spots)
    # Two across, in the middle of the 256 mm plate with the back left free for the prime tower.
    trophies = []
    for i in range(len(awards)):
        a, b = place([plinth, cup], 128 + (-46, 46)[i % 2], 82 + 66 * (i // 2))
        trophies.append((f"Small trophy {i + 1}", [("Small plinth", "1", PLINTH, a), ("Small cup", "2", CUP, b)]))
    paths = [out / "3-small-trophies.3mf", out / "4-plaques.3mf"]
    write_plate(paths[0], rest, trophies, TROPHY, True)
    old = {s: [read_mesh(model, f"{s} plaque{c}") for c in ("", " blue", " red")] for s in ("Small", "Big")}
    todo = [(f"Plaque {i + 1}", award_plaque(old["Small"], t.upper(), font)) for i, t in enumerate(awards)]
    for s in ("Small", "Big"):
        todo.append((f"{s} plaque{' ' + name if name else ''}", name_on_plaque(s, old[s], name.upper(), font) if name else old[s]))
    plaques = []
    for i, (label, (p, b, r)) in enumerate(todo):
        p, b, r = place([p, b, r], 128 + (-60, 0, 66)[i % 3], 85 + 42 * (i // 3))
        plaques.append((label, [(label, "2", {}, p), (label + " blue", "1", {}, b), (label + " red", "3", {}, r)]))
    write_plate(paths[1], rest, plaques, PLAQUE, False)
    return paths


def build(src: Path, out: Path, names: list[str], ranges: bool, ease: bool = False,
          new_name: str = "", font: Path | None = None) -> None:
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
    if new_name:
        model = named_plaques(model, new_name, font)
    files = {**rest, "3D/3dmodel.model": model,
             "Metadata/model_settings.config": f'<?xml version="1.0" encoding="UTF-8"?><config>{"".join(objs)}</config>'}
    if ranges:
        files["Metadata/layer_config_ranges.xml"] = ranges_xml(len(names))
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for n, b in files.items():
            z.writestr(n, b)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("source", type=Path)
    ap.add_argument("--out", type=Path, default=Path("output/trophies"))
    ap.add_argument("--as-drawn", action="store_true", help="no slopes under the emblems' tips")
    ap.add_argument("--name", default="", help="also write the plaques with this name as a new top line")
    ap.add_argument("--font", type=Path, help="the plaques' font, Poppins 700 (.woff2 or .ttf)")
    ap.add_argument("--awards", nargs="+", default=[], help="more small trophies, one per award text")
    a = ap.parse_args()
    build(a.source, a.out / "1-trophies.3mf", ["Big plinth", "Small plinth"], True, not a.as_drawn)
    build(a.source, a.out / "2-plaques.3mf", ["Small plaque", "Big plaque"], False)
    print("wrote", a.out / "1-trophies.3mf", "and", a.out / "2-plaques.3mf")
    if a.name:
        named = a.out / f"2-plaques-{a.name.lower()}.3mf"
        build(a.source, named, ["Small plaque", "Big plaque"], False, new_name=a.name.upper(), font=a.font)
        print("wrote", named)
    if a.awards:
        print("wrote", *more_small_trophies(a.source, a.out, a.awards, a.name, a.font))
