r"""Kit: New Year countdown clock sign (concept round8 #76, `76-new-year.png`).

A layered walnut clock face with gold mirror acrylic tick inlays and layered gold/walnut hands at
about 11:59, a big gold mirror "2027" on a walnut backer, six laser-cut firework bursts in clear and
gold acrylic fanning out from behind the clock, and a walnut base with an engraved birch
plaque "HAPPY NEW YEAR — THE PATELS".
FIX 2026-10-29 (audit 2 #74): maple -> birch, base 3 rings -> 1, plaque border hairline dropped, all one
vendor (Ponoko), year insert sold as a yearly add-on. Old module: _replaced/kit_new_year_sign_pre_fix.py.

Customer parameters (change, then `python run_kits.py new-year-sign`):
  YEAR      the headline (any 4 characters fit; it is scaled to a fixed 200 mm max width)
  GREETING  the plaque text

The year is also easy to change PHYSICALLY: the year insert (walnut backer + gold digits) stands in
two fixed slots in the base and is not glued, and its tabs and bottom bar are the same for every
year. Next December a customer can buy a "2028 insert" (2 parts, one small sheet each) and swap it.

Hands: they turn. Both hands ride on one M5 brass round-head bolt with a brass knurled thumb nut at
the back; nylon washers sit under each hand. Tighten the thumb nut to lock them at 11:59, loosen it
to swing them to 12:00 at midnight for photos. Not a quartz movement on purpose: a running clock
would show the wrong time 23 hours a day and lose the 11:59 look, and it adds a battery and an 8 mm
bushing that does not fit this 28 mm thick stack. Not glued either: glued hands cannot do the
midnight reveal and would be a glue step on the most visible part.

Stack, world mm (x right, z up, front = -y, table z = 0). Each upright part's back face at y_back:
  back panel walnut 6.4      [-6.4,  0.0]  circle R108 + burst lobes + riser + lower-right lug
  face spacer walnut 6.4     [-12.8, -6.4] disc R104 (bursts butt against it -> no rotation)
  bursts clear 3.0           [-9.4,  -6.4] \ each burst: one M4 brass dome screw through its hub
  bursts gold  3.0           [-12.4, -9.4] / and a back-panel lobe, acorn nut behind
  face disc walnut 3.2       [-16.0, -12.8] R97.8, 12 tick slots (gold ticks press in, flush)
  rim ring birch 3.0         [-15.8, -12.8] R98-105 (the light band round the face)
  hands (walnut + gold each) [-30.4, -17.0] on the M5 bolt
  year backer walnut 6.4     [-22.9, -16.5] stands in 2 base slots
  year digits gold 3.0       [-25.9, -22.9] glued on with clear mounting tape
  plaque walnut 3.2 + birch  [-33.2, -27.0] glued to the base front
"""
import math

from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import flat, upright
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "new-year-sign"

# ------------------------------------------------------------------ customer parameters
YEAR = "2027"
GREETING = "HAPPY NEW YEAR — THE PATELS"

T6, T3, TA = 6.4, 3.2, 3.0
SC = SLOT_CLEARANCE
SHEET = (305.0, 508.0)
M4_HOLE = 4.4
M5_HOLE = 5.3

# ------------------------------------------------------------------ layout
ZB = 3 * T6                 # 19.2 (FIX 2026-10-29: base = bottom + 1 hollow ring + top, was 3 rings)
ZC = 217.0                  # clock centre height
R_BACK = 108.0              # back panel disc
R_SP = 104.0                # face spacer disc
R_FACE = 97.8               # walnut face disc
R_RIM_IN, R_RIM_OUT = 98.0, 105.0
R_SCREW = 116.0             # burst hub centres sit just outside the rim
TICK_R0, TICK_R1, TICK_W = 74.0, 90.0, 4.0
HAND_MIN_DEG = 6.0          # minute hand 6 deg left of XII  -> :59
HAND_HR_DEG = 15.0          # hour hand as in the concept picture (a true 11:59 would be 0.5 deg)

# y layers (back faces)
Y_BACK = 0.0
Y_SP = -T6
Y_CLEAR = -T6
Y_GOLD = -T6 - TA
Y_FACE = -2 * T6
Y_FACE_FRONT = Y_FACE - T3                # -16.0
Y_YEAR = -16.5
Y_DIGIT = Y_YEAR - T6                     # -22.9
Y_BASE_FRONT = -27.0
Y_PLQ_FRONT = Y_BASE_FRONT - T3           # -30.2

# base footprint
BX = 160.0                                # rings/top half width
BY0, BY1 = Y_BASE_FRONT, 55.0
BOT_X, BOT_Y0, BOT_Y1 = 170.0, -40.0, 62.0

# back panel tabs into the base top (x ranges) and year-insert tabs (fixed for every year)
BACK_TABS = [(-115.0, -80.0), (-25.0, 25.0), (80.0, 115.0)]
YEAR_TABS = [(-80.0, -50.0), (50.0, 80.0)]
YEAR_BAR = (-104.0, 104.0, ZB, ZB + 24.0)      # hidden behind the plaque
YEAR_BASELINE = ZB + 18.0
YEAR_CAP = 74.0
YEAR_MAX_W = 200.0
YEAR_REVEAL = 3.5

# gussets behind the back panel
GX = 85.0                 # inner face x of the right gusset (left one mirrored)
GUS_D, GUS_H = 50.0, 92.0
GUS_TAB_BASE = (14.0, 36.0)
GUS_TAB_BACK = (30.0, 80.0)

# firework bursts: name, (cx, cz), petal length, clear petals, star trails
def _rim(a):
    return (R_SCREW * math.cos(math.radians(a)), ZC + R_SCREW * math.sin(math.radians(a)))


BURSTS = [
    ("burst_a", _rim(122), 108.0, 12),
    ("burst_b", _rim(60), 104.0, 12),
    ("burst_c", _rim(12), 84.0, 10),
    ("burst_d", _rim(168), 84.0, 10),
    ("burst_f", _rim(210), 70.0, 9),
    ("burst_e", (146.0, 84.0), 76.0, 10),     # lower right, on the back panel lug
]
FLOOR_Z = ZB + 3.0
CLEAR_LEN = (1.0, 0.78, 0.92, 0.72)     # varied petal lengths read as a burst, not a flower
GOLD_LEN = (0.90, 0.70, 0.82)


# ------------------------------------------------------------------ helpers
def _halfplane(ci, cj, gap=1.2, K=2000.0):
    """Region closer to ci than cj, pulled back gap/2 from the bisector."""
    (x1, y1), (x2, y2) = ci, cj
    d = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    vx, vy = -uy, ux
    mx, my = (x1 + x2) / 2 - ux * gap / 2, (y1 + y2) / 2 - uy * gap / 2
    return Polygon([(mx + vx * K, my + vy * K), (mx - vx * K, my - vy * K),
                    (mx - vx * K - ux * K, my - vy * K - uy * K), (mx + vx * K - ux * K, my + vy * K - uy * K)])


def _teardrop(cx, cy, ang, r0, L, w):
    """Petal from r0 (narrow, inside the hub) to L (round tip), max width w."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    rb = max(L - w / 2, r0 + 1)
    p = unary_union([Point(cx + ux * r0, cy + uy * r0).buffer(2.2, quad_segs=8),
                     Point(cx + ux * rb, cy + uy * rb).buffer(w / 2, quad_segs=16)]).convex_hull
    return p


def _trail(cx, cy, ang, r_star, star_r):
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    stem = G.line_rect(cx + ux * 6, cy + uy * 6, cx + ux * (r_star - star_r * 0.3), cy + uy * (r_star - star_r * 0.3), 2.8)
    st = G.star(cx + ux * r_star, cy + uy * r_star, star_r, star_r * 0.48, rot=ang)
    return unary_union([stem, st])


def _fit(make, allowed, scales=(1.0, 0.88, 0.76, 0.64, 0.52)):
    for s in scales:
        g = make(s)
        if g.within(allowed):
            return g
    return None


def _keep_hub(geom, cx, cy):
    hub = Point(cx, cy)
    for p in G.polys(geom):
        if p.buffer(0.01).contains(hub):
            return p
    raise AssertionError("burst lost its hub")


def burst_shapes(i):
    """(clear, gold) outlines of burst i in world x/z."""
    name, (cx, cy), L, n = BURSTS[i]
    cell = box(-1000, FLOOR_Z, 1000, 1000)
    for j, (_, cj, _, _) in enumerate(BURSTS):
        if j != i:
            cell = cell.intersection(_halfplane((cx, cy), cj))
    allowed = cell
    # point petal 0 straight away from the clock centre
    base = math.degrees(math.atan2(cy - ZC, cx))
    pitch = 360.0 / n
    hub = Point(cx, cy).buffer(10.0, quad_segs=24)
    clear, gold = [hub], [hub]
    for k in range(n):
        a = base + k * pitch
        p = _fit(lambda s: _teardrop(cx, cy, a, 4.0, L * s * CLEAR_LEN[k % 4], 0.18 * L * s), allowed)
        if p is not None:
            clear.append(p)
        b = a + pitch / 2
        q = _fit(lambda s: _teardrop(cx, cy, b, 4.0, L * s * GOLD_LEN[k % 3], 0.14 * L * s), allowed)
        if q is not None:
            gold.append(q)
    # star trails: gold stars over every third clear petal, clear stars between
    for k in range(1, n, 3):
        a = base + k * pitch + pitch * 0.18
        t = _fit(lambda s: _trail(cx, cy, a, 1.06 * L * s, 7.0 * max(s, 0.8)), allowed)
        if t is not None:
            gold.append(t)
    for k in range(2, n, 4):
        a = base + k * pitch + pitch * 0.5
        t = _fit(lambda s: _trail(cx, cy, a, 0.98 * L * s, 6.0 * max(s, 0.8)), allowed)
        if t is not None:
            clear.append(t)
    out = []
    keepout = Point(0, ZC).buffer(R_SP + 0.6, quad_segs=96)
    hole = Point(cx, cy).buffer(M4_HOLE / 2, quad_segs=16)
    for g in (clear, gold):
        g = unary_union(g).buffer(0.6, quad_segs=6).buffer(-0.6, quad_segs=6)
        g = g.difference(keepout)
        g = _keep_hub(g, cx, cy)
        # drop slivers left by the keep-out clip, then the screw hole
        g = g.buffer(-1.0, quad_segs=6).buffer(1.0, quad_segs=6)
        g = _keep_hub(g, cx, cy).intersection(allowed.buffer(0.01)).difference(keepout)
        g = _keep_hub(g, cx, cy)
        out.append(g.difference(hole))
    return out


def year_geometry(year):
    """Gold digits (list of (char, polygon)) and the walnut backer outline."""
    g = G.text(year, "serif_book_bold", YEAR_CAP, 0.0, YEAR_BASELINE, "center", 2.0, max_w=YEAR_MAX_W)
    glyphs = sorted(G.polys(g), key=lambda p: p.bounds[0])
    chars = [c for c in year if not c.isspace()]
    assert len(glyphs) == len(chars), f"'{year}': expected one outline per character, got {len(glyphs)}"
    x0, x1, z0, z1 = YEAR_BAR
    bar = G.rrect(x1 - x0, z1 - z0, 3.0, x0, z0)
    tabs = unary_union([box(a, ZB - T6, b, ZB + 0.5) for a, b in YEAR_TABS])
    backer = unary_union([g.buffer(YEAR_REVEAL, quad_segs=12), bar])
    backer = G.drop_small_holes(backer.buffer(1.5, quad_segs=8).buffer(-1.5, quad_segs=8), 400.0)
    backer = unary_union([backer, tabs])
    assert backer.geom_type == "Polygon", "year backer must be one piece"
    return list(zip(chars, glyphs)), backer


def hand_shape(kind):
    """Gold hand outline pointing at XII, pivot at the origin (with the bolt hole)."""
    if kind == "minute":
        blade = Polygon([(-2.6, -16), (2.6, -16), (2.6, 60), (5.2, 69), (0, 86), (-5.2, 69), (-2.6, 60)])
        g = unary_union([blade, Point(0, 0).buffer(7.0, quad_segs=24), Point(0, -16).buffer(4.5, quad_segs=16)])
    else:
        blade = Polygon([(-3.6, -12), (3.6, -12), (3.6, 30), (7.5, 41), (0, 58), (-7.5, 41), (-3.6, 30)])
        g = unary_union([blade, Point(0, 0).buffer(8.0, quad_segs=24), Point(0, -12).buffer(5.5, quad_segs=16)])
    return g


def _hole():
    return Point(0, 0).buffer(M5_HOLE / 2, quad_segs=24)


# ------------------------------------------------------------------ product
def build(year=YEAR, greeting=GREETING):
    parts, comps = [], []

    # ---------------- base: bottom, 3 hollow rings, top with slots
    bottom = G.rrect(2 * BOT_X, BOT_Y1 - BOT_Y0, 6.0, -BOT_X, BOT_Y0)
    foot = G.rrect(2 * BX, BY1 - BY0, 4.0, -BX, BY0)
    ringb = foot.difference(G.rrect(2 * BX - 40, BY1 - BY0 - 36, 4.0, -BX + 20, BY0 + 18))
    sl = [box(a - SC / 2, Y_BACK - T6 - SC / 2, b + SC / 2, Y_BACK + SC / 2) for a, b in BACK_TABS]
    sl += [box(a - SC / 2, Y_YEAR - T6 - SC / 2, b + SC / 2, Y_YEAR + SC / 2) for a, b in YEAR_TABS]
    for x0 in (GX, -GX - T6):
        sl.append(box(x0 - SC / 2, GUS_TAB_BASE[0] - SC / 2, x0 + T6 + SC / 2, GUS_TAB_BASE[1] + SC / 2))
    topb = foot.difference(unary_union(sl))
    parts.append(Part("base_bottom", "walnut_6", bottom, poses=[flat(0, 0, 0)],
                      note="Extends 13 mm in front of the plaque"))
    parts.append(Part("base_ring", "walnut_6", ringb, poses=[flat(0, 0, T6)],
                      note="One hollow layer; small parts nest in the centre cut-out"))
    parts.append(Part("base_top", "walnut_6", topb, poses=[flat(0, 0, 2 * T6)],
                      note="Slots: back panel (rear row), year insert (front row), two gussets"))

    # ---------------- plaque (engraved front face = top face as cut)
    PW, PH = 300.0, 35.2          # FIX: 12.8 mm lower with the lower base (same overlap with the year)
    plq_back = G.rrect(PW, PH, 3.0, -PW / 2, T6)
    parts.append(Part("plaque_back", "walnut_3", plq_back, poses=[upright(0, Y_BASE_FRONT, 0)],
                      note="Glue to the front edges of the base rings, standing on the base bottom"))
    FW, FH = 288.0, 27.2
    fz0 = T6 + (PH - FH) / 2
    plq = G.rrect(FW, FH, 2.0, -FW / 2, fz0)
    txt = G.text(greeting, "humanist", 9.0, 0.0, fz0 + FH / 2 - 4.5, "center", 1.6, max_w=FW - 30)
    eng = txt          # FIX: the 0.7 mm hairline border is gone (below the 2 mm stroke rule, ~$4 of engraving)
    for s in (-1, 1):   # two little engraved stars either side of the text (own geometry, not glyphs)
        eng = unary_union([eng, G.star(s * (FW / 2 - 10.0), fz0 + FH / 2, 3.6, 1.6)])
    assert eng.within(plq.buffer(-0.5)), "plaque engraving too close to the edge"
    parts.append(Part("plaque_front", "birch_3", plq, engrave=eng, poses=[upright(0, Y_PLQ_FRONT, 0)],
                      note="Engraved on the front (top) face; glue centred on the walnut plaque back"))

    # ---------------- back panel
    centres = [c for _, c, _, _ in BURSTS]
    lobes = [Point(*c).buffer(13.0, quad_segs=24) for c in centres[:-1]]
    ex, ez = centres[-1]
    lug = unary_union([Point(ex, ez).buffer(13.0, quad_segs=24), box(115.0, ez - 12.0, ex, ez + 12.0)])
    riser = box(-125.0, ZB, 125.0, ZB + 98.0)
    disc = Point(0, ZC).buffer(R_BACK, quad_segs=128)
    back = unary_union([disc, riser, lug] + lobes).buffer(3.0, quad_segs=8).buffer(-3.0, quad_segs=8)
    back = back.intersection(box(-1000, ZB, 1000, 1000))
    back = unary_union([back] + [box(a, ZB - T6, b, ZB + 0.5) for a, b in BACK_TABS])
    holes = [Point(*c).buffer(M4_HOLE / 2, quad_segs=16) for c in centres]
    holes.append(Point(0, ZC).buffer(M5_HOLE / 2, quad_segs=24))
    for x0 in (GX, -GX - T6):
        holes.append(box(x0 - SC / 2, ZB + GUS_TAB_BACK[0] - SC / 2, x0 + T6 + SC / 2, ZB + GUS_TAB_BACK[1] + SC / 2))
    back = back.difference(unary_union(holes))
    parts.append(Part("back_panel", "walnut_6", back, poses=[upright(0, Y_BACK, 0)],
                      note="Carries the clock, the six bursts (M4 holes in the lobes) and the riser behind the year"))

    # ---------------- gussets
    gpts = [(0, 0), (GUS_D, 0)]
    for k in range(1, 17):
        t = k / 16
        gpts.append((8 + (GUS_D - 8) * (1 - t) ** 1.8, GUS_H * t))
    gpts.append((0, GUS_H))
    gus = Polygon(gpts).buffer(3, quad_segs=6).buffer(-3, quad_segs=6)
    gus = unary_union([gus.intersection(box(0, 0, 100, 200)),
                       box(-T6, GUS_TAB_BACK[0], 0.5, GUS_TAB_BACK[1]),
                       box(GUS_TAB_BASE[0], -T6, GUS_TAB_BASE[1], 0.5)])
    parts.append(Part("gusset", "walnut_6", gus,
                      poses=[Pose((GX, Y_BACK, ZB), (90, 0, 90)), Pose((-GX - T6, Y_BACK, ZB), (90, 0, 90))],
                      note="Two identical braces behind the back panel"))

    # ---------------- face spacer, face, rim, ticks
    hole5 = Point(0, ZC).buffer(M5_HOLE / 2, quad_segs=24)
    parts.append(Part("face_spacer", "walnut_6", Point(0, ZC).buffer(R_SP, quad_segs=128).difference(hole5),
                      poses=[upright(0, Y_SP, 0)],
                      note="Glued to the back panel; the bursts sit in the 6 mm step round it"))
    tick = box(-TICK_W / 2, TICK_R0, TICK_W / 2, TICK_R1)
    slots = unary_union([affinity.translate(affinity.rotate(tick, -30 * k, origin=(0, 0)), 0, ZC) for k in range(12)])
    face = Point(0, ZC).buffer(R_FACE, quad_segs=128).difference(unary_union([slots, hole5]))
    parts.append(Part("face_disc", "walnut_3", face, poses=[upright(0, Y_FACE, 0)],
                      note="12 slots take the gold ticks (press fit, flush with the face)"))
    rim = Point(0, ZC).buffer(R_RIM_OUT, quad_segs=128).difference(Point(0, ZC).buffer(R_RIM_IN, quad_segs=128))
    parts.append(Part("rim_ring", "birch_3", rim, poses=[upright(0, Y_FACE, 0)],
                      note="Light band round the face; glued on the spacer edge"))
    parts.append(Part("tick", "acrylic_gold_3", tick,
                      poses=[Pose((0, Y_FACE - 0.1, ZC), (90, 30 * k, 0)) for k in range(12)],
                      note="Press into the face slots from the front, gold side out"))

    # ---------------- hands (each = walnut backing + gold top, glued) on the M5 bolt
    y = Y_FACE_FRONT - 1.0                         # nylon washer
    hand_layers = []
    for kind, deg in (("hour", HAND_HR_DEG), ("minute", HAND_MIN_DEG)):
        gold = affinity.rotate(hand_shape(kind), deg, origin=(0, 0))
        wal = gold.buffer(1.3, quad_segs=8)
        for nm, mat, shp, t in ((f"{kind}_hand_backing", "walnut_3", wal, T3), (f"{kind}_hand", "acrylic_gold_3", gold, TA)):
            shp = affinity.translate(shp.difference(_hole()), 0, ZC)
            parts.append(Part(nm, mat, shp, poses=[upright(0, y, 0)],
                              note=("Gold top layer" if mat.startswith("acrylic") else "Walnut layer under the gold hand (1.3 mm reveal)")
                              + "; turns on the M5 bolt"))
            hand_layers.append((nm, y))
            y -= t
        if kind == "hour":
            y -= 1.0                                # nylon washer between the hands
    Y_HANDS_FRONT = y

    # ---------------- bursts
    for i, (name, (cx, cz), L, n) in enumerate(BURSTS):
        clear, gold = burst_shapes(i)
        parts.append(Part(f"{name}_clear", "acrylic_clear_3", clear, poses=[upright(0, Y_CLEAR, 0)],
                          note="Clear back layer of the burst"))
        parts.append(Part(f"{name}_gold", "acrylic_gold_3", gold, poses=[upright(0, Y_GOLD, 0)],
                          note="Gold front layer; one M4 brass screw through both layers and the back panel"))
        comps.append(Component(f"{name}_screw_head", "cyl", (4.0, 2.6), "brass",
                               [Pose((cx, Y_GOLD - TA, cz), (90, 0, 0))]))
        comps.append(Component(f"{name}_acorn_nut", "cyl", (3.6, 5.0), "brass",
                               [Pose((cx, Y_BACK + 5.0, cz), (90, 0, 0))]))

    # ---------------- year insert
    digits, backer = year_geometry(year)
    parts.append(Part("year_backer", "walnut_6", backer, poses=[upright(0, Y_YEAR, 0)],
                      note=f"Year insert ({year}); stands in the two front slots of the base top, not glued, so it can be swapped next year"))
    seen = {}
    for ch, poly in digits:
        seen.setdefault(ch, []).append(poly)
    for ch, polys_ in seen.items():
        ref = polys_[0]
        poses = [upright(p.bounds[0] - ref.bounds[0], Y_DIGIT, 0) for p in polys_]
        parts.append(Part(f"year_digit_{ch}", "acrylic_gold_3", ref, poses=poses,
                          note=f"Gold digit '{ch}' x{len(polys_)}; stick on the backer with the clear tape squares, "
                               f"{YEAR_REVEAL} mm walnut reveal all round"))

    # ---------------- hardware in 3D
    comps.append(Component("nylon_washer_1", "cyl", (5.0, 1.0), "cream", [Pose((0, Y_FACE_FRONT, ZC), (90, 0, 0))]))
    comps.append(Component("bolt_head_M5", "cyl", (4.8, 3.2), "brass", [Pose((0, Y_HANDS_FRONT, ZC), (90, 0, 0))]))
    comps.append(Component("thumb_nut_M5", "cyl", (6.0, 5.0), "brass", [Pose((0, Y_BACK + 5.0, ZC), (90, 0, 0))]))

    # ---------------- checks: sheet size, web
    for p in parts:
        mnx, mny, mxx, mxy = p.shape.bounds
        a, b = sorted((mxx - mnx, mxy - mny))
        assert a <= SHEET[0] and b <= SHEET[1], f"{p.name} {a:.0f} x {b:.0f} mm exceeds the 305 x 508 sheet"

    # ---------------- sheet estimate (bounding-box area at ~70 % nesting)
    by_mat = {}
    for p in parts:
        mnx, mny, mxx, mxy = p.shape.bounds
        by_mat[p.material] = by_mat.get(p.material, 0.0) + (mxx - mnx) * (mxy - mny) * p.qty
    sheets = {m: max(1, math.ceil(a / (SHEET[0] * SHEET[1] * 0.70))) for m, a in by_mat.items()}
    sheet_txt = ", ".join(f"{MATERIALS[m]['label']} x{n}" for m, n in sorted(sheets.items()))

    allx = [b for p in parts for b in (p.shape.bounds[0], p.shape.bounds[2]) if p.poses and p.poses[0].rot == (90, 0, 0)]
    allz = [p.shape.bounds[3] for p in parts if p.poses and p.poses[0].rot == (90, 0, 0)]
    W = max(max(allx) - min(allx), 2 * BOT_X)
    H = max(allz)
    D = BOT_Y1 - BOT_Y0
    summary = (f"New Year countdown clock sign, about {W:.0f} mm wide x {D:.0f} mm deep x {H:.0f} mm tall "
               f"({W / 25.4:.1f} x {D / 25.4:.1f} x {H / 25.4:.1f} in). A {2 * R_RIM_OUT:.0f} mm layered walnut clock "
               "face with a birch rim, gold mirror acrylic tick inlays and layered gold/walnut hands at 11:59 that "
               f"turn on a brass bolt, a gold mirror \"{year}\" on a swappable walnut year insert, six clear + gold "
               "acrylic firework bursts fanning out from behind the clock on brass screws, and a walnut "
               f"base with an engraved birch plaque \"{greeting}\".")

    hardware = [
        "6 x M4 x 16 mm brass slotted round (dome) head machine screw, DIN 86 type (burst centres)",
        "6 x M4 brass acorn (dome) nut, DIN 1587 type",
        "1 x M5 x 40 mm brass slotted round head machine screw, DIN 86 type (hand pivot)",
        "1 x M5 brass knurled thumb nut, DIN 467 type (back of the clock; tighten to lock the hands)",
        "2 x M5 nylon flat washer (under the hour hand and between the hands)",
        "16 x clear double-sided acrylic mounting tape squares, 12 mm (e.g. 3M VHB 4910 clear) for the gold digits",
        "Wood glue (e.g. Titebond II), small bottle or 10 ml sachet",
    ]
    assembly = [
        "Peel the protective film from every acrylic part (both sides of the clear bursts; the front of the gold parts last, to avoid fingerprints).",
        "Base: glue the hollow walnut base ring onto the base bottom, back and side edges flush (the bottom sticks out 13 mm at the front). Glue the base top on, slotted side up, the row of three slots toward the back. Clamp or weigh down for 30 minutes.",
        "Plaque: glue the engraved birch plaque centred on the walnut plaque back (4 mm walnut border all round). Then glue the pair to the front edges of the base rings, standing on the base bottom's front ledge.",
        "Clock face: glue the walnut face spacer disc centred on the front of the back panel (line its centre hole up with the panel's 5 mm hole using the M5 bolt as a pin). Glue the walnut face disc centred on the spacer, then the birch rim ring round it.",
        "Ticks: press the 12 gold ticks into the slots in the face, gold side out, until they are flush. A drop of glue is optional.",
        "Fireworks: for each of the six bursts, lay the gold layer on the clear layer with the hub holes aligned, slide it into the 6 mm step behind the face rim so its cut petal ends touch the spacer disc, and fix it with an M4 brass screw from the front through both layers and the back-panel lobe; fit the acorn nut at the back. The lower-right burst goes on the lug at the bottom right.",
        "Push the two gusset tabs into the slots in the back of the back panel, then plug the back panel's three bottom tabs and the gusset tabs into the rear slots of the base top. Glue these joints and check the panel stands upright.",
        f"Year insert: stick the gold \"{year}\" digits onto the walnut year backer with the clear tape squares, keeping an even walnut border round each digit. Stand the insert in the two front slots of the base top (do not glue it; next year's insert drops into the same slots).",
        "Hands: glue each gold hand onto its walnut backing (edges evenly revealed). Push the M5 bolt through the minute hand, a nylon washer, the hour hand, a nylon washer and the clock centre; screw the thumb nut on at the back.",
        "Set the hands to 11:59 and tighten the thumb nut. At midnight loosen it a quarter turn, swing both hands to 12, and tighten again.",
    ]
    process = (
        "FIX 2026-10-29 (audit 2 #74: 24 gold mirror pieces from a second vendor; $149 for a one-night "
        "decoration). Maple became birch (plaque, rim ring); the laminated base lost two of its three hollow "
        "walnut rings (base 32 -> 19 mm tall, the plaque 13 mm shorter so it still hides the year insert's bar); "
        "the plaque's 0.7 mm hairline border is gone. The clock, bursts, hands, ticks and year are unchanged. "
        "Vendor split: the whole kit is ONE Ponoko order: solid walnut 6.4/3.2 (base, back panel, gussets, face, "
        "hand backings, year backer; Pololu has no walnut), birch ply 3 (plaque, rim ring), gold mirror acrylic "
        "3 mm (12 ticks, 2 hands, 6 burst fronts, 4 digits; Pololu has no mirror) and clear acrylic 3 mm (6 burst "
        "backs; Ponoko stocks clear too, so it rides in the same order). Two acrylic colours (gold mirror, clear). "
        "Pololu alone could cut only the birch and clear parts, so splitting would add a second order for nothing. "
        "No paint, stain or solvent anywhere. "
        "PRICE: kept at $149 rather than cut. At the costing.py rates (unverified $0.15-0.25/in cut, $1/sq in "
        "engraving, Ponoko assumed equal to Pololu) the sign costs about $263 per unit at batch 10 (was "
        "$304), so it still loses money at $149 (-76%, was -104%); cutting the price would only deepen the "
        "loss. The six two-layer fireworks (~$95 of cutting) and the walnut back panel are the bulk, and they "
        "are the product. The audit's other route is taken instead: sell the YEAR INSERT harder. It is a "
        "2-part add-on (walnut backer + 4 gold digits, about $23 to cut) that fits every sign ever sold; "
        "list it at $49 each December (about 48% margin) so one sign earns again every year. Get a real Ponoko quote before "
        "listing; if the per-inch rates hold, Andrew should decide between a $249+ premium listing and "
        "dropping the kit. "
        f"Every part fits a 305 x 508 mm (12 x 20 in) sheet; the largest are the back panel and the base bottom. "
        f"Estimated sheets (bounding-box area at 70 % nesting): {sheet_txt}. By hand nesting the walnut 6.4 mm needs 3 sheets (1: back panel + year backer + gussets; 2: base bottom + base ring + base top; 3: the 208 mm face spacer - share that sheet with another kit or the next order). Gold mirror x2 (bursts on one; digits, hands, ticks and the rest on the second), "
        "Engraving is on the front (top) face of the birch plaque only; nothing is mirrored. All parts come off the "
        "laser finished: no stain, oil, paint, solvent or sanding by anyone. "
        "Hands turn on purpose: an M5 brass bolt with a knurled thumb nut clamps them; loosen it to show 12:00 at "
        "midnight. A quartz movement was rejected (shows the wrong time all year, needs a battery and a long-shaft "
        "movement for a 28 mm stack); glued fixed hands were rejected (no midnight reveal, extra glue step). "
        f"The hour hand is drawn {HAND_HR_DEG:.0f} deg left of XII like the concept picture (a true 11:59 puts it "
        "almost upright under the minute hand); the customer can set either. "
        "Changing the year: set YEAR in kit_new_year_sign.py and run `python run_kits.py new-year-sign`; only "
        "year_backer and the year_digit_* parts change. The backer's tabs and hidden bottom bar are fixed, so a "
        "new-year insert fits every sign ever sold (sell it as a 2-part add-on). Any 4 characters fit (scaled to "
        "200 mm max). "
        "Test cut first: the gold ticks are a press fit in walnut slots drawn at the tick size (4.0 x 16 mm); if "
        "they are loose after kerf, glue them, if too tight, add 0.1 mm to TICK_W in the slot only. The bursts "
        "have narrow star trails (2.8 mm stems); cut the clear acrylic at a speed that avoids melting them.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut + engrave all sheets, leave parts in the sheets, keep the acrylic film on, pack the boards with a "
        "printed assembly card / QR | Fabricator (Ponoko, one order) | Per order only the plaque (and the year insert in a "
        "new year) changes: one SVG each |\n"
        "| Brass screws, acorn nuts, M5 bolt + thumb nut, nylon washers, tape squares, glue sachet | Hardware "
        "supplier (e.g. Bolt Depot / McMaster-Carr / Amazon business) | All standard catalog items; one pre-counted "
        "bag per kit, drop-shipped to the fabricator or straight to the customer |\n"
        "| Assembly (about 40 minutes + glue time) | Customer | Video via QR |\n"
        "| Order intake: put the family name in the plaque text, run the generator, send the SVG | Andrew | "
        "Remove it with a web form that fills GREETING and emails the plaque SVG to the fabricator |\n"
        "| Combining the hardware bag with the boards | Andrew (only if the fabricator will not stock bags) | Ask "
        "Ponoko to stock bags, or have the supplier ship the bag separately |\n"
        "| First article: test cut, check the tick press fit and the year insert in its slots | Andrew, once | "
        "Then never again for this design |\n"
    )
    return Product(
        SLUG, "New Year Countdown Clock Sign", 149, "seasonal", summary,
        parts, components=comps, hardware=hardware, assembly=assembly,
        sample_text=f"{year} / {greeting}",
        personalization="Year headline (4 characters) and plaque text (family name, up to ~32 characters)",
        camera="front_3q", stand="table", priority=1, process_notes=process,
    )


@product
def new_year_sign():
    return build()


if __name__ == "__main__":
    p = build()
    for part in p.parts:
        b = part.shape.bounds
        print(f"{part.name:24} {part.material:16} x{part.qty}  {b[2] - b[0]:6.1f} x {b[3] - b[1]:6.1f}")
