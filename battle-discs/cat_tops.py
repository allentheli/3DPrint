"""Battle discs: the cat tops, traced from Allen's concept sheet ("Cat tops, second concept pass", 2026-12-12).

Allen, on the first drawings (redrawn from shapes): "the cats dont look as cute as the original", so the cats are now
his own art, cut out of the sheet: "we just need the cat itself not the background", "can loose some of the pattern
or detail if you need to". Only the working parts are changed or added, in his style (one plum outline, his colours):

- unicorn: the horn out the front to 34 mm (14 mm past the base), as wide as the arms he printed (6 mm at the head).
- princess: her dress is the dome, to the edge; in 3D it is C2's dome (1.2 mm at the edge to 4.0 at the centre).
- wizard: the hat comes out the front to 28 mm (8 mm past) and slopes down to its tip "so people can slide off";
  the staff is held in his right paw and leaves the base at the front-right port, orb 14 mm past.
- mermaid: his fin, facing outward as he drew it, moved back to 34 mm on a stem.
- fairy: the wings at the four diagonal ports, 12 mm past (front pair) and 8 mm past (back pair); no spin.
- shield: his wall drawn again as a clean arc with dots, its ends on the front-diagonal ports.
- tails striped (the unicorn's rainbow lined), the mermaid's tail scaled, the horn lined (his notes on the 3D tops).

Coordinates in mm on the piece, the base's centre at (0, 0), the front (the top of his drawings) towards +y. The
ring in his drawings is the 40 mm base: its outer edge is 243 px from the centre on the sheet, so 12.15 px per mm.
Parts past the 40 mm circle point at a port (30 + 60k degrees). Thin bits past the cat's outline (whiskers on the
background) are trimmed: they would snap.

The concept sheet is not in git (private). Run with his PDF, or the sheet image taken out of it:
    python -I battle-discs/cat_tops.py <concept.pdf or .jpeg> <out folder>
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass

import cv2
import numpy as np
import shapely.geometry as sg
from shapely.ops import unary_union

R_BASE = 20.0             # the shared 40 mm circle
REACH = 34.0              # the longest weapons, mm from the centre (14 mm past the base, like C6)
PX = 243.0 / 20.0         # px per mm on his sheet
C = 450                   # canvas centre, px; the canvas spans C / PX = 37 mm each way
N = 2 * C + 1
INK = 0.74                # mm, his plum outline
PLUM = np.array([58, 46, 76], np.float32)
PORTS = [30 + 60 * k for k in range(6)]

# Each cat on his sheet (the PDF's one image, 4320 x 4200): crop box (x0, y0, w, h) and the ring's centre in the crop.
CROPS = {"catcat": ((200, 1080, 960, 680), (458.5, 365.5)), "unicorn": ((1240, 1080, 960, 680), (420.5, 365.5)),
         "princess": ((2280, 1080, 960, 680), (381.5, 365.5)), "wizard": ((3320, 1080, 960, 680), (343.5, 364.5)),
         "mermaid": ((200, 2400, 960, 780), (457.5, 315.5)), "fairy": ((1240, 2400, 960, 780), (419.5, 316.5)),
         "shield": ((2280, 2400, 960, 780), (381.5, 315.5))}
TITLES = {"catcat": "Cat-cat", "unicorn": "Unicorn cat", "princess": "Princess cat", "wizard": "Wizard cat",
          "mermaid": "Mermaid cat", "fairy": "Fairy cat", "shield": "Shield cat"}

yy, xx = np.mgrid[0:N, 0:N]
X = (xx - C) / PX
Y = (C - yy) / PX
R = np.hypot(X, Y)


def sheet_image(path: str) -> np.ndarray:
    """His concept sheet as RGB: from the PDF (it holds one raster image) or from that image saved on its own."""
    if path.lower().endswith(".pdf"):
        import pymupdf
        doc = pymupdf.open(path)
        images = doc[0].get_images()
        if not images:
            raise ValueError(f"{path} holds no picture: is it the concept sheet?")
        xref = max(images, key=lambda im: im[2] * im[3])[0]
        data = np.frombuffer(doc.extract_image(xref)["image"], np.uint8)
    else:
        data = np.fromfile(path, np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)[:, :, ::-1]
    if img.shape[:2] != (4200, 4320):
        raise ValueError(f"unexpected concept sheet size {img.shape[:2]}: crop boxes are for 4320 x 4200")
    return img


def place(img: np.ndarray, key: str) -> np.ndarray:
    """The cat's crop moved onto the canvas, the ring's centre on the canvas centre (float RGB)."""
    (x0, y0, w, h), (cx, cy) = CROPS[key]
    crop = img[y0:y0 + h, x0:x0 + w].astype(np.float32)
    m = np.float32([[1, 0, C - cx], [0, 1, C - cy]])
    return cv2.warpAffine(crop, m, (N, N), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def _mode_colour(px: np.ndarray) -> np.ndarray:
    q = (px // 8).astype(int)
    key = q[:, 0] * 10000 + q[:, 1] * 100 + q[:, 2]
    v, c = np.unique(key, return_counts=True)
    return px[key == v[c.argmax()]].mean(0)


def is_plum(im, tol=100):
    return np.abs(im - PLUM).sum(2) < tol


def disk(r_px):
    r = max(1, int(round(r_px)))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def u8(m):
    return m.astype(np.uint8)


def fill_holes(m):
    k, lab = cv2.connectedComponents(u8(~m), connectivity=4)
    border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    return m | ~np.isin(lab, list(border))


def cutout(im: np.ndarray, key: str) -> np.ndarray:
    """The cat without the ring and the card: everything his plum outline encloses."""
    if key == "princess":                 # her ring is her dress
        return R <= R_BASE
    plum = is_plum(im)
    r_px = R * PX
    card = im[5, 5]
    band = _mode_colour(im[(r_px > 226) & (r_px < 231) & ~plum])
    ang = np.arctan2(Y, X)

    def at(rr):
        u = np.clip(np.round(C + rr * np.cos(ang)).astype(int), 0, N - 1)
        v = np.clip(np.round(C - rr * np.sin(ang)).astype(int), 0, N - 1)
        return im[v, u]

    # The ring's own outline: plum with card just outside it and, just inside it, ring band or the cat's own outline
    # (the shield cat's tail runs along the ring there: only a hairline of band between the two). Where a part of the
    # cat fills the inside (the shield's wall), the plum is the part's outline and stays.
    inside = np.any([np.abs(at(rr) - band).sum(2) < 90 for rr in (225, 227, 229, 231, 233)], axis=0)
    inside |= np.abs(at(228) - PLUM).sum(2) < 100
    ring = plum & (r_px > 231) & (r_px < 247) & (np.abs(at(248) - card).sum(2) < 60) & inside
    barrier = cv2.morphologyEx(u8(plum & ~ring), cv2.MORPH_CLOSE, disk(3)).astype(bool)
    k, lab = cv2.connectedComponents(u8(~barrier), connectivity=4)
    border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    cat = ~np.isin(lab, list(border))
    # Pockets of ring showing between the cat's parts (between tail and body, beside the helmet): a pocket is ring when
    # its pixels have the colours the ring has at their distance from the centre. The band's colour alone is not
    # enough: the mermaid's orange ear and pink star are within a few shades of the coral band, but sit inside it.
    seen = ~cat & ~plum & (r_px < 232)
    band_px = seen & (np.abs(im - band).sum(2) < 30)
    radii = np.arange(150, 232)
    share = np.array([band_px[(r_px >= r) & (r_px < r + 1)].mean() / max(seen[(r_px >= r) & (r_px < r + 1)].mean(),
                                                                         1e-6) for r in radii])
    band_in = radii[np.argmax(share > 0.5)]
    inner = seen & (r_px < band_in - 3) & (np.abs(im - band).sum(2) > 40) & (im.min(2) < 245)
    disc = _mode_colour(im[inner])
    d = im - disc
    shadow = (d.max(2) < 8) & (-d.sum(2) > 35) & (-d.sum(2) < 130)      # a darker tint of the inner disc
    expect_band = r_px >= band_in
    # (the shadow lies under the body, not up by the ears: the unicorn's mint mane is a darker mint too)
    near_inner = (np.abs(d).sum(2) < 30) | (shadow & (Y < 4))
    is_ring = np.where(expect_band, np.abs(im - band).sum(2) < 30, near_inner)
    k, hl = cv2.connectedComponents(u8(~barrier & cat), connectivity=4)
    for i in range(1, k):
        comp = hl == i
        if comp.sum() >= 60 and is_ring[comp].mean() > 0.6 and R[comp].mean() > 7:
            cat &= ~comp
    cat &= R < 31
    k, lab, st, _ = cv2.connectedComponentsWithStats(u8(cat), connectivity=8)
    return lab == 1 + st[1:, 4].argmax()


# --- drawing in his style ------------------------------------------------------------------------------------------

def mask_of(geom) -> np.ndarray:
    m = np.zeros((N, N), np.uint8)
    for pg in getattr(geom, "geoms", [geom]):
        if pg.is_empty:
            continue
        ext = np.asarray(pg.exterior.coords)
        cv2.fillPoly(m, [np.round(np.c_[C + ext[:, 0] * PX, C - ext[:, 1] * PX]).astype(np.int32)], 1)
        for ring in pg.interiors:
            c = np.asarray(ring.coords)
            cv2.fillPoly(m, [np.round(np.c_[C + c[:, 0] * PX, C - c[:, 1] * PX]).astype(np.int32)], 0)
    return m.astype(bool)


def rim(mask, width=INK):
    """The band of a shape within width mm of its edge (where his outline goes)."""
    d = cv2.distanceTransform(u8(np.pad(mask, 1)), cv2.DIST_L2, 5)[1:-1, 1:-1]
    return mask & (d <= width * PX)


@dataclass
class Layer:
    rgb: np.ndarray
    alpha: np.ndarray
    kind: str = "cat"         # for the 3D tops: cat (raised outlines), arm, hat or wall (working parts, smooth)

    @classmethod
    def empty(cls, kind="cat"):
        return cls(np.zeros((N, N, 3), np.float32), np.zeros((N, N), bool), kind)

    def paint(self, mask, colour):
        self.rgb[mask] = colour
        self.alpha |= mask
        return self


def part(geom, colour, *, outline_clip=None, dark=None, dark_side=None, kind="arm") -> Layer:
    """A filled shape with his plum outline. dark: a second tone on one side (his shading)."""
    lay = Layer.empty(kind)
    m = mask_of(geom)
    lay.paint(m, colour)
    if dark is not None:
        lay.paint(m & dark_side, dark)
    edge = rim(m)
    if outline_clip is not None:
        edge &= outline_clip
    lay.paint(edge, PLUM)
    return lay


def sparkle(cx, cy, size):
    """His four-point star, as a shape."""
    pts = []
    for k in range(8):
        a = math.radians(90 + 45 * k)
        r = size if k % 2 == 0 else size * 0.32
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return sg.Polygon(pts)


def bezier(p0, p1, p2, n=60):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2 = map(np.asarray, (p0, p1, p2))
    pts = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2
    d = 2 * (1 - t) * (p1 - p0) + 2 * t * (p2 - p1)
    return t[:, 0], pts, d / np.linalg.norm(d, axis=1, keepdims=True)


def swept(p0, p1, p2, w0, w1, round_end=True):
    """A part along a curve, w0 wide at the start to w1 at the end, the end fully rounded."""
    t, pts, tan = bezier(p0, p1, p2)
    nrm = np.c_[-tan[:, 1], tan[:, 0]]
    w = (w0 + (w1 - w0) * t)[:, None] / 2
    poly = sg.Polygon(np.r_[pts + nrm * w, (pts - nrm * w)[::-1]]).buffer(0)
    if round_end:
        poly = unary_union([poly, sg.Point(*pts[-1]).buffer(w1 / 2, quad_segs=24)])
    return poly


def line_part(a, b, width):
    return sg.LineString([a, b]).buffer(width / 2, quad_segs=24)


# --- the cats with working parts changed ---------------------------------------------------------------------------

def edit_unicorn(im, cat):
    art = Layer(im.copy(), cat.copy())
    # The horn: straight out the front (the 90 degree port), 6 mm wide at the head like the printed arms, 4 mm at its
    # rounded tip, the tip's far side at 34 mm. It covers his shorter, thinner horn.
    horn = swept((0.0, 10.4), (0.0, 21.0), (0.0, REACH - 2.0), 6.0, 4.0)
    hm = mask_of(horn)
    hl = part(horn, (252, 213, 116), dark=(230, 169, 57), dark_side=X > 0.15)
    inside = hm & ~rim(hm)
    hl.paint(inside & (X < -0.6) & (X > -1.9) & ~rim(hm, INK + 0.2), (253, 243, 195))
    for y0 in np.arange(14.5, 31.0, 3.4):          # his spiral bands, as lines (Allen: "lines to the unicorn horn")
        band = sg.LineString([(-4, y0 - 1.6), (4, y0 + 1.6)]).buffer(0.32)
        hl.paint(mask_of(band) & inside, PLUM)
    return [art, hl], {}


def edit_wizard(im, cat, sheet=None):
    art = Layer(im.copy(), cat.copy())
    # His staff (brown), found from its colour: a line fit through it; his orb from its blue.
    brown = (np.abs(im - np.float32([186, 129, 88])).sum(2) < 70) & (X > 6) & (Y < 14) & (R < 30)
    pts = np.c_[X[brown], Y[brown]]
    mean = pts.mean(0)
    u = np.linalg.svd(pts - mean)[2][0]
    u = u if u[1] > 0 else -u
    s = (pts - mean) @ u
    old_lo = mean + s.min() * u
    blue = (np.abs(im - np.float32([131, 210, 244])).sum(2) < 60) & (X > 12) & (Y > 5) & (R < 30)
    orb_old = np.array([X[blue].mean(), Y[blue].mean()])
    old_staff = mask_of(unary_union([line_part(tuple(old_lo - 2.5 * u), tuple(orb_old), 3.4),
                                     sg.Point(*orb_old).buffer(4.0)]))
    # The new staff, held in his right paw (Allen: "the wizzard wand needs to be more attached to the body"): from
    # below the paw, behind his cheek, out through the front-right port; the paw on top of it. 3.6 mm wide (his is
    # 1.4 mm: it would snap); orb 6.6 mm across, far side at 34 mm.
    plum = is_plum(im)
    k, lab, st, cen = cv2.connectedComponentsWithStats(u8(cat & ~plum), connectivity=4)
    cx, cy = (cen[:, 0] - C) / PX, (C - cen[:, 1]) / PX
    paws = [i for i in range(1, k) if st[i, 4] > 2 * PX * PX and 0.5 < cx[i] < 6 and -6 < cy[i] < -2]
    paw_i = max(paws, key=lambda i: st[i, 4])
    paw = fill_holes(cv2.dilate(u8(lab == paw_i), disk(INK * PX + 1)).astype(bool)) & cat
    # His head, down to his collar line carried out to the outline (his head and body are one colour, joined there).
    old_tail = cat & (X > 0) & (Y < 4.0) & ~cv2.dilate(u8(cat[:, ::-1]), disk(2)).astype(bool)
    head = cat & (Y > -1.0 + np.maximum(np.abs(X) - 5.5, 0) * 0.45) & (Y < 10.5) & ~old_tail & ~old_staff
    grip = np.array([cx[paw_i], cy[paw_i]])
    port = np.array([R_BASE * math.cos(math.radians(30)), R_BASE * math.sin(math.radians(30))])
    d = (port - grip) / np.linalg.norm(port - grip)
    orb_r, w = 3.3, 3.6
    b = 2 * port @ d
    t = (-b + math.sqrt(b * b - 4 * (port @ port - (REACH - orb_r) ** 2))) / 2
    orb = port + t * d
    lo = grip - d * 5.5
    staff_geom = line_part(tuple(lo), tuple(orb), w)
    new_staff = mask_of(staff_geom)
    # Erase his staff and his tail (half of it was under his staff): the tail is cat-cat's, the same drawing in his
    # colours (orange to grey, its cream tip kept).
    art.alpha &= ~(old_staff | old_tail | ((X > 9.6) & (Y > 3.5)))     # (right of his head there was only staff)
    # The hat: his brim and the cone's foot stay; the cone above them is redrawn to come out the front.
    ear = (np.abs(im - np.float32([105, 98, 132])).sum(2) < 40) & (Y > 14) & (X < -3)
    k, lab, st, _ = cv2.connectedComponentsWithStats(u8(ear))
    ear_core = np.isin(lab, [i for i in range(1, k) if st[i, 4] > 60])
    keep_ear = cv2.dilate(u8(ear_core), disk(0.95 * PX)).astype(bool)
    cut = 14.7
    art.alpha &= ~((Y > cut) & ~keep_ear & (X > -6.5))
    purple = np.float32([141, 115, 215])
    old_moon = (Y > 12.9) & (Y < 15.6) & (X > 1.0) & (X < 6.1) & (np.abs(im - purple).sum(2) > 18) & ~is_plum(im)
    art.rgb[art.alpha & old_moon] = purple            # his moon moves up with the new cone
    # The whole hat drawn again in his style (with his foot kept, the new cone's sides met his old ones in little
    # hooks): his brim as an ellipse fitted to its lower edge, the cone standing in it out the front, his gold band
    # along the cone's foot (a curve fitted to his).
    lilac = (im[..., 2] - im[..., 0] > 40) & (im[..., 2] > 140) & (np.abs(X) < 9)
    gold_band = (np.abs(im - np.float32([249, 216, 127])).sum(2) < 60) & (Y > 10.5)
    old_hat = (Y > 8.0) & cv2.dilate(u8((lilac | gold_band) & (Y > 8.3)), disk(0.85 * PX)).astype(bool)
    art.alpha &= ~(old_hat & ~keep_ear)
    brim = sg.Point(0, 0).buffer(1.0, quad_segs=64)
    brim = sg.Polygon(np.asarray(brim.exterior.coords) * [8.6, 4.37] + [0.0, 12.35])
    band_y = lambda x: 10.97 + 0.077 * x ** 2                 # the middle of his band
    xs = np.linspace(-5.4, 6.1, 60)
    band = sg.LineString(np.c_[xs, band_y(xs)]).buffer(0.47, quad_segs=12)
    p0, p1, p2 = (0.45, 13.4), (-0.3, 21.0), (0.7, 26.2)
    whole = unary_union([swept(p0, p1, p2, 13.3, 3.6), sg.box(p0[0] - 6.65, 9.0, p0[0] + 6.65, p0[1] + 0.5)])
    foot = sg.Polygon(np.r_[np.c_[np.linspace(-9, 9, 80), band_y(np.linspace(-9, 9, 80)) - 0.47],
                            [[9, 40], [-9, 40]]])                # the cone shows above the band's lower edge
    cone = whole.intersection(foot)
    hat = part(brim, (105, 81, 181), kind="hat")
    hat.paint(mask_of(cone), purple)
    hat.paint(rim(mask_of(whole)) & mask_of(cone), PLUM)
    hat.paint(mask_of(band) & mask_of(cone) & ~rim(mask_of(whole)), (249, 216, 127))
    cm = mask_of(cone) & ~rim(mask_of(whole))
    moon = sg.Point(3.5, 17.1).buffer(1.45).difference(sg.Point(4.05, 17.55).buffer(1.25))
    hat.paint(mask_of(moon) & cm, (249, 222, 142))
    hat.paint(mask_of(sparkle(-0.7, 19.6, 1.25)) & cm, (249, 222, 142))
    hat.paint(mask_of(sparkle(0.75, 26.25, 1.1)) & cm, (249, 222, 142))
    # Staff colours: his brown, darker wraps, the orb with its highlight; behind his head, under his paw.
    st_l = part(staff_geom, (186, 129, 88))
    inner = new_staff & ~rim(new_staff)
    nrm = np.array([-d[1], d[0]])
    for k_ in np.arange(2.0, 30.0, 4.2):
        p = lo + d * k_
        if np.hypot(*p) > np.hypot(*orb) - orb_r - 1.0:
            break
        wrap = sg.LineString([tuple(p - nrm * 3 - d * 0.5), tuple(p + nrm * 3 + d * 0.5)]).buffer(0.35)
        st_l.paint(mask_of(wrap) & inner, (129, 88, 70))
    orb_geom = sg.Point(*orb).buffer(orb_r, quad_segs=32)
    orb_l = part(orb_geom, (131, 210, 244))
    om = mask_of(orb_geom) & ~rim(mask_of(orb_geom))
    orb_l.paint(mask_of(sg.Point(orb[0] - 1.0, orb[1] + 1.0).buffer(0.75)) & om, (242, 252, 251))
    hidden = (head | (cat & (Y > -3.0) & ~old_staff & ~old_tail)) & ~((X > 9.6) & (Y > 3.5))   # behind him
    st_l.alpha &= ~hidden
    k, lab, st, _ = cv2.connectedComponentsWithStats(u8(st_l.alpha & ~paw))
    st_l.alpha &= ~np.isin(lab, [i for i in range(1, k) if st[i, 4] < 4 * PX * PX])   # a sliver between paw and head
    st_l.rgb[st_l.alpha & ~paw & cv2.dilate(u8(hidden), disk(INK * PX)).astype(bool)] = PLUM
    paw_l = Layer(im.copy(), paw, kind="arm")        # level with the staff it holds
    tail_l = Layer.empty("cat")
    if sheet is not None:
        cc = place(sheet, "catcat")
        cc_cat = cutout(cc, "catcat")
        tail = cc_cat & (X > 0) & (Y < 4.0) & ~cv2.dilate(u8(cc_cat[:, ::-1]), disk(2)).astype(bool)
        tail = cv2.dilate(u8(tail), disk(1.5 * PX)).astype(bool) & cc_cat     # its base, under the body
        grey = np.median(im[cat & (np.abs(X) < 4) & (Y > -12) & (Y < -8)], axis=0)
        cream = (np.abs(cc - np.float32([253, 240, 222])).sum(2) < 60)
        tail_l.paint(tail, grey)
        tail_l.rgb[tail & cream] = (244, 238, 226)
        tail_l.rgb[tail & is_plum(cc)] = PLUM
    layers = [tail_l, art, hat, st_l, orb_l, paw_l]
    info = {"orb_deg": round(math.degrees(math.atan2(orb[1], orb[0])), 1),
            "staff_deg": round(math.degrees(math.atan2(d[1], d[0])), 1)}
    return layers, info


def edit_mermaid(im, cat):
    art = Layer(im.copy(), cat.copy())
    cut_hi, cut_lo = -17.5, -19.9
    fin = cat & (Y <= cut_lo)
    # Move the fin back so its far side is at 34 mm (it faces outward as he drew it).
    fy, fx = Y[fin], X[fin]
    dy = 0.0
    for _ in range(40):                  # (+0.2: the rounding of the fin's tips at the end takes that off)
        dy += REACH + 0.2 - np.hypot(fx, fy - dy).max()
    shift = int(round(dy * PX))
    dy = shift / PX
    art.alpha &= ~(cat & (Y < cut_hi))
    moved = np.zeros_like(fin)
    moved[shift:] = fin[:-shift]
    moved_rgb = np.zeros_like(art.rgb)
    moved_rgb[shift:] = im[:-shift]
    fin_l = Layer.empty("arm")
    fin_l.paint(moved, 0)
    fin_l.rgb[moved] = moved_rgb[moved]
    # A stem from his tail to the fin, 5 mm wide where it meets the fin.
    row = cat & (np.abs(Y - cut_hi) < 0.5 / PX) & (np.abs(X) < 9)
    xl, xr = X[row].min(), X[row].max()
    top = cut_lo - dy + 0.6
    yb = cut_lo - dy - 1.6

    def side(x0, sign):
        return bezier((x0, cut_hi), (x0 + sign * 1.8, cut_hi - 2.4), (-sign * 2.5, top))[1]
    left, right = side(xl, 1), side(xr, -1)
    stem = sg.Polygon(np.r_[[(xl * 0.8, cut_hi + 1.2)], left, [(-2.5, yb), (2.5, yb)], right[::-1],
                            [(xr * 0.8, cut_hi + 1.2)]]).buffer(0)
    stem_l = part(stem, (61, 191, 183))
    # "the mermaid's half should be a complete line": his thin line along the top of her gold band, drawn again
    # whole and as wide as his outline, from side to side (a curve fitted to his).
    thin = cat & (im.sum(2) < 420) & (im[..., 1] < 120) & (Y > -9.3) & (Y < -5.8) & (np.abs(X) < 8.0)
    coef = np.polyfit(X[thin], Y[thin], 2)
    xs = np.linspace(-11.0, 11.0, 120)
    waist = mask_of(sg.LineString(np.c_[xs, np.polyval(coef, xs)]).buffer(0.32))
    art.rgb[waist & cat] = PLUM
    # Scales (Allen: "give some scales to the mermaid tail"): rows of half circles in his plum, in place of his
    # white waves, from his gold band down the stem to the fin.
    teal = art.alpha & ~is_plum(im) & (im[..., 1] - im[..., 0] > 40) & (Y < -7.0)
    art.rgb[teal & (im[..., 0] > 110)] = (61, 191, 183)
    r = 2.0
    arcs = []
    for j, cy in enumerate(np.arange(-9.4, top - 1.0, -r)):
        for cx in np.arange(-12.0, 12.0, 2 * r) + (r if j % 2 else 0.0):
            a = np.radians(np.linspace(180, 360, 25))
            arcs.append(sg.LineString(np.c_[cx + r * np.cos(a), cy + r * np.sin(a)]))
    scales = mask_of(unary_union(arcs).buffer(0.25, quad_segs=8))
    art.rgb[scales & teal] = PLUM
    stem_in = mask_of(stem) & ~rim(mask_of(stem))
    stem_l.rgb[scales & stem_in] = PLUM
    return [stem_l, art, fin_l], {"fin_moved_mm": round(dy, 2)}


def wing(root, deg, far, w_root, w_end):
    """A wing in his style: narrow where it leaves the body, a broad rounded end whose far side is far mm from the
    centre in the direction deg (a port)."""
    root = np.asarray(root, float)
    target = far * np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))])
    end = target.copy()
    for _ in range(40):                  # the end's centre, so the wing's farthest point sits at the target
        g = unary_union([sg.Point(*root).buffer(w_root / 2), sg.Point(*end).buffer(w_end / 2)]).convex_hull
        c = np.asarray(g.exterior.coords)
        r = np.hypot(c[:, 0], c[:, 1])
        i = r.argmax()
        end += target - c[i]
    return g, root, end


def edit_fairy(im, cat):
    """His wings are see-through on the sheet (the ring shows through them), so they are drawn again as solid
    wings in his colours: the front pair out the front-diagonal ports, the back pair out the back-diagonal ones."""
    plum = is_plum(im)
    k, lab, st, _ = cv2.connectedComponentsWithStats(u8(cat & ~plum), connectivity=4)
    core = np.zeros_like(cat)
    for i in range(1, k):
        if st[i, 4] < 40:
            continue
        comp = lab == i
        r_, _, b_ = np.median(im[comp], axis=0)
        if not (b_ > r_ and r_ < 235 and Y[comp].mean() < 10):      # not a bit of wing
            core |= comp
    body = fill_holes(cat & cv2.dilate(u8(core), disk(0.9 * PX)).astype(bool))
    art = Layer(im.copy(), body)
    back, info = [], {}
    for root, deg, far, w0, w1 in (((-5.5, 1.5), 150, R_BASE + 12, 5.0, 13.0),
                                   ((-6.0, -7.0), 210, R_BASE + 8, 4.5, 9.5)):
        for sx in (1, -1):
            g, r0, e = wing((sx * root[0], root[1]), 180 - deg if sx < 0 else deg, far, w0, w1)
            lay = part(g, (214, 238, 252))
            ax = (e - r0) / np.linalg.norm(e - r0)
            nx = np.array([-ax[1], ax[0]])
            inner = mask_of(g) & ~rim(mask_of(g), INK + 0.5)
            # A slight pattern in plum so they read as wings (Allen: "the the wing some slight patter so its clear
            # that those r wings"): a line round the inside of the wide end, and a vein down the middle to it.
            L = float(np.linalg.norm(e - r0))
            inset = 1.6 if w1 < 11 else 1.9
            ring_ = sg.LineString(np.asarray(g.buffer(-inset, quad_segs=24).exterior.coords))
            far_half = sg.Polygon([tuple(r0 + ax * L * 0.55 + nx * 20), tuple(r0 + ax * L * 0.55 - nx * 20),
                                   tuple(r0 + ax * (L + 20) - nx * 20), tuple(r0 + ax * (L + 20) + nx * 20)])
            vein = sg.LineString([tuple(r0 + ax * 4.5), tuple(e + ax * (w1 / 2 - inset))])
            lines = unary_union([ring_.intersection(far_half), vein]).buffer(0.25, quad_segs=8)
            lay.paint(mask_of(lines) & inner, PLUM)
            back.append(lay)
        info[f"wing_{deg}"] = {"reach": far}
    return back + [art], info


def edit_shield(im, cat):
    """His wall, drawn again as a clean arc in his style (in two colours his notch and ornament read as a smudge):
    from 15.0 to 19.95 mm, its round ends where his are (on the front-diagonal ports), plain with five dots. His wall hangs from the helmet by the plume alone (about 1.5 mm wide), so a neck 7 mm wide in
    the helmet's colour goes behind his drawing, between the helmet and the wall: only its sides show beside the
    plume."""
    art = Layer(im.copy(), cat.copy())
    art.alpha &= ~(cat & (R >= 14.95) & (Y > 3))
    neck = part(sg.box(-3.5, 11.8, 3.5, 15.6), (185, 199, 216), kind="cat")
    r_in, r_out, ends = 15.0, 19.95, (28.6, 151.4)       # his wall, measured
    rc, w = (r_in + r_out) / 2, (r_out - r_in) / 2
    t = np.radians(np.linspace(ends[0] + math.degrees(w / rc), ends[1] - math.degrees(w / rc), 120))
    arc = sg.LineString(np.c_[rc * np.cos(t), rc * np.sin(t)]).buffer(w, quad_segs=24)
    wall = part(arc, (128, 155, 193), kind="wall")
    for deg in np.linspace(45.0, 135.0, 5):          # Allen: "the shield top can just be blank or dots"
        c = (rc * math.cos(math.radians(deg)), rc * math.sin(math.radians(deg)))
        wall.paint(mask_of(sg.Point(*c).buffer(0.8)), PLUM)
    art.alpha &= ~((Y > 13.35) & (np.abs(X) < 2.2))  # his plume: the neck shows plain there
    return [neck, art, wall], {}


EDITS = {"unicorn": edit_unicorn, "wizard": edit_wizard, "mermaid": edit_mermaid, "fairy": edit_fairy,
         "shield": edit_shield}
KINDS = {"cat": 1, "arm": 2, "hat": 3, "wall": 4, "dome": 5}


# Tails (Allen: "give the cat tails some pattern or stripe, it all look like bananna now"): a point in each tail and
# the point where it leaves the body, mm. The unicorn keeps his rainbow ("maybe the unicorn should still have rainbow
# tail pattern"), with plum lines between its bands; the others get stripes across.
TAILS = {"catcat": ((14.0, -3.0), (8.5, -11.5)), "unicorn": ((14.0, -3.0), (8.5, -11.5)),
         "wizard": ((14.0, -3.0), (8.5, -11.5)), "fairy": ((14.0, -3.0), (8.5, -11.5)),
         "shield": ((14.5, -3.0), (8.5, -13.0))}
RAINBOW = [(168, 230, 207), (254, 222, 138), (254, 178, 199)]     # his unicorn's tail: mint, yellow, pink
STRIPE, STRIPE_GAP = 0.6, 2.4     # mm: a stripe's width, and from one stripe to the next


def tail_of(rgb, alpha, seed, base):
    """The tail's fill (inside its outline), and for each pixel how far along the tail it is, mm from the body."""
    from skimage.graph import MCP_Geometric
    fill = alpha & ~is_plum(rgb)
    k, lab = cv2.connectedComponents(u8(fill), connectivity=4)
    i = lab[int(round(C - seed[1] * PX)), int(round(C + seed[0] * PX))]
    assert i > 0, f"tail seed {seed} is not in a tail"
    tail = lab == i
    ys, xs = np.nonzero(tail)
    j = np.argmin((xs - (C + base[0] * PX)) ** 2 + (ys - (C - base[1] * PX)) ** 2)
    cost = np.where(tail, 1.0, np.inf)
    d_base = MCP_Geometric(cost).find_costs([(ys[j], xs[j])])[0]
    tip = np.unravel_index(np.where(tail, d_base, -1).argmax(), tail.shape)
    d_tip = MCP_Geometric(cost).find_costs([tip])[0]
    length = d_base[tip]
    d_base, d_tip = np.where(tail, d_base, 0.0), np.where(tail, d_tip, 0.0)
    along = np.where(tail, (d_base - d_tip + length) / 2, 0.0) / PX
    return tail, along, length / PX


def tail_pattern(rgb, alpha, key):
    if key not in TAILS:
        return {}
    tail, along, length = tail_of(rgb, alpha, *TAILS[key])
    if key == "unicorn":
        lab = np.argmin([np.abs(rgb - np.float32(c)).sum(2) for c in RAINBOW], axis=0).astype(np.uint8)
        lab = cv2.medianBlur(np.where(tail, lab + 1, 0).astype(np.uint8), 5)
        edge = np.zeros_like(tail)
        for a in range(1, 4):
            m = u8(lab == a)
            edge |= (cv2.dilate(m, np.ones((3, 3), np.uint8)) > 0) & ~(m > 0) & (lab > 0)
        lines = cv2.dilate(u8(edge), disk(0.22 * PX)).astype(bool) & tail
        rgb[lines] = PLUM
        return {"tail": f"rainbow, {len(RAINBOW) - 1} lines"}
    n = max(2, int((length - 3.6) / STRIPE_GAP) + 1)
    at = np.linspace(2.0, length - 1.6, n)
    stripes = tail & (np.abs(along[..., None] - at).min(-1) < STRIPE / 2)
    rgb[stripes] = PLUM
    return {"tail": f"{n} stripes along {length:.1f} mm"}


def ports_used(alpha):
    """Each part past the 40 mm circle (plus 0.4 mm): where it crosses the circle and how far it reaches."""
    out = alpha & (R > R_BASE + 0.4)
    k, lab = cv2.connectedComponents(u8(out))
    spans = []
    for i in range(1, k):
        m = lab == i
        a = np.degrees(np.arctan2(Y[m], X[m]))
        near = np.abs(R[m] - R_BASE - 0.6) < 0.3
        spans.append({"reach": round(float(R[m].max()), 2), "far_deg": round(float(a[R[m].argmax()]), 1),
                      "crosses_deg": round(float(np.median(a[near])), 1) if near.any() else None})
    return spans


def build(img: np.ndarray, key: str):
    """One cat top seen from above: RGBA on the canvas, and notes."""
    im = place(img, key)
    cat = cutout(im, key)
    if key == "princess":
        # Allen, 2026-12-12: "the princes rim can just be circle dont worry about the little circle pattern": the
        # light dots round her dress's rim take the rim's pink
        dots = (R > 15.0) & (np.abs(im - np.float32([252, 179, 208])).sum(2) > 40) & ~is_plum(im, 160)
        im = im.copy()
        im[dots] = (252, 179, 208)
        # "complete the circle on the princess": the ring round her (his stitches broke it) drawn again whole, a
        # circle fitted to his, behind the bow; his stitches take the dress's pink.
        plum = is_plum(im)
        bow = fill_holes(cv2.dilate(u8((np.abs(X) < 5) & (Y < -9.0) & (Y > -15.5) & (
            (np.abs(im - np.float32([232, 104, 160])).sum(2) < 90) | (np.abs(im - np.float32([249, 216, 127])).sum(2) < 90))),
            disk(INK * PX + 2)).astype(bool))
        pts = plum & (R > 10.0) & (R < 15.0) & (Y < 3.0) & ~bow
        A = np.c_[X[pts], Y[pts], np.ones(pts.sum())]
        sol = np.linalg.lstsq(A, X[pts] ** 2 + Y[pts] ** 2, rcond=None)[0]
        c0 = sol[:2] / 2
        rr = math.sqrt(sol[2] + c0 @ c0)
        d = np.hypot(X - c0[0], Y - c0[1])
        stitches = (np.abs(d - rr) < 2.6) & ~plum & ~bow & (im.sum(2) > 690)
        inside = d < rr
        im[stitches & inside] = np.median(im[inside & (np.abs(d - rr + 2.0) < 0.3) & ~plum & ~stitches], axis=0)
        im[stitches & ~inside] = np.median(im[~inside & (np.abs(d - rr - 2.0) < 0.3) & ~plum & ~stitches & (R < 15)],
                                           axis=0)
        im[(np.abs(d - rr) < 0.33) & ~bow] = PLUM
        info0 = {"ring": {"centre": [round(float(c0[0]), 2), round(float(c0[1]), 2)], "r": round(rr, 2)}}
    else:
        info0 = {}
    extra = {"sheet": img} if key == "wizard" else {}
    layers, info = EDITS[key](im, cat, **extra) if key in EDITS else ([Layer(im.copy(), cat.copy())], {})
    info = {**info0, **info}
    rgb = np.zeros((N, N, 3), np.float32)
    alpha = np.zeros((N, N), bool)
    kinds = np.zeros((N, N), np.uint8)
    for lay in layers:
        rgb[lay.alpha] = lay.rgb[lay.alpha]
        alpha |= lay.alpha
        kinds[lay.alpha] = KINDS[lay.kind]
    # Trim thin bits past the outline (whiskers on the background), keep the one piece, ink the outline again.
    alpha = cv2.morphologyEx(u8(alpha), cv2.MORPH_OPEN, disk(0.55 * PX)).astype(bool)
    k, lab, st, _ = cv2.connectedComponentsWithStats(u8(alpha))
    alpha = lab == 1 + st[1:, 4].argmax()
    specks = fill_holes(alpha) & ~alpha            # pin holes close; gaps (tail and body) stay open
    k, lab, st, _ = cv2.connectedComponentsWithStats(u8(specks))
    pins = np.isin(lab, [i for i in range(1, k) if st[i, 4] < 1.5 * PX * PX])
    rgb[pins] = PLUM
    alpha |= pins
    info.update(tail_pattern(rgb, alpha, key))
    rgb[rim(alpha)] = PLUM
    rgba = np.dstack([np.clip(rgb, 0, 255), alpha * 255.0]).astype(np.uint8)
    # What each pixel is in 3D: the princess is all dome; a pin hole takes the kind around it.
    if key == "princess":
        kinds[:] = KINDS["dome"]
    filled = kinds > 0
    idx = cv2.distanceTransformWithLabels(u8(~filled), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)[1]
    src = np.zeros(idx.max() + 1, np.uint8)
    src[idx[filled]] = kinds[filled]
    kinds = np.where(alpha, src[idx], 0).astype(np.uint8)
    info["reach"] = round(float(R[alpha].max()), 2)
    info["past_the_base"] = ports_used(alpha)
    return rgba, kinds, info


CAPTIONS = {
    "catcat": "Pawn: nothing past the base",
    "unicorn": "Horn out the front, 14 mm past the base\n(6 mm wide at the head, like the arms you printed)",
    "princess": "Her dress is the dome, to the edge all round\n(shaped like C2: see the side view)",
    "wizard": "Hat out the front, 8 mm past, sloping down\nStaff in his paw, out the front-right port, orb 14 mm past",
    "mermaid": "Tail out the back, fin 14 mm past the base,\nfins facing outward as you drew them",
    "fairy": "Wings at the four diagonal ports:\nfront pair 12 mm past, back pair 8 mm past",
    "shield": "Wall flush with the edge across the front,\nits ends on the front-diagonal ports",
}


def sheet(art: str, out_dir: str):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(out_dir, exist_ok=True)
    img = sheet_image(art)
    fig, axes = plt.subplots(2, 4, figsize=(16, 9.2))
    infos = {}
    H = C / PX
    for ax, key in zip(axes.flat, CROPS):
        rgba, kinds, info = build(img, key)
        infos[key] = info
        cv2.imwrite(os.path.join(out_dir, f"{key}.png"), cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA))
        cv2.imwrite(os.path.join(out_dir, f"{key}-parts.png"), kinds)       # KINDS codes, for cat_tops_3d.py
        ax.add_patch(plt.Circle((0, 0), R_BASE, fill=False, ec="#8f8f8f", lw=0.9, ls=(0, (4, 3)), zorder=1))
        ax.add_patch(plt.Circle((0, 0), REACH, fill=False, ec="#c9c9c9", lw=0.6, ls=":", zorder=1))
        for a in PORTS:
            ax.plot([R_BASE * math.cos(math.radians(a))], [R_BASE * math.sin(math.radians(a))], "o", ms=3.2,
                    color="#8f8f8f", zorder=1)
        e = H + 0.5 / PX
        ax.imshow(rgba, extent=(-e, e, -e, e), zorder=2, interpolation="antialiased")
        ax.set_xlim(-37, 37); ax.set_ylim(-37, 37); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(f"{TITLES[key]}\n{CAPTIONS[key]}", fontsize=9.5)
    ax = axes.flat[-1]
    ax.axis("off")
    ax.set_xlim(-37, 37); ax.set_ylim(-37, 37); ax.set_aspect("equal")
    ax.text(-36, 36, "Cat tops from above, true scale", fontsize=12, weight="bold", va="top")
    ax.text(-36, 30.5, "Your drawings, cut out (no ring, no background).\nDashed circle: the 40 mm base; dots: its six"
            " ports.\nDotted circle: 34 mm from the centre (14 mm past).\nWhiskers stop at the face (thin ones would"
            " snap).\nThe top of each drawing is the front.", fontsize=8.8, va="top", linespacing=1.35)

    def side(y0, title):            # side views, cut front to back, twice as tall as true so the heights read
        ax.text(-36, y0 + 11.0, title, fontsize=8.6, weight="bold", va="bottom")
        ax.add_patch(plt.Rectangle((-20, y0 - 7.0), 40, 7.0, fc="#e6e6e6", ec="#9b9b9b", lw=0.6))
    y0 = -7
    side(y0, "Princess: dome like C2, 1.2 mm at the edge to 4.0")
    xs = np.linspace(-20.4, 20.4, 200)
    h = 1.2 + 2.8 * (1 - (xs / 20.4) ** 2)
    ax.fill(np.r_[xs, 20.4, 20.0, 20.0, -20.0, -20.0, -20.4],
            np.r_[y0 + 2 * h, y0 - 2.0, y0 - 2.0, y0, y0, y0 - 2.0, y0 - 2.0], fc="#f7b8d0", ec="#3a2e4c", lw=0.9)
    y1 = -27
    side(y1, "Wizard: hat 5.0 mm on the head, down to 2.0 at its tip")
    xs = np.array([-20.0, 10.0, 15.0, 20.4, 28.0])
    top = np.array([2.0, 4.0, 5.0, 4.0, 2.0])
    ax.fill(np.r_[xs, 28.0, 20.4, 20.4, -20.0], np.r_[y1 + 2 * top, y1 - 2.0, y1 - 2.0, y1, y1],
            fc="#8d73d7", ec="#3a2e4c", lw=0.9)
    ax.annotate("slides off", xy=(24.0, y1 + 7.4), xytext=(29, y1 + 8.5), fontsize=8, ha="left",
                arrowprops=dict(arrowstyle="->", lw=0.7))
    ax.text(-36, -36.5, "Side views: front to the right, 2x taller than true; grey: the base.", fontsize=7.5)
    fig.tight_layout()
    out_png = os.path.join(out_dir, "cat-tops-proposal.png")
    fig.savefig(out_png, dpi=150)
    plt.close(fig)
    return out_png, infos


if __name__ == "__main__":
    import json
    import sys
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = sys.argv[2] if len(sys.argv) > 2 else "output/battle-discs/cat-tops"
    if out.lower().endswith((".pdf", ".png", ".jpeg", ".jpg")):
        sys.exit("the second argument is a folder")
    png, infos = sheet(sys.argv[1], out)
    print(png)
    print(json.dumps(infos, indent=1))
