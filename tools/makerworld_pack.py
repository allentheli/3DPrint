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
TEXT = ROOT / "docs/makerworld/taipei101-lamp.txt"
SOURCES = [ROOT / "output/taipei101-lamp/taipei101-lamp-2-plates.3mf",
           ROOT / "output/taipei101-gift-box/taipei101-gift-box-2-plates.3mf"]
PLATES = ["tower", "stand", "gift box tray", "gift box lid"]
PROFILE_FILE = "taipei101-lamp-and-gift-box.3mf"
CARD = ROOT / "output/taipei101-lamp/instructions"
CARD_FILES = ("taipei101-lamp-instructions-card.pdf", "card-front.png", "card-back.png")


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
    ap.add_argument("--out", type=Path, default=ROOT / "output/makerworld-taipei101")
    args = ap.parse_args()
    title, profiles = read_text(TEXT)
    args.out.mkdir(parents=True, exist_ok=True)
    for src in SOURCES:
        if not src.exists():
            raise SystemExit(f"missing {src} (build it first; see CLAUDE.md)")
    for old in ("taipei101-lamp-2-plates.3mf", "taipei101-gift-box-2-plates.3mf"):   # the earlier two-profile plan
        (args.out / old).unlink(missing_ok=True)
    p = profiles[PROFILE_FILE]
    with tempfile.TemporaryDirectory() as tmp:
        merged = bambu_project.merge_projects(SOURCES, Path(tmp) / PROFILE_FILE, PLATES)
        with_metadata(merged, args.out / PROFILE_FILE, {"Title": title, "ProfileTitle": p["Name"],
                                                        "ProfileDescription": p["Description"]})
    print(f"{PROFILE_FILE}: plates {', '.join(PLATES)}; profile '{p['Name']}'")
    for name in CARD_FILES:
        shutil.copy2(CARD / name, args.out / name)
    shutil.copy2(TEXT, args.out / "makerworld-description.txt")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
