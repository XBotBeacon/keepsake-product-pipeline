"""Round 15 kit (#185): a custom family property-trading board game, UV colour printed on birch.

Concept: 09_Ideabook/concepts/round15/PROMPT.md concept 185 (built from the written concept; no picture).
Andrew's own family game "Demopoli" is the proof that people pay for a game about their family.

  board   18 x 18 in (457 mm) Baltic birch 3 mm, UV colour printed (Pololu), in TWO halves (457 x 249 mm
          each, inside the 12 x 20 in sheet) that lock together on a printed-over puzzle seam (2 knobs, no
          hinge, no glue). A track of 28 spaces (4 corners + 6 per side) named after the family's own
          places and memories. Polish pass 2026-10-31 (Andrew: "rainbow", "AI-made"): a muted house palette
          (navy frame, cream ground, 4 colour groups terracotta / ochre / sage / slate, one per side), every
          tile cream with one arch "lot" at its inner end (filled = property, outlined = card space) where
          houses and tokens stand, so nothing covers a name; Fraunces + Josefin + Outfit type; the centre
          is a navy seal (family initial under a roofline, "THE <FAMILY> FAMILY" / "EVERY SPACE A MEMORY"
          set round it) above the seam, the title "THE / <Family> / FAMILY GAME" below it and two outlined
          card zones. No sunburst, ribbon, stars or skyline.
  tray    engraved birch bank tray (birch 3 floor + birch 3 well layer, customer glues): 5 money wells
          ($10 ... $500) and a DEEDS card well; "MARTINEZ FAMILY BANK" engraved on the front rail.
  tokens  dog, minivan, cactus, guitar cut from Ponoko solid walnut 3.2 mm (was red/green/yellow acrylic),
          each standing in a slotted birch 6 mm foot.
  houses  12 small house markers, birch 6 mm, UV printed (terracotta roof, navy door) on a FIXED layout.
  paper   play money, MEMORY LANE / SURPRISE! cards, deed cards and the rules sheet are PAPER goods from a
          print-on-demand card printer (art files: 06_Production_Files/<slug>/uv_print/paper_*.png are
          the render stand-ins; final card art is laid out per order). Two bought dice.

Personalisation (parameters, all per order): FAMILY (surname), SPACES (18 property names in track order),
TOKENS (4 shapes from TOKEN_LIBRARY, all walnut). CSV batch:
    python kit_family_property_game.py --csv orders.csv [--name batch-name]
columns: family, tokens ("dog;minivan;cactus;guitar"), space_1 ... space_18 (blank = default), order_id.
It writes per order the two board halves (cut DXF/SVG + 600 dpi UV print PNGs), the engraved tray layer and
the token parts into 06_Production_Files/family-property-game/batch/<name>/<order>/ + a manifest.

Blender post-step (prints + acrylic colours, GLB), then the final table-top preview:
    blender -b --factory-startup --python blender_build.py -- --no-render family-property-game
    blender -b --factory-startup --python fixkit_post.py -- --samples 64 family-property-game
    blender -b --factory-startup --python family_property_game_blender.py -- --samples 64

World: board flat on the table, x right, y back, z up, mm; the board's centre at (0, S/2).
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
from model import Component, Part, Pose, Product
from products import product

SLUG = "family-property-game"

# ------------------------------------------------------------------ materials
BOARD_MAT, HOUSE_MAT = "birch_3_uv", "birch_6_uv"
TOKEN_MAT = "walnut_3"        # polish pass 2026-10-31: solid walnut tokens (Ponoko) instead of red/green/yellow acrylic
model.MATERIALS.setdefault(BOARD_MAT, dict(
    t=3.0, label="Baltic birch ply 3 mm, UV colour printed (Pololu)", render="birch", laser=True))
model.MATERIALS.setdefault(HOUSE_MAT, dict(
    t=6.0, label="Baltic birch ply 6 mm, UV colour printed (Pololu)", render="birch", laser=True))
R.RATE_ALIAS.setdefault(BOARD_MAT, "birch_3")
R.RATE_ALIAS.setdefault(HOUSE_MAT, "birch_6")

# ------------------------------------------------------------------ personalisation
FAMILY = "MARTINEZ"
# 18 property spaces in track order (clockwise from START). The four from the concept text are kept exactly.
SPACES = [
    "ABUELO'S GARAGE", "THE BACKYARD POOL",
    "SUNDAY TACO NIGHT", "TIA LUPE'S TAMALES",
    "LAKE MEAD CAMPOUT", "RED ROCK HIKE", "BOULDER CITY PARADE",
    "THE RED MINIVAN", "DRIVE-IN MOVIE NIGHT",
    "GRANDMA ROSA'S KITCHEN", "SOFIA'S QUINCE",
    "LITTLE LEAGUE CHAMPS", "CHURRO COMES HOME",
    "MOM'S GRADUATION", "DAD'S GUITAR SOLO", "THE CACTUS GARDEN",
    "FOURTH OF JULY BBQ", "THE FAMILY HOME",
]
ICONS = ["wrench", "pool", "taco", "pot", "tent", "mountain", "flag", "van", "screen", "heart", "crown",
         "ball", "paw", "cap", "guitar", "cactus", "grill", "house"]
TOKENS = ("dog", "minivan", "cactus", "guitar")
TOKEN_COLOUR = {k: TOKEN_MAT for k in ("dog", "minivan", "cactus", "guitar", "cat", "heart")}

# ------------------------------------------------------------------ board layout (mm)
S = 457.2                 # 18 in
SEAM = S / 2
M = 12.0                  # border band
D = 64.0                  # track depth (corner squares are D x D)
SW = (S - 2 * M - 2 * D) / 6     # side space width (50.9)
CIN = M + D               # centre area inset (76)
KNOBS = ((100.0, +1), (S - 100.0, -1))   # (x, direction): +1 = knob on the lower half pointing up
KNOB_NECK, KNOB_R, KNOB_C = 9.0, 7.5, 13.0
t3, t6 = T("birch_3"), T("birch_6")

# palette (sRGB): the house muted set (ART_DIRECTION.md), 4 property groups + navy frame + cream ground
C = dict(
    navy=(31, 42, 68), terra=(196, 106, 74), sage=(138, 154, 123), ochre=(201, 154, 59), blush=(217, 165, 160),
    cream=(242, 235, 221), paper=(247, 242, 232), ink=(43, 43, 43), slate=(70, 86, 112))
# 4 colour groups, one run of the track each: left side, top, right side, bottom
GROUPS = ["terra"] * 4 + ["ochre"] * 4 + ["sage"] * 4 + ["slate"] * 6
PRICES = [60, 80, 100, 120, 140, 140, 160, 180, 200, 220, 240, 260, 280, 300, 300, 320, 350, 400]
# track: 24 side spaces clockwise from START (bottom-left): P = property index, or a special
TRACK = [0, "MEMORY", 1, "BRACES", 2, 3,
         4, "SURPRISE", 5, 6, "MEMORY", 7,
         8, 9, "SURPRISE", 10, 11, "MEMORY",
         12, 13, 14, 15, 16, 17]
CORNERS = ["START", "NAP", "BDAY", "TRIP"]      # bottom-left, top-left, top-right, bottom-right


# ------------------------------------------------------------------ painter
class Ink:
    """Collects (pass, colour, geometry); layers() merges consecutive same-colour items so the
    600 dpi print is painted in a few dozen passes."""

    def __init__(self):
        self.items = []

    def add(self, p, rgb, g):
        if g is not None and not g.is_empty:
            self.items.append((p, tuple(rgb), g))

    def extend(self, items):
        for it in items:
            self.add(*it)

    def layers(self):
        out = []
        for p, rgb, g in sorted(self.items, key=lambda it: it[0]):
            if out and out[-1][0] == (p, rgb):
                out[-1][1].append(g)
            else:
                out.append([(p, rgb), [g]])
        res = []
        for (p, rgb), gs in out:
            for g in unnest(unary_union(gs)):
                res.append((g, rgb))
        return res


def unnest(g):
    """fixkit_post paints each polygon's holes with 0 in turn, so an island inside another polygon's hole
    (a heart in a frame) is erased if it is drawn first. Split by nesting depth: outer shapes first."""
    ps = G.polys(g)
    if len(ps) < 2:
        return [g]
    shells = [Polygon(q.exterior) for q in ps]
    depth = []
    for i, q in enumerate(ps):
        pt = q.representative_point()
        depth.append(sum(1 for j, sh in enumerate(shells) if j != i and sh.area > q.area and sh.contains(pt)))
    return [unary_union([q for q, d in zip(ps, depth) if d == k]) for k in sorted(set(depth))]


def tf(items, ang, cx, cy, w, h):
    """Rotate local tile items (0..w, 0..h) about the tile centre and move the centre to (cx, cy)."""
    out = []
    for p, rgb, g in items:
        g = affinity.rotate(g, ang, origin=(w / 2, h / 2))
        out.append((p, rgb, affinity.translate(g, cx - w / 2, cy - h / 2)))
    return out


# ------------------------------------------------------------------ small helpers
def stroke(pts, w, smooth=False):
    if smooth:
        pts = HM.open_spline(pts, 8)
    return LineString(pts).buffer(w / 2, cap_style="round", join_style="round", quad_segs=6)


def smooth_poly(pts, n=10):
    return Polygon(HM.catmull_rom(pts, n)).buffer(0)


def place(g, cx, cy, s):
    """Unit icon (about -0.5..0.5) scaled by s and centred at (cx, cy)."""
    return affinity.translate(affinity.scale(g, s, s, origin=(0, 0)), cx, cy)


def P(*pts):
    return Polygon(pts)


def wrap(name, font, cap, max_w):
    words, lines = name.split(), []
    for wd in words:
        if lines and G.text_width(lines[-1] + " " + wd, font, cap) <= max_w:
            lines[-1] += " " + wd
        else:
            lines.append(wd)
    return lines


def name_block(name, cx, cy, max_w, max_lines=3, cap0=4.6, capmin=3.0, font="sans_bold", lead=1.45):
    """Centred multi-line text block. Returns (geometry, fit = cap / cap0)."""
    cap = cap0
    while True:
        lines = wrap(name, font, cap, max_w)
        if (len(lines) <= max_lines and all(G.text_width(ln, font, cap) <= max_w for ln in lines)) or cap <= capmin:
            break
        cap -= 0.2
    n = len(lines)
    top = cy + ((n - 1) * cap * lead + cap) / 2
    gs = [G.text(ln, font, cap, cx, top - cap - i * cap * lead, "center", 0.0, max_w) for i, ln in enumerate(lines)]
    return unary_union(gs), cap / cap0


# ------------------------------------------------------------------ icons (own geometry, unit size)
def ic_house():
    body = box(-0.34, -0.46, 0.34, 0.04)
    roof = P((-0.52, 0.0), (0.52, 0.0), (0, 0.48))
    chim = box(0.18, 0.15, 0.3, 0.42)
    door = box(-0.09, -0.46, 0.09, -0.16)
    win = box(0.14, -0.22, 0.26, -0.1)
    return unary_union([body, roof, chim]).difference(unary_union([door, win]))


def ic_tent():
    t = P((-0.52, -0.42), (0.52, -0.42), (0.0, 0.42))
    door = P((-0.15, -0.42), (0.15, -0.42), (0.0, 0.0))
    pole = stroke([(0, 0.38), (0, 0.5)], 0.06)
    flag = P((0.0, 0.5), (0.18, 0.45), (0.0, 0.4))
    return unary_union([t.difference(door), pole, flag, box(-0.56, -0.5, 0.56, -0.44)])


def ic_mountain():
    back = P((-0.56, -0.42), (-0.2, 0.18), (0.12, -0.42))
    front = P((-0.22, -0.42), (0.18, 0.4), (0.58, -0.42))
    snow = P((0.18, 0.4), (0.06, 0.16), (0.13, 0.2), (0.18, 0.12), (0.24, 0.2), (0.3, 0.16))
    return unary_union([back.difference(front.buffer(0.06)), front.difference(snow.buffer(0.03))])


def ic_taco():
    shell = G.circle(0, 0.08, 0.5, 48).intersection(box(-1, -1, 1, 0.08))
    rim = G.circle(0, 0.08, 0.37, 48).exterior.buffer(0.035).intersection(box(-1, -1, 1, 0.04))
    lettuce = unary_union([G.circle(x, 0.13, 0.095, 20) for x in (-0.36, -0.18, 0.0, 0.18, 0.36)])
    return unary_union([shell.difference(rim), lettuce])


def ic_pot():
    body = G.rrect(0.76, 0.48, 0.08, -0.38, -0.42)
    lid = G.rrect(0.86, 0.09, 0.03, -0.43, 0.09)
    knob = G.circle(0, 0.24, 0.07, 20)
    handles = unary_union([box(-0.52, -0.08, -0.36, 0.0), box(0.36, -0.08, 0.52, 0.0)])
    steam = unary_union([stroke([(x - 0.04, 0.3), (x + 0.04, 0.38), (x - 0.04, 0.46), (x + 0.03, 0.54)], 0.05, True)
                         for x in (-0.2, 0.0, 0.2)])
    return unary_union([body, lid, knob, handles, steam.difference(knob.buffer(0.03))])


def ic_heart():
    h = G.heart(0, 0.02, 0.92)
    return h


def ic_crown():
    c = P((-0.46, -0.24), (0.46, -0.24), (0.52, 0.28), (0.24, 0.02), (0.0, 0.36), (-0.24, 0.02), (-0.52, 0.28))
    band = box(-0.46, -0.42, 0.46, -0.3)
    jewels = unary_union([G.circle(x, y, 0.075, 16) for x, y in ((-0.52, 0.32), (0.0, 0.42), (0.52, 0.32))])
    gem = G.circle(0, -0.08, 0.07, 16)
    return unary_union([c.difference(gem), band, jewels])


def ic_ball():
    ball = G.circle(0, 0, 0.46, 48)
    seams = unary_union([G.circle(sx * 0.66, 0, 0.42, 48).exterior.buffer(0.035) for sx in (-1, 1)])
    stitches = []
    for sx in (-1, 1):
        for a in range(-50, 51, 20):
            r = math.radians(a)
            x, y = sx * (0.66 - 0.42 * math.cos(r)), 0.42 * math.sin(r)
            stitches.append(affinity.rotate(box(x - 0.06, y - 0.012, x + 0.06, y + 0.012), a * sx, origin=(x, y)))
    return ball.difference(unary_union([seams.intersection(ball.buffer(-0.03))] + stitches))


def ic_paw():
    return HM.paw(0, 0, 1.0, gap=0.04)


def ic_cap():
    top = P((-0.56, 0.12), (0.0, 0.36), (0.56, 0.12), (0.0, -0.1))
    band = P((-0.3, 0.02), (0.3, 0.02), (0.3, -0.26), (0.0, -0.34), (-0.3, -0.26))
    tassel = stroke([(0.0, 0.13), (0.42, 0.02), (0.42, -0.26)], 0.045)
    end = box(0.37, -0.42, 0.47, -0.24)
    return unary_union([top, band.difference(top.buffer(0.04)), tassel, end])


def ic_screen():
    scr = G.rrect(1.0, 0.56, 0.04, -0.5, -0.1)
    play = P((-0.08, 0.06), (-0.08, 0.32), (0.14, 0.19))
    legs = unary_union([box(-0.36, -0.46, -0.28, -0.1), box(0.28, -0.46, 0.36, -0.1)])
    return unary_union([scr.difference(play), legs])


def ic_flag():
    pole = box(-0.42, -0.5, -0.35, 0.48)
    top = G.circle(-0.385, 0.5, 0.06, 16)
    xs = [i / 10 for i in range(11)]
    up = [(-0.35 + 0.8 * x, 0.42 + 0.06 * math.sin(x * 2 * math.pi)) for x in xs]
    dn = [(-0.35 + 0.8 * x, 0.0 + 0.06 * math.sin(x * 2 * math.pi)) for x in reversed(xs)]
    flag = Polygon(up + dn)
    stars = unary_union([G.star(-0.18 + 0.2 * i, 0.21 + 0.06 * math.sin((0.21 + 0.25 * i) * 2 * math.pi) * 0, 0.07, 0.03)
                         for i in range(3)])
    return unary_union([pole, top, flag.difference(stars)])


def ic_grill():
    bowl = G.circle(0, 0.06, 0.42, 48).intersection(box(-1, -1, 1, 0.06))
    grate = box(-0.5, 0.08, 0.5, 0.14)
    legs = unary_union([stroke([(-0.18, -0.3), (-0.32, -0.52)], 0.06), stroke([(0.18, -0.3), (0.32, -0.52)], 0.06)])
    smoke = unary_union([stroke([(x, 0.22), (x + 0.06, 0.32), (x - 0.04, 0.42), (x + 0.03, 0.52)], 0.05, True)
                         for x in (-0.2, 0.02, 0.24)])
    return unary_union([bowl, grate, legs, smoke])


def ic_wrench():
    handle = stroke([(-0.36, -0.36), (0.14, 0.14)], 0.15)
    head = G.circle(0.24, 0.24, 0.22, 32)
    notch = affinity.rotate(box(0.18, 0.24, 0.3, 0.6), -45, origin=(0.24, 0.24))
    hole = G.circle(-0.3, -0.3, 0.035, 12)
    return unary_union([handle, head]).difference(unary_union([notch, hole]))


def ic_pool():
    waves = []
    for y in (0.22, 0.0, -0.22):
        pts = [(-0.48 + 0.96 * i / 24, y + 0.07 * math.sin(i / 24 * 4 * math.pi)) for i in range(25)]
        waves.append(stroke(pts, 0.09))
    ladder = unary_union([stroke([(0.28, 0.5), (0.28, 0.3)], 0.06), stroke([(0.44, 0.5), (0.44, 0.3)], 0.06),
                          box(0.28, 0.38, 0.44, 0.42)])
    return unary_union(waves + [ladder])


def ic_polaroid():
    frame = G.rrect(0.78, 0.92, 0.04, -0.39, -0.46)
    win = box(-0.3, -0.16, 0.3, 0.38)
    heart = G.heart(0, 0.11, 0.3)
    return unary_union([frame.difference(win), heart])


def ic_burst():
    b = G.star(0, 0, 0.5, 0.33, n=10)
    bang = unary_union([G.rrect(0.1, 0.38, 0.05, -0.05, -0.08), G.circle(0, -0.2, 0.06, 16)])
    return b.difference(bang)


def ic_tooth():
    pts = [(-0.36, 0.3), (-0.2, 0.42), (0.0, 0.36), (0.2, 0.42), (0.36, 0.3), (0.34, 0.0), (0.24, -0.42),
           (0.12, -0.44), (0.04, -0.12), (-0.04, -0.12), (-0.12, -0.44), (-0.24, -0.42), (-0.34, 0.0)]
    tooth = smooth_poly(pts, 8)
    shine = stroke([(-0.2, 0.22), (-0.22, 0.08)], 0.06)
    return tooth.difference(shine)


def ic_moon():
    moon = G.circle(0, 0, 0.42, 48).difference(G.circle(0.2, 0.16, 0.36, 48))
    stars = unary_union([G.star(0.3, -0.18, 0.11, 0.045), G.star(0.42, 0.3, 0.08, 0.035)])
    return unary_union([moon, stars])


def ic_cake():
    t1 = G.rrect(0.84, 0.3, 0.04, -0.42, -0.46)
    t2 = G.rrect(0.6, 0.24, 0.04, -0.3, -0.14)
    drip = unary_union([G.circle(x, -0.16, 0.05, 12) for x in (-0.3, -0.15, 0.0, 0.15, 0.3)])
    candles = unary_union([box(x - 0.025, 0.12, x + 0.025, 0.32) for x in (-0.16, 0.0, 0.16)])
    flames = unary_union([G.ellipse(x, 0.4, 0.04, 0.07, 16) for x in (-0.16, 0.0, 0.16)])
    return unary_union([t1.difference(drip), t2, candles, flames])


def ic_pin():
    head = G.circle(0, 0.14, 0.32, 48)
    tip = P((-0.27, 0.0), (0.27, 0.0), (0.0, -0.5))
    return unary_union([head, tip]).difference(G.circle(0, 0.14, 0.13, 32))


def ic_arrow():
    return P((-0.5, -0.1), (0.15, -0.1), (0.15, -0.3), (0.5, 0.0), (0.15, 0.3), (0.15, 0.1), (-0.5, 0.1))


def ic_star4():
    return G.star(0, 0, 0.5, 0.14, n=4)


# ------------------------------------------------------------------ token silhouettes (mm, ground at y = 0)
def sil_minivan():
    body = smooth_poly([(1.0, 3.0), (0.6, 12.0), (2.0, 18.6), (6.0, 19.6), (25.0, 19.4), (29.0, 17.0),
                        (33.0, 12.6), (38.6, 11.0), (40.0, 8.0), (39.6, 3.0)], 6)
    wheels = unary_union([G.circle(x, 4.6, 4.6, 32) for x in (9.0, 31.0)])
    hubs = unary_union([G.circle(x, 4.6, 1.5, 20) for x in (9.0, 31.0)])
    win = unary_union([G.rrect(8.0, 4.6, 1.0, 4.0, 11.6),
                       Polygon([(14.6, 11.6), (24.0, 11.6), (24.0, 16.4), (14.6, 16.4)]),
                       Polygon([(26.4, 11.8), (31.4, 11.8), (27.0, 16.4), (26.4, 16.4)])])
    return unary_union([body, wheels]).difference(unary_union([win, hubs]))


def sil_dog():
    body = G.rrect(22.0, 9.6, 4.6, 2.4, 8.4)
    legs = unary_union([G.rrect(4.2, 12.0, 1.6, 3.0, 0.0), G.rrect(4.2, 12.0, 1.6, 18.8, 0.0)])
    neck = Polygon([(18.6, 12.0), (23.6, 11.4), (29.0, 19.0), (24.0, 22.4)])
    head = G.circle(27.0, 21.4, 5.0, 40)
    snout = G.rrect(7.6, 5.6, 2.6, 27.4, 16.6)
    ear = G.ellipse(23.6, 19.4, 2.3, 4.6, 32, angle=-24)
    tail = stroke([(3.6, 15.4), (1.4, 18.6), (0.9, 23.0)], 2.6, True)
    ground = G.rrect(24.0, 2.6, 1.0, 1.4, 0.0)
    eye = G.circle(28.8, 22.8, 1.0, 16)
    dog = unary_union([body, legs, neck, head, snout, ear, tail, ground]).buffer(0.6).buffer(-0.6)
    return dog.difference(eye)


def sil_cactus():
    trunk = G.rrect(9.0, 34.0, 4.5, -4.5, 0.0)
    la = unary_union([G.rrect(6.0, 14.0, 3.0, -14.0, 13.0), stroke([(-11.0, 15.6), (-6.0, 11.6), (-2.0, 11.6)], 5.4)])
    ra = unary_union([G.rrect(6.0, 12.0, 3.0, 8.0, 18.0), stroke([(11.0, 20.6), (6.0, 16.6), (2.0, 16.6)], 5.4)])
    base = G.rrect(16.0, 3.0, 1.0, -8.0, 0.0)
    return unary_union([trunk, la, ra, base])


def sil_guitar():
    lower = G.circle(0, 10.0, 9.0, 48)
    upper = G.circle(0, 21.6, 7.0, 48)
    waist = box(-6.0, 10.0, 6.0, 21.6)
    neck = box(-2.2, 26.0, 2.2, 41.0)
    head = G.rrect(6.2, 6.6, 1.6, -3.1, 40.0)
    body = unary_union([lower, upper, waist]).buffer(0.8).buffer(-0.8)
    hole = G.circle(0, 17.0, 3.0, 32)
    bridge = G.rrect(7.0, 2.0, 0.8, -3.5, 7.6)
    g = unary_union([body, neck, head]).difference(unary_union([hole, bridge]))
    base = G.rrect(12.0, 2.4, 1.0, -6.0, 0.0)
    return unary_union([affinity.translate(g, 0, 0.8), base])


def sil_cat():
    pts = [(2.0, 0.0), (20.0, 0.0), (21.0, 6.0), (19.0, 16.0), (21.6, 22.0), (20.4, 28.0), (17.6, 25.0),
           (12.6, 25.0), (10.0, 28.0), (9.0, 22.0), (10.6, 16.0), (7.0, 8.0), (3.0, 6.0), (0.0, 9.0),
           (-1.6, 6.0)]
    return smooth_poly(pts, 6).difference(G.circle(17.6, 20.6, 1.0, 12))


def sil_heart():
    return unary_union([G.heart(0, 15.0, 28.0), G.rrect(14.0, 3.0, 1.0, -7.0, 0.0)])


TOKEN_LIBRARY = {"dog": sil_dog, "minivan": sil_minivan, "cactus": sil_cactus, "guitar": sil_guitar,
                 "cat": sil_cat, "heart": sil_heart}
TAB_W, TAB_D = 10.0, 6.0
FOOT = (28.0, 15.0)


def token_shape(kind):
    g = TOKEN_LIBRARY[kind]()
    minx, miny, maxx, maxy = g.bounds
    g = affinity.translate(g, -(minx + maxx) / 2, -miny)
    tab = box(-TAB_W / 2, -TAB_D, TAB_W / 2, 4.5 if kind == "minivan" else 1.2)
    return G.drop_small_holes(unary_union([g, tab]), 2.0)


def icon_unit(name):
    return {"house": ic_house, "tent": ic_tent, "mountain": ic_mountain, "taco": ic_taco, "pot": ic_pot,
            "heart": ic_heart, "crown": ic_crown, "ball": ic_ball, "paw": ic_paw, "cap": ic_cap,
            "screen": ic_screen, "flag": ic_flag, "grill": ic_grill, "wrench": ic_wrench, "pool": ic_pool,
            "polaroid": ic_polaroid, "burst": ic_burst, "tooth": ic_tooth, "moon": ic_moon, "cake": ic_cake,
            "pin": ic_pin, "arrow": ic_arrow, "van": lambda: _norm(sil_minivan()),
            "guitar": lambda: _norm(sil_guitar()), "cactus": lambda: _norm(sil_cactus()),
            "dog": lambda: _norm(sil_dog())}[name]()


def _norm(g):
    minx, miny, maxx, maxy = g.bounds
    k = 1.0 / max(maxx - minx, maxy - miny)
    g = affinity.scale(g, k, k, origin=(0, 0))
    minx, miny, maxx, maxy = g.bounds
    return affinity.translate(g, -(minx + maxx) / 2, -(miny + maxy) / 2)


def icon(name, cx, cy, s):
    if name in ("van", "dog"):
        s *= 1.4
    return place(icon_unit(name), cx, cy, s)


# ------------------------------------------------------------------ tiles (local: 0..w, 0..h, y = 0 at the player)
# Polish pass 2026-10-31: every tile is the cream ground with ONE motif, an arch "lot" at the inner end. Property
# arches are filled in the group colour with a cream icon; card spaces are an outlined arch with a coloured icon.
# The inner end (the arch) is where houses and tokens stand, so nothing ever covers a name.
ARCH_Y0, ARCH_TOP = 33.0, 62.0


def arch(w, inset=3.2, y0=ARCH_Y0, top=ARCH_TOP):
    r = (w - 2 * inset) / 2
    body = box(inset, y0, w - inset, top - r)
    return unary_union([body, G.circle(w / 2, top - r, r, 64)]).intersection(box(0, y0, w, top))


def prop_tile(w, h, name, price, col, ic):
    it = [(2, C["paper"], G.rect(w - 1.0, h - 1.0, 0.5, 0.5))]
    it.append((3, C[col], arch(w)))
    it.append((4, C["paper"], icon(ic, w / 2, 45.0, 15.0)))
    nb, fit = name_block(name, w / 2, 20.5, w - 7.0, cap0=4.0, capmin=2.8, font="clean_bold", lead=1.42)
    it.append((6, C["ink"], nb))
    it.append((6, C[col], G.text(f"${price}", "engrave_sans", 3.0, w / 2, 3.6, "center", 0.6)))
    return it, fit


def special_tile(w, h, kind):
    col = {"MEMORY": "terra", "SURPRISE": "sage", "BRACES": "navy"}[kind]
    a = arch(w)
    it = [(2, C["paper"], G.rect(w - 1.0, h - 1.0, 0.5, 0.5)),
          (3, C[col], a.difference(a.buffer(-1.1)))]
    ic = {"MEMORY": "polaroid", "SURPRISE": "burst", "BRACES": "tooth"}[kind]
    it.append((4, C[col], icon(ic, w / 2, 45.0, 15.0)))
    title = {"MEMORY": "MEMORY LANE", "SURPRISE": "SURPRISE!", "BRACES": "BRACES!"}[kind]
    it.append((6, C["ink"], name_block(title, w / 2, 20.5, w - 7.0, cap0=4.0, font="clean_bold", lead=1.42)[0]))
    foot = "PAY $100" if kind == "BRACES" else "TAKE A CARD"
    it.append((6, C[col], G.text(foot, "engrave_sans", 2.8, w / 2, 3.6, "center", 0.5, w - 8)))
    return it


def corner_tile(kind):
    w = h = D
    spec = {
        "START": ("house", ["START"], ["COLLECT $150", "AS YOU PASS"]),
        "NAP": ("moon", ["NAP", "TIME"], ["ON GRANDPA'S COUCH", "LOSE A TURN"]),
        "BDAY": ("cake", ["BIRTHDAY"], ["EVERYONE PAYS", "YOU $20"]),
        "TRIP": ("pin", ["ROAD", "TRIP"], ["MOVE TO", "ANY SPACE"]),
    }[kind]
    ic, big, small = spec
    it = [(2, C["navy"], G.rect(w - 1.0, h - 1.0, 0.5, 0.5)),
          (3, C["ochre"], G.ring(G.rect(w - 6.0, h - 6.0, 3.0, 3.0), G.rect(w - 7.6, h - 7.6, 3.8, 3.8)))]
    it.append((4, C["ochre"], icon(ic, w / 2, 49.0, 12.0)))
    cap = 7.6 if len(big) == 1 else 6.4
    y = 30.0 if len(big) == 1 else 34.0
    for ln in big:
        it.append((6, C["cream"], G.text(ln, "display", cap, w / 2, y, "center", 0.3, w - 14)))
        y -= cap + 2.6
    y = 14.0
    for ln in small:
        it.append((6, C["cream"], G.text(ln, "engrave_sans", 2.7, w / 2, y, "center", 0.4, w - 14)))
        y -= 4.6
    if kind == "START":       # arrow: travel goes up the left side
        it.append((4, C["ochre"], affinity.rotate(icon("arrow", 52.0, 49.0, 7.0), 90, origin=(52.0, 49.0))))
    return it


# ------------------------------------------------------------------ board print
def track_positions():
    """24 side spaces: (cx, cy, angle) clockwise from START (bottom-left corner)."""
    out = []
    for i in range(6):     # left side, bottom -> top, read from the left
        out.append((M + D / 2, CIN + SW * (i + 0.5), -90))
    for i in range(6):     # top, left -> right, read from the top
        out.append((CIN + SW * (i + 0.5), S - M - D / 2, 180))
    for i in range(6):     # right, top -> bottom
        out.append((S - M - D / 2, S - CIN - SW * (i + 0.5), 90))
    for i in range(6):     # bottom, right -> left
        out.append((S - CIN - SW * (i + 0.5), M + D / 2, 0))
    return out


def lot(k, d_in=14.0, d_side=0.0):
    """Board point on track space k's arch (d_in mm from the tile centre toward the board centre)."""
    cx, cy, ang = track_positions()[k]
    a = math.radians(ang)
    return (cx - d_in * math.sin(a) + d_side * math.cos(a), cy + d_in * math.cos(a) + d_side * math.sin(a), ang)


CORNER_POS = [(M + D / 2, M + D / 2, 0), (M + D / 2, S - M - D / 2, 180),
              (S - M - D / 2, S - M - D / 2, 180), (S - M - D / 2, M + D / 2, 0)]
CARD = (63.0, 88.0)
ZONE = (68.0, 93.0)
ZONE_Y = SEAM - 22.0 - ZONE[1] / 2           # card zones in the lower centre, either side of the title
ZONES = {"MEMORY": (CIN + 12.0 + ZONE[0] / 2, ZONE_Y), "SURPRISE": (S - CIN - 12.0 - ZONE[0] / 2, ZONE_Y)}
EMB = (S / 2, SEAM + 76.0, 62.0)             # centre emblem: (cx, cy, radius), upper half, clear of the seam


def arc_text(s, font, cap, cx, cy, r, top=True, tracking=0.6):
    """Caps set on a circle of radius r (the cap-height centre line): top arc reads left to right with the
    letter feet toward the centre, bottom arc reads left to right upright."""
    ws = [G.text_width(ch, font, cap) if ch != " " else cap * 0.45 for ch in s]
    adv = [w + tracking for w in ws]
    total = sum(adv) - tracking
    out, pos = [], -total / 2
    for ch, w, ad in zip(s, ws, adv):
        mid = pos + w / 2
        pos += ad
        if ch == " ":
            continue
        g = G.text(ch, font, cap, 0, 0, "center")
        if top:
            g = affinity.translate(g, 0, r - cap / 2)
            g = affinity.rotate(g, -math.degrees(mid / r), origin=(0, 0))
        else:
            g = affinity.translate(g, 0, -r - cap / 2)
            g = affinity.rotate(g, math.degrees(mid / r), origin=(0, 0))
        out.append(affinity.translate(g, cx, cy))
    return unary_union(out)


def emblem(family):
    """The board's focal point: a navy seal, the family name and EVERY SPACE A MEMORY set round it, a big
    Fraunces initial under a little ochre roofline in the middle."""
    cx, cy, r = EMB
    it = [(2, C["navy"], G.circle(cx, cy, r, 160)),
          (3, C["ochre"], G.ring(G.circle(cx, cy, r - 3.2, 160), G.circle(cx, cy, r - 4.4, 160))),
          (3, C["ochre"], G.ring(G.circle(cx, cy, r - 17.0, 160), G.circle(cx, cy, r - 17.9, 160)))]
    rt = r - 10.6
    it.append((4, C["cream"], arc_text(f"THE {family} FAMILY", "engrave_sans", 4.6, cx, cy, rt, True, 1.1)))
    it.append((4, C["cream"], arc_text("EVERY SPACE A MEMORY", "engrave_sans", 4.6, cx, cy, rt, False, 1.1)))
    for sx in (-1, 1):
        it.append((4, C["ochre"], affinity.rotate(G.rect(2.6, 2.6, cx + sx * rt - 1.3, cy - 1.3), 45,
                                                  origin=(cx + sx * rt, cy))))
    ini = G.text(family[:1], "display", 30.0, cx, cy - 17.0, "center")
    it.append((5, C["cream"], ini))
    roof = stroke([(cx - 15.0, cy + 18.0), (cx, cy + 27.0), (cx + 15.0, cy + 18.0)], 2.2)
    it.append((5, C["ochre"], roof))
    return it


def zone(kind, cx, cy):
    col, ic, title = {"MEMORY": ("terra", "polaroid", "MEMORY LANE"), "SURPRISE": ("sage", "burst", "SURPRISE!")}[kind]
    g = G.rrect(ZONE[0], ZONE[1], 4.0, cx - ZONE[0] / 2, cy - ZONE[1] / 2)
    return [(2, C[col], G.ring(g, g.buffer(-1.0))),
            (3, C[col], icon(ic, cx, cy + 6.0, 22.0)),
            (4, C["ink"], G.text(title, "engrave_sans", 4.0, cx, cy - ZONE[1] / 2 - 9.0, "center", 1.0, ZONE[0] + 6))]


def board_print(family=FAMILY, spaces=SPACES):
    ink = Ink()
    fits = []
    # ground: navy edge band, cream field, one ochre pinstripe, navy track ring (it shows as the tile keylines)
    ink.add(0, C["navy"], G.rrect(S, S, 6.0))
    ink.add(1, C["cream"], G.rrect(S - 10, S - 10, 3.0, 5, 5))
    ink.add(1, C["ochre"], G.ring(G.rrect(S - 15, S - 15, 2.0, 7.5, 7.5), G.rrect(S - 16.2, S - 16.2, 1.6, 8.1, 8.1)))
    ink.add(1, C["navy"], box(M, M, S - M, S - M).difference(box(CIN + 0.6, CIN + 0.6, S - CIN - 0.6, S - CIN - 0.6)))
    # centre: emblem (upper half), title (lower half, read from START), the two card zones either side
    ink.extend(emblem(family))
    ty = SEAM - 30.0
    ink.add(6, C["navy"], G.text("THE", "engrave_sans", 4.4, S / 2, ty + 20.0, "center", 2.2))
    t1, f1 = R.fit_text(family.title(), "display", 15.0, S / 2, ty, 118.0, tracking=0.4)
    ink.add(6, C["navy"], t1)
    ink.add(6, C["terra"], G.text("FAMILY GAME", "engrave_sans", 4.4, S / 2, ty - 13.0, "center", 2.2))
    ink.add(6, C["ochre"], G.rect(28.0, 1.0, S / 2 - 14.0, ty - 20.0))
    fits.append(f1)
    for kind, (zx, zy) in ZONES.items():
        ink.extend(zone(kind, zx, zy))
    # track
    pos = track_positions()
    for k, (cx, cy, ang) in enumerate(pos):
        sp = TRACK[k]
        if isinstance(sp, int):
            items, fit = prop_tile(SW, D, spaces[sp], PRICES[sp], GROUPS[sp], ICONS[sp])
            fits.append(fit)
        else:
            items = special_tile(SW, D, sp)
        ink.extend(tf(items, ang, cx, cy, SW, D))
    for kind, (cx, cy, ang) in zip(CORNERS, CORNER_POS):
        ink.extend(tf(corner_tile(kind), ang, cx, cy, D, D))
    return ink.layers(), min(fits)


# ------------------------------------------------------------------ board halves (puzzle seam)
def knob(x, d):
    neck = box(x - KNOB_NECK / 2, SEAM - 0.5 * d if d > 0 else SEAM - 7.5, x + KNOB_NECK / 2,
               SEAM + 7.5 if d > 0 else SEAM + 0.5)
    head = G.circle(x, SEAM + d * KNOB_C, KNOB_R, 48)
    return unary_union([neck, head])


def board_halves():
    full = G.rrect(S, S, 6.0)
    ups = unary_union([knob(x, d) for x, d in KNOBS if d > 0])
    dns = unary_union([knob(x, d) for x, d in KNOBS if d < 0])
    lower = full.intersection(box(0, 0, S, SEAM)).union(ups).difference(dns)
    upper = full.intersection(box(0, SEAM, S, S)).union(dns).difference(ups)
    return lower.buffer(0), upper.buffer(0)


# ------------------------------------------------------------------ tray
WELL = (54.0, 104.0)
CWELL = (67.0, 93.0)
WALL, FRONT, BACK = 6.0, 17.0, 15.0
DENOMS = ["$10", "$20", "$50", "$100", "$500"]
TW = 5 * WELL[0] + CWELL[0] + 7 * WALL
TD = FRONT + WELL[1] + BACK


def tray_wells():
    out, x = [], WALL
    for i in range(5):
        out.append((G.rrect(WELL[0], WELL[1], 3.0, x, FRONT), x + WELL[0] / 2, DENOMS[i]))
        x += WELL[0] + WALL
    out.append((G.rrect(CWELL[0], CWELL[1], 3.0, x, FRONT + WELL[1] - CWELL[1]), x + CWELL[0] / 2, "DEEDS"))
    return out


def tray_parts(family=FAMILY, x0=0.0, y0=0.0):
    outer = G.rrect(TW, TD, 6.0)
    wells = tray_wells()
    frame = outer.difference(unary_union([w for w, _, _ in wells]))
    eng = []
    for _, cx, lab in wells:
        g, _ = HM.bold_text(lab, "engrave_sans", 6.0, cx, FRONT + WELL[1] + 4.0, tracking=0.4)
        eng.append(g)
    title, _ = HM.bold_text(f"{family} FAMILY BANK", "engrave_sans", 6.4, TW / 2, 5.2, max_w=TW - 40, tracking=0.9)
    eng.append(title)
    eng = unary_union(eng)
    base = Part("tray_base", "birch_3", outer, poses=[Pose((x0, y0, 0.0))],
                note="Bank tray floor. The well layer is glued on top, outlines flush.")
    top = Part("tray_wells", "birch_3", frame, engrave=eng, poses=[Pose((x0, y0, t3))],
               note=f"Bank tray well layer: 5 money wells + DEEDS card well; engraved labels and "
                    f"\"{family} FAMILY BANK\" on the front rail. Glue onto the tray floor.")
    return [base, top], wells


# ------------------------------------------------------------------ paper goods (render stand-ins + art)
def bill_art(den, col, family):
    w, h = 50.0, 100.0
    frame = G.rrect(w - 5, h - 5, 2.0, 2.5, 2.5).difference(G.rrect(w - 6.2, h - 6.2, 1.5, 3.1, 3.1))
    it = [(G.rect(w, h), C["paper"]), (frame, col), (G.rect(w - 14, h - 26, 7, 13), col)]
    txt = affinity.rotate(G.text(den, "display", 12.0, w / 2, h / 2 - 6.0, "center"), 90, origin=(w / 2, h / 2))
    it.append((txt, C["paper"]))
    for y in (7.0, h - 7.0):
        it.append((affinity.rotate(G.text(den, "engrave_sans", 3.6, w / 2, y - 1.8, "center", 0.5), 90,
                                   origin=(w / 2, y)), col))
    fam = affinity.rotate(G.text(f"THE {family} FAMILY BANK", "engrave_sans", 2.4, w / 2 + 15.5, h / 2 - 1.2,
                                 "center", 0.6), 90, origin=(w / 2 + 15.5, h / 2))
    it.append((fam, C["paper"]))
    return it


def card_back(title, ic, col):
    w, h = CARD
    it = [(G.rect(w, h), C[col]), (G.rrect(w - 6, h - 6, 3.0, 3, 3).difference(G.rrect(w - 7.2, h - 7.2, 2.4, 3.6, 3.6)),
                                   C["cream"]),
          (icon(ic, w / 2, h / 2 + 8, 26.0), C["cream"])]
    it.append((G.text(title, "engrave_sans", 5.0, w / 2, 20.0, "center", 1.2, w - 14), C["cream"]))
    return it


def deed_back():
    w, h = CARD
    return [(G.rect(w, h), C["navy"]), (G.rrect(w - 6, h - 6, 3.0, 3, 3).difference(G.rrect(w - 7.2, h - 7.2, 2.4, 3.6, 3.6)),
                                        C["ochre"]),
            (icon("house", w / 2, h / 2 + 8, 22.0), C["ochre"]),
            (G.text("Deed", "display", 9.0, w / 2, 19.0, "center"), C["cream"])]


def die_face(n, s=15.0):
    pts = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)],
           4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)],
           6: [(-1, -1), (1, 1), (-1, 1), (1, -1), (-1, 0), (1, 0)]}[n]
    pips = unary_union([G.circle(s / 2 + a * s * 0.27, s / 2 + b * s * 0.27, s * 0.09, 20) for a, b in pts])
    return [(G.rect(s, s), (244, 239, 228)), (pips, C["terra"] if n == 1 else C["navy"])]


# ------------------------------------------------------------------ houses
def house_shape():
    return Polygon([(-8.0, 0.0), (8.0, 0.0), (8.0, 9.0), (9.6, 9.0), (0.0, 17.0), (-9.6, 9.0), (-8.0, 9.0)])


def house_print():
    g = house_shape()
    roof = g.intersection(box(-20, 8.6, 20, 30))
    return [(g, C["cream"]), (roof, C["terra"]), (G.rrect(4.4, 6.2, 1.0, -2.2, 0.0), C["navy"])]


# ------------------------------------------------------------------ poses
def upright_rz(cx, cy, z, rz, t):
    """Upright part (local x centred on 0, local y = height) whose mid-thickness plane passes through
    (cx, cy), turned rz degrees about Z (rz = 0 faces -Y)."""
    a = math.radians(rz)
    return Pose((cx - t / 2 * math.sin(a), cy + t / 2 * math.cos(a), z), (90, 0, rz))


def board_xy(bx, by):
    return bx - S / 2, by


# ------------------------------------------------------------------ product
def build(family=FAMILY, spaces=SPACES, tokens=TOKENS, render=True):
    assert len(spaces) == 18, "SPACES needs 18 names"
    layers, fit = board_print(family, spaces)
    lower, upper = board_halves()
    bx0 = -S / 2
    parts = []
    for nm, g, txt in (("board_lower_half", lower, "lower (START side; knob on the left)"),
                       ("board_upper_half", upper, "upper (knob on the right)")):
        if render:
            fixkit_post.uv_print(SLUG, nm, g, layers, bg=C["cream"], tex_px_mm=5.0)
        parts.append(Part(nm, BOARD_MAT, g, photo=g.buffer(-0.01), poses=[Pose((bx0, 0.0, 0.0))],
                          note=f"Game board, {txt} half: birch 3 mm, UV colour printed full bleed on the top face "
                               f"(uv_print/{nm}_600dpi.png; print first, then cut on the same registration). "
                               "The two halves lock on the 2 puzzle knobs of the seam."))
    # tray, in front of the board
    tx0, ty0 = -TW / 2 + 40.0, -TD - 22.0
    tparts, wells = tray_parts(family, tx0, ty0)
    parts += tparts
    # tokens + feet (on board spaces)
    pos = track_positions()
    spots = {"dog": (CORNER_POS[0][0] + 2, CORNER_POS[0][1] + 17, -12), "minivan": lot(16, 13.0),
             "cactus": lot(20, 13.0), "guitar": lot(2, 13.0), "cat": lot(14, 13.0), "heart": lot(22, 13.0)}
    spots = {k: (v[0], v[1], v[2] + (6 if k != "dog" else 0)) for k, v in spots.items()}
    tt = T(TOKEN_MAT)
    foot = G.rrect(FOOT[0], FOOT[1], FOOT[1] / 2 - 0.01, -FOOT[0] / 2, -FOOT[1] / 2)
    foot = foot.difference(box(-(TAB_W + model.SLOT_CLEARANCE) / 2, -(tt + model.SLOT_CLEARANCE) / 2,
                               (TAB_W + model.SLOT_CLEARANCE) / 2, (tt + model.SLOT_CLEARANCE) / 2))
    foot_poses = []
    for k in tokens:
        bxk, byk, rz = spots[k]
        x, y = board_xy(bxk, byk)
        foot_poses.append(Pose((x, y, t3), (0, 0, rz)))
        parts.append(Part(f"token_{k}", TOKEN_COLOUR[k], token_shape(k),
                          poses=[upright_rz(x, y, t3 + t6, rz, T(TOKEN_COLOUR[k]))],
                          note=f"Player token ({k}), {model.MATERIALS[TOKEN_COLOUR[k]]['label']}. The tab pushes "
                               "down into the slot of a birch foot."))
    parts.append(Part("token_foot", "birch_6", foot, poses=foot_poses,
                      note=f"Token foot (4): the walnut token's 10 mm tab is a snug push fit in the {tt + model.SLOT_CLEARANCE:.2f} mm slot."))
    # houses: 12 in the kit, 5 shown on the board
    hp = [lot(15, 16.0, -11.0), lot(15, 16.0, 11.0), lot(13, 16.0), lot(5, 16.0), lot(4, 16.0)]
    hposes = []
    for cx, cy, ang in hp:
        x, y = board_xy(cx, cy)
        hposes.append(upright_rz(x, y, t3, ang, t6))
    if render:
        fixkit_post.uv_print(SLUG, "house_marker", house_shape(), house_print(), bg=C["cream"], tex_px_mm=12.0)
    parts.append(Part("house_marker", HOUSE_MAT, house_shape(), photo=house_shape().buffer(-0.01), poses=hposes,
                      count=12,
                      note="House marker (12): birch 6 mm, UV printed on the front face (terracotta roof, navy door); "
                           "the same fixed layout in every kit, so it is printed in batches."))
    comps = paper_components(family, tx0, ty0, wells, render)
    return parts, comps, fit


def paper_components(family, tx0, ty0, wells, render=True):
    comps = []
    bill_cols = [C["sage"], C["ochre"], C["terra"], C["slate"], C["navy"]]
    for (_, cx, lab), col in zip(wells[:5], bill_cols):
        nm = f"paper_bill_{lab[1:]}"
        if render:
            fixkit_post.uv_print(SLUG, nm, G.rect(50, 100), bill_art(lab, col, family), bg=C["paper"], tex_px_mm=8.0)
        comps.append(Component(nm, "box", (50.0, 100.0, 3.2), "paper",
                               [Pose((tx0 + cx - 25.0, ty0 + FRONT + 2.0, t3 + 0.1), (0, 0, 0))]))
    _, dcx, _ = wells[5]
    if render:
        fixkit_post.uv_print(SLUG, "paper_deed_cards", G.rect(*CARD), deed_back(), bg=C["navy"], tex_px_mm=8.0)
    comps.append(Component("paper_deed_cards", "box", (CARD[0], CARD[1], 7.0), "paper",
                           [Pose((tx0 + dcx - CARD[0] / 2, ty0 + FRONT + WELL[1] - CWELL[1] + 2.5, t3 + 0.1))]))
    # card decks on the board's card zones
    if render:
        fixkit_post.uv_print(SLUG, "paper_surprise_cards", G.rect(*CARD), card_back("SURPRISE!", "burst", "sage"),
                             bg=C["sage"], tex_px_mm=8.0)
        fixkit_post.uv_print(SLUG, "paper_memory_cards", G.rect(*CARD), card_back("MEMORY LANE", "polaroid", "terra"),
                             bg=C["terra"], tex_px_mm=8.0)
    for kind in ("SURPRISE", "MEMORY"):     # the deck sits on the upper part of its zone; the label below shows
        zx, zy = ZONES[kind]
        x, y = board_xy(zx - CARD[0] / 2, zy + ZONE[1] / 2 - 2.5 - CARD[1])
        comps.append(Component(f"paper_{kind.lower()}_cards", "box", (CARD[0], CARD[1], 9.0), "paper",
                               [Pose((x, y, t3 + 0.05))]))
    # dice
    for n, (bx, by, rz) in zip((5, 3), ((S / 2 - 14, SEAM - 92.0, 14), (S / 2 + 12, SEAM - 100.0, -22))):
        nm = f"die_{n}"
        if render:
            fixkit_post.uv_print(SLUG, nm, G.rect(15, 15), die_face(n), bg=(244, 239, 228), tex_px_mm=16.0)
        x, y = board_xy(bx, by)
        comps.append(Component(nm, "box", (15.0, 15.0, 15.0), "paper", [Pose((x, y, t3), (0, 0, rz))]))
    return comps


PRICE = 329
HW_COST_BASE = dict(paper=14.0, dice=0.8, bags=0.6)   # ESTIMATES, see process_notes
BOX = 7.0
BOARDS_PER_LAYOUT = 4     # Pololu UV bed 24 x 48 in holds 8 board halves = 4 orders' boards


@product
def family_property_game(family=FAMILY, spaces=SPACES, tokens=TOKENS):
    fixkit_post.reset(SLUG)
    parts, comps, fit = build(family, spaces, tokens)
    for p in parts:
        x0, y0, x1, y1 = p.shape.bounds
        a, b = sorted((x1 - x0, y1 - y0))
        if a > 305.0 or b > 508.0:
            raise ValueError(f"{p.name} {x1 - x0:.0f} x {y1 - y0:.0f} mm exceeds the 12 x 20 in sheet")
    import costing
    board_sqft = S * S / 92903.04
    uv_board = board_sqft * costing.UV_SQFT
    house_sqft = 12 * house_shape().area / 92903.04
    uv_house = house_sqft * costing.UV_SQFT + costing.UV_SETUP / 50     # fixed layout, 50 sets per print run
    setup = costing.UV_SETUP * math.ceil(10 / BOARDS_PER_LAYOUT) / 10    # batch of 10 orders = 3 bed layouts
    hw = sum(HW_COST_BASE.values()) + uv_board + setup + uv_house
    n_pieces = sum(p.qty for p in parts)
    summary = (f"Custom family board game: an 18 x 18 in ({S:.0f} mm) UV colour-printed birch board in two "
               f"puzzle-locked halves (each {S:.0f} x {S / 2 + KNOB_C + KNOB_R:.0f} mm), 28 spaces named after the "
               f"family's own places and memories, centre title \"THE {family} FAMILY GAME\"; an engraved birch bank "
               f"tray {TW:.0f} x {TD:.0f} mm; 4 solid walnut tokens ({', '.join(tokens)}) in slotted birch feet; "
               f"12 printed house markers; paper money, cards and two dice.")
    prod = Product(
        SLUG, f"Custom Family Board Game ({family.title()} edition)", PRICE, "game", summary, parts, components=comps,
        camera="top_3q", priority=1,
        hardware=[
            "Paper goods pack (print-on-demand card printer, drop-shipped or sent to the packer): 100 play bills "
            "50 x 100 mm (20 each of $10/$20/$50/$100/$500, printed with the family name), 16 MEMORY LANE + 16 "
            "SURPRISE! cards and 18 deed cards (63 x 88 mm poker size, written per family), 1 rules sheet",
            "2 x 15 mm white dice (stock)",
            "2 x small zip bags (tokens + feet, houses)",
            "Wood glue (Titebond II), about 5 ml, for the bank tray",
            "Kit box ~19.5 x 10.5 x 2 in (both board halves, tray parts, bags and paper goods lie flat)",
        ],
        assembly=[
            "Peel the masking off both board halves and the 4 walnut tokens.",
            "Bank tray: spread a thin layer of wood glue on the bottom of the engraved well layer, lay it on the "
            "tray floor with the outlines flush and weigh it down with books for 30 minutes.",
            "Tokens: push each token's tab straight down into the slot of a birch foot (snug push fit; no glue, "
            "so the tokens pack flat again).",
            "To play: lay the two board halves edge to edge, START at the bottom left, and press the two puzzle "
            "knobs down into their sockets so the halves lock flat.",
            "Put the money in the bank tray by value, the deed cards in the DEEDS well, and the MEMORY LANE and "
            "SURPRISE! decks face down on their zones in the middle of the board.",
            "To pack away: lift one half straight up at the seam, stack the halves face to face with a sheet of "
            "paper between, and the tray, bags and paper goods on top in the box.",
        ],
        sample_text=f"THE {family} FAMILY GAME",
        personalization="FAMILY (surname, up to ~12 letters at full size), SPACES (18 property names in track "
                        "order; up to ~24 characters each, wrapped to 3 lines), TOKENS (4 of: "
                        + ", ".join(TOKEN_LIBRARY) + "; all solid walnut). Card texts are written per "
                        "family for the paper pack. CSV batch: `python kit_family_property_game.py --csv orders.csv`.",
    )
    prod._hw_cost = hw
    prod._max_mm = S
    prod._text_fit = fit
    head = HEAD.format(board_sqft=board_sqft, uv_board=uv_board, setup=setup, uv_house=uv_house,
                       hw=hw, n=n_pieces, fit=fit)
    H.finish(prod, PRICE, head, TOUCH, box=BOX,
             market="custom heirloom family board games on Etsy sell for about $150-350; Andrew's own Demopoli "
                    "is the reference",
             hw_note="(board UV print + its per-order $50 setup, house print share, paper goods pack, dice, bags) ")
    return prod


HEAD = """Round 15 kit, built from the written concept (no concept picture). The price is my guess. Every board is a
one-off print, but Pololu's $50 UV setup is per bed LAYOUT and its 24 x 48 in UV bed holds 8 halves = 4 orders'
boards, so a batch of 10 orders is 3 layouts = $15 setup per board (a single rush order alone carries the full
$50: see the batch-1 row).

**Board, size and shipping.** 18 x 18 in as asked, but in TWO halves of 3 mm birch (457 x 249 mm with the
seam knobs) instead of one 457 mm square: (1) every part stays inside Pololu's 12 x 20 in sheet like every other
kit; (2) the whole game ships flat in a ~19.5 x 10.5 x 2 in box (half the footprint of a 19.5 in square box,
lower dimensional weight, much less chance of a corner crack in transit); (3) it packs away like a real
folding board. The halves lock on a 2-knob puzzle seam cut through the print (one knob each way), so there is
no hinge, tape or glue. The seam runs between two track spaces on each side and between the two title lines,
so no printed text is cut. 3 mm (not 6 mm) birch: half the cut cost and a board that lies flat on a table;
a 6 mm board would add ~$17. Pololu prints the full-bleed art first and cuts on the same registration.

**Print cost.** Board print {board_sqft:.2f} sq ft x $15 = ${uv_board:.2f} + ${setup:.2f} setup share per board. Houses:
one fixed 12-house layout, printed in runs of 50 sets (${uv_house:.2f} a kit). Hardware/paper/print line in the
table below: ${hw:.2f}.

**Vendor split.** Pololu: both printed board halves, the printed houses, the birch bank tray (2 x 3 mm, engraved)
and the 4 token feet: all birch/UV work, which only Pololu does. Ponoko: the 4 tokens in solid walnut 3.2 mm (polish
pass: walnut reads as an heirloom game piece; the bright red/green/yellow acrylic read as a toy). The token parts are
tiny, so a batch of 10-20 kits' tokens on one Ponoko walnut sheet keeps the Ponoko minimum low; costed at the
walnut_3 estimate rate. Paper goods: any print-on-demand card printer (poker-size
custom decks + play money sheets), ESTIMATE $14 a set. The dog, minivan, cactus and guitar are my own spline
silhouettes (Codex was out of credits); every icon on the board is drawn geometry, not font glyphs.

**Trade dress.** No real game names, no "-opoly", no copied layout: 28 spaces (not 40), corners are START /
NAP TIME / BIRTHDAY / ROAD TRIP, each space is a cream tile with a coloured arch at its inner end (no
colour bar), and the cards are MEMORY LANE and SURPRISE!.

**Polish pass (2026-10-31).** Andrew liked the idea, not the look. Palette cut to the house muted set (navy,
cream, terracotta, ochre, sage + a slate for the 4th group); fonts Fraunces (hero, corners, bills), Josefin (tracked
caps: prices, seal, labels, tray) and Outfit (space names) replace Georgia/Arial; sunburst, ribbon, sparkle stars and
the desert skyline removed; a navy seal is the single focal point; houses and tokens stand on the arch lots so no
label is covered (a house used to sit on GRANDMA ROSA'S KITCHEN); walnut tokens; muted bills and card backs.

**Cost pass:** first draft (birch 6 well layer, stars on the tray, $50 setup per board) was 39.5% at $349.
Cut first: the tray's well layer went 6 -> 3 mm (cut cost $0.25 -> $0.15/in, -$12; 3 mm wells still hold 30 bills
each), the tray stars went, the kit box is a $7 flat mailer box; then the shared-layout setup. Price $329.

**Test cut:** one board-half seam pair (knob fit with the kerf; should be a press fit that lifts apart), one
token in a foot (10 mm tab in the 3.15 mm slot), one house standing on the board. Smallest name-text scale on
the board: {fit:.2f} (1.00 = full 4.6 mm caps). {n} laser pieces.
"""

TOUCH = [
    ("Write the family's 18 space names, card texts and token choice into the CSV", "Andrew (from the order form)",
     "`python kit_family_property_game.py --csv orders.csv` writes the board print + cut files per order; an order "
     "form that writes the CSV removes this step"),
    ("UV print + cut the board halves; cut + engrave the tray; cut the feet; print + cut houses (batch)",
     "Pololu", "One print layout per order ($50 setup) + the fixed house layout"),
    ("Cut the 4 walnut tokens", "Ponoko", "Batch several orders per sheet"),
    ("Print money, cards, deeds and rules", "Print-on-demand card printer", "Per-order card text; drop-shipped to the packer"),
    ("Pack board halves, tray, tokens, houses, dice, paper goods; ship", "Pololu (or a packer)",
     "Three parcels meet in one box: still an Andrew/packer step. Idea: have Ponoko ship tokens and the card printer "
     "ship paper goods to Pololu, who packs"),
    ("Glue the tray, push tokens into feet", "Customer", "About 10 minutes + 30 min glue"),
]


# ------------------------------------------------------------------ CSV batch
def _batch(csv_path, name=None):
    from export import _place  # noqa: F401  (R.write_part_files uses it)
    name = name or R.tag(os.path.splitext(os.path.basename(csv_path))[0])
    out_root = os.path.join(R.PROD_DIR, SLUG, "batch", name)
    os.makedirs(out_root, exist_ok=True)
    man = []
    for i, r in enumerate(R.read_csv(csv_path), 1):
        fam = (r.get("family") or "").strip().upper()
        rec = {"row": i, "order": "", "family": fam, "text_scale": "", "status": ""}
        if not fam:
            rec["status"] = "SKIPPED: family required"
            man.append(rec)
            continue
        try:
            spaces = [((r.get(f"space_{k + 1}") or "").strip().upper() or SPACES[k]) for k in range(18)]
            toks = tuple(t.strip().lower() for t in (r.get("tokens") or ";".join(TOKENS)).split(";") if t.strip())
            if len(toks) != 4 or any(t not in TOKEN_LIBRARY for t in toks):
                raise ValueError(f"tokens must be 4 of {', '.join(TOKEN_LIBRARY)}")
            parts, _, fit = build(fam, spaces, toks, render=False)
            layers, _ = board_print(fam, spaces)
        except Exception as e:   # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
            man.append(rec)
            continue
        oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
        od = os.path.join(out_root, f"{oid}_{R.tag(fam)}")
        os.makedirs(od, exist_ok=True)
        for p in parts:
            if p.name.startswith("board_") or p.name == "tray_wells" or p.name.startswith("token_"):
                R.write_part_files(p, od, f"{SLUG}__{p.name}",
                                   f"{SLUG} - {p.name} - {fam} - {model.MATERIALS[p.material]['label']} - qty {p.qty}")
            if p.name.startswith("board_"):
                fixkit_post._paint(p.shape, layers, C["cream"], 600 / 25.4, os.path.join(od, f"{p.name}_UVPRINT_600dpi.png"))
        rec.update(order=os.path.basename(od), text_scale=f"{fit:.2f}",
                   status="OK" if fit >= 0.7 else "CHECK: long space name shrunk, review the print PNG")
        man.append(rec)
    import csv
    with open(os.path.join(out_root, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["row", "order", "family", "text_scale", "status"])
        w.writeheader()
        w.writerows(man)
        f.write("\n# Each order folder: 2 printed board halves (cut DXF/SVG + 600 dpi UV PNG), the engraved tray "
                "well layer, the 4 token parts. Shared every kit: tray_base, token_foot, house_marker (see the main "
                "production folder).\n")
    for m in man:
        print(f"{m['status'][:5]:6} {m['order'] or '-':40} {m['family']}")
    print("->", out_root)
    return man


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Family board game: per-order print + cut files")
    ap.add_argument("--csv", required=True, help="columns family, tokens, space_1..space_18 [, order_id]")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    m = _batch(a.csv, a.name)
    sys.exit(0 if all(x["order"] for x in m) else 1)
