"""Battle discs: the four base outlines (Allen, 2026-12-12) and the base solid built around them.

Rules from his brief (word for word in CLAUDE.md, "Bases and toppers"): nothing past a circle 40.0 mm across; six
ports, arcs 6 mm long on that circle, centred on the hexagon hole's corners (on +x and every 60 degrees); a solid
middle 32 mm across; between ports the outline cuts inward (except the round one). The footprint is round, 40 mm minus
twice the band's width across, and the band is a ruled surface: straight lines running outward from the footprint's
edge on the table to the outline's edge at the band's lift. Above the band a vertical rim, then the 0.6 x 0.6 top
chamfer (square to the outline) to the deck.

How it is built: every outline is star-shaped round the centre (one point per direction), so the base is swept round
the centre. For each direction the cut through the centre is the same drawing (deck, chamfer, rim, band, footprint)
with its corners rounded 0.2 mm in that cut; the band's straight line in the cut is the ruled surface's line, since
each line runs straight out from the centre's direction (the footprint point and the outline point at one angle). The
deck's edge is the outline moved in 0.6 mm square to itself. Coordinates as printed: deck on the plate (z = 0), band up.
"""
from __future__ import annotations

import math

import manifold3d as m3d
import numpy as np
import shapely.geometry as sg

PORT_RADIUS = 20.0        # the shared circle, 40.0 mm across
PORT_ARC = 6.0            # mm along the circle, centred on each hexagon corner
PORT_ANGLES = [60.0 * k for k in range(6)]   # degrees; the hole's corners point at +x and every 60 degrees
VALLEY_RADIUS = 16.0      # flower and star: the valley's deepest point (after rounding), so the middle 32 mm is solid
VALLEY_ROUND = 2.0
CORNER_ROUND = 0.2        # convex corners of the outline in plan (hexagon and star), outside the 6 mm port arcs
STEP = 0.05               # mm between points along the outline
KINDS = ("round", "hexagon", "flower", "star")


def _arc(c, r, a0, a1, step=STEP):
    n = max(2, math.ceil(abs(a1 - a0) * r / step))
    return [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(a0, a1, n + 1)]


def _line(p, q, step=STEP):
    n = max(1, math.ceil(math.dist(p, q) / step))
    return [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for t in np.linspace(0, 1, n + 1)]


def _at(r, a):
    return np.array([r * math.cos(a), r * math.sin(a)])


def sector(kind: str, port_arc: float = PORT_ARC) -> tuple[list[tuple[float, float]], dict]:
    """The outline from the port on +x (0 degrees) to the valley or side middle at 30 degrees, and its numbers.
    port_arc 0 gives a pointed corner (rounded CORNER_ROUND in plan) touching the circle at the port."""
    R, a0, mid = PORT_RADIUS, port_arc / 2 / PORT_RADIUS, math.radians(30)
    info = {}
    if kind == "round":
        return _arc((0, 0), R, 0, mid), info
    # the port arc: exactly port_arc / 2 each side of the corner (a single point when pointed)
    pts = _arc((0, 0), R, 0, a0) if a0 > 0 else [(R, 0.0)]
    if kind == "hexagon":
        f = CORNER_ROUND
        c1 = _at(R - f, a0)                                  # the 0.2 mm rounding, tangent to the circle at the arc's end
        n = _at(1.0, mid)                                   # the straight side, square to 30 degrees
        h = float(c1 @ n) + f
        pts += _arc(c1, f, a0, mid)[1:]
        pts += _line(tuple(c1 + f * n), tuple(h * n))[1:]
        info["side_middle"] = h
        return pts, info
    c2 = _at(VALLEY_RADIUS + VALLEY_ROUND, mid)              # the valley's 2 mm rounding, its deepest point at 16.0
    if kind == "star":
        f = CORNER_ROUND
        c1 = _at(R - f, a0)
        d = c2 - c1
        D = float(np.hypot(*d))
        psi = math.acos((f + VALLEY_ROUND) / D)               # the straight side: tangent to both roundings, between them
        base = math.atan2(d[1], d[0])
        na = next(a for a in (base + psi, base - psi) if float(_at(1.0, a) @ c1) > 0)   # the centre on the inside
        n = _at(1.0, na)
        t1, t2 = c1 + f * n, c2 - VALLEY_ROUND * n
        pts += _arc(c1, f, a0, na)[1:]
        pts += _line(tuple(t1), tuple(t2))[1:]
        pts += _arc(c2, VALLEY_ROUND, na + math.pi, mid + math.pi)[1:]
        info.update(side_angle=math.degrees(na), corner_turn=math.degrees(na - a0))
        return pts, info
    if kind == "flower":
        # petal: a circle inside the 40 mm one, touching it at the port arc's end (so the petal runs on from the arc
        # with no corner) and touching the valley rounding: |c2 - (R - rho) e| = rho + v, solved for rho
        e, v = _at(1.0, a0), VALLEY_ROUND
        k = float(c2 @ e)
        rho = (float(c2 @ c2) - 2 * R * k + R * R - v * v) / (2 * (R + v - k))
        cp = _at(R - rho, a0)
        u = (c2 - cp) / np.hypot(*(c2 - cp))
        ua = math.atan2(u[1], u[0])
        pts += _arc(cp, rho, a0, ua)[1:]
        pts += _arc(c2, VALLEY_ROUND, ua + math.pi, mid + math.pi)[1:]
        info.update(petal_radius=rho)
        return pts, info
    raise ValueError(kind)


def outline(kind: str, port_arc: float = PORT_ARC) -> tuple[np.ndarray, dict]:
    """The whole outline, anticlockwise from +x, no point repeated, one point per direction."""
    half, info = sector(kind, port_arc)
    half = np.array(half)
    m = math.radians(60)                                  # mirror the 0-30 degree half about 30 degrees
    refl = np.array([[math.cos(m), math.sin(m)], [math.sin(m), -math.cos(m)]])
    part = np.vstack([half, (half[:-1] @ refl.T)[::-1]])  # 0 .. 60 degrees, both ends included
    loops = []
    for k in range(6):
        a = math.radians(60 * k)
        rot = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        loops.append((part[:-1]) @ rot.T)
    loop = np.vstack(loops)
    th = np.unwrap(np.arctan2(loop[:, 1], loop[:, 0]))
    if not np.all(np.diff(th) > 0):
        raise RuntimeError(f"{kind}: the outline turns back on itself seen from the centre")
    return loop, info


def polar(loop: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    th = np.unwrap(np.arctan2(loop[:, 1], loop[:, 0]))
    return th, np.hypot(loop[:, 0], loop[:, 1])


def radius_at(loop: np.ndarray, thetas: np.ndarray) -> np.ndarray:
    """Distance from the centre to a star-shaped loop in each direction (straight between its points)."""
    th, r = polar(loop)
    th = np.mod(th, 2 * math.pi)
    order = np.argsort(th)
    th, pts = th[order], loop[order]
    out = []
    for a in np.mod(thetas, 2 * math.pi):
        i = int(np.searchsorted(th, a)) % len(th)
        p, q = pts[i - 1], pts[i]
        d = np.array([math.cos(a), math.sin(a)])
        e = q - p                                          # p + s e on the ray t d:  t d - s e = p
        A = np.array([[d[0], -e[0]], [d[1], -e[1]]])
        t, _ = np.linalg.solve(A, p)
        out.append(t)
    return np.array(out)


def _fillet(a, b, c, f, k):
    """k + 1 points rounding the corner b of a-b-c with radius f (all at b if the corner is straight)."""
    u, w = b - a, c - b
    u, w = u / np.hypot(*u), w / np.hypot(*w)
    t = math.acos(max(-1.0, min(1.0, float(u @ w))))
    if t < 1e-6:
        return [b.copy() for _ in range(k + 1)]
    tl = f * math.tan(t / 2)
    s = b - u * tl
    side = 1.0 if (u[0] * w[1] - u[1] * w[0]) > 0 else -1.0
    cen = s + f * side * np.array([-u[1], u[0]])
    a0 = math.atan2(*(s - cen)[::-1])
    return [cen + f * np.array([math.cos(a0 + side * t * q), math.sin(a0 + side * t * q)]) for q in np.linspace(0, 1, k + 1)]


def ray_profile(R: float, D: float, T: float, lift: float, r_fp: float, chamfer: float, fillet: float,
                r_in: float, k: int = 6) -> list[np.ndarray]:
    """The closed drawing in one direction's cut, as printed: (r, z) from the inner wall along the deck, the chamfer,
    the rim, the band and the footprint; the four outer corners rounded."""
    pts = [np.array(p, float) for p in ((r_in, 0.0), (D, 0.0), (R, chamfer), (R, T - lift), (r_fp, T), (r_in, T))]
    out = [pts[0]]
    for i in range(1, 5):
        out += _fillet(pts[i - 1], pts[i], pts[i + 1], fillet, k)
    out.append(pts[5])
    return out


def base_solid(loop: np.ndarray, T: float, lift: float, r_fp: float, chamfer: float = 0.6, fillet: float = 0.2,
               r_in: float = 3.0) -> m3d.Manifold:
    """The base swept round the centre along `loop` (before the hole, which removes the inner wall at r_in)."""
    th, R = polar(loop)
    deck = sg.Polygon(loop).buffer(-chamfer, quad_segs=32)
    D = radius_at(np.asarray(deck.exterior.coords)[:-1], th)
    rings = [ray_profile(r, d, T, lift, r_fp, chamfer, fillet, r_in) for r, d in zip(R, D)]
    M, N = len(rings[0]), len(rings)
    verts = np.zeros((N, M, 3))
    for j, (a, ring) in enumerate(zip(th, rings)):
        for i, (r, z) in enumerate(ring):
            verts[j, i] = (r * math.cos(a), r * math.sin(a), z)
    tris = []
    for j in range(N):
        jn = (j + 1) % N
        for i in range(M):
            i2 = (i + 1) % M
            a, b, c, d = j * M + i, jn * M + i, jn * M + i2, j * M + i2
            tris += [(a, c, b), (a, d, c)]
    tris = np.array(tris, np.int64)
    v = verts.reshape(-1, 3)
    vol = np.einsum("ij,ij->i", v[tris[:, 0]], np.cross(v[tris[:, 1]], v[tris[:, 2]])).sum() / 6
    if vol < 0:
        tris = tris[:, ::-1]
    solid = m3d.Manifold(m3d.Mesh(vert_properties=v.astype(np.float32), tri_verts=tris.astype(np.uint32)))
    if solid.status() != m3d.Error.NoError:
        raise RuntimeError(f"base mesh is not a closed solid ({solid.status()})")
    return solid
