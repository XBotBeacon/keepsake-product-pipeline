"""Niche kit (2026-12-24, quilt guilds): quilt guild star block shadowbox with a swing-open corner flap
(MODEL_QUEUE row 126, tier PLAQUE / SHADOWBOX made rich).

Concept: 09_Ideabook/image_queue/out/concept/quilt-guild-star-block-folded-corner/_rejected_1798014112_main.png (the
held main; the buildable fix is PLAN_ALL["cn-quilt-guild-star-block-folded-corner-main"]): a 240 x 240 x 30 mm walnut
shadowbox, an eight-point (LeMoyne) star of stepped walnut and pale birch inside a thin gold mirror keyline square,
log-cabin stepped rounds in the background, and the bottom-right corner "turned down" on a brass pin to reveal the
guild label CEDAR QUILTERS / 1976 engraved on birch.

Buildable changes from the drawn concept:
  * the curled paper-like corner is a rigid flat triangle (walnut face, pale birch backing = the quilt's back) that
    swings open like a small door on ONE vertical brass rod just outside its right edge, through the faces of two
    laminated walnut knuckles (on the back panel, in the gutter under the keyline) and a laminated lug (on the flap);
    it stops against the gold keyline's inner edge at ~77 deg, standing beside the label, so the star is never
    covered (a fold-back hinge on the long edge was tried and laid the flap over a sixth of the star);
  * the flap covers only the plain corner outside the star: its fold edge runs through the two star tips next to the
    corner, so all eight points stay whole;
  * the label reads CEDAR / QUILTERS / 1976 in three horizontal lines (one break added: CEDAR QUILTERS on one line
    needs ~80 mm at the 9.5 mm raster floor and the triangle is 89 mm on its legs);
  * the keyline is one continuous gold mirror acrylic ring glued behind the walnut face ring.

Layer stack (d = mm in front of the back panel's front face; the back panel is d -3.2..0):
  back panel walnut 3.2 (the walnut field)                           d -3.2 .. 0
  log-cabin round 1, birch 3 (3 corners + 4 sides)                   d 0 .. 3.0
  log-cabin round 2, walnut 3.2 (3 corners + 4 sides)                d 3.0 .. 6.2
  star 1 birch 3 (full star)                                         d 0 .. 3.0
  star 2 walnut 3.2 (x 0.70)                                         d 3.0 .. 6.2
  star 3 birch 3 (x 0.42)                                            d 6.2 .. 9.2
  star 4 walnut 3.2 (x 0.17, centre)                                 d 9.2 .. 12.4
  log-cabin round 3, birch 3                                         d 6.2 .. 9.2
  label birch 3 (engraved), on the back panel                        d 0 .. 3.0
  flap backing birch 3, closed                                       d 3.0 .. 6.0
  flap face walnut 3.2 (stitch line engraved), closed                d 6.0 .. 9.2
  hinge knuckles (2 x 2 walnut plates, on the back panel) + lug (2 walnut plates), rod axis at d 10.4
  gold mirror keyline ring 3 (behind the face ring)                  d 20.6 .. 23.6
  face ring walnut 3.2                                               d 23.6 .. 26.8
  walls walnut 3.2, 23.6 deep, tabbed into the back panel's edge notches.

World: piece centred on x = 0, standing on its bottom wall at z = 0, back panel rear face at y = 0, front toward -Y,
mm. Plan coordinates (px, py) have their origin at the star centre: x = px, z = 120 + py.
"""
import math
import os
import re
import sys
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import award_plaque_common as A  # noqa: E402  (read-only reuse: Outfit lettering engine + measuring helpers)
import costing  # noqa: E402
import geom as G  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "quilt-guild-star-block-folded-corner"
NAME, YEAR = "CEDAR QUILTERS", "1976"                 # concept text, exactly
LONG = dict(name="LONE STAR GUILD", year="2001")       # a three-line name that still fits
NAME_MAX = 16
PRICE = 255

MW, MB, MG = "walnut_3", "birch_3", "acrylic_gold_3"
TW, TB, TG = 3.2, 3.0, 3.0

# ------------------------------------------------------------------ dimensions (mm)
OUT, DEPTH = 240.0, 30.0
HWALL = DEPTH - 2 * TW              # 23.6 wall depth between back panel and face ring
FACE_IN = 218.0                     # face ring opening (11 mm walnut face)
GOLD_OUT = OUT - 2 * TW - 0.4       # 233.2: drops inside the walls, glued behind the face ring
GOLD_IN = 211.0                     # 3.5 mm of gold shows inside the face ring
H = GOLD_IN / 2                     # field half-size (the star block)
L = 90.0                            # corner flap / label legs (fold edge runs through the two nearest star tips)
A_STAR = (2 * H - L) / (1 + math.sqrt(2))      # diamond side of the LeMoyne star
M = H - (1 + math.sqrt(2) / 2) * A_STAR        # margin from the star tips to the keyline
Q = A_STAR + M                                 # plain corner square
FOLD_CLR = 1.0                                 # label / flap fold edge kept this far off the star tips
STAR_SCALES = ((1.00, MB), (0.70, MW), (0.42, MB), (0.17, MW))
LOG_INSETS = ((5.0, MB), (12.0, MW), (19.0, MB))   # log-cabin rounds: inset from each plain region, material
PLINTH_N = 0
OPEN_MAX = 150.0                              # search limit; the open stop is the gold keyline's inner edge
LABEL_EDGE = 3.5                              # label text margin from every label edge
TXT_CLR_PIN = 2.5                             # text keeps this far from the knuckle notches
NAME_CAP, NAME_MIN = 9.5, 9.5                 # raster floor size (see the lettering note below)
YEAR_CAP = 10.5
YEAR_K = 1.10                                 # year cap / name cap (concept: the year a touch larger)
LINE_GAP = 3.0
WALL_TABS = (0.22, 0.78)                      # tab centres along each wall (fraction of its length)
TAB_W = 24.0
MIN_STROKE, MIN_GAP, MIN_WEB, MIN_TEXT = 2.0, 1.5, 2.0, 6.0

HW_COST = 1.95   # ESTIMATE: 1/16 in brass hinge rod cut to ~61 mm 0.40, sawtooth hanger 0.15, 5 felt dots 0.25,
#                  wood glue sachet 0.30, 12 ultra-clear glue dots (gold ring) 0.25, placement card 0.60
BOX = 3.40       # ESTIMATE: 280 x 280 x 60 mailer box + kraft fill
EXTRAS = (round(HW_COST + BOX, 2), "1/16 in brass hinge rod (cut), sawtooth hanger, 5 felt dots, glue sachet, "
          "12 glue dots, printed placement card, 280 x 280 x 60 mailer")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0

# Guild names are the buyer's own; institution / brand / programme words go to NEEDS_REVIEW (brief: trademarked
# names in customer text).
DENY = re.compile(r"\b(UNIVERSITY|COLLEGE|STATE|INSTITUTE|ACADEMY|U OF|SCHOOL|HIGH|VALOR|AQS|MQG|MODERN QUILT GUILD|"
                  r"QUILTS? OF|HANCOCK|JOANN|DISNEY|NFL|NBA|MLB|NCAA)\b")


# ------------------------------------------------------------------ geometry helpers
def _u(deg):
    return math.cos(math.radians(deg)), math.sin(math.radians(deg))


def star_outline(s=1.0):
    """LeMoyne star, diamond side s * A_STAR, centred on the origin, tips at 22.5 + 45k deg (two tips per keyline
    edge), inner vertices at 45k deg."""
    a = A_STAR * s
    tip = 2 * a * math.cos(math.radians(22.5))
    pts = []
    for k in range(8):
        ux, uy = _u(45 * k)
        pts.append((a * ux, a * uy))
        ux, uy = _u(22.5 + 45 * k)
        pts.append((tip * ux, tip * uy))
    return Polygon(pts)


def corner_tri(clr=0.0):
    """Plain bottom-right corner triangle: corner C = (H, -H), legs along the keyline; its fold edge (hypotenuse)
    runs `FOLD_CLR + clr` mm inside the line through the two nearest star tips."""
    d = (FOLD_CLR + clr) * math.sqrt(2)
    l = L - d
    return Polygon([(H, -H), (H, -H + l), (H - l, -H)])


# ---- door hinge: one 1/16 in brass rod, vertical, just outside the flap's right leg (in the hidden gutter between
# the field and the right wall, under the gold keyline), through the faces of two fixed walnut knuckles (2 laminated
# plates each, tabbed into the back panel) and one walnut lug (2 plates) glued on the flap. The flap swings open like
# a cabinet door toward the viewer and stops against the keyline's inner edge, so the star is never covered.
# Hinge frame: t up the right leg from the corner B = (H, -H), s across it (s > 0 toward the flap, i.e. -x),
# h = height above the label's top face.
SQ2 = math.sqrt(2)
FLAP_T = TB + TW                                # flap = birch backing 3 + walnut face 3.2 (laminated)
AX_S, AX_H = -3.2, FLAP_T + 1.2                 # rod axis in (s, h): just outside the flap's leg, above the flap
KN_R = 3.0                                      # knuckle / lug boss radius round the rod
KN_T = 17.0                                     # fixed knuckle centre, from each end of the leg
ROD_PRESS, ROD_RUN = 1.45, 1.95                 # 1/16 in (1.59 mm) rod: pressed in the knuckles, running in the lug
KN_DEPTH = 9.0                                  # lug reach onto the flap (s)
TAB_S0, TAB_S1, TAB_D = 2.5, 6.5, 3.0           # lug tab (s range, depth) into the flap slot
FIX_S0, FIX_S1 = -5.2, -1.6                     # knuckle tab s range (into the back panel, in the gutter)
H_OFF = TB + TAB_D                              # plate profile y = h + H_OFF (knuckle tab bottom at y = 0)
PL2 = 2 * TW                                    # two laminated walnut plates


def fold_frame():
    t = corner_tri()
    (bx, by), (px, py) = list(t.exterior.coords)[:2]
    return (bx, by), math.hypot(px - bx, py - by)


def fold_pt(t, s):
    (bx, by), _ = fold_frame()
    return bx - s, by + t


def fold_ts(x, y):
    (bx, by), _ = fold_frame()
    return y - by, bx - x


def fold_rect(t0, t1, s0, s1):
    return Polygon([fold_pt(t0, s0), fold_pt(t1, s0), fold_pt(t1, s1), fold_pt(t0, s1)])


def knuckle_ts():
    _, lh = fold_frame()
    return KN_T, lh - KN_T


def lug_t():
    return fold_frame()[1] / 2


def knuckle_plate(fixed=True):
    """Plate profile in its own (x, y) = (s + 7, h + H_OFF) coords. Fixed knuckle: a boss round the rod standing
    on the back panel in the gutter outside the flap (s < 0), tab down into a back-panel slot. Lug: the boss plus an
    arm reaching KN_DEPTH onto the flap's top face (h = FLAP_T), tab down into the flap's slot."""
    boss = Point(AX_S, AX_H).buffer(KN_R, quad_segs=16)
    if fixed:
        body = unary_union([boss, box(AX_S - KN_R, -TB, -0.6, AX_H)]).convex_hull
        tab = box(FIX_S0, -TB - TAB_D, FIX_S1, -TB + 0.01)
    else:
        body = unary_union([boss, box(0.0, FLAP_T, KN_DEPTH, AX_H)]).convex_hull
        tab = box(TAB_S0, FLAP_T - TAB_D, TAB_S1, FLAP_T + 0.01)
    hole = Point(AX_S, AX_H).buffer((ROD_PRESS if fixed else ROD_RUN) / 2, quad_segs=16)
    g = unary_union([body, tab]).difference(hole)
    return affinity.translate(g, 7.0, H_OFF)


def fixed_corner(slots=True):
    """Label outline in plan coords (the knuckles stand on the back panel, so the label has no slots)."""
    return corner_tri()


def knuckle_slots():
    """Back-panel slots (plan coords) for the two knuckle tabs, in the gutter outside the field."""
    return [fold_rect(tk - TW - 0.15, tk + TW + 0.15, FIX_S0 - 0.15, FIX_S1 + 0.15) for tk in knuckle_ts()]


FLAP_BOT_CLR = 0.8                              # flap bottom edge kept off the keyline's bottom inner edge (it
#                                                 swings out past the gold ring's bottom bar)


def flap_outline():
    return corner_tri().intersection(box(-H, -H + FLAP_BOT_CLR, H, H))


def flap_shape():
    tl = lug_t()
    return flap_outline().difference(fold_rect(tl - TW - 0.15, tl + TW + 0.15, TAB_S0 - 0.15, TAB_S1 + 0.15))


def knuckle_keepout():
    return Polygon()


def stitch_line():
    """Engraved running stitch 4 mm inside the flap's edges (quilt-corner detail): 4 mm dashes, 3 mm gaps, 0.9 mm
    wide (score-like line art; nothing falls out of an engraving)."""
    ring = corner_tri().buffer(-4.0, join_style=2).exterior
    out, s, n = [], 0.0, ring.length
    while s + 4.0 <= n:
        seg = LineString([ring.interpolate(s + k * 0.25).coords[0] for k in range(17)])
        out.append(seg.buffer(0.45, cap_style=1))
        s += 7.0
    return unary_union(out).difference(knuckle_keepout().buffer(1.5)).difference(
        fold_rect(lug_t() - 8, lug_t() + 8, -1, KN_DEPTH + 2))


def star_seams(k):
    """Engraved piecing seams on the visible band of star step k: the eight LeMoyne diamond seams, from the next
    step's inner corner out to this step's inner corner (0.8 mm lines), so each point reads as pieced diamonds."""
    if k + 1 >= len(STAR_SCALES):
        return None
    s0, s1 = STAR_SCALES[k + 1][0], STAR_SCALES[k][0]
    segs = []
    for j in range(8):
        ux, uy = _u(45 * j)
        r0, r1 = A_STAR * s0 + 0.6, A_STAR * s1 - 1.2
        segs.append(LineString([(r0 * ux, r0 * uy), (r1 * ux, r1 * uy)]).buffer(0.4, cap_style=1))
    return unary_union(segs).intersection(star_outline(s1).buffer(-0.8))


# ------------------------------------------------------------------ log-cabin background
def plain_regions():
    """The field outside the star, split into 4 corner squares and 4 side regions (each side: the star's side notch
    plus the margin strip). Returns [(name, polygon)] in plan coords; the bottom-right corner is the label corner."""
    out = []
    star = star_outline()
    for name, (sx, sy) in (("tr", (1, 1)), ("tl", (-1, 1)), ("bl", (-1, -1))):
        x0, x1 = sorted((sx * (H - Q), sx * H))
        y0, y1 = sorted((sy * (H - Q), sy * H))
        out.append((f"corner_{name}", box(x0, y0, x1, y1)))
    field = box(-H, -H, H, H)
    for name, ang in (("right", 0), ("top", 90), ("left", 180), ("bottom", 270)):
        strip = affinity.rotate(box(0, -(H - Q), H, H - Q), ang, origin=(0, 0))
        out.append((f"side_{name}", strip.intersection(field).difference(star)))
    return out


def _largest(g):
    ps = [p for p in G.polys(g) if p.area > 1.0]
    return max(ps, key=lambda p: p.area) if ps else Polygon()


def log_pieces():
    """[(part name, material, polygon in plan coords, d0)] for the two log-cabin rounds."""
    plinth_keep = corner_tri().buffer(2.5)
    out = []
    for k, (inset, mat) in enumerate(LOG_INSETS):
        for name, reg in plain_regions():
            p = reg.buffer(-inset, join_style=2)
            p = _largest(p.difference(plinth_keep))
            p = p.buffer(-0.6, join_style=2).buffer(0.6, join_style=2)       # drop slivers at the plinth clip
            if p.is_empty or p.area < 60.0:
                continue
            out.append((f"log{k + 1}_{name}", mat, p, (0.0, TB, TB + TW)[k]))
    return out


# ------------------------------------------------------------------ label lettering
def norm(s):
    return " ".join((s or "").upper().split())


def check_text(key, s):
    hit = DENY.search(s)
    if hit:
        raise ValueError(f"{key} contains '{hit.group(0)}': school, programme and brand names are not engraved "
                         f"-> NEEDS_REVIEW")
    return s


def _split(n):
    """Guild name -> (top line, middle line): one word stays on the middle line; otherwise the word break that keeps
    the top line no longer than the middle line and the middle line shortest (CEDAR / QUILTERS)."""
    w = n.split()
    if len(w) == 1:
        return "", n
    best = None
    for k in range(1, len(w)):
        top, mid = " ".join(w[:k]), " ".join(w[k:])
        key = (len(top) > len(mid), max(len(top), len(mid)))
        if best is None or key < best[0]:
            best = (key, top, mid)
    return best[1], best[2]


# Label face: the concept's class (bold condensed sans, capitals), raster-engraved at >= 9.5 mm caps so the
# raster floor applies (stem >= 1.7, hairline >= 0.5, gap >= 0.7 mm; MODEL_BUILD_BRIEF_NICHE). Bahnschrift Bold at
# 85 % width, instanced in memory from geom.FONTS["sans"] (no font file written, geom.py untouched). At 9.5 mm caps:
# stem 1.71, hairline >= 1.5, gaps >= 1.2 mm. Never thickened.
FONT_KEY, FONT_AXES = "sans", {"wght": 700, "wdth": 85}
TRACK = 0.6                                   # extra letter spacing (mm)
MIN_STEM, MIN_HAIR, MIN_RGAP = 1.7, 0.5, 0.7


@lru_cache(maxsize=1)
def _bfont():
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    f = TTFont(os.path.join(G.FONT_DIR, G.FONTS[FONT_KEY]))
    return instancer.instantiateVariableFont(f, FONT_AXES)


@lru_cache(maxsize=None)
def _bglyph(ch):
    f = _bfont()
    gs, cmap = f.getGlyphSet(), f.getBestCmap()
    gn = cmap.get(ord(ch)) or cmap.get(ord("?"))
    pen = G._FlattenPen(gs, 0.05)
    gs[gn].draw(pen)
    return G._nonzero_fill(pen.contours), f["hmtx"][gn][0]


def btext(s, cap):
    """Capitals at cap height `cap`, baseline 0, starting at x = 0."""
    sc = cap / _bglyph("H")[0].bounds[3]
    x, out = 0.0, []
    for ch in s:
        g, adv = _bglyph(ch)
        if not g.is_empty:
            out.append(affinity.translate(affinity.scale(g, sc, sc, origin=(0, 0)), x, 0.0))
        x += adv * sc + TRACK
    return unary_union(out).buffer(0) if out else Polygon()


def stem_width(cap):
    g = btext("I", cap)
    b = g.bounds
    return g.intersection(LineString([(b[0] - 1, cap / 2), (b[2] + 1, cap / 2)])).length


def _row(s, cap, v_base):
    """Horizontal line of capitals at baseline height v_base above the bottom keyline edge (plan y = -H + v),
    left-aligned at x = 0 for now. Returns (geom, ink width, ink top v, ink bottom v)."""
    g = btext(s, cap)
    x0, y0, x1, y1 = g.bounds
    g = affinity.translate(g, -x0, -H + v_base)
    return g, x1 - x0, v_base + y1, v_base + y0


def label_text(name=NAME, year=YEAR):
    """Engraving on the birch label (plan coords): CEDAR / QUILTERS / 1976 as three horizontal lines stacked in the
    right-angled corner (the concept's name line broken once at the word space so it fits the triangle), centred
    on one common axis. Returns (geom, caps). Raises ValueError -> NEEDS_REVIEW."""
    n = check_text("name", norm(name))
    if not n:
        raise ValueError("guild name is required")
    if len(n) > NAME_MAX:
        raise ValueError(f"guild name over {NAME_MAX} characters -> NEEDS_REVIEW")
    y = norm(year)
    if not re.fullmatch(r"(18|19|20)\d\d", y):
        raise ValueError(f"year '{y}' must be a four-digit year -> NEEDS_REVIEW")
    w = n.split()
    splits = []                                               # 1-3 name lines, top line first
    for i in range(len(w) + 1):
        for j in range(i, len(w) + 1):
            ls = [" ".join(w[:i]), " ".join(w[i:j]), " ".join(w[j:])]
            ls = [x for x in ls if x]
            if ls and ls not in splits and len(ls) <= 3:
                splits.append(ls)
    # fewest lines first, then the most even, narrowest-on-top
    splits.sort(key=lambda ls: (len(ls), any(len(a_) > len(b_) for a_, b_ in zip(ls, ls[1:])),
                                max(len(x) for x in ls)))
    tri = corner_tri()
    lp = tri.bounds[3] + H                                    # leg length of the label triangle
    hyp_dx = LABEL_EDGE * math.sqrt(2)                        # horizontal margin off the fold edge
    keep = tri.buffer(-LABEL_EDGE, join_style=2).difference(knuckle_keepout().buffer(TXT_CLR_PIN))
    cap = NAME_CAP
    while cap >= NAME_MIN - 1e-6:
        for lines in splits:
            rows = []
            gy, wy, ty, by = _row(y, min(YEAR_CAP, cap * YEAR_K), 0.0)
            rows.append((gy, wy, ty - by, -by))
            for s_ in lines[::-1]:
                g_, w_, t_, b_ = _row(s_, cap, 0.0)
                rows.append((g_, w_, t_ - b_, -b_))
            placed, v = [], LABEL_EDGE
            for g_, w_, h_, dsc in rows:                          # bottom-up: year, middle, top
                vb = v + dsc
                right = H - LABEL_EDGE
                left = H - (lp - (v + h_) - hyp_dx)
                placed.append((g_, w_, vb, left, right))
                v += h_ + LINE_GAP
            rng = [(l_ + w_ / 2, r_ - w_ / 2) for _, w_, _, l_, r_ in placed]
            if all(a_ <= b_ + 1e-9 for a_, b_ in rng):
                t = (max(a_ for a_, _ in rng) + min(b_ for _, b_ in rng)) / 2      # one common axis when possible,
                axes = [min(max(t, a_), b_) for a_, b_ in rng]                    # else each line as near it as fits
                geo = [affinity.translate(g_, ax - w_ / 2, vb) for (g_, w_, vb, _, _), ax in zip(placed, axes)]
                g = unary_union(geo)
                if keep.contains(g):
                    return g, dict(name=cap, year=round(min(YEAR_CAP, cap * YEAR_K), 2), lines=lines,
                                   axis_spread=round(max(axes) - min(axes), 1))
        cap = round(cap - 0.25, 2)
    raise ValueError(f"name '{n}' does not fit the label at >= {NAME_MIN} mm caps -> NEEDS_REVIEW")


def label_engrave(name=NAME, year=YEAR):
    return label_text(name, year)[0]


def min_stroke(g):
    return A.min_stroke(g)


def min_gap(g):
    return A.min_gap(g)


# ------------------------------------------------------------------ box parts (own coords)
def back_shape():
    """Walnut back panel 240 x 240 (plan coords shifted: lower-left 0, 0) with edge notches for the wall tabs."""
    g = box(0, 0, OUT, OUT)
    for sl in knuckle_slots():
        g = g.difference(affinity.translate(sl, OUT / 2, OUT / 2))
    for f in WALL_TABS:
        c = OUT * f
        cl = TAB_W + 0.3
        g = g.difference(box(c - cl / 2, -1, c + cl / 2, TW + 0.15))                 # bottom wall tabs
        g = g.difference(box(c - cl / 2, OUT - TW - 0.15, c + cl / 2, OUT + 1))      # top
        cv = TW + (OUT - 2 * TW) * f
        g = g.difference(box(-1, cv - cl / 2, TW + 0.15, cv + cl / 2))               # left
        g = g.difference(box(OUT - TW - 0.15, cv - cl / 2, OUT + 1, cv + cl / 2))    # right
    return g


def wall_shape(length):
    """Wall plate: `length` along x, HWALL deep (local y 0 = face-ring edge), 2 tabs reaching TW into the back."""
    g = box(0, 0, length, HWALL)
    tabs = [box(length * f - TAB_W / 2, HWALL - 0.01, length * f + TAB_W / 2, HWALL + TW) for f in WALL_TABS]
    return unary_union([g] + tabs)


def face_ring_shape():
    o = (OUT - FACE_IN) / 2
    return box(0, 0, OUT, OUT).difference(box(o, o, o + FACE_IN, o + FACE_IN))


def gold_ring_shape():
    o = (GOLD_OUT - GOLD_IN) / 2
    return box(0, 0, GOLD_OUT, GOLD_OUT).difference(box(o, o, o + GOLD_IN, o + GOLD_IN))


# ------------------------------------------------------------------ poses
Z0 = OUT / 2


def _y_back(d0):
    return -(TW + d0)


def _plan_part(name, mat, g_plan, d0, engrave=None, note="", theta=0.0, pivot=None):
    """Part from a plan-coords outline standing in the box at depth d0 (rear face). `theta` rotates it in its own
    plane (deg, counter-clockwise seen from the front) about `pivot` (plan coords)."""
    x0, y0 = g_plan.bounds[:2]
    shape = affinity.translate(g_plan, -x0, -y0)
    eng = affinity.translate(engrave, -x0, -y0) if engrave is not None else None
    if not theta:
        pose = Pose((x0, _y_back(d0), Z0 + y0), (90.0, 0.0, 0.0))
    else:
        c, s = math.cos(math.radians(theta)), math.sin(math.radians(theta))
        lx, ly = pivot[0] - x0, pivot[1] - y0
        rx, rz = lx * c - ly * s, lx * s + ly * c
        pose = Pose((pivot[0] - rx, _y_back(d0), Z0 + pivot[1] - rz), (90.0, -theta, 0.0))
    return Part(name, mat, shape, engrave=eng, poses=[pose], note=note)


# ---- 3D frame maths for the hinge (world: x, y, z; plan (px, py) -> (px, -(TW + d), Z0 + py))
def _mm(A_, B_):
    return [[sum(A_[i][k] * B_[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _mv(A_, v):
    return [sum(A_[i][k] * v[k] for k in range(3)) for i in range(3)]


def _axis_rot(k, ang):
    """Rotation matrix about unit axis k by ang degrees (right hand)."""
    x, y, z = k
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    C = 1 - c
    return [[c + x * x * C, x * y * C - z * s_, x * z * C + y * s_],
            [y * x * C + z * s_, c + y * y * C, y * z * C - x * s_],
            [z * x * C - y * s_, z * y * C + x * s_, c + z * z * C]]


def _euler(R):
    """Blender XYZ euler (deg) of R = Rz . Ry . Rx."""
    b = math.asin(max(-1.0, min(1.0, -R[2][0])))
    a = math.atan2(R[2][1], R[2][2])
    c = math.atan2(R[1][0], R[0][0])
    return tuple(round(math.degrees(v), 6) for v in (a, b, c))


def _world(px, py, d):
    return [px, -(TW + d), Z0 + py]


U_W = [0.0, 0.0, 1.0]                          # hinge direction (plan (0, 1), up the right leg) in world
N_W = [-1.0, 0.0, 0.0]                         # across the hinge toward the flap (plan (-1, 0))
UP_W = [0.0, -1.0, 0.0]                        # toward the viewer (increasing d)
K_OPEN = list(U_W)                             # rotating about +U swings the flap toward the viewer (K x N = UP)


def _axis_point(d_label):
    px, py = fold_pt(0.0, AX_S)
    return _world(px, py, d_label + AX_H)


def _rotated(R0, loc, phi, d_label):
    """Apply the flap opening (phi deg about the rod) to a part frame R0 / origin loc."""
    if not phi:
        return Pose(tuple(loc), _euler(R0))
    Rk = _axis_rot(K_OPEN, phi)
    a = _axis_point(d_label)
    rel = [loc[i] - a[i] for i in range(3)]
    r2 = _mv(Rk, rel)
    return Pose(tuple(a[i] + r2[i] for i in range(3)), _euler(_mm(Rk, R0)))


R_UPRIGHT = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]     # euler (90, 0, 0): local x -> x, y -> z, z -> -y
R_PLATE = [[N_W[0], UP_W[0], U_W[0]], [N_W[1], UP_W[1], U_W[1]], [N_W[2], UP_W[2], U_W[2]]]   # N x UP = U


def plate_pose(t_end, d_label, phi=0.0):
    """Knuckle / lug plate: its profile (s + 7, h + H_OFF) stands across the hinge; thickness t_end - TW .. t_end."""
    px, py = fold_pt(t_end - TW, -7.0)
    loc = _world(px, py, d_label - H_OFF)
    return _rotated(R_PLATE, loc, phi, d_label)


def plan_pose(g_plan, d0, phi=0.0, d_label=0.0):
    x0, y0 = g_plan.bounds[:2]
    loc = _world(x0, y0, d0)
    return _rotated(R_UPRIGHT, loc, phi, d_label)


def tops_map():
    """(polygon, top d) of everything under the flap's swing (star steps, log-cabin rounds)."""
    out, d = [], 0.0
    for sc_, mat in STAR_SCALES:
        d += TB if mat == MB else TW
        out.append((star_outline(sc_), d))
    for _, mat, g, d0 in log_pieces():
        out.append((g, d0 + (TB if mat == MB else TW)))
    return out


def rest_angle(d_label, clear=0.4):
    """Largest opening (deg) at which the flap clears everything round it: the open stop is the flap's outer face
    meeting the gold keyline ring's inner edge (keyline d HWALL - TG .. HWALL, x >= H, i.e. s <= 0)."""
    fl = flap_shape()
    pts = [c for c in fl.exterior.coords]
    pts += [fl.exterior.interpolate(k / 80, normalized=True).coords[0] for k in range(80)]
    ts, ss = zip(*[fold_ts(x, y) for x, y in pts])
    tops = tops_map()
    gold_h = HWALL - TG - d_label
    best = 0.0
    phi = 0.5
    while phi <= OPEN_MAX + 1e-9:
        c, s_ = math.cos(math.radians(phi)), math.sin(math.radians(phi))
        ok = True
        for t, sv in zip(ts, ss):
            for hh in (0.0, FLAP_T):
                s2 = AX_S + (sv - AX_S) * c - (hh - AX_H) * s_
                h2 = AX_H + (sv - AX_S) * s_ + (hh - AX_H) * c
                pt = Point(*fold_pt(t, s2))
                top = max([d_ for g, d_ in tops if g.contains(pt)] + [0.0]) - d_label
                if h2 < top + clear or (s2 < clear and h2 > gold_h - clear):
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            break
        best = phi
        phi += 0.5
    return best


# ------------------------------------------------------------------ build
def build(name=NAME, year=YEAR, open_deg=None):
    """All parts + components + info. Raises ValueError -> NEEDS_REVIEW."""
    eng, caps = label_text(name, year)
    lab = fixed_corner()
    if not lab.buffer(0.05).contains(eng):
        raise ValueError("label text off the label")
    ms, mg, st = A.min_stroke(eng), A.min_gap(eng), stem_width(caps["name"])
    if st < MIN_STEM - 1e-6:
        raise ValueError(f"label stem {st:.2f} mm < {MIN_STEM} mm")
    if ms < MIN_HAIR - 1e-6:
        raise ValueError(f"label hairline {ms:.2f} mm < {MIN_HAIR} mm")
    if mg < MIN_RGAP - 1e-6:
        raise ValueError(f"label gap {mg:.2f} mm < {MIN_RGAP} mm")
    star = star_outline()
    if corner_tri().intersects(star):
        raise ValueError("corner flap overlaps the star")
    parts = []
    # box
    parts.append(Part("back", MW, back_shape(), poses=[Pose((-OUT / 2, 0.0, 0.0), (90.0, 0.0, 0.0))],
                      note="Walnut back panel = the walnut field of the block. Edge notches take the wall tabs."))
    wl_tb, wl_lr = OUT, OUT - 2 * TW
    yb = -(TW + HWALL)
    parts.append(Part("wall_tb", MW, wall_shape(wl_tb),
                      poses=[Pose((-OUT / 2, yb, 0.0)), Pose((-OUT / 2, yb, OUT - TW))],
                      note="Top and bottom walls (full width). Tabs into the back panel's notches; glue."))
    parts.append(Part("wall_lr", MW, wall_shape(wl_lr),
                      poses=[Pose((-OUT / 2 + TW, yb, TW), (0.0, -90.0, 0.0)),
                             Pose((OUT / 2, yb, TW), (0.0, -90.0, 0.0))],
                      note="Left and right walls, between the top and bottom walls. Tabs into the back; glue."))
    parts.append(Part("face_ring", MW, face_ring_shape(),
                      poses=[Pose((-OUT / 2, -(DEPTH - TW), 0.0), (90.0, 0.0, 0.0))],
                      note=f"Walnut face ring {OUT:.0f} sq, {FACE_IN:.0f} opening. Glued on the wall fronts."))
    go = (OUT - GOLD_OUT) / 2
    parts.append(Part("keyline", MG, gold_ring_shape(),
                      poses=[Pose((-OUT / 2 + go, _y_back(HWALL - TG), go), (90.0, 0.0, 0.0))],
                      note="Gold mirror keyline ring, one piece: drops inside the walls and is glued (glue dots) "
                           "behind the face ring; 3.5 mm of gold shows inside the opening."))
    # star (stepped contour relief, one piece per step)
    d = 0.0
    for k, (s, mat) in enumerate(STAR_SCALES):
        g = star_outline(s)
        parts.append(_plan_part(f"star_{k + 1}", mat, g, d, engrave=star_seams(k),
                                note=f"Star step {k + 1} ({'birch' if mat == MB else 'walnut'}, x{s:.2f}). Glue "
                                     "centred on the step below (placement card)."))
        d += TB if mat == MB else TW
    # log cabin rounds
    for nm, mat, g, d0 in log_pieces():
        parts.append(_plan_part(nm, mat, g, d0, note="Log-cabin round: glue on (placement card)."))
    # corner: plinth, label, fold flap on a brass rod hinge
    dl = TB * PLINTH_N                                      # label rear face depth
    dlt = dl + TB                                           # label top face = flap's closed seat
    plin = fixed_corner(slots=False)
    pl = Part("plinth", MB, affinity.translate(plin, -plin.bounds[0], -plin.bounds[1]),
              poses=[plan_pose(plin, TB * i) for i in range(PLINTH_N)],
              note=f"Corner plinth x {PLINTH_N}, stacked and glued into the corner.")
    if PLINTH_N:
        parts.append(pl)
    x0, y0 = lab.bounds[:2]
    parts.append(Part("label", MB, affinity.translate(lab, -x0, -y0), engrave=affinity.translate(eng, -x0, -y0),
                      poses=[plan_pose(lab, dl)],
                      note="Birch guild label, engraved (per order). Glued on the back panel in the bottom-right "
                           "corner."))
    phi = rest_angle(dlt) if open_deg is None else open_deg
    fl = flap_shape()
    st_ = stitch_line()
    fx0, fy0 = fl.bounds[:2]
    parts.append(Part("flap", MW, affinity.translate(fl, -fx0, -fy0), engrave=affinity.translate(st_, -fx0, -fy0),
                      poses=[plan_pose(fl, dlt + TB, phi, dlt)],
                      note="Walnut corner flap face (the moving part): running stitch engraved, slot for the lug "
                           "tab. Swings open like a door on the brass rod and stops against the gold keyline."))
    fb = flap_outline()
    parts.append(Part("flap_back", MB, affinity.translate(fb, -fb.bounds[0], -fb.bounds[1]),
                      poses=[plan_pose(fb, dlt, phi, dlt)],
                      note="Pale birch flap backing (the quilt's back, seen when the corner is open): glued under "
                           "the walnut flap face, edges flush."))
    k1, k2 = knuckle_ts()
    parts.append(Part("knuckle", MW, knuckle_plate(True),
                      poses=[plate_pose(tk + TW * j, dlt) for tk in (k1, k2) for j in (0, 1)],
                      note="Fixed hinge knuckle plate x 4: glue in pairs (6.4 mm), tabs into the two slots in the "
                           "back panel beside the label; the rod is a press fit."))
    tl = lug_t()
    parts.append(Part("lug", MW, knuckle_plate(False),
                      poses=[plate_pose(tl + TW * j, dlt, phi) for j in (0, 1)],
                      note="Flap hinge lug plate x 2: glue as a pair (6.4 mm), tab into the flap's slot; the rod "
                           "turns in it (0.36 mm clearance)."))
    # components
    _, lh = fold_frame()
    rod_len = (k2 + TW) - (k1 - TW)
    rp = _axis_point(dlt)
    t0 = k2 + TW                                            # rod runs along -U (= -K_OPEN): renders close the
    a0 = [rp[i] + U_W[i] * t0 for i in range(3)]            # flap by +phi about the rod's local z
    R_rod = [[UP_W[0], N_W[0], -U_W[0]], [UP_W[1], N_W[1], -U_W[1]], [UP_W[2], N_W[2], -U_W[2]]]   # UP x N = -U
    comps = [
        Component("brass_hinge_rod", "cyl", (0.79, rod_len), "brass", [Pose(tuple(a0), _euler(R_rod))]),
        Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu", [Pose((-20.0, 0.0, OUT - 30.0))]),
    ]
    if fab(parts) > fab_max() + 1e-9:
        raise ValueError(f"parts cost ${fab(parts):.2f} > ${fab_max():.2f} budget (50% margin) -> NEEDS_REVIEW")
    return parts, comps, dict(caps=caps, stroke=ms, gap=mg, stem=st, name=norm(name), year=norm(year),
                              open_deg=phi, rod_len=rod_len)


# ------------------------------------------------------------------ cost (costing.py method, Ponoko floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        mat = sqin / 144 * costing.WASTE * sqft
        cut_in = p.shape.boundary.length / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        q = p.qty
        rows.append(dict(part=p.name, qty=q, material=p.material, mat=mat * q, cut_in=cut_in * q,
                         cut=cut_in * cut_rate * q, eng_sqin=eng_sqin * q,
                         eng=eng_sqin * costing.ENGRAVE_PER_SQIN * q, sqin=sqin * q))
    return rows


def fab(parts):
    return sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))


def fab_max(price=PRICE):
    return 0.5 * price - (price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) - (HW_COST + BOX)


def unit_cost(parts, n, price=PRICE):
    v = fab(parts)
    f = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return f + HW_COST + BOX + fee, v


def lowest_price(parts, n=10):
    for p in range(60, 400):
        c, _ = unit_cost(parts, n, p)
        if (p - c) / p >= 0.5:
            return p
    return None


TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> guild name + year -> `personalize.py --csv` writes the label file (every other part is a standard file) and the packing slip | Store automation | Anything that fails the fit / stroke / gap / deny-list / cost checks goes to NEEDS_REVIEW.csv |
| Cut + engrave all walnut, birch and gold mirror parts | Ponoko (one order) | Finished off the laser |
| Brass hinge rod (cut to length), sawtooth hanger, felt dots, glue sachet, glue dots, mailer, placement card | Hardware supplier, drop-shipped | Stock items; the placement card is generic (one print run) |
| Build the box, glue the star steps and log-cabin rounds by the card, glue the label and knuckles, slide the rod in | Customer (~45 min + glue time) | |
| Andrew touch | None in the routine flow | First article: test the rod press fit in the 1.45 mm knuckle holes |
"""


@product
def quilt_guild_star_block_folded_corner():
    parts, comps, info = build()
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    cl10, vl = unit_cost(lp, 10)
    rows = cost_rows(parts)
    npieces = sum(p.qty for p in parts)
    prod = Product(
        SLUG, "Quilt Guild Star Block Shadowbox", PRICE, "hobby",
        f"Quilt guild keepsake shadowbox, {OUT:.0f} x {OUT:.0f} x {DEPTH:.0f} mm ({OUT / 25.4:.1f} x {OUT / 25.4:.1f}"
        f" x {DEPTH / 25.4:.1f} in): an eight-point star of stepped birch and walnut in four levels over log-cabin "
        "rounds, inside one continuous gold mirror keyline and a walnut frame. The bottom-right corner is a walnut "
        f"flap that swings open like a little door on a brass hinge rod, like a turned-back quilt corner, to show the engraved guild label (\"{info['name']}\" / "
        f"\"{info['year']}\"). Stands on a shelf or hangs on the wall.",
        parts, components=comps, camera="front_3q", stand="table", lean=0.0, priority=1,
        hardware=[f"1 x 1/16 in (1.59 mm) solid brass rod, cut to {info['rod_len']:.0f} mm (flap hinge)",
                  "Self-adhesive sawtooth hanger", "5 clear felt bumper dots (4 under the bottom wall, 1 door stop)",
                  "Wood glue sachet (~5 ml)", "12 ultra-clear glue dots, 8 mm (gold keyline ring)",
                  "Printed placement card (generic, full size): star steps and log-cabin rounds in position"],
        assembly=[
            "Box: push the two top/bottom walls and the two side walls into the notches round the edge of the "
            "walnut back panel (tabs to the back), side walls between the top and bottom walls. Glue the corners "
            "and the tabs. Check it is square with the face ring laid on top (dry).",
            "Lay the placement card in the box. Glue the large birch star in the middle, points on the marks, then "
            "the walnut star, the small birch star and the small walnut star, each centred on the one below.",
            "Glue the first (birch) log-cabin round pieces in their places round the star (three corners and four "
            "sides, as on the card), then the walnut pieces centred on them.",
            "Corner: glue the engraved birch label into the bottom-right corner on the keyline marks, the long "
            "edge toward the star (it just clears the two star tips).",
            "Hinge: glue the knuckle plates together in pairs and the two lug plates together (holes lined up, a "
            "spare length of rod through them helps). Glue the knuckle pairs' tabs into the two slots in the back "
            "panel just right of the label, round ends toward the front. Glue the lug's tab into the slot in the "
            "walnut flap, stitched face up, round end over the flap's right edge. Glue the birch backing under the "
            "flap, edges flush.",
            "Lay the flap on the label (the lug sits between the knuckles) and push the brass rod down through "
            "knuckle, lug and knuckle until its ends are flush. The flap now swings open toward you like a door, "
            "stops against the gold keyline (stick the spare felt dot on the flap's face where it touches), and "
            "swings shut over the label.",
            "Stick the glue dots round the back of the gold keyline ring, drop it into the walls and press the "
            "walnut face ring on top; glue the face ring to the wall fronts. Weight it for 1 hour.",
            "Shelf: stick the felt dots under the bottom wall. Wall: stick the sawtooth hanger centred on the back, "
            "30 mm below the top edge. Indoor use only.",
        ],
        sample_text=f"{info['name']} / {info['year']}",
        personalization="Guild name (up to 16 characters in 1-3 lines of about 7-10 letters, capitals) and founding year, engraved on the birch label "
                        "under the corner flap.",
    )
    prod._hw_cost = HW_COST
    tab = "\n".join(f"| {r['part']} | {r['qty']} | {r['material']} | ${r['mat']:.2f} | {r['cut_in']:.0f} in "
                    f"${r['cut']:.2f} | {r['eng_sqin']:.2f} sq in ${r['eng']:.2f} |" for r in rows)
    prod.process_notes = (
        f"Tier: PLAQUE / SHADOWBOX made rich. Price ${PRICE} (estimate; set at Step 0 from cost to a 50% margin). "
        f"{len(parts)} distinct parts, {npieces} pieces.\n\n"
        "**Vendor split.** Ponoko only, one order: walnut (box, star steps 2 and 4, log-cabin round 2, flap, hinge "
        "knuckles and lug), birch (star steps 1 and 3, log-cabin round 1, label) and gold mirror acrylic (keyline). Walnut and "
        "mirror acrylic are Ponoko-only, so the birch goes in the same order to avoid a second minimum. Costed at "
        "costing.py's Pololu-route rates as the Ponoko proxy.\n\n"
        "**Mechanism.** One vertical 1/16 in brass rod just outside the flap's right edge is the hinge pin, in the "
        "hidden gutter between the field and the right wall (under the gold keyline). It passes through the FACES "
        "of two fixed knuckles (each 2 laminated walnut plates = 6.4 mm, tabbed into the back panel, rod pressed in "
        f"{ROD_PRESS} mm holes) and one lug on the flap (2 laminated walnut plates = 6.4 mm, tabbed into the flap, "
        f"running hole {ROD_RUN} mm = 0.36 mm clearance): three bearings, no pin in a ply edge. Stops: closed = the "
        f"flap lies on the label; open = the flap swings {info['open_deg']:.1f} deg toward the viewer and its face "
        "(felt dot) meets the gold keyline's inner edge. The open flap stands beside the label and never covers "
        "the star; the vertical pin is gravity-neutral, so the flap stays where it is left.\n\n"
        "## Parts cost (default)\n\n| Part | Qty | Material | Material | Cut | Engrave |\n|---|---|---|---|---|---|\n"
        + tab
        + f"\n\nDefault: fab ${v:.2f}, unit batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; "
          f"single ${c1:.2f} ({(PRICE - c1) / PRICE * 100:.1f}%). Long name ({linfo['name']}, "
          f"{linfo['caps']['name']} mm caps): unit ${cl10:.2f}, margin {(PRICE - cl10) / PRICE * 100:.1f}%. "
          f"EXTRAS = {EXTRAS}.\n\n" + TOUCH)
    return prod


if __name__ == "__main__":
    print(f"A {A_STAR:.2f}  M {M:.2f}  Q {Q:.2f}")
    for case in (dict(), LONG, dict(name="PIECEMAKERS", year="2001")):
        p, _, info = build(**case)
        c10, v = unit_cost(p, 10)
        print(case or "default", {k: (round(x, 2) if isinstance(x, float) else x) for k, x in info.items()})
        print(f"   fab ${v:.2f}  unit10 ${c10:.2f}  margin {(PRICE - c10) / PRICE * 100:.1f}%  lowest "
              f"{lowest_price(p)}  pieces {sum(q.qty for q in p)}")
    tot = {}
    for r in cost_rows(build()[0]):
        print(f"   {r['part']:18} {r['qty']} {r['material']:15} mat {r['mat']:5.2f} cut {r['cut_in']:6.1f} in "
              f"${r['cut']:5.2f} eng {r['eng_sqin']:.2f}")
