"""Battle disc test pieces (battle-discs/make_test_pieces.py): every part in the table builds as one watertight
solid, the exported STL measures as its row says (size, thickness, lift and width of each edge, engravings), and a
part built wrong is caught."""
import dataclasses
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "battle-discs"))

import make_test_pieces as TP  # noqa: E402


def test_every_part_builds_and_measures_as_the_table(tmp_path):
    assert TP.main(["--out", str(tmp_path), "--no-pictures"]) == 0
    names = sorted(p.name for p in (tmp_path / "stl").glob("*.stl"))
    assert names == sorted([f"P{i}.stl" for i in range(1, 15)] + ["P15_base.stl", "P15_foot.stl"])
    assert (tmp_path / "battle-discs-job1.3mf").exists()          # main() returns 1 if a piece is off the plate


def test_everything_fits_on_one_plate():
    parts = TP.read_table()
    pos = TP.plate_layout([p.part for p in parts])
    xs = [x for x, _ in pos.values()]
    ys = [y for _, y in pos.values()]
    assert min(xs) - 23 > 5 and max(xs) + 23 < 251 and min(ys) - 20 > 5 and max(ys) + 20 < 251


def test_masses_match_the_brief():
    parts = {p.part: p for p in TP.read_table()}
    masses = {k: TP.to_trimesh(TP.build(parts[k])).volume / 1000 * TP.DENSITY for k in ("P1", "P4")}
    assert masses["P1"] == pytest.approx(2.4, abs=0.1)      # brief: solid discs from about 2.4 g (P1)
    assert masses["P4"] == pytest.approx(4.6, abs=0.1)      # to 4.6 g (P4)


@pytest.mark.parametrize("name, change", [("P2", dict(upper_edge=(0.6, 0.67))),
                                          ("P14", dict(upper_edge=(0.66, 5.0))),
                                          ("P13", dict(corner_radius=2.5))])
def test_a_wrong_part_is_flagged(name, change):
    good = {p.part: p for p in TP.read_table()}[name]
    bad = dataclasses.replace(good, notes=[], **change)
    assert TP.measure(good, TP.to_trimesh(TP.build(bad)))["flags"]


# ---------------------------------------------------------------- job 2 (battle-discs/job2.py)

import job2 as J2  # noqa: E402


def test_job2_every_part_builds_and_measures_as_the_table(tmp_path):
    assert TP.main(["--job", "2", "--out", str(tmp_path), "--no-pictures"]) == 0     # 1 if any check or plate fails
    names = sorted(p.stem for p in (tmp_path / "stl").glob("*.stl"))
    assert names == sorted([f"B{i}" for i in range(1, 15)] + ["S1"] + [f"TP{i}" for i in range(1, 5)]
                           + [f"C{i}" for i in range(1, 8)])
    # Without Allen's template, one file per plate: Bambu Studio put everything on one plate otherwise.
    assert sorted(p.name for p in tmp_path.glob("*.3mf")) == ["battle-discs-job2-plate1.3mf",
                                                               "battle-discs-job2-plate2.3mf"]


def test_job2_with_his_template_one_file_two_plates(tmp_path):
    """With Allen's X2D project as the template: one file, two plates, the brief's settings on every piece, supports
    only on plate 2, job 2's own title (not his template's) and the prime tower off plate 2's pieces."""
    import json
    import re
    import zipfile
    tpl = tmp_path / "template.3mf"
    with zipfile.ZipFile(tpl, "w") as z:      # a stand-in for his file (which stays out of git)
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("3D/3dmodel.model", '<?xml version="1.0" encoding="UTF-8"?>\n<model>\n'
                   ' <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n'
                   ' <metadata name="Title">Taipei 101 lamp</metadata>\n <resources>\n </resources>\n</model>\n')
        z.writestr("Metadata/model_settings.config", '<config>\n  <plate>\n    <metadata key="plater_id" value="1"/>\n'
                   '    <metadata key="locked" value="false"/>\n  </plate>\n</config>\n')
        z.writestr("Metadata/project_settings.config", json.dumps(
            {"wipe_tower_x": ["137.695"], "wipe_tower_y": ["181.54"], "enable_support": "0"}, indent=4))
    parts = [p for p in J2.read_table() if p.part in ("B1", "C1")]
    solids = {p.part: J2.print_solid(J2.build(p), p) for p in parts}
    path = tmp_path / "job2.3mf"
    assert J2.write_3mf(solids, parts, path, tpl) == []
    assert sorted(f.name for f in tmp_path.glob("*.3mf")) == ["job2.3mf", "template.3mf"]
    with zipfile.ZipFile(path) as z:
        top = z.read("3D/3dmodel.model").decode()
        cfg = z.read("Metadata/model_settings.config").decode()
        ps = json.loads(z.read("Metadata/project_settings.config"))
    assert re.search(r'name="Title">([^<]*)', top).group(1) == J2.PROJECT_METADATA["Title"]
    assert ps["wipe_tower_x"] == ["185", "185"] and ps["wipe_tower_y"] == ["10", "10"]
    assert len(re.findall("<plate>", cfg)) == 2
    objs = {re.search(r'key="name" value="([^"]+)"', o).group(1): o.split("<part")[0]
            for o in re.findall(r'<object id="\d+">(.*?)</object>', cfg, re.S)}
    for name, o in objs.items():
        assert 'key="layer_height" value="0.12"' in o and 'key="sparse_infill_density" value="100%"' in o
    assert "enable_support" in objs["C1"] and "enable_support" not in objs["B1"]


def test_plug_tiles_build_and_measure(tmp_path):
    """The tighter plug tiles (Allen, 2026-12-12: tile 8, 11.8 mm, fit best and could be a little tighter)."""
    assert TP.main(["--job", "2", "--set", "plug-tiles", "--out", str(tmp_path), "--no-pictures"]) == 0
    parts = J2.read_table(J2.SETS["plug-tiles"]["table"])
    assert [(p.part, p.label, float(p.extras["plug"])) for p in parts] == [
        ("TP5", "85", 11.85), ("TP6", "90", 11.90), ("TP7", "95", 11.95), ("TP8", "12", 12.00)]
    assert sorted(f.name for f in tmp_path.glob("*.3mf")) == ["battle-discs-plug-tiles-plate1.3mf"]


def test_job3_builds_and_measures(tmp_path):
    """Job 3 (Allen, 2026-12-12): the four outline bases, each with a tested band, one shared height and no wall (the
    0.3 mm rim, so the band rises to just under the 0.6 x 0.6 top chamfer); C1 with the tested plug. The run measures
    every outline, port, valley, band, rim, hole and plug against the table (exit 0: nothing off)."""
    assert TP.main(["--job", "2", "--set", "job3", "--out", str(tmp_path), "--no-pictures"]) == 0
    old = {p.part: p for p in J2.read_table()}
    new = {p.part: p for p in J2.read_table(J2.SETS["job3"]["table"])}
    assert set(new) == {"R7", "H6", "S7", "F8", "C1b", "C5b"}
    bases = [p for p in new.values() if p.kind == "outline"]
    assert {p.extras["outline"] for p in bases} == set(J2.OB.KINDS)
    tested = {(b.band[1], b.band[2]) for b in old.values() if b.part in [f"B{k}" for k in range(1, 9)]}
    tallest = max(p.band[1] for p in bases)
    for p in bases:                                                                   # "Let's just do no wall"
        assert abs(p.T - p.plate_edge[0] - p.band[1] - J2.RIM_MIN) < 1e-9
    for p in bases:
        assert (p.band[1], p.band[2]) in tested                                       # a band he flicked
        assert abs(p.T - (tallest + J2.RIM_MIN + p.plate_edge[0])) < 1e-9             # one height: the tallest band's
        assert float(p.extras["hole"]) == 12.0 and p.print == "solid"
    res = json.loads((tmp_path / "checks.json").read_text())
    for p in bases:
        assert res[p.part]["narrowest_band_mm"] >= J2.MIN_BAND - 1e-6
    for top in ("C1b", "C5b"):
        assert float(new[top].extras["plug"]) == J2.PLUG_FIT and new[top].print == "supports"
    assert new["C5b"].extras["arms"] == "28"                                         # C5's arm, 8 mm past the base
    assert sorted(f.name for f in tmp_path.glob("*.3mf")) == ["battle-discs-job3-plate1.3mf"]


@pytest.mark.parametrize("name, change", [
    ("S7", dict(band=("straight", 2.54, 8.0))),                          # lift off by 0.06
    ("F8", dict(band=("straight", 2.6, 11.07))),                         # footprint off by 0.07
    ("H6", dict(extras={"outline": "hexagon", "hole": "12.07"})),
    ("R7", dict(T=3.56)),                                                # rim and height off
])
def test_job3_a_wrong_outline_base_is_flagged(name, change):
    good = {p.part: p for p in J2.read_table(J2.SETS["job3"]["table"])}[name]
    bad = dataclasses.replace(good, notes=[], **change)
    b_good, b_bad = J2.build(good), J2.build(bad)
    mesh = J2.J.to_trimesh(J2.print_solid(b_bad, bad))
    assert J2.measure(good, b_good, mesh)["flags"]


def test_pointed_corners_touch_the_circle_at_the_ports():
    """Allen (2026-12-12): crisper hexagon and star. With no port arc each corner is a point (rounded 0.2 mm in plan) on
    the 40 mm circle at a hole corner; the middle stays solid (star valleys still at 16)."""
    import math
    for kind in ("hexagon", "star"):
        loop, _ = J2.OB.outline(kind, 0.0)
        th, r = J2.OB.polar(loop)
        assert r.max() <= 20.0 + 1e-9 and r.min() >= 16.0 - 1e-9
        deg = np.degrees(np.mod(th, 2 * math.pi))
        for port in range(0, 360, 60):
            d = (deg - port + 180) % 360 - 180
            near = np.abs(d) < 25
            k = np.argmax(np.where(near, r, -np.inf))
            assert abs(r[k] - 20.0) < 1e-9 and abs(d[k]) < 1e-6
            assert np.sum(near & (r > 20.0 - 1e-4)) <= 3                              # a point, not an arc
    parts = {p.part: p for p in J2.read_table(J2.SETS["job3"]["table"])}
    assert parts["H6"].extras["port"] == parts["S7"].extras["port"] == "0"


def test_outlines_follow_the_rules():
    """Nothing past the 40 mm circle, six 6 mm ports on the hole's corners, the middle 32 mm solid, valleys at 16."""
    import math
    for kind in J2.OB.KINDS:
        loop, _ = J2.OB.outline(kind)
        th, r = J2.OB.polar(loop)
        assert r.max() <= 20.0 + 1e-9 and r.min() >= 16.0 - 1e-9
        if kind in ("flower", "star"):
            assert abs(r.min() - 16.0) < 1e-6
        if kind != "round":
            deg = np.degrees(np.mod(th, 2 * math.pi))
            for port in range(0, 360, 60):
                d = (deg - port + 180) % 360 - 180
                on = d[(np.abs(d) < 25) & (r > 20 - 1e-6)]
                assert abs(math.radians(on.max() - on.min()) * 20 - 6.0) < 1e-3 and abs(on.max() + on.min()) < 1e-3


def _mass(p):
    return J2.J.to_trimesh(J2.print_solid(J2.build(p), p)).volume / 1000 * J2.DENSITY


def test_job2_masses_match_the_brief():
    parts = {p.part: p for p in J2.read_table()}
    for name, (lo, hi) in (("B1", (3.7, 3.9)), ("B4", (4.0, 4.6)), ("B6", (4.7, 5.6)), ("B10", (3.6, 3.6)),
                           ("B11", (4.2, 4.2)), ("S1", (3.8, 3.8))):
        assert lo - 0.1 <= _mass(parts[name]) <= hi + 0.1, name


def test_job2_plates_hold_what_the_brief_says():
    parts = J2.read_table()
    assert {p.part for p in parts if p.plate == 2} == {f"C{i}" for i in range(1, 8)} | {"B14"}
    assert all((p.print == "supports") == (p.plate == 2) for p in parts)
    rows = {n for plate in J2.PLATE_ROWS.values() for row in plate for it in row
            for n in (it if isinstance(it, tuple) else (it,))}
    assert rows == {p.part for p in parts}


@pytest.mark.parametrize("name, change", [
    ("B4", dict(band=("straight", 1.8, 8.07))),
    ("B9", dict(band=("arc", 1.86, 8.0))),
    ("B12", dict(band=("ramp", 1.8, 10.1))),
    ("B13", dict(extras={"flat": "17.56", "rim-lift": "2.44"})),
    ("S1", dict(extras={"hole": "12.07"})),
    ("TP2", dict(extras={"size": "20", "plug": "11.76"})),
    ("C3", dict(extras={"cap": "40", "wall": "2.5x5.0x124", "plug": "11.7"})),
    ("C5", dict(extras={"cap": "34", "arms": "28.07", "plug": "11.7"})),
])
def test_job2_a_wrong_part_is_flagged(name, change):
    good = {p.part: p for p in J2.read_table()}[name]
    bad = dataclasses.replace(good, notes=[], **change)
    b_good, b_bad = J2.build(good), J2.build(bad)
    mesh = J2.J.to_trimesh(J2.print_solid(b_bad, bad))
    assert J2.measure(good, b_good, mesh)["flags"]


def test_as_printed_photo_takes_out_marker_and_keeps_lines_and_table():
    """A pink-coloured cat shape with a black outline on a white base on a wooden table: the pink becomes white
    plastic, the black line, the white base and the table stay exactly as photographed."""
    import cv2
    import as_printed_photo as AP

    rng = np.random.default_rng(1)
    img = np.zeros((300, 400, 3), np.uint8)
    img[:] = (70, 150, 200)                                      # wood (BGR), with grain
    img = np.clip(img + rng.normal(0, 4, img.shape), 0, 255).astype(np.uint8)
    cv2.circle(img, (200, 150), 110, (238, 240, 236), -1)        # white base
    cv2.circle(img, (200, 150), 70, (20, 20, 22), -1)            # black outline ...
    cv2.circle(img, (200, 150), 62, (190, 150, 240), -1)         # ... round a pink body
    cv2.circle(img, (180, 140), 6, (20, 20, 22), -1)             # an eye
    cv2.rectangle(img, (40, 20), (46, 26), (60, 60, 200), -1)     # a red paint speck on the table, away from pieces
    out, changed, _ = AP.as_printed(img)

    body = np.zeros(img.shape[:2], np.uint8)
    cv2.circle(body, (200, 150), 55, 1, -1)
    cv2.circle(body, (180, 140), 10, 0, -1)
    b, g, r = (out[body > 0].astype(float).mean(0))
    assert min(b, g, r) > 215 and max(b, g, r) - min(b, g, r) < 8     # white, no pink left
    assert out[150 + 66, 200].max() < 60                               # the outline is still black
    same = ~changed
    assert (out[same] == img[same]).all()                              # nothing else touched
    assert not changed[:, :80].any() and not changed[20:27, 40:47].any()   # the table and its speck untouched
    assert not changed[150, 300:315].any()                             # the white base untouched


def test_own_box_is_his_size_and_the_lid_slides_but_does_not_lift():
    """Our own storage box (own_box.py, for MakerWorld): 120 x 105 x 30 mm like his, the lid 6.5 mm tall, the lid in
    place overlaps nothing, slides out of the open end, and the dovetail holds it down; both print with no supports."""
    import own_box as OB

    box = OB.box()
    lid, floor, floor_z = OB.lid()
    bb, lb = box.bounding_box(), lid.bounding_box()
    assert np.allclose(np.subtract(bb[3:], bb[:3]), (120, 105, 30), atol=0.01)
    assert np.allclose(np.subtract(lb[3:], lb[:3]), (120, 105, 6.5), atol=0.01)
    assert len(box.decompose()) == 1 and len(lid.decompose()) == 1
    assert (box ^ lid).volume() < 1e-3
    t = OB.tongue()
    assert all((t.translate((dx, 0, 0)) ^ box).volume() < 1e-3 for dx in (1, 30, 60, 90, 121))
    assert (t.translate((0, 0, 1.0)) ^ box).volume() > 1.0
    fb = floor.bounds()
    assert abs((fb[2] - fb[0]) - 114.2) < 0.01 and abs((fb[3] - fb[1]) - 99.2) < 0.01   # his recess: the same art
    # no supports (Allen, 2026-12-16): the box upright and the lid face down overhang nowhere
    flat = OB.face_down(lid)
    assert abs(flat.bounding_box()[2]) < 1e-6 and abs(flat.bounding_box()[5] - 6.5) < 0.01
    assert OB.overhang(box) < 1.0 and OB.overhang(flat) < 1.0
    assert OB.overhang(lid) > 100                                        # tongue down, its ledge would need them


def test_as_printed_photo_takes_black_and_white_from_the_print_file():
    """A made-up top (a round cat with an outline and a ring eye) photographed turned 10 degrees on a white base,
    with the kids' paint over part of its outline and black paint filling its eye: matched to its print file, the
    outline comes back black and the eye's inside white, as printed."""
    import cv2
    import as_printed_photo as AP

    px_mm = 36.45
    n = 1100
    yy, xx = np.mgrid[0:n, 0:n]
    r = np.hypot(xx - n / 2, yy - n / 2) / px_mm
    re = np.hypot(xx - n / 2 - 5 * px_mm, yy - n / 2 + 4 * px_mm) / px_mm
    labels = np.full((n, n), -1, np.int8)
    labels[r <= 13] = 1
    labels[(r <= 13) & (r > 12)] = 0                                    # the outline
    labels[(re <= 2.2) & (re > 1.4)] = 0                                # a ring eye
    labels[(np.abs(xx - n / 2) < 0.5 * px_mm) & (yy > n / 2) & (r < 12)] = 0   # a line down the middle
    view = dict(labels=labels, kinds=np.ones((n, n), np.uint8), px_mm=px_mm)

    # the photo: 8 px a mm, turned 10 degrees, on a white base on wood
    s = 8.0
    A = cv2.getRotationMatrix2D((n / 2, n / 2), 10, s / px_mm)
    A[:, 2] += np.array([300, 250]) - np.array([n / 2, n / 2])
    img = np.zeros((500, 600, 3), np.uint8)
    img[:] = (70, 150, 200)
    cv2.circle(img, (300, 250), int(20 * s), (238, 240, 236), -1)
    top = cv2.warpAffine((labels >= 0).astype(np.float32), A, (600, 500)) > 0.5
    line = cv2.warpAffine((labels == 0).astype(np.float32), A, (600, 500)) > 0.5
    img[top] = (238, 240, 236)
    img[line] = (20, 20, 22)
    printed_line = line.copy()
    eye = cv2.warpAffine((re <= 1.4).astype(np.float32), A, (600, 500)) > 0.5
    painted = line & (np.arange(600)[None, :] < 230)                    # red paint over the outline's left side
    img[painted] = (40, 40, 200)
    img[eye] = (20, 20, 22)                                             # the eye filled in with black paint
    rng = np.random.default_rng(2)
    img = np.clip(img + rng.normal(0, 2, img.shape), 0, 255).astype(np.uint8)

    out, _, _ = AP.as_printed(img)
    report = []
    out, on_tops, fb = AP.paint_tops(img, out, {"cat": view}, report)
    assert report and report[0].startswith("cat: matched")
    core = cv2.erode(painted.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    assert out[core].max(axis=1).mean() < 70                           # the painted-over outline is black again
    inner = cv2.erode(eye.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    assert out[inner].min(axis=1).mean() > 200                          # the filled-in eye is white again
    assert (out[:, :100] == img[:, :100]).all()                         # the table untouched
