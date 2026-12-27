"""PREMIUM kit (MODEL_QUEUE row 119): K9 relief shadow box.

Spec (no concept image yet; image generation paused until Dec 22): a premium police-K9 service shadow box. A deep
walnut box frame holds a five-layer stacked relief of a generic German shepherd head in profile: smooth nested
inward offsets of the head (pale birch silhouette, walnut mask, walnut head mass, walnut crown, birch tan brow) with a
stepped eye socket, an engraved nose and soft fur tufts on the neck. Gold mirror acrylic accent rings circle the relief. A working walnut drawer
in the base holds the dog's collar and tags. The dog's name, an optional title and the service years are engraved
on a raised birch banner below the relief: "RANGER" / "K9" / "2016 - 2026". About 260 x 90 x 320 mm.
No police badge, agency emblem, star or shield.

The cheap version of this subject is kit_k9_retirement_plaque (flat walnut shield + one birch dog, $65). This kit is
the premium step up: a true shadow box with real depth, a stacked carved relief, a gold keyline and a moving drawer.

Design techniques (MODEL_BUILD_BRIEF_NICHE "DESIGN TECHNIQUES"):
  T1  stepped 5-layer relief: smooth nested offsets of the ornament's approved shepherd head (its tan / mask pattern)
  T2  spacer-floated layers: the relief floats 6 mm off the back on hidden birch spacer discs, and layers 3-5
      float 3 mm on a second set, so two shadow gaps read in raking light
  T9  ONE gold mirror accent: two concentric keyline rings around the relief (the only light-catching material)
  T23 one moving part: the collar drawer (runs on the floor, pull-out stop peg, back-panel close stop)
  T34 keepsake: the customer's own collar and tags live in the drawer; a brass tag peg on the frame rail
      hangs one real tag in view
  T42/T44 serif typography (Fraunces Medium opsz 9, OFL, unthickened) on a break-the-frame banner that stands in front of the medallion

World: x right (centred), -Y toward the viewer, z up, mm. Back panel rear face at y = 0, case bottom at z = 0.

Parts (one Ponoko order; 3 sheet stocks: walnut 3.2, Baltic birch 3, gold mirror acrylic 3):
  case: 2 sides (slotted for the shelf tabs), top, bottom (butt-glued), shelf with tabs, back, arched face frame
  relief: 5 layers (birch silhouette, walnut mask, walnut mass, walnut crown, birch brow), hidden 8 mm birch
        spacer discs
  rings: one gold mirror part = main ring + thin inner keyline ring joined by 4 bridges
  banner: walnut keyline backer with 2 tabs into the shelf + birch face with the engraved lines
  drawer: walnut front, birch bottom / sides / back (glued butt joints), brass knob, brass stop peg
"""
import math
import os
import re
import sys
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import contourpy  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import polylabel, unary_union  # noqa: E402

import award_plaque_common as A  # noqa: E402  (measuring helpers: min_stroke / min_gap / min_web)
import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import upright, flat  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "k9-relief-shadow-box"
NAME, TITLE, YEARS = "RANGER", "K9", "2016 - 2026"
TITLES = ["K9", "K-9", "HERO"]    # short on purpose: Fraunces needs >= 12 mm caps for A / M / R gaps, and the billed
#                                    engraving box of a long title would sink the margin

WAL3, WAL6, BIR3, GOLD = "walnut_3", "walnut_6", "birch_3", "acrylic_gold_3"
t3w, t6w, t3b, tg = (MATERIALS[m]["t"] for m in (WAL3, WAL6, BIR3, GOLD))
CASE = WAL3                        # Step 0: walnut 3.2 for the whole case (walnut 6.4 was $27 a unit more)
tc = MATERIALS[CASE]["t"]

# ------------------------------------------------------------------ overall (mm)
W, H = 260.0, 320.0
D_WALL = 83.6                      # side / top / bottom depth; + back 3.2 + face frame 3.2 = 90.0 overall
Y_IN = -t3w                        # front face of the back panel
Y_FR = Y_IN - D_WALL               # front edges of the walls
XI = W / 2 - tc                   # inner half-width (123.6)
Z_SHELF = 64.0                     # shelf underside; drawer bay below
Z_DISP = Z_SHELF + t3w             # display floor (shelf top)
TAB_W = 20.0
TAB_U = (14.0, D_WALL - 14.0 - TAB_W)   # tab starts along the depth

# face frame (walnut 6.4) over the display: arched opening
FR_Z0 = Z_SHELF                    # frame bottom edge (flush with the shelf underside)
OP_HW, OP_Z0, OP_Z1 = 104.0, 70.0, 300.0
TAG_X, TAG_Z = 117.0, 104.0        # brass tag peg in the right stile of the face frame

# medallion (relief + gold rings) on the back panel
MC = (0.0, 196.0)                  # concentric with the arch (r 104 about z 196)
R_CLIP = 87.6                      # relief clipped to this circle (the neck runs down behind the banner)
RING_IN = (89.0, 92.0)             # thin inner gold keyline
RING_OUT = (95.0, 99.5)            # main gold ring (4.5 mm clear of the arch)
FLOAT1, FLOAT2 = 2 * t3b, t3b      # spacer-disc air gaps: back -> layer 1 (6 mm) and layer 2 -> layer 3 (3 mm)
GAP_AFTER = 2                      # FLOAT2 sits above this layer
SPACER_D = 8.0

# drawer
GAP_SIDE, GAP_TB = 0.75, 1.0
DR_HW = XI - GAP_SIDE              # drawer half-width (front and box)
DR_Z0, DR_Z1 = tc + GAP_TB, Z_SHELF - GAP_TB      # drawer front, bottom / top edge
DR_FRONT_Y = Y_FR - tc             # front face flush with the face frame front (y = -90.0)
DR_BACK_Y = Y_IN - 1.0             # drawer back stops 1 mm short; 1 mm felt bumpers close it flush
SIDE_H = 44.0                      # drawer side / back height above the drawer bottom
PEG_D, PEG_HOLE, PEG_L = 3.175, 3.15, 9.0     # 1/8 in brass stop peg, press fit in the floor
PEG_Y = -74.0
TRAVEL = 55.0
SLOT_PEG = 3.7
KNOB_Z = (DR_Z0 + DR_Z1) / 2

# banner
BN_W, BN_H = 186.0, 62.0           # walnut keyline backer
BN_KEY = 2.5                       # walnut keyline showing round the birch face
BN_Y = -66.0                       # backer rear face
# Lettering face (MODEL_BUILD_BRIEF_NICHE.md): Fraunces Medium, wght 500, opsz 9 (small-text optical size),
# static instance of the bundled OFL Fraunces-VF.ttf. Registered as a runtime key; geom.py is not edited.
FONT = "display_medium9"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
CAP_NAME, CAP_TITLE, CAP_YEARS = 18.0, 11.0, 11.0
MIN_NAME_CAP, MIN_YEARS_CAP = 12.0, 11.0
NAME_W = 140.0                     # name line max width: long names shrink (caps the billed engraving box)
# ENGRAVED serif floor at caps >= 9.5 mm: stem >= 1.7, hairline >= 0.5, gap >= 0.7. No thickening;
# tight crotches get 0.35 mm inside-corner rounding only. (Cut-through parts keep min web 2 mm.)
MIN_CAP, MIN_STEM, MIN_HAIR, MIN_GAP, MIN_WEB = 9.5, 1.7, 0.5, 0.7, 2.0
CROTCH_R = 0.35

PRICE = 309
PONOKO_MIN = 50.0
HW_COST = 2.80     # ESTIMATE: brass knob + M4 bolt 1.35, 2 x 1/8 in brass pins 0.40, sawtooth + nails 0.15,
#                    4 felt pads + 2 felt bumpers 0.30, glue sachet 0.30, printed card / placement guide 0.30
BOX = 4.50         # ESTIMATE: 340 x 290 x 60 flat kraft kit box (parts packed flat) + stiffener
EXTRAS = (round(HW_COST + BOX, 2), "brass knob + M4 bolt, 2 brass pins (stop peg, tag peg), sawtooth hanger, "
                                   "felt pads + bumpers, glue sachet, placement card, 340 x 290 x 60 flat kit box")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

DENY = re.compile(
    r"\b(POLICE|SHERIFF'?S?|DEPUTY|DEPARTMENT|DEPT|PD|P\.D\.|SO|S\.O\.|PRECINCT|CONSTABULARY|TROOPERS?|STATE PATROL|"
    r"HIGHWAY PATROL|PATROL DIVISION|MARSHALS?|FBI|DEA|ATF|CBP|ICE|TSA|USSS|SECRET SERVICE|BORDER PATROL|"
    r"HOMELAND|CUSTOMS|FEDERAL|BUREAU|AGENCY|DIVISION|UNIT \d+|COUNTY|CITY OF|TOWNSHIP|PARISH|STATE|NYPD|LAPD|"
    r"CHP|RCMP|MET POLICE|ARMY|NAVY|USMC|MARINES?|AIR FORCE|USAF|MILITARY|DOD|"
    r"BADGE|SHIELD|STAR|EMBLEM|LOGO|SEAL|PATCH|INSIGNIA|CREST|"
    r"INC|LLC|CORP|COMPANY|ASSOCIATION|FOUNDATION|K9 ?STORM|MALINOIS ?CO|RUFFWEAR|KONG)\b")


# ------------------------------------------------------------------ helpers
def _catmull(pts, n=10, closed=True):
    P = list(pts)
    if closed:
        P = [P[-1]] + P + [P[0], P[1]]
    else:
        P = [P[0]] + P + [P[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = (np.array(P[j], float) for j in (i - 1, i, i + 1, i + 2))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                    + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
    return out


def _largest(g):
    ps = [p for p in G.polys(g) if p.area > 0]
    return max(ps, key=lambda p: p.area) if ps else Polygon()


def ring(cx, cy, r0, r1, res=160):
    return Point(cx, cy).buffer(r1, quad_segs=res // 4).difference(Point(cx, cy).buffer(r0, quad_segs=res // 4))


# ------------------------------------------------------------------ shepherd head (design units, facing right)
# Generic German shepherd head + neck in profile. The outline (HEAD, INNER_EAR, EYE_C, NOSE_C, BROW, mouth line)
# is copied read-only from kit_k9_paw_relief_ornament.py (redrawn 2026-12-17, passed QA there), in its art units,
# and scaled up 2x here: a tall wide-based ear with an inner-ear hollow, a domed skull, a clear stop, a long deep
# muzzle to a blunt nose pad, a square chin and lower jaw line, a throat and a thick neck. The ruff is a few
# soft, irregular fur tufts down the back of the neck and on the chest (no regular scallops). No breed-registry or
# agency artwork was used.
HEAD = [
    (-27.0, -36.0), (-26.5, -24.0), (-25.0, -13.0), (-22.0, -4.0), (-18.0, 4.0), (-14.5, 9.5),    # back of neck
    (-13.0, 14.0), (-12.8, 20.0), (-11.8, 27.0), (-9.8, 33.0), (-7.5, 37.3), (-5.5, 38.3),        # ear, back edge
    (-4.2, 37.3), (-3.0, 33.0), (-1.0, 27.0), (1.6, 22.0), (3.4, 19.0),                           # ear, front edge
    (7.0, 18.0), (10.0, 16.5), (12.5, 14.3), (14.5, 13.8),                                        # forehead, stop
    (21.0, 13.3), (27.0, 12.8), (31.6, 12.3), (32.6, 12.4),                                       # deep muzzle top
    (33.6, 13.1), (35.2, 13.4), (36.6, 12.6), (37.3, 10.8), (37.4, 8.4), (36.9, 6.4), (35.9, 5.3),  # nose pad
    (36.1, 3.2), (35.7, 0.8), (34.6, -0.4), (33.2, -0.9), (32.4, -1.6),                           # upper lip
    (32.9, -3.0), (32.6, -5.4), (31.0, -7.2),                                                     # chin
    (25.0, -8.6), (18.0, -9.8), (12.0, -11.0), (7.5, -12.4), (4.5, -14.4),                        # lower jaw
    (2.8, -18.0), (2.4, -24.0), (3.2, -36.0),                                                     # throat, chest
]
EAR = HEAD[6:17]                   # ear outline (closed back along its base)
INNER_EAR = [(-8.6, 19.6), (-6.6, 31.4), (-3.4, 20.8)]
NECK_BACK, CHEST = (1, 5), (45, 47)
NECK_TUFTS = [(0.06, 0.26, 1.5, 0.7), (0.30, 0.50, 2.2, 0.9), (0.54, 0.73, 1.6, 0.5), (0.77, 0.93, 1.0, 0.4)]
CHEST_TUFTS = [(0.06, 0.36, 1.3, 0.6), (0.42, 0.74, 1.8, 0.7)]
MOUTH = [(32.4, -1.6), (26.0, -2.6), (19.0, -3.6), (13.0, -4.6), (8.5, -5.4)]
EYE = (7.2, 8.6)
EYE_AX = (2.6, 1.35, -14.0)        # almond half-axes (design units) and tilt (deg): outer corner high
NOSE_C = (34.4, 9.6)
BROW_C = (5.4, 13.2)
DC = (2.7, 3.6)                    # medallion centre in design units
R_D = 36.5                         # design clip radius (maps to R_CLIP)
S = R_CLIP / R_D                   # = 2.4 mm per design unit (head ~150 mm, ~72% of the 208 mm opening)


def _tufts(pts, a, b, tufts, outward=1):
    """Replace pts[a..b] by a few soft, irregular fur tufts (t0, t1, amp, lean) pointing down the run.
    Copied from kit_k9_paw_relief_ornament.py."""
    line = LineString(pts[a:b + 1])
    L = line.length
    out = []

    def frame(t):
        p = line.interpolate(t * L)
        q, r = line.interpolate(min(t * L + 0.3, L)), line.interpolate(max(t * L - 0.3, 0))
        tx, ty = q.x - r.x, q.y - r.y
        ln = math.hypot(tx, ty) or 1.0
        return p, tx / ln, ty / ln

    t_prev = 0.0
    for t0, t1, amp, lean in tufts:
        for j in range(0, 4):
            p, _, _ = frame(t_prev + (t0 - t_prev) * j / 4.0)
            out.append((p.x, p.y))
        g = math.log(0.5) / math.log(0.62)
        for j in range(0, 13):
            u = j / 12.0
            f = math.sin(math.pi * u ** g) ** 1.3
            p, tx, ty = frame(t0 + (t1 - t0) * u)
            nx, ny = -ty * outward, tx * outward
            out.append((p.x + nx * amp * f + tx * lean * f, p.y + ny * amp * f + ty * lean * f))
        t_prev = t1
    for j in range(0, 5):
        p, _, _ = frame(t_prev + (1.0 - t_prev) * j / 4.0)
        out.append((p.x, p.y))
    return pts[:a] + out + pts[b + 1:]


@lru_cache(maxsize=1)
def silhouette():
    pts = list(HEAD)
    pts = _tufts(pts, CHEST[0], CHEST[1], CHEST_TUFTS, outward=1)
    pts = _tufts(pts, NECK_BACK[0], NECK_BACK[1], NECK_TUFTS, outward=1)
    poly = Polygon(_catmull(pts, 6)).buffer(0)
    poly = poly.buffer(0.3, quad_segs=8).buffer(-0.3, quad_segs=8)
    clip = Point(*DC).buffer(R_D, quad_segs=64)
    return _largest(poly.intersection(clip))


def _seg_dist(X, Y, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(X - (ax + t * dx), Y - (ay + t * dy))


def _poly_dist(X, Y, pts):
    return np.min([_seg_dist(X, Y, a, b) for a, b in zip(pts[:-1], pts[1:])], axis=0)


def _g(X, Y, c, r):
    return np.exp(-((X - c[0]) ** 2 + (Y - c[1]) ** 2) / (2 * r * r))


def _ge(X, Y, c, rx, ry, ang):
    a = math.radians(ang)
    u = (X - c[0]) * math.cos(a) + (Y - c[1]) * math.sin(a)
    v = -(X - c[0]) * math.sin(a) + (Y - c[1]) * math.cos(a)
    return np.exp(-((u / rx) ** 2 + (v / ry) ** 2) / 2)


# ornament's tan / mask pattern (copied read-only from kit_k9_paw_relief_ornament.py, art units)
MASK_REGION = [
    (-40.0, -40.0), (-40.0, 45.0), (45.0, 45.0), (45.0, -1.6), (32.4, -1.6), (26.0, -2.6), (19.0, -3.6),
    (13.0, -4.6), (8.5, -5.2), (5.5, -8.6), (1.5, -9.6), (-1.5, -5.0), (-5.5, 1.0), (-7.5, 6.5)]
NOSE_ZONE = [(31.0, 4.5), (45.0, 4.5), (45.0, 20.0), (31.0, 20.0)]
NOSE_R = (1.7, 2.3)
SADDLE_EDGE = [(-7.5, 6.5), (-10.5, 0.0), (-13.0, -8.0), (-15.0, -16.0), (-16.5, -24.0), (-17.5, -40.0)]
SADDLE_TUFTS = [(0.08, 0.30, 1.5, 0.6), (0.36, 0.60, 1.9, 0.8), (0.66, 0.88, 1.3, 0.5)]
BROW = ((1.8, 14.2), 4.2, 2.2, -12.0)   # ornament's tan brow spot, enlarged a little so it reads at 2.4x
CHEEK = [
    (-1.5, 3.0), (1.5, 3.8), (5.0, 3.2), (9.0, 1.8), (13.0, 0.4), (17.0, -0.4), (22.0, -1.1), (26.0, -1.5),
    (26.0, -4.0), (17.0, -5.5), (10.0, -7.0), (5.0, -9.0), (1.0, -8.5), (-2.0, -5.0), (-2.5, 0.0)]
EYE_RX, EYE_RY = 3.0, 1.9          # almond (art units): 14.4 x 9.1 mm at 2.4x
EYE_RIM = 0.8                      # birch rim round the engraved-dark pupil (art units)
N_LAYERS = 5
LAYER_MATS = [BIR3, WAL3, WAL3, WAL3, BIR3]   # pale outline, walnut mask, walnut mass, walnut crown, birch tan


def _W(g):
    """Art units -> world (x, z on the back panel)."""
    return affinity.translate(affinity.scale(g, S, S, origin=DC), MC[0] - DC[0], MC[1] - DC[1])


def _smooth_poly(pts, n=6):
    return Polygon(_catmull(pts, n)).buffer(0)


def _soft(g, r):
    """Round every corner of g by about r mm (closing then opening, round joins)."""
    return g.buffer(r, quad_segs=12).buffer(-2 * r, quad_segs=12).buffer(r, quad_segs=12)


def _clean(g, prev, step_in, min_area=100.0, min_hole=3.0):
    """Laser-clean one layer: >= step_in inside the layer below, webs >= 2.6 mm, no slivers, small holes dropped."""
    if prev is not None:
        g = g.intersection(prev.buffer(-step_in, quad_segs=12))
    g = g.buffer(-1.3, quad_segs=12).buffer(1.3, quad_segs=12)
    if prev is not None:
        g = g.intersection(prev.buffer(-step_in, quad_segs=12))
    out = []
    for p in G.polys(g):
        if p.area < min_area:
            continue
        holes = [r for r in p.interiors if Polygon(r).buffer(-min_hole / 2).area > 0]
        out.append(Polygon(p.exterior, holes))
    return unary_union(out).simplify(0.05, preserve_topology=True)


def eye_shape(grow=0.0):
    e = G.ellipse(EYE[0], EYE[1], EYE_RX + grow, EYE_RY + grow, 40)
    return _W(affinity.rotate(e, EYE_AX[2], origin=EYE))


@lru_cache(maxsize=1)
def relief_layers():
    """World-space layer outlines, layer 1 (largest) .. 5: smooth nested inward offsets of the ornament head.
      1 birch : full silhouette (a clean pale outline round the whole head against the walnut back)
      2 walnut: mask + saddle (ornament pattern), inner ear left open, eye hole
      3 walnut: head mass (skull, cheek, muzzle), a rounded inset of the mask; stepped eye socket
      4 walnut: crown (skull dome + muzzle bridge), a further rounded inset; stepped eye socket
      5 birch : tan brow spot over the eye (ornament pattern; the tan cheek / jaw is layer 1's birch below the mask)
    The eye is a stepped socket through 2-4; the dark pupil is engraved on layer 1 inside a birch rim."""
    sil = _W(silhouette())
    clip = Point(*MC).buffer(R_CLIP, quad_segs=64)
    l1 = _largest(_soft(sil, 1.5).intersection(clip))
    saddle = Polygon([(-40.0, 45.0)] + _tufts(list(SADDLE_EDGE), 0, len(SADDLE_EDGE) - 1, SADDLE_TUFTS, outward=1)
                     + [(-40.0, -40.0)]).buffer(0)
    region = _W(unary_union([Polygon(MASK_REGION).buffer(0), saddle]))
    l2 = unary_union([l1.buffer(-3.0, quad_segs=12),
                      l1.buffer(-2.0, quad_segs=12).intersection(_W(Polygon(NOSE_ZONE)))]).intersection(region)
    l2 = l2.difference(_W(_smooth_poly(INNER_EAR, 8)).buffer(1.0))
    l2 = _soft(l2, 1.2)
    l2 = _largest(_clean(l2, l1, 2.0))
    head = _W(Polygon([(-16.0, 40.0), (40.0, 40.0), (40.0, -14.0), (0.0, -14.0), (-12.0, -6.0)]))  # not the neck
    l3 = _soft(l2.buffer(-3.2, quad_segs=12).intersection(head.buffer(6.0)), 3.0)
    l3 = l3.difference(_W(_smooth_poly(INNER_EAR, 8)).buffer(3.5))   # the ear stays two layers
    l3 = _largest(_clean(l3, l2, 3.0))
    skull = _W(G.ellipse(-0.5, 10.5, 10.5, 9.0, 48))
    bridge = _W(LineString([(6.0, 10.0), (31.0, 9.2)]).buffer(3.4, quad_segs=12))
    l4 = _soft(unary_union([skull, bridge]).intersection(l3.buffer(-3.2, quad_segs=12)), 2.5)
    l4 = _largest(_clean(l4, l3, 3.2))
    # stepped almond eye socket: 2.0 mm wider per layer up, so it reads as a carved orbit
    l2 = l2.difference(eye_shape())
    l3 = l3.difference(eye_shape(2.0 / S))
    l4 = l4.difference(eye_shape(4.0 / S))
    l3, l4 = _clean(l3, None, 0), _clean(l4, None, 0)
    bc, brx, bry, bt = BROW
    brow = affinity.rotate(G.ellipse(bc[0], bc[1], brx, bry, 40), bt, origin=bc)
    tan = _W(brow)                 # the cheek tan is the pale birch jaw of layer 1 at this scale
    l5 = _soft(tan.difference(eye_shape(5.0 / S)), 1.0)
    l5 = _clean(l5, l4, 1.8, min_area=60.0)
    return [l1, l2, l3, l4, l5]


@lru_cache(maxsize=1)
def relief_engraves():
    """Dark engraving on the relief: the pupil on layer 1 (seen through the eye socket, birch rim round it) and the
    rounded nose pad on the top layer that carries the nose. World coords."""
    L = relief_layers()
    e = G.ellipse(EYE[0], EYE[1], EYE_RX - EYE_RIM, EYE_RY - EYE_RIM, 40)
    pupil = _W(affinity.rotate(e, EYE_AX[2], origin=EYE))
    nose = _W(G.ellipse(NOSE_C[0], NOSE_C[1], NOSE_R[0], NOSE_R[1], 40))
    k_nose = max(k for k in range(1, N_LAYERS + 1) if nose.buffer(0.5).within(L[k - 1]) or k == 2)
    nose = nose.intersection(L[k_nose - 1].buffer(-0.6))
    return {1: pupil, k_nose: nose}


def layer_mat(k):
    return LAYER_MATS[k - 1]


def layer_y(k):
    """Rear face y of layer k (1-based)."""
    y = Y_IN - FLOAT1
    for j in range(1, k):
        y -= MATERIALS[layer_mat(j)]["t"]
        if j == GAP_AFTER:
            y -= FLOAT2
    return y


def spacer_points(upper, lower, n=3, keep=None):
    """n spacer-disc centres hidden under `upper` (>= 4 mm inside it and inside `lower`), spread apart."""
    zone = upper.buffer(-(SPACER_D / 2 + 3.0)).intersection(lower.buffer(-(SPACER_D / 2 + 3.0)))
    if keep is not None:
        zone = zone.difference(keep)
    if zone.is_empty:
        raise ValueError("no room for spacers")
    c = polylabel(_largest(zone), tolerance=0.5)
    cand = [Point(x, y) for x in np.arange(zone.bounds[0], zone.bounds[2], 3.0)
            for y in np.arange(zone.bounds[1], zone.bounds[3], 3.0)]
    cand = [p for p in cand if zone.contains(p)]
    pts = [c]
    while len(pts) < n and cand:
        p = max(cand, key=lambda q: min(q.distance(r) for r in pts))
        pts.append(p)
    return [(p.x, p.y) for p in pts]


# ------------------------------------------------------------------ lettering (serif, unthickened)
TRACK = 1.0                        # extra letter spacing (mm): RANGER serif-to-serif gap 1.5 mm (0.6 gave 1.1)


def run(s, cap):
    g = G.text(s, FONT, cap, 0.0, 0.0, "left", TRACK)
    g = g.buffer(CROTCH_R, join_style=1).buffer(-CROTCH_R, join_style=1)   # inside-corner rounding only
    return g, G.text_width(s, FONT, cap) + TRACK * max(len(s) - 1, 0)


def stem_width(cap):
    """Main stem (mm): horizontal section through 'I' at half cap height."""
    g = G.text("I", FONT, cap, 0.0, 0.0, "left")
    b = g.bounds
    return g.intersection(LineString([(b[0] - 1, cap / 2), (b[2] + 1, cap / 2)])).length


def fit_line(s, cap, max_w, key, min_cap=MIN_CAP):
    w = run(s, cap)[1]
    c = cap if w <= max_w else math.floor(cap * max_w / w * 4) / 4
    if c < max(min_cap, MIN_CAP) - 1e-6:
        raise ValueError(f"{key} '{s}' too long for {max_w:.0f} mm at >= {min_cap} mm serif caps -> NEEDS_REVIEW")
    g, w = run(s, c)
    if stem_width(c) < MIN_STEM:
        raise ValueError(f"{key} '{s}': stem under {MIN_STEM} mm -> NEEDS_REVIEW")
    if A.min_stroke(g) < MIN_HAIR:
        raise ValueError(f"{key} '{s}': hairline under {MIN_HAIR} mm -> NEEDS_REVIEW")
    if A.min_gap(g) < MIN_GAP:
        raise ValueError(f"{key} '{s}': engraved gaps under {MIN_GAP} mm -> NEEDS_REVIEW")
    return g, w, c


def norm(s):
    return " ".join((s or "").upper().split())


def check_text(key, s):
    hit = DENY.search(s)
    if hit:
        raise ValueError(f"{key} contains '{hit.group(0)}': agency, department, rank, badge / emblem words and "
                         f"brands are not engraved -> NEEDS_REVIEW")
    return s


# ------------------------------------------------------------------ banner
def banner_outline(w, h):
    """Ribbon banner: gently arched top, straight base, swallowtail notches at both ends. Lower-left at (0, 0)."""
    rise = 6.0
    n = 48
    top = [(w * i / n, h - rise + rise * math.sin(math.pi * i / n)) for i in range(n + 1)]
    notch = 9.0
    pts = [(0, 0), (w, 0), (w - notch, (h - rise) / 2)] + top[::-1][:1] + top[::-1][1:]
    pts = [(0, 0), (w, 0), (w - notch, (h - rise) / 2 + 2)] + top[::-1] + [(notch, (h - rise) / 2 + 2)]
    return Polygon(pts).buffer(1.2, join_style=1).buffer(-2.4, join_style=1).buffer(1.2, join_style=1)


def banner_face_w():
    return BN_W - 2 * BN_KEY


def banner_text(name=NAME, title=TITLE, years=YEARS):
    """Engraving on the birch banner face (face coords, lower-left (0, 0)). Returns (geom, caps)."""
    fw, fh = banner_face_w(), BN_H - 2 * BN_KEY
    n = check_text("name", norm(name))
    if not n:
        raise ValueError("name is required")
    y = check_text("years", norm(years))
    if not y:
        raise ValueError("years are required")
    if not re.fullmatch(r"(19|20)\d\d( - (19|20)\d\d)?", y):
        raise ValueError(f"years '{y}' must look like 2016 - 2026 -> NEEDS_REVIEW")
    t = norm(title)
    if t and t not in TITLES:
        raise ValueError(f"title '{t}' is not on the fixed list -> NEEDS_REVIEW")
    cx = fw / 2
    gname, wname, cname = fit_line(n, CAP_NAME, NAME_W, "name", MIN_NAME_CAP)
    gyears, wyears, cyears = fit_line(y, CAP_YEARS, 110.0, "years", MIN_YEARS_CAP)
    geo, caps = [], dict(name=cname, years=cyears)
    base_name = 19.0 + (CAP_NAME - cname) / 2   # >= 4.5 mm clear between lines: each bills its own box
    geo.append(affinity.translate(gname, cx - wname / 2, base_name))
    geo.append(affinity.translate(gyears, cx - wyears / 2, 3.5))
    if t:
        gt, wt, ct = fit_line(t, CAP_TITLE, 80.0, "title", CAP_TITLE)
        geo.append(affinity.translate(gt, cx - wt / 2, 41.5))
        caps["title"] = ct
    else:
        caps["title"] = None
    g = unary_union(geo)
    face = banner_outline(fw, fh)
    if not face.buffer(-2.5).contains(g):
        raise ValueError("banner text runs within 2.5 mm of the banner edge -> NEEDS_REVIEW")
    return g, caps


def banner_face_shape():
    return banner_outline(banner_face_w(), BN_H - 2 * BN_KEY)


def banner_engrave(name=NAME, title=TITLE, years=YEARS):
    return banner_text(name, title, years)[0]


def min_stroke(g):
    return A.min_stroke(g)


def min_gap(g):
    return A.min_gap(g)


def min_stem(g):
    """Thinnest main stem (mm) among the engraved letters: each letter's widest inscribed circle (its stem), the
    smallest over letters; the hyphen (a short dash, not a letter) is skipped."""
    ps = [p for p in G.polys(g) if p.area > 0]
    if not ps:
        return 99.0
    tall = max(p.bounds[3] - p.bounds[1] for p in ps)
    ws = [2 * polylabel(p, tolerance=0.02).distance(p.exterior) for p in ps
          if p.bounds[3] - p.bounds[1] >= 0.5 * tall or (p.bounds[3] - p.bounds[1]) > 6.0]
    return min(ws) if ws else 99.0


# ------------------------------------------------------------------ case parts
def _tabs_x(L, D, t_tab, z_t=None):
    """Horizontal panel L (x) x D (y) with two tabs on each x end reaching t_tab into the side panels."""
    g = box(0, 0, L, D)
    tabs = [box(-t_tab, u, 0, u + TAB_W) for u in TAB_U] + [box(L, u, L + t_tab, u + TAB_W) for u in TAB_U]
    return unary_union([g] + tabs)


def side_shape():
    """Side panel in its own coords: u along depth (0 = front edge), v = z. Notches for the top / bottom tabs,
    through-slots for the shelf tabs."""
    g = box(0, 0, D_WALL, H)
    cut = []
    for u in TAB_U:
        u0 = D_WALL - (u + TAB_W)          # side u runs front -> back; panel tabs were laid out back -> front
        cut += [box(u0 - SLOT_CLEARANCE / 2, Z_SHELF - SLOT_CLEARANCE / 2,
                    u0 + TAB_W + SLOT_CLEARANCE / 2, Z_SHELF + t3w + SLOT_CLEARANCE / 2)]
    return g.difference(unary_union(cut))


def gold_rings_shape():
    """Outer ring + inner keyline ring as one part (Step 0: one bounding box instead of two, -$2.90), joined by
    four 3 mm bridges at 45, 135, 225 and 315 deg."""
    rr = unary_union([ring(0, 0, *RING_OUT), ring(0, 0, *RING_IN)])
    br = []
    for a in (45, 135, 225, 315):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        br.append(LineString([(c * (RING_IN[1] - 0.5), s_ * (RING_IN[1] - 0.5)),
                              (c * (RING_OUT[0] + 0.5), s_ * (RING_OUT[0] + 0.5))]).buffer(1.5, cap_style=2))
    return unary_union([rr] + br)


def face_frame_shape():
    """Lower-left (0, 0) = (x -W/2, z FR_Z0). Arched opening."""
    outer = G.rrect(W, H - FR_Z0, 2.0)
    r = OP_HW
    zc = OP_Z1 - r - FR_Z0
    op = unary_union([box(W / 2 - r, OP_Z0 - FR_Z0, W / 2 + r, zc), Point(W / 2, zc).buffer(r, quad_segs=48)])
    op = op.buffer(-3, join_style=1).buffer(3, join_style=1)
    return outer.difference(op)


# ------------------------------------------------------------------ build
def build(name=NAME, title=TITLE, years=YEARS, drawer_open=38.0):
    parts, comps = [], []
    # --- case
    sh = side_shape()
    parts.append(Part("case_side", CASE, sh,
                      poses=[Pose((-W / 2, Y_FR, 0), (90, 0, 90)), Pose((W / 2 - tc, Y_FR, 0), (90, 0, 90))],
                      note="Two sides (one part, cut x2). The slots take the shelf tabs; top and bottom glue between them."))
    hp = box(0, 0, 2 * XI, D_WALL)     # Step 0: top / bottom butt-glued between the sides (tabs cost $0.60)
    parts.append(Part("case_bottom", BIR3,
                      hp.difference(Point(XI, PEG_Y - Y_FR).buffer(PEG_HOLE / 2, quad_segs=12)),
                      poses=[flat(-XI, Y_FR, 0)],
                      note="Floor of the drawer bay (hidden: Baltic birch, Step 0 saving); the small hole takes the brass stop "
                           "peg from below."))
    parts.append(Part("case_top", CASE, hp, poses=[flat(-XI, Y_FR, H - tc)], note="Top, glued between the sides."))
    # shelf: tabs into side slots + two slots for the banner backer tabs
    shelf = _tabs_x(2 * XI, D_WALL, tc)
    bslots = [box(XI + sx - 10 - SLOT_CLEARANCE / 2, (BN_Y - Y_FR) - t3w - SLOT_CLEARANCE / 2,
                  XI + sx + 10 + SLOT_CLEARANCE / 2, (BN_Y - Y_FR) + SLOT_CLEARANCE / 2) for sx in (-60.0, 60.0)]
    parts.append(Part("shelf", WAL3, shelf.difference(unary_union(bslots)), poses=[flat(-XI, Y_FR, Z_SHELF)],
                      note="Display floor / drawer-bay ceiling. The two small slots take the banner tabs."))
    back = G.rrect(W, H, 2.0)
    parts.append(Part("back_panel", WAL3, back, poses=[upright(-W / 2, 0.0, 0.0)],
                      note="Glued to the rear edges of the case. Dark field behind the relief; the self-adhesive "
                           "sawtooth hanger goes on its back."))
    ff = face_frame_shape().difference(Point(W / 2 + TAG_X, TAG_Z - FR_Z0).buffer(PEG_HOLE / 2, quad_segs=12))
    parts.append(Part("face_frame", CASE, ff, poses=[upright(-W / 2, Y_FR, FR_Z0)],
                      note="Arched front frame, glued to the front edges of the sides, top and shelf."))

    # --- gold rings (one accent material)
    parts.append(Part("gold_rings", GOLD, gold_rings_shape(),
                      poses=[upright(MC[0], Y_IN, MC[1])],
                      note="Gold mirror acrylic: the main ring and the thin inner keyline, one piece joined by four "
                           "small bridges on the diagonals. Glued to the back panel."))

    # --- relief
    layers = relief_layers()
    engr = relief_engraves()
    for k, g in enumerate(layers, start=1):
        g = affinity.translate(g, -MC[0], -MC[1])
        lbl = engr.get(k)
        lbl = affinity.translate(lbl, -MC[0], -MC[1]) if lbl is not None else None
        mat = layer_mat(k)
        parts.append(Part(f"relief_{k}", mat, g, engrave=lbl,
                          poses=[upright(MC[0], layer_y(k), MC[1])],
                          note=f"Relief layer {k} of {N_LAYERS} ({'birch' if mat == BIR3 else 'walnut'})."))
    # spacers: back -> layer 1 (pairs = 6 mm air gap) and layer 2 -> layer 3 (singles = 3 mm shadow gap)
    disc = Point(0, 0).buffer(SPACER_D / 2, quad_segs=16)
    l1 = layers[0]
    sp1 = spacer_points(l1, l1.buffer(50), 3)
    sp2 = spacer_points(layers[GAP_AFTER], layers[GAP_AFTER - 1], 3)
    sposes = []
    for (x, z) in sp1[:3]:
        sposes += [upright(x, Y_IN, z), upright(x, Y_IN - t3b, z)]
    for (x, z) in sp2:
        yk = layer_y(GAP_AFTER) - MATERIALS[layer_mat(GAP_AFTER)]["t"]
        sposes += [upright(x, yk, z)]
    parts.append(Part("spacer_disc", BIR3, disc, poses=sposes,
                      note=f"Hidden {SPACER_D:.0f} mm birch discs: pairs give a 6 mm air gap behind layer 1, singles a "
                           "3 mm shadow gap between layers 2 and 3."))

    # --- banner
    eng, caps = banner_text(name, title, years)
    bk = banner_outline(BN_W, BN_H)
    tabs = [box(BN_W / 2 + sx - 10, -t3w, BN_W / 2 + sx + 10, 0.5) for sx in (-60.0, 60.0)]
    parts.append(Part("banner_backer", WAL3, unary_union([bk] + tabs),
                      poses=[upright(-BN_W / 2, BN_Y, Z_DISP)],
                      note="Walnut keyline banner; its two tabs drop into the shelf slots."))
    parts.append(Part("banner_face", BIR3, banner_face_shape(), engrave=eng,
                      poses=[upright(-BN_W / 2 + BN_KEY, BN_Y - t3w, Z_DISP + BN_KEY)],
                      note="Birch banner face, engraved; glued centred on the walnut backer (2.5 mm keyline)."))

    # --- drawer (shown pulled out drawer_open mm)
    o = -drawer_open
    fw, fh = 2 * DR_HW, DR_Z1 - DR_Z0
    front = G.rrect(fw, fh, 1.5).difference(Point(fw / 2, KNOB_Z - DR_Z0).buffer(2.2, quad_segs=12))
    parts.append(Part("drawer_front", CASE, front, poses=[upright(-DR_HW, DR_FRONT_Y + tc + o, DR_Z0)],
                      note="Inset walnut drawer front, 0.75 mm side / 1 mm top and bottom gaps; brass knob on an M4 "
                           "bolt through the centre hole."))
    db_y0 = DR_FRONT_Y + tc                                   # drawer bottom front edge (behind the front)
    db_d = DR_BACK_Y - db_y0                                   # 79.4
    bw = 2 * DR_HW
    peg_local = PEG_Y - db_y0                                  # peg position in drawer-bottom coords when closed
    slot = box(bw / 2 - SLOT_PEG / 2, peg_local - SLOT_PEG / 2, bw / 2 + SLOT_PEG / 2,
               peg_local + TRAVEL + SLOT_PEG / 2).buffer(SLOT_PEG / 2 - 0.01, quad_segs=8)
    tab_slots = []
    for u in (14.0, db_d - 34.0 - t3b):
        for sx in (t3b / 2, bw - t3b / 2):
            tab_slots.append(box(sx - t3b / 2 - SLOT_CLEARANCE / 2, u - SLOT_CLEARANCE / 2,
                                 sx + t3b / 2 + SLOT_CLEARANCE / 2, u + 20 + SLOT_CLEARANCE / 2))
    for xx in (bw * 0.25, bw * 0.75):
        tab_slots.append(box(xx - 10 - SLOT_CLEARANCE / 2, db_d - t3b - SLOT_CLEARANCE / 2,
                             xx + 10 + SLOT_CLEARANCE / 2, db_d + SLOT_CLEARANCE / 2 - 0.0))
    dbottom = box(0, 0, bw, db_d).difference(slot)      # Step 0: glued butt joints (tabs cost $2.40)
    # back slots sit on the bottom's rear edge -> make them closed by trimming 0.0: keep as notches
    parts.append(Part("drawer_bottom", BIR3, dbottom, poses=[flat(-DR_HW, db_y0 + o, tc)],
                      note=f"Slides on the case floor. The {SLOT_PEG} mm slot rides on the stop peg: "
                           f"{TRAVEL:.0f} mm of travel."))
    side_len = db_d - t3b
    dside = box(0, 0, side_len, SIDE_H)
    parts.append(Part("drawer_side", BIR3, dside,
                      poses=[Pose((-DR_HW, db_y0 + o, tc + t3b), (90, 0, 90)),
                             Pose((DR_HW - t3b, db_y0 + o, tc + t3b), (90, 0, 90))],
                      note="Two drawer sides; tabs into the drawer bottom; front ends glued to the walnut front."))
    dback = box(0, 0, bw - 2 * t3b, SIDE_H)
    parts.append(Part("drawer_back", BIR3, dback,
                      poses=[upright(-DR_HW + t3b, DR_BACK_Y + o, tc + t3b)],
                      note="Drawer back between the sides; two felt bumpers on its rear face close it flush."))

    # --- components (hardware + customer's own)
    yk = DR_FRONT_Y + o
    comps += [
        Component("brass_knob_neck", "cyl", (6.0, 9.0), "brass", [Pose((0, yk, KNOB_Z), (90, 0, 0))]),
        Component("brass_knob_head", "cyl", (11.0, 9.0), "brass", [Pose((0, yk - 9.0, KNOB_Z), (90, 0, 0))]),
        Component("stop_peg_brass", "cyl", (PEG_D / 2, PEG_L), "brass", [Pose((0, PEG_Y, tc - PEG_L + 2.6 + 0.0))]),
        Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu", [Pose((-20.0, 0.0, H - 40.0))]),
        Component("felt_pads", "cyl", (6.0, 1.5), "rubber",
                  [Pose((sx * (W / 2 - 16), sy, -1.5)) for sx in (-1, 1) for sy in (Y_FR + 14, Y_IN - 14)]),
        # brass tag peg through the frame's lower rail, right of the banner: hangs one real tag in view
        Component("tag_peg_brass", "cyl", (PEG_D / 2, 16.0), "brass", [Pose((TAG_X, Y_FR + 6.0, TAG_Z), (90, 0, 0))]),
        Component("customer_tag_not_included", "cyl", (11.0, 1.2), "brushed_alu",
                  [Pose((TAG_X, Y_FR - tc - 4.0, TAG_Z - 15.0), (90, 0, 0))]),
        Component("customer_collar_not_included", "box", (150.0, 24.0, 4.0), "leather",
                  [Pose((-80.0, yk + tc + 22.0 - 0.0, tc + t3b + 0.2))]),
        Component("customer_collar_buckle_not_included", "box", (26.0, 28.0, 5.0), "brushed_alu",
                  [Pose((60.0, yk + tc + 20.0, tc + t3b + 0.2))]),
    ]
    info = dict(caps=caps, layers=layers, spacers=len(sposes))
    return parts, comps, info


# ------------------------------------------------------------------ cost (costing.py method, Ponoko route + floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        mat = sqin / 144 * costing.WASTE * sqft
        cut_in = p.shape.boundary.length / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, qty=p.qty, sqin=sqin * p.qty, mat=mat * p.qty,
                         cut_in=cut_in * p.qty, cut=cut_in * cut_rate * p.qty, eng_sqin=eng_sqin * p.qty,
                         eng=eng_sqin * costing.ENGRAVE_PER_SQIN * p.qty))
    return rows


def fab(parts):
    return sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))


def unit_cost(parts, n, price=PRICE):
    v = fab(parts)
    f = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return f + EXTRAS[0] + fee, v


# ------------------------------------------------------------------ product
@product
def k9_relief_shadow_box():
    parts, comps, info = build()
    u10, v = unit_cost(parts, 10)
    m10 = (PRICE - u10) / PRICE * 100
    n_parts = len(parts)
    n_pcs = sum(p.qty for p in parts)
    fulfil = (
        "\n\n## Vendor split\n\nPonoko only, one order and one shipment (Pololu is closed to new laser work through "
        "2026): walnut 3.2 mm, Baltic birch 3 mm, gold mirror acrylic 3 mm (3 sheet stocks). Rates are costing.py's "
        "Pololu-route rates as a proxy for Ponoko (not verified); $50 Ponoko order floor applied.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut all sheets; engrave the banner face (per order) | Ponoko (one order) | "
        "Off the laser finished, no stain or paint; gold acrylic keeps its film |\n"
        "| Brass knob + M4 bolt, 2 brass pins, sawtooth hanger, felt, glue, card, kit box | Hardware supplier, "
        "drop-shipped to the packer (or Ponoko packs) | Catalogue items |\n"
        "| Per-order banner text | Automated: `personalize.py --csv` | Deny-list sends agency / badge words to "
        "NEEDS_REVIEW |\n"
        "| Assemble (about 1.5 h + glue time) | Customer | Steps in the assembly list |\n"
        "| Remaining Andrew touch | First-article test cut (drawer fit, relief stack) once | Batch with the next "
        "test order |\n")
    return Product(
        SLUG, "K9 Relief Shadow Box", PRICE, "pet",
        f"K9 service shadow box, {W:.0f} x 90 x {H:.0f} mm: a deep walnut box frame with an arched face frame, an "
        f"{N_LAYERS}-layer stacked birch / walnut relief of a German shepherd head floating on spacers inside a "
        "double gold mirror ring, a raised serif-engraved birch banner on a walnut keyline (\"RANGER\" / \"K9\" / "
        "\"2016 - 2026\"), and a working walnut collar drawer with a brass knob in the base.",
        parts, components=comps, priority=1, camera="front_3q",
        hardware=[
            "Brass cabinet knob, 22 mm, with M4 x 12 bolt (drawer pull)",
            f"Brass rod 1/8 in (3.18 mm): 1 x {PEG_L:.0f} mm drawer stop peg, 1 x 16 mm tag peg",
            "Sawtooth hanger + 2 nails; 4 self-adhesive felt pads 12 mm; 2 felt bumpers 1 mm (drawer back)",
            "Wood glue (Titebond II), about 30 ml; clear gel glue for the gold ring",
            "Not included: the dog's own collar and tags (shown in the 3D as 'customer's own')"],
        assembly=[
            "Lay out the parts. Match the relief layers to the numbered outlines on the placement card (1 = largest, "
            "birch; 2-4 walnut; 5 = the small birch brow spot); spacer discs are the small birch circles; keep the film on the "
            "gold ring until step 6.",
            "Case: push the shelf tabs into the slots of the two sides (the two small shelf slots toward the "
            "front), then glue the top and bottom between the sides, flush at the ends. Square it against the back "
            "panel (dry), let it set 30 min.",
            "Glue the back panel onto the rear edges, flush all round.",
            "Drawer: glue the two sides and the back onto the drawer bottom (flush at the edges; use the case bay as "
            "a square), then glue the walnut front across the front ends. Fit the brass knob with its M4 bolt. Stick "
            "the 2 felt bumpers on the back.",
            "Slide the drawer into the bay. Lift the case and push the 9 mm brass stop peg up into the floor hole "
            "until it is flush underneath: it rides in the slot in the drawer bottom and stops the drawer at 55 mm. "
            "(To take the drawer out, open it fully and push the peg down through the slot with a pencil.)",
            "Peel the film off the gold ring and glue it to the back panel, centred with the placement card.",
            "Relief: glue 3 pairs of spacer discs on the back inside the inner ring (the card shows where), glue "
            "layer 1 on them, then layer 2 on its outline. Glue 3 single discs on layer 2 and stack "
            "layers 3-5. Weight lightly for 1 h.",
            "Glue the birch banner face on the walnut banner, centred (2.5 mm walnut keyline all round), and drop its "
            "tabs into the shelf slots with a drop of glue.",
            "Glue the face frame onto the front edges of the sides, top and shelf. Press the 16 mm brass tag peg into "
            "the small hole in the frame's right stile and hang one of the dog's own tags on it. Stick the "
            "felt pads under the corners; hang it from the sawtooth or stand it on a shelf."],
        sample_text=f"{NAME} / {TITLE} / {YEARS}",
        personalization="Dog's name, an optional title from a fixed list (K9, K-9, HERO), and the "
                        "service years, engraved on the birch banner (Fraunces serif). Agency, department, rank, "
                        "badge and brand words go to NEEDS_REVIEW.",
        process_notes=(
            f"PREMIUM tier. Price ${PRICE} set at Step 0 from the build cost to a >= 50 % margin at batch 10 "
            f"(unit cost ${u10:.2f}, fab ${v:.2f}, margin {m10:.1f} %). {n_parts} distinct parts, {n_pcs} pieces. "
            "The relief is 5 smooth nested inward offsets (round joins) of the shepherd head approved on "
            "kit_k9_paw_relief_ornament, scaled 2.4x, with its tan / mask pattern; webs >= 2.6 mm, >= 2 mm step "
            "between layers; the almond eye is a stepped socket through layers 2-4 over an engraved pupil on layer 1. "
            "Lettering: Fraunces Medium opsz 9 (OFL), unthickened: stem >= 1.7, hairline >= 0.5, gap >= 0.7 mm. "
            "No badge, star, shield or agency art." + fulfil))


if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    layers = relief_layers()
    fig, ax = plt.subplots(figsize=(9, 9))
    ax.add_patch(plt.Circle(MC, RING_OUT[1], color="#d4a530"))
    ax.add_patch(plt.Circle(MC, RING_OUT[0], color="#3a2414"))
    ax.add_patch(plt.Circle(MC, RING_IN[1], color="#d4a530"))
    ax.add_patch(plt.Circle(MC, RING_IN[0], color="#3a2414"))
    for k, g in enumerate(layers, start=1):
        for p in G.polys(g):
            ax.fill(*p.exterior.xy, color=("#e6cc9a" if k % 2 else "#5a3620"), ec="k", lw=0.3)
            for r in p.interiors:
                ax.fill(*r.xy, color="#222", ec="k", lw=0.3)
    ax.set_aspect("equal")
    ax.set_xlim(-100, 100)
    ax.set_ylim(MC[1] - 100, MC[1] + 100)
    plt.savefig(sys.argv[1] if len(sys.argv) > 1 else "k9_relief_dbg.png", dpi=90)
    print("areas", [round(g.area) for g in layers])
