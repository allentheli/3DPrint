"""A small folded card that rides in the Cranbrook keepsake box (Allen, 2026-12-11: "a card that can go into the box ...
the cover needs to be a sketch photo of the cranbrook tower and its surroundings ... it needs to be able to fit in the
box nice without the fins getting in its way").

- The cover is Allen's photo of the tower and the quad (sent 2026-12-11, `photos/cranbrook-card/`, not in git) turned
  into a pencil sketch by plain image filters (a dodge blend for the shading, a difference of blurs for the lines):
  nothing is drawn or generated, every line comes from the photo. "u can crop it as u see fit": the photo is 3:2 like
  the card; a little of it is trimmed (`CROP`), the sketch fades into the paper at the edges so a cut a millimetre off
  doesn't show.
- Where it goes: on top of the front row's right side, over the remote, switch box and plug (and their tissue), between
  the lid's middle fin and the right-wall fin. That is the one open spot under the lid: the lid comes down to 0.6 mm over
  the tower, and its fins come down over the stand. The card lies about 15 mm up, the fins stop 21.8 mm up, so even slid
  against a wall it never meets a fin (checked on the box model, `fit()`).
- 4.5 x 3 in (114.3 x 76.2 mm) closed, folded at the top; the spot is about 121 x 81 mm. Printed on one side only (the
  outside: the cover and, upside down above it, the back); the inside stays blank for a note. Two cards on a Letter page,
  with corner marks to cut on and marks for the fold.

    python -I tools/cranbrook_card.py [--photo photos/cranbrook-card/tower-quad-allen.png] [--back "KEEP AIMING HIGH"]

writes output/cranbrook-card/: `cranbrook-card-print.pdf` (Letter, print at Actual size), `card-front.png`,
`card-back.png`, `card-in-box.glb` (mock-up), `CARD_NOTES.md`.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2
import manifold3d as m3d
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

M = m3d.Manifold
IN = 25.4
CARD = (4.5 * IN, 3.0 * IN)          # closed, mm (w, h)
DPI = 400
GRAPHITE = np.array([46, 46, 52], float)     # pencil gray (RGB)
PAPER = np.array([255, 255, 255], float)
CROP = (0.03, 0.0, 1.0, 0.97)        # left, top, right, bottom as shares of the photo (keeps 3:2, tower near the right third)
FONTS = Path("/usr/share/fonts/opentype/inter")
THICK = 0.6                          # the folded card (two layers of cardstock), for the box check


def px(mm: float) -> int:
    return int(round(mm / IN * DPI))


# ------------------------------------------------------------------------------------------------- the sketch

def hatch(h: int, w: int, period: float, angle: float = 45.0) -> np.ndarray:
    """Pencil hatching: soft parallel strokes (0 = stroke .. 1 = paper), a little uneven like a hand's."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.radians(angle)
    rng = np.random.default_rng(11)
    jitter = cv2.resize(rng.normal(0, 1, (h // 40 + 2, w // 40 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    t = (xx * np.cos(a) + yy * np.sin(a)) / period + 0.15 * jitter
    return 0.5 + 0.5 * np.cos(2 * np.pi * t)


def pencil(photo: np.ndarray, size: tuple[int, int], denoise: float = 3.5, eps: float = 0.003) -> np.ndarray:
    """Photo (BGR) -> pencil sketch, 0 = graphite .. 1 = paper, at size (w, h) px."""
    w, h = size
    # Clean the photo's compression speckle at its own size first, lightly (strong cleaning also takes the brick).
    photo = cv2.fastNlMeansDenoisingColored(photo, None, denoise, denoise, 7, 21)
    img = cv2.resize(photo, (w, h), interpolation=cv2.INTER_LANCZOS4)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # Local contrast, gently, so the brick, the windows and the leaves read in the shading.
    gray = cv2.createCLAHE(clipLimit=1.8, tileGridSize=(8, 8)).apply(gray)
    g = cv2.bilateralFilter(gray, 0, 24, w * 0.0015).astype(np.float32)
    gn = g / 255.0
    # Shading: the classic dodge blend (the photo divided by its own blurred negative): flat areas go to paper, edges
    # and dark masses stay as soft graphite.
    inv_blur = cv2.GaussianBlur(255.0 - g, (0, 0), w * 0.008)
    shade = np.clip(g / np.maximum(255.0 - inv_blur, 1.0), 0, 1)
    # Lines: a difference of two blurs, soft-thresholded (XDoG), for the outlines a pencil would draw; a small
    # threshold so faint texture (sky, lawn) doesn't become lines.
    s = w * 0.0011
    d = cv2.GaussianBlur(gn, (0, 0), s) - 0.985 * cv2.GaussianBlur(gn, (0, 0), s * 1.6)
    lines = np.clip(np.where(d >= -eps, 1.0, 1.0 + np.tanh(55.0 * (d + eps))), 0, 1)
    # Shadows: what is dark in the photo (the tower's shaded side, under the trees) hatched in pencil.
    dark = np.clip((0.55 - gn) / 0.40, 0, 1)
    dark = cv2.GaussianBlur(dark.astype(np.float32), (0, 0), w * 0.0015)
    strokes = hatch(h, w, period=w * 0.0045)
    shadow = 1.0 - 0.55 * dark * (0.35 + 0.65 * (1 - strokes))
    out = shade ** 1.5 * (0.30 + 0.70 * lines) * shadow
    # The sky (blue, or the white of the clouds), reached from the top edge: left as plain paper, as in an architect's
    # pencil sketch (the photo's soft gradients made wood-grain lines there; drawn cloud outlines looked like wire).
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    blue = (hsv[..., 0] >= 88) & (hsv[..., 0] <= 130) & (hsv[..., 1] >= 35) & (hsv[..., 2] >= 120)
    white = (hsv[..., 1] < 35) & (hsv[..., 2] >= 215)
    sky = cv2.morphologyEx((blue | white).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab = cv2.connectedComponents(sky)
    top = set(np.unique(lab[0, :])) - {0}
    sky = np.isin(lab, list(top)).astype(np.uint8)
    skyf = cv2.GaussianBlur(cv2.erode(sky, np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), w * 0.003)
    out = 1 - (1 - out) * (1 - 0.97 * skyf)
    # A little paper tooth, only in the graphite (clean paper stays clean).
    rng = np.random.default_rng(7)
    grain = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 0.8)
    out = out + (1 - out) * 0.08 * grain
    return np.clip(out, 0, 1)


def fade_edges(v: np.ndarray, margin: float) -> np.ndarray:
    """Fade to paper toward the edges (rounded, uneven like a hand vignette): `margin` share of the short side."""
    h, w = v.shape
    m = margin * min(w, h)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.minimum.reduce([xx, w - 1 - xx, yy, h - 1 - yy])
    rng = np.random.default_rng(3)
    wobble = cv2.resize(rng.normal(0, 1, (8, 12)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    t = np.clip((dist - 0.15 * m + 0.25 * m * wobble) / m, 0, 1)
    t = t * t * (3 - 2 * t)
    return 1 - (1 - v) * t


def to_rgb(v: np.ndarray) -> Image.Image:
    rgb = PAPER + (GRAPHITE - PAPER) * (1 - v)[..., None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))


# ------------------------------------------------------------------------------------------------- the card

def font(name: str, size_px: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size_px)


def tracked(draw: ImageDraw.ImageDraw, cx: int, y: int, text: str, f: ImageFont.FreeTypeFont, track: float, fill) -> None:
    """Centred capitals with extra space between letters (as on the lid)."""
    widths = [draw.textlength(c, font=f) for c in text]
    gap = track * f.size
    total = sum(widths) + gap * (len(text) - 1)
    x = cx - total / 2
    for c, wd in zip(text, widths):
        draw.text((x, y), c, font=f, fill=fill)
        x += wd + gap


def faces(photo_path: Path, back: str, credit: str) -> tuple[Image.Image, Image.Image]:
    """(front, back) of the closed card at DPI."""
    W, H = px(CARD[0]), px(CARD[1])
    photo = cv2.imread(str(photo_path))
    ph, pw = photo.shape[:2]
    l, t, r, b = CROP
    photo = photo[int(t * ph):int(b * ph), int(l * pw):int(r * pw)]
    front = to_rgb(fade_edges(pencil(photo, (W, H)), 0.10))
    bk = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(bk)
    gray = tuple(int(c) for c in GRAPHITE)
    if back:
        tracked(d, W // 2, int(H * 0.44), back, font("Inter-Medium.otf", px(2.6)), 0.45, gray)
    if credit:
        f = font("Inter-Regular.otf", px(1.7))
        d.text((W // 2 - d.textlength(credit, font=f) / 2, H - px(7.0)), credit, font=f, fill=(140, 140, 146))
    return front, bk


def print_pdf(front: Image.Image, back: Image.Image, out: Path) -> Path:
    """Letter, two cards: each card unfolded (the cover under the fold, the back upside down over it) turned a quarter
    so two fit down the page. Corner marks to cut on, short marks at both ends of the fold."""
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas
    cw, ch = CARD
    unf = Image.new("RGB", (front.width, front.height * 2), "white")
    unf.paste(back.rotate(180), (0, 0))
    unf.paste(front, (0, front.height))
    turned = unf.rotate(90, expand=True)                 # the fold now runs up the page
    p = out.with_suffix(".png")
    turned.save(p, dpi=(DPI, DPI))
    pw, ph = letter
    W, H = 2 * ch * mm, cw * mm                           # the unfolded card, turned: 152.4 x 114.3 mm
    gap = 14 * mm
    x0 = (pw - W) / 2
    y_top = (ph + 2 * H + gap) / 2
    c = canvas.Canvas(str(out), pagesize=letter)
    c.setTitle("Cranbrook card")
    for i in range(2):
        y0 = y_top - (i + 1) * H - i * gap
        c.drawImage(str(p), x0, y0, W, H)
        c.setLineWidth(0.3)
        c.setStrokeGray(0.35)
        L, g = 6 * mm, 2 * mm
        for x in (x0, x0 + W):
            for y in (y0, y0 + H):
                sx = -1 if x == x0 else 1
                sy = -1 if y == y0 else 1
                c.line(x + sx * g, y, x + sx * (g + L), y)
                c.line(x, y + sy * g, x, y + sy * (g + L))
        xf = x0 + W / 2                                   # the fold
        c.setDash(2, 1.5)
        c.line(xf, y0 + H + g, xf, y0 + H + g + L)
        c.line(xf, y0 - g, xf, y0 - g - L)
        c.setDash()
    c.setFont("Helvetica", 8)
    c.setFillGray(0.4)
    c.drawCentredString(pw / 2, ph - 10 * mm, "Print at Actual size (100%) on white cardstock, one side. Cut on the corner marks; "
                                         "fold on the dashed marks, the picture outside.")
    c.showPage()
    c.save()
    p.unlink()
    return out


# ------------------------------------------------------------------------------------------------- in the box

def fit(front: Image.Image, out: Path) -> dict:
    """Place the closed card in the box model: on top of the front row's right side, between the middle and the right
    fins. Check it touches nothing in its place and that, slid as far as it can go any way, it still clears the fins.
    Writes card-in-box.glb (open, the card's cover on it) and card-fit-closed.glb (the lid on, cut through the card)."""
    import cranbrook_gift_box as B
    import turkey_scepter as TS
    import trimesh
    p = B.P
    tower, st, txt, d = B.contents("CRANBROOK 2006", "KEEP AIMING HIGH")
    L = B.layout(p, tower)
    box, extra = B.tray(p, L)
    lid, _ = B.lid(p, L, {})
    pr = B.props(p, L, st, txt, extra)
    fl, H = p["floor"], L["H"]
    fg = B.fin_geometry(p, L)
    fin_bottom = H - fg["depth"]
    # The open spot: from the stand's pocket wall (the low wall's left face) to the right wall, front wall to divider.
    x0, x1 = L["pocket"], L["Li"]
    y0, y1 = 0.0, L["div_y"]
    # It rests on what is in the well (the switch box and the plug are the tallest) with a sheet of tissue over them.
    rest = max(pr[k].bounding_box()[5] for k in ("switch", "plug", "remote", "cable")) + 0.3
    cw, ch = CARD
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    card = M.cube([cw, ch, THICK]).translate([cx - cw / 2, cy - ch / 2, rest])
    things = {"tray": box, "lid": lid, **{k: pr[k] for k in ("tower", "stand", "puck", "remote", "switch", "plug", "cable")}}
    touch = {k: (card ^ v).volume() for k, v in things.items()}
    assert all(v < 1e-6 for v in touch.values()), touch
    # Slid to each wall and corner of the spot: still nothing but walls (the tray) in the way, never the lid or a fin.
    slides = [(sx, sy) for sx in (x0 - (cx - cw / 2), 0.0, x1 - (cx + cw / 2)) for sy in (y0 - (cy - ch / 2), 0.0, y1 - (cy + ch / 2))]
    for sx, sy in slides:
        assert (card.translate([sx, sy, 0]) ^ lid).volume() < 1e-6, (sx, sy)
    res = dict(spot=(x1 - x0, y1 - y0), card=CARD, play=((x1 - x0) - cw, (y1 - y0) - ch), rest=rest - fl,
               fin_bottom=fin_bottom - fl, fin_gap=fin_bottom - (rest + THICK), lid_gap=H - (rest + THICK),
               fins_x=[round(x, 1) for x in fg["xs"]], card_x=(cx - cw / 2, cx + cw / 2))
    # Mock-up: the card's cover as vertex colours on a fine grid (the renderer's 'vc' material).
    TS.COLORS.update(B.COLORS)
    up = lambda m: m.rotate([-90, 0, 0])
    sc = trimesh.Scene()
    scene = {"box": (box, "traygray"), "tower": (pr["tower"], "tower"), "stand": (pr["stand"], "standwhite"),
             "words": (pr["words"], "letters"), "remote": (pr["remote"], "remote"),
             "cable": (pr["cable"] + pr["switch"] + pr["plug"], "cable"),
             "cardedge": (card, "lidwhite"),
             **{k: (pr[k], k) for k in ("key_top", "key_r", "key_g", "key_b", "key_w")}}
    for name, (s, col) in scene.items():
        mm_ = up(s).to_mesh()
        t = trimesh.Trimesh(np.asarray(mm_.vert_properties)[:, :3], np.asarray(mm_.tri_verts), process=False)
        hexc, metal = TS.COLORS[col]
        rgb = [int(hexc[i:i + 2], 16) for i in (1, 3, 5)]
        t.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
            baseColorFactor=rgb + [255], metallicFactor=0.9 if metal else 0.0, roughnessFactor=0.35 if metal else 0.6))
        sc.add_geometry(t, node_name=f"{col}__{name}", geom_name=f"{col}__{name}")
    nu, nv = 720, 480
    tex = np.asarray(front.resize((nu, nv), Image.LANCZOS)).astype(np.uint8)
    u = np.linspace(cx - cw / 2, cx + cw / 2, nu)
    v = np.linspace(cy + ch / 2, cy - ch / 2, nv)          # the picture's top toward the back of the box
    X, Y = np.meshgrid(u, v)
    z = rest + THICK + 0.02
    verts = np.stack([X.ravel(), Y.ravel(), np.full(X.size, z)], 1)
    idx = np.arange(nu * nv).reshape(nv, nu)
    a, b_, c_, d_ = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()
    tris = np.concatenate([np.stack([a, d_, c_], 1), np.stack([a, c_, b_], 1)])
    verts = verts @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)   # the same turn as `up`: (x, y, z) -> (x, z, -y)
    cols = np.concatenate([tex.reshape(-1, 3), np.full((nu * nv, 1), 255, np.uint8)], 1)
    cm = trimesh.Trimesh(verts, tris, vertex_colors=cols, process=False)
    sc.add_geometry(cm, node_name="vc__card", geom_name="vc__card")
    sc.export(str(out / "card-in-box.glb"))
    # Closed, cut through the card's middle front to back (keep the back half), seen from the front.
    keep = M.cube([600, 600, 300]).translate([-200, cy, -100])
    closed = {"box": (box, "traygray"), "lid": (lid, "lidwhite"), "card": (card, "navy"),
              **{k: (pr[k], c) for k, c in (("stand", "standwhite"), ("tower", "tower"), ("remote", "remote"))},
              "cable": (pr["switch"] + pr["plug"] + pr["cable"], "cable")}
    TS.to_glb({k: (up(s ^ keep), c) for k, (s, c) in closed.items() if not (s ^ keep).is_empty()}, out / "card-fit-closed.glb")
    return res


def notes(out: Path, res: dict, photo: Path, back: str) -> None:
    cw, ch = CARD
    text = f"""# Cranbrook card: notes

A folded card, {cw:.1f} x {ch:.1f} mm closed (4.5 x 3 in), for the keepsake box. The cover is a pencil sketch of your
photo of the tower and the quad (`{photo.name}`), made with image filters only. Inside blank for your note; on the
back {('"' + back + '"') if back else "nothing"}.

## Printing

1. Open `cranbrook-card-print.pdf` (two cards on a Letter page).
2. Print at **Actual size** (100%, not "Fit"), one side, on white cardstock (65-110 lb). A test on plain paper first
   is a good idea.
3. Cut on the corner marks (a paper trimmer or ruler and knife), score and fold on the dashed marks, the picture
   outside. The sketch fades out toward the edges, so a cut a little off doesn't show.

## In the box

- It lies flat on top of the front row's right side: over the tissue that covers the remote, the switch box and the
  plug, between the lid's middle fin and the fin along the right wall. Picture up, its top toward the tower.
- That spot is {res['spot'][0]:.0f} x {res['spot'][1]:.0f} mm, so the card has {res['play'][0]:.0f} mm of room side to side and
  {res['play'][1]:.0f} mm front to back.
- The card lies about {res['rest']:.0f} mm above the floor; the fins stop {res['fin_bottom']:.1f} mm above the floor,
  {res['fin_gap']:.1f} mm over the card, and the lid is {res['lid_gap']:.0f} mm over it. Slid against any wall it still
  never meets a fin (checked on the box model).

## Not tested

- The fold and the cut are not tried; the sizes come from the box model, not from your printed box.
- How the sketch prints on your printer (it is gray pencil on white; if it comes out too light or too dark, say so).
"""
    (out / "CARD_NOTES.md").write_text(text)


def main() -> None:
    ap = argparse.ArgumentParser(description="Cranbrook card for the keepsake box")
    ap.add_argument("--photo", type=Path, default=ROOT / "photos" / "cranbrook-card" / "tower-quad-allen.png")
    ap.add_argument("--back", default="KEEP AIMING HIGH", help="words on the back ('' for none)")
    ap.add_argument("--credit", default="", help="a small line at the bottom of the back (a photo credit)")
    ap.add_argument("--out", type=Path, default=ROOT / "output" / "cranbrook-card")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    front, back = faces(args.photo, args.back, args.credit)
    front.save(args.out / "card-front.png", dpi=(DPI, DPI))
    back.save(args.out / "card-back.png", dpi=(DPI, DPI))
    print("wrote", print_pdf(front, back, args.out / "cranbrook-card-print.pdf"))
    res = fit(front, args.out)
    print(f"spot {res['spot'][0]:.1f} x {res['spot'][1]:.1f} mm, card {res['card'][0]:.1f} x {res['card'][1]:.1f} "
          f"(room {res['play'][0]:.1f} x {res['play'][1]:.1f}); card {res['rest']:.1f} mm up, fins stop "
          f"{res['fin_bottom']:.1f} mm up ({res['fin_gap']:.1f} over it), lid {res['lid_gap']:.1f} over it; "
          f"fins at x {res['fins_x']}, card x {res['card_x'][0]:.1f}..{res['card_x'][1]:.1f}")
    notes(args.out, res, args.photo, args.back)


if __name__ == "__main__":
    main()
