"""Put several pictures on one sheet with a title and a caption over each, for showing Allen mock-ups side by side.

    python tools/picture_sheet.py out.png "Sheet title" a.png "Caption A" b.png "Caption B" [--cols 2] [--cell 980x735]

or from Python: `sheet([(path, caption), ...], cols, cell_w, cell_h, title, out_path)`. Each picture is shrunk (never
enlarged) to fit its cell and centred under its caption; the background is the first picture's corner color.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONTS = Path("/usr/share/fonts/opentype/inter")


def _font(name: str, size: int):
    try:
        return ImageFont.truetype(str(FONTS / name), size)
    except OSError:                                  # fonts-inter not installed: Pillow's own font
        return ImageFont.load_default(size)


def sheet(cells: list[tuple[str, str]], cols: int, cw: int, ch: int, title: str, path: str) -> tuple[int, int]:
    ft, fb = _font("Inter-SemiBold.otf", 30), _font("Inter-Bold.otf", 40)
    bg = Image.open(cells[0][0]).convert("RGB").getpixel((5, 5))
    rows = (len(cells) + cols - 1) // cols
    W, top = cols * cw + (cols + 1) * 20, 90
    im = Image.new("RGB", (W, top + rows * (ch + 60) + 20), bg)
    dr = ImageDraw.Draw(im)
    dr.text((20, 25), title, font=fb, fill=(30, 30, 30))
    for i, (f, cap) in enumerate(cells):
        r, c = divmod(i, cols)
        x, y = 20 + c * (cw + 20), top + r * (ch + 60)
        a = Image.open(f).convert("RGB")
        a.thumbnail((cw, ch))
        dr.text((x, y + 5), cap, font=ft, fill=(40, 40, 40))
        im.paste(a, (x + (cw - a.width) // 2, y + 50))
    im.save(path)
    return im.size


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out")
    ap.add_argument("title")
    ap.add_argument("pairs", nargs="+", help="picture, caption, picture, caption, ...")
    ap.add_argument("--cols", type=int, default=2)
    ap.add_argument("--cell", default="980x735", help="cell size WxH in pixels")
    a = ap.parse_args()
    if len(a.pairs) % 2:
        ap.error("give a caption after every picture")
    cw, ch = (int(v) for v in a.cell.lower().split("x"))
    size = sheet(list(zip(a.pairs[::2], a.pairs[1::2])), a.cols, cw, ch, a.title, a.out)
    print("wrote", a.out, size)


if __name__ == "__main__":
    main()
