"""Niche kit (2026-12-24, quilt guilds): price-policy-B version of the held quilt guild star block
(held original: quilt-guild-star-block-folded-corner, MODEL_QUEUE row 126; that kit is untouched, code copied).

Design: 09_Ideabook/reshoot_b/RESHOOT_B_quilt-guild-star-block-folded-corner.md. Look target: the held concept
09_Ideabook/image_queue/out/concept/quilt-guild-star-block-folded-corner/_rejected_1798028651_main.png (newest; no
main.png exists), as changed by the B brief.

A 180 x 180 mm framed relief: an eight-point LeMoyne star in 3 stepped levels (birch / walnut / birch) with a small
gold mirror octagon at its centre, every point scored with a centre seam and its diamond seams so the points read as
pieced diamonds; the pale birch back panel is the field, scored with log-cabin strip lines in the corners and star-
echo strip lines round the star; a walnut face frame over a birch spacer frame (2 mm pale reveal line); the guild
name engraved on the bottom rail; the bottom-right corner of the field is covered by a walnut triangular flap that
swings open like a small door on a brass rod (laminated walnut knuckles on the frame's right rail) to reveal the
founding year engraved on the birch field.

Layer stack (d = mm in front of the back panel's front face; back panel d -3.0 .. 0):
  back panel birch 3 (the field; log-cabin + star-echo score lines; year engraved under the flap)   d -3.0 .. 0
  spacer frame birch 3 (opening 2H; shows as a 2 mm pale reveal)                                   d 0 .. 3.0
  face frame walnut 3.2 (opening 2H + 4; name on the bottom rail; 2 knuckle slots)                  d 3.0 .. 6.2
  star 1 birch 3 (x1.00)                                                                           d 0 .. 3.0
  star 2 walnut 3.2 (x0.64)                                                                        d 3.0 .. 6.2
  star 3 birch 3 (x0.34)                                                                           d 6.2 .. 9.2
  centre octagon gold mirror acrylic 3                                                             d 9.2 .. 12.2
  flap backing birch 3, closed                                                                     d 0 .. 3.0
  flap face walnut 3.2 (running stitch scored), closed; top flush with the face frame              d 3.0 .. 6.2
  hinge: 2 knuckles (2 laminated walnut plates each) on the face frame, 1 lug (2 plates) on the flap, rod d 9.6

World: centred on x = 0, standing on its bottom edge at z = 0, back panel rear face at y = 0, front toward -Y, mm.
Plan coords (px, py): origin at the star centre: x = px, z = 90 + py.

Score lines are Part.open_cuts, so costing.py prices them as cut length at the material's cut rate (engraving
study 2026-12-24, Assumption A: ESTIMATE, quote pending). export.py writes them as OPEN polylines on the CUT layer;
the README tells the fabricator that every open (unclosed) polyline is a score pass, not a through-cut.
"""
import math
import os
import re
import sys
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import award_plaque_common as A  # noqa: E402  (read-only reuse: measuring helpers)
import costing  # noqa: E402
import geom as G  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "quilt-guild-star-block-folded-corner-b"
ROOT_RAW = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
_ROOT = os.path.normcase(os.path.abspath(ROOT_RAW))
for _d in (os.path.join(ROOT_RAW, "06_Production_Files", SLUG), os.path.join(ROOT_RAW, "05_3D_Models", SLUG)):
    assert os.path.normcase(os.path.abspath(_d)).startswith(_ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"
# run_kits.py writes to ROOT/06_Production_Files and ROOT/05_3D_Models with ROOT = HERE/../..: check it is ours
assert os.path.normcase(os.path.abspath(os.path.join(HERE, "..", ".."))) == _ROOT, "keepsake_gen is not under ROOT"

NAME, YEAR = "CEDAR QUILTERS", "1976"                 # B brief text, exactly
LONG = dict(name="LONE STAR QUILTERS", year="2001")    # long name that still fits the rail
NAME_MAX = 20
PRICE = 135

MW, MB, MG = "walnut_3", "birch_3", "acrylic_gold_3"
TW, TB, TG = 3.2, 3.0, 3.0

# ------------------------------------------------------------------ dimensions (mm)
OUT = 180.0
H = 68.0                            # field half-size: spacer opening 136
REVEAL = 2.0                        # birch spacer shows this much inside the walnut face frame
FACE_IN = 2 * H + 2 * REVEAL        # 140: walnut face frame opening -> 20 mm rails
RAIL = (OUT - FACE_IN) / 2
A_STAR = 35.0                       # LeMoyne diamond side: star 3.414 * A = 119.5 mm across (B brief ~120)
L = 2 * H - (1 + math.sqrt(2)) * A_STAR     # corner triangle legs (fold edge through the two nearest tips)
M = H - (1 + math.sqrt(2) / 2) * A_STAR     # margin star tips -> field edge
Q = A_STAR + M                              # plain corner square
FOLD_CLR = 0.8
STAR_SCALES = ((1.00, MB), (0.64, MW), (0.34, MB))
OCT_R = 0.34 * A_STAR * 0.62                # gold octagon circumradius (inside star 3's inner vertices)
LABEL_EDGE = 3.0
NAME_CAP = 9.5
YEAR_CAP = 9.5
SCORE_W = 0.5                               # rendered width of a score line (grooves), file: single vector
MIN_STROKE, MIN_GAP, MIN_WEB, MIN_TEXT = 2.0, 1.5, 2.0, 6.0

HW_COST = 1.70   # ESTIMATE: 1/16 in brass rod cut to length 0.40, sawtooth hanger 0.15, 5 felt dots 0.25,
#                  wood glue sachet 0.30, printed placement card 0.60
BOX = 3.20       # ESTIMATE: 220 x 220 x 40 mailer + kraft fill + card
EXTRAS = (round(HW_COST + BOX, 2), "1/16 in brass hinge rod (cut), sawtooth hanger, 5 felt dots, glue sachet, "
          "printed placement card, 220 x 220 x 40 mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)       # runtime only; costing.py is not edited
MARGIN_FLOOR = 0.52

DENY = re.compile(r"\b(UNIVERSITY|COLLEGE|STATE|INSTITUTE|ACADEMY|U OF|SCHOOL|HIGH|VALOR|AQS|MQG|MODERN QUILT GUILD|"
                  r"QUILTS? OF|HANCOCK|JOANN|DISNEY|NFL|NBA|MLB|NCAA)\b")


def _u(deg):
    return math.cos(math.radians(deg)), math.sin(math.radians(deg))


def star_outline(s=1.0):
    a = A_STAR * s
    tip = 2 * a * math.cos(math.radians(22.5))
    pts = []
    for k in range(8):
        ux, uy = _u(45 * k)
        pts.append((a * ux, a * uy))
        ux, uy = _u(22.5 + 45 * k)
        pts.append((tip * ux, tip * uy))
    return Polygon(pts)


def octagon():
    return Polygon([(OCT_R * _u(22.5 + 45 * k)[0], OCT_R * _u(22.5 + 45 * k)[1]) for k in range(8)])


def corner_tri(clr=0.0):
    d = (FOLD_CLR + clr) * math.sqrt(2)
    l_ = L - d
    return Polygon([(H, -H), (H, -H + l_), (H - l_, -H)])


# ---- door hinge (copied from the held kit, moved onto the face frame's right rail):
# fold frame: B = (H, -H) (field corner), t up the right leg, s across it toward the flap (-x). The flap seats on the
# field (h = 0) and its walnut top is flush with the face frame (h = FLAP_T). The rod runs vertically above the face
# frame's right rail through two fixed knuckles (2 laminated walnut plates each, tabs through face-frame slots) and a
# lug (2 plates) glued to the flap. A heel on the lug meets the face frame's top at the open stop.
SQ2 = math.sqrt(2)
FLAP_T = TB + TW                    # 6.2
FLAP_CLR = 0.5                      # flap legs off the spacer's inner edges
AX_S, AX_H = -5.5, FLAP_T + 3.9     # rod axis (s, h)
KN_R = 3.0
KN_T = 10.0                         # knuckle centres from each end of the leg
ROD_PRESS, ROD_RUN = 1.45, 1.95
KN_DEPTH = 8.0                      # lug reach onto the flap (s)
TAB_S0, TAB_S1 = 2.0, 5.5           # lug tab s range (into the flap's slot)
FIX_S0, FIX_S1 = -7.5, -4.5         # knuckle tab s range (into the face frame's slots)
S_OFF = 10.0                        # plate profile x = s + S_OFF
PL2 = 2 * TW
HEEL_ANG = float(os.environ.get("QGB_HEEL", "122"))   # heel lobe direction (deg, from +s toward +h)
HEEL_R = 4.6
OPEN_TARGET = 85.0


def fold_frame():
    t = corner_tri()
    (bx, by), (px, py) = list(t.exterior.coords)[:2]
    return (bx, by), math.hypot(px - bx, py - by)


def fold_pt(t, s):
    (bx, by), _ = fold_frame()
    return bx - s, by + t


def fold_rect(t0, t1, s0, s1):
    return Polygon([fold_pt(t0, s0), fold_pt(t1, s0), fold_pt(t1, s1), fold_pt(t0, s1)])


def knuckle_ts():
    _, lh = fold_frame()
    return KN_T, lh - KN_T


def lug_t():
    return fold_frame()[1] * 0.42


def plate_profile(fixed=True):
    """(s, h) profile. Fixed knuckle: boss round the rod standing on the face frame (h >= FLAP_T, s <= -2.5), tab
    down through the face frame. Lug: boss + arm onto the flap's top face + heel (the open stop), tab into the flap."""
    boss = Point(AX_S, AX_H).buffer(KN_R, quad_segs=16)
    if fixed:
        body = unary_union([boss, box(AX_S - KN_R, FLAP_T, -REVEAL - 0.6, AX_H)]).convex_hull
        tab = box(FIX_S0, FLAP_T - TW, FIX_S1, FLAP_T + 0.01)
    else:
        hx, hy = _u(HEEL_ANG)
        heel = Point(AX_S + HEEL_R * hx, AX_H + HEEL_R * hy).buffer(1.4, quad_segs=12)
        body = unary_union([boss, box(FLAP_CLR, FLAP_T, KN_DEPTH, AX_H), heel]).convex_hull
        tab = box(TAB_S0, FLAP_T - TW, TAB_S1, FLAP_T + 0.01)
    hole = Point(AX_S, AX_H).buffer((ROD_PRESS if fixed else ROD_RUN) / 2, quad_segs=16)
    return unary_union([body, tab]).difference(hole)


def knuckle_plate(fixed=True):
    return affinity.translate(plate_profile(fixed), S_OFF, 0.0)


def knuckle_slots():
    """Face-frame slots (plan coords) for the knuckle tabs."""
    return [fold_rect(tk - TW - 0.15, tk + TW + 0.15, FIX_S0 - 0.15, FIX_S1 + 0.15) for tk in knuckle_ts()]


def flap_outline():
    return corner_tri().intersection(box(-H, -H + FLAP_CLR, H - FLAP_CLR, H))


def flap_shape():
    tl = lug_t()
    return flap_outline().difference(fold_rect(tl - TW - 0.15, tl + TW + 0.15, TAB_S0 - 0.15, TAB_S1 + 0.15))


# ------------------------------------------------------------------ score lines
def _lines(g):
    """Flatten any line geometry to a list of LineStrings (> 0.5 mm)."""
    if g is None or g.is_empty:
        return []
    if g.geom_type == "LineString":
        return [g] if g.length > 0.5 else []
    if g.geom_type in ("MultiLineString", "GeometryCollection"):
        out = []
        for q in g.geoms:
            out += _lines(q)
        return out
    if g.geom_type in ("Polygon", "MultiPolygon"):
        return _lines(g.boundary)
    return []


def _merge(ls):
    from shapely.ops import linemerge
    m = linemerge(MultiLineString(ls)) if ls else None
    return _lines(m)


def stitch_lines():
    """Running stitch scored 3.5 mm inside the flap's edges: 4 mm dashes, 3 mm gaps (quilt-corner detail)."""
    ring = flap_outline().buffer(-3.5, join_style=2).exterior
    keep = flap_outline().buffer(-2.0).difference(fold_rect(lug_t() - 7, lug_t() + 7, -1, KN_DEPTH + 2))
    out, s, n = [], 0.0, ring.length
    while s + 4.0 <= n:
        seg = LineString([ring.interpolate(s + k * 0.5).coords[0] for k in range(9)])
        out += _lines(seg.intersection(keep))
        s += 7.0
    return out


def star_score(k):
    """Score lines on the visible band of star level k: the 8 diamond seams (45k deg, between points) and the 8
    point centre seams (22.5 + 45k deg), each from the level above's outline out to 1.5 mm inside this level's
    edge, so each point reads as pieced diamonds."""
    s1 = STAR_SCALES[k][0]
    outer = star_outline(s1).buffer(-1.5, join_style=2)
    inner = star_outline(STAR_SCALES[k + 1][0]).buffer(0.8, join_style=2) if k + 1 < len(STAR_SCALES) \
        else octagon().buffer(0.8, join_style=2)
    band = outer.difference(inner)
    segs = []
    R = 2 * A_STAR * s1 * math.cos(math.radians(22.5)) + 2
    for j in range(16):
        ux, uy = _u(22.5 * j)
        segs.append(LineString([(0, 0), (R * ux, R * uy)]))
    for off in STRIP_OFF.get(k, ()):          # strip-piecing chevrons parallel to each point's edges
        inner_oct = Polygon([(A_STAR * s1 * _u(45 * j)[0], A_STAR * s1 * _u(45 * j)[1]) for j in range(8)])
        segs.append(star_outline(s1).buffer(-off, join_style=2).exterior.difference(inner_oct.buffer(off)))
    return _merge(_lines(unary_union(segs).intersection(band)))


STRIP_OFF = {0: (5.0,)}


def field_regions():
    star = star_outline()
    corners = []
    for name, (sx, sy) in (("tr", (1, 1)), ("tl", (-1, 1)), ("bl", (-1, -1)), ("br", (1, -1))):
        x0, x1 = sorted((sx * (H - Q), sx * H))
        y0, y1 = sorted((sy * (H - Q), sy * H))
        corners.append((name, box(x0, y0, x1, y1)))
    return star, corners


LOG_STRIP = float(os.environ.get("QGB_LOG", "6.0"))
LOG_EDGE = 1.5


def log_cabin_lines():
    """Log-cabin block scored in the three plain corner squares (the fourth corner is the flap's): nested square
    rings round the square's centre, the outer one LOG_EDGE inside the square, then every LOG_STRIP mm, and pinwheel
    seams where each strip ends (the log-cabin piecing order)."""
    star, corners = field_regions()
    out = []
    for name, sq in corners:
        if name == "br":
            continue
        cx, cy = sq.centroid.x, sq.centroid.y
        rs, r = [], Q / 2 - LOG_EDGE
        while r > 3.0:
            rs.append(r)
            r -= LOG_STRIP
        segs = [box(cx - r_, cy - r_, cx + r_, cy + r_).exterior for r_ in rs]
        for i in range(1, len(rs)):
            ro, ri = rs[i - 1], rs[i]
            for j in range(4):
                c, s_ = _u(90 * j)
                segs.append(LineString([(cx + ri * c - ri * s_, cy + ri * s_ + ri * c),
                                        (cx + ri * c - ro * s_, cy + ri * s_ + ro * c)]))
        out += _merge(_lines(unary_union(segs)))
    return out


ECHO = (5.0, 10.0)


def echo_lines():
    """Star-echo strip lines on the field round the star (outside the corner squares): the star outline offset
    5 and 10 mm (mitred), so the background reads as strips stepping out from the star as in the concept."""
    star, corners = field_regions()
    keep = box(-H + 1.5, -H + 1.5, H - 1.5, H - 1.5).difference(unary_union([sq for _, sq in corners]).buffer(1.0)) \
        .difference(corner_tri().buffer(2.0, join_style=2))
    out = []
    for e in ECHO:
        ring = star.buffer(e, join_style=2, mitre_limit=5.0).exterior
        out += _lines(ring.intersection(keep))
    return out


# ------------------------------------------------------------------ lettering (copied from the held kit)
def norm(s):
    return " ".join((s or "").upper().split())


def check_text(key, s):
    hit = DENY.search(s)
    if hit:
        raise ValueError(f"{key} contains '{hit.group(0)}': school, programme and brand names are not engraved "
                         f"-> NEEDS_REVIEW")
    return s


FONT_KEY, FONT_AXES = "sans", {"wght": 700, "wdth": 85}
TRACK = 0.6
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


def year_text(year=YEAR):
    """Year engraved on the field in the flap corner (plan coords), right-aligned / bottom-aligned with LABEL_EDGE
    margins from the field edges and the fold edge."""
    y = norm(year)
    if not re.fullmatch(r"(18|19|20)\d\d", y):
        raise ValueError(f"year '{y}' must be a four-digit year -> NEEDS_REVIEW")
    g = btext(y, YEAR_CAP)
    x0, y0, x1, y1 = g.bounds
    keep = flap_outline().buffer(-LABEL_EDGE, join_style=2)
    # place: baseline LABEL_EDGE + 0.5 above the bottom, shifted left from the right edge until it fits
    best = None
    for dv in (0.0, 0.5, 1.0):
        for k in range(0, 40):
            gx = affinity.translate(g, (H - FLAP_CLR - LABEL_EDGE - 1.0 - k * 0.5) - x1,
                                    (-H + FLAP_CLR + LABEL_EDGE + 0.5 + dv) - y0)
            if keep.contains(gx):
                best = gx
                break
        if best is not None:
            break
    if best is None:
        raise ValueError(f"year does not fit the corner at {YEAR_CAP} mm caps")
    return best


def name_text(name=NAME):
    """Guild name on the walnut face frame's bottom rail (plan coords), one line, 9.5 mm caps, centred on x = 0 and
    in the rail's height."""
    n = check_text("name", norm(name))
    if not n:
        raise ValueError("guild name is required")
    if len(n) > NAME_MAX:
        raise ValueError(f"guild name over {NAME_MAX} characters -> NEEDS_REVIEW")
    g = btext(n, NAME_CAP)
    x0, y0, x1, y1 = g.bounds
    w = x1 - x0
    avail = FACE_IN - 2 * 6.0
    if w > avail:
        raise ValueError(f"name '{n}' is {w:.0f} mm wide at {NAME_CAP} mm caps (> {avail:.0f}) -> NEEDS_REVIEW")
    yc = -OUT / 2 + RAIL / 2
    cap_mid = (0 + NAME_CAP) / 2
    return affinity.translate(g, -x0 - w / 2, yc - cap_mid)


def min_stroke(g):
    return A.min_stroke(g)


def min_gap(g):
    return A.min_gap(g)


# ------------------------------------------------------------------ frame / back shapes (own coords, plan + OUT/2)
def _to_part(g):
    return affinity.translate(g, OUT / 2, OUT / 2)


def back_shape():
    return box(0, 0, OUT, OUT)


def spacer_shape():
    return box(0, 0, OUT, OUT).difference(_to_part(box(-H, -H, H, H)))


def face_shape():
    g = box(0, 0, OUT, OUT).difference(_to_part(box(-FACE_IN / 2, -FACE_IN / 2, FACE_IN / 2, FACE_IN / 2)))
    for sl in knuckle_slots():
        g = g.difference(_to_part(sl))
    return g


def _shift_lines(ls, dx, dy):
    return [affinity.translate(l_, dx, dy) for l_ in ls]


# ------------------------------------------------------------------ poses
Z0 = OUT / 2


def _world(px, py, d):
    return [px, -(TB + d), Z0 + py]


def plan_part(name, mat, g_plan, d0, engrave=None, open_cuts=(), note=""):
    x0, y0 = g_plan.bounds[:2]
    shape = affinity.translate(g_plan, -x0, -y0)
    eng = affinity.translate(engrave, -x0, -y0) if engrave is not None else None
    oc = _shift_lines(open_cuts, -x0, -y0)
    return Part(name, mat, shape, engrave=eng, open_cuts=oc, poses=[Pose(tuple(_world(x0, y0, d0)), (90.0, 0.0, 0.0))],
                note=note)


def _mm(A_, B_):
    return [[sum(A_[i][k] * B_[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _mv(A_, v):
    return [sum(A_[i][k] * v[k] for k in range(3)) for i in range(3)]


def _axis_rot(k, ang):
    x, y, z = k
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    C = 1 - c
    return [[c + x * x * C, x * y * C - z * s_, x * z * C + y * s_],
            [y * x * C + z * s_, c + y * y * C, y * z * C - x * s_],
            [z * x * C - y * s_, z * y * C + x * s_, c + z * z * C]]


def _euler(R):
    b = math.asin(max(-1.0, min(1.0, -R[2][0])))
    a = math.atan2(R[2][1], R[2][2])
    c = math.atan2(R[1][0], R[0][0])
    return tuple(round(math.degrees(v), 6) for v in (a, b, c))


U_W = [0.0, 0.0, 1.0]
N_W = [-1.0, 0.0, 0.0]
UP_W = [0.0, -1.0, 0.0]
K_OPEN = list(U_W)
R_UPRIGHT = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]
R_PLATE = [[N_W[0], UP_W[0], U_W[0]], [N_W[1], UP_W[1], U_W[1]], [N_W[2], UP_W[2], U_W[2]]]


def _axis_point():
    px, py = fold_pt(0.0, AX_S)
    return _world(px, py, AX_H)


def _rotated(R0, loc, phi):
    if not phi:
        return Pose(tuple(loc), _euler(R0))
    Rk = _axis_rot(K_OPEN, phi)
    a = _axis_point()
    rel = [loc[i] - a[i] for i in range(3)]
    r2 = _mv(Rk, rel)
    return Pose(tuple(a[i] + r2[i] for i in range(3)), _euler(_mm(Rk, R0)))


def plate_pose(t_end, phi=0.0):
    px, py = fold_pt(t_end - TW, -S_OFF)
    return _rotated(R_PLATE, _world(px, py, 0.0), phi)


def plan_pose(g_plan, d0, phi=0.0):
    x0, y0 = g_plan.bounds[:2]
    return _rotated(R_UPRIGHT, _world(x0, y0, d0), phi)


# ------------------------------------------------------------------ open stop (2D, in the (s, h) plane)
def _rot_sh(g, phi):
    """Rotate an (s, h) geometry by phi about the rod (positive phi lifts the flap's far side toward the viewer)."""
    return affinity.rotate(g, phi, origin=(AX_S, AX_H))


def obstacles():
    """Fixed (s, h) solids round the hinge: face frame (s <= -REVEAL, h 3..6.2), spacer reveal (s <= 0, h 0..3)."""
    return unary_union([box(-40, TB, -REVEAL, FLAP_T), box(-40, 0, 0, TB)])


def flap_section():
    w = fold_frame()[1]
    return box(FLAP_CLR, 0, w, FLAP_T)


def rest_angle(clear=0.3):
    """Largest opening (deg, 0.5 steps) before the lug heel or the flap meets the frame or a fixed knuckle."""
    obs = obstacles().buffer(clear)
    kn = plate_profile(True).buffer(clear)
    lug = plate_profile(False)
    fl = flap_section()
    best, phi = 0.0, 0.5
    while phi <= 179.5:
        if _rot_sh(lug, phi).intersects(obs) or _rot_sh(fl, phi).intersects(obs) or _rot_sh(fl, phi).intersects(kn):
            break
        best = phi
        phi += 0.5
    return best


def closed_ok():
    """Closed: lug and flap clear the frame and knuckle profiles (the lug sits between the knuckles along t)."""
    return not plate_profile(False).intersects(obstacles().buffer(-0.01)) and \
        not flap_section().intersects(plate_profile(True))


# ------------------------------------------------------------------ build
def build(name=NAME, year=YEAR, open_deg=None):
    """All parts + components + info. Raises ValueError -> NEEDS_REVIEW."""
    yr = year_text(year)
    nm = name_text(name)
    for key, g in (("year", yr), ("name", nm)):
        ms, mg = A.min_stroke(g), A.min_gap(g)
        if ms < MIN_HAIR - 1e-6 or mg < MIN_RGAP - 1e-6:
            raise ValueError(f"{key} stroke {ms:.2f} / gap {mg:.2f} below the raster floor")
    st = stem_width(NAME_CAP)
    if st < MIN_STEM - 1e-6:
        raise ValueError(f"stem {st:.2f} mm < {MIN_STEM} mm")
    if corner_tri().intersects(star_outline()):
        raise ValueError("corner flap overlaps the star")
    face_in = box(-FACE_IN / 2, -FACE_IN / 2, FACE_IN / 2, FACE_IN / 2)
    if nm.intersects(face_in.buffer(4.0)):
        raise ValueError("name too close to the frame opening")
    parts = []
    o = OUT / 2
    back_lines = log_cabin_lines() + echo_lines()
    parts.append(Part("back", MB, back_shape(), engrave=_to_part(yr), open_cuts=_shift_lines(back_lines, o, o),
                      poses=[Pose((-o, 0.0, 0.0), (90.0, 0.0, 0.0))],
                      note="Birch back panel = the pale field: log-cabin and star-echo strip lines scored, the year "
                           "engraved in the bottom-right corner (per order)."))
    parts.append(Part("spacer", MB, spacer_shape(), poses=[Pose((-o, -TB, 0.0), (90.0, 0.0, 0.0))],
                      note=f"Birch spacer frame, {2 * H:.0f} opening: shows as a {REVEAL:.0f} mm pale reveal line "
                           "inside the walnut face frame."))
    parts.append(Part("face_frame", MW, face_shape(), engrave=_to_part(nm),
                      poses=[Pose((-o, -2 * TB, 0.0), (90.0, 0.0, 0.0))],
                      note=f"Walnut face frame, {FACE_IN:.0f} opening, {RAIL:.0f} mm rails: guild name engraved on "
                           "the bottom rail (per order); two slots on the right rail take the hinge knuckles."))
    d = 0.0
    for k, (s, mat) in enumerate(STAR_SCALES):
        g = star_outline(s)
        parts.append(plan_part(f"star_{k + 1}", mat, g, d, open_cuts=star_score(k),
                               note=f"Star level {k + 1} ({'birch' if mat == MB else 'walnut'}, x{s:.2f}), seams "
                                    "scored. Glue centred on the level below (placement card)."))
        d += TB if mat == MB else TW
    parts.append(plan_part("centre", MG, octagon(), d,
                           note="Gold mirror acrylic octagon, glued on the star's centre (the one light accent)."))
    # flap + hinge
    phi = rest_angle() if open_deg is None else open_deg
    fl = flap_shape()
    fx0, fy0 = fl.bounds[:2]
    parts.append(Part("flap", MW, affinity.translate(fl, -fx0, -fy0),
                      open_cuts=_shift_lines(stitch_lines(), -fx0, -fy0),
                      poses=[plan_pose(fl, TB, phi)],
                      note="Walnut corner flap face (the moving part): running stitch scored, slot for the lug tab. "
                           "Swings open like a door on the brass rod."))
    fb = flap_outline()
    parts.append(Part("flap_back", MB, affinity.translate(fb, -fb.bounds[0], -fb.bounds[1]),
                      poses=[plan_pose(fb, 0.0, phi)],
                      note="Pale birch flap backing (the quilt's back, seen when the corner is open): glued under "
                           "the walnut flap face, edges flush."))
    k1, k2 = knuckle_ts()
    parts.append(Part("knuckle", MW, knuckle_plate(True),
                      poses=[plate_pose(tk + TW * j) for tk in (k1, k2) for j in (0, 1)],
                      note="Fixed hinge knuckle plate x 4: glue in pairs (6.4 mm), tabs into the two slots in the "
                           "face frame's right rail; the rod is a press fit."))
    tl = lug_t()
    parts.append(Part("lug", MW, knuckle_plate(False),
                      poses=[plate_pose(tl + TW * j, phi) for j in (0, 1)],
                      note="Flap hinge lug plate x 2: glue as a pair (6.4 mm), tab into the flap's slot; the rod "
                           "turns in it (0.25 mm clearance); its heel is the open stop on the face frame."))
    rod_len = (k2 + TW) - (k1 - TW)
    rp = _axis_point()
    t0 = k2 + TW
    a0 = [rp[i] + U_W[i] * t0 for i in range(3)]
    R_rod = [[UP_W[0], N_W[0], -U_W[0]], [UP_W[1], N_W[1], -U_W[1]], [UP_W[2], N_W[2], -U_W[2]]]
    comps = [
        Component("brass_hinge_rod", "cyl", (0.79, rod_len), "brass", [Pose(tuple(a0), _euler(R_rod))]),
        Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu", [Pose((-20.0, 0.0, OUT - 25.0))]),
    ]
    if fab(parts) > fab_max() + 1e-9:
        raise ValueError(f"parts cost ${fab(parts):.2f} > ${fab_max():.2f} budget (52% margin) -> NEEDS_REVIEW")
    return parts, comps, dict(name=norm(name), year=norm(year), open_deg=phi, rod_len=rod_len, stem=st,
                              stroke=min(A.min_stroke(yr), A.min_stroke(nm)), gap=min(A.min_gap(yr), A.min_gap(nm)),
                              name_w=nm.bounds[2] - nm.bounds[0], year_w=yr.bounds[2] - yr.bounds[0])


# ------------------------------------------------------------------ cost (costing.py method incl. open cuts)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        mat = sqin / 144 * costing.WASTE * sqft
        cut_in = p.shape.boundary.length / 25.4
        score_in = sum(l_.length for l_ in p.open_cuts) / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        q = p.qty
        rows.append(dict(part=p.name, qty=q, material=p.material, mat=mat * q, cut_in=cut_in * q,
                         cut=cut_in * cut_rate * q, score_in=score_in * q, score=score_in * cut_rate * q,
                         eng_sqin=eng_sqin * q, eng=eng_sqin * costing.ENGRAVE_PER_SQIN * q, sqin=sqin * q))
    return rows


def fab(parts):
    return sum(r["mat"] + r["cut"] + r["score"] + r["eng"] for r in cost_rows(parts))


def fab_max(price=PRICE):
    return (1 - MARGIN_FLOOR) * price - (price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) - EXTRAS[0]


def unit_cost(parts, n, price=PRICE):
    v = fab(parts)
    mats = {p.material for p in parts}
    floor = costing.ROUTE_MIN["Pololu"] + costing.ROUTE_MIN_EXTRA_MAT["Pololu"] * (len(mats) - 1)
    f = max(v * n, floor) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return f + EXTRAS[0] + fee, v


def lowest_price(parts, n=10, margin=MARGIN_FLOOR):
    for p in range(40, 400):
        c, _ = unit_cost(parts, n, p)
        if (p - c) / p >= margin:
            return p
    return None


TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> guild name + year -> `personalize.py --csv` writes the face frame (name) and back panel (year) files; every other part is a standard file | Store automation | Anything that fails the fit / stroke / gap / deny-list / cost checks goes to NEEDS_REVIEW.csv |
| Cut, score and engrave the birch, walnut and gold mirror parts | Ponoko (one order) | Open (unclosed) polylines on the CUT layer are SCORE passes (light vector, not through); finished off the laser |
| Brass rod (cut to length), sawtooth hanger, felt dots, glue sachet, mailer, placement card | Hardware supplier, drop-shipped | Stock items; the placement card is generic |
| Glue the frame pair to the back, the star levels and octagon by the card, the knuckles and lug, slide the rod in | Customer (~30 min + glue time) | |
| Andrew touch | None in the routine flow | First article: test the score depth on birch and walnut, and the rod press fit in the 1.45 mm knuckle holes |
"""


@product
def quilt_guild_star_block_folded_corner_b():
    parts, comps, info = build()
    c10, v = unit_cost(parts, 10)
    c3, _ = unit_cost(parts, 3)
    c1, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    cl10, _ = unit_cost(lp, 10)
    rows = cost_rows(parts)
    npieces = sum(p.qty for p in parts)
    prod = Product(
        SLUG, "Quilt Guild Star Block (framed)", PRICE, "hobby",
        f"Quilt guild keepsake, a framed quilt-block relief {OUT:.0f} x {OUT:.0f} x 15 mm ({OUT / 25.4:.1f} x "
        f"{OUT / 25.4:.1f} x 0.6 in): an eight-point star in three stepped levels of birch and walnut with a gold "
        "mirror centre, scored seams on every point, a pale birch field scored with log-cabin strips, and a walnut "
        "frame over a pale birch reveal with the guild name on the bottom rail. The bottom-right corner is a walnut "
        "flap that swings open like a little door on a brass rod, like a turned-back quilt corner, to show the "
        f"founding year (\"{info['name']}\" / \"{info['year']}\"). Stands on a shelf or hangs on the wall.",
        parts, components=comps, camera="front_3q", stand="table", lean=0.0, priority=1,
        hardware=[f"1 x 1/16 in (1.59 mm) solid brass rod, cut to {info['rod_len']:.0f} mm (flap hinge)",
                  "Self-adhesive sawtooth hanger", "5 clear felt bumper dots (4 under the bottom edge, 1 spare)",
                  "Wood glue sachet (~5 ml)",
                  "Printed placement card (generic, full size): star levels and octagon in position"],
        assembly=[
            "Frame: glue the birch spacer frame on the birch back panel, edges flush, then the walnut face frame on "
            "the spacer (name along the bottom, the two small slots on the right). An even 2 mm pale reveal shows "
            "inside the walnut. Weight it for 30 minutes.",
            "Lay the placement card in the opening. Glue the large birch star in the middle, points on the marks "
            "(two tips just clear the scored corner with the year), then the walnut star and the small birch star, "
            "each centred on the one below, and the gold octagon in the centre.",
            "Hinge: glue the knuckle plates together in pairs and the two lug plates together (holes lined up; a "
            "spare length of rod through them helps). Glue the knuckle pairs' tabs into the two slots in the face "
            "frame's right rail, round ends up. Glue the birch backing under the walnut flap, edges flush, then the "
            "lug's tab into the flap's slot, round end over the flap's right edge.",
            "Lay the flap in the bottom-right corner over the year (the lug sits between the knuckles) and push the "
            "brass rod down through knuckle, lug and knuckle until its ends are flush. The flap swings open toward "
            "you like a door until the lug's heel rests on the frame, and swings shut flush with the frame.",
            "Shelf: stick the felt dots under the bottom edge. Wall: stick the sawtooth hanger centred on the back, "
            "25 mm below the top edge. Indoor use only.",
        ],
        sample_text=f"{info['name']} / {info['year']}",
        personalization="Guild name (up to 20 characters on one line, capitals) on the walnut frame's bottom rail, "
                        "and the founding year, engraved on the birch field under the corner flap.",
    )
    prod._hw_cost = HW_COST
    tab = "\n".join(f"| {r['part']} | {r['qty']} | {r['material']} | ${r['mat']:.2f} | {r['cut_in']:.0f} in "
                    f"${r['cut']:.2f} | {r['score_in']:.0f} in ${r['score']:.2f} | {r['eng_sqin']:.2f} sq in "
                    f"${r['eng']:.2f} |" for r in rows)
    prod.process_notes = (
        f"Tier: PLAQUE / SHADOWBOX made rich, price policy B (1.5x the $90 band top). Price ${PRICE} (ESTIMATE, "
        f"quote pending: placeholder rates, score lines priced at the cut rate). {len(parts)} distinct parts, "
        f"{npieces} pieces.\n\n"
        "**Score lines.** Every OPEN (unclosed) polyline on the CUT layer is a SCORE pass: a light vector line, "
        "not a through-cut (star seams, log-cabin and star-echo strips on the back panel, flap running stitch). "
        "Closed polylines are through-cuts.\n\n"
        "**Vendor split.** Ponoko only, one order: birch (back, spacer, stars 1 and 3, flap backing), walnut (face "
        "frame, star 2, flap, knuckles, lug) and gold mirror acrylic (centre octagon). Costed at costing.py's "
        "Pololu-route rates as the Ponoko proxy.\n\n"
        "**Mechanism.** One vertical 1/16 in brass rod above the face frame's right rail is the hinge pin. It passes "
        f"through the FACES of two fixed knuckles (2 laminated walnut plates = 6.4 mm each, tabs through face-frame "
        f"slots, rod pressed in {ROD_PRESS} mm holes) and one lug glued on the flap (2 plates = 6.4 mm, running hole "
        f"{ROD_RUN} mm): three bearings, no pin in a ply edge. Stops: closed = the flap lies on the field, its top "
        f"flush with the frame; open = {info['open_deg']:.1f} deg, the lug's heel meets the face frame's top. The "
        "open flap stands beside the corner and never covers the star; the vertical pin is gravity-neutral.\n\n"
        "## Parts cost (default)\n\n| Part | Qty | Material | Material | Cut | Score | Engrave |\n"
        "|---|---|---|---|---|---|---|\n" + tab
        + f"\n\nDefault: fab ${v:.2f}, unit batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; "
          f"batch 3 ${c3:.2f} ({(PRICE - c3) / PRICE * 100:.1f}%); single ${c1:.2f} "
          f"({(PRICE - c1) / PRICE * 100:.1f}%). Long name ({linfo['name']}): unit ${cl10:.2f}, margin "
          f"{(PRICE - cl10) / PRICE * 100:.1f}%. EXTRAS = {EXTRAS}.\n\n" + TOUCH)
    return prod


if __name__ == "__main__":
    print(f"A {A_STAR:.2f}  L {L:.2f}  M {M:.2f}  Q {Q:.2f}  rail {RAIL:.1f}  oct {OCT_R:.2f}  closed_ok "
          f"{closed_ok()}  rest {rest_angle()}")
    for case in (dict(), LONG):
        p, _, info = build(**case)
        c10, v = unit_cost(p, 10)
        c3, _ = unit_cost(p, 3)
        print(case or "default", {k: (round(x, 2) if isinstance(x, float) else x) for k, x in info.items()})
        print(f"   fab ${v:.2f}  unit10 ${c10:.2f} ({(PRICE - c10) / PRICE * 100:.1f}%)  unit3 ${c3:.2f} "
              f"({(PRICE - c3) / PRICE * 100:.1f}%)  lowest@52% {lowest_price(p)}  pieces {sum(q.qty for q in p)}")
    for r in cost_rows(build()[0]):
        print(f"   {r['part']:12} {r['qty']} {r['material']:15} mat {r['mat']:5.2f} cut {r['cut_in']:5.1f}in "
              f"${r['cut']:5.2f} score {r['score_in']:5.1f}in ${r['score']:5.2f} eng {r['eng_sqin']:.2f}")
