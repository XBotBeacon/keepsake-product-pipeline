"""Round 15 kit (#196): a custom family coat of arms, layered birch shield + red acrylic banner, wall-hung.

Concept: 09_Ideabook/concepts/round15/PROMPT.md concept 196 (built from the written concept; no picture):
"a custom family coat of arms on a layered birch shield. The colour quadrants are UV printed with symbols
chosen by the family (a cactus, a guitar, a soccer ball, a sun), with a red acrylic banner
'FAMILIA HERRERA — EST. 1994'. On a living-room wall."

Stack (front to back; all parts drawn in ONE shield frame: x centred, y up from the shield's bottom, mm):
  banner     red acrylic 3 mm (Ponoko), an arched scroll across the shield's foot, text ENGRAVED (frosted).
  tails      2 red acrylic 3 mm swallow-tail ends, one layer behind the banner = the folded ribbon ends.
  tiles      4 raised quadrant tiles, birch 3 mm, UV colour printed: heraldic tincture (azure / or, with a
             faint diaper lattice), pinstripe, and the family's chosen charge (symbol) drawn as a flat
             illustration with a thin cream fimbriation outline and a drop shadow.
  shield     birch 3 mm Iberian (round-based) shield 236 x 276 mm, UV printed in the centre only (charcoal
             field, gold border line, gold cross between the tiles; a FIXED layout, the same in every kit) with
             an 11 mm natural birch border; 2 hidden keyhole pockets under the top tiles.
  back       gold mirror acrylic helm crest (Ponoko) rising above the shield; 2 birch 3 mm keyhole plates
             (all against the wall; 2 bought bumpers at the bottom).

Personalisation (parameters, all per order): FAMILY ("HERRERA"), YEAR ("1994", optional), PREFIX ("FAMILIA"),
SYMBOLS (4 keys from SYMBOLS library, order TL, TR, BL, BR), TINCTURES (4 field colours), CREST (helm | none).
CSV batch:  python kit_family_crest.py --csv orders.csv [--name batch-name]
  columns: family, year (blank = no "EST."), prefix (blank = FAMILIA, "-" = none), symbols ("cactus;guitar;soccer_ball;sun"),
           tinctures (optional "azure;or;or;azure"), crest (optional helm|none), order_id.

Blender (3D + GLB + preview):
  blender -b --factory-startup --python blender_build.py -- --no-render family-crest
  blender -b --factory-startup --python fixkit_post.py -- --samples 64 family-crest
  blender -b --factory-startup --python family_crest_blender.py -- --samples 64      (wall preview)
"""
import math
import os
import sys

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import fixkit_post
import geom as G
import model
import r12_corp as R
import r13_home as HM
import r14_home2 as H
from builders import T
from model import Part, Pose, Product
from products import product

SLUG = "family-crest"

# ------------------------------------------------------------------ materials
UV3, RED, GOLD = "birch_3_uv", "acrylic_red_3", "acrylic_gold_3"
RIM_MAT = "birch_3_uvpart"
model.MATERIALS.setdefault(UV3, dict(
    t=3.0, label="Baltic birch ply 3 mm, UV colour printed (Pololu)", render="birch", laser=True))
model.MATERIALS.setdefault(RIM_MAT, dict(
    t=3.0, label="Baltic birch ply 3 mm, UV colour printed in the centre only (natural border) (Pololu)",
    render="birch", laser=True))
R.RATE_ALIAS.setdefault(RIM_MAT, "birch_3")
model.MATERIALS.setdefault(RED, dict(
    t=3.0, label="Cast acrylic, red 3 mm (Ponoko stock colour)", render="burgundy_photo", laser=True))
R.RATE_ALIAS.setdefault(UV3, "birch_3")
R.RATE_ALIAS.setdefault(RED, "acrylic_white_3")      # Ponoko: no rate table yet -> 3 mm cast acrylic rate
TINTS = {RED: ((0.62, 0.010, 0.016), 0.10, 0.7)}

# ------------------------------------------------------------------ personalisation defaults
PREFIX, FAMILY, YEAR = "FAMILIA", "HERRERA", "1994"
SYMBOL_KEYS = ("cactus", "guitar", "soccer_ball", "sun")        # TL, TR, BL, BR
TINCT_KEYS = ("azure", "or", "or", "azure")                    # quarterly, diagonal
CREST = "helm"

# ------------------------------------------------------------------ geometry (mm)
W, HT = 236.0, 276.0          # shield width, height
SIDE_Y = 120.0                # straight sides run from the top down to here, then the round base
RIM_BAND = 11.0               # visible natural-birch border (unprinted)
TILE_IN = 6.5                 # printed charcoal margin around the tiles
GAP = 9.0                     # cross gap between tiles
BAN_Y0, BAN_RISE, BAN_HALF, BAN_H = 40.0, 11.0, 146.0, 40.0   # banner centre at x=0, end rise, half length, height
Y_CROSS = round(((HT - RIM_BAND - TILE_IN) + (BAN_Y0 + BAN_H / 2)) / 2 + 2.0, 1)   # horizontal cross line
KEY_X, KEY_Y = 52.0, HT - 82.0  # the two hidden keyholes (behind the top tiles)
t3, t6 = T("birch_3"), T(RIM_MAT)
Z_BACK, Z_RIM = 0.0, -t3                       # back faces (world y); wall at y = 0
Z_TILE = Z_RIM - t6
Z_BAN = Z_TILE - t3

# palette (sRGB)
C = dict(
    charcoal=(34, 31, 35), gold=(214, 170, 72), gold_lt=(240, 204, 110), cream=(250, 242, 220),
    ink=(30, 26, 30), white=(250, 250, 248),
)
TINCTURES = {   # name: (field, diaper lattice, pinstripe)
    "azure": ((30, 62, 126), (40, 76, 146), (222, 180, 84)),
    "or": ((214, 160, 50), (200, 146, 40), (124, 74, 22)),
    "gules": ((150, 24, 34), (166, 36, 46), (226, 184, 90)),
    "vert": ((30, 98, 60), (40, 112, 72), (226, 184, 90)),
    "purpure": ((88, 46, 116), (100, 58, 130), (226, 184, 90)),
    "sable": ((30, 30, 34), (46, 46, 52), (222, 180, 84)),
    "argent": ((236, 232, 222), (222, 216, 204), (150, 116, 50)),
}


# ------------------------------------------------------------------ small helpers
def stroke(pts, w, smooth=False, cap="round"):
    if smooth:
        pts = HM.open_spline(pts, 10)
    return LineString(pts).buffer(w / 2, cap_style=cap, join_style="round", quad_segs=8)


def spline_poly(pts, n=12):
    return Polygon(HM.catmull_rom(pts, n)).buffer(0)


def mirror_profile(half, n=12):
    """half: points on the right side (x >= 0) from bottom-centre to top-centre -> closed smooth outline."""
    left = [(-x, y) for x, y in reversed(half[1:-1])]
    return spline_poly(half + left, n)


def norm(layers, cx, cy, w, h):
    """Scale a symbol (list of (geom, rgb)) uniformly to fit w x h, centred at (cx, cy)."""
    u = unary_union([g for g, _ in layers])
    x0, y0, x1, y1 = u.bounds
    k = min(w / (x1 - x0), h / (y1 - y0))
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    out = []
    for g, rgb in layers:
        g = affinity.translate(g, -mx, -my)
        g = affinity.scale(g, k, k, origin=(0, 0))
        out.append((affinity.translate(g, cx, cy), rgb))
    return out


def shade_edge(body, dx=-3.0, dy=3.0):
    """Lower-right shading crescent (flat-illustration style)."""
    return body.difference(affinity.translate(body, dx, dy))


# ------------------------------------------------------------------ symbol library (own geometry, ~100-unit frame)
def sym_cactus():
    g, gd, gl = (54, 132, 74), (32, 92, 52), (124, 186, 108)
    sand, sand_d = (226, 190, 128), (196, 150, 88)
    trunk = stroke([(0, -40), (0, 34)], 22).union(box(-11, -44, 11, -30))
    la = stroke([(-6, -8), (-18, -8), (-26, -3), (-28, 6), (-28, 20)], 14, smooth=True)
    ra = stroke([(6, 4), (17, 4), (24, 9), (26, 18), (26, 30)], 13, smooth=True)
    body = unary_union([trunk, la, ra]).buffer(1.2).buffer(-1.2)
    inner = body.buffer(-3.2)
    ribs = unary_union([stroke([(x, -38), (x, 36)], 2.2) for x in (-4.6, 4.6)] +
                       [stroke([(-14, -8), (-21, -6), (-27, 0), (-28, 8), (-28, 22)], 2.0, smooth=True),
                        stroke([(14, 4), (20, 6), (25, 12), (26, 18), (26, 32)], 2.0, smooth=True)]).intersection(inner)
    hl = unary_union([stroke([(-8.0, -30), (-8.0, 34)], 2.6), stroke([(-31.5, 2), (-31.5, 20)], 2.2),
                      stroke([(22.6, 14), (22.6, 30)], 2.0)]).intersection(inner)
    spines = []
    for y in range(-30, 40, 9):
        for sx in (-1, 1):
            spines.append(stroke([(sx * 11.2, y), (sx * 13.6, y + 1.4)], 1.0))
    spines = unary_union(spines).difference(body.buffer(-0.5))
    flower = unary_union([G.ellipse(0 + 5.2 * math.cos(math.radians(a)), 45 + 5.2 * math.sin(math.radians(a)),
                                    4.4, 2.8, 24, angle=a) for a in (30, 90, 150, 210, 330)])
    bud = unary_union([G.ellipse(26 + 3.6 * math.cos(math.radians(a)), 38.5 + 3.6 * math.sin(math.radians(a)),
                                 3.2, 2.0, 20, angle=a) for a in (50, 130, 270)])
    mound = G.ellipse(0, -46, 38, 10, 64).intersection(box(-60, -46, 60, 0))
    pebble = unary_union([G.ellipse(-22, -42.5, 4, 2.2, 20), G.ellipse(19, -41.5, 3, 1.8, 20)])
    return [(body, g), (shade_edge(body, -4, 2), gd), (ribs, gd), (hl, gl), (spines, (238, 230, 190)),
            (flower, (232, 84, 118)), (G.circle(0, 45, 2.6, 20), (250, 206, 70)),
            (bud, (232, 84, 118)), (mound, sand), (shade_edge(mound, -4, 4), sand_d), (pebble, sand_d)]


def sym_guitar():
    half = [(0, -45), (10, -44.4), (17.5, -40), (21, -31), (20.5, -21), (16.5, -12.5), (12.6, -6.5), (12.6, -0.5),
            (14.6, 6.5), (14.4, 14), (10.4, 19.6), (4, 21.6), (0, 21.8)]
    body = mirror_profile(half, 12)
    top = body.buffer(-2.4)
    burst = body.buffer(-7.5)
    neck = box(-3.6, 18, 3.6, 58)
    board = box(-2.8, 10.5, 2.8, 58)
    head = Polygon([(-4.4, 57), (4.4, 57), (5.6, 73), (0, 75.5), (-5.6, 73)])
    slots = unary_union([G.rrect(1.8, 11.0, 0.9, -2.8, 60.5), G.rrect(1.8, 11.0, 0.9, 1.0, 60.5)])
    pegs = unary_union([G.circle(sx * 7.6, y, 1.9, 16) for sx in (-1, 1) for y in (62.5, 66.5, 70.5)] +
                       [box(min(sx * 5.4, sx * 7.0), y - 0.6, max(sx * 5.4, sx * 7.0), y + 0.6)
                        for sx in (-1, 1) for y in (62.5, 66.5, 70.5)])
    hole = G.circle(0, 2.5, 6.4, 48)
    rosette = G.ring(G.circle(0, 2.5, 9.6, 48), G.circle(0, 2.5, 7.8, 48))
    rosette2 = G.ring(G.circle(0, 2.5, 7.4, 48), G.circle(0, 2.5, 6.9, 48))
    bridge = G.rrect(17, 4.6, 1.6, -8.5, -30.5)
    saddle = box(-6.5, -27.4, 6.5, -26.6)
    frets = unary_union([box(-2.8, y, 2.8, y + 0.6) for y in (54.5, 50.5, 46.8, 43.4, 40.3, 37.4, 34.7, 32.2, 29.9)])
    strings = unary_union([LineString([(x * 1.5, -27), (x * 1.1, 57)]).buffer(0.3) for x in (-1.5, -0.5, 0.5, 1.5)])
    nut = box(-3.0, 56.6, 3.0, 57.8)
    lay = [(unary_union([body, neck, head]), (88, 44, 22)), (top, (176, 92, 40)), (burst, (216, 148, 70)),
           (shade_edge(top, -3, 2.5).intersection(top), (150, 74, 30)), (neck, (96, 52, 28)), (board, (48, 30, 22)),
           (frets, (214, 200, 170)), (head, (96, 52, 28)), (slots, (40, 24, 18)), (pegs, (232, 192, 96)),
           (rosette, (232, 206, 150)), (rosette2, (60, 110, 80)), (hole, (36, 22, 18)), (bridge, (60, 32, 20)),
           (saddle, (240, 230, 206)), (nut, (240, 230, 206)), (strings, (236, 228, 210))]
    return [(affinity.rotate(g, -34, origin=(0, 10)), c) for g, c in lay]


def sym_soccer_ball():
    r = 42.0
    ball = G.circle(0, 0, r, 96)
    black, seams = [], []

    def pent(cx, cy, rad, rot):
        return Polygon([(cx + rad * math.cos(math.radians(rot + 72 * k)), cy + rad * math.sin(math.radians(rot + 72 * k)))
                        for k in range(5)])
    centre = pent(0, 0, 13.0, 90)
    black.append(centre)
    for k in range(5):
        a = math.radians(90 + 72 * k)
        v = (13.0 * math.cos(a), 13.0 * math.sin(a))
        p = (25.0 * math.cos(a), 25.0 * math.sin(a))
        seams.append(LineString([v, p]))
        b = math.radians(90 + 72 * k + 36)
        oc = (39.0 * math.cos(b), 39.0 * math.sin(b))
        op = pent(oc[0], oc[1], 13.5, math.degrees(b) + 180)
        black.append(op)
        # seams from p to the two neighbouring outer pentagons' nearest vertices
        for kk in (k, k - 1):
            bb = math.radians(90 + 72 * kk + 36)
            occ = (39.0 * math.cos(bb), 39.0 * math.sin(bb))
            opp = pent(occ[0], occ[1], 13.5, math.degrees(bb) + 180)
            vs = list(opp.exterior.coords)[:5]
            q = min(vs, key=lambda c: (c[0] - p[0]) ** 2 + (c[1] - p[1]) ** 2)
            seams.append(LineString([p, q]))
    blk = unary_union(black).intersection(ball)
    seam = unary_union([s.buffer(0.9) for s in seams]).intersection(ball).difference(blk)
    shade = ball.difference(G.circle(-6, 6, r, 96))
    gloss = G.ellipse(-17, 22, 9, 5, 32, angle=35)
    rim = G.ring(ball, ball.buffer(-2.0))
    return [(ball, C["white"]), (shade, (206, 210, 218)), (seam, (110, 112, 122)), (blk, (34, 34, 40)),
            (gloss.difference(blk), (255, 255, 255)), (rim, (40, 40, 46))]


def sym_sun():
    straight, wavy = [], []
    for k in range(8):
        a = math.radians(90 + 45 * k)
        da = math.radians(7.5)
        straight.append(Polygon([(19 * math.cos(a - da), 19 * math.sin(a - da)), (47 * math.cos(a), 47 * math.sin(a)),
                                 (19 * math.cos(a + da), 19 * math.sin(a + da))]))
        b = math.radians(90 + 45 * k + 22.5)
        n = 24
        left, right = [], []
        for i in range(n + 1):
            t = i / n
            rr = 18 + 23 * t
            off = 3.2 * math.sin(t * 2.6 * math.pi)
            w = 4.6 * (1 - t) + 0.5
            px, py = rr * math.cos(b), rr * math.sin(b)
            nx, ny = -math.sin(b), math.cos(b)
            left.append((px + nx * (off + w), py + ny * (off + w)))
            right.append((px + nx * (off - w), py + ny * (off - w)))
        wavy.append(Polygon(left + right[::-1]).buffer(0))
    st = unary_union(straight)
    wv = unary_union(wavy)
    disc = G.circle(0, 0, 19.5, 96)
    return [(st, (246, 190, 46)), (shade_edge(st, -2.2, 2.2), (214, 140, 28)), (wv, (232, 112, 30)),
            (disc, (218, 120, 26)), (G.circle(0, 0, 16.6, 96), (250, 198, 56)),
            (G.circle(-3, 3, 11.0, 64), (254, 222, 112)),
            (G.ring(G.circle(0, 0, 13.6, 96), G.circle(0, 0, 12.6, 96)), (228, 150, 40))]


def sym_heart():
    h = G.heart(0, 0, 84)
    inner = G.heart(0, 2.5, 62)
    hl = G.ellipse(-17, 14, 8, 5, 32, angle=40)
    return [(h, (184, 28, 44)), (shade_edge(h, -4, 4), (140, 18, 32)),
            (G.ring(inner, inner.buffer(-2.2)), (240, 196, 92)), (hl, (226, 92, 100))]


def sym_book():
    def page(sx):
        pts = [(0, -24), (sx * 12, -21), (sx * 30, -24), (sx * 46, -21), (sx * 46, 30), (sx * 30, 27), (sx * 12, 30),
               (0, 26)]
        return Polygon(HM.open_spline(pts, 8)).buffer(0)
    cover = unary_union([affinity.translate(page(s), 0, -4).buffer(2.4) for s in (-1, 1)])
    pages = [page(s) for s in (-1, 1)]
    edges = unary_union([affinity.translate(page(s), 0, -2.2) for s in (-1, 1)])
    lines = []
    for s in (-1, 1):
        for i in range(6):
            y = 18 - i * 6.6
            lines.append(stroke([(s * 7, y - 1.6), (s * 22, y + 0.6), (s * 38, y - 1.2)], 1.5, smooth=True))
    lines = unary_union(lines).intersection(unary_union(pages).buffer(-2))
    spine = stroke([(0, -24), (0, 26)], 1.6)
    ribbon = Polygon([(-2.6, -22), (2.6, -22), (2.6, -42), (0, -38.5), (-2.6, -42)])
    return [(cover, (118, 46, 32)), (shade_edge(cover, -3, 3), (84, 30, 22)), (edges, (214, 200, 168)),
            (pages[0], (250, 244, 226)), (pages[1], (244, 236, 214)), (lines, (150, 140, 128)), (spine, (170, 150, 120)),
            (ribbon, (190, 34, 46))]


def sym_anchor():
    ring = G.ring(G.circle(0, 40, 8.0, 48), G.circle(0, 40, 4.2, 48))
    shank = box(-4.0, -34, 4.0, 33)
    stock = unary_union([G.rrect(44, 6.4, 3.2, -22, 22), G.circle(-23.5, 25.2, 4.2, 24), G.circle(23.5, 25.2, 4.2, 24)])
    arc = []
    for i in range(41):
        a = math.radians(196 + (344 - 196) * i / 40)
        arc.append((34 * math.cos(a), -4 + 34 * math.sin(a)))
    arms = stroke(arc, 7.0)
    flukes = []
    for sx, (x, y) in ((-1, arc[0]), (1, arc[-1])):
        flukes.append(Polygon([(x - sx * 6, y - 3), (x + sx * 4.5, y + 13), (x + sx * 7.5, y - 4)]))
    crown = G.circle(0, -37, 5.0, 32)
    body = unary_union([ring, shank, stock, arms, crown] + flukes)
    hl = unary_union([box(-2.6, -28, -1.0, 30), stroke([(-17, 23.6), (17, 23.6)], 1.4)]).intersection(body.buffer(-1))
    return [(body, (226, 228, 234)), (shade_edge(body, -2.6, 2.6), (150, 156, 170)), (hl, (255, 255, 255))]


def sym_mountain():
    back = Polygon([(-48, -30), (-16, 32), (-2, 12), (16, 40), (48, -30)])
    snow = unary_union([
        Polygon([(-16, 32), (-24.5, 15.5), (-19, 18), (-15, 13), (-11, 18), (-8.6, 24)]),
        Polygon([(16, 40), (6.5, 25), (11, 27), (15, 22), (19, 27), (24.5, 23.4)])])
    shadow = unary_union([Polygon([(-16, 32), (-8, -30), (8, -30), (-2, 12)]),
                          Polygon([(16, 40), (22, -30), (48, -30)])]).intersection(back)
    hill = G.ellipse(-8, -36, 50, 20, 96).intersection(box(-60, -30, 60, 0)).union(
        G.ellipse(26, -34, 30, 12, 64).intersection(box(-60, -30, 60, 0)))
    pines = unary_union([Polygon([(x - 4.2, -28), (x + 4.2, -28), (x, -15)]) for x in (-34, -26, 30)])
    base = box(-48, -32, 48, -28)
    return [(back, (96, 110, 140)), (shadow, (68, 80, 108)), (snow, (248, 248, 250)), (hill, (66, 132, 74)),
            (pines, (32, 88, 52)), (base, (52, 110, 62))]


def sym_paw():
    p = HM.paw(0, 0, 90, gap=5.0)
    return [(p, (110, 64, 36)), (shade_edge(p, -2.6, 2.6), (78, 44, 24))]


def sym_music_note():
    h1 = G.ellipse(-18, -27, 10, 7, 48, angle=24)
    h2 = G.ellipse(18, -19, 10, 7, 48, angle=24)
    s1 = box(-10.8, -26, -6.6, 30)
    s2 = box(25.2, -18, 29.4, 38)
    beam1 = Polygon([(-10.8, 30), (29.4, 38), (29.4, 28), (-10.8, 20)])
    beam2 = Polygon([(-10.8, 16), (29.4, 24), (29.4, 18), (-10.8, 10)])
    body = unary_union([h1, h2, s1, s2, beam1, beam2])
    hl = unary_union([G.ellipse(-21, -24, 3.6, 2.0, 24, angle=24), G.ellipse(15, -16, 3.6, 2.0, 24, angle=24)])
    return [(body, (36, 30, 46)), (shade_edge(body, -2, 2), (18, 14, 24)), (hl, (120, 112, 140))]


def sym_cross():
    bar_v = box(-6, -42, 6, 34)
    bar_h = box(-32, 10, 32, 22)
    ends = []
    for (x, y, a) in ((0, 38, 90), (0, -46, 270), (-36, 16, 180), (36, 16, 0)):
        r = math.radians(a)
        ends += [G.circle(x, y, 5.8, 32),
                 G.circle(x + 6 * math.cos(r + math.pi / 2) - 3 * math.cos(r), y + 6 * math.sin(r + math.pi / 2) - 3 * math.sin(r), 4.6, 32),
                 G.circle(x - 6 * math.cos(r + math.pi / 2) - 3 * math.cos(r), y - 6 * math.sin(r + math.pi / 2) - 3 * math.sin(r), 4.6, 32)]
    body = unary_union([bar_v, bar_h] + ends).buffer(0.8).buffer(-0.8)
    bevel = unary_union([stroke([(0, -40), (0, 34)], 3.0), stroke([(-30, 16), (30, 16)], 3.0)])
    return [(body, (236, 190, 76)), (shade_edge(body, -2.4, 2.4), (184, 132, 40)), (bevel, (252, 222, 130))]


def sym_tree():
    trunk = Polygon(HM.open_spline([(-14, -40), (-6, -32), (-4.5, -10), (-6, 4), (6, 4), (4.5, -10), (6, -32),
                                    (14, -40)], 6)).buffer(0)
    branches = unary_union([stroke([(0, -6), (-14, 10), (-22, 18)], 4.0, smooth=True),
                            stroke([(0, -4), (13, 12), (21, 20)], 4.0, smooth=True),
                            stroke([(0, -8), (0, 18)], 5.0)])
    blobs = [(-24, 14, 15), (-10, 26, 17), (10, 26, 17), (24, 14, 15), (0, 36, 15), (-16, 2, 11), (16, 2, 11),
             (0, 12, 14)]
    canopy = unary_union([G.circle(x, y, r, 48) for x, y, r in blobs])
    dark = canopy.difference(affinity.translate(canopy, -5, 5))
    spots = unary_union([G.circle(x, y, r, 32) for x, y, r in ((-14, 30, 5), (8, 34, 4.5), (-24, 18, 4), (18, 20, 4),
                                                                (-4, 22, 3.5))])
    ground = G.ellipse(0, -42, 32, 5, 64)
    return [(trunk.union(branches), (112, 70, 40)), (canopy, (64, 132, 62)), (dark, (40, 98, 46)),
            (spots, (118, 176, 96)), (ground, (64, 112, 54)), (shade_edge(trunk, -2.4, 0).intersection(
                trunk.difference(canopy)), (82, 48, 26))]


SYMBOLS = {"cactus": sym_cactus, "guitar": sym_guitar, "soccer_ball": sym_soccer_ball, "sun": sym_sun,
           "heart": sym_heart, "book": sym_book, "anchor": sym_anchor, "mountain": sym_mountain,
           "paw": sym_paw, "music_note": sym_music_note, "cross": sym_cross, "tree": sym_tree}


# ------------------------------------------------------------------ shield geometry
def shield():
    """Iberian shield: flat top, straight sides, round base. y = 0 at the bottom."""
    pts = [(-W / 2, HT), (W / 2, HT), (W / 2, SIDE_Y)]
    n = 64
    for i in range(1, n):
        a = -math.pi * i / n          # 0 .. -180 deg
        pts.append((W / 2 * math.cos(a), SIDE_Y + SIDE_Y * math.sin(a)))
    pts.append((-W / 2, SIDE_Y))
    return Polygon(pts).buffer(-3.0, join_style="round").buffer(3.0, join_style="round")


def banner_mid(x):
    return BAN_Y0 + BAN_RISE * (x / BAN_HALF) ** 2


def banner_shape():
    n = 60
    xs = [-BAN_HALF + 2 * BAN_HALF * i / n for i in range(n + 1)]
    top = [(x, banner_mid(x) + BAN_H / 2) for x in xs]
    bot = [(x, banner_mid(x) - BAN_H / 2) for x in reversed(xs)]
    # slanted end cuts (fold lines)
    top[0] = (top[0][0] + 7, top[0][1])
    top[-1] = (top[-1][0] - 7, top[-1][1])
    return Polygon(top + bot).buffer(-1.5, join_style="round").buffer(1.5, join_style="round")


def tail_shape(sx):
    """Swallow-tail end behind the banner end (sx = +1 right, -1 left)."""
    L, h, notch = 64.0, BAN_H - 4.0, 15.0
    pts = [(0, -h / 2), (L, -h / 2), (L - notch, 0), (L, h / 2), (0, h / 2)]
    g = Polygon(pts).buffer(-1.2, join_style="round").buffer(1.2, join_style="round")
    x_in = BAN_HALF - 26.0
    g = affinity.rotate(g, -12, origin=(0, 0))
    g = affinity.translate(g, x_in, banner_mid(BAN_HALF) - 11.0)
    if sx < 0:
        g = affinity.scale(g, -1, 1, origin=(0, 0))
    return g


def tiles(field):
    inner = field.buffer(-TILE_IN, join_style="mitre")
    ban = banner_shape()
    quads = {
        "tl": box(-500, Y_CROSS + GAP / 2, -GAP / 2, 1000), "tr": box(GAP / 2, Y_CROSS + GAP / 2, 500, 1000),
        "bl": box(-500, -100, -GAP / 2, Y_CROSS - GAP / 2), "br": box(GAP / 2, -100, 500, Y_CROSS - GAP / 2),
    }
    out = {}
    for k, q in quads.items():
        g = inner.intersection(q)
        g = g.buffer(-2.0, join_style="round").buffer(2.0, join_style="round")
        out[k] = g
    # lower tiles stop 14 mm under the banner's top edge (the banner is glued on them)
    for k in ("bl", "br"):
        cut = affinity.translate(ban, 0, 14.0).buffer(0)
        keep = out[k].difference(cut.intersection(box(-500, -100, 500, banner_mid(0) + 6)))
        g = max(G.polys(keep.buffer(0)), key=lambda p: p.area)
        out[k] = g.buffer(-1.5, join_style="round").buffer(1.5, join_style="round")
    return out


def keyhole_plate():
    """One hidden keyhole plate (local, keyhole circle at 0, 0); two are glued behind the top tiles."""
    plate = G.rrect(30, 48, 6.0, -15, -14)
    key = unary_union([G.circle(0, 0, 5.0, 40), G.rrect(4.6, 20, 2.3, -2.3, 0)])
    return plate.difference(key)


def rim_pockets():
    return unary_union([G.rrect(13, 32, 6.5, sx * KEY_X - 6.5, KEY_Y - 8) for sx in (-1, 1)])


# ------------------------------------------------------------------ helm crest (gold mirror)
HELM_K = 1.15


def helm_shape():
    """Front-facing barred (tournament) helm with a finial: one gold mirror piece, detail cut through
    (webs >= 2 mm). Bottom (hidden behind the shield) at y = 0."""
    half = [(0, 0), (31, 0), (37, 6), (31, 13), (25, 18), (26.5, 32), (25.5, 46), (21, 58), (12, 67), (0, 70)]
    shell = mirror_profile(half, 10)
    visor = G.rrect(34, 23, 4.0, -17, 30)
    bars = unary_union([box(x - 1.6, 27, x + 1.6, 56) for x in (-8.5, 0, 8.5)])
    window = visor.difference(bars)
    rivets = unary_union([G.circle(sx * 19.5, y, 1.5, 16) for sx in (-1, 1) for y in (34, 41, 48)])
    finial = unary_union([G.circle(0, 77.5, 5.2, 40), box(-2.2, 66, 2.2, 74)])
    g = unary_union([shell, finial]).buffer(0.8).buffer(-0.8).difference(unary_union([window, rivets]))
    return g.buffer(0)


# ------------------------------------------------------------------ arched banner text
def arc_text(s, font, cap, max_len, grow, word_gap=0.32, track=0.03):
    """Text along the banner's centre curve, each glyph rotated to the tangent. Glyph centres come from the
    set string's ink extents (geom.text_width is an ink width); word gaps are widened to word_gap x cap so each
    word is its own engraving block. Returns (geom, scale)."""
    def layout(c):
        cen, extra = [], 0.0
        for i, ch in enumerate(s):
            if ch == " ":
                extra += word_gap * c
                cen.append(None)
                continue
            right = G.text_width(s[:i + 1], font, c)
            cen.append(right - G.text_width(ch, font, c) / 2 + extra + track * c * i)
        return cen, G.text_width(s, font, c) + extra + track * c * (len(s) - 1)
    cen, total = layout(cap)
    k = min(1.0, max_len / total)
    if k < 1.0:
        cap *= k
        cen, total = layout(cap)
    xs = [-BAN_HALF + 2 * BAN_HALF * i / 2000 for i in range(2001)]
    sl = [0.0]
    for a, b in zip(xs, xs[1:]):
        sl.append(sl[-1] + math.hypot(b - a, banner_mid(b) - banner_mid(a)))
    s_mid = sl[1000]

    def x_at(sv):
        import bisect
        j = min(max(bisect.bisect_left(sl, sv), 1), len(sl) - 1)
        t = (sv - sl[j - 1]) / (sl[j] - sl[j - 1])
        return xs[j - 1] + t * (xs[j] - xs[j - 1])
    out = []
    for ch, c in zip(s, cen):
        if c is None:
            continue
        g = G.text(ch, font, cap, 0, 0, "left")
        if g.is_empty:
            continue
        gx0, _, gx1, _ = g.bounds
        g = affinity.translate(g, -(gx0 + gx1) / 2, -cap / 2)
        x = x_at(s_mid - total / 2 + c)
        ang = math.degrees(math.atan(2 * BAN_RISE * x / BAN_HALF ** 2))
        g = affinity.rotate(g, ang, origin=(0, 0))
        out.append(affinity.translate(g, x, banner_mid(x) - 0.4))
    g = unary_union(out)
    if grow > 0:
        g = g.buffer(grow, join_style="mitre", mitre_limit=2.0)
    return g, k


# ------------------------------------------------------------------ print art
def diaper(region, rgb, pitch=13.0, w=1.1):
    x0, y0, x1, y1 = region.bounds
    span = (x1 - x0) + (y1 - y0)
    lines = []
    k = -span
    while k < span * 2:
        lines.append(LineString([(x0 + k, y0), (x0 + k + span, y0 + span)]).buffer(w / 2))
        lines.append(LineString([(x0 + k, y0), (x0 + k - span, y0 + span)]).buffer(w / 2))
        k += pitch
    return [(unary_union(lines).intersection(region), rgb)]


FIM = 1.8          # fimbriation (thin cream outline round each charge), mm
BOOST = {"guitar": 1.22, "sun": 1.04, "anchor": 1.05}


def visible_area(tile, key):
    """The part of a tile not hidden by the banner (for placing the charge)."""
    if key in ("bl", "br"):
        return tile.difference(banner_shape().buffer(3.0))
    return tile


def tile_print(tile, key, sym, tinct):
    bg, lat, pin = TINCTURES[tinct]
    lay = [(tile, bg)]
    lay += diaper(tile.buffer(-6.5), lat)
    lay.append((G.ring(tile.buffer(-3.2, join_style="mitre"), tile.buffer(-5.2, join_style="mitre")), pin))
    vis = visible_area(tile, key).buffer(-8.0)
    x0, y0, x1, y1 = vis.bounds
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    boost = BOOST.get(sym, 1.0)          # diagonal charges leave empty corners: allow a larger box
    w, h = (x1 - x0) * 0.98 * boost, (y1 - y0) * 0.98 * boost
    art = norm(SYMBOLS[sym](), cx, cy, w, h)
    sil = unary_union([g for g, _ in art])
    # shrink until the fimbriated charge sits inside the visible area with a margin
    k = 1.0
    while not sil.buffer(FIM).within(vis.buffer(4.0)) and k > 0.5:
        k -= 0.04
        art = norm(SYMBOLS[sym](), cx, cy, w * k, h * k)
        sil = unary_union([g for g, _ in art])
    shadow = affinity.translate(sil.buffer(FIM), 1.6, -1.6)
    lay.append((shadow, tuple(int(v * 0.55) for v in bg)))
    fim = C["cream"] if tinct != "argent" else (60, 52, 46)
    lay.append((sil.buffer(FIM), fim))
    lay.append((sil.buffer(0.6), (60, 44, 34)))        # dark keyline under the art
    lay += art
    return lay, sil


def birch_grain(region):
    """Render-texture stand-in for the natural birch border (never printed): pale birch + soft grain."""
    import random
    rnd = random.Random(7)
    x0, y0, x1, y1 = region.bounds
    lay = [(region, (226, 198, 152))]
    lines = []
    y = y0
    while y < y1:
        amp, ph, f = rnd.uniform(0.6, 2.2), rnd.uniform(0, 6.3), rnd.uniform(0.008, 0.02)
        pts = [(x, y + amp * math.sin(ph + f * (x - x0) * 6.28)) for x in range(int(x0) - 2, int(x1) + 3, 4)]
        lines.append(LineString(pts).buffer(rnd.uniform(0.25, 0.7)))
        y += rnd.uniform(2.0, 5.0)
    lay.append((unary_union(lines).intersection(region), (212, 180, 132)))
    return lay


def field_print(field, tiles_):
    lay = [(field, C["charcoal"])]
    lay.append((G.ring(field.buffer(-2.0, join_style="mitre"), field.buffer(-4.2, join_style="mitre")), C["gold"]))
    inner = field.buffer(-TILE_IN + 1.0, join_style="mitre")
    cross = unary_union([box(-1.3, -100, 1.3, 1000), box(-500, Y_CROSS - 1.3, 500, Y_CROSS + 1.3)]).intersection(inner)
    lay.append((cross, C["gold"]))
    # small gold lozenge where the cross lines meet
    lay.append((affinity.rotate(G.rect(8, 8, -4, Y_CROSS - 4), 45, origin=(0, Y_CROSS)), C["gold"]))
    return lay


# ------------------------------------------------------------------ build
def build(prefix=PREFIX, family=FAMILY, year=YEAR, symbols=SYMBOL_KEYS, tinctures=TINCT_KEYS, crest=CREST,
          render=True):
    assert len(symbols) == 4 and all(s in SYMBOLS for s in symbols), f"symbols: 4 of {', '.join(SYMBOLS)}"
    assert len(tinctures) == 4 and all(t in TINCTURES for t in tinctures), f"tinctures: 4 of {', '.join(TINCTURES)}"
    rim = shield()
    plate = keyhole_plate()
    rim_cut = rim.difference(rim_pockets())
    field = rim.buffer(-RIM_BAND, join_style="round")
    tl = tiles(field)
    parts = []
    ink = rim_ink(field, tl)
    if render:
        tex = birch_grain(rim_cut) + [(g.intersection(rim_cut), c) for g, c in field_print(field, tl)]
        fixkit_post.uv_print(SLUG, "rim", rim_cut, tex, bg=(226, 198, 152), tex_px_mm=5.0)
        write_ink_png(rim_cut, ink, os.path.join(R.PROD_DIR, SLUG, "uv_print", "rim_600dpi.png"))
    photo = unary_union([g for g, _ in ink]).intersection(rim_cut.buffer(-0.05))
    parts.append(Part("rim", RIM_MAT, rim_cut, photo=photo, poses=[Pose((0, Z_RIM, 0), (90, 0, 0))],
                      note="Shield, birch 6 mm. UV printed in the centre only (charcoal field, gold border line, gold "
                           "cross; ink only where it shows between the tiles), leaving an 11 mm natural birch border. "
                           "The two slots under the top tiles are the hidden keyhole pockets."))
    order = ("tl", "tr", "bl", "br")
    fits = []
    for k, sym, tin in zip(order, symbols, tinctures):
        lay, sil = tile_print(tl[k], k, sym, tin)
        fits.append(sil.bounds)
        nm = f"tile_{k}"
        if render:
            fixkit_post.uv_print(SLUG, nm, tl[k], lay, bg=TINCTURES[tin][0], tex_px_mm=8.0)
        parts.append(Part(nm, UV3, tl[k], photo=tl[k].buffer(-0.01), poses=[Pose((0, Z_TILE, 0), (90, 0, 0))],
                          note=f"Quadrant tile {k.upper()} ({sym.replace('_', ' ')} on {tin}), birch 3 mm UV printed. "
                               "Glue on the shield inside its gold-lined quadrant (even charcoal gap all round)."))
    # banner
    text = (f"{prefix} {family}".strip() + (f" — EST. {year}" if year else ""))
    cap0 = 9.5
    grow = max(0.0, (2.1 - HM.STEM["serif_bold"] * cap0) / 2)
    eng, tscale = arc_text(text, "serif_bold", cap0, 2 * BAN_HALF - 48.0, grow)
    ban = banner_shape()
    parts.append(Part("banner", RED, ban, engrave=eng.intersection(ban.buffer(-2.0)),
                      engrave_render="eng_frost", poses=[Pose((0, Z_BAN, 0), (90, 0, 0))],
                      note=f"Banner, red cast acrylic 3 mm (Ponoko), engraved \"{text}\" (deep raster, frosted). "
                           "Stick on the lower tiles with the 3 VHB strips; the ends overhang the shield."))
    for sx, nm in ((-1, "banner_tail_left"), (1, "banner_tail_right")):
        parts.append(Part(nm, RED, tail_shape(sx), poses=[Pose((0, Z_TILE, 0), (90, 0, 0))],
                          note="Banner tail (folded end), red acrylic 3 mm: stick behind the banner end with a VHB "
                               "square, point outward and down."))
    if crest == "helm":
        hm = affinity.translate(affinity.scale(helm_shape(), HELM_K, HELM_K, origin=(0, 0)), 0, HT - 24.0)
        parts.append(Part("crest_helm", GOLD, hm, poses=[Pose((0, Z_BACK, 0), (90, 0, 0))],
                          note="Crest helm, gold mirror acrylic 3 mm (Ponoko). Stick behind the top centre of the rim "
                               "with 2 VHB squares (24 mm hidden behind the rim)."))
    parts.append(Part("hanger_plate", "birch_3", plate,
                      poses=[Pose((sx * KEY_X, Z_BACK, KEY_Y), (90, 0, 0)) for sx in (-1, 1)],
                      note="Hidden keyhole plate (2), birch 3 mm: glue on the back of the shield over each pocket, "
                           "round end of the keyhole DOWN."))
    return parts, tscale, text


def rim_ink(field, tl):
    """Production ink on the shield: only where it shows (field minus the tiles, 1.5 mm under their edges)."""
    hidden = unary_union([g.buffer(-1.5) for g in tl.values()])
    return [(g.difference(hidden), c) for g, c in field_print(field, tl)]


def write_ink_png(outline, ink, path):
    """600 dpi RGBA print file: transparent = no ink (the natural birch border and the areas under the tiles)."""
    import numpy as np
    from PIL import Image
    key = (255, 0, 255)
    fixkit_post._paint(outline, ink, key, 600 / 25.4, path)
    a = np.array(Image.open(path).convert("RGBA"))
    m = (a[:, :, 0] == 255) & (a[:, :, 1] == 0) & (a[:, :, 2] == 255)
    a[m] = (0, 0, 0, 0)
    Image.fromarray(a).save(path, dpi=(600, 600))


# ------------------------------------------------------------------ product
PRICE = 129
BOX = 4.0          # flat mailer ~16 x 16 x 2 in + printed insert card, bulk price
HW_BASE = dict(vhb=0.60, screws_anchors=0.60, bumpers=0.15, glue=0.30)       # ESTIMATES
ORDERS_PER_LAYOUT = 12        # one order's 4 tiles = a ~216 x 250 mm block; Pololu UV bed 24 x 48 in holds 12
SHIELD_RUN = 50               # the shield print is a fixed layout, printed in runs of 50


def print_sqft(parts):
    """Printed (inked) area: the 4 tiles in full + the visible charcoal/gold on the shield."""
    a = sum(p.shape.area for p in parts if p.material == UV3)
    a += sum(p.photo.area for p in parts if p.material == RIM_MAT)
    return a / 92903.04


@product
def family_crest(prefix=PREFIX, family=FAMILY, year=YEAR, symbols=SYMBOL_KEYS, tinctures=TINCT_KEYS, crest=CREST):
    fixkit_post.reset(SLUG)
    fixkit_post.tints(SLUG, TINTS)
    parts, tscale, text = build(prefix, family, year, symbols, tinctures, crest)
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        a, b = sorted((x1 - x0, y1 - y0))
        if a > 305.0 or b > 508.0:
            raise ValueError(f"{p.name} exceeds the 12 x 20 in sheet")
    import costing
    sqft = print_sqft(parts)
    uv = sqft * costing.UV_SQFT
    setup = costing.UV_SETUP * math.ceil(10 / ORDERS_PER_LAYOUT) / 10 + costing.UV_SETUP / SHIELD_RUN
    hw = sum(HW_BASE.values()) + uv + setup
    allp = unary_union([affinity.translate(p.shape, 0, 0) for p in parts])
    x0, y0, x1, y1 = allp.bounds
    size = (x1 - x0, y1 - y0, t6 + 3 * t3)
    syms = ", ".join(s.replace("_", " ") for s in symbols)
    summary = (f"Custom family coat of arms, wall-hung, {size[0]:.0f} x {size[1]:.0f} x {size[2]:.0f} mm "
               f"({size[0] / 25.4:.1f} x {size[1] / 25.4:.1f} in): a layered birch Iberian shield {W:.0f} x {HT:.0f} mm "
               f"(natural birch border round a UV-printed charcoal-and-gold field, 4 raised UV-printed quadrant tiles "
               f"with the family's symbols: {syms}), a red acrylic scroll banner engraved \"{text}\" with folded "
               f"swallow-tail ends, and a gold mirror helm crest. Hangs on 2 hidden keyholes.")
    prod = Product(
        SLUG, f"Custom Family Crest ({family.title()})", PRICE, "sign", summary, parts,
        camera="wall", stand="wall", priority=1,
        hardware=[
            "3M VHB-type double-sided acrylic foam tape, 19 mm: 3 strips x 40 mm (banner) + 4 squares (tails, helm)",
            "2 x #6 x 1-1/4 in pan-head screws + 2 drywall anchors (keyholes)",
            "2 x clear self-adhesive bumper pads, 10 mm dia x 3 mm (bottom spacers)",
            "Wood glue (Titebond II), about 5 ml, for the birch layers",
            "Flat mailer box ~16 x 16 x 2 in with a printed card insert",
        ],
        assembly=[
            "Peel the masking off the birch parts and the backing film off the 4 acrylic parts.",
            "Tiles: spread a thin layer of wood glue on the back of each printed quadrant tile and lay it on the "
            "printed shield inside its gold-lined quadrant (the two tiles with the curved bottom go at the bottom), "
            "with an even charcoal gap all round and the gold cross line centred. Wipe any squeeze-out and press "
            "under books for 30 minutes.",
            "Back: turn the shield over. Glue the 2 keyhole plates over the 2 slots near the top (round end of each "
            "keyhole DOWN) and stick the 2 clear bumpers near the bottom, about 140 mm apart.",
            "Helm: stick 2 VHB squares on the lower part of the gold helm and press it behind the top centre of the "
            "shield so the helm rises straight up (24 mm of it hides behind the shield).",
            "Banner: stick a VHB square on the front of each tail's inner end and press the tails behind the "
            "banner ends, pointing outward and down. Then put the 3 VHB strips on the back of the banner and press it "
            "across the bottom of the shield, centred, its top edge resting level on the two lower tiles.",
            "Hang: drive the 2 screws (with anchors in drywall) 104 mm apart and level, leaving 3 mm proud; hook "
            "both keyholes over them and slide the crest down. It weighs about 0.5 kg.",
        ],
        sample_text=text,
        personalization=("PREFIX (FAMILIA / THE / FAMILY, or blank), FAMILY (surname, up to ~12 letters at full "
                         "size; longer names shrink to fit the banner), YEAR (optional), SYMBOLS (4 of: "
                         + ", ".join(SYMBOLS) + "), TINCTURES (4 of: " + ", ".join(TINCTURES) +
                         "; default quarterly azure/or), CREST (helm or none). CSV batch: "
                         "`python kit_family_crest.py --csv orders.csv`."),
    )
    prod._hw_cost = hw
    prod._max_mm = max(size[:2])
    prod._text_fit = tscale
    n_pieces = sum(p.qty for p in parts)
    head = HEAD.format(sqft=sqft, uv=uv, hw=hw, n=n_pieces, tscale=tscale, text=text, w=size[0], h=size[1],
                       d=size[2], setup_tiles=costing.UV_SETUP * math.ceil(10 / ORDERS_PER_LAYOUT) / 10,
                       setup_run=costing.UV_SETUP / SHIELD_RUN)
    H.finish(prod, PRICE, head, TOUCH, box=BOX,
             market="custom family crest / coat of arms wall signs in layered wood or acrylic sell for about "
                    "$69-129 on Etsy, the premium multi-layer colour ones at $99-149",
             hw_note="(UV print of the 4 tiles + the shield's visible field, UV setup shares, VHB tape, screws + "
                     "anchors, bumpers, glue) ")
    return prod


HEAD = """Round 15 kit #196, built from the written concept (no concept picture; no Codex, no API: the 12 charges are
hand-drawn shapely spline illustrations). Price is my guess. Overall {w:.0f} x {h:.0f} x {d:.0f} mm.
Banner text: "{text}" (text scale {tscale:.2f}; 1.00 = 9.5 mm caps, strokes widened to >= 2 mm).

**Design.** A heraldic achievement, not a clip-art sign: an Iberian (round-based) shield, the traditional
shape of Spanish and Latin-American arms. Depths, back to front: gold mirror helm (wall level) -> birch shield
with an 11 mm natural border round a printed charcoal field, gold border line and gold cross -> 4 raised
printed quadrant tiles -> red acrylic scroll banner in front, its swallow-tail ends one layer behind (the fold).
Each tile is a heraldic tincture (default quarterly azure / or; also gules, vert, purpure, sable, argent) with a
faint diaper lattice, a pinstripe, and the family's charge with a thin cream fimbriation and a drop shadow.
Library (12): cactus, guitar, soccer ball, sun, heart, book, anchor, mountain, paw, music note, cross, tree.

**Banner: engraved, not UV printed.** The red acrylic is a Ponoko stock colour and Pololu (the only UV
printer) has no red acrylic: printing it would mean shipping Ponoko sheet to Pololu for a $50-setup print
layer that can scratch off a glossy face. A deep raster engrave on cast acrylic frosts to a pale pink-white,
reads on gloss red across a room at 9.5 mm caps, can't wear off, and keeps the banner a one-vendor part. Test
cut: check the frost contrast on Ponoko red; if it is too weak, fall back to a cream UV print at Pololu.

**Print (ganged).** Only the 4 tiles change per order: one 2 x 2 tile block (~216 x 250 mm,
`order_layout_UVPRINT_600dpi.png` per batch order) and {orders} orders nest on one Pololu UV bed layout ($50
setup = ${setup_tiles:.2f} per crest at a batch of 10). The shield's charcoal/gold print is a FIXED layout
printed in runs of {run} (${setup_run:.2f} per crest), ink only where it shows between the tiles
(`uv_print/rim_600dpi.png`, transparent = no ink). Printed area {sqft:.2f} sq ft x $15 = ${uv:.2f}.
Hardware/print line: ${hw:.2f}.

**Vendor split.** Pololu: the printed shield, the 4 printed tiles and the 2 keyhole plates: all birch and UV
work. Ponoko: the red acrylic banner (engraved) and its 2 tails, and the gold mirror helm: the only coloured
acrylics (2 colours), which Pololu does not stock. The Ponoko parts are small; batch 10+ orders' banners on one
sheet. Costed at the Pololu 3 mm acrylic / gold mirror rates (no Ponoko rate table yet).

**Cost pass.** First draft (separate 3 mm printed field layer, 6 mm rim 250 x 290, 3-plume helm, one keyhole
plate + 2 birch spacer pads, the whole field printed) cost $93.83 = 21% margin at $119. Cut, in order: the field
layer went (its print moved onto the shield, ink only where visible), shield 250 x 290 -> 236 x 276 mm and
6 -> 3 mm (cut rate $0.25 -> $0.15/in), plumes dropped from the helm, the shield print became a fixed bulk
layout, the banner arc flattened and its words spaced so each word bills as its own engraving block (8.1 ->
~6 sq in), spacer pads -> bought bumpers, $4 mailer. Then the price went to $129, the top of the $69-129 range.

**Test cut:** keyhole plates over the shield pockets (#6 pan head in the 3 mm pocket); banner engraving
contrast on Ponoko red; tile print registration (print first, then cut on the same registration). {n} laser
pieces.
"""
HEAD = HEAD.replace("{orders}", str(ORDERS_PER_LAYOUT)).replace("{run}", str(SHIELD_RUN))

TOUCH = [
    ("Enter family name, year, 4 symbols (and tinctures) into the CSV", "Andrew (from the order form)",
     "`python kit_family_crest.py --csv orders.csv` writes per-order tile prints + cut files and the banner; an "
     "order form that writes the CSV removes this step"),
    ("UV print + cut the 4 tiles (12 orders per bed layout); print + cut the shield (fixed layout, runs of 50); "
     "cut keyhole plates", "Pololu", "Shields and plates can be stocked ahead"),
    ("Cut + engrave the red banner, cut 2 tails; cut the gold helm", "Ponoko", "Batch many orders' banners on one "
     "sheet; tails and helms are the same every kit, stock them"),
    ("VHB tape, screws + anchors, bumpers, glue sachet", "Hardware supplier (drop-ship to Pololu)", "Stock items"),
    ("Pack all parts flat in one mailer and ship", "Pololu (or a packer)",
     "Ponoko banners must reach the packer: still an Andrew/packer step. Idea: Ponoko ships each batch to Pololu, "
     "who packs"),
    ("Glue the tiles, tape banner + helm, hang", "Customer", "About 20 minutes + 30 min glue"),
]


# ------------------------------------------------------------------ order print layout (ganged)


def write_order_layout(parts, prints, path):
    """prints: {tile part name: layers}. The order's 4 tiles in a 2 x 2 block (6 mm apart) on one transparent
    600 dpi PNG; Pololu nests ~12 orders' blocks on one UV bed layout."""
    pr = [p for p in parts if p.name in prints]
    allg, lay = [], []
    for i, p in enumerate(pr):
        x0, y0, x1, y1 = p.shape.bounds
        col, row = i % 2, i // 2
        dx, dy = col * 110.0 - x0, (1 - row) * 126.0 - y0
        allg.append(affinity.translate(p.shape, dx, dy))
        lay += [(affinity.translate(g, dx, dy).intersection(allg[-1]), c) for g, c in prints[p.name]]
    write_ink_png(box(*unary_union(allg).bounds), lay, path)


def prints_for(parts, symbols, tinctures):
    """Per-order prints: the 4 tiles (the shield's own print is a fixed layout, the same in every kit)."""
    out = {}
    tl = {p.name[5:]: p.shape for p in parts if p.name.startswith("tile_")}
    for k, sym, tin in zip(("tl", "tr", "bl", "br"), symbols, tinctures):
        out[f"tile_{k}"] = tile_print(tl[k], k, sym, tin)[0]
    return out


# ------------------------------------------------------------------ CSV batch
def _batch(csv_path, name=None):
    name = name or R.tag(os.path.splitext(os.path.basename(csv_path))[0])
    out_root = os.path.join(R.PROD_DIR, SLUG, "batch", name)
    os.makedirs(out_root, exist_ok=True)
    man = []
    for i, r in enumerate(R.read_csv(csv_path), 1):
        fam = (r.get("family") or "").strip().upper()
        rec = {"row": i, "order": "", "family": fam, "text_scale": "", "crest": "", "status": ""}
        if not fam:
            rec["status"] = "SKIPPED: family required"
            man.append(rec)
            continue
        try:
            year = (r.get("year") or "").strip()
            prefix = (r.get("prefix") if r.get("prefix") is not None and "prefix" in r else PREFIX)
            prefix = (prefix or PREFIX).strip().upper()
            if prefix == "-":
                prefix = ""
            syms = tuple(s.strip().lower().replace(" ", "_") for s in (r.get("symbols") or ";".join(SYMBOL_KEYS)).split(";")
                         if s.strip())
            tins = tuple(s.strip().lower() for s in (r.get("tinctures") or ";".join(TINCT_KEYS)).split(";") if s.strip())
            crest = (r.get("crest") or CREST).strip().lower()
            parts, tscale, text = build(prefix, fam, year, syms, tins, crest, render=False)
        except Exception as e:   # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
            man.append(rec)
            continue
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        od = os.path.join(out_root, f"{oid}_{R.tag(fam)}")
        os.makedirs(od, exist_ok=True)
        prints = prints_for(parts, syms, tins)
        for p in parts:
            if p.name in prints or p.name == "banner":
                R.write_part_files(p, od, f"{SLUG}__{p.name}",
                                   f"{SLUG} - {p.name} - {fam} - {model.MATERIALS[p.material]['label']} - qty {p.qty}")
            if p.name in prints:
                fixkit_post._paint(p.shape, prints[p.name], prints[p.name][0][1], 600 / 25.4,
                                   os.path.join(od, f"{p.name}_UVPRINT_600dpi.png"))
        write_order_layout(parts, prints, os.path.join(od, "order_layout_UVPRINT_600dpi.png"))
        rec.update(order=os.path.basename(od), text_scale=f"{tscale:.2f}", crest=crest,
                   status="OK" if tscale >= 0.74 else "CHECK: long name shrunk the banner text under 7 mm caps")
        man.append(rec)
    import csv
    with open(os.path.join(out_root, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["row", "order", "family", "text_scale", "crest", "status"])
        w.writeheader()
        w.writerows(man)
        f.write("\n# Each order folder: the 4 printed tiles (cut DXF/SVG + 600 dpi UV PNG each, and one 2 x 2 order "
                "block PNG for nesting on the shared UV layout) and the engraved red banner. Shared every kit (main "
                "production folder): the shield (fixed print layout), banner tails, crest helm, keyhole plates.\n")
    for m in man:
        print(f"{m['status'][:5]:6} {m['order'] or '-':40} {m['family']}")
    print("->", out_root)
    return man


def _post_export():
    """Ganged order layout for the default order in the main production folder."""
    parts, _, _ = build(render=False)
    prints = prints_for(parts, SYMBOL_KEYS, TINCT_KEYS)
    write_order_layout(parts, prints, os.path.join(R.PROD_DIR, SLUG, "uv_print", "order_layout_600dpi.png"))


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Family crest: per-order print + cut files")
    ap.add_argument("--csv", default=None, help="columns family, year, prefix, symbols, tinctures, crest [, order_id]")
    ap.add_argument("--name", default=None)
    ap.add_argument("--layout", action="store_true", help="write the default order's ganged print layout")
    a = ap.parse_args()
    if a.layout:
        _post_export()
        sys.exit(0)
    if not a.csv:
        ap.error("--csv or --layout")
    m = _batch(a.csv, a.name)
    sys.exit(0 if all(x["order"] for x in m) else 1)
