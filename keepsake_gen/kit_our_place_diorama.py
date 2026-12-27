"""our-place-diorama "Our Place" (anchor-class rebuild; merges diamond-anniversary-plaque + elopement-landscape-plaque,
REBUILD_PLAN.md section 5; process anchor_build_brief_1224.md). Built new 12-26 (round 2 the same day); copies
techniques (not files) from the haunted-pumpkin-patch, snowman-scene and bass kits and edits nothing shared. The two
source kits are untouched.

THE MOMENT: a couple stand on a little maple point at the edge of a blue mountain lake, foreheads touching, eyes
closed: his arm round her waist, her hand on his chest, her veil caught by the wind and sweeping behind them both.
Behind them three ridges recede to snowy peaks, and in a notch between two opal peaks two interlocked brass rings sit
like the sun over the place where they married.

THE COUPLE (the hero) are layered silhouette figures (the bass recipe: through-coloured stock, 2-3 layers, engraved
detail), standing upright in two planes on a slight diagonal to each other (6 deg), each on its own tabs:
  * bride (front plane): satin opal white 6 mm cast acrylic gown silhouette (lace scallops and sprigs on the bodice,
    fold lines in the skirt and train, engraved: frosted white lines); a 3 mm solid-maple layer for her face, swept-up
    hair with its bun, neck, shoulders and the arm to his chest (closed eye, brow, lips, hair strands engraved); a
    3 mm satin opal overskirt drape (fold lines engraved).
  * groom (behind her): solid walnut 6.4 mm suit silhouette (hair strands, trouser creases and soles engraved); a
    3.2 mm solid-maple face, neck and shirt-front layer (closed eye, brow, lips); a 3.2 mm solid walnut jacket and
    sleeve layer (lapel, buttons, pocket, waist seam, elbow crease and cuff engraved).
  * the veil: one wavy 3 mm satin opal ribbon glued to the back of the groom, rising from behind her bun over both
    heads and down his back (glued there), its tail sweeping out and up behind them in the wind (no tab).
Seven pieces in all; the figures ship glued up.

THE PLACE: a solid-maple shore deck with a translucent blue cast-acrylic lake opening that widens to the front-left;
the couple's point runs out into it right of centre; ripple lines engraved in the maple round the shore. Three
receding ridge plates, each curving down into the deck at both ends, tabbed through the deck: walnut foothills with a
pine treeline and engraved strata, a lower solid-maple range with engraved rock strata and a snowline, and satin opal
snow peaks at the back (light couloir lines engraved, frosted) with the round ring notch between two peaks. Cross-slot
walnut pines, one in each front corner.

THE RINGS: two 32 mm brass bands sliced from brass tube. Ring B is saw-slit once, sprung through ring A and the slit
closed with epoxy (no solder); the pair stands in the opal peaks' notch with B's slit turned down into the notch.

BASE: two flush solid-walnut plinth layers (12.8 mm front face with the brass name band: names, place, date) and the
solid-maple shore deck inset 6 mm (the step).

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
from model import MATERIALS, SLOT_CLEARANCE, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "our-place-diorama"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
# Coloured cast acrylic: as the pumpkin / truck kits (COSTING.md convention), set at runtime, never in costing.py.
_COL = ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm; set at runtime)", "ponoko")
MATERIALS.setdefault("acrylic_opal_3", dict(
    t=3.0, label="Cast acrylic, satin opal white 3 mm (LED-diffusing, ~50 % light transmission, satin both sides; "
                 "through-coloured)", render="acrylic_frost", laser=True))
costing.RATES.setdefault("acrylic_opal_3", _COL)
MATERIALS.setdefault("acrylic_opal_6", dict(
    t=6.0, label="Cast acrylic, satin opal white 6 mm (LED-diffusing, satin both sides; through-coloured)",
    render="acrylic_frost", laser=True))
costing.RATES.setdefault("acrylic_opal_6", ("Ponoko", 12.0, 0.25, "ESTIMATE (clear 6 mm $10/sqft + 20 % for "
                                            "colour, as the 3 mm opal over clear; cut as clear 6 mm; set at runtime)",
                                            "ponoko"))
MATERIALS.setdefault("acrylic_blue_3", dict(
    t=3.0, label="Cast acrylic, translucent blue 3 mm (Ponoko stock colour, through-coloured)",
    render="acrylic_clear", laser=True))
costing.RATES.setdefault("acrylic_blue_3", _COL)
# solid hardwood wherever an edge shows (ply would show pale core plies on every cut edge: gate line 2)
MATERIALS.setdefault("walnut_solid_6", dict(t=6.4, label='Solid black walnut 1/4" (6.4 mm), S2S, not ply',
                                            render="walnut", laser=True))
costing.RATES.setdefault("walnut_solid_6", ("Pololu", 14.0, 0.25, "ESTIMATE (solid hardwood 1/4 in: walnut ply "
                                            "$10/sqft + 40 %; cut as 6 mm hardwood)", "estimate"))
MATERIALS.setdefault("walnut_solid_3", dict(t=3.2, label='Solid black walnut 1/8" (3.2 mm), S2S, not ply',
                                            render="walnut", laser=True))
costing.RATES.setdefault("walnut_solid_3", ("Pololu", 11.0, 0.15, "ESTIMATE (solid hardwood 1/8 in: walnut ply "
                                            "$8/sqft + 40 %; cut as 3 mm)", "estimate"))
MATERIALS.setdefault("maple_solid_3", dict(t=3.2, label='Solid hard maple 1/8" (3.2 mm), S2S, not ply',
                                           render="maple", laser=True))
costing.RATES.setdefault("maple_solid_3", ("Pololu", 11.0, 0.15, "ESTIMATE (solid hardwood 1/8 in: maple ply "
                                           "$8/sqft + 40 %)", "estimate"))
# brass bands sliced from brass tube: not laser-cut, costed as a bought blank (BLANKS, set at runtime)
MATERIALS.setdefault("brass_ring_tube", dict(t=4.0, label="Brass band 32 mm OD x 0.8 mm wall x 4 mm wide, sliced "
                                             "from 1-1/4 in brass tube, polished + clear-lacquered", render="brass",
                                             laser=False))
costing.BLANKS.setdefault("brass_ring_tube", (2.25, "ESTIMATE (1-1/4 in x 0.032 in brass tube ~$14/ft -> 4 mm slice "
                                              "~$0.20 + saw, deburr, polish, lacquer; ring B's slit and epoxy are "
                                              "in the workshop labour)", "hobby-metal tube"))

OP, OP6, BL = "acrylic_opal_3", "acrylic_opal_6", "acrylic_blue_3"
WS6, WS3, MS3, BR, RING = "walnut_solid_6", "walnut_solid_3", "maple_solid_3", "brass_plate", "brass_ring_tube"
tA, tA6, tW, t3 = 3.0, 6.0, 6.4, 3.2

# ------------------------------------------------------------------ text (personalization)
NAME1, NAME2 = "Emma", "James"
DATE = "14 June 2025"
PLACE = "Silver Lake"
FONT_BAND = "fraunces_medium"
G.FONTS.setdefault(FONT_BAND, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
BAND_CAP = 6.0                 # Fraunces Medium, mixed case, one line
BAND_W, BAND_H = 190.0, 10.0
BAND_TEXT_MAX = BAND_W - 10.0
PRICE = 257          # from our_place_diorama_cost.py (finish pass): lowest whole $ with >= 52 % at batch 10


def band_text():
    return f"{NAME1} & {NAME2} \u00b7 {PLACE} \u00b7 {DATE}"


def band_lines():
    return [(band_text(), BAND_CAP)]


# ------------------------------------------------------------------ geometry helpers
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


def catmull_closed(pts, n=6):
    """Closed Catmull-Rom outline through the traced points."""
    P = list(pts)
    m = len(P)
    out = []
    for i in range(m):
        p0, p1, p2, p3 = P[i - 1], P[i], P[(i + 1) % m], P[(i + 2) % m]
        for k in range(n):
            t = k / n
            t2, t3_ = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3_) for j in range(2)))
    return Polygon(out).buffer(0)


def limb(ctrl, n=8):
    """A tapered limb: hull-chained circles along a smooth spine [(x, z, half-width)]."""
    pts = catmull(ctrl, n)
    hulls = []
    for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
        hulls.append(MultiPoint(list(Point(x0, y0).buffer(r0, 16).exterior.coords) +
                                list(Point(x1, y1).buffer(r1, 16).exterior.coords)).convex_hull)
    return unary_union(hulls)


def score(pts, w=0.4, n=6):
    """An engraved score line (a filled strip w mm wide) along a smooth curve."""
    return LineString(catmull(pts, n) if len(pts) > 2 else pts).buffer(w / 2, quad_segs=4)


def arc(c, r, a0, a1, w=0.4, n=16):
    return score([(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
                   c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)], w, 2)


def hash01(*a):
    v = math.sin(sum((i + 1) * 12.9898 * x for i, x in enumerate(a)) + 78.233) * 43758.5453
    return v - math.floor(v)


def rrect(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r).buffer(r, quad_segs=16)


def vpose_t(cx, cy, z0, phi, t, yc=0.0):
    """Upright plate (local x along the plane, local y up, engraved face toward the rotated -Y), its mid-plane
    through (cx, cy) shifted yc along the rotated +Y; yaw phi (deg). Blender XYZ (90, 0, phi)."""
    a = math.radians(phi)
    dx, dy = -math.sin(a) * (yc + t / 2), math.cos(a) * (yc + t / 2)
    return Pose((cx + dx, cy + dy, z0), (90.0, 0.0, phi))


def interp(z, table):
    """Piecewise-linear lookup in [(z, v), ...]."""
    if z <= table[0][0]:
        return table[0][1]
    for (z0, v0), (z1, v1) in zip(table, table[1:]):
        if z <= z1:
            u = (z - z0) / (z1 - z0)
            return v0 + (v1 - v0) * u
    return table[-1][1]


class Xf:
    """Rotations [(deg, pivot)], an optional mirror, then a shift along x: design frame -> couple frame."""

    def __init__(self, rots, dx, mirror=False):
        self.rots, self.dx, self.mirror = rots, dx, mirror

    def __call__(self, g):
        for ang, piv in self.rots:
            g = affinity.rotate(g, ang, origin=piv)
        if self.mirror:
            g = affinity.scale(g, -1, 1, origin=(0, 0))
        return affinity.translate(g, self.dx, 0)


# ------------------------------------------------------------------ the couple: layered silhouettes
# Traced profiles (mm, about 1:18). Heads face +x with the ear at the origin; bodies are drawn facing +x with the stance
# centre at x = 0 and the feet on z = 0 (the deck top). Couple frame: x along the bride's plane, the groom on the left
# facing +x, the bride (mirrored) on the right facing -x.
MALE_HEAD = [(-1.0, 7.7), (2.6, 7.3), (5.0, 5.6), (6.3, 3.4), (6.6, 1.6), (6.15, 0.8), (6.9, -0.5), (7.7, -1.8),
             (7.3, -2.35), (6.5, -2.5), (6.9, -3.1), (6.4, -3.55), (6.75, -3.95), (6.0, -4.6), (6.6, -5.4),
             (5.4, -6.2), (2.8, -5.7), (2.4, -9.0), (-3.6, -9.0), (-4.6, -4.2), (-6.7, -1.2), (-7.1, 2.0),
             (-5.8, 5.5), (-3.6, 7.3)]
MALE_HAIR = [(6.2, 3.4), (5.4, 5.4), (2.8, 7.5), (-1.0, 8.2), (-4.0, 7.6), (-6.4, 5.6), (-7.6, 1.8), (-7.0, -1.6),
             (-5.2, -3.6), (-3.2, -3.2), (-1.0, -1.4), (0.9, -1.0), (1.6, 1.2), (3.2, 3.2), (5.0, 3.9)]
FEMALE_HEAD = [(-1.4, 7.2), (2.4, 6.9), (4.6, 5.2), (5.8, 3.0), (5.95, 1.4), (5.55, 0.75), (6.15, -0.4),
               (7.0, -1.65), (6.55, -2.1), (5.8, -2.2), (6.25, -2.85), (5.75, -3.25), (6.15, -3.75), (5.4, -4.35),
               (5.8, -5.0), (4.7, -5.7), (2.4, -5.1), (2.0, -8.6), (-3.2, -8.6), (-4.2, -4.0), (-6.2, -1.2),
               (-6.6, 2.0), (-5.4, 5.2), (-3.6, 6.8)]
FEMALE_HAIR = [(5.75, 3.0), (4.8, 5.4), (2.4, 7.4), (-1.4, 7.9), (-4.6, 7.0), (-6.6, 4.4), (-7.2, 1.2), (-6.4, -1.8),
               (-4.4, -3.2), (-2.4, -2.4), (-0.6, -0.4), (1.2, 0.6), (2.6, 2.4), (4.4, 3.4)]
BUN = ((-5.6, 5.4), 3.3)

LEAN_G, NOD_G = -7.0, -26.0              # he leans in from the hip and bows his head to her forehead
HIP_G, NOD_PIV_G, HEAD_G = (0.0, 47.0), (-0.4, 86.6), (-0.2, 92.4)
LEAN_B, TILT_B = -7.0, 10.0              # she leans in from the waist and lifts her face to his
WAIST_B, TILT_PIV_B, HEAD_B = (0.0, 58.0), (-0.2, 80.2), (0.0, 86.0)
GX0, BX0 = -12.0, 8.0                    # stance centres in the couple frame (foreheads overlap ~2 mm at the brow)
ENG_W = 0.4                              # engraved score-line width


def groom_design(gx=GX0):
    lean = Xf([(LEAN_G, HIP_G)], gx)
    hx = Xf([(NOD_G, NOD_PIV_G), (LEAN_G, HIP_G)], gx)
    legx = Xf([], gx)
    torso = catmull_closed([(-6.2, 82.6), (-8.0, 78.5), (-8.7, 71.0), (-7.7, 62.5), (-8.1, 55.0), (-9.6, 46.6),
                            (-6.5, 45.5), (-1.0, 45.3), (4.0, 45.6), (7.9, 46.4), (7.2, 52.0), (6.4, 58.5),
                            (7.1, 64.5), (8.1, 71.0), (7.6, 77.0), (5.4, 81.4), (2.8, 83.6), (-3.6, 85.0)], 6)
    neck = Polygon([(-3.2, 83.0), (2.8, 82.6), (3.2, 88.5), (-3.0, 89.0)])
    head0 = affinity.translate(catmull_closed(MALE_HEAD, 6), *HEAD_G)
    hair0 = affinity.translate(catmull_closed(MALE_HAIR, 6), *HEAD_G).intersection(head0.buffer(0.6))
    head0 = unary_union([head0, hair0])
    arm = limb([(0.6, 80.0, 3.1), (6.2, 72.8, 2.9), (11.6, 65.8, 2.75), (19.0, 63.8, 2.4), (25.8, 62.4, 2.15)])
    hand = catmull_closed([(25.0, 64.0), (27.6, 64.2), (29.4, 63.4), (29.9, 61.9), (29.0, 60.6), (27.2, 60.3),
                           (25.2, 60.6)], 4)
    legs = [limb([(-1.8, 46.5, 4.8), (-3.6, 37.0, 4.4), (-5.4, 27.0, 3.4), (-6.6, 17.0, 3.25), (-7.8, 7.0, 2.8),
                  (-8.2, 4.0, 2.7)]),
            limb([(1.8, 46.5, 4.8), (3.9, 37.0, 4.4), (5.8, 27.0, 3.4), (7.4, 17.0, 3.25), (8.6, 7.0, 2.8),
                  (9.0, 4.0, 2.7)])]
    shoes = [catmull_closed([(-11.6, 0.0), (-11.8, 3.6), (-8.6, 5.4), (-5.0, 4.2), (-1.4, 2.6), (0.0, 1.3),
                             (-0.5, 0.0)], 4),
             catmull_closed([(5.6, 0.0), (5.4, 3.8), (9.2, 5.4), (12.8, 3.8), (16.6, 2.4), (18.0, 1.2),
                             (17.4, 0.0)], 4)]
    head, hair = hx(head0), hx(hair0)
    torso, neck, arm, hand = (lean(g) for g in (torso, neck, arm, hand))
    legs = [legx(g) for g in legs]
    shoes = [legx(g) for g in shoes]
    body = unary_union([torso, neck, head, arm, hand] + legs + shoes)
    body = body.buffer(0.5, quad_segs=8).buffer(-0.5, quad_segs=8).intersection(box(-200, 0.0, 200, 200))
    # layer 2 (solid maple): face, neck and the shirt front
    shirt = lean(Polygon([(0.4, 85.6), (3.6, 84.2), (6.6, 81.2), (8.0, 77.4), (7.4, 74.6), (4.2, 79.4),
                          (1.2, 82.6)])).intersection(torso)
    face = head.difference(hair.buffer(0.15))
    skin = unary_union([face, neck.difference(head.buffer(-0.01)), shirt]).buffer(0.3).buffer(-0.3)
    skin = largest(skin.difference(arm.buffer(0.35)).intersection(body.buffer(-0.5)))
    # layer 3 (solid walnut 3.2): jacket and sleeve (stops at the cuff: the hand is the 6.4 mm layer)
    sleeve = lean(limb([(0.6, 80.0, 3.1), (6.2, 72.8, 2.9), (11.6, 65.8, 2.75), (19.0, 63.8, 2.4),
                        (24.6, 62.6, 2.2)]))
    jacket = unary_union([torso, sleeve]).difference(skin.buffer(0.35)).difference(head.buffer(0.35))
    jacket = largest(jacket.intersection(body.buffer(-0.5)))
    H = HEAD_G
    eng_face = unary_union([
        hx(arc((4.25 + H[0], 0.5 + H[1]), 1.15, 200, 330, 0.38)),                      # closed eye (lid arc)
        hx(score([(3.6 + H[0], 1.55 + H[1]), (4.8 + H[0], 1.95 + H[1]), (5.9 + H[0], 1.7 + H[1])], 0.38)),  # brow
        hx(score([(5.6 + H[0], -3.55 + H[1]), (6.35 + H[0], -3.55 + H[1])], 0.35)),     # lips
    ]).intersection(skin.buffer(-0.45))
    eng_jacket = unary_union([
        lean(score([(2.4, 83.2), (4.6, 79.0), (5.6, 72.0), (6.0, 63.0), (6.2, 58.0)], 0.42)),   # lapel / front edge
        lean(Point(5.0, 57.0).buffer(0.55, 12)), lean(Point(5.2, 52.6).buffer(0.55, 12)),      # buttons
        lean(score([(-3.0, 52.0), (2.6, 52.6)], 0.4)),                                   # pocket flap
        lean(score([(-8.2, 62.4), (-4.0, 61.8), (0.4, 62.0)], 0.38)),                    # waist seam
        lean(score([(9.8, 66.6), (11.8, 67.6), (13.2, 66.8)], 0.38)),                    # elbow crease
        lean(score([(22.6, 64.6), (23.2, 60.6)], 0.42)),                                 # cuff
    ]).intersection(jacket.buffer(-0.45))
    strands = [hx(score([(a[0] + H[0], a[1] + H[1]), (b[0] + H[0], b[1] + H[1]), (c[0] + H[0], c[1] + H[1])], 0.38))
               for a, b, c in [((5.4, 4.6), (2.0, 6.4), (-2.6, 6.5)), ((5.0, 3.6), (1.0, 5.2), (-3.8, 5.0)),
                               ((3.0, 2.6), (-1.0, 3.6), (-5.0, 3.0)), ((0.8, 0.4), (-3.2, 1.2), (-6.0, 0.2)),
                               ((-2.0, -1.6), (-4.6, -1.4), (-6.0, -2.4))]]
    eng_body = unary_union(strands + [
        legx(score([(4.8, 44.0), (6.0, 30.0), (8.0, 14.0), (9.2, 6.0)], 0.38)),        # trouser crease, front leg
        legx(score([(-2.4, 43.0), (-4.6, 30.0), (-6.6, 16.0), (-8.0, 6.0)], 0.38)),   # back leg crease
        legx(score([(6.4, 1.2), (12.0, 1.4), (16.8, 1.1)], 0.38)),                       # sole welts
        legx(score([(-10.8, 1.2), (-5.6, 1.4), (-1.0, 1.1)], 0.38)),
    ]).intersection(body.buffer(-0.45)).difference(skin.buffer(0.3)).difference(jacket.buffer(0.3))
    return dict(body=body, skin=skin, jacket=jacket, head=head, hair=hair, eng_face=eng_face, eng_jacket=eng_jacket,
                eng_body=eng_body, tabs=[(gx - 5.8, 7.0), (gx + 11.6, 7.0)])


def bride_design(bx=BX0):
    up = Xf([(LEAN_B, WAIST_B)], bx, True)
    hx = Xf([(TILT_B, TILT_PIV_B), (LEAN_B, WAIST_B)], bx, True)
    low = Xf([], bx, True)
    bodice = catmull_closed([(-5.0, 73.4), (-5.4, 67.0), (-4.7, 61.2), (-5.2, 57.0), (5.0, 57.0), (4.3, 61.2),
                             (5.5, 66.0), (6.7, 69.4), (6.1, 72.4), (2.0, 72.9)], 6)
    skirt = catmull_closed([(-4.6, 60.5), (-6.6, 52.0), (-10.0, 40.0), (-14.6, 27.0), (-20.6, 15.0), (-27.0, 6.6),
                            (-33.0, 2.0), (-38.0, 0.0), (-20.0, 0.0), (4.0, 0.0), (14.6, 0.0), (14.8, 1.8),
                            (12.6, 14.0), (9.6, 30.0), (6.8, 45.0), (5.0, 55.0), (4.2, 60.5)], 6)
    skin_sh = catmull_closed([(-4.8, 72.6), (-4.2, 75.4), (-2.4, 77.4), (2.2, 77.2), (4.8, 75.0), (6.0, 72.4),
                              (2.0, 72.0)], 4)
    neck = Polygon([(-2.4, 75.0), (2.4, 75.0), (2.6, 81.0), (-2.6, 81.4)])
    head0 = affinity.translate(catmull_closed(FEMALE_HEAD, 6), *HEAD_B)
    bun0 = Point(BUN[0][0] + HEAD_B[0], BUN[0][1] + HEAD_B[1]).buffer(BUN[1], 24)
    hair0 = unary_union([affinity.translate(catmull_closed(FEMALE_HAIR, 6), *HEAD_B).intersection(head0.buffer(0.5)),
                         bun0])
    head0 = unary_union([head0, hair0])
    arm = limb([(0.4, 75.4, 2.5), (2.0, 70.0, 2.25), (3.8, 64.8, 2.05), (8.6, 67.6, 1.8), (13.2, 70.8, 1.55)])
    hand = catmull_closed([(12.6, 72.5), (15.6, 73.7), (17.4, 73.1), (17.0, 71.0), (14.6, 69.5), (12.6, 69.4)], 4)
    head, hair = hx(head0), hx(hair0)
    bodice, skin_sh, neck, arm, hand = (up(g) for g in (bodice, skin_sh, neck, arm, hand))
    skirt = low(skirt)
    body = unary_union([bodice, skirt, skin_sh, neck, head, arm, hand]).buffer(0.5, quad_segs=8)
    body = body.buffer(-0.5, quad_segs=8).intersection(box(-200, 0.0, 200, 200))
    # layer 2 (solid maple): face, swept-up hair and bun, neck, shoulders, the arm and hand on his chest
    skin = unary_union([head, neck, skin_sh.difference(bodice.buffer(-0.05)), arm, hand])
    skin = largest(skin.buffer(0.3).buffer(-0.3).intersection(body.buffer(-0.4)))
    # layer 3 (opal 3): the overskirt drape, from the waist to a hem that sweeps back into the train
    drape0 = catmull_closed([(-4.7, 60.2), (-6.8, 50.0), (-11.0, 38.0), (-17.0, 26.0), (-24.0, 14.6), (-28.4, 10.8),
                             (-22.0, 12.6), (-13.0, 17.0), (-4.0, 21.0), (5.0, 26.0), (11.0, 22.6), (9.6, 30.0),
                             (6.8, 45.0), (5.0, 55.0), (4.3, 60.4)], 6)
    drape = largest(low(drape0).intersection(body.buffer(-0.6)).difference(skin.buffer(0.35)))
    lace = []
    for k in range(9):                                       # scalloped lace along the neckline, a dot in each
        x = -4.2 + k * 1.15
        lace.append(arc((x, 72.4), 0.6, 180, 360, 0.32, 8))
        lace.append(Point(x, 71.3).buffer(0.32, 8))
    for k in range(6):                                       # lace sprigs down the bodice
        y = 70.0 - k * 2.1
        lace.append(score([(-3.6, y), (-1.6, y - 0.9), (0.8, y - 0.5), (3.6, y - 1.2)], 0.32))
    lace.append(score([(-5.0, 60.6), (0.0, 60.1), (4.4, 60.6)], 0.5))                  # waist seam
    eng_gown = unary_union([up(g) for g in lace] + [low(score(p, 0.42)) for p in [
        [(3.0, 21.0), (6.4, 10.0), (9.0, 0.8)], [(-1.0, 20.0), (0.6, 10.0), (1.6, 0.8)],
        [(-6.0, 18.6), (-7.6, 9.0), (-9.0, 1.0)], [(-14.0, 15.0), (-17.6, 7.0), (-20.0, 1.0)],
        [(-22.0, 11.0), (-26.0, 5.0), (-29.0, 1.4)]]]).intersection(body.buffer(-0.45))
    eng_gown = eng_gown.difference(skin.buffer(0.3)).difference(drape.buffer(0.3))
    eng_drape = unary_union([low(score(p, 0.42)) for p in [
        [(1.8, 58.0), (3.2, 46.0), (5.0, 34.0), (7.0, 25.6)], [(-1.6, 58.0), (-1.6, 45.0), (-0.4, 32.0), (0.8, 23.0)],
        [(-3.8, 56.0), (-5.6, 44.0), (-7.2, 32.0), (-8.0, 20.0)], [(-5.2, 48.0), (-9.6, 36.0), (-15.6, 22.0)],
        [(-8.6, 40.0), (-14.0, 28.0), (-21.0, 16.0)]]]).intersection(drape.buffer(-0.45))
    H = HEAD_B
    hs = [hx(score([(a + H[0], b + H[1]) for a, b in s], 0.36)) for s in [
        [(5.2, 3.4), (2.4, 5.6), (-1.6, 6.2), (-4.4, 4.8)], [(4.2, 2.8), (1.0, 4.2), (-2.6, 4.4), (-5.4, 3.0)],
        [(2.6, 2.0), (-0.6, 2.6), (-3.6, 1.8), (-6.0, 0.4)], [(0.6, 0.6), (-2.2, 0.4), (-4.6, -1.0)],
        [(5.6, 3.0), (3.4, 2.4), (2.0, 1.0), (1.0, -0.6)]]]                   # hairline + strands swept back
    bc = (BUN[0][0] + H[0], BUN[0][1] + H[1])
    hs.append(hx(arc(bc, 1.9, 30, 330, 0.36)))                                         # bun coil
    hs.append(hx(arc(bc, 0.8, 90, 400, 0.36)))
    eng_skin = unary_union(hs + [
        hx(arc((3.9 + H[0], 0.3 + H[1]), 1.05, 200, 330, 0.36)),                       # closed eye
        hx(score([(4.6 + H[0], -0.55 + H[1]), (5.2 + H[0], -0.9 + H[1])], 0.3)),       # lashes
        hx(score([(3.4 + H[0], 1.6 + H[1]), (4.5 + H[0], 1.95 + H[1]), (5.4 + H[0], 1.7 + H[1])], 0.34)),   # brow
        hx(score([(5.2 + H[0], -3.25 + H[1]), (5.9 + H[0], -3.25 + H[1])], 0.32)),     # lips
        up(arc((-1.2, 77.0), 1.2, 200, 330, 0.34)),                                    # collarbone
    ]).intersection(skin.buffer(-0.4))
    return dict(body=body, skin=skin, drape=drape, head=head, hair=hair, bun=hx(bun0), eng_gown=eng_gown,
                eng_drape=eng_drape, eng_skin=eng_skin, tabs=[(bx - 6.0, 9.0), (bx + 24.0, 9.0)])


def veil_shape(bun_c):
    """One wavy ribbon of veil: from behind her bun, behind both heads and down his back (the glue land), then the
    tail sweeps out and up behind them in the wind. Couple-frame coordinates (x along the plane, z up)."""
    bx_, bz = bun_c
    spine = [(bx_ + 2.5, bz + 0.5), (bx_ - 4.0, bz + 3.0), (bx_ - 13.0, bz + 3.5), (bx_ - 21.0, bz + 1.0),
             (bx_ - 27.0, bz - 5.0), (bx_ - 29.0, bz - 14.0), (bx_ - 31.0, bz - 26.0), (bx_ - 36.0, bz - 36.0),
             (bx_ - 46.0, bz - 41.0), (bx_ - 57.0, bz - 38.0), (bx_ - 66.0, bz - 30.0), (bx_ - 73.0, bz - 19.0)]
    pts = catmull(spine, 14)
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + math.dist(a, b))
    tot = L[-1]
    left, right = [], []
    for k, (p, s) in enumerate(zip(pts, L)):
        q, r = pts[min(k + 1, len(pts) - 1)], pts[max(k - 1, 0)]
        tx, tz = q[0] - r[0], q[1] - r[1]
        m = math.hypot(tx, tz) or 1.0
        nx, nz = -tz / m, tx / m
        u = s / tot
        w = 2.4 + 6.4 * min(1.0, u * 3.0) + 5.0 * u ** 2
        wav = (0.6 + 2.4 * u) * math.sin(s / 6.0)        # the wave grows toward the tail (to +-3 mm)
        left.append((p[0] + nx * (w / 2 + wav), p[1] + nz * (w / 2 + wav)))
        right.append((p[0] - nx * (w / 2 - 0.6 * wav), p[1] - nz * (w / 2 - 0.6 * wav)))
    g = Polygon(left + right[::-1]).buffer(0)
    g = largest(g.buffer(0.6, quad_segs=8).buffer(-0.6, quad_segs=8)).intersection(box(-300, 3.0, 300, 300))
    g = largest(g)
    folds = unary_union([score([(pts[k][0] + o, pts[k][1]) for k in range(i0, i1, 6)], 0.36)
                         for i0, i1, o in [(20, 110, 0.0), (50, 130, 2.0), (80, 140, -2.0)]])
    return g, folds.intersection(g.buffer(-0.5)), None


# the two planes: the bride's (yaw PHI_B) in front; the groom's turned DELTA deg about his hand at her back, so the
# planes open toward his back (a slight diagonal: more depth, and no layer of his ever meets hers)
PHI_B, DELTA, GAP0 = -18.0, 6.0, 0.5
COUPLE = (25.0, -22.0)                   # couple-frame origin (world xy): right of centre, on the maple point
_CACHE = {}


def couple_design():
    if "c" not in _CACHE:
        g = groom_design()
        b = bride_design()
        bc = b["bun"].centroid
        veil, vfold, vtab = veil_shape((bc.x, bc.y))
        xp = g["body"].bounds[2]                     # pivot: the tip of his hand at her back
        _CACHE["c"] = (g, b, veil, vfold, vtab, xp)
    return _CACHE["c"]


def plates():
    """[(name, material, t, shape_local, engrave_local, tabs [(u, w)], frame (ox, oy, yaw, d0))] for the 7 figure
    pieces: each plate occupies depth [d0, d0 + t] behind its frame origin. Local x = along the plate, local y = height
    above the deck top."""
    g, b, veil, vfold, vtab, xp = couple_design()
    cx, cy = COUPLE
    a = math.radians(PHI_B)
    e, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    gpx, gpy = cx + xp * e[0] + (tA6 + GAP0) * n[0], cy + xp * e[1] + (tA6 + GAP0) * n[1]
    phg = PHI_B - DELTA

    def gl(s):
        return affinity.translate(s, -xp, 0) if s is not None else None
    out = [
        ("bride_gown", OP6, tA6, b["body"], b["eng_gown"], b["tabs"], (cx, cy, PHI_B, 0.0)),
        ("bride_face_arm", MS3, t3, b["skin"], b["eng_skin"], [], (cx, cy, PHI_B, -t3)),
        ("bride_drape", OP, tA, b["drape"], b["eng_drape"], [], (cx, cy, PHI_B, -tA)),
        ("groom_suit", WS6, tW, gl(g["body"]), gl(g["eng_body"]), [(u - xp, w) for u, w in g["tabs"]],
         (gpx, gpy, phg, t3)),
        ("groom_face_shirt", MS3, t3, gl(g["skin"]), gl(g["eng_face"]), [], (gpx, gpy, phg, 0.0)),
        ("groom_jacket", WS3, t3, gl(g["jacket"]), gl(g["eng_jacket"]), [], (gpx, gpy, phg, 0.0)),
        ("bride_veil", OP, tA, gl(veil), gl(vfold), [], (gpx, gpy, phg, t3 + tW)),
    ]
    return out


def plate_world(fr, u, d):
    ox, oy, phi, _ = fr
    a = math.radians(phi)
    return ox + u * math.cos(a) - d * math.sin(a), oy + u * math.sin(a) + d * math.cos(a)


def couple_footprint():
    """World-xy footprint of the figure plates where they meet the deck."""
    pcs = []
    for nm, mat, t, shp, eng, tabs, fr in plates():
        low = shp.intersection(box(-300, -1.0, 300, 1.5))
        for p in G.polys(low):
            u0, _, u1, _ = p.bounds
            yc = fr[3]
            pcs.append(Polygon([plate_world(fr, u, d) for u, d in ((u0, yc), (u1, yc), (u1, yc + t), (u0, yc + t))]))
    return unary_union(pcs)


def figure_clearance():
    """Least depth gap (mm) between any groom layer and the bride's back face where they overlap in the bride's view."""
    g, b, veil, vfold, vtab, xp = couple_design()
    worst = 99.0
    sd = math.sin(math.radians(DELTA))
    bshadow = b["body"]
    for s, d0 in ((g["skin"], 0.0), (g["jacket"], 0.0), (g["body"], t3)):
        ov = s.intersection(bshadow)
        if ov.is_empty:
            continue
        x_max = ov.bounds[2]
        worst = min(worst, GAP0 + d0 + (xp - x_max) * sd)
    return round(worst, 2)


# ------------------------------------------------------------------ the place
PX, PY = 105.0, 65.0                          # plinth half-size (210 x 130)
DX, DY = PX - 6.0, PY - 6.0                   # maple shore deck, inset 6 mm (the step)
NPL = 2                                       # solid-walnut plinth layers (a 12.8 mm face for the band)
Z_DECK = NPL * tW                             # the maple shore deck (3.2 mm) sits on the plinth
Z_TOP = Z_DECK + t3                           # shore top
TAB_D = t3 + tW                               # ridge / pine / figure tabs: through the deck into the top plinth layer
Y_R2, Y_R3, Y_R4 = 26.0, 39.0, 51.5           # ridge mid-planes
RING_R, RING_W, RING_T = 16.0, 4.0, 0.8       # brass bands: outer radius, width (along the axis), wall
RING_X = -22.0                                # the notch between two opal peaks, left of centre
RING_ZC = Z_TOP + 126.0                       # ring A centre (world z): 8 mm below the saddle line
LAKE_CTRL = [(-90, -8), (-87, -36), (-68, -51), (-34, -54), (4, -52), (42, -48), (72, -43), (86, -30), (80, -14),
             (56, -6), (30, 4), (10, 17), (-30, 19), (-60, 17), (-82, 9)]


def lake_hole():
    blob = catmull_closed(LAKE_CTRL, 10)
    blob = blob.intersection(box(-DX + 6, -DY + 5, DX - 6, Y_R2 - t3 / 2 - 5.0))
    # the couple's point runs out into the water from the right-back shore: water in front of them and to his left
    point = unary_union([couple_footprint().buffer(4.5).convex_hull.buffer(1.0),
                         Polygon([(52, -36), (DX, -36), (DX, DY), (52, DY)])])
    point = smooth(point, 3.0)
    return largest(smooth(blob.difference(point), 3.0))


def ripples(hole, keep_out):
    """Ripple score lines in the maple round the shore: broken offsets of the waterline at 2.6 and 6 mm."""
    out = []
    for j, d in enumerate((2.6, 6.0)):
        ring = hole.buffer(d, quad_segs=12).exterior
        Ln = ring.length
        s = 0.0
        k = 0
        while s < Ln:
            seg = 6.0 + 10.0 * hash01(k, d)
            gap = 3.0 + 5.0 * hash01(k + 0.5, d) + 2.0 * j
            if hash01(k, j + 7.0) > 0.18 + 0.12 * j:
                pts = [ring.interpolate(s + seg * q / 8) for q in range(9) if s + seg * q / 8 <= Ln]
                if len(pts) >= 2:
                    out.append(LineString([(p.x, p.y) for p in pts]).buffer(0.2, quad_segs=3))
            s += seg + gap
            k += 1
    g = unary_union(out)
    return g.difference(keep_out)


def taper(x, x0, x1, L=26.0):
    def ss(t):
        t = max(0.0, min(1.0, t))
        return t * t * (3 - 2 * t)
    return ss((x - x0) / L) * ss((x1 - x) / L)


def crest(ctrl, x0, x1, jitter=0.0, seed=1.0, curved=False, L=26.0):
    """[(x, h)] along a ridge, curving down to the deck at both ends (no vertical side edges)."""
    if curved:
        cr = catmull([(x, h) for x, h in ctrl], 10)
    else:
        cr = []
        for (xa, ha), (xb, hb) in zip(ctrl, ctrl[1:]):
            m = max(2, int(abs(xb - xa) / 3.0))
            for k in range(m):
                u = k / m
                j = jitter * (hash01(xa + k, seed) - 0.5) * 2 if 0 < k < m else 0.0
                cr.append((xa + (xb - xa) * u, ha + (hb - ha) * u + j))
        cr.append(ctrl[-1])
    cr = [(x, h) for x, h in cr if x0 <= x <= x1]
    return [(x0, 0.0)] + [(x, h * taper(x, x0, x1, L)) for x, h in cr] + [(x1, 0.0)]


def ridge_profile(cr):
    return Polygon([(cr[0][0], 0.0)] + cr + [(cr[-1][0], 0.0)]).buffer(0)


def crest_at(cr, x):
    return interp(x, cr)


def pine_crest(xs, h0_fn, seed=2.0):
    """A row of little pine-tree spikes along a crest (local coords)."""
    trees = []
    for k, x in enumerate(xs):
        h = 9.0 + 6.0 * hash01(k, seed)
        w = 4.2 + 1.6 * hash01(k, seed + 1)
        y0 = h0_fn(x) - 3.0
        trees.append(Polygon([(x - w, y0), (x - w * 0.55, y0 + h * 0.45), (x - w * 0.8, y0 + h * 0.45),
                              (x, y0 + h), (x + w * 0.8, y0 + h * 0.45), (x + w * 0.55, y0 + h * 0.45),
                              (x + w, y0)]))
    return unary_union(trees)


R4_CTRL = [(-104, 24), (-93, 58), (-82, 90), (-70, 108), (-58, 128), (-46, 152), (-36, 140), (-28, 124), (-22, 118),
           (-16, 124), (-8, 138), (2, 146), (12, 134), (22, 126), (34, 138), (48, 158), (60, 140), (72, 126),
           (84, 100), (94, 64), (104, 24)]
R3_CTRL = [(-104, 16), (-92, 36), (-78, 56), (-62, 63), (-48, 77), (-36, 89), (-24, 81), (-12, 79), (0, 77),
           (12, 80), (24, 85), (36, 93), (46, 99), (58, 83), (72, 77), (86, 58), (96, 38), (104, 16)]   # round 1 less 15 mm; feet run down into the deck
R2_CTRL = [(-104, 30), (-80, 38), (-56, 30), (-30, 22), (-6, 20), (20, 22), (46, 30), (72, 36), (104, 28)]


def ridge_tabs(xs, w=14.0):
    return unary_union([box(x - w / 2, -TAB_D, x + w / 2, 0.5) for x in xs])


TAB_X = (-62.0, 62.0)


def strata(shp, cr, levels, dip, seed, top_gap=4.0, w=0.45):
    """Broken, gently dipping rock-strata score lines under a crest (local coords)."""
    out = []
    x0, x1 = cr[0][0], cr[-1][0]
    for k, h in enumerate(levels):
        x = x0 + 4.0
        while x < x1 - 4.0:
            seg = 10.0 + 16.0 * hash01(k, x, seed)
            if hash01(x, k + 3.0, seed) > 0.3:
                pts = [(xx, h + dip * xx + 1.6 * math.sin(xx / 13.0 + k)) for xx in
                       [x + seg * q / 6 for q in range(7)]]
                pts = [(xx, yy) for xx, yy in pts if yy < crest_at(cr, xx) - top_gap and yy > 3.0]
                if len(pts) >= 2:
                    out.append(LineString(pts).buffer(w / 2, quad_segs=3))
            x += seg + 4.0 + 5.0 * hash01(k, x + 1.0, seed)
    return unary_union(out).intersection(shp.buffer(-1.2))


def snowline(shp, cr, below, min_h, seed, w=0.45):
    """A snowline under the high crests with short couloirs dropping from it (local coords)."""
    out = []
    pts = []
    for x, h in cr:
        if h > min_h:
            pts.append((x, h - below - 2.5 * math.sin(x / 4.3 + seed) - 2.0 * hash01(x, seed)))
        elif len(pts) >= 2:
            out.append(pts)
            pts = []
        else:
            pts = []
    if len(pts) >= 2:
        out.append(pts)
    lines = [LineString(p).buffer(w / 2, quad_segs=3) for p in out]
    for p in out:
        for k in range(1, len(p) - 1, 3):
            x, y = p[k]
            if hash01(x, seed + 2.0) > 0.45:
                ln = 4.0 + 7.0 * hash01(x, seed + 4.0)
                lines.append(LineString([(x, y), (x + 0.8, y - ln * 0.5), (x + 0.3, y - ln)]).buffer(w / 2, quad_segs=3))
    return unary_union(lines).intersection(shp.buffer(-1.2))


def ridges():
    """[(name, material, shape, engrave, y_mid, t)]."""
    out = []
    x0, x1 = -DX + 2.0, DX - 2.0
    c4 = crest(R4_CTRL, x0, x1, jitter=1.2, seed=4.0, L=34.0)
    r4 = ridge_profile(c4)
    notch = Point(RING_X, RING_ZC - Z_TOP).buffer(RING_R + 0.25, 96)       # the round seat of ring A
    r4 = smooth(unary_union([r4.difference(notch), ridge_tabs(TAB_X)]), 0.6)
    e4 = []
    for xp_, hp in [(-78, 128), (-46, 152), (-8, 138), (2, 146), (34, 138), (48, 158), (72, 130)]:
        h = crest_at(c4, xp_)
        for s in (-1, 1):
            if hash01(xp_, s) > 0.25:
                e4.append(LineString([(xp_ + s * 1.0, h - 3.0), (xp_ + s * 3.5, h - 10.0), (xp_ + s * 4.5, h - 17.0),
                                      (xp_ + s * 7.0, h - 24.0)]).buffer(0.2, quad_segs=3))
    e4 = unary_union(e4).intersection(r4.buffer(-1.2)).difference(notch.buffer(1.5))
    out.append(("ridge_peaks", OP, r4, e4, Y_R4, tA))
    c3 = crest(R3_CTRL, x0, x1, jitter=0.8, seed=3.0, L=34.0)
    r3 = smooth(unary_union([ridge_profile(c3), ridge_tabs(TAB_X)]), 0.6)
    e3 = unary_union([snowline(r3, c3, 9.0, 72.0, 3.0),
                      strata(r3, c3, [16.0, 31.0, 47.0], 0.10, 3.0, top_gap=14.0)])
    out.append(("ridge_range", MS3, r3, e3, Y_R3, t3))
    c2 = crest(R2_CTRL, x0, x1, curved=True)
    r2 = ridge_profile(c2)
    xs = [x0 + 6 + 7.3 * k + 2.0 * hash01(k, 9.0) for k in range(int((x1 - x0 - 12) / 7.3) + 1)]
    xs = [x for x in xs if taper(x, x0, x1) > 0.55]
    trees = pine_crest(xs, lambda x: crest_at(c2, x))
    r2 = smooth(unary_union([r2, trees, ridge_tabs(TAB_X)]), 0.4).intersection(box(x0, -TAB_D, x1, 80))
    e2 = strata(r2, c2, [11.0], -0.06, 2.0, top_gap=5.0)
    out.append(("ridge_foothills", WS3, r2, e2, Y_R2, t3))
    return out


def pine_pair(h):
    """Cross-slot pine: plate A (slot from the top), plate B (slot from the bottom); trunk tab through the deck only
    (it stops on the plinth: no plinth socket)."""
    tiers = []
    for k, (y, w) in enumerate([(0.0, 0.46), (0.28, 0.38), (0.52, 0.28), (0.72, 0.18)]):
        tiers.append(Polygon([(-w * h, 4 + y * h), (0, 4 + y * h + 0.42 * h), (w * h, 4 + y * h)]))
    g = unary_union(tiers + [box(-2.2, 0, 2.2, 6)])
    g = smooth(g.intersection(box(-50, 0, 50, h + 4)), 0.5)
    tab = box(-3.0, -t3, 3.0, 0.5)
    g = unary_union([g, tab])
    s = t3 + SC
    mid = 4 + 0.5 * h
    a = g.difference(box(-s / 2, mid, s / 2, h + 20))           # slot from the top, to mid
    b = g.difference(box(-s / 2, -t3 - 1, s / 2, mid))           # slot from the bottom, to mid (tab split in two)
    return largest(a), b


PINES = [(-88.0, -49.0, 30.0, 20.0), (88.0, -48.0, 32.0, -15.0)]   # x, y, height, yaw: one in each front corner


def band_geom():
    """One line, mixed case: names, place, date (6 mm caps, never shrunk)."""
    txt = G.text(band_text(), FONT_BAND, BAND_CAP, 0.0, 0.0, "center", 0.0)
    tb = txt.bounds
    assert tb[2] - tb[0] <= BAND_TEXT_MAX, f"band text {tb[2] - tb[0]:.1f} mm too long"
    txt = affinity.translate(txt, 0, BAND_H / 2 - (tb[1] + tb[3]) / 2)
    return box(-BAND_W / 2, 0, BAND_W / 2, BAND_H), txt


def tab_slot(x, y, yaw, w, t):
    s = box(-w / 2 - SC / 2, -t / 2 - SC / 2, w / 2 + SC / 2, t / 2 + SC / 2)
    return affinity.translate(affinity.rotate(s, yaw, origin=(0, 0)), x, y)


FIG_NOTES = {
    "bride_gown": "Bride, layer 1: satin opal white 6 mm cast acrylic, the whole silhouette (gown and train, bodice, "
                  "head with bun, the arm to his chest). Lace scallops, sprigs and skirt folds engraved (they read as "
                  "frosted white lines). Two hem tabs into the deck.",
    "bride_face_arm": "Bride, layer 2: solid maple 3.2 mm face, swept-up hair and bun, neck, shoulders, the arm and the "
                      "hand on his chest; closed eye, lashes, brow, lips, hair strands and bun coil engraved. Glued on "
                      "the gown's front face.",
    "bride_drape": "Bride, layer 3: satin opal 3 mm overskirt drape from the waist to a hem that sweeps back into the "
                   "train; fold lines engraved. Glued on the gown's front face (acrylic cement / acrylic-safe CA).",
    "groom_suit": "Groom, layer 1: solid walnut 6.4 mm, the whole silhouette (hair, suit, the arm round her waist, "
                  "trousers, shoes). Hair strands, trouser creases and sole welts engraved. Two shoe tabs into the "
                  "deck.",
    "groom_face_shirt": "Groom, layer 2: solid maple 3.2 mm face, neck and shirt front; closed eye, brow and lips "
                        "engraved. Glued on the suit's front face.",
    "groom_jacket": "Groom, layer 3: solid walnut 3.2 mm jacket and sleeve (raised over the trousers); lapel, two "
                    "buttons, pocket flap, waist seam, elbow crease and cuff engraved. Glued on the suit's front face.",
    "bride_veil": "The veil: one wavy satin opal 3 mm ribbon from behind her bun over both heads and down behind his "
                  "back, then out and up behind them in the wind; three fold lines engraved. Glued (acrylic-safe CA) "
                  "to the back of the groom's suit layer where they overlap (behind his head and back).",
}


def build():
    parts = []
    text_geoms = {}

    # ---- base
    plinth = rrect(-PX, -PY, PX, PY, 12.0)
    deck = rrect(-DX, -DY, DX, DY, 8.0)
    hole = lake_hole()
    deck = deck.difference(hole)
    slots, deck_only = [], []
    for nm, mat, shp, eng, ym, t in ridges():
        for x in TAB_X:
            slots.append(tab_slot(x, ym, 0.0, 14.0, t))
        parts.append(Part(nm, mat, shp, engrave=eng if not eng.is_empty else None,
                          poses=[vpose_t(0.0, ym, Z_TOP, 0.0, t)],
                          note={"ridge_peaks": "Satin opal white acrylic snow peaks (the far range), curving down into "
                                               "the deck at both ends; the round notch between two peaks seats ring A. "
                                               "Light couloir lines engraved (frosted).",
                                "ridge_range": "Solid maple middle range (3.2 mm), curving down into the deck at both "
                                               "ends; rock strata and a snowline with couloirs engraved.",
                                "ridge_foothills": "Solid walnut foothills (3.2 mm) with a pine treeline crest, "
                                                   "curving down into the deck at both ends; two strata lines "
                                                   "engraved."}[nm]
                          + " Two tabs through the shore deck into blind sockets in the top plinth layer."))
    for k, (x, y, h, yaw) in enumerate(PINES):
        a, b = pine_pair(h)
        deck_only.append(tab_slot(x, y, yaw, 6.0, t3))
        deck_only.append(tab_slot(x, y, yaw + 90.0, 6.0, t3))
        parts.append(Part(f"pine_{k + 1}_a", WS3, a, poses=[vpose_t(x, y, Z_TOP, yaw, t3)],
                          note="Walnut pine (front corner), plate A (slot from the top): crosses plate B; trunk tab in "
                               "the deck."))
        parts.append(Part(f"pine_{k + 1}_b", WS3, b, poses=[vpose_t(x, y, Z_TOP, yaw + 90.0, t3)],
                          note="Walnut pine, plate B (slot from the bottom): slides down over plate A."))

    # ---- the couple (7 layered pieces)
    for nm, mat, t, shp, eng, tabs, fr in plates():
        shp_ = shp
        for u, w in tabs:
            shp_ = unary_union([shp_, box(u - w / 2, -TAB_D, u + w / 2, 0.8)])
            slots.append(tab_slot(*plate_world(fr, u, fr[3] + t / 2), fr[2], w, t))
        parts.append(Part(nm, mat, largest(shp_), engrave=eng if eng is not None and not eng.is_empty else None,
                          poses=[vpose_t(fr[0], fr[1], Z_TOP, fr[2], t, fr[3] + t / 2)], note=FIG_NOTES[nm]))

    deck = deck.difference(unary_union(slots + deck_only))
    plinth_top = plinth.difference(unary_union(slots))     # blind tab sockets
    names = ["plinth_lower", "plinth_upper"]
    for k, nm in enumerate(names):
        shp = plinth if k == 0 else plinth_top
        parts.append(Part(nm, WS6, shp, poses=[Pose((0, 0, k * tW))],
                          note={0: "Solid walnut plinth, lower layer (rounded rectangle 210 x 130): the floor of the "
                                   "tab sockets.",
                                1: f"Solid walnut plinth, top layer, flush: the {NPL} layers make a {NPL * tW:.1f} mm "
                                   "front face for the brass band; the lake rests on it; blind sockets for the ridge "
                                   "and figure tabs."}[k]))
    keep_out = unary_union(slots + deck_only).buffer(1.5)
    rip = ripples(hole, keep_out).intersection(deck.buffer(-1.0))
    text_geoms["ripples"] = rip
    parts += [
        Part("shore_deck", MS3, deck, engrave=rip, poses=[Pose((0, 0, Z_DECK))],
             note="Solid maple shore deck (3.2 mm), inset 6 mm (the step): the lake opening (widest to the front-left) "
                  "round the point where the couple stand; ripple lines engraved round the shore; tab slots for the "
                  "ridges, pines and figures."),
        Part("lake", BL, smooth(hole.buffer(-0.3), 0.5), poses=[Pose((0, 0, Z_DECK))],
             note="Translucent blue cast-acrylic lake (3 mm), dropped into the deck opening onto the walnut plinth: "
                  "its water line sits just below the shore. Not engraved."),
    ]
    band, txt = band_geom()
    text_geoms["name_band"] = txt
    parts.append(Part("name_band", BR, band, engrave=txt, cut=False,
                      poses=[Pose((0, -PY, (tW * NPL - BAND_H) / 2), (90.0, 0.0, 0.0))],
                      note=f"Brass band {BAND_W:.0f} x {BAND_H:.0f} x 0.8 mm (bought engraving-brass blank, sheared), "
                           f"marked dark by fibre laser: '{band_text()}' ({BAND_CAP} mm caps, mixed case). Thin CA on the plinth's "
                           f"flat front face."))

    # ---- the rings
    ann = Point(0, 0).buffer(RING_R, 128).difference(Point(0, 0).buffer(RING_R - RING_T, 128))
    pa = Pose((RING_X, Y_R4 + RING_W / 2, RING_ZC), (90.0, 0.0, 0.0))
    parts.append(Part("ring_a", RING, ann, cut=False, thickness=RING_W, poses=[pa],
                      note="Brass band A (32 mm, sliced from brass tube), standing in the round notch between two opal "
                           "peaks (5-minute epoxy): the sun in the pass."))
    parts.append(Part("ring_b", RING, ann, cut=False, thickness=RING_W, poses=[ring_b_pose()],
                      note="Brass band B, saw-slit once, sprung through A and the slit closed with epoxy (no solder); "
                           "tipped toward the viewer with the slit turned down into the notch."))
    return parts, [], dict(text=text_geoms, clearance=figure_clearance())


# Ring B (numeric search, our-place round 2): its band passes once through A's opening, touches A's band (centre-line
# gap ~1.15 mm ~ the 0.8 mm wall: the epoxy contact), clears the opal, maple and walnut plates, in the front view
# overlaps about half of A's disc as an ellipse half as tall as wide, and its lowest point (where the epoxied slit
# goes) sits 1.2 mm above the notch floor. Offsets from A's centre.
RING_B = dict(off=(4.93, -3.06, 0.44), n=(-0.841, -0.518, 0.156), u=(1.0, 0.0, 0.0))


def _unit(v):
    m = math.sqrt(sum(c * c for c in v))
    return tuple(c / m for c in v)


def ring_b_frame():
    n = _unit(RING_B["n"])
    u = _unit(RING_B["u"])
    u = _unit(tuple(u[i] - n[i] * sum(u[j] * n[j] for j in range(3)) for i in range(3)))
    w = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
    c = (RING_X + RING_B["off"][0], Y_R4 + RING_B["off"][1], RING_ZC + RING_B["off"][2])
    return c, u, w, n


def ring_b_pose():
    """Blender XYZ euler of the frame (local x = u, local y = w, local z = n); the band is centred on its plane."""
    c, u, w, n = ring_b_frame()
    r20, r21, r22 = u[2], w[2], n[2]
    r10, r00 = u[1], u[0]
    cy_ = math.asin(-max(-1.0, min(1.0, r20)))
    cx_ = math.atan2(r21, r22)
    cz_ = math.atan2(r10, r00)
    loc = tuple(c[i] - n[i] * RING_W / 2 for i in range(3))
    return Pose(loc, (math.degrees(cx_), math.degrees(cy_), math.degrees(cz_)))


def ring_points(n=720):
    R = RING_R - RING_T / 2
    A = [(RING_X + R * math.cos(2 * math.pi * k / n), Y_R4, RING_ZC + R * math.sin(2 * math.pi * k / n))
         for k in range(n)]
    c, u, w, nn = ring_b_frame()
    B = [tuple(c[i] + R * (math.cos(2 * math.pi * k / n) * u[i] + math.sin(2 * math.pi * k / n) * w[i])
               for i in range(3)) for k in range(n)]
    return A, B, (c, u, w, nn)


def ring_check(n=720):
    """Link, contact and plate clearance of the two bands (centre lines, radius R - wall/2)."""
    A, B, (c, u, w, nn) = ring_points(n)
    R = RING_R - RING_T / 2
    gap = min(math.dist(a, b) for a in A[::4] for b in B[::4])
    inside = 0
    for k in range(n):
        p, q = B[k], B[(k + 1) % n]
        if (p[1] - Y_R4) * (q[1] - Y_R4) < 0:
            t = (p[1] - Y_R4) / (p[1] - q[1])
            x, z = p[0] + (q[0] - p[0]) * t, p[2] + (q[2] - p[2]) * t
            inside += math.hypot(x - RING_X, z - RING_ZC) < R - 0.6
    # plate clash: band surface samples (centre line +- half width along the axis, +- half wall radially)
    rs = {nm: (shp, ym, t) for nm, mat, shp, eng, ym, t in ridges()}
    clash = {}
    for nm, (shp, ym, t) in rs.items():
        worst = 0
        for k in range(0, n, 2):
            a = 2 * math.pi * k / n
            for s in (-0.5, 0.0, 0.5):
                for r in (-0.4, 0.4):
                    p = [c[i] + (R + r) * (math.cos(a) * u[i] + math.sin(a) * w[i]) + s * RING_W * nn[i]
                         for i in range(3)]
                    if abs(p[1] - ym) < t / 2 + 0.2 and shp.contains(Point(p[0], p[2] - Z_TOP)):
                        worst += 1
        clash[nm] = worst
    low = min(B, key=lambda p: p[2])
    return dict(gap_mm=round(gap, 2), crossings_inside_A=inside, plate_clash_samples=clash,
                b_lowest=dict(x=round(low[0], 1), y=round(low[1], 1), z_above_shore=round(low[2] - Z_TOP, 1)),
                notch_floor_z_above_shore=round(RING_ZC - Z_TOP - RING_R - 0.25, 1))


# ------------------------------------------------------------------ assembly / costing
ASSEMBLY = [
    "Workshop: Bride: glue the maple face-and-arm layer and the opal overskirt drape on the front of the 6 mm opal "
    "gown (thin acrylic-safe CA on the maple; acrylic cement on the drape), using the engraved outlines as guides.",
    "Workshop: Groom: glue the maple face-and-shirt layer and the walnut jacket layer on the front of the 6.4 mm walnut "
    "suit (wood glue, 10 min under a weight). Glue the opal veil to the back of the suit where they overlap "
    "(acrylic-safe CA) along the engraved outline of his back; hold 2 min.",
    "Workshop: Rings: saw-slit ring B once across its width (jeweller's saw). Open the slit by TWISTING the two ends "
    "apart along the ring's axis (scissor them sideways), never by pulling them apart in the ring's plane (that "
    "flattens the circle); pass ring A through the gap and twist B back so the ends meet flush. Wick 5-minute epoxy "
    "into the slit and wipe flush; polish and clear-lacquer both.",
    "Workshop: Brass band: mark the text dark by fibre laser (Cermark-type compound on bright brass, or ablate a "
    "black-lacquered blank), shear to 190 x 10 mm.",
    "Workshop: Pines: slide each plate B down over plate A at the cross slots (a drop of wood glue).",
    "Customer (about 35 min in all for steps 6-11): Glue the lower and upper walnut plinth layers face to face, edges "
    "flush; clamp 20 min.",
    "Customer: Drop the blue lake onto the plinth, then glue the maple shore deck on top (wood glue on the walnut "
    "only, none near the acrylic), slots over the sockets; clamp 20 min.",
    "Customer: Ridges: push the opal peaks, the maple range and the walnut foothills into their tab slots, back to "
    "front (a drop of glue / CA in each slot).",
    "Customer: The two pines into their cross slots in the front corners, tabs down to the plinth (a drop of glue).",
    "Customer: Couple: push the groom (with the veil) into his two slots, then the bride into her two in front of "
    "him (a drop of CA in each slot); their foreheads meet.",
    "Customer: Rings: stand ring A in the notch between the opal peaks with B tipped toward you and B's epoxied slit "
    "turned down into the notch; a drop of 5-minute epoxy in the notch. Brass band: thin CA along the plinth's front "
    "face.",
]

EXTRAS_COST = 7.5
EXTRAS = (EXTRAS_COST, "Wood glue + acrylic-safe CA + acrylic cement + 5-min epoxy (~$1.40), 4 felt pads (~$0.40), "
                       "260 x 180 x 220 box + die-cut foam with pockets for the two figures and the rings (~$5.40), "
                       "care card (~$0.30) (ESTIMATE)")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


@product
def our_place_diorama():
    parts, comps, info = build()
    n_pieces = sum(len(G.polys(p.shape)) * p.qty for p in parts)
    summary = ("Our Place: about 210 x 133 mm and 174 mm tall. A couple in layered silhouette (opal white gown, maple "
               "faces, walnut suit) stand on a maple point at the edge of a translucent blue lake, foreheads touching, "
               "her veil sweeping behind them both. Behind them walnut foothills with a pine treeline, a solid maple "
               "range and opal snow peaks recede, and two interlocked brass rings sit like the sun in a notch between "
               "two peaks. Stepped solid walnut and maple base with a brass band: names, place and date.")
    return Product(
        SLUG, "Our Place Diorama", PRICE, "wedding", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["2 x brass band 32 mm (sliced brass tube, interlocked; costed as bought blanks)",
                  "Wood glue + acrylic-safe CA + acrylic cement + 5-min epoxy; 4 felt pads",
                  "Box with die-cut foam pockets for the two figures and the rings"],
        assembly=ASSEMBLY,
        sample_text=band_text(),
        personalization="Two first names, the date and the place (brass band). See personalization.json.",
        process_notes=f"{len(parts)} distinct parts, {n_pieces} pieces.")


def personalize(fields, outdir=None):
    """Rebuilds the brass band for one order (two names, date, place). Text stays at 6 mm caps (never shrunk): text
    that doesn't fit fails 'layout' and the order goes to NEEDS_REVIEW. Writes no files."""
    global NAME1, NAME2, DATE, PLACE
    keep = (NAME1, NAME2, DATE, PLACE)
    NAME1 = (fields.get("name1") or "").strip()
    NAME2 = (fields.get("name2") or "").strip()
    DATE = (fields.get("date") or "").strip()
    PLACE = (fields.get("place") or "").strip()
    try:
        band, txt = band_geom()
    except AssertionError:
        return dict(parts=[], caps={k: BAND_CAP for k in ("name1", "name2", "place", "date")}, checks={"layout": False}, info=dict(reason="band text too long"))
    finally:
        NAME1, NAME2, DATE, PLACE = keep
    part = Part("name_band", BR, band, engrave=txt, cut=False)
    ok = bool(txt.within(band.buffer(-0.5)))
    return dict(parts=[part], caps={k: BAND_CAP for k in ("name1", "name2", "place", "date")}, checks={"layout": ok},
                info=dict(band_text_mm=round(txt.bounds[2] - txt.bounds[0], 1)))


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(len(G.polys(p.shape)) * p.qty for p in parts), "pieces",
          "figure clearance", info["clearance"])
    print(ring_check())
