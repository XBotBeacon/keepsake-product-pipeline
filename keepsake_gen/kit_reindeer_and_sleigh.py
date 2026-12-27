"""reindeer-and-sleigh (Christmas scenes, product 2 of christmas_scenes_BRIEFS.md; replaces reindeer-pair, which is
NOT touched): two harnessed reindeer in full leap, taking off, pulling a named sleigh off a frosted snow swoop, in
front of a clear star-cut night-sky arch with a silver moon, on a stepped walnut/maple base with a brass name band.

WORLD: X right, Y back (viewer at -Y), Z up, mm. Desk at z = 0. The team flies toward -X (left).

Modules (later variants reuse the base and the deer):
  deer_shapes()          -> one leaping reindeer in its own 2D frame (+x forward, +y up): walnut core, maple
                            overlay plates (mane, belly, rump/tail, face), red harness, antler (maple 6.4)
  deer_parts(tag, ...)   -> places a deer in world (facing -X, inclined nose-up), builds every layer for BOTH faces,
                            cuts the brass-rod pocket in the core; returns parts + rod component + rein anchors
  sleigh_parts()         -> walnut sides with maple scroll panels (family name), gold-mirror runners, floor, dash,
                            seat, red cushion, maple seat back, gift sack (cross-slot) and two laminated gifts
  scenery_parts()        -> clear sky arch with star cut-outs, gold stars, silver moon, frosted back and front snow
                            swoops, NORTH POLE signpost
  base_parts()           -> two walnut plinth layers + maple snow deck with a drift edge; brass band nameplate

Buildability: every colour is a through-coloured stock (walnut, maple, cast red / green acrylic, frosted and clear
acrylic, gold and silver mirror acrylic, anodised brushed-gold aluminium band) or engraving. No paint, no print.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402  (READ ONLY: rates below are added at runtime in this process only)
import geom as G  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "reindeer-and-sleigh"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
MODEL_DIR = os.path.join(ROOT, "05_3D_Models", SLUG)
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
_COL = ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm; set at runtime)", "ponoko")
for key, label, render in [
        ("acrylic_red_3", "Cast acrylic, red 3 mm (through-coloured stock)", "red_photo"),
        ("acrylic_green_3", "Cast acrylic, green 3 mm (through-coloured stock)", "paint_green_photo"),
        ("acrylic_frost_3", "Cast acrylic, frosted clear 3 mm (matte both sides, stock)", "acrylic_frost")]:
    MATERIALS.setdefault(key, dict(t=3.0, label=label, render=render, laser=True))
    costing.RATES.setdefault(key, _COL)
MATERIALS.setdefault("mirror_silver_3", dict(t=3.0, label="Mirror acrylic, silver 3 mm", render="brushed_alu",
                                             laser=True))
costing.RATES.setdefault("mirror_silver_3", ("Ponoko", 9.0, 0.15, "ESTIMATE (mirror acrylic, as acrylic_gold_3)",
                                             "ponoko"))

W6, M6, M3 = "walnut_6", "maple_6", "maple_3"
RD, GR, FR, CL, GD, SV = ("acrylic_red_3", "acrylic_green_3", "acrylic_frost_3", "acrylic_clear_3",
                          "acrylic_gold_3", "mirror_silver_3")
BAND = "anod_gold_0_5"
tA, tM3, tW6 = 3.0, 3.2, 6.4

# ------------------------------------------------------------------ personalisation (defaults = sample order)
FAMILY = "Miller"                 # sleigh side (script) and the band
YEAR = "2026"
BAND_FMT = "THE {F} FAMILY \u00b7 CHRISTMAS {Y}"
FONT_SCRIPT = "script_fine"       # Sacramento (bundled, OFL), strokes thickened 0.25 mm; every counter stays open
FONT_BAND = "fraunces_medium"
G.FONTS.setdefault(FONT_BAND, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
FONT_SIGN = "engrave_sans"        # Josefin Sans SemiBold (bundled, OFL)
NAME_CAP = 18.0
NAME_WEIGHT = 0.25
BAND_CAP = 6.5
SIGN_CAP = 5.5
SIGN_TEXT = "NORTH POLE"
PRICE = 500                       # Step-0 placeholder; the real price comes from reindeer_and_sleigh_cost.py

# ------------------------------------------------------------------ small geometry helpers


def cap(p0, r0, p1, r1, res=32):
    """Tapered capsule: hull of two circles."""
    return unary_union([Point(p0).buffer(r0, res), Point(p1).buffer(r1, res)]).convex_hull


def chain(pts):
    """[(x, y, r), ...] -> union of tapered capsules (a limb or an antler beam)."""
    return unary_union([cap(pts[i][:2], pts[i][2], pts[i + 1][:2], pts[i + 1][2]) for i in range(len(pts) - 1)])


def ell(c, rx, ry, ang=0.0, res=40):
    return affinity.rotate(affinity.scale(Point(c).buffer(1, res), rx, ry), ang, origin=c)


def rr(g, r):
    return g.buffer(-r, join_style="round").buffer(r, join_style="round")


def close(g, r):
    return g.buffer(r, join_style="round").buffer(-r, join_style="round")


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def clean(g, r=1.0, min_area=4.0):
    """No feature under 2r mm (opening), drop crumbs."""
    g = g.buffer(-r, join_style="round").buffer(r, join_style="round")
    ps = [p for p in G.polys(g) if p.area >= min_area]
    return unary_union(ps) if ps else Polygon()


XZ = (90.0, 0.0, 0.0)     # shape (x, z); thickness -> -y; front face at loc.y - t
YZ = (90.0, 0.0, 90.0)    # shape (y, z); thickness -> +x


def xz(y_front, t):
    """Pose for an XZ-plane part whose shape is drawn in world (x, z); it occupies y in [y_front, y_front + t]."""
    return Pose((0.0, y_front + t, 0.0), XZ)


def yz(x0):
    """Pose for a YZ-plane part whose shape is drawn in world (y, z); it occupies x in [x0, x0 + t]."""
    return Pose((x0, 0.0, 0.0), YZ)


def flat(z0):
    return Pose((0.0, 0.0, z0))


def spiral(c, r0, r1, a0, a1, n=80):
    """Points on a spiral from angle a0 to a1 (deg), radius r0 -> r1."""
    pts = []
    for i in range(n + 1):
        f = i / n
        a = math.radians(a0 + (a1 - a0) * f)
        r = r0 + (r1 - r0) * f
        pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    return pts


# ================================================================== BASE GEOMETRY (needed by everything)
# VARIANT (round 3): the main build is ONE leaping reindeer + sleigh + arch + band on a 290 mm base.
# The round-2 two-deer build stays reachable: set RDS_VARIANT=two before importing (same slug, same outputs).
VARIANT = os.environ.get("RDS_VARIANT", "one").strip().lower()
assert VARIANT in ("one", "two"), VARIANT
TWO = VARIANT == "two"
PL = (-188.0, 188.0, -72.0, 72.0) if TWO else (-145.0, 145.0, -72.0, 72.0)   # walnut plinth x0 x1 y0 y1
PL_R = 12.0
Z_CLEAT = 0.0                              # walnut feet and rod cleats under the plinth (a floating base)
Z_W1, Z_W2, Z_DECK = tW6, 2 * tW6, 3 * tW6 # lower walnut, upper walnut, maple deck bottom
Z_TOP = Z_DECK + tW6                       # deck top (snow surface)
ROD_D = 6.35                               # 1/4 in brass rod
ROD_HOLE = 6.55
ROD_POCKET = 6.5                           # slot in the deer core (rod captured by the face plates)
ROD_IN_DEER = 22.0
PIN_HOLE = 1.7                             # 1/16 in brass cross pin through the belly plates and the rod


# ================================================================== DEER MODULE
DEER_S = 0.94 if TWO else 1.10   # one-deer: the single hero deer is 17 % larger


def spline(pts, n=12):
    """Closed Catmull-Rom curve through hand-placed contour points -> Polygon (flowing outline, no primitives)."""
    P, m, out = list(pts), len(pts), []
    for i in range(m):
        p0, p1, p2, p3 = P[i - 1], P[i], P[(i + 1) % m], P[(i + 2) % m]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    return Polygon(out).buffer(0)


# hand-drawn contours (deer frame: +x forward, +y up, mm). The core carries body, arched neck with the shaggy throat,
# head and ear, scut tail. Each face carries its OWN pair of legs on separate walnut layers: face A (camera side) the
# near foreleg tucked high and the near hind leg stretched back; face B (far side) the far foreleg reaching down and
# the far hind leg pushing off, bent at the hock. So the four legs sit at three depths and never merge.
DEER_CORE = [(84.5, 29.5), (83, 33), (77.5, 36.5), (71, 40), (66, 42), (62.5, 45), (60.5, 49), (58.5, 45.5), (59, 42),
             (55, 37.5), (48.5, 30.5), (42, 23), (35, 17.5), (24, 15.5), (11, 14.5), (1, 13.5), (-8, 12.5),
             (-13.5, 15), (-15.5, 12), (-14.5, 7), (-14.5, 0), (-12.5, -6), (-6, -11), (5, -14.5), (19, -16),
             (31, -14), (40, -9.5), (45, -4), (49.5, 0.5), (53, 5.5), (55.5, 8), (57.5, 12.5), (60.5, 15),
             (63.5, 19.5), (68.5, 23.5), (75.5, 24.5), (82, 25.5)]
HEAD_IDX = {0, 1, 2, 3, 4, 5, 6, 7, 8, 34, 35, 36}
HEAD_PIVOT, HEAD_K, MUZZLE_K, MUZZLE_DROP = (60.0, 31.0), 1.30, 0.86, 0.22


def H(p):
    """A point drawn on the original head -> the round-3 head: 1.3x, the muzzle SHORTER (0.86) and dipped
    nose-down, so the head reads as a deer's wedge, not a horizontal bill."""
    x = HEAD_PIVOT[0] + HEAD_K * (p[0] - HEAD_PIVOT[0])
    y = HEAD_PIVOT[1] + HEAD_K * (p[1] - HEAD_PIVOT[1])
    if x > 66.0:
        y -= MUZZLE_DROP * (x - 66.0)
        x = 66.0 + MUZZLE_K * (x - 66.0)
    return (x, y)


DEER_CORE = [H(p) if i in HEAD_IDX else p for i, p in enumerate(DEER_CORE)]
FORE_A = [(44, 15), (50.5, 8), (52, -2), (55.5, -8), (61, -10.5), (62.5, -14.5), (58, -21), (54.5, -26.5),
          (52.5, -31), (47.5, -31.5), (46, -28.5), (50, -24.5), (53.5, -17.5), (49, -15.5), (42, -15), (36.5, -11),
          (34, -2), (37, 9)]
HIND_A = [(-1, 14), (9, 12), (16, 5), (15, -6), (6, -14.5), (-5, -18.5), (-15, -22), (-19.5, -23.5), (-34, -23.5),
          (-44, -23.5), (-49, -24.8), (-51.8, -22.6), (-50.5, -19.8), (-44, -19.4), (-34, -19.2), (-22, -17.8),
          (-15.5, -13.5), (-13.5, -6), (-13, 2), (-11, 9)]
FORE_B = [(43, 15), (49.5, 6), (50.5, -5), (53, -14), (56.5, -22), (61.5, -31), (67, -37), (66.5, -40.5),
          (61.5, -40), (57, -34), (51.5, -27), (46.5, -19), (41, -13), (35, -6), (35.5, 8)]
HIND_B = [(-2, 14), (9, 11.5), (15.5, 4), (13.5, -8), (7.5, -16.5), (3, -24), (-4, -31), (-12, -36.5),
          (-21, -41.5), (-27.5, -45), (-30.5, -42.5), (-25, -38), (-16, -31), (-10, -24), (-12, -15),
          (-14.5, -5), (-12, 7)]


def dashes(line, dash, gap, w):
    from shapely.ops import substring
    out, s, L = [], 0.0, line.length
    while s < L:
        out.append(substring(line, s, min(s + dash, L)).buffer(w / 2, cap_style="round"))
        s += dash + gap
    return unary_union(out)


def hair(p0, ang, L, w0, bend, w1=0.4, n=9):
    """One engraved hair: a long tapered curved stroke, w0 at the root to w1 at the tip, curving by `bend` rad."""
    x, y, a = p0[0], p0[1], ang
    cl = [(x, y, a)]
    for i in range(n):
        a += bend / n
        x += L / n * math.cos(a)
        y += L / n * math.sin(a)
        cl.append((x, y, a))
    left, right = [], []
    for i, (x, y, a) in enumerate(cl):
        w = (w0 + (w1 - w0) * i / n) / 2
        left.append((x - w * math.sin(a), y + w * math.cos(a)))
        right.append((x + w * math.sin(a), y - w * math.cos(a)))
    return unary_union([Polygon(left + right[::-1]).buffer(0), Point(p0).buffer(w0 / 2, 12)])


def fur(region, flow, spacing, seed=7, L=(5.0, 9.0), w=(0.55, 0.9)):
    """Flowing engraved fur: long tapered curved hairs (5-9 mm, 0.9 -> 0.4 mm) combed along flow(x, y) and
    overlapping; spacing(x, y) sets the local density (dense neck and chest, sparse flank)."""
    import random
    rnd = random.Random(seed)
    out = []
    b = region.bounds
    base = 2.2
    y, row = b[1] - 4, 0
    while y < b[3] + 4:
        x = b[0] - 4 + (base / 2 if row % 2 else 0.0)
        while x < b[2] + 4:
            px, py = x + rnd.uniform(-0.9, 0.9), y + rnd.uniform(-0.9, 0.9)
            s = spacing(px, py)
            if rnd.random() < (base / s) ** 2 and region.buffer(3.0).contains(Point(px, py)):
                a = flow(px, py) + math.radians(rnd.uniform(-9, 9))
                ln = rnd.uniform(*L)
                p0 = (px - 0.5 * ln * math.cos(a), py - 0.5 * ln * math.sin(a))
                out.append(hair(p0, a, ln, rnd.uniform(*w), math.radians(rnd.uniform(-22, 22))))
            x += base
        y += base * 0.87
        row += 1
    return unary_union(out).intersection(region) if out else Polygon()


def shade(region, light=(3.5, 3.5), pitch=1.2, lw=0.5, ang=60.0):
    """Raster-shaded crescent on the side away from the light (upper front): fine parallel hatch, engraved as a
    raster patch, so the muscle reads round."""
    cres = region.difference(affinity.translate(region, *light))
    if cres.is_empty:
        return Polygon()
    c = region.centroid
    lines = []
    R = 80.0
    a = math.radians(ang)
    k = -R
    while k < R:
        ox, oy = c.x + k * math.cos(a + math.pi / 2), c.y + k * math.sin(a + math.pi / 2)
        lines.append(LineString([(ox - R * math.cos(a), oy - R * math.sin(a)),
                                 (ox + R * math.cos(a), oy + R * math.sin(a))]).buffer(lw / 2, cap_style="flat"))
        k += pitch
    return unary_union(lines).intersection(cres.buffer(-0.6))


def _lerp_ang(a0, a1, f):
    f = max(0.0, min(1.0, f))
    return math.atan2((1 - f) * math.sin(a0) + f * math.sin(a1), (1 - f) * math.cos(a0) + f * math.cos(a1))


NECK_ANG, BARREL_ANG, CHEST_ANG = math.atan2(-0.85, -0.5), math.atan2(-0.12, -1.0), math.atan2(-1.0, -0.15)


def flow_body(x, y):
    """Coat direction (deer frame): from the poll down the neck, round the chest, then back along the barrel."""
    if x > 34:
        a = _lerp_ang(CHEST_ANG, NECK_ANG, (y + 6) / 22.0)
        return _lerp_ang(BARREL_ANG, a, (x - 34) / 10.0)
    return BARREL_ANG + math.radians(10) * math.sin((x + 10) / 18.0)


def flow_fore(x, y):
    return _lerp_ang(math.atan2(-1.0, -0.35), math.atan2(-1.0, 0.25), (8 - y) / 30.0)


def flow_hind(x, y):
    if x > -8:
        return _lerp_ang(math.atan2(-0.45, -1.0), math.atan2(-1.0, -0.5), (x + 8) / 22.0)   # round the thigh
    return math.atan2(-0.2, -1.0)                                                             # down the gaskin


NECK_CHEST = Polygon([(34, -12), (62, -2), (70, 30), (54, 40), (40, 24), (32, 8)])
SHOULDER = Polygon([(28, 18), (48, 18), (48, -10), (28, -10)])


def body_spacing(x, y):
    if NECK_CHEST.contains(Point(x, y)):
        return 2.5
    if SHOULDER.contains(Point(x, y)) or x < -6:
        return 3.4
    return 5.0                                              # sparse flank: the walnut figure shows between hairs


def bell_shape(h=11.0):
    """Sleigh bell in profile: crown loop knob, domed shoulder, flared mouth lip (bell-shaped, not a disc)."""
    k = h / 11.0
    body = spline([(0, 4.6 * k), (2.6 * k, 4.0 * k), (3.5 * k, 1.6 * k), (3.9 * k, -1.0 * k), (4.8 * k, -3.3 * k),
                   (5.4 * k, -4.6 * k), (0, -4.3 * k), (-5.4 * k, -4.6 * k), (-4.8 * k, -3.3 * k), (-3.9 * k, -1.0 * k),
                   (-3.5 * k, 1.6 * k), (-2.6 * k, 4.0 * k)], 8)
    crown = Point(0, 5.4 * k).buffer(1.7 * k, 24)
    g = clean(unary_union([body, crown]), 1.0)
    eng = unary_union([LineString([(-3.3 * k, 2.2 * k), (3.3 * k, 2.2 * k)]).buffer(0.3),          # crown band
                       LineString([(-4.3 * k, -3.0 * k), (4.3 * k, -3.0 * k)]).buffer(0.3),          # mouth lip
                       LineString([(-2.2 * k, -0.6 * k), (2.2 * k, -0.6 * k)]).buffer(0.45),         # slit
                       Point(0, -0.6 * k).buffer(0.9 * k, 16)]).intersection(g.buffer(-0.7))
    return g, eng


def deer_shapes():
    """One leaping reindeer in its own frame, unscaled: every layer for face A (camera side) and face B."""
    core = clean(spline(DEER_CORE), 1.0)
    limbs = {"A": (clean(spline(FORE_A), 1.0), clean(spline(HIND_A), 1.0)),
             "B": (clean(spline(FORE_B), 1.0), clean(spline(HIND_B), 1.0))}
    inner = core.buffer(-1.0)
    hx, hy = H((61.0, 41.5))
    # antler A (camera side): swept back, long beam, three forward tines + a palmate brow shovel
    # antler B (far side): splayed upright and forward, a different tine pattern. Every tine radius >= 1.8 (3.6 mm).
    antA = unary_union([chain([(hx, hy - 3, 4.6), (hx - 7, hy + 10, 3.4), (hx - 12, hy + 23, 2.9), (hx - 11, hy + 36, 2.5),
                               (hx - 4, hy + 45, 2.1)]),
                        chain([(hx - 9, hy + 15, 2.4), (hx + 1, hy + 21, 1.9)]),
                        chain([(hx - 12, hy + 27, 2.3), (hx - 3, hy + 32, 1.9)]),
                        chain([(hx - 8, hy + 40, 2.1), (hx - 11, hy + 49, 1.9)]),
                        chain([(hx + 1, hy + 2, 2.6), (hx + 9, hy + 8, 2.1)]),
                        spline([(hx + 6, hy + 6), (hx + 11, hy + 5), (hx + 16, hy + 9), (hx + 16, hy + 13),
                                (hx + 11, hy + 13), (hx + 8, hy + 10)], 8)])
    antB = unary_union([chain([(hx - 1, hy - 3, 4.6), (hx - 3, hy + 12, 3.4), (hx - 2, hy + 25, 2.9), (hx + 4, hy + 37, 2.5),
                               (hx + 12, hy + 43, 2.1)]),
                        chain([(hx - 3, hy + 13, 2.4), (hx - 12, hy + 21, 1.9)]),
                        chain([(hx - 2, hy + 24, 2.3), (hx + 8, hy + 27, 1.9)]),
                        chain([(hx + 4, hy + 36, 2.1), (hx + 3, hy + 46, 1.9)]),
                        chain([(hx + 1, hy + 3, 2.4), (hx + 8, hy + 10, 2.0)])])
    # head zone of the core (forward of the poll / throat line)
    head_zone = clean(inner.intersection(Polygon([(hx - 6.5, hy + 12), (110, hy + 12), (110, 0), (68, 12),
                                                  (64, 19), (hx - 6.5, 26)])), 1.0)
    # burr pad: the maple antler covers the skull ONLY under the burr (r 6 disc)
    pad = Point(hx + 0.5, hy - 2.0).buffer(6.0, 48).intersection(inner.buffer(-0.3))
    # ear: a long leaf laid back along the neck crest from under the burr, standing proud of the neck outline
    ear = spline([(hx - 5.0, hy - 8.4), (hx - 11, hy - 6.4), (hx - 18, hy - 4.6), (hx - 22.5, hy - 6.4),
                  (hx - 18.5, hy - 10.2), (hx - 11, hy - 12.0)], 8)
    ear_eng = LineString([(hx - 8.5, hy - 9.0), (hx - 13, hy - 8.0), (hx - 18.5, hy - 6.8)]).buffer(0.55)
    antlers, cheeks, cheek_eng = {}, {}, {}
    for f, ant in (("A", antA), ("B", antB)):
        a_ = clean(close(unary_union([ant, pad]), 1.2), 1.0)
        antlers[f] = a_
        ch = clean(unary_union([head_zone, ear]).difference(a_.buffer(0.5)), 1.0, 10.0)
        cheeks[f] = largest(ch)
    ec = H((67.5, 34.5))
    # maple eye plate: an eye ring with a tongue that runs up over the bottom of the burr pad (sandwiches the root)
    eyep = clean(unary_union([Point(ec).buffer(3.7, 48), Point(hx + 3.6, hy - 6.2).buffer(2.4, 32)]).convex_hull
                 .intersection(head_zone.buffer(-0.4)), 1.0)
    eye = Point(ec).buffer(1.9, 32).difference(Point(ec[0] + 0.7, ec[1] + 0.7).buffer(0.55, 16))       # catchlight
    lid = LineString([(ec[0] + 2.75 * math.cos(math.radians(a_)), ec[1] + 2.75 * math.sin(math.radians(a_)))
                      for a_ in range(35, 146, 10)]).buffer(0.36)                                     # calm round lid
    eye_eng = unary_union([eye, lid]).intersection(eyep.buffer(-0.5))
    muzzle = clean(spline([H(p) for p in [(77.5, 33.5), (82, 33.8), (86.2, 32.2), (87.2, 28.5), (84.5, 25.2),
                                          (79, 25.6), (76.5, 29.5)]], 8).intersection(head_zone.buffer(-0.6)), 1.0)
    mx0, my0, mx1, my1 = muzzle.bounds
    nose_c = (mx1 - 2.7, my0 + 0.64 * (my1 - my0))
    nose = Point(nose_c).buffer(2.4, 32).union(Point(nose_c[0] - 0.8, nose_c[1] - 0.9).buffer(1.9, 24)) \
        .intersection(muzzle.buffer(-0.5))
    mouth = LineString([(mx1 - 3.0, my0 + 3.0), (mx1 - 6.5, my0 + 3.1), (mx1 - 9.0, my0 + 4.2)]).buffer(0.38).intersection(
        muzzle.buffer(-0.5))
    muzzle_eng = unary_union([nose, mouth])
    for f in "AB":
        ch = cheeks[f]
        cf = fur(ch.difference(eyep.buffer(0.8)).difference(muzzle.buffer(0.8)).buffer(-0.6),
                 lambda x, y: math.atan2(-0.25, -1.0), lambda x, y: 3.2, seed=31, L=(3.5, 5.5), w=(0.45, 0.7))
        cheek_eng[f] = unary_union([cf, ear_eng.intersection(ch.buffer(-0.6))])
    # throat mane: its own scalloped maple plate, shaggy locks hanging below the throat line
    T = LineString([(46.5, -3), (50.5, 2), (54, 7), (57, 11.5), (60.5, 15.5), (64, 19)])
    locks = []
    for i, s in enumerate((2.0, 6.5, 11.0, 15.5, 20.0, 24.0)):
        p = T.interpolate(s)
        q = T.interpolate(min(s + 0.5, T.length))
        tx, ty = (q.x - p.x), (q.y - p.y)
        nrm = math.hypot(tx, ty)
        nx, ny = ty / nrm, -tx / nrm                          # outward (front-down)
        ln = 6.5 + (1.5 if i % 2 else 0.0)
        tip = (p.x + nx * ln * 0.75, p.y + ny * ln * 0.75 - ln * 0.6)
        locks.append(cap((p.x - nx * 2, p.y - ny * 2), 2.8, tip, 1.55))
    per_face = {}
    for f, (fore, hind) in limbs.items():
        legs = unary_union([fore, hind])
        legs_gap = legs.buffer(1.2)
        girth = LineString([(28.5, 16), (25.5, -15.5)])
        collar = LineString([(38, 19.5), (45.5, 17), (51.5, 10), (54.5, 2)])
        harness = unary_union([girth.buffer(3.2, cap_style="flat"), collar.buffer(2.6, cap_style="flat"),
                               box(19, 10, 31, 17).buffer(0.8)]).intersection(inner).difference(legs_gap)
        loop = Point(26.0, -20.5).buffer(4.5, 32).difference(Point(26.0, -20.5).buffer(1.15, 24))   # 3.3 mm ring
        harness = clean(unary_union([harness, loop, box(23.5, -18.5, 28.5, -13.0)]), 1.0)
        stitch = unary_union([dashes(girth, 0.8, 1.2, 0.25), dashes(collar, 0.8, 1.2, 0.25)]).intersection(
            harness.buffer(-1.1))
        hgap = harness.buffer(1.2)
        mane = unary_union([T.buffer(5.0).intersection(inner)] + locks)
        mane = mane.difference(legs_gap).difference(hgap).difference(cheeks[f].buffer(1.0)) \
            .difference(antlers[f].buffer(1.0))
        mane = largest(mane.buffer(-1.25, join_style="round")).buffer(1.25, join_style="round").intersection(mane)
        mane = largest(clean(mane, 1.2, 10.0))
        mane_eng = fur(mane.buffer(-0.8), lambda x, y: math.atan2(-1.0, 0.45), lambda x, y: 2.6, seed=41,
                       L=(4.0, 6.5), w=(0.4, 0.6))
        belly = clean(Polygon([(12, -6), (38, -6), (38, -19), (12, -19)]).intersection(inner)
                      .difference(legs_gap).difference(hgap), 1.0, 10.0)
        tail = clean(Polygon([(-9, 9), (-17, 9), (-17, 17), (-9, 16)]).intersection(inner).difference(legs_gap),
                     1.0, 6.0)
        rump = clean(hind.buffer(-1.0).intersection(Polygon([(-17, 17), (-3, 15), (-5, 2), (-11, -4), (-17, -3)])),
                     1.0, 10.0)
        vis = inner.difference(legs.buffer(0.6)).difference(hgap).difference(head_zone.buffer(-0.2)) \
            .difference(mane.buffer(0.5)).difference(belly.buffer(0.5))
        core_eng = fur(vis.buffer(-0.5), flow_body, body_spacing, seed=11 if f == "A" else 12)
        sh_f = shade(fore.buffer(-0.8).intersection(Polygon([(20, 20), (70, 20), (70, -8), (20, -8)])), (3.5, 3.0))
        sh_h = shade(hind.buffer(-0.8).intersection(Polygon([(-20, 20), (20, 20), (20, -12), (-20, -12)])),
                     (-3.0, 3.5), ang=-50.0).difference(rump.buffer(0.6))
        fore_eng = unary_union([fur(fore.buffer(-1.0), flow_fore, lambda x, y: 3.3 if y > -6 else 4.2, seed=21,
                                    L=(4.5, 7.5)), sh_f])
        hind_eng = unary_union([fur(hind.buffer(-1.0), flow_hind, lambda x, y: 3.3 if x > -8 else 4.4, seed=22,
                                    L=(4.5, 8.0)).difference(rump.buffer(0.5)), sh_h])
        per_face[f] = dict(fore=fore, hind=hind, fore_eng=fore_eng, hind_eng=hind_eng,
                           harness=harness, stitch=stitch, mane=mane, mane_eng=mane_eng, belly=belly, tail=tail,
                           rump=rump, core_eng=core_eng)
    bells = [(41.5, 18.4), (51.0, 10.2)]          # two bell-shaped bells per face on the collar
    return dict(core=core, antlers=antlers, cheeks=cheeks, cheek_eng=cheek_eng, eyep=eyep, eye_eng=eye_eng,
                muzzle=muzzle, muzzle_eng=muzzle_eng, faces=per_face, bells=bells, rein_pt=(26.0, -20.5),
                rod_x=22.0, head_zone=head_zone)


def deer_xf(g, ox, oz, incline):
    """deer frame -> world (x, z): scale, mirror to face -X, translate, incline nose-up."""
    g = affinity.scale(g, -DEER_S, DEER_S, origin=(0, 0))
    g = affinity.translate(g, ox, oz)
    return affinity.rotate(g, -incline, origin=(ox, oz))


def deer_pt(p, ox, oz, incline):
    q = deer_xf(Point(p), ox, oz, incline)
    return (q.x, q.y)


def deer_parts(tag, ox, oz, incline, yc):
    """A deer centred on the plane y = yc, built as a real stacked sculpture (outward from the core, each face):
         depth 1  core walnut 6.4 (body, arched neck, head)
         depth 2  legs (walnut 6.4), red harness, scalloped maple throat mane, maple belly band, and on the head the
                  walnut cheek plate (cheek, jaw, laid-back ear) beside the maple antler's burr pad
         depth 3  maple rump patch, maple eye plate (bridges the cheek and the burr pad: the antler root is
                  sandwiched between core and eye plate), maple muzzle tip, gold bells
    Returns (parts, comps, info)."""
    S = deer_shapes()
    X = lambda g: deer_xf(g, ox, oz, incline)  # noqa: E731
    core = X(S["core"])
    rx, _ = deer_pt((S["rod_x"], 0.0), ox, oz, incline)
    zb = core.intersection(box(rx - 0.5, -500, rx + 0.5, 500)).bounds[1]
    pocket = box(rx - ROD_POCKET / 2, zb - 2.0, rx + ROD_POCKET / 2, zb + ROD_IN_DEER)
    yf, yb = yc - tW6 / 2, yc + tW6 / 2                     # core faces
    pin_xz = (rx, zb + ROD_IN_DEER - 2.0 - 7.0)              # cross pin 7 mm below the rod tip
    parts = []
    fa, fb = S["faces"]["A"], S["faces"]["B"]
    parts.append(Part(f"{tag}_core", W6, core.difference(pocket), engrave=X(fa["core_eng"]).intersection(
        core.difference(pocket).buffer(-0.5)), poses=[xz(yf, tW6)],
        note="Reindeer core, walnut 6.4: body, arched neck and head drawn as one flowing contour; long tapered "
             "engraved hairs combed along the muscles (dense at neck and chest, sparse on the flank) on the camera "
             "face. A 6.5 mm slot under the belly takes the 1/4 in brass rod; the maple belly bands close it."))
    for f, d, ycore, sgn in (("A", fa, yf, -1), ("B", fb, yb, +1)):
        def lay(t, off=0.0, _y=ycore, _s=sgn):
            return xz(_y - off - t, t) if _s < 0 else xz(_y + off, t)
        ef = "top" if sgn < 0 else "bottom"
        side = "camera" if sgn < 0 else "far"
        parts.append(Part(f"{tag}_fore_{f}", W6, X(d["fore"]), engrave=X(d["fore_eng"]), engrave_face=ef,
                          poses=[lay(tW6)],
                          note=f"Shoulder and foreleg, {side} side, walnut 6.4 " +
                               ("(tucked high: the take-off)" if f == "A" else "(reaching down and forward)") +
                               "; flowing hair engraved, raster-shaded crescent behind the shoulder."))
        parts.append(Part(f"{tag}_hind_{f}", W6, X(d["hind"]), engrave=X(d["hind_eng"]), engrave_face=ef,
                          poses=[lay(tW6)],
                          note=f"Haunch and hind leg, {side} side, walnut 6.4 " +
                               ("(stretched straight back)" if f == "A" else "(bent at the hock, pushing off)") +
                               "; flowing hair engraved, raster-shaded crescent under the haunch."))
        parts.append(Part(f"{tag}_rump_{f}", M3, X(d["rump"]), poses=[lay(tM3, tW6)],
                          note=f"Maple white rump patch on the {side} haunch."))
        parts.append(Part(f"{tag}_mane_{f}", M3, X(d["mane"]), engrave=X(d["mane_eng"]), engrave_face=ef,
                          poses=[lay(tM3)],
                          note=f"Maple throat mane, {side} face: its own scalloped plate, six shaggy locks hanging "
                               f"below the throat line (every lock >= 2.5 mm), hair strokes engraved."))
        belly = X(d["belly"]).difference(Point(pin_xz).buffer(PIN_HOLE / 2, 24))
        parts.append(Part(f"{tag}_belly_{f}", M3, belly, poses=[lay(tM3)],
                          note=f"Maple belly band, {side} face: closes the rod pocket; 1.7 mm hole for the 1/16 in "
                               f"brass cross pin through the rod."))
        parts.append(Part(f"{tag}_harness_{f}", RD, X(d["harness"]), engrave=X(d["stitch"]), engrave_face=ef,
                          engrave_render="eng_frost", poses=[lay(tA)],
                          note=f"Red cast-acrylic harness, {side} face: girth, breast collar, back pad and the rein "
                               f"loop (3.3 mm ring, 2.3 mm hole); fine stitching engraved (frosts pale on acrylic)."))
        parts.append(Part(f"{tag}_antler_{f}", M6, X(S["antlers"][f]), poses=[lay(tW6)],
                          note=f"Maple 6.4 antler, {side} side (" +
                               ("swept back, three forward tines and a brow shovel" if f == "A" else
                                "splayed upright, a different tine pattern") +
                               "), growing from a 12 mm burr pad glued on the skull; the maple eye plate is glued "
                               "over the pad's lower edge, so the root is sandwiched. Beam >= 6.8 mm at the root, "
                               "every tine >= 3.4 mm."))
        parts.append(Part(f"{tag}_cheek_{f}", W6, X(S["cheeks"][f]), engrave=X(S["cheek_eng"][f]), engrave_face=ef,
                          poses=[lay(tW6)],
                          note=f"Walnut 6.4 cheek plate, {side} side: cheek, jaw and the ear laid back along the neck "
                               f"(the head's second depth, beside the antler's burr pad); short hair and the inner-ear "
                               f"line engraved."))
        parts.append(Part(f"{tag}_eye_{f}", M3, X(S["eyep"]), engrave=X(S["eye_eng"]), engrave_face=ef,
                          poses=[lay(tM3, tW6)],
                          note=f"Maple eye plate, {side} side (third depth): eye with a catchlight and a calm round "
                               f"lid engraved; its tongue bridges the cheek and the antler burr pad."))
        parts.append(Part(f"{tag}_muzzle_{f}", M3, X(S["muzzle"]), engrave=X(S["muzzle_eng"]), engrave_face=ef,
                          poses=[lay(tM3, tW6)],
                          note=f"Maple muzzle tip, {side} side (third depth): dark nose engraved as a fill, mouth line."))
    bell, beng = bell_shape(11.0)
    bpos = [deer_pt(b, ox, oz, incline) for b in S["bells"]]
    parts.append(Part(f"{tag}_bell", GD, bell, engrave=beng,
                      poses=[Pose((bx, y, bz), XZ) for bx, bz in bpos for y in (yf - tA, yb + 2 * tA)],
                      note="Gold-mirror sleigh bell (11 mm tall, bell-shaped: crown knob, domed shoulder, flared lip), "
                           "2 per face glued on the red collar; crown band, slit and lip engraved."))
    rod_len = zb + ROD_IN_DEER - 2.0 - Z_CLEAT
    comps = [Component(f"{tag}_rod", "cyl", (ROD_D / 2, rod_len), "brass", [Pose((rx, yc, Z_CLEAT))],
                       note=f"1/4 in brass rod, {rod_len:.0f} mm: through the deck, both plinth layers and the walnut "
                            f"cleat under them (25.6 mm socket, epoxied); 20 mm into the deer, cross-pinned.")]
    rp = deer_pt(S["rein_pt"], ox, oz, incline)
    sil = unary_union([core, X(S["antlers"]["A"]), X(S["antlers"]["B"]), X(fa["fore"]), X(fa["hind"]),
                       X(fb["fore"]), X(fb["hind"]), X(S["cheeks"]["A"]), X(fa["mane"])])
    info = dict(rod_xy=(rx, yc), rod_len=rod_len, pin_xz=pin_xz, rein=(rp[0], rp[1]), silhouette=sil,
                rein_y=(yf - tA - 1.0, yb + tA + 1.0))
    return parts, comps, info


# ================================================================== SLEIGH MODULE
SL_L = 126.0               # length (front u = 0 at x = SX0, rear u = L)
SX0 = 52.0 if TWO else 9.0
SL_WI = 58.0               # inside width
SIDE_T = 2 * tA            # each side = two laminated layers of red cast acrylic (red right through, edges too)
SZ = Z_TOP                 # runner bottom sits on the snow deck
SIDE_Y_IN = SL_WI / 2
SIDE_Y_OUT = SIDE_Y_IN + SIDE_T
Z_FLOOR = 16.0             # side bottom = floor bottom (relative to SZ)
Z_SEAT = 40.0              # seat bottom
U_DASH = 20.0
U_SEAT0, U_SEAT1 = SL_L - 46.0, SL_L - 12.0
U_BACK = SL_L - 12.0


def side_profile():
    """Sleigh side in (u, z) relative to (SX0, SZ): rear rising into a back roll, an S-curved arm, a low waist and a
    swan-neck front sweeping up into a forward scroll."""
    L = SL_L
    top = [(L - 3, 18), (L + 2, 50), (L + 3, 76), (L - 2, 88)]
    arm = [(L - 20, 80), (L - 30, 64), (L - 44, 54), (L - 58, 47), (64, 44), (46, 45), (32, 50), (22, 60), (16, 72)]
    poly = Polygon([(22, 16)] + top + [(L - 14, 92), (L - 20, 86)] + arm + [(12, 80), (8, 70), (12, 50), (18, 30)])
    roll = Point(L - 7, 84).buffer(10.0, 48)
    curl = Point(7, 76).buffer(9.6, 48)
    g = unary_union([poly, roll, curl])
    return rr(close(g, 3.0), 1.5)


def scroll_strips():
    """Gold-mirror spiral strips (2.6 mm) glued on the back roll and the front scroll: the scrolls read as scrolls."""
    L = SL_L
    a = LineString(spiral((L - 7.0, 84.0), 1.6, 7.6, 90, 90 + 600, 90)).buffer(1.3)
    b = LineString(spiral((7.0, 76.0), 1.6, 7.2, 90, 90 - 600, 90)).buffer(1.3)
    return a, b


def to_sleigh(g):
    return affinity.translate(g, SX0, SZ)


def runner_profile():
    """Gold-mirror runner in (u, z): rail, rear up-tick, a big front spiral curl, two stanchions, two deck tabs."""
    L = SL_L
    rail = LineString([(L + 2, 7), (L - 6, 2.6), (8, 2.6)]).buffer(2.6, join_style="round")
    curl = LineString(spiral((4.0, 17.0), 14.4, 5.0, -90, -440, 140)).buffer(2.6)
    st = unary_union([box(u - 3.2, 2.6, u + 3.2, 24.0) for u in (36.0, L - 30.0)])
    g = clean(close(unary_union([rail, curl, st]), 1.5), 1.0)
    tabs = unary_union([box(u - 6.0, -tW6, u + 6.0, 0.6) for u in (30.0, L - 26.0)])
    return unary_union([g, tabs]), tabs


def sleigh_parts():
    parts, comps = [], []
    L = SL_L
    side = side_profile()
    floor_tabs_u = [(30.0, 48.0), (80.0, 98.0)]
    dash_tab_z = (26.0, 40.0)
    seat_tab_u = (U_SEAT0 + 8.0, U_SEAT1 - 8.0)
    back_tab_z = (30.0, 60.0)
    slots = unary_union(
        [box(u0 - SC / 2, Z_FLOOR - SC / 2, u1 + SC / 2, Z_FLOOR + tW6 + SC / 2) for u0, u1 in floor_tabs_u]
        + [box(U_DASH - SC / 2, dash_tab_z[0] - SC / 2, U_DASH + tW6 + SC / 2, dash_tab_z[1] + SC / 2),
           box(seat_tab_u[0] - SC / 2, Z_SEAT - SC / 2, seat_tab_u[1] + SC / 2, Z_SEAT + tW6 + SC / 2),
           box(U_BACK - SC / 2, back_tab_z[0] - SC / 2, U_BACK + tW6 + SC / 2, back_tab_z[1] + SC / 2)])
    side_cut = side.difference(slots)
    runner, rtabs = runner_profile()
    # name cartouche (maple 3.2) on the camera-side face: an oval with the family name in script
    cart = ell((L * 0.49, 30.5), 42.5, 13.5, 0, 96)
    name = G.text(FAMILY, FONT_SCRIPT, NAME_CAP, 0.0, 0.0, "center", 0.4).buffer(NAME_WEIGHT)
    nb = name.bounds
    name = affinity.translate(name, L * 0.49 - (nb[0] + nb[2]) / 2, 30.5 - (nb[1] + nb[3]) / 2 + 1.0)
    assert name.within(cart.buffer(-1.2)), "name would be clipped by the cartouche (a clipped stroke reads as a stop)"
    sa, sb = scroll_strips()
    yfo, ybo = -SIDE_Y_OUT, SIDE_Y_IN                 # front side (y < 0) outer face; back side inner face
    parts.append(Part("sleigh_side_inner", RD, to_sleigh(side_cut), poses=[xz(yfo + tA, tA), xz(ybo, tA)],
                      note="Sleigh side, inner lamination, red cast acrylic (2, flip one): back roll, S-arm, low "
                           "waist, swan-neck front scroll; slots for the floor, dash, seat and seat-back tabs."))
    pin = side.buffer(-3.6, join_style="round").exterior.buffer(0.45)
    sc_ = []
    for cx_, s_ in ((L * 0.49 - 44.0, 1), (L * 0.49 + 44.0, -1)):
        sc_.append(LineString(spiral((cx_, 31.0), 1.2, 6.5, 90, 90 + s_ * 520, 70)).buffer(0.45))
        sc_.append(LineString([(cx_ + s_ * 6.5, 31.0), (cx_ + s_ * 12.0, 31.0)]).buffer(0.45))
    for cx_, cz_ in ((L - 26.0, 66.0), (24.0, 62.0)):
        sc_.append(LineString(spiral((cx_, cz_), 1.0, 5.0, 0, 480, 60)).buffer(0.45))
    deco = unary_union([pin] + sc_).difference(cart.buffer(1.0)).difference(runner.buffer(0.8)) \
        .intersection(side.buffer(-1.2))
    deco = deco.difference(Point(L - 7.0, 84.0).buffer(9.0)).difference(Point(7.0, 76.0).buffer(9.0))
    parts.append(Part("sleigh_side_outer_f", RD, to_sleigh(side), engrave=to_sleigh(deco), engrave_render="eng_frost",
                      poses=[xz(yfo, tA)],
                      note="Sleigh side, outer lamination, camera side, red cast acrylic, no slots (hides the tab ends): "
                           "pinstripe and C-scrolls engraved (frosted pale marks). Red right through, edges red."))
    parts.append(Part("sleigh_side_outer_b", RD, to_sleigh(side), engrave=to_sleigh(deco), engrave_face="bottom",
                      engrave_render="eng_frost", poses=[xz(ybo + tA, tA)],
                      note="Sleigh side, outer lamination, far side (file mirrored), same engraving."))
    parts.append(Part("sleigh_cartouche", M3, to_sleigh(cart), engrave=to_sleigh(name), poses=[xz(yfo - tM3, tM3)],
                      note=f"Maple name cartouche on the camera-side face: '{FAMILY}' in script ({NAME_CAP:.0f} mm), "
                           f"engraved dark."))
    parts.append(Part("sleigh_cartouche_back", M3, to_sleigh(cart), poses=[xz(ybo + SIDE_T, tM3)],
                      note="Maple cartouche on the far face (plain)."))
    parts.append(Part("sleigh_scroll_rear", GD, to_sleigh(sa), poses=[xz(yfo - tA, tA), xz(ybo + SIDE_T, tA)],
                      note="Gold-mirror spiral strip on the back roll, both faces."))
    parts.append(Part("sleigh_scroll_front", GD, to_sleigh(sb), poses=[xz(yfo - tA, tA), xz(ybo + SIDE_T, tA)],
                      note="Gold-mirror spiral strip on the front scroll, both faces."))
    parts.append(Part("sleigh_runner", GD, to_sleigh(runner), poses=[xz(yfo - tA, tA), xz(ybo + SIDE_T, tA)],
                      note="Gold-mirror runner (two, flip one): rail, rear tick, front spiral curl and two "
                           "stanchions glued on the side's lower face; two tabs drop into the snow deck."))
    # ---- floor (horizontal, walnut 6.4) with tabs through both side laminations
    fl = box(SX0 + 14.0, -SIDE_Y_IN, SX0 + L - 6.0, SIDE_Y_IN)
    ftabs = unary_union([box(SX0 + u0, SIDE_Y_IN - 0.5, SX0 + u1, SIDE_Y_IN + tA) for u0, u1 in floor_tabs_u]
                        + [box(SX0 + u0, -SIDE_Y_IN - tA, SX0 + u1, -SIDE_Y_IN + 0.5) for u0, u1 in floor_tabs_u])
    parts.append(Part("sleigh_floor", W6, unary_union([fl, ftabs]), poses=[flat(SZ + Z_FLOOR)],
                      note="Sleigh floor, walnut 6.4, four tabs through the sides."))
    seat = box(SX0 + U_SEAT0, -SIDE_Y_IN, SX0 + U_SEAT1, SIDE_Y_IN)
    stabs = unary_union([box(SX0 + seat_tab_u[0], SIDE_Y_IN - 0.5, SX0 + seat_tab_u[1], SIDE_Y_IN + tA),
                         box(SX0 + seat_tab_u[0], -SIDE_Y_IN - tA, SX0 + seat_tab_u[1], -SIDE_Y_IN + 0.5)])
    parts.append(Part("sleigh_seat", W6, unary_union([seat, stabs]), poses=[flat(SZ + Z_SEAT)],
                      note="Seat, walnut 6.4, two tabs through the sides."))
    cush = rr(box(SX0 + U_SEAT0 + 1.5, -SIDE_Y_IN + 1.5, SX0 + U_SEAT1 - 1.0, SIDE_Y_IN - 1.5), 4.0)
    parts.append(Part("sleigh_cushion", GR, cush, poses=[flat(SZ + Z_SEAT + tW6)],
                      note="Green cast-acrylic seat cushion, glued on the seat."))
    zf = SZ + Z_FLOOR + tW6
    dash = Polygon([(-SIDE_Y_IN, zf), (SIDE_Y_IN, zf), (SIDE_Y_IN, SZ + 52.0), (0, SZ + 60.0), (-SIDE_Y_IN, SZ + 52.0)])
    dash = rr(dash, 3.0)
    dtabs = unary_union([box(SIDE_Y_IN - 0.5, SZ + dash_tab_z[0], SIDE_Y_IN + tA, SZ + dash_tab_z[1]),
                         box(-SIDE_Y_IN - tA, SZ + dash_tab_z[0], -SIDE_Y_IN + 0.5, SZ + dash_tab_z[1])])
    parts.append(Part("sleigh_dash", W6, unary_union([dash, dtabs]), poses=[yz(SX0 + U_DASH)],
                      note="Dash board, walnut 6.4, arched top, tabs into the sides; the reins clip to its front."))
    sb_ = Polygon([(-SIDE_Y_IN, zf), (SIDE_Y_IN, zf), (SIDE_Y_IN, SZ + 78.0), (SIDE_Y_IN * 0.55, SZ + 86.0),
                   (0, SZ + 88.0), (-SIDE_Y_IN * 0.55, SZ + 86.0), (-SIDE_Y_IN, SZ + 78.0)])
    sb_ = rr(sb_, 4.0)
    btabs = unary_union([box(SIDE_Y_IN - 0.5, SZ + back_tab_z[0], SIDE_Y_IN + tA, SZ + back_tab_z[1]),
                         box(-SIDE_Y_IN - tA, SZ + back_tab_z[0], -SIDE_Y_IN + 0.5, SZ + back_tab_z[1])])
    parts.append(Part("sleigh_seat_back", W6, unary_union([sb_, btabs]), poses=[yz(SX0 + U_BACK)],
                      note="Seat back, walnut 6.4, arched, tabs into the sides."))
    # ---- gift sack (maple 6.4 cross-slot pair) on the cushion against the seat back
    # a full burlap sack: round belly, gathered neck, flared ruffle top; drawstring and folds engraved
    sack = spline([(-19, 2), (-21, 13), (-17, 25), (-9, 31), (-4.5, 37), (-10, 45), (-5, 43.5), (-2.5, 47),
                   (0, 43.5), (2.5, 47), (5, 43.5), (10, 45), (4.5, 37), (10, 31), (18, 24), (21, 12), (18, 2)], 10)
    sack = clean(sack.intersection(box(-40, 1.0, 40, 60)).union(box(-15, 0, 15, 2)), 1.0)
    tie = unary_union([LineString([(-6.0, 37.5), (6.0, 37.5)]).buffer(1.0),
                       LineString([(3, 37.5), (8, 30.5), (6.5, 25.5)]).buffer(0.7),
                       LineString(spiral((-2, 14), 10, 13, 120, 175, 12)).buffer(0.5),
                       LineString(spiral((3, 12), 9, 12, 20, 70, 12)).buffer(0.5),
                       LineString([(-1.5, 35), (-3.5, 27), (-2, 20)]).buffer(0.5)]).intersection(sack.buffer(-0.8))
    sack_a = sack.difference(box(-tW6 / 2 - SC / 2, -1, tW6 / 2 + SC / 2, 22.0))
    sack_b = rr(sack.intersection(box(-40, -1, 40, 30.0)), 2.0).difference(
        box(-tW6 / 2 - SC / 2, 22.0, tW6 / 2 + SC / 2, 70))   # the belly only: no thin neck beside the slot
    zc = SZ + Z_SEAT + tW6 + tA
    xs = SX0 + (U_SEAT0 + U_SEAT1) / 2 - 2.0
    parts.append(Part("sack_a", M6, affinity.translate(sack_a, xs, zc), engrave=affinity.translate(tie.intersection(sack_a.buffer(-0.8)), xs, zc),
                      poses=[xz(-tW6 / 2, tW6)], note="Gift sack, maple 6.4 (cross-slot half A): drawstring and folds engraved."))
    parts.append(Part("sack_b", M6, affinity.translate(sack_b, 0.0, zc),
                      engrave=affinity.translate(tie.intersection(sack_b.buffer(-0.8)), 0.0, zc),
                      poses=[yz(xs - tW6 / 2)], note="Gift sack, maple 6.4 (cross-slot half B: the belly, for volume)."))
    # ---- a stacked pair of laminated gifts on the floor between dash and seat (they show above the waist)
    gifts = [("gift_big", GR, SX0 + 52.0, -6.0, 26.0, 9, 10.0, GD),
             ("gift_small", M3, SX0 + 53.0, -5.0, 17.0, 5, -14.0, RD)]
    z = zf
    for nm, col, cx, cy, s, n, ang, rcol in gifts:
        t = MATERIALS[col]["t"]
        sq = affinity.rotate(box(cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2), ang, origin=(cx, cy))
        parts.append(Part(nm, col, sq, poses=[flat(z + i * t) for i in range(n)],
                          note=f"Gift box, {n} laminated layers ({n * t:.0f} mm), through-coloured stock."))
        z += n * t
        rib = unary_union([LineString([(cx - s / 2, cy), (cx + s / 2, cy)]).buffer(2.2, cap_style="flat"),
                           LineString([(cx, cy - s / 2), (cx, cy + s / 2)]).buffer(2.2, cap_style="flat")])
        rib = affinity.rotate(rib, ang, origin=(cx, cy)).intersection(sq)
        parts.append(Part(nm + "_ribbon", rcol, rib, poses=[flat(z)],
                          note="Ribbon cross on the gift (" + ("gold mirror" if rcol == GD else "red acrylic") + ")."))
        z += tA
    deck_tabs = [affinity.translate(t, SX0, SZ) for t in G.polys(rtabs)]
    info = dict(dash_front=(SX0 + U_DASH, SZ + 50.0), runner_tabs=deck_tabs,
                runner_y=((yfo - tA, yfo), (ybo + SIDE_T, ybo + SIDE_T + tA)))
    return parts, comps, info


# ================================================================== SCENERY
ARCH_Y = 50.0
SWOOP_BACK_Y = 40.0
SWOOP_FRONT_Y = -56.0


def arch_shape():
    """Clear night-sky arch: a 34 mm band from the left end of the base, over the team, to the right end."""
    a_o, b_o, a_i, b_i = (178.0, 212.0, 144.0, 178.0) if TWO else (135.0, 200.0, 101.0, 166.0)
    cx = 2.0 if TWO else 0.0

    def half_ell(a, b, n=180):
        return [(cx + a * math.cos(math.radians(t)), Z_TOP + b * math.sin(math.radians(t))) for t in
                [180.0 * i / n for i in range(n + 1)]]
    outer = half_ell(a_o, b_o)
    inner = half_ell(a_i, b_i)[::-1]
    band = Polygon(outer + inner)
    feet = unary_union([box(cx + s * (a_o + a_i) / 2 - 10.0, Z_TOP - tW6, cx + s * (a_o + a_i) / 2 + 10.0, Z_TOP + 1)
                        for s in (-1, 1)])
    # star cut-outs along the band's middle line
    holes = []
    for i, t in enumerate((24, 66, 80, 96, 111, 126, 141, 156)):          # none under the moon (44 deg)
        a = math.radians(t)
        am, bm = (a_o + a_i) / 2, (b_o + b_i) / 2
        p = (cx + am * math.cos(a) + (4.0 if i % 2 else -4.0) * math.cos(a),
             Z_TOP + bm * math.sin(a) + (4.0 if i % 2 else -4.0) * math.sin(a))
        r = 5.5 if i % 3 else 7.0
        holes.append(G.star(p[0], p[1], r, r * 0.45, 5, 90 + t * 0.3))
    band = band.difference(unary_union(holes))
    # frosted star trail (engraved): the flight path, a wavy line of dots with a four-point sparkle every 6th dot,
    # from the right foot over the top to the left foot, clear of the holes, the moon and the glued stars
    am, bm = (a_o + a_i) / 2, (b_o + b_i) / 2
    trail = []
    n = 110
    for i in range(n + 1):
        t = math.radians(8 + 164 * i / n)
        off = 7.5 * math.sin(i * 0.33)
        x, z = cx + (am + off) * math.cos(t), Z_TOP + (bm + off) * math.sin(t)
        if i % 6 == 3:
            sp = G.star(x, z, 2.8, 0.9, 4, 45)
            trail.append(sp)
        else:
            trail.append(Point(x, z).buffer(0.55 + 0.35 * (i % 2), 12))
    keep_out = unary_union([h.buffer(1.5) for h in holes] + [Point(cx + am * math.cos(math.radians(44)),
                                                                   Z_TOP + bm * math.sin(math.radians(44))).buffer(23)]
                           + [Point(cx + am * math.cos(math.radians(t)), Z_TOP + bm * math.sin(math.radians(t)))
                              .buffer(10.5) for t in (30, 88, 146)])
    trail = unary_union(trail).difference(keep_out).intersection(band.buffer(-1.5))
    ARCH_TRAIL[0] = trail
    return unary_union([band, feet]), feet, (cx, a_o, b_o, a_i, b_i)


ARCH_TRAIL = [None]


def swoop_back():
    X0, X1 = PL[0], PL[1]
    n = int((X1 - X0 - 12.0) / 4.0)
    xs = [X0 + 6.0 + i * 4.0 for i in range(n + 1)]
    top = []
    for x in xs:
        f = (x - xs[0]) / (xs[-1] - xs[0])
        z = 12.0 + 26.0 * f ** 1.6 + 4.0 * math.sin(f * 11.0)
        top.append((x, Z_TOP + z))
    g = Polygon([(xs[0], Z_TOP)] + top + [(xs[-1], Z_TOP)])
    crest = LineString(spiral((X1 - 22.0, Z_TOP + 46.0), 12.0, 4.0, 200, -60, 60)).buffer(4.0)
    g = rr(close(unary_union([g, crest]), 3.0), 1.5).intersection(box(X0 + 2, Z_TOP, X1 - 4, 400))
    tabs = unary_union([box(x - 9.0, Z_TOP - tW6, x + 9.0, Z_TOP + 1) for x in (-0.69 * X1, 0.0, 0.69 * X1)])
    return unary_union([g, tabs]), tabs


def swoop_front():
    xa, xb = PL[0] + 76.0, SX0 + 126.0
    n = int((xb - xa) / 4.0)
    xs = [xa + i * 4.0 for i in range(n + 1)]
    top = []
    for x in xs:
        f = (x - xa) / (xs[-1] - xa)
        z = 13.0 + 12.0 * math.sin(f * 6.2 + 0.5) ** 2 + 4.0 * math.sin(f * 17.0) - 3.0 * f
        top.append((x, Z_TOP + z))
    g = Polygon([(xs[0], Z_TOP)] + top + [(xs[-1], Z_TOP)])
    spray = unary_union([ell((SX0 - 6.0, Z_TOP + 22.0), 13.0, 9.0, 30), ell((SX0 - 20.0, Z_TOP + 33.0), 7.0, 5.5, 10),
                         ell((SX0 - 31.0, Z_TOP + 40.0), 4.6, 4.0, 0), ell((SX0 - 39.0, Z_TOP + 45.0), 3.2, 3.0, 0),
                         ell((SX0 + 8.0, Z_TOP + 28.0), 6.0, 5.0, -20)])
    g = rr(close(unary_union([g, spray]), 3.0), 1.5).intersection(box(xa - 4, Z_TOP, xb, 400))
    g = clean(g, 1.0)
    tabs = unary_union([box(x - 9.0, Z_TOP - tW6, x + 9.0, Z_TOP + 1) for x in (PL[0] + 98.0, SX0 - 22.0, SX0 + 98.0)])
    return unary_union([g, tabs]), tabs


def scenery_parts():
    parts = []
    arch, afeet, (cx, a_o, b_o, a_i, b_i) = arch_shape()
    parts.append(Part("sky_arch", CL, arch, engrave=ARCH_TRAIL[0], poses=[xz(ARCH_Y, tA)],
                      note="Clear cast-acrylic night-sky arch, star cut-outs and a frosted engraved star trail; two feet tab into "
                           "the snow deck and the upper walnut layer."))
    # gold stars on the arch face, silver moon on its right shoulder
    am, bm = (a_o + a_i) / 2, (b_o + b_i) / 2
    sposes = []
    for t in (30, 88, 146):
        a = math.radians(t)
        sposes.append(Pose((cx + am * math.cos(a), ARCH_Y, Z_TOP + bm * math.sin(a)), XZ))
    parts.append(Part("sky_star", GD, G.star(0, 0, 9.0, 4.4, 5, 90), poses=sposes,
                      note="Gold-mirror star (18 mm), 3 glued on the arch face."))
    a = math.radians(44)
    am, bm = (a_o + a_i) / 2, (b_o + b_i) / 2
    mc = (cx + am * math.cos(a), Z_TOP + bm * math.sin(a))
    moon = Point(mc).buffer(21.0, 96).difference(Point(mc[0] + 9.0, mc[1] + 6.0).buffer(17.5, 96))
    moon = clean(moon, 1.0)
    parts.append(Part("sky_moon", SV, moon, poses=[xz(ARCH_Y - tA, tA)],
                      note="Silver-mirror crescent moon (42 mm) glued on the arch's right shoulder."))
    sb, sbt = swoop_back()
    parts.append(Part("snow_back", FR, sb, poses=[xz(SWOOP_BACK_Y, tA)],
                      note="Frosted acrylic snow swoop behind the sleigh, rising to a curling crest; three tabs."))
    sf, sft = swoop_front()
    parts.append(Part("snow_front", FR, sf, poses=[xz(SWOOP_FRONT_Y, tA)],
                      note="Frosted acrylic front drift with the snow spray kicked up at the runners; three tabs."))
    # signpost: walnut post + maple arrow board, front left under the lead deer
    px, py = (-156.0, -46.0) if TWO else (-118.0, -46.0)
    post = unary_union([box(px - 4.5, Z_TOP, px + 4.5, Z_TOP + 78.0),
                        Polygon([(px - 4.5, Z_TOP + 78.0), (px + 4.5, Z_TOP + 78.0), (px, Z_TOP + 84.0)]),
                        box(px - 3.0, Z_TOP - tW6, px + 3.0, Z_TOP + 1)])
    parts.append(Part("sign_post", W6, post, poses=[xz(py, tW6)],
                      note="Signpost, walnut 6.4, tab into the deck."))
    bw, bh = 66.0, 14.0
    bz = Z_TOP + 62.0
    board = Polygon([(px - 14.0, bz), (px + bw - 22.0, bz), (px + bw - 14.0, bz + bh / 2), (px + bw - 22.0, bz + bh),
                     (px - 14.0, bz + bh)])
    board = rr(board, 1.2)
    txt = G.text(SIGN_TEXT, FONT_SIGN, SIGN_CAP, 0, 0, "center", 0.4)
    tb = txt.bounds
    bc = board.centroid
    txt = affinity.translate(txt, bc.x - 3.0 - (tb[0] + tb[2]) / 2, bz + bh / 2 - (tb[1] + tb[3]) / 2)
    parts.append(Part("sign_board", M3, board, engrave=txt.intersection(board.buffer(-0.8)),
                      poses=[xz(py - tM3, tM3)], note=f"Maple arrow board '{SIGN_TEXT}' ({SIGN_CAP} mm), engraved."))
    slots = dict(arch=[(f, ARCH_Y, tA) for f in G.polys(afeet)], snow_back=[(f, SWOOP_BACK_Y, tA) for f in G.polys(sbt)],
                 snow_front=[(f, SWOOP_FRONT_Y, tA) for f in G.polys(sft)],
                 sign=[(box(px - 3.0, 0, px + 3.0, 1), py, tW6)])
    return parts, slots, dict(sign_text=txt)


# ================================================================== BASE
def band_text():
    return G.text(BAND_FMT.format(F=FAMILY.upper(), Y=YEAR), FONT_BAND, BAND_CAP, 0.0, 0.0, "center", 0.5)


def base_parts(rods, tab_slots):
    """rods: [(x, y)], tab_slots: [(x0, x1, y0, y1, depth_layers)] rectangles in plan for tabs into the deck."""
    parts = []
    x0, x1, y0, y1 = PL
    plinth = rr(box(x0, y0, x1, y1), PL_R)
    holes = unary_union([Point(x, y).buffer(ROD_HOLE / 2, 32) for x, y in rods])
    slots_plan = unary_union([box(a - SC / 2, c - SC / 2, b + SC / 2, d + SC / 2) for a, b, c, d in tab_slots])
    parts.append(Part("plinth_lower", W6, plinth.difference(holes), poses=[flat(Z_W1)],
                      note="Walnut plinth, lower layer: rod holes."))
    feet = [(x0 + 18.0, y0 + 16.0), (x1 - 18.0, y0 + 16.0), (x0 + 18.0, y1 - 16.0), (x1 - 18.0, y1 - 16.0)]
    parts.append(Part("foot", W6, rr(box(-10, -8, 10, 8), 4.0), poses=[flat(Z_CLEAT)] if False else
                      [Pose((fx, fy, Z_CLEAT)) for fx, fy in feet],
                      note="Walnut foot (4), glued under the plinth corners: the base floats 6.4 mm above the desk "
                           "(shadow line); felt pad under each."))
    parts.append(Part("rod_cleat", W6, Point(0, 0).buffer(13.0, 64).difference(Point(0, 0).buffer(ROD_HOLE / 2, 32)),
                      poses=[Pose((x, y, Z_CLEAT)) for x, y in rods],
                      note="Walnut rod cleat (2), glued under the plinth at each rod: the rods pass through deck, "
                           "both plinth layers and the cleat, a 25.6 mm epoxied socket, ends flush underneath."))
    parts.append(Part("plinth_upper", W6, plinth.difference(holes), poses=[flat(Z_W2)],
                      note="Walnut plinth, upper layer: rod holes (6.55 mm)."))
    # maple snow deck: inset 7 mm with a soft drift edge front and back so it reads as snow on the walnut
    pts = []
    xa, xb = x0 + 8.0, x1 - 8.0
    n = 60
    for i in range(n + 1):
        x = xa + (xb - xa) * i / n
        pts.append((x, y0 + 9.0 + 3.0 * math.sin(i * 0.9) + 1.5 * math.sin(i * 2.3)))
    for i in range(n + 1):
        x = xb - (xb - xa) * i / n
        pts.append((x, y1 - 7.0 - 2.5 * math.sin(i * 0.8 + 1.0)))
    deck = rr(Polygon(pts), 6.0)
    deck = deck.difference(holes).difference(slots_plan)
    parts.append(Part("snow_deck", M6, deck, poses=[flat(Z_DECK)],
                      note="Maple 6.4 snow deck with a drift edge, inset on the walnut plinth: rod holes and the tab "
                           "slots for the runners, arch, snow swoops and signpost."))
    # brass band on the plinth's front edge (two walnut layers = 12.8 mm face)
    txt = band_text()
    tb = txt.bounds
    bw = min(250.0, tb[2] - tb[0] + 26.0)
    band = rr(box(-bw / 2, 0.6, bw / 2, 2 * tW6 - 0.6), 0.8)
    txt = affinity.translate(txt, -(tb[0] + tb[2]) / 2, tW6 - (tb[1] + tb[3]) / 2)
    band = affinity.translate(band, 0, Z_W1)
    txt = affinity.translate(txt, 0, Z_W1)
    parts.append(Part("nameplate", BAND, band, engrave=txt, poses=[xz(y0 - 0.5, 0.5)],
                      note=f"Satin brass-look band (laser-markable anodised aluminium, brushed gold, marks black) on "
                           f"the plinth's front edge: '{BAND_FMT.format(F=FAMILY.upper(), Y=YEAR)}' ({BAND_CAP} mm)."))
    return parts, dict(band_text=txt)


# ================================================================== ASSEMBLY
LEAD = dict(ox=-106.0, oz=Z_TOP + 150.0, incline=14.0, yc=-24.0) if TWO else \
    dict(ox=-50.0, oz=Z_TOP + 122.0, incline=14.0, yc=-10.0)
SECOND = dict(ox=2.0, oz=Z_TOP + 86.0, incline=9.0, yc=0.0)          # two-deer variant only


def reins(a, b, sag, n):
    """Ball-chain path from a to b (x, y, z) with a parabolic sag; returns ball poses."""
    out = []
    L = math.dist(a, b)
    k = max(2, int(L / 3.2))
    pts = []
    for i in range(k + 1):
        f = i / k
        p = [a[j] + (b[j] - a[j]) * f for j in range(3)]
        p[2] -= sag * 4 * f * (1 - f)
        pts.append(p)
    for i in range(len(pts)):
        p = pts[i]
        q = pts[min(i + 1, len(pts) - 1)] if i < len(pts) - 1 else pts[i - 1]
        d = [q[j] - p[j] for j in range(3)]
        if i == len(pts) - 1:
            d = [-c for c in d]
        h = math.hypot(d[0], d[1])
        rot_y = math.degrees(math.atan2(h, d[2]))
        rot_z = math.degrees(math.atan2(d[1], d[0]))
        out.append(Pose(tuple(p), (0.0, rot_y, rot_z)))
    return out


def build():
    parts, comps = [], []
    d1p, d1c, d1 = deer_parts("lead", **LEAD)
    d2p, d2c, d2 = deer_parts("second", **SECOND) if TWO else ([], [], None)
    sp, sc_, sinfo = sleigh_parts()
    scp, slots, scinfo = scenery_parts()
    parts += d1p + d2p + sp + scp
    comps += d1c + d2c + sc_
    # deck slots: every tab that drops into the maple deck (plan rectangles)
    tabs = []
    for t in sinfo["runner_tabs"]:
        bx = t.bounds
        for ya, yb in sinfo["runner_y"]:
            tabs.append((bx[0], bx[2], ya, yb))
    for key in ("arch", "snow_back", "snow_front", "sign"):
        for f, yf, t in slots[key]:
            bx = f.bounds
            tabs.append((bx[0], bx[2], yf, yf + t))
    bp, binfo = base_parts([d1["rod_xy"]] + ([d2["rod_xy"]] if TWO else []), tabs)
    parts = bp + parts
    # reins: brass-tone ball chain, both faces: dash -> second deer's rein loop -> lead deer's rein loop
    balls = []
    dx, dz = sinfo["dash_front"]
    for s in (-1, 1):
        a = (dx - 1.0, s * (SIDE_Y_IN - 6.0), dz - 6.0)
        if not TWO:
            r1 = d1["rein"]
            balls += reins(a, (r1[0], d1["rein_y"][0 if s < 0 else 1], r1[1]), 12.0, 0)
            continue
        r2 = d2["rein"]
        b = (r2[0], d2["rein_y"][0 if s < 0 else 1], r2[1])
        balls += reins(a, b, 10.0, 0)
        r1 = d1["rein"]
        c = (r1[0], d1["rein_y"][0 if s < 0 else 1], r1[1])
        b2 = (b[0] - 4.0, b[1], b[2] + 2.0)
        balls += reins(b2, c, 8.0, 0)
    comps.append(Component("rein_chain", "cyl", (1.2, 2.3), "brass", balls,
                           note="Brass-tone ball chain 2.4 mm (bought), two reins per face, clipped to the dash and the "
                                "red rein loops."))
    dd = (d1, d2) if TWO else (d1,)
    info = dict(text=dict(nameplate=binfo["band_text"]), deer=dd, sleigh=sinfo,
                silhouettes=tuple(d["silhouette"] for d in dd))
    return parts, comps, info


# ------------------------------------------------------------------ costing (runtime EXTRAS; costing.py untouched)
# ESTIMATE. Ships ASSEMBLED (rods epoxied and cross-pinned) in a two-piece die-cut foam cradle: +$1.50 over the
# round-2 foam. One-deer: 1 rod, 1 pin, 45 cm chain.
EXTRAS_COST = 15.5 if TWO else 12.5
EXTRAS = (EXTRAS_COST,
          ("2 brass rods 1/4 in (185 + 120 mm), each" if TWO else "1 brass rod 1/4 in (155 mm),") +
          " cross-drilled 1/16 in 7 mm below the tip, " + ("2 brass cross pins" if TWO else "1 brass cross pin") +
          " 1/16 x 25 mm, " + ("60" if TWO else "45") + " cm brass-tone 2.4 mm ball chain + 4 connectors, "
          "wood glue + acrylic-safe CA + 5 min epoxy (rod sockets), 4 felt pads, " +
          ("400 x 200 x 300" if TWO else "330 x 200 x 290") + " box with a two-piece die-cut foam cradle "
          "(ships assembled), card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def text_lines():
    """(string, cap mm) of every text line, for the truck anchor's naive-box text billing (x3)."""
    return [(BAND_FMT.format(F=FAMILY.upper(), Y=YEAR), BAND_CAP), (FAMILY, NAME_CAP), (SIGN_TEXT, SIGN_CAP)]


@product
def reindeer_and_sleigh():
    parts, comps, info = build()
    n_pieces = sum(p.qty for p in parts)
    W = PL[1] - PL[0]
    rods = [c.dims[1] for c in comps if c.name.endswith("_rod")]
    if TWO:
        summary = (f"Reindeer and Sleigh (two-deer variant), {W:.0f} x 144 mm base. Two harnessed reindeer leap on "
                   "brass rods, pulling a red sleigh named for the family, under a clear star-cut sky arch with a "
                   "silver moon; stepped walnut/maple base with a gold name band.")
    else:
        summary = (f"Reindeer and Sleigh, {W:.0f} x 144 mm base, about 255 mm tall. One reindeer in a mid-leap pull "
                   "on a brass rod: walnut body in three depths, long engraved hair combed along the muscles, a "
                   "scalloped maple throat mane, red harness with gold bells and two different maple antlers. It "
                   "pulls a red sleigh with the family name in a maple cartouche, off a frosted snow drift, under a "
                   "clear sky arch with a frosted star trail, gold stars and a silver-mirror moon; NORTH POLE "
                   "signpost; stepped walnut/maple base with a gold name band.")
    return Product(
        SLUG, "Reindeer and Sleigh", PRICE, "holiday", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=[(f"2 x brass rod 1/4 in (6.35 mm): {rods[0]:.0f} mm (lead), {rods[1]:.0f} mm (second)"
                   if TWO else f"1 x brass rod 1/4 in (6.35 mm), {rods[0]:.0f} mm") +
                  ", cross-drilled 1/16 in; 1/16 in brass cross pin per rod",
                  ("60" if TWO else "45") + " cm brass-tone ball chain 2.4 mm + 4 connectors (reins)",
                  "Wood glue 10 ml, acrylic-safe CA 3 g, 5-minute epoxy 2 ml (rod sockets); 4 felt pads"],
        assembly=["(see BUILD_NOTES.md: numbered steps)"],
        sample_text=f"{FAMILY} (sleigh) / {BAND_FMT.format(F=FAMILY.upper(), Y=YEAR)} (band) / {SIGN_TEXT}",
        personalization="Family name: sleigh cartouche (script, up to ~8 characters at 18 mm) and the gold band; "
                        "year on the band. See personalization.json (hook personalize()).",
        process_notes=f"{len(parts)} distinct parts, {n_pieces} pieces.")


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(p.qty for p in parts), "pieces")
    from export import min_web
    for p in parts:
        w = min_web(p.shape)
        flag = "  <-- THIN" if w < 2.0 else ""
        print(f"  {p.name:22} {p.material:16} x{p.qty:<2} min web {w:4.1f} mm  "
              f"{(p.shape.bounds[2] - p.shape.bounds[0]):6.1f} x {(p.shape.bounds[3] - p.shape.bounds[1]):6.1f}{flag}")
