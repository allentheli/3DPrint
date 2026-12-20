"""The Bambu Studio project writer used by the one-off models in tools/ (no template needed)."""
import sys
import zipfile
from pathlib import Path

import manifold3d as m3d

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import bambu_project as BP  # noqa: E402


def test_modifier_part_carries_its_own_settings(tmp_path):
    body = m3d.Manifold.cube([20, 20, 40]).translate([118, 118, 0])
    box = m3d.Manifold.cube([24, 24, 10]).translate([116, 116, 0])
    objs = [dict(name="holder", plate=1, settings={"sparse_infill_density": "10%"},
                 parts=[("holder", body, 1),
                        ("solid-bottom", box, 1, "modifier_part", {"sparse_infill_density": "100%",
                                                                   "sparse_infill_pattern": "zig-zag"})])]
    p = BP.write_project(objs, ["plate"], tmp_path / "t.3mf")
    cfg = zipfile.ZipFile(p).read("Metadata/model_settings.config").decode()
    part = cfg[cfg.index('subtype="modifier_part"'):]
    part = part[:part.index("</part>")]
    assert '<metadata key="sparse_infill_density" value="100%"/>' in part
    assert '<metadata key="sparse_infill_pattern" value="zig-zag"/>' in part
    # the object keeps its own setting; the printed part has no part settings
    assert '<metadata key="sparse_infill_density" value="10%"/>' in cfg.split("<part ")[0]
    normal = cfg[cfg.index('subtype="normal_part"'):]
    assert "sparse_infill" not in normal[:normal.index("</part>")]


def _tiny_template(path):
    head = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xmlns="http://schemas.microsoft.com/'
            '3dmanufacturing/core/2015/02">\n <metadata name="CreationDate">2026-01-01</metadata>\n'
            ' <metadata name="ProfileTitle">Lamp: tower + stand</metadata>\n'
            ' <metadata name="Title">Taipei 101 lamp</metadata>\n <resources>\n </resources>\n</model>\n')
    cfg = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>\n  <plate>\n    <metadata key="plater_id" value="1"/>\n'
           '    <model_instance>\n    </model_instance>\n  </plate>\n</config>\n')
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("3D/3dmodel.model", head)
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("Metadata/model_settings.config", cfg)
        z.writestr("Metadata/project_settings.config", "{}")
    return path


def test_template_title_and_profile_are_replaced(tmp_path):
    """A file built from Allen's Taipei project must not carry the Taipei lamp's title (Bambu Studio's Project tab and
    MakerWorld's upload read it)."""
    tpl = _tiny_template(tmp_path / "tpl.3mf")
    body = m3d.Manifold.cube([20, 20, 40]).translate([118, 118, 0])
    objs = [dict(name="holder", plate=1, settings={}, parts=[("holder", body, 1)])]
    p = BP.write_project(objs, ["plate"], tmp_path / "t.3mf", tpl,
                         meta={"Title": "Yarn Skein Pen Holder | Knit & Yarn", "ProfileTitle": "Pen holder"})
    model = zipfile.ZipFile(p).read("3D/3dmodel.model").decode()
    assert '<metadata name="Title">Yarn Skein Pen Holder | Knit &amp; Yarn</metadata>' in model
    assert '<metadata name="ProfileTitle">Pen holder</metadata>' in model
    assert "Taipei" not in model and "tower + stand" not in model


def test_pen_holder_page_text_has_its_profile():
    import makerworld_pack as MW
    title, prof = MW.read_text(MW.MODELS["skein"]["text"])
    assert title.startswith("Yarn Skein Pen Holder")
    assert set(prof["skein-pen-holder.3mf"]) == {"Name", "Description"}
