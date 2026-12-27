"""Allen's downloaded Year of the Goat figure (福气大羊, by Angus162 on MakerWorld), made easier to print (2026-12-27:
"the chinese character fortune is backwards on one side, I want to change that so it reads right from both side ...
support is hard to remove, can u modify it so it would be easier?").

The model is his download (Standard Digital File License: personal printing only). It is read from his file at run
time; neither it nor the output goes into git.

- The back is the front's mirror image, so its 福 reads backwards. The character sits on a flat round floor at the same
  depth on both sides: the front's floor and character are turned round the upright axis and set into the back.
- Standing, about 15 spots start in the air, six of them inside the 12 mm deep see-through openings, where supports are
  hard to reach. Cut down the middle, each half lies on its flat cut face with the picture up and needs no supports.
  Only the ear crossed the gap behind the head 1.7 mm above the plate: a web hidden between the two ears carries it.
- Five short pieces of 1.75 mm filament line the halves up; then glue.
- `goat-one-piece.3mf` is his own file with only the character changed (the designer's settings and supports).

    python -I tools/lucky_goat.py <goat .3mf> [--template <his X2D project .3mf>] [--out output/lucky-goat]
"""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import manifold3d as m3d
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

M, CS = m3d.Manifold, m3d.CrossSection
ROUND = m3d.JoinType.Round
DISC = (-0.035, 45.25)            # x, height of the round floor's centre (fitted on both sides, 0.03 mm apart)
DISC_R = 15.65                    # the foot of the ring's wall: one stroke's tip reaches 15.59
FLOOR = 4.2                       # the floor's distance from the middle plane
EAR_GAP = (-13.0, 0.5, 80.0, 93.0)   # x0, x1, z0, z1 round the gap behind the head
PIN_D, PIN_DEEP, PIN_LEN = 2.1, 3.5, 6.0
RING = 18.0 * 0.70711
PINS = [(-30.0, 5.0), (30.0, 5.0), (-26.0, 85.0), (DISC[0] + RING, DISC[1] + RING), (DISC[0] - RING, DISC[1] - RING)]
SETTINGS = {"layer_height": "0.16", "enable_support": "0", "wall_loops": "2", "sparse_infill_density": "15%",
            "brim_type": "outer_only", "brim_width": "5"}


def solid(v: np.ndarray, t: np.ndarray) -> M:
    s = M(m3d.Mesh64(np.asarray(v, np.float64), np.asarray(t, np.uint64)))
    if s.status() != m3d.Error.NoError or s.is_empty():
        raise ValueError(f"not a clean solid ({s.status()})")
    return s


def load(path: Path) -> tuple[M, str, float, float]:
    """The goat at its printed size, standing on z = 0; also its mesh file's name, scale and the lift that did it."""
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.startswith("3D/Objects/"))
        s, top = z.read(name).decode(), z.read("3D/3dmodel.model").decode()
    scale = float(re.search(r'<item [^>]*transform="([-\d.]+) ', top).group(1))
    v = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', s), np.float64) * scale
    t = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', s), np.int64)
    lift = -v[:, 2].min()
    return solid(v + [0, 0, lift], t), name, scale, lift


def one_solid(s: M, name: str) -> M:
    """The piece without the crumbs of no volume that version 3 of manifold3d leaves on a cut; anything bigger stops."""
    parts = sorted(s.decompose(), key=lambda p: p.volume(), reverse=True)
    if sum(abs(p.volume()) for p in parts[1:]) > 0.001:
        raise SystemExit(f"{name} is in {len(parts)} pieces")
    return parts[0]


def upright_disc(r: float, y0: float, y1: float) -> M:
    return M.cylinder(y1 - y0, r, r, 256).rotate([-90, 0, 0]).translate([DISC[0], y0, DISC[1]])


def fix_character(goat: M) -> M:
    """The front's floor and character, turned round the upright axis, in place of the back's."""
    plug = goat ^ upright_disc(DISC_R, -9.0, -2.0)
    turned = plug.translate([-DISC[0], 0, 0]).rotate([0, 0, 180]).translate([DISC[0], 0, 0])
    return (goat - upright_disc(DISC_R, 3.0, 9.0)) + turned


def halves(goat: M) -> dict[str, M]:
    """Front and back, each lying on its cut face, seen from above the way you look at it standing."""
    back, front = goat.split_by_plane([0, 1, 0], 0.0)
    out = {}
    for name, half in (("front", front.rotate([-90, 0, 0])), ("back", back.rotate([90, 0, 180]))):
        # Lying down, x is the half's own left-right and y its height.
        side = 1 if name == "front" else -1
        x0, x1 = sorted((side * EAR_GAP[0], side * EAR_GAP[1]))
        box = CS.square([x1 - x0, EAR_GAP[3] - EAR_GAP[2]]).translate([x0, EAR_GAP[2]])
        ear = ((half.slice(2.0) ^ box) - half.slice(0.3)).offset(-0.2, ROUND).offset(0.25, ROUND)
        ear = CS.batch_boolean([c for c in ear.decompose() if c.area() > 5], m3d.OpType.Add)
        half = half + M.extrude(ear, 2.0)
        for x, z in PINS:
            hole = M.cylinder(PIN_DEEP + 1, PIN_D / 2, PIN_D / 2, 32).translate([side * x, z, -1])
            mouth = M.cylinder(0.4, PIN_D / 2 + 0.4, PIN_D / 2, 32).translate([side * x, z, 0])
            half = half - hole - mouth
        out[name] = half
    return out


def write_one_piece(src: Path, mesh_name: str, scale: float, lift: float, goat: M, path: Path) -> None:
    """Allen's own file again, with only the mesh replaced."""
    g = goat.to_mesh64()
    v = (np.asarray(g.vert_properties)[:, :3] - [0, 0, lift]) / scale
    t = np.asarray(g.tri_verts)
    vs = "".join(f'     <vertex x="{x:.7g}" y="{y:.7g}" z="{z:.7g}"/>\n' for x, y, z in v)
    ts = "".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in t)
    with zipfile.ZipFile(src) as zi, zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=4) as zo:
        for n in zi.namelist():
            data = zi.read(n)
            if n == mesh_name:
                s = data.decode()
                a, b = s.index("<vertices>") + 11, s.index("</vertices>")
                c, d = s.index("<triangles>") + 12, s.index("</triangles>")
                data = (s[:a] + vs + "    " + s[b:c] + ts + "    " + s[d:]).encode()
            elif n == "Metadata/model_settings.config":
                data = re.sub(r'face_count="\d+"', f'face_count="{len(t)}"', data.decode()).encode()
            zo.writestr(n, data)


def notes(out: Path) -> None:
    (out / "PRINT_NOTES.md").write_text(f"""# Lucky goat: print notes

`goat-two-halves.3mf` (one plate, one color, no supports)

1. Bambu Studio: File > Open Project, pick the file, choose your printer and your filament.
2. The settings are on the two pieces already: 0.16 mm layers, 2 walls, 15% infill, supports off, a 5 mm brim.
3. Peel off the brim and rub the flat sides on fine sandpaper laid on a table, so no brim is left on the edge.
4. Cut {len(PINS)} straight pieces of 1.75 mm filament, {PIN_LEN:.0f} mm long. Push them into the holes of one half.
5. Try the halves together dry. If a pin is too tight or too long, trim it or leave it out: they only line things up.
6. Super glue in small drops, at least 2 mm in from the edges, then press the halves together for a minute.

`goat-one-piece.3mf`: the designer's file and settings with only the back's character turned the right way round.
It still needs the hard-to-remove supports. Use it only if you don't want a glue line.

The pin holes ({PIN_D} mm) have not been test printed.
""")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("goat", type=Path)
    ap.add_argument("--template", type=Path, help="a project saved from Allen's Bambu Studio; default: the goat's own file")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "lucky-goat")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    import bambu_project as BP

    goat, mesh_name, scale, lift = load(a.goat)
    fixed = one_solid(fix_character(goat), "goat")
    with ThreadPoolExecutor(2) as pool:             # 0.01 mm: invisible, and half the triangles for Bambu Studio
        hs = dict(zip(("front", "back"), pool.map(lambda h: one_solid(h.simplify(0.01), "half"), halves(fixed).values())))
    for name, s in dict(hs, one_piece=fixed).items():
        print(f"{name}: one solid, {s.volume() / 1000:.1f} cm3, {s.num_tri()} triangles")
    objects = []
    for name, cx in (("front", 76.0), ("back", 180.0)):
        b = hs[name].bounding_box()
        placed = hs[name].translate([cx - (b[0] + b[3]) / 2, 128 - (b[1] + b[4]) / 2, -b[2]])
        objects.append(dict(name=f"goat-{name}-half", plate=1, settings=SETTINGS, parts=[(f"goat-{name}-half", placed, 1)]))
    BP.write_project(objects, ["goat two halves"], a.out / "goat-two-halves.3mf", template=a.template or a.goat)
    write_one_piece(a.goat, mesh_name, scale, lift, fixed, a.out / "goat-one-piece.3mf")
    notes(a.out)
    for name, s in dict(hs, one_piece=fixed, original=goat).items():       # for pictures and checks
        g = s.to_mesh64()
        np.savez(a.out / f"{name}.npz", v=np.asarray(g.vert_properties)[:, :3], t=np.asarray(g.tri_verts).astype(np.int64))
    print("wrote", a.out)


if __name__ == "__main__":
    main()
