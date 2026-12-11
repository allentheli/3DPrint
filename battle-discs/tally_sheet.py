#!/usr/bin/env python3
"""One-page printable tally sheet for the job 1 flick test (US Letter, landscape; fits A4 too).

    python -I battle-discs/tally_sheet.py            # writes output/battle-discs/job1/flick-test-tally.pdf

Rows come from test_pieces.csv: a piece with the same edge on both faces gets one row (dot face down, as printed);
a piece with different faces gets two rows (dot face down, dot face up), because the band only hangs past the
resting footprint when its face is the one on the table. P15 (base + foot, glued) gets two rows. The calculated
masses come from checks.json, written by make_test_pieces.py.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from reportlab.lib.pagesizes import landscape, letter
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_test_pieces as TP  # noqa: E402

LIGHT_ESTIMATE_G = 2.2   # P5 with 2 walls, 3 top/bottom layers, 10% infill: PrusaSlicer here (2.19 g); weigh the real one


def rows(parts, masses):
    out = []
    by = {p.part: p for p in parts}
    for p in parts:
        if p.part.startswith("P15"):
            continue
        e = lambda x: TP.fmt_edge(x).replace(" x ", "×")
        mass = f"~{LIGHT_ESTIMATE_G:g} light" if p.print == "light" else f"{masses.get(p.part, 0):.1f}"
        what = f"{p.T:g} mm" + (", hexagon" if p.outline == "hexagon" else "")
        if p.plate_edge == p.upper_edge:
            out.append((p.part, "dot down", f"{e(p.plate_edge)} both faces", what, mass))
        else:
            out.append((p.part, "dot down", f"{e(p.plate_edge)} (top: {e(p.upper_edge)})", what, mass))
            out.append(("", "dot up", f"{e(p.upper_edge)} (top: {e(p.plate_edge)})", "", ""))
    if "P15_base" in by:
        m = masses.get("P15_base", 0) + masses.get("P15_foot", 0)
        out.append(("P15", "foot down", "4 mm step, 0.6 high (top: 0.6×4)", "2 mm, glued", f"{m:.1f}"))
        out.append(("", "ID down", "0.6×4.0 (top: 4 mm step)", "", ""))
    return out


def draw(path: Path, parts, masses) -> None:
    W, H = landscape(letter)
    c = canvas.Canvas(str(path), pagesize=(W, H))
    c.setTitle("Battle discs: flick test tally, job 1")
    m = 26
    y = H - m
    c.setFont("Helvetica-Bold", 15)
    c.drawString(m, y - 10, "Battle discs: flick test, quick screen (job 1 test pieces)")
    c.setFont("Helvetica", 9.5)
    y -= 30
    c.drawString(m, y, "Date ____________    Printer plate:  [  ] smooth    [  ] textured    Filament (brand, colour) "
                       "______________________    Table ______________    Flicked by ______________")
    y -= 15
    c.setFont("Helvetica", 8.6)
    c.drawString(m, y, "In each box write:  S = slides   R = rocks (nose lifts, back stays down)   H = hops (leaves the "
                       "table)   F = flips over   -  = missed.   'How far': roughly, in cm, a typical one of the five.")
    y -= 12
    c.drawString(m, y, "Down-and-forward = the ollie flick on the back edge. Hexagons: a flat side toward you. "
                       "'Dot down' = the face that was on the printer plate is on the table.")
    y -= 10
    cols = [("Piece", 34), ("Face on\ntable", 46), ("Edge on the table side", 118), ("Thickness", 64), ("Calc.\ng", 34),
            ("Weighed\ng", 38), ("Straight flicks, 1-5", 120), ("How far\ncm", 36),
            ("Down-and-forward flicks, 1-5", 120), ("How far\ncm", 36)]
    used = sum(w for _, w in cols)
    cols.append(("Notes", W - 2 * m - used))
    data = rows(parts, masses)
    head_h = 24
    row_h = min(22.0, (y - m - 52 - head_h) / len(data))
    top = y
    x = m
    c.setLineWidth(0.6)
    c.setFillGray(0.92)
    c.rect(m, top - head_h, W - 2 * m, head_h, stroke=0, fill=1)
    c.setFillGray(0)
    c.setFont("Helvetica-Bold", 7.8)
    for name, w in cols:
        lines = name.split("\n")
        for k, ln in enumerate(lines):
            c.drawString(x + 3, top - 10 - 9 * k + (4 if len(lines) == 1 else 0), ln)
        x += w
    yy = top - head_h
    for r_i, (piece, face, edge, what, mass) in enumerate(data):
        new_piece = bool(piece)
        c.setLineWidth(1.0 if new_piece else 0.3)
        c.line(m, yy, W - m, yy)
        x = m
        cells = [piece, face, edge, what, mass]
        for k, (name, w) in enumerate(cols):
            if k < len(cells):
                c.setFont("Helvetica-Bold" if k == 0 else "Helvetica", 9 if k == 0 else 7.8)
                c.drawString(x + 3, yy - row_h / 2 - 3, cells[k])
            if name.startswith(("Straight", "Down-and")):
                bw = w / 5
                for b in range(1, 5):
                    c.setLineWidth(0.3)
                    c.line(x + b * bw, yy - row_h + 3, x + b * bw, yy - 3)
            x += w
        yy -= row_h
    c.setLineWidth(1.0)
    c.line(m, yy, W - m, yy)
    x = m
    for name, w in cols[:-1]:
        x += w
        c.setLineWidth(0.6)
        c.line(x, top, x, yy)
    c.rect(m, yy, W - 2 * m, top - yy, stroke=1, fill=0)
    c.setFont("Helvetica", 9)
    yy -= 18
    c.drawString(m, yy, "After the screen:  hopped most often ______________________   only slid "
                        "______________________   a 4- or 7-year-old could make it hop ______________________")
    yy -= 16
    c.drawString(m, yy, "Anything surprising (edge feel, sharp bits, warping, which face felt better under the finger):"
                        " ______________________________________________")
    c.setFont("Helvetica", 7)
    c.drawRightString(W - m, m - 12, "Calc. g = the file's volume x 1.24 g/cm3 (P5: a slicer's estimate for its light settings). "
                                     "Send a photo of this sheet back.")
    c.showPage()
    c.save()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=TP.DEFAULT_OUT)
    args = ap.parse_args(argv)
    parts = TP.read_table()
    checks = args.out / "checks.json"
    masses = {k: v["mass_g"] for k, v in json.loads(checks.read_text()).items()} if checks.exists() else {}
    path = args.out / "flick-test-tally.pdf"
    draw(path, parts, masses)
    print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
