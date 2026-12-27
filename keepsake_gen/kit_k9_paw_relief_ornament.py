"""ADD-ON kit (MODEL_QUEUE row 121): K9 relief ornament, the matching add-on to the PREMIUM k9-relief-shadow-box
(row 119, kit_k9_relief_shadow_box.py).

Spec (no concept image; image generation paused until Dec 22): a 90 mm round layered walnut and birch medallion; a
three-layer stacked relief of a German shepherd head (topo-style contour layers) floated on spacers for a shadow
gap; a thin gold mirror acrylic ring around the edge; the dog's name engraved in serif capitals on a small birch tab
below ("RANGER"); a hanging hole for a supplied leather loop. No badge, emblem, star or shield.

The shepherd head is drawn for this kit (redrawn 2026-12-17 after review: the earlier copy of the parent's height
field read as a llama / bird at 90 mm). It is checked as a black silhouette first (tall wide-based ear with a
rounded point, clear stop, deep boxy muzzle that keeps its depth to a square end, a proud nose bump, square upper
lip and chin, thick lower jaw, an uneven fur wave down the back of the neck), then layered as nested contours. Second review pass
(2026-12-17, "reads more fox than shepherd"): deeper/boxier muzzle, engraved-dark nose pad, the eye moved into the
walnut mask (hole with a birch rim, engraved pupil), tan follows the real pattern (brow spot + cheek along the jaw),
9.5 mm name caps, banner 104 -> 98 mm and a kraft hang card instead of a box so standalone long names clear 50 %. If the parent kit adopts better art later, this drawing can be re-used or replaced.

Design techniques (MODEL_BUILD_BRIEF_NICHE "DESIGN TECHNIQUES"):
  T1  stepped contour relief: 3 nested contour layers (birch silhouette / walnut mask + saddle + ear rim / birch
      brow spot and cheek) of the shepherd head over the walnut back; the 2.3 mm birch outline of layer 1 is the
      keyline that separates the walnut mask from the walnut back (chosen over a birch back: $0 extra)
  (+) engraved dark accents on the relief: nose pad (layer 2) and pupil (layer 1, seen through the mask's eye hole)
  T2  spacer-floated layers: the relief floats 3 mm off the back on 3 hidden 3 mm foam pads (shadow gap; foam pads
      instead of laser-cut birch discs save $0.41 a unit of cut length, which keeps the standalone margin >= 50 %)
  T9  ONE gold mirror accent: the thin keyline ring round the edge (the only light-catching material)
  T20 mixed species + keyline: walnut back shows a 2 mm keyline round the birch name tab and outside the ring
  T42/T44 serif name (Fraunces Medium, 9 pt optical size, OFL, unthickened) on a swallowtail tab that breaks below the round frame

World: x right (centred), -Y toward the viewer, z up, mm. Back rear face at y = 0; medallion centre at (0, Z_C).

Parts (one Ponoko order; 3 sheet stocks: walnut 3.2, birch 3, gold mirror acrylic 3):
  back      walnut 3.2: 90 mm disc + bail with the 5 mm cord hole on top + the name-tab backer below
  ring      gold mirror acrylic 3: 87 / 81 mm keyline ring (1.5 mm walnut lip outside it)
  name_tab  birch 3: swallowtail tab, name engraved, glued on the walnut backer (2 mm walnut keyline)
  (spacers) 3 x 3 mm foam mounting pads (bought in): hidden between the back and relief layer 1
  relief_1  birch 3: the whole head + neck silhouette (light throat, chest ruff and lower jaw)
  relief_2  walnut 3.2: the dark mask: skull, ear rim (inner ear open), muzzle to the mouth line, neck saddle, the
            eye as a hole (birch rim of layer 1 shows), nose pad engraved dark
  relief_3  birch 3: the tan brow spot and the cheek band along the jaw, 1.5 mm clear of the eye
"""
import math
import os
import re
import sys
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import polylabel, unary_union  # noqa: E402

import award_plaque_common as A  # noqa: E402  (measuring helpers: min_stroke / min_gap / min_web)
import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import upright  # noqa: E402
from model import MATERIALS, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "k9-paw-relief-ornament"
PARENT = "k9-relief-shadow-box"
NAME = "RANGER"
MAX_NAME = 8

WAL3, BIR3, GOLD = "walnut_3", "birch_3", "acrylic_gold_3"
t3w, t3b, tg = (MATERIALS[m]["t"] for m in (WAL3, BIR3, GOLD))

# ------------------------------------------------------------------ overall (mm), part coords: medallion centre (0, 0)
R_DISC = 45.0                      # 90 mm medallion
RING = (40.5, 43.5)                # gold keyline ring (3 mm wide), 1.5 mm walnut lip outside it
R_CLIP = 39.5                      # relief clipped to this circle (1 mm inside the ring)
HOLE_R, BAIL_R = 2.5, 7.0          # 5 mm cord hole in a 14 mm round bail (4.5 mm of wood round it)
HOLE_Y = R_DISC + 4.0
TAB_W, TAB_Y0, TAB_Y1 = 98.0, -50.0, -33.0     # birch name tab (banner) across the bottom of the medallion
NOTCH = 6.0                        # swallowtail notch depth at each end
KEY = 2.0                          # walnut keyline round the birch tab (the walnut backer is the tab + 2 mm)
TAB_RING_GAP = 1.5                 # the gold ring stops this far short of the birch tab
RELIEF_FLOOR = TAB_Y1 + 1.5        # relief clipped above the tab so it never covers the name
SPACER_D = 9.0
N_LAYERS = 3

# Name face (coordinator, 2026-12-17): Fraunces Medium at the 9 pt optical size, a static instance of
# fonts/Fraunces-VF.ttf (opsz 9, wght 500, SOFT 0, WONK 0) made with the fontTools instancer. Engraved as drawn:
# no stroke thickening. Floor for raster-engraved serif text at >= 9 mm caps: stem >= 1.7 mm, hairline >= 0.5 mm,
# gap >= 0.7 mm (the 2 mm / 1.5 mm rule stays for cut-through text). 9.5 mm caps for every name: at 9.0 mm the
# E / F / P / R / S / Z hairlines measure 0.56-0.59 mm, and the widest 8-letter names fit at 9.5 anyway.
FONT = "fraunces_medium_opsz9"
FONT_FILE = os.path.join(HERE, "fonts", "Fraunces-Medium-Opsz9.ttf")
G.FONTS.setdefault(FONT, FONT_FILE)
CAP_NAME = 9.5
MIN_CAP = 9.5
MIN_STEM, MIN_HAIRLINE, MIN_GAP, MIN_WEB = 1.7, 0.5, 0.7, 2.0
CLOSE_R = 0.35                     # inside-corner rounding only (M / A / N crotches); no stroke thickening
GLYPH_GAP = 1.6
NAME_W = 82.0                      # name line max width on the tab

PRICE = 35
PONOKO_MIN = 50.0
# EXTRAS on a shared order (ships inside the parent's kit box): ESTIMATES
CORD = 0.22        # 30 cm of 2 mm round leather cord, pre-cut, from a 25 m spool (~$18)
GLUE = 0.08        # 4 glue dots (banner + layers)
BAG = 0.06         # clear cello sleeve 100 x 150 mm
CARD = 0.22        # printed kraft hang card 90 x 140 mm: the ornament ties on the front, assembly steps on the back
FOAM = 0.10        # 4 x 3 mm double-sided foam mounting pads, 9 mm square (3 + 1 spare), ~$0.025 each
EXTRAS = (round(CORD + GLUE + BAG + CARD + FOAM, 2),
          "2 mm leather cord 30 cm, 4 x 3 mm foam spacer pads, glue dots, kraft hang card with assembly steps, cello "
          "sleeve (ships in the parent's box)")
STANDALONE_PACK = 1.10   # ESTIMATE: own padded mailer + label when it ships alone (not in EXTRAS)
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
    P = [P[-1]] + P + [P[0], P[1]] if closed else [P[0]] + P + [P[-1]]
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


def ring(r0, r1, res=160):
    return Point(0, 0).buffer(r1, quad_segs=res // 4).difference(Point(0, 0).buffer(r0, quad_segs=res // 4))


# ------------------------------------------------------------------ shepherd head art (redrawn 2026-12-17)
# Hand-drawn generic German shepherd head + neck in profile, facing right, in part coords (mm, medallion centre at
# 0, 0). Drawn for this ornament (the earlier copy of the parent's height field read as a llama / bird at 90 mm):
# a tall wide-based ear with a rounded point, a domed skull, a clear stop, a long deep muzzle ending in a blunt
# rounded nose pad, a lip notch and a visible lower jaw, a throat, and a thick neck with soft fur-ruff scallops.
# Layers are nested contours of this head (topo-trophy method, each >= 1.5 mm inside the one below):
#   1 birch  : the full silhouette (light neck, chest ruff and lower jaw)
#   2 walnut : the head mass and muzzle (the shepherd's dark mask and saddle): skull, ear rim, muzzle down to the
#              mouth line, and a saddle band with scalloped fur down the back of the neck; the inner ear is left
#              open so the birch shows recessed one layer down
#   3 birch  : the tan brow and cheek round the eye, with the almond eye cut through (walnut shows as the eye)
HEAD = [
    (-27.0, -36.0), (-26.5, -24.0), (-25.0, -13.0), (-22.0, -4.0), (-18.0, 4.0), (-14.5, 9.5),    # back of neck
    (-13.0, 14.0), (-12.8, 20.0), (-11.8, 27.0), (-9.8, 33.0), (-7.5, 37.3), (-5.5, 38.3),        # ear, back edge
    (-4.2, 37.3), (-3.0, 33.0), (-1.0, 27.0), (1.6, 22.0), (3.4, 19.0),                           # ear, front edge
    (7.0, 18.0), (10.0, 16.5), (12.5, 14.3), (14.5, 13.8),                                        # forehead, stop
    (21.0, 13.3), (27.0, 12.8), (31.6, 12.3), (32.6, 12.4),                                       # deep muzzle top
    (33.6, 13.1), (35.2, 13.4), (36.6, 12.6), (37.3, 10.8), (37.4, 8.4), (36.9, 6.4), (35.9, 5.3),  # proud nose pad
    (36.1, 3.2), (35.7, 0.8), (34.6, -0.4), (33.2, -0.9), (32.4, -1.6),                           # square upper lip
    (32.9, -3.0), (32.6, -5.4), (31.0, -7.2),                                                     # square chin
    (25.0, -8.6), (18.0, -9.8), (12.0, -11.0), (7.5, -12.4), (4.5, -14.4),                        # thick lower jaw
    (2.8, -18.0), (2.4, -24.0), (3.2, -36.0),                                                     # throat, chest
]
NECK_BACK = (1, 5)          # HEAD index range given fur tufts on the back of the neck
NECK_TUFTS = [(0.12, 0.40, 1.3, 0.5), (0.40, 0.70, 1.9, 0.7), (0.70, 0.90, 1.1, 0.4)]   # (t0, t1, amp, lean): a gentle, uneven wave
CHEST = (45, 47)            # HEAD index range scalloped as the chest ruff
INNER_EAR = [(-8.2, 20.2), (-6.6, 30.4), (-4.0, 21.4)]
MASK_REGION = [             # the walnut mask + saddle region; its lower edge is the mouth line, back under the eye
    (-40.0, -40.0), (-40.0, 45.0), (45.0, 45.0), (45.0, -1.6), (32.4, -1.6), (26.0, -2.6), (19.0, -3.6),
    (13.0, -4.6), (8.5, -5.2), (5.5, -8.6), (1.5, -9.6), (-1.5, -5.0), (-5.5, 1.0), (-7.5, 6.5)]
NOSE_ZONE = [(31.0, 4.5), (45.0, 4.5), (45.0, 20.0), (31.0, 20.0)]   # layer 2 reaches 1.3 mm from the edge here
NOSE_C, NOSE_R = (34.4, 9.6), (1.7, 2.3)                             # engraved-dark rounded nose pad (art units)
SADDLE_EDGE = [(-7.5, 6.5), (-10.5, 0.0), (-13.0, -8.0), (-15.0, -16.0), (-16.5, -24.0), (-17.5, -40.0)]
BROW = ((5.4, 13.2), 3.0, 1.5, -8.0)   # tan brow spot above the eye: centre, rx, ry, tilt (art units)
CHEEK = [                   # tan cheek patch at the jaw corner, tapering forward along the mouth line under the muzzle
    (-1.5, 3.0), (1.5, 3.8), (5.0, 3.2), (9.0, 1.8), (13.0, 0.4), (17.0, -0.4), (22.0, -1.1), (26.0, -1.5),
    (26.0, -4.0), (17.0, -5.5), (10.0, -7.0), (5.0, -9.0), (1.0, -8.5), (-2.0, -5.0), (-2.5, 0.0)]
EYE_C, EYE_RX, EYE_RY, EYE_TILT = (7.2, 8.6), 3.0, 1.9, -14.0     # 6.0 x 3.8 mm almond hole in the mask
EYE_RIM = 0.8                      # birch rim left round the engraved-dark eye (on layer 1, seen through the hole)
STEP = 1.5
STEP12 = 2.3                       # wider birch outline between layer 1 and the walnut mask (reads on walnut)
ART_K, ART_OFF = 1.10, (-3.0, -4.0)   # the drawing above is scaled 10 % up and moved down-left in the circle


def _T(g):
    return affinity.translate(affinity.scale(g, ART_K, ART_K, origin=(0, 0)), *ART_OFF)


def _scallops(pts, a, b, n, amp, outward=1):
    """Replace pts[a..b] by n soft fur scallops (arcs bulging outward by amp, meeting in small V notches)."""
    line = LineString(pts[a:b + 1])
    L = line.length
    out = []
    for i in range(n):
        for j in range(1, 9):
            t = (i + j / 9.0) / n
            p = line.interpolate(t * L)
            q, r = line.interpolate(min(t * L + 0.3, L)), line.interpolate(max(t * L - 0.3, 0))
            tx, ty = q.x - r.x, q.y - r.y
            ln = math.hypot(tx, ty) or 1.0
            nx, ny = -ty / ln * outward, tx / ln * outward
            k = amp * math.sin(math.pi * j / 9.0) ** 0.7
            out.append((p.x + nx * k, p.y + ny * k))
        if i < n - 1:
            p = line.interpolate((i + 1) / n * L)
            out.append((p.x, p.y))
    return pts[:a + 1] + out + pts[b:]


def _tufts(pts, a, b, tufts, outward=1):
    """Replace pts[a..b] by a few soft, irregular fur tufts. Each tuft is (t0, t1, amp, lean) along the run
    (t = 0 at pts[a], the top of the neck); its tip sits near the t1 (lower) end and is pulled on down the run by
    lean, so the tufts point down and back."""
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
        for j in range(0, 4):                          # plain run between tufts
            t = t_prev + (t0 - t_prev) * j / 4.0
            p, _, _ = frame(t)
            out.append((p.x, p.y))
        g = math.log(0.5) / math.log(0.62)             # smooth bump, crest a little toward the lower end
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


def relief_clip():
    return Point(0, 0).buffer(R_CLIP, quad_segs=64).intersection(box(-60, RELIEF_FLOOR, 60, 60))


@lru_cache(maxsize=1)
def silhouette():
    pts = list(HEAD)
    pts = _scallops(pts, CHEST[0], CHEST[1], 3, 1.2, outward=1)            # chest ruff (bulges right / forward)
    pts = _tufts(pts, NECK_BACK[0], NECK_BACK[1], NECK_TUFTS, outward=1)  # neck fur: a few irregular tufts
    poly = _T(Polygon(_catmull(pts, 6)).buffer(0))
    poly = poly.buffer(0.6, quad_segs=8).buffer(-0.6, quad_segs=8)          # soften the scallop notches
    return _largest(poly.intersection(relief_clip()))


def _clean(g, prev, step_in=STEP, open_r=1.05, min_area=8.0, min_hole=2.0):
    """Laser-clean one layer: inside the layer below by >= step_in, opened at open_r (webs >= 2 * open_r), no
    islands under min_area mm2, holes kept only if >= min_hole across."""
    if prev is not None:
        g = g.intersection(prev.buffer(-step_in, quad_segs=8))
    g = g.buffer(-open_r, quad_segs=8).buffer(open_r, quad_segs=8)
    if prev is not None:
        g = g.intersection(prev.buffer(-step_in, quad_segs=8))
    out = []
    for p in G.polys(g):
        if p.area < min_area:
            continue
        holes = [r for r in p.interiors if Polygon(r).buffer(-min_hole / 2).area > 0]
        out.append(Polygon(p.exterior, holes))
    return unary_union(out).simplify(0.04, preserve_topology=True)


def _smooth(pts, n=6):
    return Polygon(_catmull(pts, n)).buffer(0)


def _eye():
    ec = _T(Point(*EYE_C)).coords[0]
    return affinity.rotate(G.ellipse(ec[0], ec[1], EYE_RX, EYE_RY, 40), EYE_TILT, origin=ec), ec


@lru_cache(maxsize=1)
def relief_layers():
    l1 = _clean(silhouette(), None)
    l1 = _largest(l1)
    # layer 2: mask + saddle (scalloped front edge down the neck), minus the inner ear, reaching closer to the
    # edge at the nose so the nose pad fits; the eye is a hole in the mask
    saddle = Polygon([(-40.0, 45.0)] + _scallops(SADDLE_EDGE, 0, len(SADDLE_EDGE) - 1, 4, 1.7, outward=1)
                     + [(-40.0, -40.0)]).buffer(0)
    region = _T(unary_union([Polygon(MASK_REGION).buffer(0), saddle]))
    l2 = unary_union([l1.buffer(-STEP12, quad_segs=8),
                      l1.buffer(-1.3, quad_segs=8).intersection(_T(Polygon(NOSE_ZONE)))]).intersection(region)
    l2 = l2.difference(_T(_smooth(INNER_EAR, 8)))
    l2 = _clean(l2, l1, step_in=1.3)
    l2 = _largest(l2) if len(G.polys(l2)) > 1 and min(p.area for p in G.polys(l2)) < 30 else l2
    eye, _ = _eye()
    if not eye.buffer(MIN_WEB).within(l2):
        raise ValueError("the eye has under 2 mm of walnut round it on layer 2")
    l2 = l2.difference(eye)
    # layer 3: tan brow spot + cheek band, kept 1.5 mm clear of the eye
    bc, brx, bry, bt = BROW
    brow = affinity.rotate(G.ellipse(bc[0], bc[1], brx, bry, 40), bt, origin=bc)
    tan = _T(unary_union([brow, _smooth(CHEEK, 6)]))
    l3 = _clean(tan.difference(eye.buffer(STEP + 0.1, quad_segs=8)), l2)
    return [l1, l2, l3]


@lru_cache(maxsize=1)
def relief_engraves():
    """Dark engraving on the relief: the eye (on layer 1, seen through the hole in the mask, with a birch rim) and
    the rounded nose pad (on layer 2)."""
    l1, l2, _ = relief_layers()
    eye, ec = _eye()
    pupil = affinity.rotate(G.ellipse(ec[0], ec[1], EYE_RX - EYE_RIM, EYE_RY - EYE_RIM, 40), EYE_TILT, origin=ec)
    nc = _T(Point(*NOSE_C)).coords[0]
    nose = G.ellipse(nc[0], nc[1], NOSE_R[0] * ART_K, NOSE_R[1] * ART_K, 40).intersection(l2.buffer(-0.4))
    return {1: pupil, 2: _largest(nose)}


def layer_mat(k):
    return BIR3 if k % 2 else WAL3       # 1 birch, 2 walnut (dark mask), 3 birch (highlights), like the parent


# ------------------------------------------------------------------ back, tab
def tab_outline(w, y0, y1, notch=NOTCH):
    """Swallowtail banner (the parent's banner language): a gentle downward sag, notched ends."""
    h = y1 - y0
    n = 40
    sag = 2.0
    top = [(-w / 2 + w * i / n, y1 - sag * math.sin(math.pi * i / n)) for i in range(n + 1)]
    bot = [(w / 2 - w * i / n, y0 - sag * math.sin(math.pi * i / n)) for i in range(n + 1)]
    pts = top + [(w / 2 - notch, y0 + h * 0.5)] + bot + [(-w / 2 + notch, y0 + h * 0.5)]
    return Polygon(pts).buffer(0.8, join_style=1).buffer(-1.6, join_style=1).buffer(0.8, join_style=1)


def name_tab_shape():
    """Birch face of the banner (part coords)."""
    return tab_outline(TAB_W, TAB_Y0, TAB_Y1)


def back_shape():
    disc = Point(0, 0).buffer(R_DISC, quad_segs=64)
    bail = unary_union([Point(0, HOLE_Y).buffer(BAIL_R, quad_segs=24), box(-BAIL_R * 0.8, R_DISC - 6, BAIL_R * 0.8,
                                                                          HOLE_Y)])
    backer = name_tab_shape().buffer(KEY, join_style=1)
    g = unary_union([disc, bail, backer]).buffer(2.0, quad_segs=8).buffer(-2.0, quad_segs=8)
    return g.difference(Point(0, HOLE_Y).buffer(HOLE_R, quad_segs=16))


def ring_shape():
    """Gold keyline ring, broken where the banner crosses it (same plane, 1.5 mm walnut gap to the banner)."""
    keep_out = name_tab_shape().buffer(TAB_RING_GAP, join_style=1)
    for half in np.arange(20.0, 90.0, 0.25):           # radial (square) ends: full 3 mm web at the tips
        a0, a1 = math.radians(-90 - half), math.radians(-90 + half)
        wedge = Polygon([(0, 0)] + [(60 * math.cos(a), 60 * math.sin(a)) for a in np.linspace(a0, a1, 24)])
        g = ring(*RING).difference(wedge)
        if not g.intersects(keep_out):
            return g
    raise ValueError("gold ring cannot clear the banner")


# ------------------------------------------------------------------ lettering (serif, per glyph)
@lru_cache(maxsize=None)
def glyph(ch, cap):
    """One capital at the given cap height, as drawn (no thickening)."""
    sc = cap / G._cap_height(FONT)
    g, adv = G._glyph_geom(FONT, ch)
    if g.is_empty:
        return g, adv * sc
    return affinity.scale(g, sc, sc, origin=(0, 0)), adv * sc


@lru_cache(maxsize=None)
def stem_mm(cap):
    """Vertical stem width of the face at this cap height (cross-section of the I at half height)."""
    g, _ = glyph("I", round(cap, 3))
    x0, _, x1, _ = g.bounds
    return g.intersection(LineString([(x0 - 1, cap / 2), (x1 + 1, cap / 2)])).length


def run(s, cap):
    out, right, pend = [], None, 0.0
    for ch in s:
        if ch == " ":
            pend += 0.32 * cap
            continue
        g, _ = glyph(ch, round(cap, 3))
        if g.is_empty:
            continue
        gx0, _, gx1, _ = g.bounds
        pos = -gx0 if right is None else right + GLYPH_GAP + pend - gx0
        out.append(affinity.translate(g, pos, 0.0))
        right = pos + gx1
        pend = 0.0
    return unary_union(out), (right or 0.0)


def norm(s):
    return " ".join((s or "").upper().split())


def check_name(s):
    n = norm(s)
    if not n:
        raise ValueError("name is required")
    if len(n) > MAX_NAME:
        raise ValueError(f"name '{n}' is over {MAX_NAME} characters -> NEEDS_REVIEW")
    hit = DENY.search(n)
    if hit:
        raise ValueError(f"name contains '{hit.group(0)}': agency, department, rank, badge / emblem words and brands "
                         "are not engraved -> NEEDS_REVIEW")
    return n


def name_engrave(name=NAME):
    """Engraving on the birch tab, in name_tab_shape() coords. Returns (geom, cap)."""
    n = check_name(name)
    face = name_tab_shape()
    x0, y0, x1, y1 = face.bounds
    cap = CAP_NAME
    while cap >= MIN_CAP - 1e-6:
        g, w = run(n, cap)
        if w <= NAME_W + 1e-6:
            break
        cap = round(cap - 0.25, 2)
    else:
        raise ValueError(f"name '{n}' too long for {NAME_W:.0f} mm at >= {MIN_CAP} mm serif caps -> NEEDS_REVIEW")
    yb = (TAB_Y0 + TAB_Y1) / 2 - 1.6 - cap / 2      # centred on the banner (which sags 2 mm in the middle)
    g = affinity.translate(g, -w / 2, yb)
    g = g.buffer(CLOSE_R, quad_segs=8).buffer(-CLOSE_R, quad_segs=8)   # round the inside corners (crotches) only
    if not face.buffer(-1.8).contains(g):
        raise ValueError("name runs within 1.8 mm of the tab edge -> NEEDS_REVIEW")
    _STEM[g.wkb] = stem_mm(cap)
    st, hl, mg = min_stem(g), min_hairline(g), min_gap(g)
    if st < MIN_STEM - 1e-3:
        raise ValueError(f"name stem {st:.2f} mm < {MIN_STEM} mm -> NEEDS_REVIEW")
    if hl < MIN_HAIRLINE - 1e-3:
        raise ValueError(f"name hairline {hl:.2f} mm < {MIN_HAIRLINE} mm -> NEEDS_REVIEW")
    if mg < MIN_GAP - 1e-3:
        raise ValueError(f"name gap {mg:.2f} mm < {MIN_GAP} mm -> NEEDS_REVIEW")
    return g, cap


_STEM = {}                          # stem width of each name engraving built here, keyed by its WKB


def min_stem(g):
    """Stem width of an engraved name (the face's I stem at the cap it was set at)."""
    if g is None or g.is_empty:
        return 99.0
    return _STEM.get(g.wkb, stem_mm(MIN_CAP))


def min_hairline(g, lo=0.1, hi=3.0):
    """Thinnest engraved stroke (mm) counting hairlines: the widest morphological opening that wipes out nothing
    except slivers under 0.3 mm (tapered tips, junction corners)."""
    if g is None or g.is_empty:
        return 99.0
    for _ in range(16):
        w = (lo + hi) / 2
        o = g.buffer(-w / 2, quad_segs=8).buffer(w / 2, quad_segs=8)
        if g.difference(o).buffer(-0.15).area < 0.05:
            lo = w
        else:
            hi = w
    return lo


def min_stroke(g):
    return A.min_stroke(g)


def min_gap(g):
    return A.min_gap(g)


# ------------------------------------------------------------------ build
Z_C = 70.0                          # medallion centre height (world)
Y_BACK = 0.0                        # back rear face
Y_P1 = Y_BACK - t3w                 # rear face of the ring / name tab / spacers
Y_L = [Y_P1 - t3b]                  # rear faces of relief layers 1..3
for _k in (1, 2):
    Y_L.append(Y_L[-1] - MATERIALS[layer_mat(_k)]["t"])


def spacer_points(layer, avoid, n=3):
    """n spacer-disc centres hidden >= 2.5 mm inside `layer` (and clear of `avoid`), spread apart."""
    zone = layer.buffer(-(SPACER_D / 2 + 2.5))
    if avoid is not None and not avoid.is_empty:
        zone = zone.difference(avoid.buffer(SPACER_D / 2 + 1.0))
    if zone.is_empty:
        raise ValueError("no room for spacers")
    c = polylabel(_largest(zone), tolerance=0.3)
    cand = [Point(x, y) for x in np.arange(zone.bounds[0], zone.bounds[2], 1.5)
            for y in np.arange(zone.bounds[1], zone.bounds[3], 1.5)]
    cand = [p for p in cand if zone.contains(p)]
    pts = [c]
    while len(pts) < n and cand:
        pts.append(max(cand, key=lambda q: min(q.distance(r) for r in pts)))
    return [(p.x, p.y) for p in pts]


def build(name=NAME):
    parts = []
    P = lambda y: [upright(0.0, y, Z_C)]  # noqa: E731  (part coords: medallion centre at local 0, 0)
    eng, cap = name_engrave(name)
    parts.append(Part("back", WAL3, back_shape(), poses=P(Y_BACK),
                      note="Walnut 3.2 back: 90 mm disc, round bail with the 5 mm cord hole, and the banner backer "
                           "(shows a 2 mm walnut keyline round the birch banner)."))
    parts.append(Part("gold_ring", GOLD, ring_shape(), poses=P(Y_P1),
                      note="Gold mirror acrylic keyline ring (3 mm wide), broken where the banner crosses it. "
                           "Glue to the back 1.5 mm in from the edge."))
    parts.append(Part("name_tab", BIR3, name_tab_shape(), engrave=eng, poses=P(Y_P1),
                      note=f"Birch swallowtail banner, the dog's name engraved ({cap:.1f} mm serif caps). Glue on the "
                           "walnut backer with an even 2 mm keyline all round."))
    layers = relief_layers()
    holes = unary_union([Polygon(r) for p in G.polys(layers[0]) for r in p.interiors])   # inner ear
    sp = spacer_points(layers[0], holes)
    for k, g in enumerate(layers, start=1):
        what = {1: "the whole head and neck silhouette; the eye is engraved dark on it (seen through the mask)",
                2: "the dark mask: skull, ear rim, muzzle to the mouth line and the neck saddle (inner ear open, eye "
                   "cut through); the nose pad is engraved dark", 3: "the tan brow spot and the cheek band along "
                   "the jaw and under the muzzle"}[k]
        parts.append(Part(f"relief_{k}", layer_mat(k), g, engrave=relief_engraves().get(k), poses=P(Y_L[k - 1]),
                          note=f"Relief layer {k} of {N_LAYERS} ({'birch' if k % 2 else 'walnut'}): {what}."))
    # leather cord loop through the bail (supplied), shown hanging from a brass peg
    hx, hz = 0.0, Z_C + HOLE_Y
    cord_r, loop_r = 1.0, 28.0
    y_mid = Y_BACK - t3w / 2
    comps = [
        Component("leather_cord_loop", "torus", (loop_r, cord_r), "leather",
                  [Pose((hx, y_mid, hz + HOLE_R - cord_r + loop_r), (0, 90, 0))]),
        Component("leather_cord_knot", "cyl", (2.2, 4.0), "leather", [Pose((hx, y_mid, hz + HOLE_R + 2 * loop_r - 5.0))]),
        # hidden 3 mm foam mounting pads: the spacers that float relief layer 1 (the shadow gap)
        Component("foam_pad_3mm", "box", (SPACER_D, t3b, SPACER_D), "rubber",
                  [Pose((x - SPACER_D / 2, Y_P1 - t3b, Z_C + z - SPACER_D / 2)) for (x, z) in sp]),
    ]
    info = dict(cap=cap, layers=layers, spacers=len(sp))
    return parts, comps, info


# ------------------------------------------------------------------ cost (costing.py method; Ponoko, Pololu-route rates)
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


def fee(price=PRICE):
    return price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]


def unit_cost(parts, n=10, price=PRICE, standalone=False):
    """Incremental: fabrication on the parent's Ponoko order (no floor of its own) + EXTRAS + card fee.
    Standalone: its own Ponoko order ($50 floor over n units) + its own mailer."""
    v = fab(parts)
    f = max(v * n, PONOKO_MIN) / n if standalone else v
    return f + EXTRAS[0] + (STANDALONE_PACK if standalone else 0.0) + fee(price)


def margin(parts, **kw):
    price = kw.get("price", PRICE)
    return (price - unit_cost(parts, **kw)) / price * 100


# ------------------------------------------------------------------ product
@product
def k9_paw_relief_ornament():
    parts, comps, info = build()
    v = fab(parts)
    u_inc, u_sa = unit_cost(parts), unit_cost(parts, standalone=True)
    m_inc, m_sa = margin(parts), margin(parts, standalone=True)
    n_parts, n_pcs = len(parts), sum(p.qty for p in parts)
    fulfil = (
        "\n\n## Vendor split\n\nPonoko only, one order: walnut 3.2 mm, Baltic birch 3 mm and gold mirror acrylic 3 mm. "
        f"It is an ADD-ON to the {PARENT} kit and is cut on the same Ponoko order (same three stocks), so it adds no "
        "order minimum or material minimum of its own. Rates are costing.py's Pololu-route rates as a proxy for "
        "Ponoko (not verified against a Ponoko quote).\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut all parts; engrave the name on the birch banner (per order) | Ponoko (with the parent's order) | "
        "Off the laser finished, no stain or paint; the gold ring keeps its film |\n"
        "| Leather cord, glue dots, ornament box, card | Hardware supplier, drop-shipped to the packer | "
        "Catalogue items |\n"
        "| Per-order name | Automated: `personalize.py --csv` | Deny-list sends agency / badge / brand words to "
        "NEEDS_REVIEW |\n"
        "| Assemble (about 15 min + glue time) | Customer | Steps in the assembly list |\n"
        "| Remaining Andrew touch | One first-article test cut (relief stack, eye / ear holes, name counters) | "
        "Batch with the parent's test cut |\n")
    return Product(
        SLUG, "K9 Relief Ornament", PRICE, "pet",
        "K9 add-on ornament, about 101 x 108 x 15 mm (90 mm medallion): a walnut disc with a thin gold mirror "
        "keyline ring, a three-layer stacked birch / walnut / birch relief of a German shepherd head floating 3 mm "
        "off the back on hidden spacers, and the dog's name (\"RANGER\") engraved in serif capitals on a birch "
        "swallowtail banner with a walnut keyline. Hangs on a supplied leather cord. Pairs with the K9 Relief "
        "Shadow Box (same dog, same materials).",
        parts, components=comps, priority=1, camera="wall", stand="wall",
        hardware=[
            "Leather cord, 2 mm round, natural dark brown, 30 cm pre-cut (hanging loop)",
            "4 double-sided foam mounting pads, 3 mm thick, 9 mm square (3 used + 1 spare): the shadow-gap spacers",
            "4 glue dots (gold ring) + wood glue sachet (layers), shared with the parent kit if shipped together",
            "Small kraft ornament box + assembly card"],
        assembly=[
            "Lay out the parts: back (walnut), gold ring, birch banner, the three relief layers (1 = the whole "
            "birch head, 2 = the walnut mask, 3 = the small birch cheek with the eye) and the 3 mm foam pads.",
            "Peel the film off the gold ring and glue it to the back, 1.5 mm in from the edge all round, its open "
            "ends down toward the banner.",
            "Glue the birch banner on the walnut backer below the ring, centred, with an even 2 mm walnut edge.",
            "Stick 3 foam pads on the back of layer 1 at the dots on the assembly card (behind the cheek and neck, "
            "clear of the ear cut-out), peel them and press layer 1 onto the back inside the ring, its neck just "
            "above the banner. It now floats 3 mm off the walnut.",
            "Glue layer 2 on layer 1 (the outlines line up along the back of the neck and the nose), then layer 3 "
            "on layer 2. Press under a book for 30 min.",
            "Thread the leather cord through the hole in the bail, knot the ends, and hang."],
        sample_text=f"{NAME}",
        personalization=f"The dog's name, up to {MAX_NAME} characters, engraved on the birch banner in Fraunces Medium "
                        "serif capitals, 9.5 mm. Agency, department, rank, badge / emblem words "
                        "and brands go to NEEDS_REVIEW.",
        process_notes=(
            f"ADD-ON tier (pairs with {PARENT}). Price ${PRICE} set at Step 0 from the build cost to a >= 50 % margin "
            f"at batch 10: fabrication ${v:.2f}; incremental unit cost on the parent's order ${u_inc:.2f} "
            f"({m_inc:.1f} %); standalone ${u_sa:.2f} ({m_sa:.1f} %). {n_parts} distinct parts, {n_pcs} pieces. "
            "The relief is a hand-drawn shepherd profile layered as 3 nested contours, laser-cleaned to "
            ">= 2.1 mm webs with a >= 1.5 mm step between layers. No badge, star, shield or agency art." + fulfil))


if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    layers = relief_layers()
    fig, ax = plt.subplots(figsize=(8, 10))
    for g, c in ((back_shape(), "#4a2c18"), (ring_shape(), "#e8b830"), (name_tab_shape(), "#e6cc9a")):
        for p in G.polys(g):
            ax.fill(*p.exterior.xy, color=c, ec="k", lw=0.3)
            for r in p.interiors:
                ax.fill(*r.xy, color="w", ec="k", lw=0.3)
    for k, g in enumerate(layers, start=1):
        for p in G.polys(g):
            ax.fill(*p.exterior.xy, color=("#e6cc9a" if k % 2 else "#5a3620"), ec="k", lw=0.4)
            for r in p.interiors:
                ax.fill(*r.xy, color="#222", ec="k", lw=0.3)
    eng, cap = name_engrave()
    for p in G.polys(eng):
        ax.fill(*p.exterior.xy, color="#111")
        for r in p.interiors:
            ax.fill(*r.xy, color="#e6cc9a")
    ax.set_aspect("equal")
    plt.savefig(sys.argv[1] if len(sys.argv) > 1 else "k9_orn_dbg.png", dpi=110)
    print("areas", [round(g.area) for g in layers], "perims", [round(g.length) for g in layers], "cap", cap,
          "stem", round(min_stem(eng), 2), "hairline", round(min_hairline(eng), 2), "gap", round(A.min_gap(eng), 2))
    print("webs", [round(A.min_web(g), 2) for g in layers], "tab web", round(A.min_web(name_tab_shape()), 2),
          "back web", round(A.min_web(back_shape()), 2))
