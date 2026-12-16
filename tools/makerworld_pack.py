"""Everything for the Taipei 101 MakerWorld page in one folder (Allen, 2026-12-05: the gift box goes on the lamp's page;
"can say they can use any stand for the lid"; then "make it into one file, seems like I can only upload one 3mf file at
a time").

The page text lives in git (`docs/makerworld/taipei101-lamp.txt`: title, tags, the description to paste, and the
print profile's name and description). This writes, into `output/makerworld-taipei101/`:

- `taipei101-lamp-and-gift-box.3mf`: one Bambu Studio project, plate 1 the tower, 2 the stand, 3 the gift box tray,
  4 its lid (`bambu_project.merge_projects` of the lamp's and the box's 2-plate files, which share Allen's template),
  with the project's Title, ProfileTitle and ProfileDescription filled in from the text (Bambu Studio keeps these in
  the 3MF and shows them in its Project tab).
- the instruction card (`taipei101-lamp-instructions-card.pdf`, `card-front.png`, `card-back.png`) and the text.

The 3MFs carry Allen's printer and filament list, so they are built from his project upload (see CLAUDE.md, Taipei 101
lamp and gift box); this only reads them.

    python -I tools/makerworld_pack.py [--out output/makerworld-taipei101]

The Cathedral of Learning lamp the same way (Allen, 2026-12-06: "publish the cathedral of learning like we did with
the taipei 101"): its 2-plate project as is, with the page title and print profile filled in, the text
(`docs/makerworld/cathedral-of-learning-lamp.txt`) and the assembly pictures, into `output/makerworld-cathedral/`:

    python -I tools/makerworld_pack.py --model cathedral

Flick Clash 彈指之鬥 the same way, from `battle-discs/makerworld_set.py`'s 4-plate file and pictures (text
`docs/makerworld/flick-clash.txt`), into `output/makerworld-flick-clash/`:

    python -I tools/makerworld_pack.py --model flick-clash
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import bambu_project  # noqa: E402
CATHEDRAL = ROOT / "output/cathedral-of-learning-lamp"
FLICK = ROOT / "output/battle-discs/makerworld"
MODELS = {
    "taipei101": dict(
        text=ROOT / "docs/makerworld/taipei101-lamp.txt",
        sources=[ROOT / "output/taipei101-lamp/taipei101-lamp-2-plates.3mf",
                 ROOT / "output/taipei101-gift-box/taipei101-gift-box-2-plates.3mf"],
        plates=["tower", "stand", "gift box tray", "gift box lid"],
        profile_file="taipei101-lamp-and-gift-box.3mf",
        extras=[ROOT / "output/taipei101-lamp/instructions" / n
                for n in ("taipei101-lamp-instructions-card.pdf", "card-front.png", "card-back.png")],
        out=ROOT / "output/makerworld-taipei101",
        old=("taipei101-lamp-2-plates.3mf", "taipei101-gift-box-2-plates.3mf")),     # the earlier two-profile plan
    "cathedral": dict(
        text=ROOT / "docs/makerworld/cathedral-of-learning-lamp.txt",
        sources=[CATHEDRAL / "cathedral-lamp-2-plates.3mf"],                      # already one project, 2 plates
        plates=None,
        profile_file="cathedral-of-learning-lamp.3mf",
        extras=[CATHEDRAL / n for n in ("how-it-goes-together.png", "side-wings-how-they-fit.png",
                                        "cathedral-lamp-mockup.png")],
        out=ROOT / "output/makerworld-cathedral",
        old=()),
    # Flick Clash (Allen, 2026-12-14: "publish it on makerworld. Organize it into 4 plates"): battle-discs/makerworld_set.py
    # writes the 4-plate file and the pictures.
    "flick-clash": dict(
        text=ROOT / "docs/makerworld/flick-clash.txt",
        sources=[FLICK / "flick-clash.3mf"],
        plates=None,
        profile_file="flick-clash.3mf",
        extras=[FLICK / n for n in ("teams.png", "which-base.png", "box.png")]
        + [ROOT / "output/battle-discs/manual/flick-clash-manual.pdf"],          # battle-discs/manual.py
        # From Allen's own photo (not in git): copied when present (battle-discs/as_printed_photo.py).
        optional=[FLICK / n for n in ("printed-then-coloured.png", "teams-as-printed.jpg", "flick-clash-play.gif")],
        out=ROOT / "output/makerworld-flick-clash",
        old=()),
}


def read_text(path: Path) -> tuple[str, dict[str, dict[str, str]]]:
    """The page title and, per print-profile file name, its Name and Description lines."""
    lines = path.read_text(encoding="utf-8").splitlines()
    title = next(ln.strip() for ln in lines[lines.index("TITLE") + 1:] if ln.strip())
    profiles: dict[str, dict[str, str]] = {}
    current = None
    for ln in lines:
        m = re.match(r"Profile \d+ file: (\S+)$", ln.strip())
        if m:
            current = profiles.setdefault(m.group(1), {})
        elif current is not None and ln.startswith(("Name: ", "Description: ")):
            key, value = ln.split(": ", 1)
            current[key] = value.strip()
    return title, profiles


def with_metadata(src: Path, dst: Path, values: dict[str, str]) -> None:
    """Copy a Bambu 3MF, filling the named <metadata> entries of 3D/3dmodel.model; every other entry is copied as is."""
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            data = zin.read(info.filename)
            if info.filename == "3D/3dmodel.model":
                text = data.decode("utf-8")
                for name, value in values.items():
                    pat = re.compile(rf'<metadata name="{name}">[^<]*</metadata>')
                    if not pat.search(text):
                        raise SystemExit(f"{src.name}: no {name} metadata to fill")
                    text = pat.sub(lambda _: f'<metadata name="{name}">{escape(value)}</metadata>', text, count=1)
                data = text.encode("utf-8")
            zout.writestr(info, data)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--model", choices=sorted(MODELS), default="taipei101")
    ap.add_argument("--out", type=Path, help="default: output/makerworld-<model>")
    args = ap.parse_args()
    m = MODELS[args.model]
    out = args.out or m["out"]
    title, profiles = read_text(m["text"])
    out.mkdir(parents=True, exist_ok=True)
    for src in m["sources"] + m["extras"]:
        if not src.exists():
            raise SystemExit(f"missing {src} (build it first; see CLAUDE.md)")
    for old in m["old"]:
        (out / old).unlink(missing_ok=True)
    name = m["profile_file"]
    p = profiles[name]
    values = {"Title": title, "ProfileTitle": p["Name"], "ProfileDescription": p["Description"]}
    if len(m["sources"]) > 1:
        with tempfile.TemporaryDirectory() as tmp:
            merged = bambu_project.merge_projects(m["sources"], Path(tmp) / name, m["plates"])
            with_metadata(merged, out / name, values)
    else:
        with_metadata(m["sources"][0], out / name, values)
    print(f"{name}: profile '{p['Name']}'" + (f"; plates {', '.join(m['plates'])}" if m["plates"] else ""))
    for src in m["extras"]:
        shutil.copy2(src, out / src.name)
    for src in m.get("optional", ()):
        if src.exists():
            shutil.copy2(src, out / src.name)
        else:
            print(f"not included (made from Allen's photo; see CLAUDE.md): {src.name}")
    shutil.copy2(m["text"], out / "makerworld-description.txt")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
