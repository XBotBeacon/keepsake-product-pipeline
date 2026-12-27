"""Niche kit (2026-12, evergreen with a Christmas peak: kids' art display signs): "Look what I made" sign.

Concept: 09_Ideabook/image_queue/out/concept/look-what-i-made-sign/main.png: a long birch board (about
600 x 150 mm, rounded corners) with raised walnut letters "LOOK WHAT I MADE" in a chunky rounded sans, the
child's name "Ava" in a bold script under it, a walnut rainbow-on-clouds at each end, and three wooden
clothes-pegs on the lower edge holding the child's drawings on paper.

Distinct from kids-drawing-keepsake (one drawing UV printed on birch and cut out, on a foot) and from
grandparents-brag-board (walnut rail with slide-in printed photo tiles): this is a wall rail that DISPLAYS the
child's real paper drawings, swapped as often as they like.

Parts (laser: 4 files, 2 materials, 1 vendor: Ponoko, one order):
  board    birch 3, 600 x 150 mm, R16 corners. Carries small engraved locator dots that end up HIDDEN under
           every walnut piece and peg (they show the customer exactly where each piece goes).    (Ponoko)
  title    walnut 3.2, the 13 letters of "LOOK WHAT I MADE" as separate pieces (one file).         (Ponoko)
  name     walnut 3.2, the child's name as one connected script piece.                         (Ponoko)
  rainbow  walnut 3.2, x 2: three-band rainbow on two clouds (2 cut slits split the bands).     (Ponoko)
Bought extra: 3 natural-wood spring clothes-pegs (72 mm, the standard size the concept shows). The customer
glues each peg to the board over its two locator dots (glue sachet in the kit); nothing is assembled by us.
Hung with 2 pairs of removable picture-hanging strips (no holes in the board, no hardware on the face).

World: board centred on x = 0, back face at y = 0, front toward -Y, board bottom edge at z = Z0, mm.
The paper drawings and crayon marks are render-only components (the customer's own drawings).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import MultiPolygon, Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "look-what-i-made-sign"
TITLE = "LOOK WHAT I MADE"
NAME = "Ava"

MB, MW = "birch_3", "walnut_3"
tb, tw = T(MB), T(MW)
TITLE_FONT = "clean_bold"    # Outfit SemiBold (OFL), condensed 0.9 and emboldened: chunky rounded sans
NAME_FONT = "script_neon"    # Yellowtail (Apache 2.0), sheared upright and emboldened: bold casual script

# ------------------------------------------------------------------ dimensions (mm)
W, H, R = 600.0, 150.0, 16.0          # board (Ponoko birch sheet max 795 x 395: fits in one piece)
Z0 = 0.0                              # board bottom edge (world z); pegs/drawings hang below it

# title: separate letters
TITLE_CAP = 20.0                      # design cap; + 2 x TITLE_BOLD = visible cap height
TITLE_BOLD = 1.0
TITLE_SX = 0.90                       # horizontal condense (concept letters are narrower than Outfit)
TITLE_TRACK = 2.6                     # mm between letters (after emboldening there is still a >= 1 mm gap)
TITLE_W = 300.0                       # max title width (fits between the rainbows)
TITLE_TOP = 134.0                     # top of the cap band (16 mm under the board top)
TITLE_MAX = 18

# name: one connected script piece
NAME_CAP = 38.0                       # design cap (shrinks to fit NAME_W)
NAME_BOLD = 0.8
NAME_TRACK = -1.0
NAME_W = 150.0
NAME_BASE = 55.0                      # name baseline on the board
NAME_TOP_MAX = TITLE_TOP - TITLE_CAP - 2 * TITLE_BOLD - 5.0   # stays 5 mm under the title
NAME_MAX = 10
NAME_MIN_CAP = 20.0                   # kit's own floor (brief minimum is 6 mm)
DESLANT = 10.0

# rainbow (local: arch centre at (0, 0), base line y = 0)
RB_RO, RB_BAND, RB_SLIT = 34.0, 5.6, 2.45    # drawn size; the piece is then scaled by RB_S
RB_S = 0.85                           # -> 2.1 mm slits, 4.8 mm bands (cost: see BUILD_NOTES)
RB_X = 66.0                           # arch centre distance from the board's end
RB_BASE = 78.0                        # arch base line on the board

# pegs (bought): 72 x 10 mm natural-wood spring clothes-pegs, two 6.5 mm arms
PEG_L, PEG_W, PEG_ARM, PEG_GAP = 72.0, 10.0, 6.5, 1.0
PEG_TOP = 44.0                        # top of the peg on the board (local y); 28 mm hangs below the board
PEG_X = (95.0, 300.0, 505.0)          # 205 mm apart: A4 / letter-width drawings hang side by side

# locator dots (engraved, hidden under each piece)
DOT_R, DOT_MARGIN = 1.05, 1.2         # 2.1 mm dots, >= 1.2 mm inside the piece's outline

PRICE = 71
PEGS, GLUE, STRIPS, BOX = 0.20, 0.30, 0.80, 2.55
HW_COST = PEGS + GLUE + STRIPS
EXTRAS = (round(HW_COST + BOX, 2),
          "3 x 72 mm wooden spring clothes-pegs, glue sachet, 2 pairs picture-hanging strips, "
          "640 x 200 x 30 kraft mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0
# $ per unit at batch 10 that keeps >= 50% at PRICE: 0.5 P - card fee - EXTRAS (Step 0, BUILD_NOTES)
FAB_BUDGET = round(PRICE * (0.5 - costing.PAYMENT_FEE[0]) - costing.PAYMENT_FEE[1] - EXTRAS[0], 2)
MIN_WEB = 2.0


# ------------------------------------------------------------------ board
def board_shape():
    return G.rrect(W, H, R, 0.0, 0.0, res=16)


# ------------------------------------------------------------------ measuring
def min_stroke(geom, lo=0.4, hi=4.0):
    """Narrowest engraved stroke (mm): largest 2r such that an opening with radius r loses nothing but corner
    tips (< 0.6 mm^2 pieces). Same test as the other kits."""
    if geom is None or geom.is_empty:
        return 99.0

    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


def min_web(shape):
    """Narrowest cut material (mm), per island (letters are separate pieces)."""
    out = 99.0
    for p in G.polys(shape):
        lo, hi = 0.0, 8.0
        for _ in range(14):
            mid = (lo + hi) / 2
            g = p.buffer(-mid / 2)
            ok = not g.is_empty and len(G.polys(g)) <= 1
            lo, hi = (mid, hi) if ok else (lo, mid)
        out = min(out, lo)
    return out


# ------------------------------------------------------------------ walnut pieces
def _clean(g, hole_min=7.0):
    """Drop holes too small to cut cleanly and round off sub-1 mm tips."""
    g = G.drop_small_holes(g, hole_min)
    return g.buffer(-0.5, join_style=1).buffer(0.5, join_style=1).buffer(0)


def title_geom(title=TITLE, k=1.0):
    """Letters on the board (board coords): baseline-centred at x = W/2, cap top at TITLE_TOP."""
    title = " ".join((title or TITLE).upper().split())
    cap = TITLE_CAP * k
    g = G.text(title, TITLE_FONT, cap, 0.0, 0.0, align="left", tracking=TITLE_TRACK / TITLE_SX)
    g = affinity.scale(g, TITLE_SX, 1.0, origin=(0, 0))
    w = g.bounds[2] - g.bounds[0]
    if w > TITLE_W:
        s = TITLE_W / w
        g = affinity.scale(g, s, s, origin=(0, 0))
        cap *= s
    g = _clean(g.buffer(TITLE_BOLD, join_style=1))
    minx, _, maxx, _ = g.bounds
    g = affinity.translate(g, W / 2 - (minx + maxx) / 2, TITLE_TOP - TITLE_BOLD - cap)
    return g, cap + 2 * TITLE_BOLD


def name_geom(name=NAME, k=1.0):
    """The name as ONE connected script piece (board coords), centred at x = W/2 on NAME_BASE."""
    name = " ".join((name or "").split())
    if not name:
        raise ValueError("name is empty")
    cap = NAME_CAP * k
    g = None

    def word(s, track):
        return affinity.skew(G.text(s, NAME_FONT, cap, 0.0, 0.0, align="left", tracking=track),
                             xs=-DESLANT, origin=(0, 0))

    def join(a, b, bold):
        """Slide word b left until it just overlaps word a (script names stay one piece, no bar)."""
        b = affinity.translate(b, a.bounds[2] - b.bounds[0] + 2.0, 0.0)
        for _ in range(60):
            if not a.buffer(bold + 0.3).intersection(b.buffer(bold + 0.3)).is_empty:
                break
            b = affinity.translate(b, -0.5, 0.0)
        return unary_union([a, b])

    for bold_k in (1.0, 1.35, 1.7, 2.1):
        for track in (NAME_TRACK, NAME_TRACK - 1.0, NAME_TRACK - 2.0):
            ws = [word(s, track) for s in name.split(" ")]
            g0 = ws[0]
            for wg in ws[1:]:
                g0 = join(g0, wg, NAME_BOLD)
            w = g0.bounds[2] - g0.bounds[0]
            c = cap
            if w > NAME_W:
                s = NAME_W / w
                g0 = affinity.scale(g0, s, s, origin=(0, 0))
                c = cap * s
            bold = max(0.8, NAME_BOLD * bold_k * min(1.0, c / NAME_CAP) ** 0.5)
            g = _clean(g0.buffer(bold, join_style=1).buffer(1.2, join_style=1).buffer(-1.2, join_style=1), 4.0)
            if isinstance(g, Polygon):
                break
        if not isinstance(g, Polygon):
            g = G.connected_cutout(g, bridge_h=4.0)  # last resort (e.g. a detached accent): baseline bar
            g = max(G.polys(g), key=lambda p: p.area)
        if min_web(g) >= MIN_WEB + 0.05:
            break
    if c < NAME_MIN_CAP - 1e-6:
        raise ValueError(f"name '{name}' too long: letters would be {c:.1f} mm (< {NAME_MIN_CAP} mm)")
    minx, miny, maxx, maxy = g.bounds
    g = affinity.translate(g, W / 2 - (minx + maxx) / 2, NAME_BASE)
    lo = PEG_TOP + 5.0                       # keep clear of the centre peg (descenders: J, g, y ...)
    if g.bounds[1] < lo:
        g = affinity.translate(g, 0.0, lo - g.bounds[1])
    if g.bounds[3] > NAME_TOP_MAX:
        g = affinity.translate(g, 0.0, NAME_TOP_MAX - g.bounds[3])
    if g.bounds[1] < lo - 1e-6:              # too tall for the band: shrink, keeping the top edge
        s = (NAME_TOP_MAX - lo) / (g.bounds[3] - g.bounds[1])
        cx = (g.bounds[0] + g.bounds[2]) / 2
        g = affinity.scale(g, s, s, origin=(cx, g.bounds[3]))
        c *= s
        if c < NAME_MIN_CAP - 1e-6:
            raise ValueError(f"name '{name}' too tall for the name band: letters would be {c:.1f} mm")
    return g, c


def rainbow_shape():
    """Rainbow on two clouds, local coords: arch centre (0, 0), base line y = 0, clouds below/around it."""
    ro = RB_RO
    radii = [ro]
    for i in range(3):
        radii.append(radii[-1] - RB_BAND)
        if i < 2:
            radii.append(radii[-1] - RB_SLIT)
    ri = radii[-1]
    half = G.rect(4 * ro, 2 * ro, -2 * ro, 0.0)
    arch = Point(0, 0).buffer(ro, 128).difference(Point(0, 0).buffer(ri, 128)).intersection(half)
    leg = (ro + ri) / 2
    clouds = []
    for s in (-1, 1):
        cx = s * leg
        bumps = [(-10.0, -1.0, 5.2), (-3.5, 3.2, 6.4), (4.0, 2.6, 6.0), (10.0, -1.2, 5.0),
                 (-5.0, -3.5, 4.5), (3.0, -3.8, 4.5)]
        c = unary_union([Point(cx + s * dx, dy).buffer(r, 64) for dx, dy, r in bumps])
        c = c.buffer(1.0).buffer(-1.0)                   # soften the notches between bumps
        clouds.append(c.intersection(G.rect(60, 40, cx - 30, -6.5)))
    cloud = unary_union(clouds)
    body = unary_union([arch, cloud])
    slits = []
    for a, b in ((radii[1], radii[2]), (radii[3], radii[4])):
        ring = Point(0, 0).buffer(a, 128).difference(Point(0, 0).buffer(b, 128)).intersection(half)
        ring = ring.difference(cloud.buffer(2.6))
        ring = ring.buffer(-0.9).buffer(0.9)            # round the slit ends
        slits.append(max(G.polys(ring), key=lambda p: p.area) if not ring.is_empty else ring)
    sl = unary_union([q for s in slits for q in G.polys(s) if q.area > 5.0])
    piece = body.difference(sl).buffer(0)
    piece = affinity.scale(piece, RB_S, RB_S, origin=(0, 0))
    return _clean(piece, 7.0)


def rainbow_positions():
    """Board-coords translation of the rainbow's local origin, left and right."""
    return [(RB_X, RB_BASE), (W - RB_X, RB_BASE)]


def peg_footprint(x):
    """Board-coords area of the glued peg arm that lies on the board."""
    return G.rect(PEG_W, PEG_TOP, x - PEG_W / 2, 0.0)


# ------------------------------------------------------------------ locator dots
def locator_dots(piece):
    """Two engraved dots (r DOT_R) inside one piece's footprint, as far apart as possible, each at least
    DOT_MARGIN inside its outline (so the walnut piece / peg hides them completely)."""
    for margin in (DOT_MARGIN, 0.9):
        reg = piece.buffer(-(DOT_R + margin))
        if not reg.is_empty:
            break
    else:
        raise ValueError("a piece is too thin to hide a locator dot")
    pts = []
    for p in G.polys(reg):
        if p.area < 0.02:
            continue
        ring = p.exterior
        n = max(8, int(ring.length / 1.0))
        pts += [ring.interpolate(i / n, normalized=True) for i in range(n)]
    if not pts:
        pts = [reg.representative_point()]
    if len(pts) > 160:
        pts = pts[:: len(pts) // 160 + 1]
    best, pair = -1.0, (pts[0], pts[0])
    for i, a in enumerate(pts):
        for b in pts[i + 1:]:
            d = a.distance(b)
            if d > best:
                best, pair = d, (a, b)
    dots = [Point(q.x, q.y).buffer(DOT_R, 24) for q in pair]
    return unary_union(dots) if best > 3 * DOT_R else dots[0]


# ------------------------------------------------------------------ cost (costing.py rates, Ponoko route + floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        mat = sqin / 144 * costing.WASTE * sqft
        cut_in = (p.shape.boundary.length + sum(ln.length for ln in p.open_cuts)) / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        q = p.qty
        rows.append(dict(part=p.name, material=p.material, route="Ponoko", qty=q, mat=mat * q, cut_in=cut_in * q,
                         cut=cut_in * cut_rate * q, eng_sqin=eng_sqin * q, eng=eng_sqin * costing.ENGRAVE_PER_SQIN * q,
                         sqin=sqin * q, w=maxx - minx, h=maxy - miny))
    return rows


def fab_unit(parts):
    return sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))


def unit_cost(parts, n, price):
    """Unit cost for an order of n kits, everything on one Ponoko order ($50 floor per order)."""
    v = fab_unit(parts)
    fab = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab + HW_COST + BOX + fee, v


# ------------------------------------------------------------------ assembly
def _parts(title_g, name_g, rb):
    board = board_shape()
    pieces = list(G.polys(title_g)) + [name_g]
    for (x, y) in rainbow_positions():
        pieces.append(affinity.translate(rb, x, y))
    pieces += [peg_footprint(x) for x in PEG_X]
    dots = unary_union([locator_dots(p) for p in pieces])
    walnut_all = unary_union(list(G.polys(title_g)) + [name_g] +
                             [affinity.translate(rb, x, y) for (x, y) in rainbow_positions()])
    if not board.buffer(-6.0).contains(walnut_all):
        raise ValueError("a walnut piece runs within 6 mm of the board edge")
    # pieces must not overlap each other (title / name / rainbows / pegs)
    allp = list(G.polys(title_g)) + [name_g] + [affinity.translate(rb, x, y) for (x, y) in rainbow_positions()] \
        + [peg_footprint(x) for x in PEG_X]
    for i, a in enumerate(allp):
        for b in allp[i + 1:]:
            if a.buffer(1.0).intersects(b):
                raise ValueError("two pieces sit closer than 1 mm on the board (title too wide or name too low)")
    tx0, ty0 = title_g.bounds[:2]
    nx0, ny0 = name_g.bounds[:2]
    rx0, ry0 = rb.bounds[:2]
    parts = [
        Part("board", MB, board, engrave=dots, poses=[upright(-W / 2, 0.0, Z0)],
             note="Birch 3 board, 600 x 150. Engraved: small locator dots only (each walnut piece and peg covers "
                  "its two dots). No other engraving."),
        Part("title", MW, affinity.translate(title_g, -tx0, -ty0),
             poses=[upright(-W / 2 + tx0, -tb, Z0 + ty0)],
             note=f"Walnut 3.2, {len(G.polys(title_g))} separate title letters (one file). Glue each over its dots."),
        Part("name", MW, affinity.translate(name_g, -nx0, -ny0),
             poses=[upright(-W / 2 + nx0, -tb, Z0 + ny0)],
             note="Walnut 3.2, the child's name, one connected script piece. Glue over its dots."),
        Part("rainbow", MW, affinity.translate(rb, -rx0, -ry0),
             poses=[upright(-W / 2 + x + rx0, -tb, Z0 + y + ry0) for (x, y) in rainbow_positions()],
             note="Walnut 3.2 rainbow on clouds, qty 2 (one each end). Glue over its dots."),
    ]
    return parts


def build(name=NAME, title=None):
    title = (title or "").strip() or TITLE
    rb = rainbow_shape()
    k = 1.0
    for _ in range(14):
        tg, tcap = title_geom(title, 1.0)
        ng, ncap = name_geom(name, k)
        parts = _parts(tg, ng, rb)
        v = fab_unit(parts)
        if v <= FAB_BUDGET:
            break
        k *= 0.94                    # long names step down until the order fits the cost budget
    if v > FAB_BUDGET:
        raise ValueError(f"order fabrication ${v:.2f} > ${FAB_BUDGET} budget: shorten the name or title")
    for p in parts[1:]:
        mw = min_web(p.shape)
        if mw < MIN_WEB:
            raise ValueError(f"{p.name}: web {mw:.2f} mm < {MIN_WEB} mm")
    comps = components()
    return parts, comps, (tcap, ncap)


# ------------------------------------------------------------------ render-only components
CRAYON = {"red": "velvet", "orange": "rust_photo", "yellow": "ochre_photo", "green": "sage",
          "dkgreen": "forest_photo", "blue": "tassel", "pink": "pink_photo", "brown": "leather"}
PAPER_W, PAPER_H = 190.0, 188.0
DRAW_DU = (PAPER_W - 165.0) / 2     # drawings were laid out on a 165 mm sheet
MARK_L, MARK_W, MARK_T, MARK_STEP = 6.0, 2.4, 0.25, 4.6


def _resample(pts, step):
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(round(L / step)))
        for i in range(n):
            t = i / n
            out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, math.atan2(y1 - y0, x1 - x0)))
    if len(pts) >= 2:
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        out.append((x1, y1, math.atan2(y1 - y0, x1 - x0)))
    return out


def _arc(cx, cy, r, a0, a1, n=40, wob=0.0, seed=0):
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        rr = r + wob * math.sin(i * 0.45 + seed)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def _zigzag(x0, x1, y0, y1, n, tilt=0.0):
    pts = []
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        pts.append((x0 + tilt * i, y) if i % 2 == 0 else (x1 + tilt * i, y))
    return pts


def _grass(seed):
    return [[(u, 12 + (j % 3)), (u + 3.0, 25 + (j * seed) % 6), (u + 6.0, 13)]
            for j, u in enumerate([9 + 11.5 * j for j in range(13)])]


def drawings():
    """Three crayon drawings, paper-local coords (u right, v up from the paper bottom). colour -> polylines."""
    d1 = {}   # rainbow + grass
    cx, cy = 165.0 / 2, 40.0
    for i, col in enumerate(["red", "orange", "yellow", "green", "blue"]):
        r = 64.0 - i * 8.0
        d1.setdefault(col, []).append(_arc(cx, cy, r, 182, -2, 46, wob=0.8, seed=i))
        d1[col].append(_arc(cx, cy, r - 3.4, 180, 0, 40, wob=0.9, seed=i + 3))
    d1["dkgreen"] = _grass(7)
    d2 = {}   # sun + flower + grass
    sx, sy = 48.0, 128.0
    d2["yellow"] = [_arc(sx, sy, r, 0, 360, 22, wob=0.6, seed=r) for r in (12, 7)]
    d2["orange"] = [[(sx + 16 * math.cos(math.radians(a)), sy + 16 * math.sin(math.radians(a))),
                     (sx + 27 * math.cos(math.radians(a)), sy + 27 * math.sin(math.radians(a)))]
                    for a in range(0, 360, 36)]
    fx, fy = 112.0, 96.0
    petals = []
    for a in range(0, 360, 60):
        px, py = fx + 13 * math.cos(math.radians(a)), fy + 13 * math.sin(math.radians(a))
        petals.append(_arc(px, py, 8.0, 0, 360, 18, wob=0.5, seed=a))
    d2["pink"] = petals
    d2["yellow"] += [_arc(fx, fy, 4.5, 0, 360, 12)]
    d2["green"] = [[(fx, fy - 12), (fx - 1, fy - 45), (fx, fy - 78)],
                   _arc(fx - 14, fy - 52, 8, 0, 360, 16), _arc(fx + 14, fy - 44, 8, 0, 360, 16)]
    d2["dkgreen"] = _grass(5)
    d3 = {}   # sky scribble + stick girl + grass
    d3["blue"] = [_zigzag(12, 150, 149, 165, 5, 0.0)]
    gx, gy = 92.0, 104.0
    d3["brown"] = [_arc(gx, gy, 12.5, 0, 360, 26),
                   [(gx - 12, gy + 4), (gx - 18, gy - 8), (gx - 22, gy - 22)],
                   [(gx + 12, gy + 4), (gx + 18, gy - 8), (gx + 22, gy - 22)],
                   [(gx - 11, gy + 8), (gx - 4, gy + 15), (gx + 6, gy + 15), (gx + 11, gy + 8)],
                   _arc(gx, gy - 3, 6, 200, 340, 8),
                   [(gx - 13, gy - 30), (gx - 32, gy - 22)], [(gx + 13, gy - 30), (gx + 32, gy - 22)],
                   [(gx - 6, gy - 66), (gx - 9, gy - 84)], [(gx + 6, gy - 66), (gx + 9, gy - 84)]]
    dress = []
    for j in range(9):
        v = gy - 16 - j * 5.6
        half = 5 + j * 2.4
        dress.append([(gx - half, v), (gx + half, v - 2.8)])
    d3["pink"] = dress + [[(gx, gy - 14), (gx - 27, gy - 66), (gx + 27, gy - 66), (gx, gy - 14)]]
    d3["dkgreen"] = _grass(3)
    return [d1, d2, d3]


def components():
    comps = []
    y_front = -tb                      # board front face
    arm_back = (y_front - PEG_ARM, y_front)
    arm_front = (y_front - 2 * PEG_ARM - PEG_GAP, y_front - PEG_ARM - PEG_GAP)
    pz0 = Z0 + PEG_TOP - PEG_L
    XW = [x - W / 2 for x in PEG_X]     # board-local x -> world x (board centred on x = 0)
    peg_back = [Pose((x - PEG_W / 2, arm_back[0], pz0)) for x in XW]
    peg_front = [Pose((x - PEG_W / 2, arm_front[0], pz0)) for x in XW]
    comps.append(Component("peg_arm_glued_72mm", "box", (PEG_W, PEG_ARM, PEG_L), "maple", peg_back,
                           note="bought 72 mm wooden spring clothes-peg (glued arm)"))
    comps.append(Component("peg_arm_free_72mm", "box", (PEG_W, PEG_ARM, PEG_L), "maple", peg_front,
                           note="bought 72 mm wooden spring clothes-peg (free arm)"))
    spring_y = y_front - PEG_ARM - PEG_GAP / 2
    comps.append(Component("peg_spring", "cyl", (2.6, PEG_W + 1.6), "brushed_alu",
                           [Pose((x - PEG_W / 2 - 0.8, spring_y, pz0 + 30.0), (0, 90, 0)) for x in XW]))
    # paper drawings (render only), clipped between the arms
    py_back = y_front - PEG_ARM - PEG_GAP / 2 + 0.2
    pz_top = pz0 + 14.0
    papers = [Pose((x - PAPER_W / 2, py_back, pz_top - PAPER_H), (90, 0, 0)) for x in XW]
    comps.append(Component("childs_drawing_paper", "photo", (PAPER_W, PAPER_H), "paper", papers,
                           note="the child's own drawings (not supplied)"))
    y_mark = py_back - 0.4             # paper front face; marks stand MARK_T proud of it
    by_col = {}
    for x, d in zip(XW, drawings()):
        u0, v0 = x - PAPER_W / 2 + DRAW_DU, pz_top - PAPER_H
        for col, lines in d.items():
            for ln in lines:
                for (u, v, a) in _resample(ln, MARK_STEP):
                    th = -a
                    ox = MARK_L / 2 * math.cos(th) + MARK_W / 2 * math.sin(th)
                    oz = -MARK_L / 2 * math.sin(th) + MARK_W / 2 * math.cos(th)
                    by_col.setdefault(col, []).append(
                        Pose((u0 + u - ox, y_mark - MARK_T, v0 + v - oz), (0, math.degrees(th), 0)))
    for col, poses in by_col.items():
        comps.append(Component(f"crayon_{col}", "box", (MARK_L, MARK_T, MARK_W), CRAYON[col], poses,
                               note="render-only crayon marks"))
    return comps


# ------------------------------------------------------------------ product
NOTES = """Niche list: kids' art display signs ("Look what I made"), evergreen with a Christmas peak. Typical price $35-80: median **$57.50**, ceiling +25% = $71.88 (build_priority_43). Price ${price} (+{over:.0f}% over the median), an estimate.

**Design.** Birch 3 board {w:.0f} x {h:.0f} mm (R{r:.0f} corners). Raised walnut 3.2 pieces glued on by the customer: "{title}" as {nl} separate letters (Outfit SemiBold, condensed 0.9, emboldened; {tc:.1f} mm caps), the name as one connected script piece (Yellowtail sheared upright and emboldened; {nc:.1f} mm design caps), and a three-band rainbow on clouds at each end. Three bought 72 mm wooden spring clothes-pegs glue onto the board's lower edge and hold the drawings. The only engraving is {nd} hidden 2 mm locator dots ({eng:.2f} sq in billed): every walnut piece and peg covers its own two dots, so the customer can place them exactly. Narrowest cut material: title {wt:.2f} mm, name {wn:.2f} mm, rainbow {wr:.2f} mm.

**Vendor split.** Ponoko only, one order and one shipment: board, title letters, name and rainbows. Birch and engraving are costed at costing.py's Pololu-route rates as a stand-in for Ponoko's (Pololu is closed to new laser projects through 2026); walnut at costing.py's walnut_3 ESTIMATE. The 600 mm board fits Ponoko's birch sheet (795 x 395 mm); every walnut part is far inside its 295 x 508 mm walnut limit. Parts cost ${pon:.2f} a unit, far above the $5 a unit at which the $50 floor binds at batch 10 (a single unit carries the whole $50).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> child's name (+ optional title) -> `personalize.py --csv` writes the personalised board (locator dots), name and title files + packing slip | Store automation (`personalize.py`) | Rainbows never change. Names longer than 10 characters, letters under 20 mm, or an order over the cost budget go to NEEDS_REVIEW.csv |
| Cut + engrave the birch board; cut the walnut title letters, name and 2 rainbows | Fabricator: Ponoko (one order) | Off the laser finished; no stain, no paint |
| 3 clothes-pegs, glue sachet, hanging strips, mailer + card | Hardware supplier, drop-shipped to the packer (or Ponoko packs) | Stock catalogue items |
| Glue the walnut pieces and the 3 pegs over their dots; hang with the strips | Customer (~15 min + 1 h glue) | Assembly steps below |
| Remaining Andrew touch | None in the routine flow | Hardware must reach the packer: have Ponoko pack it, or ship hardware separately to the customer |
"""


@product
def look_what_i_made_sign():
    parts, comps, (tcap, ncap) = build()
    board = parts[0]
    ms = min_stroke(board.engrave)
    assert ms >= 2.0, f"engraved stroke {ms:.2f} mm < 2 mm"
    prod = Product(
        SLUG, "Look What I Made Kids' Art Display Sign", PRICE, "kids",
        f"Kids' art display sign, {W:.0f} x {H:.0f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in) birch board with raised "
        f"walnut letters \"{TITLE}\", the child's name (\"{NAME}\") in a bold script and a walnut rainbow at each end. "
        f"Three wooden clothes-pegs on the lower edge hold the child's drawings, swapped any time. "
        f"Child's name personalised (title optional). Hangs with removable strips.",
        parts, components=comps, camera="front_3q", stand="wall", lean=0.0, priority=1,
        hardware=["3 natural-wood spring clothes-pegs, 72 mm",
                  "Wood glue sachet (~3 ml)",
                  "2 pairs of removable picture-hanging strips (medium)"],
        assembly=[
            "Lay the birch board face up on a table. Each walnut piece and each peg has two small burned dots on the "
            "board that it covers completely: the 13 letters, the name, the two rainbows and the three pegs.",
            "Glue the letters, name and rainbows one at a time: a thin film of glue on the back, 2 mm clear of the "
            "edges, then press it down over its dots so no dot shows. Wipe off squeeze-out with a damp cloth.",
            "Glue each peg by the flat outer face of one arm, jaws pointing down past the board's bottom edge, over "
            "its two dots. Keep glue off the spring. Leave everything flat under a light weight for 1 hour.",
            "Press the hanging strips on the back (one pair near each end), then press the sign on the wall for 30 s. "
            "Clip your child's drawings in the pegs.",
        ],
        sample_text=f"{TITLE} / {NAME}",
        personalization=f"Child's name (up to {NAME_MAX} characters, bold script, shrinks to fit {NAME_W:.0f} mm). "
                        f"Optional: replace the title (up to {TITLE_MAX} characters, capitals).",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(parts, 10, PRICE)
    c1, _ = unit_cost(parts, 1, PRICE)
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    nd = len(G.polys(board.engrave))
    long_ = build(name="Alexandra")[0]
    cl, _ = unit_cost(long_, 10, PRICE)
    prod.process_notes = (
        NOTES.format(price=PRICE, over=(PRICE / 57.5 - 1) * 100, w=W, h=H, r=R, title=TITLE,
                     nl=len(G.polys(parts[1].shape)), tc=tcap, nc=ncap, nd=nd, eng=eng,
                     wt=min_web(parts[1].shape), wn=min_web(parts[2].shape), wr=min_web(parts[3].shape), pon=v)
        + f"\n## Cost (costing.py rates, Ponoko route + $50 floor)\n\nUnit cost batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE}; single unit ${c1:.2f}. Long name (\"Alexandra\"): "
          f"batch 10 ${cl:.2f}, margin {(PRICE - cl) / PRICE * 100:.1f}%. EXTRAS = {EXTRAS}.\n\n" + TOUCH)
    return prod


if __name__ == "__main__":
    parts, comps, caps = build()
    for r in cost_rows(parts):
        print(f"{r['part']:8} {r['material']:9} qty {r['qty']}  {r['w']:.0f} x {r['h']:.0f}  sheet {r['sqin']:.1f} sqin"
              f"  mat ${r['mat']:.2f}  cut {r['cut_in']:.1f} in ${r['cut']:.2f}  eng {r['eng_sqin']:.2f} sqin")
    c10, v = unit_cost(parts, 10, PRICE)
    print(f"fab ${v:.2f}  unit b10 ${c10:.2f}  margin {(PRICE - c10) / PRICE * 100:.1f}%  caps {caps}")
    print("webs", [round(min_web(p.shape), 2) for p in parts[1:]], "stroke", round(min_stroke(parts[0].engrave), 2))
    print("components", sum(len(c.poses) for c in comps))
