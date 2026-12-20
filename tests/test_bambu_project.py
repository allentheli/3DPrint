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
