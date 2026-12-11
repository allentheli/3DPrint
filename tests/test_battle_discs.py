"""Battle disc test pieces (battle-discs/make_test_pieces.py): every part in the table builds as one watertight
solid, the exported STL measures as its row says (size, thickness, lift and width of each edge, engravings), and a
part built wrong is caught."""
import dataclasses
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "battle-discs"))

import make_test_pieces as TP  # noqa: E402


def test_every_part_builds_and_measures_as_the_table(tmp_path):
    assert TP.main(["--out", str(tmp_path), "--no-pictures"]) == 0
    names = sorted(p.name for p in (tmp_path / "stl").glob("*.stl"))
    assert names == sorted([f"P{i}.stl" for i in range(1, 15)] + ["P15_base.stl", "P15_foot.stl"])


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
