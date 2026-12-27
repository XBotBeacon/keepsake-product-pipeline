"""Sport Hero Trophy (family 1 of REBUILD_PLAN.md): one stepped base system, a swappable layered athlete and prop.

Hero for this pass: the SWIMMER (rebuilds swim-waves). Round 3 (midcheck4): adult proportion (head enlarged 16 %
about the neck, torso and legs drawn 25 % longer behind the shoulder line), goggles as a birch strap wrapping the
walnut cap at eye level with a blue acrylic lens (no ear disc), and real relief: walnut figure -> back (L1) ->
shoulder and lat muscle (L2) -> the reaching arm on its own layer (L3, on two hidden risers), the near leg one layer
proud of the far leg. The figure stands 12.8 mm proud of the wave face on three brass pins through hidden walnut
spacer discs.

Colour is material (BUILDABILITY GATE): walnut ply, Baltic birch ply, cast blue acrylic (translucent, Ponoko stock
colour), cast white acrylic, brass; engraving is the only process. No gold mirror (its edges do not match its face).
Water: wave face with dashed cut water lines (open kerf cuts, never engraved) and a window cut behind the front water;
two C-shaped ribbons behind; the front curl row and kick splash on a white cast-acrylic backer so the honest
translucent blue reads blue over the walnut deck; a touch splash at the hand.
Story prop: the starting block (walnut sides, face, platform; birch lane plate; engraved birch tread; brass grab
bar). Base: walnut 6.4 plinth, birch stripe, walnut 3.2 deck with an engraved lane rope; walnut nameplate in a
slim birch frame on the front step.

World: X right, Y back (front faces -Y), Z up, mm. Base bottom at z = 0. Upright parts are drawn in world (x, z)
and posed with upright(0, y_back, 0) (thickness toward -Y from y_back).
BASE INTERFACE (for the other athletes): see INTERFACE below and BUILD_NOTES.md.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

SLUG = "sport-hero-trophy"
ROOT = os.path.normcase(os.path.abspath(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"))
for _d in (os.path.join(ROOT, "05_3D_Models", SLUG), os.path.join(ROOT, "06_Production_Files", SLUG)):
    assert os.path.normcase(os.path.abspath(_d)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import transform as shp_transform, unary_union  # noqa: E402
import numpy as np  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import flat, upright  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402
from trace_art import art  # noqa: E402

# ------------------------------------------------------------------ materials (one Ponoko order, 5 materials)
MATERIALS.setdefault("acrylic_blue_3", dict(
    t=3.0, label="Cast acrylic, translucent blue 3 mm (Ponoko stock colour)", render="acrylic_clear", laser=True))
costing.RATES.setdefault("acrylic_blue_3", ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm)",
                                            "ponoko"))
G.FONTS.setdefault("fraunces_medium", os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))

W6, W3, B3, BL, WH = "walnut_6", "walnut_3", "birch_3", "acrylic_blue_3", "acrylic_white_3"
tW6, tW3, tB3, tA, tAW = 6.4, 3.2, 3.0, 3.0, 3.0
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ customer text
NAME = "MAYA CHEN"                      # line 1: the swimmer's name
EVENT = "100 FREE · 58.21"              # line 2: event and time (or year)
LANE = "4"                              # lane number on the starting block
FONT = "fraunces_medium"
FONT2 = "display"                        # Fraunces SemiBold for the 7 mm second line
NAME_CAP, EVENT_CAP = 9.5, 7.0
PRICE = 309

# ------------------------------------------------------------------ base (stepped: walnut 6.4 / birch 3 / walnut 3.2)
PLINTH = (312.0, 124.0, 10.0)        # w, d, corner r
STRIPE = (304.0, 110.0, 8.0)
DECK = (296.0, 100.0, 6.0)
Z_STRIPE = tW6
Z_DECK = tW6 + tB3
DECK_TOP = Z_DECK + tW3              # 12.6
TAB_D = DECK_TOP - tW6               # every tab goes through deck + stripe and stands on the plinth (6.2)

# ------------------------------------------------------------------ INTERFACE (the swappable-athlete contract)
# Depth stack (y of each layer's BACK face; each layer's thickness runs toward -Y):
Y_WAVE = -11.0                       # wave face behind the hero            y [-14.0, -11.0]
STANDOFF = 2 * tW6                   # two hidden walnut spacer discs per pin: the figure stands 12.8 mm off the wave
Y_HERO = Y_WAVE - tA - STANDOFF      # athlete walnut 6.4 figure            y [-33.2, -26.8]
Y_L1 = Y_HERO - tW6                  # level-1 inlay                        y [-36.2, -33.2]; level 2 to -39.2
SPACER_R = 8.0                       # spacer disc radius (hidden behind the figure)
PIN_L = tA + STANDOFF + 4.0          # 19.8: wave face + spacers + 4 mm blind into the figure
Y_SHEET = Y_L1 - tB3 - tB3 - 0.4     # front curl row, clear of both inlay levels  y [-42.6, -39.6]
Y_RIBBONS = [4.0, 16.0]              # stacked wave ribbons behind (y_back)
ELEM_TAB_W = 16.0
PROP_BOX = (104.0, -34.0, 144.0, 6.0)   # prop footprint x0, y0, x1, y1 (right end, in the hero's plane)
HAND_Z = 104.0                       # fingertips touch the block face just under its top
HERO_TOP = 122.0                     # top of the athlete (z), ~64 % of the piece's height
PLATE_Y = -57.0                      # nameplate: walnut insert [-60.2, -57.0] on gold bezel [-57.0, -54.0]

# ------------------------------------------------------------------ swimmer art placement
ART = "swim-waves/swimmer"
K = 1.02                             # art (drawn at 300 mm) -> world scale
BODY_STRETCH = 1.25                  # art x < 0 (behind the shoulder) drawn this much longer: adult torso and legs
SWIM_TILT = 10.0                     # deg, nose up: surging out of the wave
CLIP_Y = -15.0                       # art y below which the drawing is water


# ------------------------------------------------------------------ helpers
def opening(g, r):
    return g.buffer(-r, quad_segs=8).buffer(r, quad_segs=8)


def closing(g, r):
    return g.buffer(r, quad_segs=8).buffer(-r, quad_segs=8)


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def filled(p):
    return Polygon(p.exterior)


def clean(g, r=1.0):
    return G.drop_small_holes(opening(g, r), 3.0)


def one_piece(g, r=1.05):
    """Keep only the main body: anything joined to it by a neck under 2r is cut off (min web rule)."""
    core = largest(g.buffer(-r, quad_segs=8)).buffer(r * 1.02, quad_segs=8)
    return largest(core.intersection(g))


def chaikin(pts, n=3, closed=True):
    for _ in range(n):
        new = [] if closed else [pts[0]]
        rng = range(len(pts)) if closed else range(len(pts) - 1)
        for i in rng:
            a, b = pts[i], pts[(i + 1) % len(pts)]
            new += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        if not closed:
            new.append(pts[-1])
        pts = new
    return Polygon(pts).buffer(0) if closed else LineString(pts)


def limb(a, b, ra, rb):
    """Tapered capsule from a (radius ra) to b (radius rb)."""
    return unary_union([Point(*a).buffer(ra, quad_segs=12), Point(*b).buffer(rb, quad_segs=12)]).convex_hull


def drop(x, y, size, ang, fat=0.34):
    """Teardrop: round end at (x, y), tip `size` away toward `ang` deg."""
    r = size * fat
    a = math.radians(ang)
    tip = (x + size * math.cos(a), y + size * math.sin(a))
    return unary_union([Point(x, y).buffer(r, quad_segs=10), Point(*tip).buffer(0.3, quad_segs=4)]).convex_hull


def bead_arc(pts, r0, r1, neck=1.35):
    """A flung arc of spray: round beads shrinking from r0 to r1 along pts, joined by short necks (>= 2.7 mm)."""
    n = len(pts)
    rs = [r0 + (r1 - r0) * i / max(1, n - 1) for i in range(n)]
    beads = [Point(*p).buffer(r, quad_segs=12) for p, r in zip(pts, rs)]
    necks = [LineString([pts[i], pts[i + 1]]).buffer(neck, quad_segs=6) for i in range(n - 1)]
    return unary_union(beads + necks)


def oval(cx, cy, rx, ry):
    return affinity.translate(affinity.scale(Point(0, 0).buffer(1.0, quad_segs=16), rx, ry, origin=(0, 0)), cx, cy)


def score(pts, w=0.7):
    """Engraved score line (line art, T43) through art-space points; w is the world width in mm."""
    return chaikin([(x, y) for x, y in pts], 2, closed=False).buffer(w / 2 / K, cap_style="round")


# ------------------------------------------------------------------ THE SWIMMER (one function per athlete)
def swimmer():
    """Art-space geometry (300 mm drawing scale, waterline y = 0, swimming to +x), drawn to adult proportion
    (head enlarged HS about the neck; arm and leg about 1:1). Relief: the walnut figure, then up to three stacked
    3 mm layers (back -> shoulder/lat muscle -> reaching arm), the near leg one layer proud of the far leg.
    dict(outline, pieces=[(name, material, level, shape, engrave, open_cuts)], hand, head, upper, legs, clear, fore)."""
    HS, HO = 1.16, (30.0, -2.0)                                 # head scale about the neck

    def hp(pts):
        return [(HO[0] + (x - HO[0]) * HS, HO[1] + (y - HO[1]) * HS) for x, y in pts]

    def hpt(x, y):
        return hp([(x, y)])[0]
    # head: a round skull, the face in profile breathing to the side (brow, nose, open mouth, chin)
    skull = Point(*hpt(44.0, 2.0)).buffer(17.0 * HS, quad_segs=24)
    facep = chaikin(hp([(28, -8), (35, -18), (46, -23), (55, -22), (59, -18), (58, -15), (62, -12), (64, -8),
                        (62, -4), (59, 0), (54, 4), (40, 6)]), 2)
    head = closing(unary_union([skull, facep]), 1.5)
    cap = head.intersection(chaikin(hp([(10, -12), (33, -9), (47, 1), (66, 5), (66, 40), (10, 40)]), 2))
    face = head.difference(cap)
    # torso: back line on top, chest and belly below, hips at the left
    torso = chaikin([(30, 15), (16, 24), (4, 27), (-10, 22), (-24, 16), (-38, 12), (-50, 9), (-55, -1),
                     (-49, -10), (-34, -12), (-14, -14), (4, -15), (20, -13), (32, -8)], 3)
    # reaching arm (its own top layer): shoulder ball -> high elbow -> wrist -> hand at the wall
    SH, EL, WR, TIP = (6.0, 21.0), (37.0, 39.0), (69.0, 24.0), (86.0, 13.5)
    upper = unary_union([Point(*SH).buffer(9.0, quad_segs=16), limb(SH, EL, 7.8, 6.0)])
    forearm = unary_union([limb(EL, WR, 5.9, 4.3), oval(47.0, 35.0, 7.8, 5.0)])
    ux, uy = TIP[0] - WR[0], TIP[1] - WR[1]
    L = math.hypot(ux, uy)
    ux, uy = ux / L, uy / L
    nx, ny = -uy, ux

    def P(a, o):                                              # a along the hand (0 = fingertip), o across it
        return (TIP[0] + ux * a + nx * o, TIP[1] + uy * a + ny * o)
    hand = unary_union([limb(P(-L, 0.3), P(-9.0, 0.6), 4.3, 5.8),                     # palm
                        limb(P(-9.0, 0.6), P(-3.2, 0.2), 5.8, 5.0),                   # fingers
                        chaikin([P(-4.0, 4.8), P(-0.6, 3.7), P(0.6, 0.0), P(-0.4, -3.8), P(-4.0, -4.8)], 2),
                        limb(P(-L + 4.0, -3.7), P(-6.5, -8.2), 2.7, 2.1)])            # thumb
    fore = closing(unary_union([forearm, closing(hand, 1.0)]), 1.5)
    arm = closing(unary_union([upper, fore]), 1.5)
    # flutter kick: near leg up, far leg down; thigh, knee, calf, ankle, pointed foot
    leg_n = closing(unary_union([
        limb((-44, 4), (-78, 9), 10.0, 6.6), limb((-78, 9), (-106, 9), 6.4, 3.7),
        oval(-87.0, 11.0, 9.5, 5.6),                                                     # calf
        chaikin([(-103, 12.6), (-108, 13.6), (-116, 12.8), (-126, 11.2), (-117, 8.2), (-107, 5.2), (-103, 5.6)], 2)]),
        1.2)
    leg_f = closing(unary_union([
        limb((-44, -6), (-74, -12), 9.4, 6.4), limb((-74, -12), (-98, -17), 6.2, 3.5),
        oval(-83.0, -13.5, 9.0, 5.4).difference(Point(-83, -7).buffer(3.0)),            # calf
        chaikin([(-95, -13.6), (-100, -13.4), (-109, -16.4), (-119, -21.0), (-109, -21.2), (-100, -20.0),
                 (-95, -19.6)], 2)]), 1.2)
    legs = unary_union([leg_n, leg_f])
    body0 = closing(unary_union([torso, arm]), 1.5)
    body = closing(unary_union([body0, legs]), 2.0)
    outline = filled(largest(closing(unary_union([body, head]), 2.2)))
    outline = clean(outline, 1.05 / K)

    SEAM = 1.0 / K                                      # 1.0 mm each side -> 2 mm dark walnut seam
    inner = outline.buffer(-1.3 / K)                    # walnut keyline round the whole figure

    def plate(r):
        return largest(clean(r.buffer(-SEAM).intersection(inner), 1.05 / K))

    # goggles: a blue lens on the eye and a birch strap that wraps the cap at eye level to the back of the head
    ec = hpt(52.0, -5.0)
    lens = oval(ec[0], ec[1], 4.6, 3.4)
    strap = chaikin(hp([(49, -4.6), (42, -4.2), (34, -3.0), (26, -0.6), (18, 3.0)]), 2,
                    closed=False).buffer(1.35 * HS, cap_style="flat")
    strap = strap.difference(lens.buffer(0.6 / K)).intersection(head.buffer(-1.3 / K - 0.01))
    strap = largest(clean(strap, 1.05 / K))

    p_suit = Polygon([(-64, -60), (-64, 60), (-22, 60), (-30, -60)])     # jammers: hips to mid-thigh
    trunk = torso.difference(head.buffer(0.01))
    suit = largest(unary_union([trunk.intersection(p_suit), legs.intersection(p_suit)]))
    back = largest(trunk.difference(p_suit))
    leg_n_r = leg_n.difference(p_suit)
    leg_f_r = leg_f.difference(p_suit)

    armx = arm.buffer(SEAM * 2)
    arm_p = plate(arm)                                                    # level 3: the reaching arm
    face_p = plate(face)
    cap_p = plate(cap)
    back_p = plate(back.difference(arm))                                  # level 1: back + chest
    suit_p = plate(suit)
    legf_p = plate(leg_f_r)
    legn_p = plate(leg_n_r)
    riser1 = largest(clean(arm_p.buffer(-2.0 / K), 1.05 / K))           # hidden risers under the arm
    riser2 = largest(clean(arm_p.buffer(-2.6 / K), 1.05 / K))
    leg_riser = largest(clean(legn_p.buffer(-2.0 / K), 1.05 / K))
    # level 2 muscle on the back: trapezius / shoulder-blade mass behind the shoulder, latissimus sweep below it
    shoulder = largest(clean(back_p.intersection(chaikin([(-26, 12), (-14, 26), (0, 32), (14, 30), (16, 14),
                                                          (2, 6), (-14, 6)], 3)).difference(armx), 1.05 / K))
    shoulder = shoulder.buffer(-SEAM).intersection(back_p.buffer(-1.2 / K))
    shoulder = largest(clean(shoulder, 1.05 / K))
    lat = largest(clean(back_p.intersection(chaikin([(-34, -2), (-18, 2), (0, 0), (18, -3), (26, -10), (6, -16),
                                                     (-20, -14), (-36, -10)], 3)).buffer(-SEAM).intersection(
        back_p.buffer(-1.2 / K)).difference(shoulder.buffer(2.2 / K)), 1.05 / K))
    wl = LineString([(-22.0, 60.0), (-30.0, -60.0)])
    waist = largest(clean(suit_p.intersection(wl.buffer(5.2 / K).difference(wl.buffer(1.6 / K))), 1.05 / K))

    # line art (engraved dark on birch only): muscles, joints and wet-skin ripples
    arm_eng = unary_union([
        score([(-1, 27), (7, 30.5), (14, 26)]),                     # deltoid cap
        score([(19, 31), (27, 36), (33, 39)]),                      # biceps / triceps split
        score([(41, 34), (51, 32), (61, 26)]),                      # forearm muscle line
        score([P(-L + 1.5, -4.0), P(-L + 2.5, 4.0)]),               # wrist crease
        score([P(-9.0, -4.6), P(-8.0, 4.8)], 0.6)]                  # knuckle line
        + [score([P(-7.0, o), P(1.5, o * 0.8)], 1.0) for o in (-2.6, 0.0, 2.6)])   # fingers
    shoulder_eng = unary_union([score([(-18, 16), (-10, 20), (-2, 20)]),           # trapezius
                                score([(-12, 10), (-4, 13), (4, 12)], 0.6)])       # shoulder blade
    lat_eng = score([(-22, -5), (-8, -7), (6, -8), (14, -6)], 0.6)
    back_eng = score([(4, -6), (8, -9), (12, -6), (16, -9)], 0.5)                  # ripple at the chest
    legn_eng = unary_union([score([(-66, 11), (-74, 12.5)]), score([(-77, 5), (-77, 12.5)], 0.6),      # quad, knee
                            score([(-82, 14.5), (-90, 15.5), (-98, 13)]),                              # calf
                            score([(-106, 12), (-105, 6.5)], 0.6)])                                    # ankle
    legf_eng = unary_union([score([(-64, -4), (-70, -6)]), score([(-74, -17), (-73, -8)], 0.6),
                            score([(-78, -7.5), (-86, -9), (-93, -13)]),
                            score([(-98, -13.5), (-97, -19)], 0.6)])
    mouth = chaikin(hp([(54.8, -18.2), (60.2, -16.6), (59.6, -13.2), (54.6, -14.4)]), 2)
    face_eng = unary_union([mouth, score(hp([(60.5, -11.5), (62.5, -9.0)])),          # open mouth, nostril
                            score(hp([(47, -21), (52, -21.5)])),                       # jaw
                            score(hp([(44, -9), (48, -11.5), (52, -11)]), 0.6)]).difference(
        lens.buffer(0.8 / K)).intersection(face_p.buffer(-0.5 / K))

    pieces = [
        ("swim_back", B3, 1, back_p, back_eng, []),
        ("swim_suit", W3, 1, suit_p, None, []),
        ("swim_leg_far", B3, 1, legf_p, legf_eng, []),
        ("swim_leg_riser", B3, 1, leg_riser, None, []),
        ("swim_face", B3, 1, face_p, face_eng, []),
        ("swim_cap", W3, 1, cap_p, None, []),
        ("swim_arm_riser_1", B3, 1, riser1, None, []),
        ("swim_shoulder", B3, 2, shoulder, shoulder_eng, []),
        ("swim_lat", B3, 2, lat, lat_eng, []),
        ("swim_waistband", B3, 2, waist, None, []),
        ("swim_leg_near", B3, 2, legn_p, legn_eng, []),
        ("swim_goggle_strap", B3, 2, strap, None, []),
        ("swim_goggle_lens", BL, 2, lens, None, []),
        ("swim_arm_riser_2", B3, 2, riser2, None, []),
        ("swim_arm", B3, 3, arm_p, arm_eng, []),
    ]
    # adult proportion: everything behind the shoulder line (x < 0: back, hips, legs) is drawn BODY_STRETCH longer
    # (head and arm are untouched), so torso and legs are no longer stocky next to the head
    def T(g):
        if g is None:
            return None
        return shp_transform(lambda x, y, z=None: (np.where(np.asarray(x) < 0, np.asarray(x) * BODY_STRETCH, x), y), g)
    pieces = [(n, m, lv, T(sh), T(e), [T(k) for k in ks]) for n, m, lv, sh, e, ks in pieces]
    legs_w = T(legs)
    return dict(outline=T(outline), pieces=pieces, hand=fore.intersection(box(TIP[0] - 14, -40, 220, 80)),
                head=head, upper=T(unary_union([upper, back, head])), legs=legs_w, clear=unary_union([arm, head]),
                fore=fore, measure=dict(head_len=math.dist(hpt(30, 19), hpt(46, -23)),     # crown to chin
                                        crown_to_toe=head.bounds[2] - legs_w.bounds[0],
                                        tip_to_toe=TIP[0] - legs_w.bounds[0],
                                        arm_len=math.dist(SH, EL) + math.dist(EL, WR) + L,
                                        leg_len=BODY_STRETCH * (math.dist((-44, 4), (-78, 9)) +
                                                                math.dist((-78, 9), (-106, 9)) + 20.0),
                                        torso_len=SH[0] + 50.0 * BODY_STRETCH))


ATHLETES = {"swimmer": swimmer}
ATHLETE = "swimmer"


def placer(outline_art, hand_art=None):
    """Art space -> world (x, z): scale, tilt nose-up, fingertips on the prop wall at HAND_Z (or, with no hand,
    the top at HERO_TOP)."""
    def raw(g):
        g = affinity.scale(g, K, K, origin=(0, 0))
        return affinity.rotate(g, SWIM_TILT, origin=(0, 0))
    x0, z0, x1, z1 = raw(outline_art).bounds
    dx, dz = (PROP_BOX[0] - 0.6) - x1, HERO_TOP - z1
    if hand_art is not None:
        tip = max(largest(raw(hand_art)).exterior.coords, key=lambda c: c[0])
        dz = HAND_Z - tip[1]

    def W(g):
        return affinity.translate(raw(g), dx, dz)
    return W


# ------------------------------------------------------------------ water
def curl_row(art_name, width, height, cx, mirror=False):
    g = art(art_name, width=width, height=height, cx=cx, cy=0.0, mirror=mirror, min_area=2.0)
    g = largest(unary_union(G.polys(g)).buffer(0.01))
    return affinity.translate(g, 0, -g.bounds[1])


def with_tabs(shp, xs, w=ELEM_TAB_W):
    tabs = unary_union([G.rect(w, TAB_D + 2.0, x - w / 2, DECK_TOP - TAB_D) for x in xs])
    return unary_union([shp, tabs])


WAVES = [  # the wave face (directly behind the hero) + two ribbons behind it
    dict(name="wave_face", x0=-146, h0=100, cx=40, hp=168, r=30, lip=13, dip=12, tabs=(-120, 20)),
    dict(name="wave_ribbon_1", x0=-142, h0=114, cx=48, hp=186, r=32, lip=14, dip=14, tabs=(-112, 26)),
    dict(name="wave_ribbon_2", x0=-120, h0=120, cx=56, hp=196, r=34, lip=15, dip=16, tabs=(-96, 32)),
]
RIBBON_BAND = 15.0


def top_curve(w, n=70):
    x0, cx, h0, hp, dip = w["x0"], w["cx"], w["h0"], w["hp"], w["dip"]
    pts = []
    for i in range(n + 1):
        u = i / n
        rise = (u ** 2 * (3 - 2 * u)) ** 1.5
        trough = -dip * math.sin(math.pi * min(u / 0.75, 1.0))
        pts.append((x0 + (cx - x0) * u, DECK_TOP + h0 + (hp - h0) * rise + trough))
    return pts


def wave_shape(w):
    """swim-waves' breaking wave (kit_swim_waves.wave_shape), on this deck."""
    ZD = DECK_TOP
    x0, cx, hp = w["x0"], w["cx"], w["hp"]
    top = top_curve(w)
    r, lip = w["r"], w["lip"]
    R2 = r + lip
    czz = ZD + hp - R2
    top[-1] = (cx, czz + R2)
    body = Polygon([(x0, ZD)] + top + [(cx, czz), (cx - r, czz), (cx - r, ZD)])
    sec = [(cx, czz)] + [(cx + R2 * math.cos(math.radians(a)), czz + R2 * math.sin(math.radians(a)))
                         for a in [90 - k * 125 / 40 for k in range(41)]]
    xr = cx + 0.95 * R2
    p0, p2 = (xr, ZD), (cx - 0.1 * r, czz - r + 1.0)
    p1 = (cx + 0.10 * r, ZD + 0.30 * (p2[1] - ZD))
    face = [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
            for t in [k / 30 for k in range(31)]]
    foot = Polygon([(cx - r, ZD)] + face + [(cx - 0.1 * r, czz), (cx - r, czz)]).buffer(0)
    g = unary_union([body, Polygon(sec), foot]).difference(Point(cx, czz).buffer(r, quad_segs=24))
    g = largest(g)
    g = opening(closing(g, 3.0), 2.0)
    # left end: a low, curving wake running down into the base (no vertical panel edge)
    P0, P1, P2 = (x0 - 1.0, ZD + 6.0), (x0 + 16.0, ZD + 0.5 * w["h0"]), (x0 + 95.0, ZD + w["h0"] + 75.0)
    curve = [((1 - t) ** 2 * P0[0] + 2 * (1 - t) * t * P1[0] + t * t * P2[0],
              (1 - t) ** 2 * P0[1] + 2 * (1 - t) * t * P1[1] + t * t * P2[1]) for t in [k / 40 for k in range(41)]]
    g = g.difference(Polygon([(x0 - 10.0, ZD + 6.0)] + curve + [(x0 - 10.0, ZD + w["h0"] + 75.0)]))
    g = largest(g)                                     # round the corner where the wake meets the crest line
    near = box(x0 - 10.0, ZD - 1.0, x0 + 95.0, 900.0)
    g = largest(unary_union([g.difference(near),
                             opening(g.intersection(box(x0 - 10.0, ZD - 1.0, x0 + 135.0, 900.0)), 8.0).intersection(near)]))
    return largest(g.intersection(box(x0, ZD, 600, 600)))


def water_lines(w, shape, offsets=(9.0, 17.0, 26.0), seg=34.0, gap=9.0):
    """Short cut lines (open kerf cuts, not engraving: no engraving on coloured acrylic) following the crest line
    at a few depths, broken into dashes so the sheet stays whole."""
    top = LineString(top_curve(w))
    inside = shape.buffer(-4.0)
    out = []
    for i, d in enumerate(offsets):
        ln = affinity.translate(top, 0.0, -d)
        L = ln.length
        a = (i * 13.0) % (seg + gap)
        while a < L:
            pc = ln.interpolate(a), ln.interpolate(min(L, a + seg))
            sub = LineString([ln.interpolate(a + t * (min(L, a + seg) - a)) for t in [k / 8 for k in range(9)]])
            c = sub.intersection(inside)
            for g in (getattr(c, "geoms", None) or [c]):
                if g.geom_type == "LineString" and g.length > 6.0:
                    out.append(g)
            a += seg + gap
    return out


def ribbon(shape):
    """Outline band of the wave (crest band, curl, sides and a foot along the deck)."""
    band = shape.difference(shape.buffer(-RIBBON_BAND, quad_segs=8))
    return one_piece(clean(band, 1.1), 1.1)


def touch_splash(hand_tip):
    """Blue spray where the fingertips touch the wall: a smooth crescent along the wall with three rounded
    teardrops flung up and back off it on tapered stems, and a tab through the block's near side panel.
    Plane Y_WAVE (behind the hand)."""
    hx, hz = hand_tip
    wall = PROP_BOX[0]
    arc = chaikin([(wall + 0.5, hz - 14), (wall - 6, hz - 7), (wall - 8.5, hz + 4), (wall - 6, hz + 15),
                   (wall + 0.5, hz + 21)], 3, closed=False).buffer(2.6, cap_style="round")
    drops = unary_union([
        bead_arc([(wall - 6, hz + 15), (wall - 10, hz + 23), (wall - 16, hz + 28), (wall - 23, hz + 30),
                  (wall - 29, hz + 28)], 3.3, 2.3),
        bead_arc([(wall - 4, hz + 19), (wall - 6, hz + 28), (wall - 9, hz + 36), (wall - 14, hz + 42)], 3.0, 2.2)])
    tab = G.rect(tW6 + 1.0, 12.0, wall, hz - 6.0)
    g = closing(unary_union([arc, drops]), 0.8)
    return one_piece(clean(unary_union([g, tab]), 1.05), 1.05), (hz - 6.0, 12.0)


# ------------------------------------------------------------------ starting block (story prop)
def starting_block(splash_tab):
    """Walnut side profiles (YZ), walnut face with a birch lane plate, engraved birch tread on a walnut platform,
    brass grab bar in front. The fingertips touch the near side (the wall). Returns parts, comps, slots."""
    x0, y0, x1, y1 = PROP_BOX
    zt_front, zt_back = DECK_TOP + 108.0, DECK_TOP + 114.0
    z_pf, z_pb = zt_front - tW6, zt_back - tW6             # platform underside
    lug_d, lug_h = 13.0, 17.0
    z_face = z_pf - lug_h - 8.0                             # top of the face panel
    prof = Polygon([(y0, DECK_TOP), (y1, DECK_TOP), (y1, z_pb), (y0 - lug_d, z_pf),
                    (y0 - lug_d, z_pf - lug_h), (y0, z_face)])
    tabs = unary_union([G.rect(10.0, TAB_D + 2.0, y1 - 14, DECK_TOP - TAB_D),
                        G.rect(10.0, TAB_D + 2.0, y0 + 4, DECK_TOP - TAB_D)])
    side = unary_union([prof, tabs])
    bar_yz = (y0 - lug_d / 2, z_pf - lug_h / 2)
    side = side.difference(G.circle(*bar_yz, 3.3, 32))
    parts, slots = [], []
    for nm, xs in (("block_side_near", x0), ("block_side_far", x1 - tW6)):
        shp = side
        if nm == "block_side_near":        # mortise for the touch-splash tab (plane Y_WAVE)
            z_t, h_t = splash_tab
            shp = shp.difference(G.rect(tA + SC, h_t + SC, Y_WAVE - tA - SC / 2, z_t - SC / 2))
        parts.append(Part(nm, W6, shp, poses=[Pose((xs, 0.0, 0.0), (90, 0, 90))],
                          note="Starting-block side (walnut 6.4): two tabs into the deck; the brass grab bar "
                               "passes through the hole in its front lug." +
                               (" The near side is the finish wall: the touch-splash tab goes through its mortise."
                                if nm == "block_side_near" else "")))
        for u0 in (y1 - 14, y0 + 4):
            slots.append(G.rect(tW6 + SC, 10.0 + SC, xs - SC / 2, u0 - SC / 2))
    fx0, fx1 = x0 + tW6, x1 - tW6
    face = unary_union([G.rect(fx1 - fx0, z_face - DECK_TOP, fx0, DECK_TOP),
                        G.rect(12.0, TAB_D + 2.0, (x0 + x1) / 2 - 6.0, DECK_TOP - TAB_D)])
    parts.append(Part("block_face", W3, face, poses=[upright(0, y0 + tW3, 0)],
                      note="Starting-block face (walnut 3.2) between the sides; tab into the deck."))
    slots.append(G.rect(12.0 + SC, tW3 + SC, (x0 + x1) / 2 - 6.0 - SC / 2, y0 - SC / 2))
    pw, ph = fx1 - fx0 - 4.0, 30.0
    pz = z_face - ph - 6.0
    lane_plate = G.rrect(pw, ph, 2.0, (x0 + x1) / 2 - pw / 2, pz)
    num = G.text(LANE, FONT, 20.0, (x0 + x1) / 2, pz + (ph - 20.0) / 2, "center", 0.0, pw - 3.0)
    parts.append(Part("block_lane_plate", B3, lane_plate, engrave=num, poses=[upright(0, y0, 0)],
                      note=f"Birch lane plate, the number {LANE} engraved dark; glued on the block face."))
    plen = y1 - (y0 - lug_d)
    a = math.atan2(zt_back - zt_front, plen)
    ang = math.degrees(a)
    slen = plen / math.cos(a)
    core = G.rrect(x1 - x0 + 4, slen + 2, 2.0, 0, 0)
    tread = G.rrect(x1 - x0 - 4, slen - 6, 2.0, 0, 0)
    parts.append(Part("block_platform", W6, core,
                      poses=[Pose((x0 - 2, y0 - lug_d - 2 * math.cos(a), z_pf - 2 * math.sin(a)), (ang, 0, 0))],
                      note="Platform core (walnut 6.4), glued across the two sides."))
    grip = unary_union([G.rect(x1 - x0 - 12, 0.8, 4.0, v) for v in [3.5 + 3.2 * i for i in range(int((slen - 13) / 3.2))]])
    parts.append(Part("block_tread", B3, tread, engrave=grip.intersection(tread.buffer(-1.5)),
                      poses=[Pose((x0 + 2, y0 - lug_d + 1 * math.cos(a) - tW6 * math.sin(a),
                                   z_pf + 1 * math.sin(a) + tW6 * math.cos(a)), (ang, 0, 0))],
                      note="Birch tread glued on the platform, engraved grip grooves (the anti-slip top)."))
    comps = [Component("brass_grab_bar", "cyl", (3.175, (x1 - x0) + 10.0), "brass",
                       [Pose((x0 - 5.0, bar_yz[0], bar_yz[1]), (0, 90, 0))])]
    return parts, comps, slots


# ------------------------------------------------------------------ nameplate (demoted: dark, small, on the step)
def nameplate():
    W, H = 146.0, 27.0
    z0 = tW6                                   # stands on the plinth's front step
    zb = z0 + 3.0
    t1 = G.text(NAME, FONT, NAME_CAP, 0.0, zb + H - 4.0 - NAME_CAP, "center", 0.6, W - 14)
    t2 = G.text(EVENT, FONT2, EVENT_CAP, 0.0, zb + 4.0, "center", 0.3, W - 14)
    txt = unary_union([t1, t2])
    insert = G.rrect(W, H, 2.0, -W / 2, zb)
    bez = G.rrect(W + 5.0, H + 5.5, 3.0, -(W + 5.0) / 2, z0)
    tabs = unary_union([G.rect(16.0, tW6 + 2.0, x - 8.0, 0.0) for x in (-48.0, 48.0)])
    parts = [
        Part("plate_bezel", B3, unary_union([bez, tabs]), poses=[upright(0, PLATE_Y + tB3, 0)],
             note="Slim birch frame behind the insert; two tabs through the plinth's front step."),
        Part("plate_insert", W3, insert, engrave=txt, poses=[upright(0, PLATE_Y, 0)],
             note="Walnut insert, engraved dark (a quiet plate, darker than the swimmer's birch); glued centred on "
                  "the bezel."),
    ]
    slots = [G.rect(16.0 + SC, tB3 + SC, x - 8.0 - SC / 2, PLATE_Y - SC / 2) for x in (-48.0, 48.0)]
    return parts, slots, txt


# ------------------------------------------------------------------ build
def foot(x_center, w, y_back, t):
    return G.rect(w + SC, t + SC, x_center - (w + SC) / 2, y_back - t - SC / 2)


def build():
    parts, comps = [], []
    deck_slots, plinth_slots = [], []
    S = ATHLETES[ATHLETE]()
    W = placer(S["outline"], S["hand"])
    outline = W(S["outline"])
    hand = W(S["hand"])
    hand_tip = max(largest(hand).exterior.coords, key=lambda c: c[0])

    # ---- front curl row (in front of the body): crests rise over the thighs, hips and lower chest; the face, cap,
    #      arm and hand stay clear. Held by a low wake tail (two tabs) into the deck at the left; kick splash at the feet.
    def under(x):                                # the figure's underside at x
        c = outline.intersection(box(x - 1.0, -10, x + 1.0, 400))
        return c.bounds[1] if not c.is_empty else DECK_TOP + 30.0
    CX0, CX1, CH = -140.0, -64.0, 30.0
    ua, ub = under(CX0 + 12.0), under(CX1 - 6.0)
    tt = (ub - ua) / (CX1 - 6.0 - CX0 - 12.0)

    def zu(x):                                   # straight underside line under the legs
        return ua + (x - CX0 - 12.0) * tt
    row = curl_row("fishing-trophy/splash_front", CX1 - CX0, CH, (CX0 + CX1) / 2)
    row = affinity.rotate(row, math.degrees(math.atan(tt)), origin=(CX0, 0.0))
    row = affinity.translate(row, 0, zu(CX0) - 16.0)

    def zb(x):                                   # the row's base line: crests rise ~14 mm over the shins and feet
        return zu(x) - 16.0
    wake = chaikin([(CX0 + 40, zb(CX0 + 40) + 6), (CX0 + 6, zb(CX0 + 6) + 6), (CX0 - 2, DECK_TOP + 16),
                    (CX0 - 4, DECK_TOP - 2), (CX0 + 50, DECK_TOP - 2), (CX0 + 46, DECK_TOP + 10)], 3)
    hb = W(S["head"]).bounds
    # kick splash off the feet: two beaded arcs flung up and back, kept over the base
    kx, kz = CX0 + 6.0, zb(CX0 + 6.0) + 14.0
    kick = unary_union([
        bead_arc([(kx, kz), (kx - 3, kz + 8), (kx - 2, kz + 16), (kx + 3, kz + 22)], 3.2, 2.3),
        bead_arc([(kx + 6, kz + 2), (kx + 8, kz + 11), (kx + 13, kz + 18), (kx + 19, kz + 21)], 3.0, 2.2)])
    curl = unary_union([row, wake, kick]).intersection(box(-DECK[0] / 2 + 3.0, DECK_TOP, 400, 400))
    clear = W(S["clear"]).buffer(3.0)
    curl = one_piece(clean(opening(curl.difference(clear), 1.3), 1.1), 1.1)
    curl = G.polys(curl.buffer(0.05).buffer(-0.05))[0] if curl.geom_type != "Polygon" else curl.buffer(0)
    CURL_TABS = (CX0 + 8.0, CX0 + 38.0)
    curl0 = curl
    # white backer: cast white acrylic (through-coloured, costed) glued 0.2 mm behind the curl, 0.8 mm inside its
    # edge and never over the figure: light passes the blue twice and comes back off white, so the front water
    # reads mid blue instead of navy over walnut (no shader change: the stock does it)
    backer = curl.buffer(-0.8, quad_segs=8).difference(outline.buffer(1.0))
    backer = one_piece(clean(backer.intersection(box(-400, DECK_TOP, 400, 400)), 1.1), 1.1)
    curl = with_tabs(curl, CURL_TABS)

    # ---- the wave face behind the hero (the figure stands 12.8 mm in front of it on hidden spacers), with cut
    #      water lines following the crest
    wave_face = wave_shape(WAVES[0])
    hx, hz = (hb[0] + hb[2]) / 2, (hb[1] + hb[3]) / 2
    wave_face = with_tabs(wave_face, WAVES[0]["tabs"])
    wave_lines = water_lines(WAVES[0], wave_face)

    # ---- pins: brass, through the wave face and two hidden spacer discs, blind into the figure under a big
    #      inlay plate (back or suit), so nothing shows from the front
    big = unary_union([W(shp) for n, _, _, shp, _, _ in S["pieces"] if n in ("swim_back", "swim_suit")])
    ov = outline.buffer(-SPACER_R - 1.0).intersection(wave_face.buffer(-SPACER_R - 1.0)).intersection(
        big.buffer(-3.0))
    pins = []
    for xt in range(-140, 90, 2):              # three pins, spread along the body (at least 30 mm apart)
        col = ov.intersection(box(xt - 0.5, -10, xt + 0.5, 400))
        if col.is_empty or col.bounds[3] - col.bounds[1] < 1.0:
            continue
        if all(abs(xt - x) >= 30.0 for x, _ in pins):
            pins.append((float(xt), (col.bounds[1] + col.bounds[3]) / 2))
    pins = [pins[0], pins[len(pins) // 2], pins[-1]] if len(pins) > 3 else pins
    holes = unary_union([G.circle(x, z, 1.525, 24) for x, z in pins])
    # window: the wave face is cut away behind the front curl (below the figure), so the front water is lit from
    # behind through ONE blue sheet, like the crest, instead of reading dark over blue-on-blue and walnut
    window = curl0.buffer(3.0).intersection(wave_face.buffer(-5.0)).intersection(
        box(-400, DECK_TOP + 7.0, 400, 400)).difference(outline.buffer(3.0)).difference(
        unary_union([G.circle(x, z, SPACER_R + 3.0, 32) for x, z in pins]))
    window = opening(window, 2.0)
    if not window.is_empty:
        holes = holes.union(window)
        wave_lines = [g for g in (ln.difference(window.buffer(1.5)) for ln in wave_lines) if not g.is_empty]

    parts.append(Part("hero_swimmer", W6, outline.difference(holes), poses=[upright(0, Y_HERO, 0)],
                      note="Athlete figure, walnut 6.4: the inlay glues on its face (a 1.3 mm walnut keyline shows "
                           "round it). Stands 12.8 mm proud of the wave face on three brass pins, each through two "
                           "hidden walnut spacer discs (blind 4 mm into the figure, under the back and suit plates)."))
    for i, (x, z) in enumerate(pins):
        disc = G.circle(x, z, SPACER_R, 48).difference(G.circle(x, z, 1.525, 24))
        parts.append(Part(f"hero_spacer_{i + 1}", W6, disc,
                          poses=[upright(0, Y_WAVE - tA, 0), upright(0, Y_WAVE - tA - tW6, 0)],
                          note="Two hidden walnut spacer discs on this pin, between the wave face and the figure."))
    notes = {"swim_back": "Birch back and chest (level 1) round the arm; a chest ripple line scored.",
             "swim_suit": "Walnut 3.2 jammers panel (dark against the birch skin).",
             "swim_leg_far": "Birch far leg, kicking down (level 1): thigh, calf, pointed foot; quad, knee, calf and "
                             "ankle lines.",
             "swim_leg_riser": "Hidden birch riser under the near leg.",
             "swim_face": "Birch face in profile, breathing to the side: open mouth engraved, nose and jaw lines.",
             "swim_cap": "Walnut 3.2 swim cap.",
             "swim_arm_riser_1": "Hidden birch riser under the reaching arm (first of two).",
             "swim_shoulder": "Birch trapezius / shoulder-blade muscle (level 2 on the back), lines engraved.",
             "swim_lat": "Birch latissimus sweep (level 2 on the back), one line engraved.",
             "swim_waistband": "Birch jammers waistband glued on the walnut suit (level 2).",
             "swim_leg_near": "Birch near leg, kicking up (level 2 on its riser, proud of the far leg): quad, knee, "
                              "calf and ankle lines.",
             "swim_goggle_strap": "Birch goggle strap (level 2) wrapping the walnut cap at eye level to the back of "
                                  "the head.",
             "swim_goggle_lens": "Blue cast-acrylic goggle lens (level 2) on the eye; same stock as the water.",
             "swim_arm_riser_2": "Hidden birch riser under the reaching arm (second of two).",
             "swim_arm": "Birch reaching arm in one piece, shoulder to fingertips (level 3: proud of the head and the "
                         "back muscle): deltoid, biceps, forearm, wrist, knuckle and finger lines."}
    LEVEL_Y = {1: 0.0, 2: tB3, 3: 2 * tB3}
    for name, mat, level, shp, eng, kerfs in S["pieces"]:
        shp = W(shp)
        if level == 1:
            shp = one_piece(clean(shp, 1.05), 1.05)
            yb = Y_L1
        else:
            yb = Y_L1 - (tW3 if name in ("swim_waistband", "swim_goggle_strap") else LEVEL_Y[level])
        if shp.is_empty:
            continue
        e = W(eng).intersection(shp.buffer(-0.6)) if eng is not None and not eng.is_empty else None
        parts.append(Part(name, mat, shp, engrave=e if e is not None and not e.is_empty else None,
                          open_cuts=[W(k) for k in kerfs], poses=[upright(0, yb, 0)], note=notes[name]))

    splash, splash_tab = touch_splash(hand_tip)
    elem = [("curl_front", Y_SHEET, curl, CURL_TABS,
             "Front curl row (blue) in front of the legs: crests over the thighs, a kick splash off the feet; the "
             "low wake tail carries both tabs into the deck."),
            ("curl_backer", Y_SHEET + tAW + 0.2, backer, (),
             "White cast-acrylic backer glued flat behind the front curl row: the light ground that keeps the "
             "honest translucent blue reading blue over the walnut deck; it stops 1 mm short of the figure and "
             "stands on the deck."),
            ("wave_face", Y_WAVE, wave_face.difference(holes), WAVES[0]["tabs"],
             "The wave face behind the swimmer: three rows of cut water lines (open kerf cuts) follow the crest; "
             "two tabs; the figure's three pins pass through it."),
            ("touch_splash", Y_WAVE, splash, (),
             "Blue spray where the hand touches the wall; its tab goes through the near block side.")]
    for name, yb, shp, txs, note in elem:
        parts.append(Part(name, WH if name == "curl_backer" else BL, shp,
                          open_cuts=wave_lines if name == "wave_face" else [],
                          poses=[upright(0, yb, 0)], note=note))
        for x in txs:
            deck_slots.append(foot(x, ELEM_TAB_W, yb, tA))
    for w, yb in zip(WAVES[1:], Y_RIBBONS):
        band = ribbon(wave_shape(w))
        # slimmed: the hidden foot along the deck is cut away between the left tab and the right side; the right
        # tab moves under the band's own right side, so the ribbon is one C-shaped piece standing on two tabs
        lowx = band.intersection(box(-400, 0, 400, DECK_TOP + 3.0)).bounds
        xr = round(lowx[2] - ELEM_TAB_W / 2 - 3.0, 1)
        xl = w["tabs"][0]
        band = one_piece(band.difference(box(xl + ELEM_TAB_W / 2 + 6.0, 0, xr - ELEM_TAB_W / 2 - 12.0,
                                             DECK_TOP + RIBBON_BAND + 1.5)), 1.1)
        w = dict(w, tabs=(xl, xr))
        shp = with_tabs(band, w["tabs"])
        parts.append(Part(w["name"], BL, shp, open_cuts=water_lines(w, shp, offsets=(7.5,), seg=26.0, gap=8.0),
                          poses=[upright(0, yb, 0)],
                          note="Stacked wave ribbon behind the swimmer (outline band) with a dashed cut water line: "
                               "two tabs into the deck."))
        for x in w["tabs"]:
            deck_slots.append(foot(x, ELEM_TAB_W, yb, tA))

    bparts, bcomps, bslots = starting_block(splash_tab)
    parts += bparts
    comps += bcomps
    deck_slots += bslots

    pparts, pslots, ptxt = nameplate()
    parts += pparts
    plinth_slots += pslots

    for x, z in pins:
        comps.append(Component("brass_dowel_pin", "cyl", (1.5, PIN_L), "brass",
                               [Pose((x, Y_WAVE, z), (90, 0, 0))]))

    pw, pd, pr = PLINTH
    sw, sd, sr = STRIPE
    dw, dd, dr = DECK
    slots = unary_union(deck_slots)
    deck_shape = G.rrect(dw, dd, dr, -dw / 2, -dd / 2, res=16).difference(slots)
    ry = -dd / 2 + 4.5                                     # lane rope along the deck's front edge
    floats = [oval(x, ry, 3.0, 1.7) for x in [-dw / 2 + 10 + 7.0 * i for i in range(int((dw - 20) / 7.0) + 1)]]
    cord = LineString([(-dw / 2 + 8, ry), (dw / 2 - 8, ry)]).buffer(0.35)
    lane_rope = unary_union(floats + [cord]).intersection(deck_shape.buffer(-1.0)).difference(
        unary_union([G.circle(x, ry, 1.0, 8) for x in []]))
    parts += [
        Part("base_plinth", W6, G.rrect(pw, pd, pr, -pw / 2, -pd / 2, res=16).difference(unary_union(plinth_slots)),
             poses=[flat(0, 0, 0)], note="Bottom walnut layer (the wide step); the nameplate tabs go through it."),
        Part("base_stripe", B3, G.rrect(sw, sd, sr, -sw / 2, -sd / 2, res=16).difference(slots),
             poses=[flat(0, 0, Z_STRIPE)], note="Birch stripe (the pale line round the base); same slots as the deck."),
        Part("base_deck", W3, deck_shape, engrave=lane_rope,
             poses=[flat(0, 0, Z_DECK)], note="Top walnut 3.2 deck with every socket slot; a lane rope (a row of "
                                              "engraved floats with a centre cord) runs along its front edge."),
    ]
    return parts, comps, dict(plate_text=ptxt, pins=pins, hand_tip=hand_tip)


# ------------------------------------------------------------------ costing
EXTRAS_COST = 9.5
EXTRAS = (EXTRAS_COST, "3 brass dowel pins 3 x 20 mm (through the wave face and spacers, blind in the figure), 1 brass tube 1/4 in x 50 mm (grab bar), wood glue + acrylic-safe "
          "CA, 4 felt pads, 360 x 180 x 240 kit box + foam + assembly card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def _fitted_cap(text, font, cap, tracking, max_w):
    """Cap height G.text ends up using once `text` is shrunk to fit max_w (same rule as nameplate())."""
    g = G.text(text, font, cap, 0.0, 0.0, "center", tracking)
    w = g.bounds[2] - g.bounds[0] if not g.is_empty else 0.0
    return cap * min(1.0, max_w / w) if w > 0 else cap


def personalize(fields, outdir=None):
    """personalize.py hook (PERSONALIZATION.md): the nameplate insert (name, event + time or year) and the birch
    lane plate. Runs build() with the order's text in place of NAME / EVENT / LANE and puts the module defaults
    back, so run_kits output is unchanged. Returns the two engraved parts; writes no files itself."""
    global NAME, EVENT, LANE
    keep = (NAME, EVENT, LANE)
    NAME = (fields.get("name") or "").strip() or keep[0]
    EVENT = (fields.get("event") or "").strip()
    LANE = (fields.get("lane") or "").strip() or keep[2]
    try:
        parts, _, _ = build()
        caps = {"name": _fitted_cap(NAME, FONT, NAME_CAP, 0.6, 146.0 - 14),
                "event": _fitted_cap(EVENT, FONT2, EVENT_CAP, 0.3, 146.0 - 14) if EVENT else EVENT_CAP,
                "lane": _fitted_cap(LANE, FONT, 20.0, 0.0, 23.2 - 3.0)}
    finally:
        NAME, EVENT, LANE = keep
    pick = [p for p in parts if p.name in ("plate_insert", "block_lane_plate")]
    if len(pick) != 2:
        raise ValueError("nameplate / lane plate not built")
    ok = all(p.engrave is not None and p.engrave.within(p.shape.buffer(-1.0)) for p in pick)
    return dict(parts=pick, caps=caps, checks={"layout": bool(ok)},
                info={k + "_cap_mm": round(v, 2) for k, v in caps.items()})


@product
def sport_hero_trophy():
    parts, comps, info = build()
    summary = (f"Sport Hero Trophy, swimmer: {PLINTH[0]:.0f} x {PLINTH[1]:.0f} mm stepped walnut/birch base with an "
               f"engraved lane rope, about 209 mm tall. A layered freestyle swimmer in adult proportion stands 13 mm "
               f"proud of a translucent blue cast-acrylic wave (cut water lines, two stacked ribbons behind): walnut "
               f"figure with a birch back, stacked shoulder and lat muscle, the reaching arm on its own top layer, "
               f"face in profile breathing to the side, walnut cap with goggles (birch strap, blue lens), walnut "
               f"jammers and flutter-kicking legs; a blue curl and kick splash on a white backer in front of the "
               f"legs, and the fingertips touch the starting block (lane {LANE}, engraved birch tread, brass grab "
               f"bar); a slim walnut nameplate in a birch frame on the front step: {NAME} / {EVENT}.")
    return Product(
        SLUG, "Sport Hero Trophy (Swimmer)", PRICE, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["3 x brass dowel pin, 3 mm x 20 mm (ISO 2338), trimmed to 19.8 mm",
                  "1 x brass tube 1/4 in (6.35 mm) x 50 mm (starting-block grab bar)",
                  "Wood glue 10 ml + acrylic-safe CA 3 g", "4 x 10 mm felt pads"],
        assembly=[
            "1. Base: glue base_stripe on base_plinth, then base_deck on the stripe, with a few dry tabs pushed "
            "through so the slots line up; clamp flat (8 min).",
            "2. Nameplate: glue plate_insert centred on plate_bezel; push the bezel's two tabs into the plinth's "
            "front-step slots and glue (3 min).",
            "3. Figure, level 1 (wood glue, inside the 1.3 mm walnut keyline; follow the proof): swim_back, "
            "swim_suit, swim_leg_far, swim_leg_riser, swim_face, swim_cap, swim_arm_riser_1 (7 pieces, 9 min).",
            "4. Level 2: swim_shoulder and swim_lat on the back, swim_waistband on the suit, swim_leg_near on its "
            "riser, swim_goggle_strap across the cap, swim_arm_riser_2 on riser 1; swim_goggle_lens on the eye with "
            "a drop of CA (7 pieces, 9 min).",
            "5. Level 3: swim_arm on the two risers, shoulder to fingertips (1 piece, 1 min). Press flat 10 min.",
            "6. Press the 3 brass pins 4 mm into the blind holes in the back of hero_swimmer; slide two hero_spacer "
            "discs onto each pin; push the wave_face holes over the pins (they end flush with its back), its two "
            "tabs into the deck, and glue (6 min).",
            "7. Behind it: wave_ribbon_1, then wave_ribbon_2, tabs into their deck slots (2 min).",
            "8. Starting block: both sides into the deck, block_face between them, block_lane_plate on the face, "
            "the brass tube through the two front lugs; push the touch_splash tab through the near side's mortise; "
            "then block_platform across the top and block_tread on it (10 min).",
            "9. In front: glue curl_backer (white) flat to the back of curl_front with CA, 1 mm inside its edge; "
            "push both curl_front tabs into the two front-left deck slots (4 min).",
            "10. Felt pads under the plinth; final check against the proof (2 min).",
        ],
        sample_text=f"{NAME} / {EVENT} / lane {LANE}",
        personalization="Nameplate: name (line 1) and event + time or year (line 2); lane number.",
        process_notes="Anchor-class rebuild (family 1, sports trophies); athlete interface and stack in "
                      "05_3D_Models/sport-hero-trophy/BUILD_NOTES.md.",
    )


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), sum(p.qty for p in parts), info["pins"], info["hand_tip"])
