"""Advanced flat-pack kit: layered violin trophy in a slot-in walnut A-frame stand, with a bow.

Concept: 09_Ideabook/concepts/round4/30-violin.png (round4/PROMPT.md concept 30).
Sister product of kit_guitar_trophy.py (same laminated neck spine, brass posts, A-frame stand).

FIX 2026-10-29 (audit 1 #27): the body outline and f-holes are traced Codex line art
(art/violin-trophy/body.png: true violin outline with C-bouts and 4 corners; fhole.png),
the rib stack is deeper (3 walnut rib layers + 2 birch accent layers, 37 mm body instead of
29 mm), and maple is replaced by Baltic birch (Pololu has no maple). Previous version:
_replaced/kit_violin_trophy_pre_fix.py.

Violin body = stacked layers glued by the customer, back to front:
  walnut 3 back / walnut 6 rib / birch 3 accent / walnut 6 rib / birch 3 accent / walnut 6 rib /
  birch 6 core (rib ring + end block + top block + neck + head tenon = the neck spine) /
  birch 3 top with cut-through f-holes and engraved purfling.
The walnut rib and birch accent layers are solid (the inside is hidden); the f-holes are also
cut through the core so they show dark walnut behind them.
Neck = core + birch 3 neck filler + walnut 6 fingerboard (laminated beam).
Head = 5 layers standing across the neck (walnut 3 cheek, birch 3, walnut 6, birch 3,
walnut 3 cheek) that slip over the core tenon; the three middle layers form the open
pegbox. Stepped volute discs on each cheek; 4 walnut peg discs on 3 mm brass shafts.
Stand = 2 A-frame ends with cradles, 2 rails, deck, engraved birch plate; a slot-in
collar on the right end holds the laser-cut bow (walnut stick + white acrylic hair).

Violin 2D coordinates: x across (0 = centre line), y up from the body bottom.
World: front faces -Y, body bottom at z = Z0. Head layers: u = world y, v = up from the nut.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product
from trace_art import art

SC = SLOT_CLEARANCE
tW3, tW6, tM3, tM6 = T("walnut_3"), T("walnut_6"), T("birch_3"), T("birch_6")   # tM* = birch layers
tA3 = T("acrylic_white_3")

# ------------------------------------------------------------------ key dimensions (mm)
DECK_TOP = 40.0
Z0 = DECK_TOP + 6.0          # body bottom (end pin visible in the 6 mm gap)
LB = 215.0                   # body length
NECK_Y0 = 150.0              # fingerboard end / neck tongue start (inside the body)
NUT_Y = 293.0
NECK_HW0, NECK_HW1 = 9.0, 7.5
FB_HW0, FB_HW1 = 12.0, 7.5
HEAD_TOP = 75.0              # scroll top above the nut
Z_NUT = Z0 + NUT_Y
TENON_H = 12.0
BRIDGE_Y = 121.0             # between the f-hole nicks
BRIDGE_H = 10.0
TAIL_HOLE_Y = 74.0

# Y stack (front faces -Y)
Y_TOPF = -14.4                       # top plate front face
Y_FB = Y_TOPF - tW6                  # fingerboard front face (-20.8)
Y_CORE_F, Y_CORE_B = Y_TOPF + tM3, Y_TOPF + tM3 + tM6     # -11.2, -4.8
RIB_SEQ = ["walnut_6", "birch_3", "walnut_6", "birch_3", "walnut_6"]   # behind the core, front to back
Y_BACK = Y_CORE_B + sum(T(m) for m in RIB_SEQ) + tW3             # back face of the walnut back

STRING_X_TAIL = [-8.25, -2.75, 2.75, 8.25]
STRING_X_BRIDGE = [-9.0, -3.0, 3.0, 9.0]
STRING_X_NUT = [-5.1, -1.7, 1.7, 5.1]
# pegs: (string index, v above nut, side)  side +1 = right (+x)
PEGS = [(3, 20.0, 1), (2, 36.0, 1), (1, 28.0, -1), (0, 44.0, -1)]
PEG_U = -11.0
HEAD_HW = tW3 + tM3 + tW6 / 2        # 5 layers: 3.2 + 3.0 + 6.4 + 3.0 + 3.2
SCROLL_C, SCROLL_R = (-7.0, 62.0), 13.0


# ------------------------------------------------------------------ helpers
def chaikin(pts, n=4):
    for _ in range(n):
        new = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            new += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = new
    return Polygon(pts)


def fillet(g, r):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def round_convex(g, r):
    return g.buffer(-r, quad_segs=8).buffer(r, quad_segs=8)


def lerp(a, b, t):
    return a + (b - a) * t


def neck_hw(y):
    return lerp(NECK_HW0, NECK_HW1, (y - NECK_Y0) / (NUT_Y - NECK_Y0))


def neck_strip(y0, y1):
    return Polygon([(-neck_hw(y0), y0), (neck_hw(y0), y0), (neck_hw(y1), y1), (-neck_hw(y1), y1)])


# ------------------------------------------------------------------ body
def body_outline():
    """Traced violin outline (C-bouts + 4 corners), 215 mm long, symmetric about x = 0."""
    g = art("violin-trophy/body", height=LB, cx=0.0, cy=LB / 2)
    half = g.intersection(box(0, -1, 200, LB + 1))
    g = unary_union([half, affinity.scale(half, -1, 1, origin=(0, 0))])    # exact symmetry
    return fillet(g.buffer(0.05), 0.6)


BODY = body_outline()
RING = BODY.difference(BODY.buffer(-9.0))


def bezier(p0, p1, p2, p3, n=60):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
                    a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


F_CX, F_CY, F_H = 16.5, 121.0, 54.0     # right f-hole centre and height (traced fhole.png)


def f_hole(side):
    shape = art("violin-trophy/fhole", height=F_H, cx=F_CX, cy=F_CY)
    shape = shape.buffer(0.2).buffer(-0.2)
    return shape if side > 0 else affinity.scale(shape, -1, 1, origin=(0, 0))


F_HOLES = unary_union([f_hole(1), f_hole(-1)])
KNOT_POCKET = G.rrect(24, 9, 2, -12, TAIL_HOLE_Y - 4.5)


def tailpiece_outline():
    return chaikin([(-5.5, 22), (5.5, 22), (13.8, 72), (12.5, 80), (0, 82), (-12.5, 80), (-13.8, 72)], 3)


def fingerboard_outline():
    y0 = NECK_Y0
    pts = [(-FB_HW1, NUT_Y), (-FB_HW0, y0 + 6), (-FB_HW0 + 2, y0), (FB_HW0 - 2, y0), (FB_HW0, y0 + 6),
           (FB_HW1, NUT_Y)]
    return fillet(Polygon(pts), 0.8)


def bridge_outline():
    top = [(x, 8.6 + 1.4 * (1 - (x / 13.0) ** 2)) for x in [13 - 26 * i / 24 for i in range(25)]]
    # centre arch between the feet, from (-6, 0) over (0, 2) to (6, 0)
    arch = [(-6 * math.cos(math.pi * i / 12), 2.0 * math.sin(math.pi * i / 12)) for i in range(13)]
    pts = [(11, 0), (10, 3), (8.6, 4.6), (11.5, 7.0)] + top + \
          [(-11.5, 7.0), (-8.6, 4.6), (-10, 3), (-11, 0)] + arch[1:-1][::-1][::-1] + [(6, 0)]
    g = Polygon(pts).buffer(0)
    heart = G.circle(0, 6.0, 1.2, 32)
    return fillet(g, 0.3).difference(heart)


# ------------------------------------------------------------------ head (u = world y, v = up from nut)
def head_profile():
    pegbox = Polygon([(-19, 0), (-1, 0), (0, 52), (-17, 52)])
    scroll = G.circle(SCROLL_C[0], SCROLL_C[1], SCROLL_R, 96)
    throat = Polygon([(-17, 46), (0, 46), (2, 58), (-19, 58)])
    return fillet(unary_union([pegbox, scroll, throat]), 1.2)


HEAD = head_profile()
TENON_NOTCH = box(Y_CORE_F - SC / 2, -1, Y_CORE_B + SC / 2, TENON_H)
CAVITY = unary_union([box(-30, -1, Y_CORE_F - SC / 2, 15.0),
                      G.rrect(24, 37, 3, -30, 13.0).intersection(box(-30, 13, -6, 50))])
PEG_HOLES = unary_union([G.circle(PEG_U, v, 1.6, 32) for _, v, _ in PEGS])


def cheek_shape():
    s = HEAD.difference(TENON_NOTCH).difference(PEG_HOLES)
    eng = s.buffer(-1.5).difference(s.buffer(-2.2))
    eng = eng.difference(G.circle(*SCROLL_C, 10.8, 64))      # under the volute discs
    eng = eng.difference(box(-30, -2, 10, 3.5))               # no groove along the glued base
    return s, eng


def spiral_eng(r0, r1, turns, w=0.7, start=-90):
    pts = []
    n = int(120 * turns)
    for i in range(n + 1):
        t = i / n
        a = math.radians(start) + 2 * math.pi * turns * t
        r = r0 + (r1 - r0) * t
        pts.append((r * math.cos(a), r * math.sin(a)))
    return LineString(pts).buffer(w / 2, quad_segs=4)


# ------------------------------------------------------------------ violin parts
def violin_parts():
    parts = []
    parts.append(Part("body_back", "walnut_3", BODY, poses=[upright(0, Y_BACK, Z0)],
                      note="Layer 1 (rear). Glue the eight body layers edge-aligned, back to front."))
    rib_poses = {"walnut_6": [], "birch_3": []}
    y = Y_CORE_B
    for m in RIB_SEQ:
        y += T(m)
        rib_poses[m].append(upright(0, y, Z0))
    parts.append(Part("rib_layer", "walnut_6", BODY, poses=rib_poses["walnut_6"],
                      note="Layers 2, 4 and 6: solid walnut rib layers (the deep laminated rib stack)."))
    parts.append(Part("rib_accent", "birch_3", BODY, poses=rib_poses["birch_3"],
                      note="Layers 3 and 5: thin birch accent layers between the walnut ribs."))
    # core = neck spine
    end_block = BODY.intersection(box(-16, -1, 16, 22))
    top_block = BODY.intersection(box(-100, 188, 100, 300))
    tenon = box(-HEAD_HW, NUT_Y - 1, HEAD_HW, NUT_Y + TENON_H - 0.2)
    core = fillet(unary_union([RING, end_block, top_block, neck_strip(NECK_Y0, NUT_Y), tenon]), 1.0)
    core = core.difference(box(-1.95, -5, 1.95, 8.0))         # end-pin press notch (4 mm rod)
    core = core.difference(F_HOLES.buffer(0.8))                # f-holes show the dark walnut rib behind
    parts.append(Part("core_spine", "birch_6", core, poses=[upright(0, Y_CORE_B, Z0)],
                      note="Layer 7: birch core = rib ring + neck + head tenon in one piece (the neck spine)."))
    top_eng = BODY.buffer(-3.0).difference(BODY.buffer(-3.8))
    parts.append(Part("top_plate", "birch_3", BODY.difference(unary_union([F_HOLES, KNOT_POCKET])),
                      engrave=top_eng, poses=[upright(0, Y_CORE_F, Z0)],
                      note="Layer 8 (front): f-holes cut through, purfling line engraved."))
    filler = neck_strip(NECK_Y0, NUT_Y).difference(BODY.buffer(0.01))
    filler = max(G.polys(filler), key=lambda p: p.area)
    parts.append(Part("neck_filler", "birch_3", filler, poses=[upright(0, Y_CORE_F, Z0)],
                      note="Glue on the neck front, level with the top plate."))
    parts.append(Part("fingerboard", "walnut_6", fingerboard_outline(), poses=[upright(0, Y_TOPF, Z0)],
                      note="Glue over the neck filler and the top plate."))
    parts.append(Part("nut", "birch_3", G.rrect(15, 5.5, 0.8),
                      poses=[upright(-7.5, Y_FB, Z_NUT - 4.0)],
                      note="Glue across the top end of the fingerboard."))
    tp_holes = unary_union([G.circle(x, TAIL_HOLE_Y, 1.575, 32) for x in STRING_X_TAIL])
    parts.append(Part("tailpiece", "walnut_6", tailpiece_outline().difference(tp_holes),
                      poses=[upright(0, Y_TOPF, Z0)],
                      note="Brass eyelet tubes press into the 4 holes; string ball-ends sit in the pocket behind."))
    parts.append(Part("bridge", "birch_3", bridge_outline(),
                      poses=[Pose((0, Y_TOPF, Z0 + BRIDGE_Y + tM3 / 2), (180, 0, 0))],
                      note="Stands on edge between the f-hole notches; a drop of glue under the feet."))
    # head layers
    hp = HEAD.difference(TENON_NOTCH)
    center = hp.difference(CAVITY)
    cheek, cheek_eng = cheek_shape()
    cheek_l = affinity.scale(cheek, -1, 1, origin=(0, 0))
    cheek_l_eng = affinity.scale(cheek_eng, -1, 1, origin=(0, 0))
    parts.append(Part("head_center", "walnut_6", center,
                      poses=[Pose((-tW6 / 2, 0, Z_NUT), (90, 0, 90))],
                      note="Middle head layer (open pegbox)."))
    parts.append(Part("head_liner", "birch_3", center,
                      poses=[Pose((-tW6 / 2 - tM3, 0, Z_NUT), (90, 0, 90)),
                             Pose((tW6 / 2, 0, Z_NUT), (90, 0, 90))],
                      note="Birch head layers either side of the walnut middle layer."))
    xc = tW6 / 2 + tM3
    parts.append(Part("head_cheek_right", "walnut_3", cheek, engrave=cheek_eng,
                      poses=[Pose((xc, 0, Z_NUT), (90, 0, 90))],
                      note="Outer pegbox wall, groove side out. 4 peg holes."))
    parts.append(Part("head_cheek_left", "walnut_3", cheek_l, engrave=cheek_l_eng,
                      poses=[Pose((-xc, 0, Z_NUT), (90, 0, -90))],
                      note="Outer pegbox wall (mirror of the right), groove side out."))
    vol = G.circle(0, 0, 10.5, 96)
    vol_eng = spiral_eng(9.7, 7.4, 0.85)
    eye = G.circle(0, 0, 6.0, 64)
    eye_eng = spiral_eng(4.8, 2.0, 0.8, w=0.6, start=0)
    vu, vv = SCROLL_C
    parts.append(Part("volute_disc", "birch_3", vol, engrave=vol_eng,
                      poses=[Pose((HEAD_HW, vu, Z_NUT + vv), (90, 0, 90)),
                             Pose((-HEAD_HW, vu, Z_NUT + vv), (90, 0, -90))],
                      note="Glue centred on the scroll of each cheek."))
    parts.append(Part("volute_eye", "walnut_3", eye, engrave=eye_eng,
                      poses=[Pose((HEAD_HW + tM3, vu, Z_NUT + vv), (90, 0, 90)),
                             Pose((-HEAD_HW - tM3, vu, Z_NUT + vv), (90, 0, -90))],
                      note="Glue centred on the volute disc."))
    peg = G.circle(0, 0, 7.0, 64).difference(G.circle(0, 0, 1.45, 24))
    peg_eng = G.ring(G.circle(0, 0, 5.6, 64), G.circle(0, 0, 4.9, 64))
    poses = []
    for _, v, side in PEGS:
        x0 = side * (HEAD_HW + 5.0)
        poses.append(Pose((x0, PEG_U, Z_NUT + v), (90, 0, 90 if side > 0 else -90)))
    parts.append(Part("peg", "walnut_6", peg, engrave=peg_eng, poses=poses,
                      note="Press onto the brass peg shafts (2.9 mm hole)."))
    return parts


# ------------------------------------------------------------------ stand + bow
BOW_L = 420.0
BOW_TILT = 6.0
BOW_YB = 4.8                 # back face of the bow stick


def bow_shapes():
    L = BOW_L
    button = G.rrect(6.4, 14, 2.0, -3.2, 0)
    frog = Polygon([(3.2, 12), (3.2, 44), (-2, 46), (-17, 40), (-17, 16), (-12, 12)])
    left, right = [], []
    y0, y1 = 12.0, L - 26.0
    for i in range(61):
        y = lerp(y0, y1, i / 60)
        f = (y - y0) / (y1 - y0)
        cx = -2.5 * math.sin(math.pi * f)
        hw = 3.2 - 1.1 * f
        left.append((cx - hw, y))
        right.append((cx + hw, y))
    stick = Polygon(right + left[::-1])
    tip = Polygon([(2.3, L - 34), (2.4, L - 3), (0, L), (-5, L - 2.5), (-15.5, L - 16),
                   (-15.5, L - 25), (-10, L - 25), (-2.5, L - 34)])
    body = fillet(unary_union([button, frog, stick, tip]), 0.6)
    hair = G.rect(4.0, (L - 18) - 20, -15.0, 20.0)
    slide = G.rrect(10, 14, 1.5, -9.5, 22)
    slide_eng = G.ring(G.circle(-4.5, 29, 2.2, 32), G.circle(-4.5, 29, 1.5, 32))
    return body, hair, slide, slide_eng


def to_world_xz(g, x0, z0):
    return affinity.translate(affinity.rotate(g, BOW_TILT, origin=(0, 0)), x0, z0)


def stand_parts():
    hw = max(abs(BODY.bounds[0]), BODY.bounds[2])
    XI = round(hw - 8.0, 1)
    XO = XI + tW6
    proud = 3.0
    gap = (Y_BACK - Y_TOPF) + 0.4
    y_contact = BODY.intersection(box(XI, -10, XO, 120)).bounds[1]
    cradle_z = Z0 + y_contact
    rail_y0, rail_y1 = 34.0, 34.0 + tW6
    rail_z0, rail_z1 = 2.0, DECK_TOP + 4.0
    ten_z0, ten_z1 = 8.0, 36.0
    deck_z0 = DECK_TOP - tW6
    span = 2 * XI
    tl = tW6 + proud
    rail = unary_union([G.rect(span, rail_z1 - rail_z0, -XI, rail_z0),
                        G.rect(tl, ten_z1 - ten_z0, -XI - tl, ten_z0),
                        G.rect(tl, ten_z1 - ten_z0, XI, ten_z0)])
    rail = fillet(rail, 0.5)
    deck_hw = rail_y0 - 0.2
    deck = unary_union([G.rect(span, 2 * deck_hw, -XI, -deck_hw),
                        G.rect(tl, 20, -XI - tl, -10), G.rect(tl, 20, XI, -10)])
    pin_y = (Y_CORE_F + Y_CORE_B) / 2
    deck = deck.difference(G.circle(0, pin_y, 2.2, 32))

    # A-frame end (local u = world y, v = z)
    foot, top_hw = 58.0, 30.0
    end_h = Z0 + 50.0
    end = Polygon([(-foot, 0), (foot, 0), (top_hw, end_h), (-top_hw, end_h)])
    end = end.difference(G.rrect(2 * foot - 30, 6, 2, -foot + 15, -2))
    cradle = box(-gap / 2, cradle_z, gap / 2, end_h + 10)
    end = round_convex(end.difference(cradle), 4.0)
    mort = unary_union([box(s * (rail_y0 + rail_y1) / 2 - (tW6 + SC) / 2, ten_z0 - SC / 2,
                            s * (rail_y0 + rail_y1) / 2 + (tW6 + SC) / 2, ten_z1 + SC / 2) for s in (-1, 1)]
                       + [box(-10 - SC / 2, deck_z0 - SC / 2, 10 + SC / 2, DECK_TOP + SC / 2)])
    end_l = end.difference(mort)
    z_c = 72.0
    tab_u = (18.5, 25.5)
    coll_mort = unary_union([box(s * tab_u[0] - SC / 2 if s > 0 else -tab_u[1] - SC / 2, z_c - SC / 2,
                                 s * tab_u[1] + SC / 2 if s > 0 else -tab_u[0] + SC / 2, z_c + tW6 + SC / 2)
                             for s in (-1, 1)])
    end_r = end_l.difference(coll_mort)

    # bow placement
    body, hair, slide, slide_eng = bow_shapes()
    allb = unary_union([body, hair, slide])
    rot = affinity.rotate(allb, BOW_TILT, origin=(0, 0))
    z0 = -rot.bounds[1] + 0.05
    # stick centre (local x ~ -1.2 near the collar) at world x = XO + 26
    ly = (z_c + 3.2 - z0) / math.cos(math.radians(BOW_TILT))
    lx = -2.5 * math.sin(math.pi * (ly - 12) / (BOW_L - 38))
    a = math.radians(BOW_TILT)
    x0 = XO + 26.0 - (lx * math.cos(a) - ly * math.sin(a))
    sx = x0 + lx * math.cos(a) - ly * math.sin(a)        # = XO + 26
    slot = G.rrect(26.0, 12.0, 2.0, sx - 20.0, BOW_YB - tW6 - tA3 - 1.4)
    coll_main = Polygon([(XO, -28), (XO + 36, -28), (XO + 44, -18), (XO + 44, 18), (XO + 36, 28), (XO, 28)])
    coll_main = round_convex(coll_main, 5.0)
    tabs = unary_union([box(XI, s * tab_u[0] if s > 0 else -tab_u[1], XO + 1,
                            s * tab_u[1] if s > 0 else -tab_u[0]) for s in (-1, 1)])
    collar = unary_union([coll_main, tabs]).difference(slot)

    # name plate
    pw, ph = min(112.0, 2 * XI - 6.0), 30.0      # plate fits within the front rail
    plate = G.rrect(pw, ph, 2.0)
    txt = unary_union([
        G.text("ALL-STATE ORCHESTRA", "serif_bold", 6.0, pw / 2, 17.0, "center", 0.3, pw - 10),
        G.text("2026 — FIRST CHAIR", "serif_bold", 6.0, pw / 2, 6.8, "center", 0.3, pw - 10),
    ])
    plate_eng = unary_union([txt, G.border_line(pw, ph, 2.0, 0.5, r=1.2)])

    parts = [
        Part("stand_end_left", "walnut_6", end_l, poses=[Pose((-XO, 0, 0), (90, 0, 90))],
             note="A-frame end. Rail and deck tenons go through; the violin's lower bout sits in the cradle."),
        Part("stand_end_right", "walnut_6", end_r, poses=[Pose((XI, 0, 0), (90, 0, 90))],
             note="A-frame end with two extra mortises for the bow collar."),
        Part("stand_rail", "walnut_6", rail,
             poses=[upright(0, -rail_y0, 0), upright(0, rail_y1, 0)],
             note="Front and back rail (same part). The name plate goes on the front one."),
        Part("stand_deck", "walnut_6", deck, poses=[flat(0, 0, deck_z0)],
             note="Deck between the rails; the brass end pin drops into its hole."),
        Part("name_plate", "birch_3", plate, engrave=plate_eng,
             poses=[upright(-pw / 2, -rail_y1, (rail_z0 + rail_z1) / 2 - ph / 2)],
             note="Glue centred on the front rail."),
        Part("bow_collar", "walnut_6", collar, poses=[flat(0, 0, z_c)],
             note="Tabs push into the right end plate; the bow drops through the slot."),
        Part("bow_stick", "walnut_6", body, poses=[Pose((x0, BOW_YB, z0), (90, -BOW_TILT, 0))],
             note="Bow stick with head and frog. Thin part: handle with care, keep it in the sheet until assembly."),
        Part("bow_hair", "acrylic_white_3", hair, poses=[Pose((x0, BOW_YB - tW6, z0), (90, -BOW_TILT, 0))],
             note="White acrylic hair strip; glue its ends on the front of the frog and the head (CA gel)."),
        Part("bow_slide", "birch_3", slide, engrave=slide_eng,
             poses=[Pose((x0, BOW_YB - tW6, z0), (90, -BOW_TILT, 0))],
             note="Frog slide, glued on the frog front."),
    ]
    d = dict(XI=XI, XO=XO, outer_x=XO + proud, foot=foot, end_h=end_h, pin_y=pin_y,
             bow_right=to_world_xz(allb, x0, z0).bounds[2], bow_top=to_world_xz(allb, x0, z0).bounds[3])
    return parts, d


def components(d):
    comps = []

    def seg(name, p0, p1, r=0.25):
        dx, dy, dz = (p1[i] - p0[i] for i in range(3))
        L = math.sqrt(dx * dx + dy * dy + dz * dz)
        b = math.degrees(math.asin(-dy / L))
        a = math.degrees(math.atan2(dx, dz))
        return Component(name, "cyl", (r, L), "brushed_alu", [Pose(tuple(p0), (b, a, 0))])

    y_tube = Y_TOPF - tW6 - tM3          # tube top (3.2 mm proud of the tailpiece)
    y_bridge = Y_TOPF - BRIDGE_H - 0.3
    y_nut = Y_FB - tM3 - 0.3
    for i in range(4):
        pt = (STRING_X_TAIL[i], y_tube, Z0 + TAIL_HOLE_Y)
        pb = (STRING_X_BRIDGE[i], y_bridge, Z0 + BRIDGE_Y)
        pn = (STRING_X_NUT[i], y_nut, Z_NUT + 1.2)
        v = [p[1] for p in PEGS if p[0] == i][0]
        pr = (STRING_X_NUT[i], PEG_U - 1.6, Z_NUT + v + 1.0)
        comps += [seg(f"string_{i + 1}_tail", pt, pb), seg(f"string_{i + 1}", pb, pn),
                  seg(f"string_{i + 1}_head", pn, pr)]
    comps.append(Component("eyelet_tube", "cyl", (1.59, tW6 + tM3), "brass",
                           [Pose((x, Y_TOPF, Z0 + TAIL_HOLE_Y), (90, 0, 0)) for x in STRING_X_TAIL]))
    shaft_l = 2 * HEAD_HW + 5.0 + tW6
    comps.append(Component("peg_shaft", "cyl", (1.5, shaft_l), "brass",
                           [Pose((-HEAD_HW if s > 0 else -HEAD_HW - 5.0 - tW6, PEG_U, Z_NUT + v), (0, 90, 0))
                            for _, v, s in PEGS]))
    comps.append(Component("end_pin", "cyl", (2.0, 20.0), "brass",
                           [Pose((0, d["pin_y"], Z0 + 8.0 - 20.0))]))
    return comps


FULFILMENT = """
## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave all sheets (walnut 6.4 and 3.2 + white acrylic 3 at Ponoko; Baltic birch 6 and 3 at Pololu), parts left in the sheet on micro-tabs | Fabricators (Ponoko + Pololu) | Send the `.svg` files. Laser edges are the finish: no sanding, stain or paint by us. All engraving is on the top (front) face as drawn. Keep the bow stick and hair strip in their sheets (they are long and thin). |
| Pack the boards, hardware bag and QR assembly card | Fabricator | Needs the hardware bag in stock (below). |
| Hardware bag: 4 single plain-steel guitar strings .010 in (ball end), 3 mm brass rod (4 x 30 mm), 4 mm brass rod (1 x 20 mm), 1/8 in brass tube (4 x 10 mm), 4 felt pads, wood glue 15 ml, CA gel 2 g | Hardware supplier (any hobby brass rod/tube, e.g. K&S stock cut to length; guitar strings from any music supplier) | Drop-ship as a pre-packed bag or stocked by the fabricator. All catalog-standard sizes. |
| Personalised plate text | Andrew -> fabricator | Edit the two plate lines in `kit_violin_trophy.py`, run `python run_kits.py violin-trophy`, send the new `name_plate.svg`. Only per-order touch. Idea to remove it: an order form that fills the text and runs the generator automatically. |
| Assembly (glue the body stack, neck, head; thread strings; slot the stand together) | Customer | About 2 hours plus glue time. |
| First article / test cut | Andrew (once) | Check the 6.55 mm slots on real 6.4 mm stock, the 2.9 mm press holes in the pegs, the 3.15 mm eyelet holes, the 3.9 mm end-pin notch, and that the bow stick (4.2 mm at the tip) survives handling. Afterwards nothing needs Andrew's hands. |
"""


@product
def violin_trophy():
    vparts = violin_parts()
    sparts, d = stand_parts()
    parts = vparts + sparts
    total_h = max(Z_NUT + HEAD_TOP, d["bow_top"])
    W = d["outer_x"] + d["bow_right"]
    summary = (f"Layered violin trophy, {total_h:.0f} mm (16.3 in) tall and {W:.0f} mm wide with its bow, "
               f"{2 * d['foot']:.0f} mm deep. Violin {Z_NUT + HEAD_TOP - Z0:.0f} mm long, body "
               f"{BODY.bounds[2] - BODY.bounds[0]:.0f} x {LB:.0f} x 37 mm: birch top with cut-through f-holes, "
               "deep walnut/birch stacked ribs and back, birch neck spine, walnut fingerboard and tailpiece, "
               "5-layer scroll head with stepped volutes and 4 walnut pegs on brass shafts, 4 real steel "
               "strings. Slot-in walnut A-frame stand with a birch plate engraved ALL-STATE ORCHESTRA "
               "2026 — FIRST CHAIR and a bow collar holding a laser-cut walnut bow with white hair.")
    return Product(
        "violin-trophy", "Violin Trophy (All-State Orchestra)", 119, "award", summary, parts,
        components=components(d), camera="front_3q", priority=1,
        hardware=[
            "4 x single plain-steel guitar string .010 in (ball end); 450 mm used of each",
            "4 x 3 mm solid brass rod, 30 mm (peg shafts)",
            "1 x 4 mm solid brass rod, 20 mm (end pin)",
            "4 x 1/8 in (3.2 mm) OD brass tube, 10 mm (string eyelets on the tailpiece)",
            "Wood glue (Titebond II), about 15 ml",
            "Clear CA gel, 2 g (bow hair, string ends on the pegs)",
            "4 x 10 mm felt bumpers under the stand (optional)",
        ],
        assembly=[
            "Peel the masking film from the white acrylic bow hair. Leave the wood as cut (sand the burnt edges lightly only if you prefer).",
            "Body: glue the walnut back, a walnut rib layer, a thin birch accent layer, a walnut rib layer, the second "
            "birch accent layer, the third walnut rib layer and the birch core (the long piece with the neck) in that "
            "order, edges aligned. Clamp flat for 1 hour.",
            "Press the 4 mm brass end pin into the notch at the bottom of the core (a drop of glue), 12 mm sticking out.",
            "Glue the birch neck filler onto the front of the neck, then the birch top plate onto the body; their "
            "front faces sit level. Glue the walnut fingerboard over both and the birch nut across its top end.",
            "Head: glue the five head layers into a stack (left cheek, birch, walnut, birch, right cheek; groove sides "
            "out) and slide it down over the tenon at the top of the neck, glued, so it sits on the nut line. Glue a "
            "birch volute disc and a walnut eye on each scroll.",
            "Pegs: push a brass shaft through each pair of cheek holes and press a walnut peg on the protruding end "
            "(two pegs each side, as in the picture).",
            "Strings: press the 4 brass tubes into the tailpiece. Thread each string from the back through a tube so "
            "the ball end stops behind it, then glue the tailpiece on the body with the ball ends in the pocket.",
            "Stand the birch bridge on edge between the f-hole notches. Run each string over the bridge and the nut "
            "into the pegbox, wrap it 3 times round its peg shaft, pull snug, fix with a drop of CA and trim.",
            "Stand: push the rails' tenons through one A-frame end, slide the deck tenons in between them, then fit "
            "the second end (the one with the extra mortises goes on the right). No glue needed. Glue the "
            "ALL-STATE ORCHESTRA plate on the front rail.",
            "Push the bow collar's two tabs into the right end. Lower the violin so its lower bout drops into both "
            "cradles and the end pin enters the deck hole.",
            "Bow: glue the white hair strip on the front of the frog and the head (CA gel) and the birch slide on the "
            "frog. Drop the bow, button first, through the collar slot until it stands on the table.",
        ],
        sample_text="ALL-STATE ORCHESTRA / 2026 — FIRST CHAIR",
        personalization="Stand plate: two lines (event, year and award), up to ~20 characters each.",
        process_notes=(
            "FIX 2026-10-29 (audit 1 #27 scored 3/5: generic figure-8 body with no corners or C-bouts, thin "
            "body, clunky cradle). The body outline and the f-holes are traced Codex line art "
            "(art/violin-trophy/body.png: a true violin outline with C-bouts and 4 corners; fhole.png), and the "
            "f-holes are cut through the core too so they show dark walnut. The rib stack is deeper: 3 walnut 6.4 "
            "rib layers with 2 birch accent layers (body about 37 mm deep instead of 29 mm). The stand is kept. "
            "Maple -> Baltic birch everywhere (top, core/neck spine, accents, head liners, nut, bridge, plate). "
            "No paint, stain or solvent: wood comes off the laser finished; the bow hair is CA-gel glued.\n\n"
            "Vendor split: Ponoko cuts the walnut parts (back, rib layers, fingerboard, tailpiece, head centre and "
            "cheeks, pegs, stand, bow) and the one white acrylic part (bow hair; white 3 mm is a Ponoko stock "
            "colour and the kit's only acrylic colour). Pololu cuts and engraves the Baltic birch parts (top, "
            "core, accents, neck filler, head liners, nut, bridge, volutes, slide and the personalised plate), "
            "so the per-order plate is a local Pololu job. Ponoko also stocks birch if one shipment is preferred.\n\n"
            "Loses money at estimated rates; needs a real Ponoko/Pololu quote before repricing (50% would need $339). "
            "PRICE (cost pass 2026-10-29, costing.py rates, batch 10, Ponoko assumed at the Pololu rates, $8 "
            "hardware + box): the old build cost about $169 at $119 (margin -42 %); the fixed build about $155 + "
            "card fee (the deeper rib stack is paid for by birch replacing the maple). 50 % margin would need $339; "
            "the price stays $119. FLAG FOR ANDREW: almost 3x the current price; ~70 % of the cost is cut length "
            "(the core spine alone ~$17). Get a real Ponoko + Pololu quote.\n\n"
            "Every part fits Pololu's 305 x 508 mm sheet (largest: the bow stick, about 36 x 420 mm, and the "
            "birch core, 136 x 305 mm). The bow stick (4.2 mm wide at the tip) and the 4 mm acrylic hair strip "
            "are the fragile parts; do a test cut and a shipping test. Strings are real steel but only "
            "hand-snug: the pegs are decorative, fixed with CA.\n"
            + FULFILMENT),
    )
