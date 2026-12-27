"""Round 10 (holiday profit kits) - shared fine-line engraving art, drawn as our own geometry.

Everything here returns shapely geometry in millimetres, meant for the ENGRAVE layer of one part.
Lines are thin (0.4-0.7 mm) on purpose: COSTING.md bills engraving per cluster at
min(bounding box, 6 x inked area), so open line drawings cost a fraction of filled art.

Not a kit module (no @product); imported by kit_valentine_puzzle_heart.py ... kit_fourth_july_sign.py.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

import geom as G

LW = 0.5          # default line weight


# ------------------------------------------------------------------ primitives
def ln(pts, w=LW):
    """Round-capped stroke along a polyline."""
    return LineString(pts).buffer(w / 2, cap_style="round", join_style="round", quad_segs=4)


def outline(poly, w=LW):
    """Stroke centred on a polygon's boundary."""
    return poly.boundary.buffer(w / 2, quad_segs=4)


def chaikin(pts, n=3, closed=False):
    pts = list(pts)
    for _ in range(n):
        new = [] if closed else [pts[0]]
        seq = pts + [pts[0]] if closed else pts
        for a, b in zip(seq, seq[1:]):
            new += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        if not closed:
            new.append(pts[-1])
        pts = new
    return pts


def bez(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


def curve(pts, w=LW, n=3):
    return ln(chaikin(pts, n), w)


def place(g, x, y, ang=0.0, s=1.0):
    if s != 1.0:
        g = affinity.scale(g, s, s, origin=(0, 0))
    if ang:
        g = affinity.rotate(g, ang, origin=(0, 0))
    return affinity.translate(g, x, y)


def mirror_x(g, cx):
    return affinity.scale(g, -1, 1, origin=(cx, 0))


def lens(length, width_ratio=0.36):
    """Pointed leaf (vesica) polygon from (0,0) to (length,0)."""
    r = length * (1 + width_ratio ** 2) / (4 * width_ratio)
    off = r - length * width_ratio / 2
    return Point(length / 2, off).buffer(r, quad_segs=24).intersection(
        Point(length / 2, -off).buffer(r, quad_segs=24))


def leaf(x, y, ang, length, width_ratio=0.36, w=LW, vein=True):
    """Leaf outline (+ midrib) with its base at (x, y), pointing along `ang` degrees."""
    parts = [outline(lens(length, width_ratio), w)]
    if vein:
        parts.append(ln([(0, 0), (length * 0.88, 0)], w * 0.8))
    return place(unary_union(parts), x, y, ang)


def polyline_points(line, n):
    L = line.length
    return [line.interpolate(L * i / (n - 1)) for i in range(n)]


def tangent_deg(line, d):
    a = line.interpolate(max(d - 0.5, 0))
    b = line.interpolate(min(d + 0.5, line.length))
    return math.degrees(math.atan2(b.y - a.y, b.x - a.x))


# ------------------------------------------------------------------ botanical
def branch(pts, n_leaves, leaf_len, w=LW, start=0.12, alt=True, olives=0, olive_r=None, side_bias=1):
    """A stem (smoothed polyline) with alternating leaves; optional olives tucked between them."""
    stem = LineString(chaikin(pts, 3))
    out = [stem.buffer(w * 0.7, cap_style="round", quad_segs=4)]
    L = stem.length
    for i in range(n_leaves):
        d = L * (start + (1 - start) * (i + 0.5) / n_leaves)
        p = stem.interpolate(d)
        ang = tangent_deg(stem, d)
        side = (1 if i % 2 == 0 else -1) * side_bias if alt else side_bias
        ll = leaf_len * (0.75 + 0.25 * (1 - i / max(n_leaves, 1)))
        out.append(leaf(p.x, p.y, ang + side * 38, ll, 0.30, w))
    # leaf at the tip
    tip = stem.interpolate(L)
    out.append(leaf(tip.x, tip.y, tangent_deg(stem, L), leaf_len * 0.8, 0.30, w))
    orr = olive_r or leaf_len * 0.16
    for k in range(olives):
        d = L * (0.25 + 0.6 * (k + 0.5) / olives)
        p = stem.interpolate(d)
        ang = tangent_deg(stem, d)
        side = -1 if k % 2 == 0 else 1
        a = math.radians(ang + side * 90 * side_bias)
        cx, cy = p.x + math.cos(a) * orr * 1.9, p.y + math.sin(a) * orr * 1.9
        out.append(ln([(p.x, p.y), (cx - math.cos(a) * orr, cy - math.sin(a) * orr)], w * 0.8))
        out.append(outline(G.ellipse(cx, cy, orr * 1.25, orr, angle=ang), w))
        out.append(ln([(cx - orr * 0.35, cy + orr * 0.35), (cx - orr * 0.05, cy + orr * 0.5)], w * 0.8))
    return unary_union(out)


def daisy(cx, cy, r, n=12, w=LW, rot=0.0):
    out = [outline(Point(cx, cy).buffer(r * 0.24, quad_segs=16), w)]
    for i in range(n):
        a = rot + 360 * i / n
        pet = G.ellipse(r * 0.62, 0, r * 0.36, r * 0.10)
        out.append(place(outline(pet, w), cx, cy, a))
    for i in range(6):                                  # seed dots in the centre
        a = math.radians(60 * i + 15)
        out.append(Point(cx + r * 0.12 * math.cos(a), cy + r * 0.12 * math.sin(a)).buffer(w * 0.7))
    return unary_union(out)


def cosmos(cx, cy, r, n=5, w=LW, rot=90.0):
    """Five rounded petals with a notch line each (simple open flower)."""
    out = [outline(Point(cx, cy).buffer(r * 0.2, quad_segs=16), w)]
    for i in range(n):
        a = rot + 360 * i / n
        pet = Point(r * 0.58, 0).buffer(r * 0.38, quad_segs=16)
        pet = affinity.scale(pet, 1.0, 0.85, origin=(r * 0.58, 0))
        out.append(place(outline(pet, w), cx, cy, a))
        out.append(place(ln([(r * 0.3, 0), (r * 0.62, 0)], w * 0.8), cx, cy, a))
    return unary_union(out)


def tulip(cx, cy, r, w=LW):
    """Tulip cup: centre petal and two side petals, base at (cx, cy - r)."""
    b = cy - r
    mid = Polygon(chaikin([(cx, b), (cx + r * 0.55, b + r * 0.6), (cx + r * 0.45, b + r * 1.6), (cx, b + r * 1.25),
                           (cx - r * 0.45, b + r * 1.6), (cx - r * 0.55, b + r * 0.6)], 3, closed=True))
    left = Polygon(chaikin([(cx, b), (cx - r * 0.75, b + r * 0.5), (cx - r * 0.8, b + r * 1.5), (cx - r * 0.25, b + r * 1.1)],
                           3, closed=True))
    out = [outline(mid, w), outline(left, w), outline(mirror_x(left, cx), w)]
    return unary_union(out)


def rose(cx, cy, r, w=LW):
    """Top-view rose: an inner spiral plus scalloped outer petal arcs."""
    pts = []
    for i in range(70):
        t = i / 69
        a = 4.2 * math.pi * t
        rr = r * (0.08 + 0.42 * t)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    out = [ln(pts, w)]
    for i in range(7):
        a0 = 360 * i / 7
        arc = [(cx + r * 0.95 * math.cos(math.radians(a0 + d)) * (1 - 0.05 * math.sin(math.radians(d * 3.5))),
                cy + r * 0.95 * math.sin(math.radians(a0 + d)) * (1 - 0.05 * math.sin(math.radians(d * 3.5))))
               for d in range(0, 62, 4)]
        out.append(ln(arc, w))
        inner = [(cx + r * 0.72 * math.cos(math.radians(a0 + 25 + d)), cy + r * 0.72 * math.sin(math.radians(a0 + 25 + d)))
                 for d in range(0, 44, 4)]
        out.append(ln(inner, w * 0.8))
    return unary_union(out)


def hydrangea(cx, cy, r, w=LW):
    """Dome of small four-petal florets."""
    out = []
    pts = [(0, 0)]
    for ring_r, n in ((0.45, 5), (0.82, 9)):
        for i in range(n):
            a = 2 * math.pi * i / n + ring_r * 2.0
            pts.append((ring_r * math.cos(a), ring_r * math.sin(a) * 0.85))
    fr = r * 0.19
    for (px, py) in pts:
        x, y = cx + px * r, cy + py * r
        for k in range(4):
            pet = Point(fr * 0.5, 0).buffer(fr * 0.42, quad_segs=10)
            out.append(place(outline(pet, w * 0.9), x, y, 45 + 90 * k))
        out.append(Point(x, y).buffer(w * 0.8))
    return unary_union(out)


FLOWERS = {"daisy": daisy, "cosmos": cosmos, "tulip": tulip, "rose": rose, "hydrangea": hydrangea}


def flower_stem(kind, cx, base_y, height, head_r, w=LW, lean=0.0):
    """A whole flower: head of `kind`, curved stem down to base_y, two leaves."""
    hx, hy = cx + lean, base_y + height - head_r
    f = FLOWERS[kind](hx, hy, head_r, w=w)
    stem_top = hy - (head_r * 0.25 if kind in ("daisy", "cosmos", "rose", "hydrangea") else head_r)
    if kind in ("hydrangea",):
        stem_top = hy - head_r * 0.62
    if kind in ("rose",):
        stem_top = hy - head_r * 0.95
    stem = [(cx, base_y), (cx + lean * 0.2, base_y + (stem_top - base_y) * 0.45), (hx, stem_top)]
    out = [f.difference(Point(hx, hy).buffer(0.01)), curve(stem, w * 1.2, 3)]
    s = LineString(chaikin(stem, 3))
    for frac, side, L in ((0.28, -1, height * 0.24), (0.5, 1, height * 0.22)):
        p = s.interpolate(s.length * frac)
        ang = tangent_deg(s, s.length * frac)
        out.append(leaf(p.x, p.y, ang + side * 50, L, 0.34, w))
    return unary_union(out)


def wheat(base, tip, grains=9, w=LW, bend=0.12, blade=0):
    """Wheat stalk from base to tip: curved stem with paired grain outlines and awns."""
    (x0, y0), (x1, y1) = base, tip
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    ctrl = (mx + nx * L * bend, my + ny * L * bend)
    pts = bez(base, ctrl, tip, 30)
    stem = LineString(pts)
    out = [stem.buffer(w * 0.7, cap_style="round", quad_segs=4)]
    gl = L * 0.075
    for i in range(grains):
        d = stem.length * (0.55 + 0.42 * i / max(grains - 1, 1))
        p = stem.interpolate(d)
        ang = tangent_deg(stem, d)
        for side in (-1, 1):
            g = outline(G.ellipse(gl * 0.5, 0, gl * 0.5, gl * 0.2), w * 0.9)
            out.append(place(g, p.x, p.y, ang + side * 28))
            a = math.radians(ang + side * 22)
            ex, ey = p.x + math.cos(a) * gl, p.y + math.sin(a) * gl
            out.append(ln([(ex, ey), (ex + math.cos(a) * gl * 0.9, ey + math.sin(a) * gl * 0.9)], w * 0.6))
    if blade:                                       # one slim leaf blade low on the stalk
        d = stem.length * 0.3
        p = stem.interpolate(d)
        out.append(leaf(p.x, p.y, tangent_deg(stem, d) + blade * 28, L * 0.26, 0.16, w, vein=False))
    a = math.radians(tangent_deg(stem, stem.length))
    out.append(outline(place(G.ellipse(gl * 0.5, 0, gl * 0.5, gl * 0.2), x1, y1, math.degrees(a)), w * 0.9))
    out.append(ln([(x1 + math.cos(a) * gl, y1 + math.sin(a) * gl),
                   (x1 + math.cos(a) * gl * 2.0, y1 + math.sin(a) * gl * 2.0)], w * 0.6))
    return unary_union(out)


def marigold(cx, cy, r, w=LW):
    """Top-view marigold: three rings of ruffled scallops and a dotted centre."""
    out = []
    for k, (rr, n) in enumerate(((1.0, 16), (0.72, 12), (0.45, 9))):
        pts = []
        for i in range(n * 8 + 1):
            a = 2 * math.pi * i / (n * 8) + k * 0.2
            bump = 0.13 * abs(math.sin(n * a / 2))
            pts.append((cx + r * rr * (0.87 + bump) * math.cos(a), cy + r * rr * (0.87 + bump) * math.sin(a)))
        out.append(ln(pts, w))
    for i in range(5):
        a = 2 * math.pi * i / 5
        out.append(Point(cx + r * 0.16 * math.cos(a), cy + r * 0.16 * math.sin(a)).buffer(w * 0.9))
    return unary_union(out)


# ------------------------------------------------------------------ ornaments
def scallop_arc(cx, cy, r, a0, a1, bumps, depth, w=LW):
    pts = []
    n = bumps * 10
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        rr = r + depth * abs(math.sin(bumps * math.pi * i / n))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return ln(pts, w)


def rangoli(cx, cy, size, w=LW):
    """8-fold rangoli medallion that fits a size x size square."""
    R = size / 2
    out = [outline(Point(cx, cy).buffer(R * 0.1, quad_segs=16), w)]
    for i in range(8):
        a = 22.5 + 45 * i
        out.append(place(outline(lens(R * 0.42, 0.42), w), cx, cy, a))                      # inner petals
        pet = place(outline(lens(R * 0.30, 0.55), w), 0, 0)
        out.append(place(affinity.translate(pet, R * 0.36, 0), cx, cy, a + 22.5))           # second ring
        drop = Polygon(chaikin([(0, 0), (R * 0.16, R * 0.11), (R * 0.36, 0), (R * 0.16, -R * 0.11)], 3, closed=True))
        out.append(place(outline(affinity.translate(drop, R * 0.58, 0), w), cx, cy, a))     # outer drops
        out.append(place(Point(R * 0.47, 0).buffer(w * 1.1), cx, cy, a + 22.5))              # dots
        out.append(place(Point(R * 0.99, 0).buffer(w * 1.1), cx, cy, a))
        # little curl between drops
        curl = [(R * 0.70 * math.cos(math.radians(t)), R * 0.70 * math.sin(math.radians(t))) for t in range(12, 34, 3)]
        out.append(place(ln(curl, w), cx, cy, a))
    out.append(scallop_arc(cx, cy, R * 0.86, 0, 360, 16, R * 0.06, w))
    return unary_union(out).intersection(G.rect(size, size, cx - R, cy - R))


def corner_sprig(x, y, ang, s, w=LW):
    """Small three-leaf sprig used in corners (base at x, y)."""
    g = unary_union([ln([(0, 0), (s, 0)], w), leaf(s * 0.35, 0, 40, s * 0.45, 0.4, w),
                     leaf(s * 0.6, 0, -40, s * 0.4, 0.4, w), Point(s * 1.08, 0).buffer(w * 1.4)])
    return place(g, x, y, ang)


def cloud(cx, cy, s, w=LW):
    """Chinese auspicious cloud: three spiral curls on a base line."""
    out = []
    for (dx, dy, r, turn) in ((-0.55, 0.0, 0.32, 1), (0.0, 0.28, 0.42, -1), (0.55, 0.0, 0.3, 1)):
        pts = []
        for i in range(40):
            t = i / 39
            a = turn * 2.6 * math.pi * t
            rr = r * (1 - 0.75 * t)
            pts.append((cx + (dx + rr * math.cos(a + math.pi / 2)) * s, cy + (dy + rr * math.sin(a + math.pi / 2) - r) * s))
        out.append(ln(pts, w))
    out.append(ln([(cx - 1.0 * s, cy - 0.45 * s), (cx + 1.0 * s, cy - 0.45 * s)], w))
    return unary_union(out)


def waves(x0, x1, y, amp, n, rows=3, gap=None, w=LW):
    gap = gap or amp * 1.6
    out = []
    for r in range(rows):
        pts = []
        for i in range(201):
            x = x0 + (x1 - x0) * i / 200
            pts.append((x, y - r * gap + amp * math.sin(2 * math.pi * n * i / 200 + r * 1.3)))
        out.append(ln(pts, w))
    return unary_union(out)
