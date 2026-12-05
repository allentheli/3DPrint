"""Everything for the Taipei 101 MakerWorld page in one folder (Allen, 2026-12-05: the gift box goes on the lamp's page
as a second print profile; "can say they can use any stand for the lid").

The page text lives in git (`docs/makerworld/taipei101-lamp.txt`: title, tags, the description to paste, and a name
and description for each print profile). This copies, into `output/makerworld-taipei101/`:

- the two print-profile files, `taipei101-lamp-2-plates.3mf` and `taipei101-gift-box-2-plates.3mf`, with the project's
  Title, ProfileTitle and ProfileDescription filled in from the text (Bambu Studio keeps these in the 3MF and shows them
  in its Project tab; empty in the files as written). Nothing else in the files changes.
- the instruction card (`taipei101-lamp-instructions-card.pdf`, `card-front.png`, `card-back.png`) and the text.

The 3MFs carry Allen's printer and filament list, so they are built from his project upload (see CLAUDE.md, Taipei 101
lamp and gift box); this only reads them.

    python -I tools/makerworld_pack.py [--out output/makerworld-taipei101]
"""

from __future__ import annotations

import argparse
import re
import shutil
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "docs/makerworld/taipei101-lamp.txt"
SOURCES = {
    "taipei101-lamp-2-plates.3mf": ROOT / "output/taipei101-lamp/taipei101-lamp-2-plates.3mf",
    "taipei101-gift-box-2-plates.3mf": ROOT / "output/taipei101-gift-box/taipei101-gift-box-2-plates.3mf",
}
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
    for name, src in SOURCES.items():
        if not src.exists():
            raise SystemExit(f"missing {src} (build it first; see CLAUDE.md)")
        p = profiles[name]
        with_metadata(src, args.out / name, {"Title": title, "ProfileTitle": p["Name"],
                                             "ProfileDescription": p["Description"]})
        print(f"{name}: profile '{p['Name']}'")
    for name in CARD_FILES:
        shutil.copy2(CARD / name, args.out / name)
    shutil.copy2(TEXT, args.out / "makerworld-description.txt")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
