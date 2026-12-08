"""Line drawings of our 3D models, the way furniture instructions draw them: white (or gray) shapes with black outlines,
thicker round the outside, hidden lines removed.

three.js renders three passes headless (`tools/lineart/`: part ids, view-space normals, depth); the edges are found
here: where the part changes, where the surface turns more than CREASE degrees, or where the depth jumps. Rendered at
twice the size and shrunk for smooth lines. An orthographic camera like the mock-ups': az 0 looks from the front (-y),
positive az from the right, el from above; `scale` is pixels per mm in the final picture.

Setup once per session: `cd tools/lineart && npm install` (three.js 0.160); Playwright's Chromium is preinstalled.

    from line_drawing import View, draw
    pic, proj = draw({"tower": (solid, dict(tone=255))}, View(az=30, el=20, w=900, h=1600, scale=6.0), work_dir)

`proj(x, y, z)` gives the picture's pixel for a point of the model (z up), for arrows drawn over it. `fit(parts, az, el,
w, h)` gives the View that fills a w x h box. Per part: `tone` (fill grey), `mode` ("all" lines, "outline" only, "none")
and `thin` (its outline drawn at the inner width: for lattices that would go black at a small size).
"""

from __future__ import annotations

import json
import math
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import manifold3d as m3d
import numpy as np
import trimesh
from PIL import Image

M = m3d.Manifold
HERE = Path(__file__).resolve().parent / "lineart"
CREASE = 32.0          # degrees: a sharper turn of the surface draws a line
DEPTH_JUMP = 1.2       # mm: a bigger step in depth between neighbouring pixels draws a line
SS = 2                 # supersampling


@dataclass
class View:
    az: float = 30.0
    el: float = 20.0
    w: int = 1000
    h: int = 1000
    scale: float = 4.0                      # px per mm in the final picture
    center: tuple | None = None             # model coordinates (x, y, z up); None: the middle of everything
    line: float = 2.4                       # inner line width, px
    outline: float = 4.2                    # outside line width, px
    extra: dict = field(default_factory=dict)


def _to_three(p):
    x, y, z = p
    return (x, z, -y)


def camera(view: View, center3):
    """(right, up) unit vectors of the picture and the centre, all in three.js coordinates."""
    a, e = math.radians(view.az), math.radians(view.el)
    zc = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
    xc = np.cross([0.0, 1.0, 0.0], zc)
    xc /= np.linalg.norm(xc)
    yc = np.cross(zc, xc)
    return xc, yc, np.asarray(center3, float)


def fit(parts: dict, az: float, el: float, w: int, h: int, pad: float = 10.0, **kw) -> View:
    """The View, w x h px, whose scale and centre just fit all the parts in, `pad` px to spare round them."""
    v = View(az=az, el=el, w=w, h=h, **kw)
    xc, yc, _ = camera(v, (0.0, 0.0, 0.0))
    pts = np.vstack([np.asarray(s.to_mesh().vert_properties)[:, :3] for s, _ in parts.values()])
    t = np.column_stack([pts[:, 0], pts[:, 2], -pts[:, 1]])
    u, vv = t @ xc, t @ yc
    v.scale = float(min((w - 2 * pad) / np.ptp(u), (h - 2 * pad) / np.ptp(vv)))
    c3 = xc * (u.min() + u.max()) / 2 + yc * (vv.min() + vv.max()) / 2
    v.center = (float(c3[0]), float(-c3[2]), float(c3[1]))
    return v


def write_glb(parts: dict, path: Path) -> None:
    sc = trimesh.Scene()
    for name, (s, _) in parts.items():
        m = s.rotate([-90, 0, 0]).to_mesh()           # z up -> three.js y up
        t = trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), process=False)
        sc.add_geometry(t, node_name=name, geom_name=name)
    sc.export(str(path))


def render_passes(jobs: list[dict]) -> None:
    jf = Path(jobs[0]["out"]).parent / "jobs.json"
    jf.write_text(json.dumps(jobs))
    r = subprocess.run(["node", str(HERE / "lineart.mjs"), str(jf)], capture_output=True, text=True, timeout=1800)
    if r.returncode != 0 or "error" in r.stdout:
        raise RuntimeError(r.stdout + r.stderr)


def _center(parts, view: View):
    if view.center is not None:
        return _to_three(view.center)
    bb = M.batch_boolean([s for s, _ in parts.values()], m3d.OpType.Add).bounding_box()
    return _to_three(((bb[0] + bb[3]) / 2, (bb[1] + bb[4]) / 2, (bb[2] + bb[5]) / 2))


def prepare(parts: dict, view: View, work: Path, name: str) -> dict:
    """Write the scene and return the render job for it."""
    work.mkdir(parents=True, exist_ok=True)
    glb = work / f"{name}.glb"
    write_glb(parts, glb)
    c = _center(parts, view)
    return dict(glb=str(glb), out=str(work / name), w=view.w * SS, h=view.h * SS, az=view.az, el=view.el,
                scale=view.scale * SS, center=list(c))


def projector(view: View, center3):
    xc, yc, c = camera(view, center3)

    def proj(x, y, z):
        p = np.array(_to_three((x, y, z))) - c
        return (view.w / 2 + p @ xc * view.scale, view.h / 2 - p @ yc * view.scale)
    return proj


def finish(parts: dict, view: View, job: dict) -> Image.Image:
    """The picture (RGBA, transparent round it) from the three passes."""
    out = job["out"]
    meta = json.loads(Path(out + "-names.json").read_text())
    names = meta["names"]
    ida = np.asarray(Image.open(out + "-id.png").convert("RGB")).astype(np.int32)
    ids = ida[..., 0] + 256 * ida[..., 1]                        # 0 = background
    nrm = np.asarray(Image.open(out + "-normal.png").convert("RGB")).astype(np.float32) / 255 * 2 - 1
    nrm /= np.maximum(np.linalg.norm(nrm, axis=2, keepdims=True), 1e-6)
    dp = np.asarray(Image.open(out + "-depth.png").convert("RGB")).astype(np.float64) / 255
    depth = (dp[..., 0] + dp[..., 1] / 255 + dp[..., 2] / 65025) * (meta["far"] - meta["near"]) + meta["near"]
    base = dict(tone=255, mode="all", thin=False)
    opts = [base] + [dict(base, **parts[n][1]) for n in names]
    mode = np.array([o["mode"] for o in opts])
    thin = np.array([bool(o["thin"]) for o in opts])
    tone = np.array([o["tone"] for o in opts], np.float32)
    H, W = ids.shape
    inner = np.zeros((H, W), bool)
    outer = np.zeros((H, W), bool)
    cos_t = math.cos(math.radians(CREASE))
    for dy, dx in ((0, 1), (1, 0)):
        a = (slice(0, H - dy), slice(0, W - dx))
        b = (slice(dy, H), slice(dx, W))
        ia, ib = ids[a], ids[b]
        da, db = depth[a], depth[b]
        front_a = da <= db                                       # mark the nearer pixel
        diff = ia != ib
        bg = diff & ((ia == 0) | (ib == 0))
        # Between two parts: a line unless one of them draws no lines of its own ("none" sits on its neighbour).
        both = diff & ~bg & (mode[ia] != "none") & (mode[ib] != "none")
        same = (~diff) & (ia > 0) & (mode[ia] == "all")
        crease = same & ((nrm[a] * nrm[b]).sum(axis=2) < cos_t)
        jump = same & (np.abs(da - db) > DEPTH_JUMP)
        fg_a = (ia > 0) & ((ib == 0) | front_a)
        # outside lines: on the part's own pixel
        om_a = bg & (ia > 0) & (mode[ia] != "none")
        om_b = bg & (ib > 0) & (mode[ib] != "none")
        outer[a] |= om_a & ~thin[ia]
        outer[b] |= om_b & ~thin[ib]
        inner[a] |= om_a & thin[ia]
        inner[b] |= om_b & thin[ib]
        e = both | crease | jump
        inner[a] |= e & fg_a
        inner[b] |= e & ~fg_a
    def thick(mask, width):
        d = max(1, int(round(width * SS)))
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))
        return cv2.dilate(mask.astype(np.uint8), k) > 0
    lines = thick(inner, view.line) | thick(outer, view.outline)
    fill = tone[ids]
    alpha = ((ids > 0) | lines).astype(np.float32)
    rgb = np.where(lines, 0.0, fill)
    small = lambda x: cv2.resize(x, (W // SS, H // SS), interpolation=cv2.INTER_AREA)
    a_s = small(alpha)
    # premultiplied shrink, so the edges stay dark rather than going grey on transparent
    c_s = small(rgb * alpha) / np.maximum(a_s, 1e-6)
    img = np.dstack([c_s, c_s, c_s, a_s * 255]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(img, "RGBA")


def draw(parts: dict, view: View, work: Path, name: str = "scene"):
    job = prepare(parts, view, work, name)
    render_passes([job])
    return finish(parts, view, job), projector(view, job["center"])


def draw_many(items: list[tuple[str, dict, View]], work: Path) -> dict:
    """Several drawings with one browser: {name: (picture, projector)}."""
    jobs = [prepare(p, v, work, n) for n, p, v in items]
    render_passes(jobs)
    return {n: (finish(p, v, j), projector(v, j["center"])) for (n, p, v), j in zip(items, jobs)}
