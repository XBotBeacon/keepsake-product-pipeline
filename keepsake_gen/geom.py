"""2D geometry helpers for the keepsake production generator.

Everything is in millimetres. Shapes are shapely geometries in a part's own
flat (X, Y) plane; a part is later extruded by its material thickness along
+Z, both for the 3D model (Blender) and as the outline of a laser part (DXF/SVG).
"""
import math
import os
from functools import lru_cache

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from shapely import affinity
from shapely.geometry import (LineString, MultiPolygon, Point, Polygon, box)
from shapely.ops import polygonize, unary_union

FONT_DIR = r"C:\Windows\Fonts"
FONTS = {
    "serif": "georgia.ttf",
    "serif_bold": "georgiab.ttf",
    "serif_italic": "georgiai.ttf",
    "symbol": "seguisym.ttf",
    "serif_book": "pala.ttf",
    "serif_book_bold": "palab.ttf",
    "script": "segoesc.ttf",
    "script_bold": "segoescb.ttf",
    "sans": "bahnschrift.ttf",
    "sans_bold": "arialbd.ttf",
    "humanist": "Candara.ttf",
}
# Open-licence fonts bundled in ./fonts (Google Fonts, OFL/Apache: fine for
# products we sell). Prefer these over the Windows fonts above, which are
# licensed for use on this PC only (2026-10-30 polish pass).
LOCAL_FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
FONTS.update({
    "display": os.path.join(LOCAL_FONT_DIR, "Fraunces-SemiBold.ttf"),
    "display_regular": os.path.join(LOCAL_FONT_DIR, "Fraunces-Regular.ttf"),
    "clean": os.path.join(LOCAL_FONT_DIR, "Outfit-Regular.ttf"),
    "clean_bold": os.path.join(LOCAL_FONT_DIR, "Outfit-SemiBold.ttf"),
    "engrave_sans": os.path.join(LOCAL_FONT_DIR, "JosefinSans-SemiBold.ttf"),
    "script_fine": os.path.join(LOCAL_FONT_DIR, "Sacramento-Regular.ttf"),
    "script_neon": os.path.join(LOCAL_FONT_DIR, "Yellowtail-Regular.ttf"),
})

CURVE_STEP_MM = 0.25  # max chord length when flattening glyph curves


# ---------------------------------------------------------------- primitives
def rect(w, h, x=0.0, y=0.0):
    return box(x, y, x + w, y + h)


def rrect(w, h, r, x=0.0, y=0.0, res=12):
    """Rounded rectangle with lower-left corner at (x, y)."""
    if r <= 0:
        return rect(w, h, x, y)
    r = min(r, w / 2 - 0.01, h / 2 - 0.01)
    core = box(x + r, y + r, x + w - r, y + h - r)
    return core.buffer(r, quad_segs=res)


def circle(cx, cy, r, res=48):
    return Point(cx, cy).buffer(r, quad_segs=res)


def ellipse(cx, cy, rx, ry, res=48, angle=0.0):
    e = affinity.scale(Point(0, 0).buffer(1.0, quad_segs=res), rx, ry)
    if angle:
        e = affinity.rotate(e, angle, origin=(0, 0))
    return affinity.translate(e, cx, cy)


def arch_top(w, h, x=0.0, y=0.0, rise=None, res=64):
    """Rectangle whose top edge is a circular arch of the given rise."""
    rise = rise if rise is not None else w * 0.18
    base_h = h - rise
    # circle through (0, base_h), (w, base_h), (w/2, h)
    half = w / 2
    R = (half ** 2 + rise ** 2) / (2 * rise)
    cy = h - R
    pts = [(0, 0), (w, 0), (w, base_h)]
    a0 = math.atan2(base_h - cy, w - half)
    a1 = math.atan2(base_h - cy, -half)
    for i in range(1, res):
        a = a0 + (a1 - a0) * i / res
        pts.append((half + R * math.cos(a), cy + R * math.sin(a)))
    pts.append((0, base_h))
    return affinity.translate(Polygon(pts), x, y)


def ring(outer, inner):
    return outer.difference(inner)


def line_rect(x0, y0, x1, y1, width):
    """A thin closed rectangle along a segment (used for engraved rules/ticks)."""
    return LineString([(x0, y0), (x1, y1)]).buffer(width / 2, cap_style="flat")


def border_line(w, h, inset, width, x=0.0, y=0.0, r=0.0):
    """Engraved inset border (closed ring) inside a w x h panel."""
    o = rrect(w - 2 * inset, h - 2 * inset, r, x + inset, y + inset)
    i = rrect(w - 2 * inset - 2 * width, h - 2 * inset - 2 * width, max(r - width, 0),
              x + inset + width, y + inset + width)
    return o.difference(i)


def heart(cx, cy, size, res=200):
    """Classic parametric heart, `size` = overall width in mm."""
    pts = []
    for i in range(res):
        t = 2 * math.pi * i / res
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x, y))
    p = Polygon(pts)
    minx, miny, maxx, maxy = p.bounds
    s = size / (maxx - minx)
    p = affinity.scale(p, s, s, origin=(0, 0))
    minx, miny, maxx, maxy = p.bounds
    return affinity.translate(p, cx - (minx + maxx) / 2, cy - (miny + maxy) / 2)


def star(cx, cy, r_out, r_in=None, n=5, rot=90):
    r_in = r_in or r_out * 0.45
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + 180 * i / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return Polygon(pts)


def paw(cx, cy, size):
    """Paw print, `size` ~ overall width."""
    s = size / 100.0
    parts = [ellipse(50, 38, 24, 19), ellipse(24, 64, 9, 11, angle=20),
             ellipse(41, 80, 9, 12, angle=5), ellipse(59, 80, 9, 12, angle=-5),
             ellipse(76, 64, 9, 11, angle=-20)]
    g = unary_union(parts)
    g = affinity.scale(g, s, s, origin=(0, 0))
    minx, miny, maxx, maxy = g.bounds
    return affinity.translate(g, cx - (minx + maxx) / 2, cy - (miny + maxy) / 2)


def laurel(cx, cy, w, h, leaves=7):
    """Two mirrored laurel branches (engrave art)."""
    out = []
    for side in (-1, 1):
        stem_pts = []
        for i in range(leaves + 1):
            t = i / leaves
            a = math.radians(200 - 140 * t) if side < 0 else math.radians(-20 + 140 * t)
            stem_pts.append((cx + side * 0.0 + (w / 2) * math.cos(a) * (1 if side > 0 else 1),
                             cy + (h / 2) * math.sin(a)))
        stem = LineString(stem_pts).buffer(w * 0.012)
        out.append(stem)
        for i in range(1, leaves + 1):
            t = i / (leaves + 0.5)
            p = LineString(stem_pts).interpolate(t, normalized=True)
            q = LineString(stem_pts).interpolate(min(t + 0.02, 1), normalized=True)
            ang = math.degrees(math.atan2(q.y - p.y, q.x - p.x))
            for k in (1, -1):
                leaf = ellipse(0, 0, w * 0.055, w * 0.022)
                leaf = affinity.translate(leaf, w * 0.05, 0)
                leaf = affinity.rotate(leaf, ang + k * 50, origin=(0, 0))
                out.append(affinity.translate(leaf, p.x, p.y))
    return unary_union(out)


def flourish(cx, cy, w, weight=0.8):
    """Simple engraved divider: rule - diamond - rule."""
    d = w * 0.035
    left = line_rect(cx - w / 2, cy, cx - d * 1.8, cy, weight)
    right = line_rect(cx + d * 1.8, cy, cx + w / 2, cy, weight)
    dia = Polygon([(cx - d, cy), (cx, cy + d), (cx + d, cy), (cx, cy - d)])
    return unary_union([left, right, dia])


# ---------------------------------------------------------------- text
class _FlattenPen(BasePen):
    def __init__(self, glyphset, scale):
        super().__init__(glyphset)
        self.scale = scale
        self.contours = []
        self._cur = []

    def _moveTo(self, p):
        self._cur = [p]

    def _lineTo(self, p):
        self._cur.append(p)

    def _steps(self, pts):
        length = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)) * self.scale
        return max(2, min(64, int(length / CURVE_STEP_MM)))

    def _qCurveToOne(self, p1, p2):
        p0 = self._cur[-1]
        n = self._steps([p0, p1, p2])
        for i in range(1, n + 1):
            t = i / n
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            self._cur.append((x, y))

    def _curveToOne(self, p1, p2, p3):
        p0 = self._cur[-1]
        n = self._steps([p0, p1, p2, p3])
        for i in range(1, n + 1):
            t = i / n
            mt = 1 - t
            x = mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t ** 3 * p3[0]
            y = mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t ** 3 * p3[1]
            self._cur.append((x, y))

    def _closePath(self):
        if len(self._cur) >= 3:
            self.contours.append(self._cur)
        self._cur = []

    _endPath = _closePath


@lru_cache(maxsize=None)
def _font(key):
    return TTFont(os.path.join(FONT_DIR, FONTS[key]))


@lru_cache(maxsize=None)
def _glyph_geom(key, ch):
    """Glyph outline in font units (even-odd filled), plus advance width."""
    f = _font(key)
    cmap = f.getBestCmap()
    gname = cmap.get(ord(ch))
    if gname is None:
        gname = cmap.get(ord("?"))
    gs = f.getGlyphSet()
    adv = f["hmtx"][gname][0]
    pen = _FlattenPen(gs, 0.05)
    gs[gname].draw(pen)
    if os.path.isabs(FONTS[key]):
        return _nonzero_fill(pen.contours), adv
    geom = Polygon()
    for c in pen.contours:
        p = Polygon(c).buffer(0)
        if p.is_empty:
            continue
        geom = geom.symmetric_difference(p)
    return geom, adv


def _nonzero_fill(contours):
    """Nonzero-winding fill. Static instances cut from variable fonts keep
    overlapping contours, which even-odd fill turns into slivers; the bundled
    fonts use this, the Windows fonts keep even-odd so old kits don't change."""
    rings = [c for c in contours if len(c) >= 3]
    if not rings:
        return Polygon()
    signs = []
    polys = []
    for c in rings:
        a = sum(c[i][0] * c[(i + 1) % len(c)][1] - c[(i + 1) % len(c)][0] * c[i][1]
                for i in range(len(c)))
        signs.append(1 if a > 0 else -1)
        polys.append(Polygon(c).buffer(0))
    lines = unary_union([LineString(list(c) + [c[0]]) for c in rings])
    keep = []
    for face in polygonize(lines):
        pt = face.representative_point()
        w = sum(s for s, p in zip(signs, polys) if p.contains(pt))
        if w != 0:
            keep.append(face)
    return unary_union(keep).buffer(0) if keep else Polygon()


@lru_cache(maxsize=None)
def _cap_height(key):
    g, _ = _glyph_geom(key, "H")
    return g.bounds[3]


def text(s, font="serif", cap=10.0, x=0.0, y=0.0, align="center", tracking=0.0, max_w=None):
    """Outlined text as shapely geometry. `cap` = capital-letter height in mm.
    (x, y) is the baseline anchor; align = left|center|right.
    If max_w is given the text is shrunk to fit."""
    f = _font(font)
    upm = f["head"].unitsPerEm
    sc = cap / _cap_height(font)
    pieces = []
    pen_x = 0.0
    for ch in s:
        g, adv = _glyph_geom(font, ch)
        if not g.is_empty:
            pieces.append(affinity.translate(g, pen_x, 0))
        pen_x += adv + tracking / sc
    geom = unary_union(pieces) if pieces else Polygon()
    geom = affinity.scale(geom, sc, sc, origin=(0, 0))
    width = pen_x * sc
    if max_w and width > max_w:
        k = max_w / width
        geom = affinity.scale(geom, k, k, origin=(0, 0))
        width *= k
    dx = {"left": 0, "center": -width / 2, "right": -width}[align]
    geom = affinity.translate(geom, x + dx, y)
    return geom.buffer(0)


def text_width(s, font="serif", cap=10.0):
    g = text(s, font, cap, 0, 0, align="left")
    return 0 if g.is_empty else g.bounds[2] - g.bounds[0]


def text_lines(lines, cx, top_y, gap_scale=0.55):
    """Stack lines downward from top_y. Each line: dict(t, font, cap, gap?, max_w?).
    Returns (geometry, bottom_y)."""
    y = top_y
    out = []
    for ln in lines:
        cap = ln.get("cap", 8)
        y -= cap
        g = text(ln["t"], ln.get("font", "serif"), cap, cx, y, "center",
                 ln.get("tracking", 0.0), ln.get("max_w"))
        out.append(g)
        y -= ln.get("gap", cap * gap_scale + cap * 0.45)
    return unary_union(out), y


def fit_block_center(geom, cx, cy):
    minx, miny, maxx, maxy = geom.bounds
    return affinity.translate(geom, cx - (minx + maxx) / 2, cy - (miny + maxy) / 2)


def drop_small_holes(geom, min_area=2.0):
    """Fill holes too small to cut cleanly (they would just char)."""
    out = []
    for p in polys(geom):
        out.append(Polygon(p.exterior, [r for r in p.interiors if Polygon(r).area >= min_area]))
    return unary_union(out)


def connected_cutout(geom, bridge_h=4.0, fuse=0.6):
    """Make a cut-out word (script names, toppers) a single connected piece:
    fuse touching strokes, then add a baseline bar under any islands."""
    g = drop_small_holes(geom.buffer(fuse, quad_segs=4).buffer(-fuse * 0.5, quad_segs=4))
    if isinstance(g, Polygon):
        return g
    minx, miny, maxx, maxy = g.bounds
    polys = sorted(g.geoms, key=lambda p: p.bounds[0])
    # bar along the lowest common band of all letters
    bar = box(polys[0].centroid.x, miny + 0.5, polys[-1].centroid.x, miny + 0.5 + bridge_h)
    g = unary_union([g, bar])
    if isinstance(g, MultiPolygon):
        g = unary_union([g, box(minx + 1, miny, maxx - 1, miny + bridge_h)])
    return g


# ---------------------------------------------------------------- joinery
def finger_panel(A, B, t, edges, corners, finger=None):
    """Panel A x B (u along A, v along B) for a finger-jointed box.

    edges: dict u0/u1/v0/v1 -> None (free edge) or (own_even: bool) meaning this
           panel owns the even-indexed finger segments along that edge.
    corners: dict (u0|u1, v0|v1) -> bool, whether this panel owns the t x t corner.
    """
    shape = box(0, 0, A, B)
    cut = []

    def segs(length):
        fw = finger or max(3 * t, 12.0)
        n = max(3, int(length // fw))
        if n % 2 == 0:
            n -= 1
        return [(length * i / n, length * (i + 1) / n) for i in range(n)]

    for e, own_even in edges.items():
        if own_even is None:
            continue
        along = A if e in ("v0", "v1") else B
        for i, (s0, s1) in enumerate(segs(along - 2 * t)):
            mine = (i % 2 == 0) == own_even
            if mine:
                continue
            a, b = t + s0, t + s1
            if e == "v0":
                cut.append(box(a, 0, b, t))
            elif e == "v1":
                cut.append(box(a, B - t, b, B))
            elif e == "u0":
                cut.append(box(0, a, t, b))
            else:
                cut.append(box(A - t, a, A, b))
    for (cu, cv), own in corners.items():
        if own:
            continue
        x0 = 0 if cu == "u0" else A - t
        y0 = 0 if cv == "v0" else B - t
        cut.append(box(x0, y0, x0 + t, y0 + t))
    if cut:
        shape = shape.difference(unary_union(cut))
    # snap to a 1 micron grid so finger and corner notches meet exactly (no slivers)
    import shapely
    return shapely.set_precision(shape.buffer(0), 0.001)


def living_hinge(x0, y0, w, h, slot_len=20.0, gap=1.6, pitch=2.0):
    """Straight-line living-hinge slots (as thin closed slots) across region."""
    slots = []
    cols = int(w // pitch)
    for c in range(cols + 1):
        x = x0 + c * pitch
        off = 0 if c % 2 == 0 else slot_len / 2 + gap / 2
        y = y0 - off
        while y < y0 + h:
            a = max(y, y0 + 1.5 if c % 2 == 0 else y0)
            b = min(y + slot_len, y0 + h - (1.5 if c % 2 == 0 else 0))
            if c % 2 == 1:
                a = max(y, y0 + 2.5)
                b = min(y + slot_len, y0 + h - 2.5)
            if b - a > 2:
                slots.append(box(x - 0.15, a, x + 0.15, b))
            y += slot_len + gap
    return unary_union(slots)


def jigsaw_lines(w, h, cols, rows, seed=7, tab=0.22):
    """Interior cut lines for a classic jigsaw (open polylines, no duplicates)."""
    import random
    rnd = random.Random(seed)
    lines = []

    def edge(p0, p1, flip):
        (x0, y0), (x1, y1) = p0, p1
        L = math.dist(p0, p1)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        nx, ny = -uy * flip, ux * flip
        jitter = rnd.uniform(-0.05, 0.05)
        prof = [(0, 0), (0.35 + jitter, 0), (0.37 + jitter, tab * 0.35),
                (0.32 + jitter, tab * 0.8), (0.40 + jitter, tab * 1.05), (0.5 + jitter, tab * 1.1),
                (0.60 + jitter, tab * 1.05), (0.68 + jitter, tab * 0.8),
                (0.63 + jitter, tab * 0.35), (0.65 + jitter, 0), (1, 0)]
        # smooth with Chaikin
        for _ in range(3):
            new = [prof[0]]
            for a, b in zip(prof, prof[1:]):
                new += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                        (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
            new.append(prof[-1])
            prof = new
        return [(x0 + ux * s * L + nx * d * L, y0 + uy * s * L + ny * d * L) for s, d in prof]

    cw, ch = w / cols, h / rows
    for r in range(1, rows):
        pts = []
        for c in range(cols):
            seg = edge((c * cw, r * ch), ((c + 1) * cw, r * ch), rnd.choice((-1, 1)))
            pts += seg if not pts else seg[1:]
        lines.append(LineString(pts))
    for c in range(1, cols):
        pts = []
        for r in range(rows):
            seg = edge((c * cw, r * ch), (c * cw, (r + 1) * ch), rnd.choice((-1, 1)))
            pts += seg if not pts else seg[1:]
        lines.append(LineString(pts))
    return lines


def tree_art(cx, base_y, height, depth=6, seed=3, trunk_w=None):
    """Procedural branching tree as one connected polygon, plus leaf-node points
    (where names are engraved)."""
    import random
    rnd = random.Random(seed)
    trunk_w = trunk_w or height * 0.07
    segs = []
    tips = []

    def grow(x, y, ang, length, width, d):
        x2 = x + length * math.cos(math.radians(ang))
        y2 = y + length * math.sin(math.radians(ang))
        segs.append(Polygon([  # tapered limb
            (x - width / 2 * math.sin(math.radians(ang)), y + width / 2 * math.cos(math.radians(ang))),
            (x + width / 2 * math.sin(math.radians(ang)), y - width / 2 * math.cos(math.radians(ang))),
            (x2 + width * 0.34 * math.sin(math.radians(ang)), y2 - width * 0.34 * math.cos(math.radians(ang))),
            (x2 - width * 0.34 * math.sin(math.radians(ang)), y2 + width * 0.34 * math.cos(math.radians(ang)))]))
        segs.append(Point(x2, y2).buffer(width * 0.34, quad_segs=8))
        if d == 0:
            tips.append((x2, y2, ang))
            return
        spread = 30 + rnd.uniform(-5, 5)
        for k in (-1, 1):
            grow(x2, y2, ang + k * spread + rnd.uniform(-4, 4),
                 length * rnd.uniform(0.74, 0.82), width * 0.68, d - 1)
    grow(cx, base_y, 90, height * 0.24, trunk_w, depth)
    # root flare
    flare = Polygon([(cx - trunk_w * 1.4, base_y), (cx + trunk_w * 1.4, base_y),
                     (cx + trunk_w * 0.5, base_y + height * 0.07), (cx - trunk_w * 0.5, base_y + height * 0.07)])
    tree = unary_union(segs + [flare]).buffer(0.8, quad_segs=6).buffer(-0.8, quad_segs=6)
    return tree.intersection(box(cx - height, base_y, cx + height, base_y + 2 * height)), tips


def dog_silhouette(cx, base_y, height):
    """Placeholder sitting-dog profile (German-shepherd-like). Replaced per order
    by a trace of the customer's photo; kept as a smooth single polygon."""
    pts = [(0.30, 0.00), (0.62, 0.00), (0.66, 0.05), (0.60, 0.07), (0.62, 0.22), (0.70, 0.30),
           (0.74, 0.16), (0.80, 0.04), (0.92, 0.00), (0.96, 0.04), (0.90, 0.10), (0.86, 0.28),
           (0.80, 0.44), (0.70, 0.56), (0.62, 0.66), (0.60, 0.74), (0.64, 0.86), (0.66, 0.98),
           (0.62, 0.99), (0.57, 0.90), (0.53, 0.93), (0.50, 1.00), (0.46, 0.99), (0.45, 0.88),
           (0.36, 0.84), (0.24, 0.82), (0.22, 0.78), (0.30, 0.74), (0.38, 0.72), (0.42, 0.62),
           (0.40, 0.50), (0.38, 0.30), (0.36, 0.08), (0.30, 0.04)]
    poly = Polygon(pts)
    # smooth corners
    poly = poly.buffer(0.02, quad_segs=8).buffer(-0.02, quad_segs=8)
    poly = affinity.scale(poly, height, height, origin=(0, 0))
    minx, miny, maxx, maxy = poly.bounds
    return affinity.translate(poly, cx - (minx + maxx) / 2, base_y - miny)


def bone_tag(w, h):
    """Dog-bone tag outline, w x h overall, lower-left at origin."""
    r = h * 0.28
    body = box(r, h * 0.22, w - r, h * 0.78)
    lobes = [circle(r, h * 0.28, r), circle(r, h * 0.72, r),
             circle(w - r, h * 0.28, r), circle(w - r, h * 0.72, r)]
    return unary_union([body] + lobes).buffer(0.8).buffer(-0.8)


def scallop_edge(w, h, r=4.0, x=0.0, y=0.0):
    """Rectangle with scalloped (deckle-like) laser-cut edge."""
    base = rect(w - 2 * r, h - 2 * r, x + r, y + r)
    bumps = []
    n = max(2, int(round((w - 2 * r) / (2 * r))))
    for i in range(n + 1):
        px = x + r + (w - 2 * r) * i / n
        bumps += [circle(px, y + r, r, 16), circle(px, y + h - r, r, 16)]
    m = max(2, int(round((h - 2 * r) / (2 * r))))
    for i in range(m + 1):
        py = y + r + (h - 2 * r) * i / m
        bumps += [circle(x + r, py, r, 16), circle(x + w - r, py, r, 16)]
    return unary_union([base] + bumps).buffer(0)


def polys(geom):
    """Iterate polygons of any geometry."""
    if geom is None or geom.is_empty:
        return []
    if isinstance(geom, Polygon):
        return [geom]
    out = []
    for g in getattr(geom, "geoms", []):
        out += polys(g)
    return out
