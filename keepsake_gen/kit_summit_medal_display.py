"""summit-medal-display "Summit" (anchor-class rebuild; merges medal-hanger, race-medal-bib-pr-hanger,
academic-medal-hanger and the two step-challenge-route peg boards, REBUILD_PLAN.md section 12; process
anchor_build_brief_1224.md). Built new 12-26; copies techniques (not files) from our-place-diorama and chess-victory
and edits nothing shared. The five source kits are untouched.

THE MOMENT: a runner crests the summit of a dark walnut mountain, arms pumping, one foot on the summit cairn, under a
finish arch that rises from the peak. The arch's long arms reach out over the valleys and carry the runner's REAL
medals (the buyer's own) on their ribbons. Below, a pale trail winds up the mountain; two smaller runners climb it,
and brass flag pegs mark the races that got them here (distance and year on each flag).

THE HERO PLATE (solid walnut 6.4 mm, one piece): the mountain massif with its summit, the summit arch (two legs and
a crown rising from the peak) and the two arms. The arms' top edges carry four flat-bottomed ribbon saddles. A medal's
ribbon is draped over a saddle (strands down the front and back faces of the arm), so every medal hangs in the arm's
plane, facing the viewer, above the mountain's crest and clear of the arch legs (medal_check()).
  * satin opal white cast acrylic snowcap on the peak (glued on the walnut face; through-coloured, not engraved);
  * a raised birch trail strip winding up the walnut face from behind the foothills to the snowline;
  * the summit cairn (solid walnut 3.2) and the TOPPER runner (birch body + walnut singlet-and-shorts layer) on it;
  * two small layered runners (birch body + walnut kit) on the trail.
FOOTHILLS (birch 3 mm) in front, low, curving down into the deck at both ends; a pale engraved path on them.
FLAGS: three birch flags with distance and year engraved (9.5 mm caps) on 1/8 in brass poles planted through the deck
into the plinth between the foothills and the massif: they rise out of the foothills along the trail.
BASE: one solid-walnut plinth layer with a birch deck inset 5 mm (the step), as the truck anchor's base; the name and
the PR line are engraved on the deck's front margin (11 and 9.5 mm caps, Fraunces Medium).

WORLD: X right, Y back (viewer at -Y), Z up, mm. Desk at z = 0.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "summit-medal-display"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
# Solid hardwood wherever a dark edge shows (walnut ply would show pale core plies on every cut edge: gate line 2).
# Rates as our-place-diorama (walnut ply rate + 40 %), set at runtime only; costing.py is never edited.
MATERIALS.setdefault("walnut_solid_6", dict(t=6.4, label='Solid black walnut 1/4" (6.4 mm), S2S, not ply',
                                            render="walnut", laser=True))
costing.RATES.setdefault("walnut_solid_6", ("Pololu", 14.0, 0.25, "ESTIMATE (solid hardwood 1/4 in: walnut ply "
                                            "$10/sqft + 40 %; cut as 6 mm hardwood; set at runtime)", "estimate"))
MATERIALS.setdefault("walnut_solid_3", dict(t=3.2, label='Solid black walnut 1/8" (3.2 mm), S2S, not ply',
                                            render="walnut", laser=True))
costing.RATES.setdefault("walnut_solid_3", ("Pololu", 11.0, 0.15, "ESTIMATE (solid hardwood 1/8 in: walnut ply "
                                            "$8/sqft + 40 %; set at runtime)", "estimate"))
# Baltic birch 3 mm: all-birch plies, so every cut edge is birch (thin glue lines): costing.py RATES birch_3 (VERIFIED)
MATERIALS.setdefault("acrylic_opal_3", dict(
    t=3.0, label="Cast acrylic, satin opal white 3 mm (satin both sides; through-coloured)", render="acrylic_frost",
    laser=True))
costing.RATES.setdefault("acrylic_opal_3", ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm; "
                                            "set at runtime)", "ponoko"))

W6, W3, B3, OP = "walnut_solid_6", "walnut_solid_3", "birch_3", "acrylic_opal_3"
tW6, tW3, tB, tA = 6.4, 3.2, 3.0, 3.0

# ------------------------------------------------------------------ text (personalization)
NAME = "Jordan Ellis"
PR_LINE = "Marathon PR 3:41:52"
FLAGS = [("5K", "2019"), ("13.1", "2022"), ("26.2", "2024")]
FONT = "fraunces_medium"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
NAME_CAP, PR_CAP, FLAG_CAP = 13.0, 9.5, 9.5        # rule 14: every line >= 9.5 mm caps, never shrunk
PRICE = 291          # summit_medal_display_cost.py (midcheck 2): lowest whole $ with >= 52 % at batch 10


# ------------------------------------------------------------------ geometry helpers (copied from our-place)
def smooth(g, r=1.0):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def catmull(pts, n=8):
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3_ = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3_) for j in range(len(p1))))
    out.append(tuple(pts[-1]))
    return out


def limb(ctrl, n=8):
    """A tapered limb: hull-chained circles along a smooth spine [(x, z, half-width)]."""
    pts = catmull(ctrl, n) if len(ctrl) > 2 else ctrl
    hulls = []
    for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
        hulls.append(MultiPoint(list(Point(x0, y0).buffer(r0, 16).exterior.coords) +
                                list(Point(x1, y1).buffer(r1, 16).exterior.coords)).convex_hull)
    return unary_union(hulls)


def score(pts, w=0.45, n=6):
    return LineString(catmull(pts, n) if len(pts) > 2 else pts).buffer(w / 2, quad_segs=4)


def hash01(*a):
    v = math.sin(sum((i + 1) * 12.9898 * x for i, x in enumerate(a)) + 78.233) * 43758.5453
    return v - math.floor(v)


def rrect(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r).buffer(r, quad_segs=16)


def vpose(cx, cy, z0, t):
    """Upright plate in the XZ plane (local x = world x, local y = height), mid-plane at world y = cy; the engraved
    (top) face looks at the viewer (-Y). Blender XYZ (90, 0, 0)."""
    return Pose((cx, cy + t / 2, z0), (90.0, 0.0, 0.0))


def interp(x, table):
    if x <= table[0][0]:
        return table[0][1]
    for (x0, v0), (x1, v1) in zip(table, table[1:]):
        if x <= x1:
            return v0 + (v1 - v0) * (x - x0) / (x1 - x0)
    return table[-1][1]


def taper(x, x0, x1, L=24.0):
    def ss(t):
        t = max(0.0, min(1.0, t))
        return t * t * (3 - 2 * t)
    return ss((x - x0) / L) * ss((x1 - x) / L)


def crest(ctrl, jitter=0.0, seed=1.0, L=24.0):
    """[(x, h)] along a ridge (straight runs with a little rock jitter), curving down into the deck at both ends."""
    x0, x1 = ctrl[0][0], ctrl[-1][0]
    cr = []
    for (xa, ha), (xb, hb) in zip(ctrl, ctrl[1:]):
        m = max(2, int(abs(xb - xa) / 3.0))
        for k in range(m):
            u = k / m
            j = jitter * (hash01(xa + k, seed) - 0.5) * 2 if 0 < k < m else 0.0
            cr.append((xa + (xb - xa) * u, ha + (hb - ha) * u + j))
    cr.append(ctrl[-1])
    return [(x0, 0.0)] + [(x, max(0.0, h) * taper(x, x0, x1, L)) for x, h in cr[1:-1]] + [(x1, 0.0)]


def profile(cr):
    return Polygon([(cr[0][0], 0.0)] + cr + [(cr[-1][0], 0.0)]).buffer(0)


# ------------------------------------------------------------------ layout (round 2)
PX = 126.0                           # walnut plinth half-width (252)
PY0, PY1 = -80.0, 48.0               # plinth front / back edge (128 deep; the planes sit toward the back)
DI = 5.0                             # birch deck inset (the step)
Z_DECK = tW6                         # deck on the plinth
Z_TOP = Z_DECK + tB                  # deck top: every upright stands here
TAB_D = tB + tW6                     # massif tabs pass through the deck and the plinth (through-mortises)
TAB_W, ROOT_R = 24.0, 3.0            # tab width; root radius (the deck mortise is widened by ROOT_R each side)
Y_H = 16.0                           # MASSIF plane (vertical grain): faces 12.8 .. 19.2
Y_A = Y_H + tW6                      # ARMS plane (horizontal grain), glued on the back of the arch: 19.2 .. 25.6
Y_M = -1.0                           # MID RIDGE plane (walnut 3.2): -2.6 .. 0.6
Y_F = -9.0                           # flag poles: in front of the mid ridge
Y_R = -17.0                          # FOOTHILLS plane (birch 3): -18.5 .. -15.5
S_M = 145.0 / 172.0                  # round 2: the massif is lowered (summit 145) so the topper fits under the arch

# massif crest (u, h above the deck top)
M_CTRL = [(u, h * S_M) for u, h in [
    (-102, 0), (-94, 20), (-86, 42), (-78, 62), (-70, 84), (-62, 100), (-54, 110), (-46, 116), (-38, 130),
    (-30, 144), (-20, 154), (-10, 163), (0, 172), (8, 164), (16, 157), (24, 149), (32, 139), (42, 127),
    (52, 116), (60, 106), (68, 94), (76, 76), (84, 56), (92, 34), (98, 16), (102, 0)]]
R_CTRL = [(-122, 0), (-110, 14), (-98, 26), (-86, 34), (-74, 38), (-62, 31), (-50, 25), (-38, 29), (-24, 23),
          (-10, 19), (4, 21), (18, 27), (32, 31), (46, 26), (60, 33), (74, 38), (88, 30), (102, 22), (114, 12),
          (122, 0)]
# mid ridge: low on the left (the trail and the two runners stay in view), a walnut spur rising on the right
MR_CTRL = [(-114, 0), (-100, 9), (-84, 14), (-64, 12), (-44, 16), (-26, 20), (-8, 27), (8, 38), (22, 51),
           (36, 63), (48, 72), (58, 69), (68, 61), (80, 67), (92, 57), (104, 40), (114, 22), (122, 0)]

# summit arch (in the massif piece): legs 14 mm wide (vertical grain), elliptical crown
ARCH_C = 200.0
ARCH_IN = (28.0, 58.0)               # opening: half-width 28, apex 256 (clears the topper's raised fists)
ARCH_OUT = (42.0, 72.0)              # outer: legs 14 wide, crown apex 270
LEG_FILLET = 10.0                    # r10 where the legs meet the massif
BAND_Z = 166.0                       # the arms piece covers the arch ring from here up (glue land)

# arms (separate horizontal-grain piece): ridgelines sweeping up from the arch's shoulders
SADDLE_W, SADDLE_D = 36.0, 8.0       # ribbons up to ~34 mm wide; 8 mm deep, level floor
KEEP_W, KEEP_H, KEEP_TOP = 32.0, 4.0, 6.0    # keeper slot (folded ribbon) under each saddle, 6 mm below the floor
ARM_UNDER = 17.0                     # arm depth below each saddle floor (6 web + 4 slot + 7 web)
U_IN, U_OUT = 98.0, 170.0            # saddle centres
F_IN, F_OUT = 248.0, 262.0           # saddle floors (h above the deck top)
ARM_H = ARM_UNDER
# display medals (the buyer's own): saddle u, diameter, centre height (100-110 mm medals; inner high, outer low)
MEDALS = [(-U_OUT, 104.0, 78.0, "bronze"), (-U_IN, 100.0, 165.0, "gold"), (U_IN, 102.0, 165.0, "silver"),
          (U_OUT, 106.0, 80.0, "gold")]
RIBBON_W = 32.0
SADDLES = [-U_OUT, -U_IN, U_IN, U_OUT]


def saddle_floor(c):
    return F_IN if abs(abs(c) - U_IN) < 1 else F_OUT


def arm_top(u):
    """Saddle floor + SADDLE_D at the saddle lips (kept for the studio's tables)."""
    return saddle_floor(u) + SADDLE_D


# one side (u >= 0): ridge top and soffit control points; mirrored for the left arm
_LI, _LO = F_IN + SADDLE_D, F_OUT + SADDLE_D
ARM_TOP_CTRL = [(28, 230), (38, 237), (50, 247), (62, 256), (70, 259), (76, 256), (U_IN - 18, _LI),
                (U_IN, _LI - 2), (U_IN + 18, _LI), (124, 260), (134, 268), (142, 272), (148, 270),
                (U_OUT - 18, _LO), (U_OUT, _LO - 2), (U_OUT + 18, _LO), (195, 274), (202, 278), (208, 276),
                (213, 271), (215, 262)]
ARM_BOT_CTRL = [(215, 262), (212, 255), (204, 250), (190, F_OUT - ARM_UNDER), (U_OUT, F_OUT - ARM_UNDER), (U_OUT - 18, F_OUT - ARM_UNDER),
                (150, 240), (128, 233), (U_IN + 18, F_IN - ARM_UNDER), (U_IN, F_IN - ARM_UNDER), (U_IN - 18, F_IN - ARM_UNDER - 1),
                (82, F_IN - ARM_UNDER - 2), (68, 222), (56, 208), (48, 194), (43, 181), (36, BAND_Z), (28, BAND_Z)]


def massif_shape():
    cr = crest(M_CTRL, jitter=0.8, seed=5.0, L=18.0)
    return profile(cr), cr


def arch_shapes():
    out = unary_union([box(-ARCH_OUT[0], 60.0, ARCH_OUT[0], ARCH_C),
                       G.ellipse(0, ARCH_C, ARCH_OUT[0], ARCH_OUT[1], 128)])
    inn = unary_union([box(-ARCH_IN[0], -10.0, ARCH_IN[0], ARCH_C),
                       G.ellipse(0, ARCH_C, ARCH_IN[0], ARCH_IN[1], 128)])
    return out, inn


def root_tabs(g, us, depth, w=TAB_W, r=ROOT_R):
    """Add tabs (w wide, depth down from z = 0) with radiused roots (r) and softened tips to an upright plate."""
    tabs = unary_union([box(u - w / 2, -depth, u + w / 2, 0.5).buffer(-1.0).buffer(1.0) for u in us])
    tabs = unary_union([tabs, unary_union([box(u - w / 2, -1.0, u + w / 2, 0.5) for u in us])])
    g2 = unary_union([g, tabs])
    fil = g2.buffer(r, quad_segs=16).buffer(-r, quad_segs=16).difference(g2).intersection(
        box(-400, -r - 0.5, 400, 0.0))
    g3 = largest(unary_union([g2, fil]).buffer(0.05, quad_segs=4).buffer(-0.05, quad_segs=4))
    return g3.simplify(0.02, preserve_topology=True)


MASSIF_TABS = (-62.0, 0.0, 62.0)
MID_TABS = (30.0, 88.0)
RANGE_TABS = (-84.0, 84.0)


def massif_piece():
    """Mountain + full summit arch, one vertical-grain walnut piece. Legs 14 wide, r10 fillets at the massif."""
    m, cr = massif_shape()
    out, inn = arch_shapes()
    g = unary_union([m, out]).buffer(LEG_FILLET, quad_segs=16).buffer(-LEG_FILLET, quad_segs=16)
    g = g.intersection(box(-400, 0.0, 400, 400))
    g = g.difference(inn.difference(m))
    g = g.buffer(8.0, quad_segs=16).buffer(-8.0, quad_segs=16)          # r8 where the legs' inner edges meet the crest
    g = smooth(g, 0.8)
    return root_tabs(g, MASSIF_TABS, TAB_D), m, cr


def _side(ctrl, jitter, seed):
    pts = catmull(ctrl, 6)
    out = []
    for k, (x, z) in enumerate(pts):
        j = jitter * (hash01(k, seed) - 0.5) * 2 if 0 < k < len(pts) - 1 else 0.0
        out.append((x, z + j))
    return out


def arms_piece():
    """Horizontal-grain walnut: the arch-ring glue band (hidden behind the arch) + two ridgeline arms with level
    saddles and keeper slots. Returns (shape, saddles, keepers)."""
    out, inn = arch_shapes()
    band = out.buffer(-1.0).intersection(box(-60, BAND_Z, 60, 400))
    top = _side(ARM_TOP_CTRL, 0.7, 11.0)
    bot = _side(ARM_BOT_CTRL, 0.0, 0.0)
    right = Polygon(top + bot).buffer(0)
    left = affinity.scale(right, -1, 1, origin=(0, 0))
    g = unary_union([band, right, left])
    g = g.buffer(10.0, quad_segs=16).buffer(-10.0, quad_segs=16)       # r10 where the arms leave the ring
    g = g.difference(inn.buffer(1.0))
    g = smooth(g, 0.8)
    sad, keep = [], []
    for c in SADDLES:
        f = saddle_floor(c)
        sad.append(rrect(c - SADDLE_W / 2, f, c + SADDLE_W / 2, f + 40, 2.0))
        keep.append(rrect(c - KEEP_W / 2, f - KEEP_TOP - KEEP_H, c + KEEP_W / 2, f - KEEP_TOP, 1.9))
    sad, keep = unary_union(sad), unary_union(keep)
    return largest(g.difference(sad).difference(keep)), sad, keep


def arm_soffit(u):
    a, _, _ = arms_piece()
    seg = LineString([(u, 0), (u, 400)]).intersection(a)
    return min(p[1] for g in getattr(seg, "geoms", [seg]) for p in g.coords)


def snowcap(m, cr):
    line = []
    n = 120
    for k in range(n + 1):
        u = -66 + 132 * k / n
        h = (128.0 - 0.30 * abs(u) + 5.0 * math.sin(u / 4.6 + 0.6) + 3.0 * hash01(k, 3.0)) * S_M
        for uc, depth, w in [(-48, 18, 4.5), (-30, 30, 4.0), (-12, 16, 3.0), (6, 26, 3.5), (24, 20, 3.0),
                             (44, 24, 4.0)]:
            if abs(u - uc) < w:
                h -= depth * S_M * (1 - (abs(u - uc) / w) ** 2)
        line.append((u, h))
    poly = Polygon(line + [(66, 300), (-66, 300)]).buffer(0)
    s = m.buffer(-0.6).intersection(poly)
    return largest(smooth(s, 0.7))


def aretes(m, snow):
    lines = [[(-30, 100), (-36, 82), (-46, 62), (-58, 44)], [(6, 104), (10, 84), (18, 66), (28, 50)],
             [(44, 102), (52, 84), (62, 66), (70, 50)], [(-48, 96), (-60, 80), (-70, 62)]]
    g = unary_union([score([(x, y * S_M) for x, y in l], 0.7) for l in lines])
    return g.intersection(m.buffer(-2.0)).difference(snow.buffer(1.0))


def trail_strip():
    ctrl = [(-74, 22), (-56, 34), (-36, 44), (-16, 52), (2, 60), (12, 68), (6, 76), (-10, 82), (-24, 90), (-26, 98),
            (-16, 104), (-6, 110)]
    pts = catmull([(x, y * S_M) for x, y in ctrl], 10)
    return LineString(pts).buffer(2.4, quad_segs=6, cap_style="round"), pts


# ------------------------------------------------------------------ runners
def runner_design(H, facing=1, stride=1.0, minw=1.6, pose="climb"):
    """Layered side-view trail runner, H mm tall (feet at 0), facing +x. pose: climb | reach_back (turns and offers a
    hand down the trail) | reach_up (reaches forward and up for it). Body (birch), kit (walnut), engrave."""
    k = H / 100.0

    def w(r):
        return max(r * k, minw)

    hx = 4.5 if pose == "reach_back" else 7.0
    head = Point(hx * k, 90 * k).buffer(max(7.2 * k, 2.2), 24)
    neck = limb([(4 * k, 80 * k, w(2.6)), ((hx - 0.5) * k, 86 * k, w(2.6))])
    torso = Polygon([(-6.5 * k, 79 * k), (2 * k, 83 * k), (9 * k, 80 * k), (6.5 * k, 62 * k), (3.5 * k, 50 * k),
                     (-8.5 * k, 50 * k), (-8 * k, 64 * k)]).buffer(1.0 * k).buffer(-0.5 * k)
    s = stride
    arm_f = limb([(5 * k, 78 * k, w(3.4)), (15 * k, 66 * k, w(3.0)), (24 * k, 76 * k, w(2.6)), (26 * k, 80 * k, w(2.6))])
    arm_b = limb([(-2 * k, 78 * k, w(3.4)), (-13 * k, 68 * k, w(3.0)), (-20 * k, 58 * k, w(2.6)),
                  (-19 * k, 54 * k, w(2.6))])
    hand = None
    if pose == "reach_back":
        arm_b = limb([(-2 * k, 78 * k, w(3.4)), (-14 * k, 72 * k, w(3.0)), (-26 * k, 66 * k, w(2.7)),
                      (-30 * k, 64.5 * k, w(2.7))])
        hand = Point(-32 * k, 64 * k).buffer(w(3.4), 16)
    elif pose == "reach_up":
        arm_f = limb([(5 * k, 78 * k, w(3.4)), (14 * k, 86 * k, w(3.0)), (23 * k, 94 * k, w(2.7)),
                      (26 * k, 97 * k, w(2.7))])
        hand = Point(27.5 * k, 98.5 * k).buffer(w(3.4), 16)
    leg_f = limb([(-1 * k, 52 * k, w(6.0)), ((10 + 6 * s) * k, 36 * k, w(4.6)), ((5 + 2 * s) * k, 16 * k, w(3.4)),
                  (2 * k, 4 * k, w(3.0))])
    foot_f = Polygon([(-3 * k, 0), (14 * k, 0), (15 * k, 3 * k), (8 * k, 6.5 * k), (-1 * k, 7 * k)]).buffer(0.8 * k)
    leg_b = limb([(-4 * k, 52 * k, w(6.0)), ((-12 - 4 * s) * k, 34 * k, w(4.4)), ((-26 - 6 * s) * k, (28 + 6 * s) * k, w(3.2)),
                  ((-32 - 6 * s) * k, (34 + 6 * s) * k, w(3.0))])
    foot_b = affinity.rotate(Polygon([(-6 * k, -2.5 * k), (8 * k, -2.5 * k), (8 * k, 3 * k), (-6 * k, 3 * k)]).buffer(1.2 * k),
                             55, origin=(0, 0))
    foot_b = affinity.translate(foot_b, (-33 - 6 * s) * k, (36 + 6 * s) * k)
    body = unary_union([head, neck, torso, arm_f, arm_b, leg_f, foot_f, leg_b, foot_b] + ([hand] if hand else []))
    body = body.buffer(0.4 * k).buffer(-0.4 * k)
    arms = unary_union([arm_f, arm_b])
    singlet = torso.buffer(0.3 * k).difference(arm_f.buffer(0.4 * k)).intersection(body.buffer(-0.35))
    shorts = unary_union([leg_f, leg_b]).intersection(box(-30 * k, 38 * k, 30 * k, 54 * k))
    shorts = unary_union([shorts, box(-8.5 * k, 46 * k, 4.5 * k, 54 * k)]).intersection(body.buffer(-0.35))
    kit = largest(unary_union([singlet, shorts]).buffer(0.25 * k).buffer(-0.25 * k))
    kit = largest(kit.difference(arms.buffer(0.35)))
    ear_x = (hx - 4.2) * k if pose == "reach_back" else 5.2 * k        # looking back: the ear moves forward
    eng = unary_union([
        score([(-2 * k, 5.5 * k), (6 * k, 6.5 * k), (13 * k, 3.5 * k)], max(0.4, 0.6 * k)),
        Point(ear_x + (2.6 * k if pose == "reach_back" else 0), 89 * k).buffer(max(0.45, 1.1 * k), 12),
    ]).intersection(body.buffer(-0.4)).difference(kit.buffer(0.3))
    if facing < 0:
        body, kit, eng = (affinity.scale(g, -1, 1, origin=(0, 0)) for g in (body, kit, eng))
        hand = affinity.scale(hand, -1, 1, origin=(0, 0)) if hand is not None else None
    return dict(body=largest(body), kit=kit, eng=eng, hand=hand)


def topper_design(H=82.0):
    """FRONT-FACING finisher, H mm to the top of the raised fists: arms up in a finish V (elbows bent), standing
    leg on the cairn, the other knee lifted, small head, cap with brim, ponytail swinging out. Origin = the standing
    foot's sole centre. Body birch; kit walnut = singlet (bib WINDOW shows the birch) + shorts, and a cap."""
    k = H / 100.0

    def w(r):
        return max(r * k, 1.3)

    head = Point(0, 80.5 * k).buffer(5.6 * k, 32)
    neck = box(-2.2 * k, 70 * k, 2.2 * k, 77 * k)
    torso = Polygon([(-9 * k, 70 * k), (-5 * k, 72.5 * k), (5 * k, 72.5 * k), (9 * k, 70 * k), (8 * k, 60 * k),
                     (6.5 * k, 47 * k), (-6.5 * k, 47 * k), (-8 * k, 60 * k)]).buffer(1.2 * k).buffer(-0.6 * k)
    arm_r = limb([(-7.5 * k, 68.5 * k, w(3.2)), (-15 * k, 79.5 * k, w(2.9)), (-17.6 * k, 91 * k, w(2.6))], 6)
    fist_r = Point(-18.4 * k, 94.4 * k).buffer(w(3.3), 20)
    arm_l = limb([(7.5 * k, 68.5 * k, w(3.2)), (15 * k, 79.5 * k, w(2.9)), (17.6 * k, 91 * k, w(2.6))], 6)
    fist_l = Point(18.4 * k, 94.4 * k).buffer(w(3.3), 20)
    leg_s = limb([(-3.8 * k, 46 * k, w(4.6)), (-4.9 * k, 25 * k, w(3.7)), (-4.4 * k, 6 * k, w(3.0))], 6)
    foot_s = G.ellipse(-4.6 * k, 2.6 * k, 5.2 * k, 2.6 * k, 32)
    leg_r = limb([(3.8 * k, 46 * k, w(4.6)), (13.5 * k, 33 * k, w(3.8)), (10 * k, 19 * k, w(3.0))], 6)
    foot_r = affinity.rotate(G.ellipse(9.0 * k, 16.0 * k, 4.4 * k, 2.4 * k, 32), 18, origin=(9.0 * k, 16.0 * k))
    pony = limb([(3.5 * k, 85 * k, w(1.9)), (8.5 * k, 84 * k, w(1.7)), (11.5 * k, 79 * k, w(1.4)),
                 (11.2 * k, 74.5 * k, w(1.3))], 6)
    body = unary_union([head, neck, torso, arm_r, fist_r, arm_l, fist_l, leg_s, foot_s, leg_r, foot_r, pony])
    body = largest(body.buffer(0.4 * k).buffer(-0.4 * k))
    arms = unary_union([arm_r, arm_l])
    singlet = torso.buffer(0.2 * k).difference(arms.buffer(0.35)).intersection(body.buffer(-0.35))
    shorts = unary_union([leg_s, leg_r]).intersection(box(-12 * k, 37 * k, 20 * k, 49 * k))
    shorts = unary_union([shorts, box(-6.5 * k, 44 * k, 6.5 * k, 49 * k)]).intersection(body.buffer(-0.35))
    kit = largest(unary_union([singlet, shorts]).buffer(0.3 * k).buffer(-0.3 * k))
    bib = rrect(-4.6 * k, 52 * k, 4.6 * k, 61 * k, 0.8)
    kit = kit.difference(bib)
    cap = unary_union([head.buffer(0.5 * k).intersection(box(-9 * k, 82.6 * k, 9 * k, 95 * k)),
                       rrect(-7.0 * k, 81.2 * k, 7.0 * k, 83.6 * k, 0.6)]).intersection(head.buffer(0.6 * k))
    cap = largest(cap)
    eng = unary_union([Point(sx * 3.3 * k, sz * k).buffer(0.55, 12) for sx in (-1, 1) for sz in (53.4, 59.6)] +
                      [score([(-8.6 * k, 25.5 * k), (-4.9 * k, 24 * k), (-1.4 * k, 25.5 * k)], 0.5),     # knee
                       score([(10.8 * k, 35.5 * k), (13.4 * k, 32 * k), (16.4 * k, 31.5 * k)], 0.5),     # lifted knee
                       score([(-18.4 * k, 77.6 * k), (-15 * k, 79.6 * k), (-12 * k, 77.0 * k)], 0.5),    # elbows
                       score([(18.4 * k, 77.6 * k), (15 * k, 79.6 * k), (12 * k, 77.0 * k)], 0.5),
                       score([(-8.0 * k, 2.6 * k), (-4.6 * k, 4.2 * k), (-1.2 * k, 2.6 * k)], 0.5)])    # shoe
    eng = eng.intersection(body.buffer(-0.4))
    return dict(body=body, kit=kit, cap=cap, eng=eng, fists=unary_union([fist_r, fist_l]))


def cairn_shape():
    stones = [(-11, 0, 11, 7), (-9, 6, 9.5, 12), (-7, 11, 6.5, 16.5), (-5, 15.5, 5, 20.5)]
    g = unary_union([G.ellipse((a + c) / 2, (b + d) / 2, (c - a) / 2, (d - b) / 2 + 1.0, 40) for a, b, c, d in stones])
    g = g.buffer(0.6).buffer(-0.6)
    joints = unary_union([score([(a + 2, d - 0.6), ((a + c) / 2, d - 0.2), (c - 2, d - 0.6)], 0.5)
                          for a, b, c, d in stones[:-1]]).intersection(g.buffer(-0.8))
    return g, joints


# ------------------------------------------------------------------ flags
def flag_design(dist, year, left=False):
    """Flag on a 1/8 in brass pole: [sleeve strip 2.6][pole slot 3.35, open at the bottom][flag]. Two engraved lines,
    9.5 mm caps, never shrunk."""
    l1 = G.text(dist, FONT, FLAG_CAP, 0, 0, "center")
    l2 = G.text(year, FONT, FLAG_CAP, 0, 0, "center")
    tw = max(l1.bounds[2] - l1.bounds[0], l2.bounds[2] - l2.bounds[0])
    W = max(tw + 7.0, 30.0)
    Hf = 2 * FLAG_CAP + 4.0 + 7.0
    x0 = 2.6 + 3.35
    flag = Polygon([(x0, 0), (x0 + W, 0), (x0 + W - 5.0, Hf / 2), (x0 + W, Hf), (x0, Hf)])
    g = unary_union([box(0, 0, x0 + 0.5, Hf), flag]).buffer(0.8).buffer(-0.8)
    slot = box(2.6, -1.0, 2.6 + 3.35, Hf - 3.0)
    g = g.difference(slot)
    cx = x0 + (W - 4.0) / 2
    t1 = affinity.translate(l1, cx, Hf - 3.5 - FLAG_CAP - (l1.bounds[1] if l1.bounds[1] > 0 else 0))
    t2 = affinity.translate(l2, cx, 3.5)
    txt = unary_union([t1, t2])
    if left:
        pc = 2.6 + 3.35 / 2
        g = affinity.scale(g, -1, 1, origin=(pc, 0))
        txt = affinity.translate(txt, 2 * (pc - cx), 0)
    return g, txt, Hf, W + x0


FLAG_POS = [(-96.0, 62.0, False), (2.0, 106.0, False), (104.0, 96.0, True)]   # (pole x, flag top, flies left)


# ------------------------------------------------------------------ deck text
TEXT_GAP = 7.0


def deck_text():
    """Name (13 mm caps) leads; PR line (9.5) below it. The block is centred between the foothills' front face and
    the deck's front edge, so both margins are equal."""
    name = G.text(NAME, FONT, NAME_CAP, 0, 0, "center")
    pr = G.text(PR_LINE, FONT, PR_CAP, 0, 0, "center")
    nb, pb = name.bounds, pr.bounds
    pr = affinity.translate(pr, 0, nb[1] - TEXT_GAP - pb[3])
    blk = unary_union([name, pr])
    b = blk.bounds
    y_hi, y_lo = Y_R - tB / 2, PY0 + DI
    dy = (y_hi + y_lo) / 2 - (b[1] + b[3]) / 2
    g = affinity.translate(blk, 0, dy)
    gb = g.bounds
    return g, dict(margin_back_mm=round(y_hi - gb[3], 1), margin_front_mm=round(gb[1] - y_lo, 1),
                   side_margin_mm=round(PX - DI - gb[2], 1))


# ------------------------------------------------------------------ medal checks
def medal_check():
    """x-z checks (medals hang in the arms plane, behind the massif): each medal clears the massif + arch and the arm
    soffit; each ribbon (from the soffit down to the bail) clears every other medal; medal-to-medal gap."""
    mp, m, cr = massif_piece()
    ap, sad, keep = arms_piece()
    struct = unary_union([mp, ap])
    out = {}
    discs = {u: Point(u, hc).buffer(dia / 2, 96) for u, dia, hc, kind in MEDALS}
    ribs = {}
    for u, dia, hc, kind in MEDALS:
        ring = hc + dia / 2 + 3.0
        sof = min(arm_soffit(u + d) for d in (-RIBBON_W / 2, -8, 0, 8, RIBBON_W / 2))
        ribs[u] = box(u - RIBBON_W / 2, ring, u + RIBBON_W / 2, sof - 0.5)
        out[f"medal_{u:+.0f}"] = dict(dia=dia, clear_of_structure_mm=round(discs[u].distance(struct), 1),
                                      ribbon_drop_below_soffit_mm=round(sof - ring, 1),
                                      floor=saddle_floor(u), soffit=round(sof, 1),
                                      ribbon_clear_of_structure=not ribs[u].intersects(struct),
                                      bottom_above_deck_mm=round(hc - dia / 2, 1))
    us = [m_[0] for m_ in MEDALS]
    out["medal_to_medal_min_mm"] = round(min(discs[a].distance(discs[b]) for i, a in enumerate(us) for b in us[i + 1:]), 1)
    out["ribbon_to_other_medal_min_mm"] = round(min(ribs[a].distance(discs[b]) for a in us for b in us if a != b), 1)
    out["glue_land_mm2"] = round(ap.intersection(mp).area)
    return out


# ------------------------------------------------------------------ build
def tab_slot(x, y, w, t):
    return box(x - w / 2 - SC / 2, y - t / 2 - SC / 2, x + w / 2 + SC / 2, y + t / 2 + SC / 2)


ROD_D, ROD_HOLE = 3.175, 3.35


def place_runners(tpts):
    """Runner B (lower, reaching up) and runner A (higher, turned back, offering a hand) on the same trail leg; A's
    position is searched so the two hands are 2.5-4.5 mm apart (never touching) and the bodies >= 2 mm apart."""
    iB, HB, HA = 18, 30.0, 32.0
    pB = tpts[iB]
    rb = runner_design(HB, 1, 0.7, 1.5, "reach_up")
    B = {k: affinity.translate(v, pB[0], pB[1] + 2.0) for k, v in rb.items() if v is not None}
    best = None
    for iA in range(iB + 6, iB + 40):
        pA = tpts[iA]
        ra = runner_design(HA, 1, 0.8, 1.5, "reach_back")
        A = {k: affinity.translate(v, pA[0], pA[1] + 2.0) for k, v in ra.items() if v is not None}
        hg = A["hand"].distance(B["hand"])
        bg = A["body"].difference(A["hand"].buffer(4)).distance(B["body"].difference(B["hand"].buffer(4)))
        if A["body"].distance(B["body"]) >= 2.0 and bg >= 2.0 and 2.5 <= hg <= 4.5:
            sc_ = abs(hg - 3.2)
            if best is None or sc_ < best[0]:
                best = (sc_, iA, A, hg)
    assert best is not None, "no runner placement with a 2.5-4.5 mm hand gap"
    return [(B, HB, "reach_up", iB), (best[2], HA, "reach_back", best[1])], round(best[3], 1)


def build():
    parts, comps = [], []
    info = {"text": {}}
    mp, m, cr = massif_piece()
    ap, sad, keep = arms_piece()
    snow = snowcap(m, cr)
    trail, tpts = trail_strip()
    trail = trail.intersection(m.buffer(-1.5)).difference(snow.buffer(0.8))
    trail = largest(largest(trail).buffer(-1.2).buffer(1.2, quad_segs=6))

    ar = aretes(m, snow).difference(trail.buffer(1.0))
    parts.append(Part("massif_arch", W6, mp, engrave=ar, poses=[vpose(0.0, Y_H, Z_TOP, tW6)],
                      note="Solid walnut 6.4 mm, GRAIN VERTICAL: the mountain massif and summit with the summit arch "
                           "(legs 14 mm wide, r10 fillets into the massif, r8 inside). Three 24 mm tabs with r3 roots "
                           "through the deck and the plinth. Edge-glued 1/4 in walnut panel (see BUILD_NOTES)."))
    parts.append(Part("summit_arms", W6, ap, poses=[vpose(0.0, Y_A, Z_TOP, tW6)],
                      note="Solid walnut 6.4 mm, GRAIN HORIZONTAL (along the arms): two ridgeline arms with four "
                           "level ribbon saddles (36 x 8 mm) and a 32 x 4 mm ribbon keeper slot under each; the centre "
                           "is a 14 mm ring that is glued on the BACK of the arch's legs and crown (the glue land, "
                           "hidden). Carries every medal's load into the vertical-grain legs."))
    z_face = Y_H - tW6 / 2
    parts.append(Part("snowcap", OP, snow, poses=[vpose(0.0, z_face - tA / 2, Z_TOP, tA)],
                      note="Satin opal white cast acrylic 3 mm snowcap, glued on the walnut peak (acrylic-safe CA)."))
    parts.append(Part("trail_upper", B3, trail, poses=[vpose(0.0, z_face - tB / 2, Z_TOP, tB)],
                      note="Birch 3 mm raised trail, glued on the massif face."))

    # ---- summit: cairn + finisher on a 6.4 mm walnut spacer (stands proud of the snow)
    pk = max(cr, key=lambda p: p[1])
    cg, cj = cairn_shape()
    td = topper_design(82.0)
    cx = pk[0] - 3.8
    c_h0 = pk[1] - 7.5
    cairn = affinity.translate(cg, cx, c_h0)
    cairn_eng = affinity.translate(cj, cx, c_h0)
    c_top = cairn.bounds[3]
    ox, oz = cx + 4.6 * 0.82, c_top + 0.3
    T = {k: affinity.translate(v, ox, oz) for k, v in td.items()}
    spacer = largest(unary_union([cairn, T["body"]]).buffer(-3.2).buffer(2.0))
    y_snow = z_face - tA
    y_sp = y_snow - tW6 / 2
    y_l1 = y_snow - tW6
    parts.append(Part("summit_spacer", W6, spacer, poses=[vpose(0.0, y_sp, Z_TOP, tW6)],
                      note="Solid walnut 6.4 mm spacer (hidden, inset >= 1.2 mm), glued on the snowcap: lifts the "
                           "cairn and the finisher 6.4 mm proud of the summit."))
    parts.append(Part("topper_body", B3, T["body"], engrave=T["eng"], poses=[vpose(0.0, y_l1 - tB / 2, Z_TOP, tB)],
                      note="FINISHER, layer 1: birch 3 mm, front-facing, arms up in a finish V, standing foot on the "
                           "cairn, other knee lifted; ponytail. Engraved: bib pins, knee / elbow joints, shoe."))
    parts.append(Part("summit_cairn", W3, cairn, engrave=cairn_eng, poses=[vpose(0.0, y_l1 - tW3 / 2, Z_TOP, tW3)],
                      note="Summit cairn: solid walnut 3.2 mm, four stones (joints engraved), on the spacer."))
    parts.append(Part("topper_kit", W3, unary_union([T["kit"], T["cap"]]), poses=[vpose(0.0, y_l1 - tB - tW3 / 2, Z_TOP, tW3)],
                      note="FINISHER, layer 2: solid walnut 3.2 mm singlet + shorts with the bib cut as a window (the "
                           "birch shows through, pins engraved), and a cap with brim. Two pieces."))
    info["topper"] = dict(fists_top=round(T["fists"].bounds[3], 1),
                          fists_x=[round(T["fists"].bounds[0], 1), round(T["fists"].bounds[2], 1)],
                          height=round(T["body"].bounds[3] - T["body"].bounds[1], 1),
                          opening_clear_mm=round(T["fists"].distance(mp.difference(m.buffer(0.5))), 1))

    # ---- two runners on the trail
    rset, hand_gap = place_runners(tpts)
    for k, (R, H, pose, idx) in enumerate(rset):
        parts.append(Part(f"runner_{k + 1}_body", B3, R["body"], engrave=R["eng"],
                          poses=[vpose(0.0, z_face - tB - tB / 2, Z_TOP, tB)],
                          note=f"Trail runner {k + 1} ({pose.replace('_', ' ')}), layer 1: birch 3 mm, {H:.0f} mm tall, "
                               "feet on the trail strip."))
        parts.append(Part(f"runner_{k + 1}_kit", W3, R["kit"], poses=[vpose(0.0, z_face - 2 * tB - tW3 / 2, Z_TOP, tW3)],
                          note=f"Trail runner {k + 1}, layer 2: solid walnut 3.2 mm singlet and shorts."))
    info["runner_hand_gap_mm"] = hand_gap

    # ---- mid ridge (walnut 3.2), its own standing plane
    mc = crest(MR_CTRL, jitter=1.2, seed=7.0, L=22.0)
    mr = smooth(profile(mc), 0.6)
    mr_eng = unary_union([score(l, 0.6) for l in [[(40, 56), (46, 40), (54, 26)], [(74, 50), (80, 36), (90, 24)],
                                                    [(18, 36), (24, 24)]]]).intersection(mr.buffer(-2.0))
    mr = root_tabs(mr, MID_TABS, tB)
    parts.append(Part("mid_ridge", W3, mr, engrave=mr_eng, poses=[vpose(0.0, Y_M, Z_TOP, tW3)],
                      note="Solid walnut 3.2 mm mid ridge, its own standing plane between the foothills and the "
                           "massif: low on the left (the trail stays in view), a spur on the right. Two 24 mm tabs "
                           "(r3 roots) through the deck; the flags stand in front of it."))

    # ---- foothills
    rc = crest(R_CTRL, jitter=1.0, seed=2.0, L=26.0)
    rng = profile(rc)
    pl = LineString(catmull([(-114, 4), (-100, 9), (-86, 14), (-74, 19), (-64, 24)], 8))
    dashes = [LineString([pl.interpolate(d0 + k * 0.5).coords[0] for k in range(9)]).buffer(1.1, quad_segs=4)
              for d0 in [x * 7.0 for x in range(int(pl.length / 7.0))]]
    path = unary_union(dashes).intersection(rng.buffer(-1.5))
    rng = root_tabs(smooth(rng, 0.5), RANGE_TABS, tB)
    parts.append(Part("foothills", B3, rng, engrave=path, poses=[vpose(0.0, Y_R, Z_TOP, tB)],
                      note="Birch 3 mm foothills; dashed trail engraved. Two 24 mm tabs through the deck."))

    # ---- flags on brass poles
    holes = []
    for k, ((dist, year), (px, top, left)) in enumerate(zip(FLAGS, FLAG_POS)):
        fg, ft, Hf, Wtot = flag_design(dist, year, left)
        ox_ = px - (2.6 + 3.35 / 2)
        fz = top - Hf
        parts.append(Part(f"flag_{k + 1}", B3, affinity.translate(fg, ox_, fz), engrave=affinity.translate(ft, ox_, fz),
                          poses=[vpose(0.0, Y_F, Z_TOP, tB)],
                          note=f"Flag {k + 1}: birch 3 mm, '{dist}' over '{year}' at {FLAG_CAP} mm caps; brass pole "
                               "up its slot (5-minute epoxy)."))
        info["text"][f"flag_{k + 1}"] = affinity.translate(ft, ox_, fz)
        L = TAB_D + top - 3.0 - 1.5
        comps.append(Component(f"flag_pole_{k + 1}", "cyl", (ROD_D / 2, L), "brass",
                               [Pose((px, Y_F, Z_TOP - TAB_D + 1.5))],
                               note="1/8 in brass rod (bought, cut to length): flag pole, into the plinth (epoxy)."))
        holes.append(Point(px, Y_F).buffer(ROD_HOLE / 2, 24))

    # mortises: deck slots widened by the root radius; plinth slots tab-width (massif only)
    deck_cut = unary_union([tab_slot(u, Y_H, TAB_W + 2 * ROOT_R, tW6) for u in MASSIF_TABS] +
                           [tab_slot(u, Y_M, TAB_W + 2 * ROOT_R, tW3) for u in MID_TABS] +
                           [tab_slot(u, Y_R, TAB_W + 2 * ROOT_R, tB) for u in RANGE_TABS] + holes)
    plinth_cut = unary_union([tab_slot(u, Y_H, TAB_W, tW6) for u in MASSIF_TABS] + holes)

    plinth = rrect(-PX, PY0, PX, PY1, 10.0).difference(plinth_cut)
    deck = rrect(-PX + DI, PY0 + DI, PX - DI, PY1 - DI, 7.0).difference(deck_cut)
    txt, margins = deck_text()
    info["text"]["deck"] = txt
    info["deck_margins"] = margins
    parts.append(Part("plinth", W6, plinth, poses=[Pose((0, 0, 0))],
                      note="Solid walnut plinth 6.4 mm (252 x 128, rounded): through-mortises for the massif tabs "
                           "and the flag poles. Four felt pads below."))
    parts.append(Part("deck", B3, deck, engrave=txt, poses=[Pose((0, 0, Z_DECK))],
                      note=f"Birch 3 mm deck, inset 5 mm. Engraved: '{NAME}' ({NAME_CAP} mm caps) over '{PR_LINE}' "
                           f"({PR_CAP} mm caps), Fraunces Medium, centred between the foothills and the front edge."))
    info["medals"] = medal_check()
    info["peak"] = pk
    return parts, comps, info


# ------------------------------------------------------------------ assembly / costing
ASSEMBLY = [
    "Workshop: glue the summit arms piece on the BACK of the massif's arch (the 14 mm ring over the legs and crown; "
    "wood glue, clamp with cauls 30 min). Grain: massif vertical, arms horizontal.",
    "Workshop: finisher: walnut singlet/shorts layer and cap on the birch body; trail runners the same.",
    "Workshop: opal snowcap on the peak (acrylic-safe CA); birch trail strip on the massif face.",
    "Workshop: walnut spacer on the snowcap; cairn and finisher on the spacer; the two runners on the trail strip.",
    "Workshop: flags down their brass poles (5-minute epoxy in the slot).",
    "Customer (about 15 min): deck on the plinth (wood glue, weight 20 min).",
    "Customer: massif tabs down through the deck and plinth; the mid ridge and the foothills into their deck slots; "
    "the three flag poles into their holes (a drop of CA each).",
    "Customer: felt pads. Hang medals: drape each ribbon over a saddle; feed the surplus through the keeper slot "
    "below it and let the fold hang behind (care card).",
]

EXTRAS_COST = 8.0
EXTRAS = (EXTRAS_COST, "3 brass rods 1/8 in (~$1.10), wood glue + acrylic-safe CA + 5-min epoxy (~$1.20), 4 felt pads "
                       "(~$0.40), box + die-cut foam (~$4.90), placement + care card (~$0.40) (ESTIMATE)")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


@product
def summit_medal_display():
    parts, comps, info = build()
    n_pieces = sum(len(G.polys(p.shape)) * p.qty for p in parts)
    summary = ("Summit: a layered walnut mountain with opal snow and a pale trail; a runner finishes on the summit "
               "cairn, arms up, under an arch whose ridgeline arms carry four of your own race medals. Two smaller "
               "runners help each other up the trail; brass flags mark your races. Walnut and birch base engraved "
               "with your name and PR.")
    return Product(
        SLUG, "Summit Medal Display", PRICE, "sports", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["3 x 1/8 in brass rod flag poles (bought, cut to length)",
                  "Wood glue + acrylic-safe CA + 5-min epoxy; 4 felt pads",
                  "Medals and ribbons are the buyer's own (not included)"],
        assembly=ASSEMBLY, sample_text=f"{NAME} / {PR_LINE}",
        personalization="Name, PR line and three flags (distance + year). See personalization.json.",
        process_notes=f"{len(parts)} distinct parts, {n_pieces} pieces.")


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(len(G.polys(p.shape)) * p.qty for p in parts), "pieces")
    for p in parts:
        b = p.shape.bounds
        print(f"  {p.name:20} {p.material:15} {b[2]-b[0]:6.1f} x {b[3]-b[1]:6.1f}  polys {len(G.polys(p.shape))}")
    import json
    print(json.dumps(info["medals"], indent=1))
    print("peak", info["peak"], "topper", info["topper"], "hand gap", info["runner_hand_gap_mm"],
          "deck", info["deck_margins"])
