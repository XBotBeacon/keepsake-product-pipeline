"""Advanced flat-pack kit: reindeer-pulled countdown sled (concept round8 #71).

Concept: 09_Ideabook/concepts/round8/71-countdown-blocks.png (round8/PROMPT.md concept #71).

A walnut sled with the headline ("DAYS UNTIL CHRISTMAS", the one customer parameter) engraved on
its front side, birch runner and rim trims, a slot in the rear seat that holds two birch digit
tiles (17 in the model), and a leaping walnut reindeer with a birch antler overlay pulling it.
FIX 2026-10-29 (audit 2 #70): leaping pose, two shaft rails, fuller harness, maple -> birch, 14 tiles.

Structure (world mm: X along the sled, rear at x = 0 and the reindeer at +X; -Y faces the
camera; z up; table at z = 0):
  * 2 walnut 6.4 side panels (XZ plane) = runner + 3 legs + body + front curl in one piece.
    The front one is engraved on its outer face (its top face as cut). Birch 3 runner trim
    and rim trim are glued on each outer face.
  * Between the side panels (90 mm clear), tabbed through mortises in both sides:
      floor (XY), tile shelf (XY, where the tiles stand), tile deck (XY, with the tile slot),
      rear panel, seat front and front panel (YZ). The front tub holds the 18 spare tiles in
      two stacks.
  * 14 birch 3 digit tiles (0-9 + a second 0-3, so every count 00-39 incl. 11, 22, 33 can be shown).
    Engraved on the front face only. Two stand in the deck slot on the shelf.
  * Reindeer: one walnut 6.4 piece (body + antlers + a 14 mm draw pole). The pole's bottom
    notch drops into the top notch of the sled's front panel (cross-lap); the reindeer stands
    on three hooves. Birch antler overlay on the front face; birch harness (shaft traces, collar, belly band)
    on both faces.
  * Brass dome upholstery nails as the concept's brass studs (bought-in).
"""
from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import geom as G
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "countdown-sled"

# ---------------------------------------------------------------- customer text
HEADLINE = "DAYS UNTIL CHRISTMAS"
SHOWN = "17"                      # number shown in the 3D model

# ---------------------------------------------------------------- materials / sizes
WAL, MAP = "walnut_6", "birch_3"   # FIX 2026-10-29: maple -> birch (one Ponoko order; Pololu has no walnut)
TW, TM = T(WAL), T(MAP)
C = SLOT_CLEARANCE

W_IN = 90.0                       # clear width between the side panels
YF_IN, YB_IN = -W_IN / 2, W_IN / 2          # inner faces
YF_OUT, YB_OUT = YF_IN - TW, YB_IN + TW     # outer faces

# side profile heights (world z)
Z_BODY = 26.0                     # body bottom edge
Z_RIM_REAR, Z_RIM_FRONT = 104.0, 88.0
Z_FLOOR = 34.0                    # floor bottom
Z_SHELF = 63.6                    # shelf bottom (top 70.0 = tile foot)
Z_DECK = 89.6                     # deck bottom (top 96.0)

# YZ panels (x start, thickness along +X)
X_REAR, X_SEAT, X_FRONT = 8.0, 160.0, 276.0
X_FLOOR0, X_FLOOR1 = X_REAR, X_FRONT + TW
X_DECK0, X_DECK1 = X_REAR + TW, X_SEAT

# tabs (world x spans) through the side panels
FLOOR_TABS = [(40.0, 80.0), (200.0, 240.0)]
SHELF_TAB_W = 40.0              # shelf end tabs go into the rear panel and the seat front
DECK_TABS = [(24.0, 54.0), (118.0, 148.0)]
REAR_TAB = (68.0, 88.0)           # z span
SEAT_TAB = (76.0, 88.0)
FRONT_TAB = (66.0, 78.0)
Z_FRONT_TOP = 85.0
Z_REAR_TOP = 100.0

# digit tiles
TILE_W, TILE_H, TILE_R = 52.0, 86.0, 5.0
SLOT_X0 = 33.0
SLOT_L = 2 * TILE_W + 4.0
TILE_X = (SLOT_X0 + 1.0, SLOT_X0 + 3.0 + TILE_W)

# runner / legs
LEGS_U = (45.0, 150.0, 255.0)
CURL_C, CURL_RO, CURL_RI = (338.0, 36.0), 36.0, 27.0

# reindeer
X_R = 372.0                       # world x of reindeer local u = 0
POLE_U0 = X_FRONT - 6.0 - X_R     # pole end, 6 mm behind the front panel
POLE_V = (78.0, 92.0)
POLE_NOTCH = 7.0                  # pole notch depth from below; front-panel notch = 85 - 78
HEAD_C = (150.0, 168.0)          # head raised for the leaping pose (FIX 2026-10-29)
RAIL2_V = (56.0, 64.0)            # lower shaft rail (the concept's second rail), butts the front panel
U_PANEL_FACE = X_FRONT + TW - X_R + 0.5
STRUT_U = (U_PANEL_FACE + 1.0, U_PANEL_FACE + 9.0)
NAILS_DEER = [(-70.0, sum(POLE_V) / 2), (-70.0, sum(RAIL2_V) / 2), (121.0, 112.0)]


# ---------------------------------------------------------------- side profile
def _arc_band(c, ro, ri, a0, a1, n=64):
    import math
    pts_o = [(c[0] + ro * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
              c[1] + ro * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    pts_i = [(c[0] + ri * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
              c[1] + ri * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in reversed(range(n + 1))]
    return Polygon(pts_o + pts_i)


def runner_shape():
    """Runner strip + upturned front curl (local u = world x, v = world z)."""
    import math
    strip = G.rrect(CURL_C[0] - 4.0 + 1.0, 9.0, 3.0, 4.0, 0.0)
    strip = strip.intersection(G.rect(CURL_C[0] + 1.0, 9.0, 0, 0)).union(G.rrect(10, 9, 4.0, 2.0, 0.0))
    band = _arc_band(CURL_C, CURL_RO, CURL_RI, -90.0, 150.0)
    a = math.radians(150.0)
    rm = (CURL_RO + CURL_RI) / 2
    knob = G.circle(CURL_C[0] + rm * math.cos(a), CURL_C[1] + rm * math.sin(a), 6.5)
    return unary_union([strip, band, knob]).buffer(0.8).buffer(-0.8)


def body_shape():
    pts = [(0, Z_BODY), (290, Z_BODY), (302, 44), (308, 60), (306, 76), (296, 86),
           (270, Z_RIM_FRONT), (205, Z_RIM_FRONT), (175, Z_RIM_REAR), (34, Z_RIM_REAR),
           (24, 112), (16, 122), (0, 116)]
    body = Polygon(pts)
    scroll = G.circle(14.0, 118.0, 14.0)
    g = unary_union([body, scroll])
    g = g.buffer(-4, join_style="round").buffer(4, join_style="round")
    eye = G.circle(14.0, 118.0, 4.5)            # scroll eye (cut)
    return g.difference(eye)


def side_profile():
    legs = [G.rect(16.0, 32.0, u - 8.0, 4.0) for u in LEGS_U]
    g = unary_union([runner_shape(), body_shape()] + legs)
    g = g.buffer(2.0, join_style="round").buffer(-2.0, join_style="round")
    # mortises
    m = []
    for x0, x1 in FLOOR_TABS:
        m.append(G.rect(x1 - x0 + C, TW + C, x0 - C / 2, Z_FLOOR - C / 2))
    for x0, x1 in DECK_TABS:
        m.append(G.rect(x1 - x0 + C, TW + C, x0 - C / 2, Z_DECK - C / 2))
    for x, (z0, z1) in ((X_REAR, REAR_TAB), (X_SEAT, SEAT_TAB), (X_FRONT, FRONT_TAB)):
        m.append(G.rect(TW + C, z1 - z0 + C, x - C / 2, z0 - C / 2))
    return g.difference(unary_union(m))


def tack_points_side():
    return [(u, 4.5) for u in LEGS_U]


def side_parts(headline):
    shape = side_profile()
    holes = unary_union([G.circle(u, v, 0.75, res=8) for u, v in tack_points_side()])
    shape = shape.difference(holes)
    words = G.text(headline, "serif", 13.0, 150.0, 51.5, "center", tracking=0.6, max_w=236.0)
    front = Part("side_front", WAL, shape, engrave=words, poses=[upright(0, YF_IN, 0)],
                 note="Front side; headline engraved on its outer (top) face")
    back = Part("side_back", WAL, shape, poses=[upright(0, YB_OUT, 0)],
                note="Back side, same outline, no engraving")
    return [front, back]


def trim_parts():
    run = runner_shape()
    holes = unary_union([G.circle(u, v, 0.75, res=8) for u, v in tack_points_side()])
    runner = Part("runner_trim", MAP, run.difference(holes),
                  poses=[upright(0, YF_OUT, 0), upright(0, YB_OUT + TM, 0)],
                  note="2 per kit; glue on the outer face of each runner, bottom edges flush")
    body = body_shape()
    rim = body.difference(affinity.translate(body, 0, -7.0)).intersection(body.buffer(-1.0))
    rim = max(G.polys(rim), key=lambda p: p.area)
    rim = rim.buffer(-0.3).buffer(0.3)
    rimp = Part("rim_trim", MAP, rim, poses=[upright(0, YF_OUT, 0), upright(0, YB_OUT + TM, 0)],
                note="2 per kit; glue along the top edge of each side's outer face, 1 mm in")
    return [runner, rimp]


# ---------------------------------------------------------------- inner panels
def _xy_plate(name, x0, x1, tabs, note, slot=None):
    """XY plate spanning the sled width, tabs through both sides (flush with outer faces).
    Local x = world x - x0, local y = world y - YF_OUT."""
    L = x1 - x0
    body = G.rect(L, W_IN, 0, TW)
    tab_g = []
    for a, b in tabs:
        tab_g.append(G.rect(b - a, TW, a - x0, 0))
        tab_g.append(G.rect(b - a, TW, a - x0, TW + W_IN))
    g = unary_union([body] + tab_g)
    if slot is not None:
        g = g.difference(slot)
    return g


def floor_part():
    g = _xy_plate("floor", X_FLOOR0, X_FLOOR1, FLOOR_TABS, "")
    return Part("floor", WAL, g, poses=[flat(X_FLOOR0, YF_OUT, Z_FLOOR)],
                note="Tub floor; 2 tabs into each side")


def shelf_part():
    g = _xy_plate("shelf", X_DECK0, X_DECK1, [], "")
    yc = TW + W_IN / 2
    g = unary_union([g, G.rect(TW, SHELF_TAB_W, -TW, yc - SHELF_TAB_W / 2),
                     G.rect(TW, SHELF_TAB_W, X_DECK1 - X_DECK0, yc - SHELF_TAB_W / 2)])
    return Part("tile_shelf", WAL, g, poses=[flat(X_DECK0, YF_OUT, Z_SHELF)],
                note="The digit tiles stand on this shelf; its end tabs go into the rear panel and the seat front")


def deck_part():
    slot = G.rect(SLOT_L, TM + C, SLOT_X0 - X_DECK0, -YF_OUT - (TM + C) / 2)
    g = _xy_plate("deck", X_DECK0, X_DECK1, DECK_TABS, "", slot=slot)
    return Part("tile_deck", WAL, g, poses=[flat(X_DECK0, YF_OUT, Z_DECK)],
                note=f"Seat with the {SLOT_L:.0f} x {TM + C:.2f} mm tile slot")


def _yz_panel(z0, z1, tab, top=None):
    """YZ panel: local x = world y - YF_OUT, local y = world z - z0."""
    body = G.rect(W_IN, z1 - z0, TW, 0)
    tabs = [G.rect(TW, tab[1] - tab[0], 0, tab[0] - z0), G.rect(TW, tab[1] - tab[0], TW + W_IN, tab[0] - z0)]
    g = unary_union([body] + tabs)
    if top is not None:
        g = g.union(top)
    return g


def yz_parts():
    zf = Z_FLOOR + TW
    rear_top = G.arch_top(W_IN - 10, 14.0, TW + 5, Z_REAR_TOP - zf - 2, rise=8)
    rear = _yz_panel(zf, Z_REAR_TOP, REAR_TAB, rear_top)
    seat = _yz_panel(zf, Z_DECK, SEAT_TAB)
    front = _yz_panel(zf, Z_FRONT_TOP, FRONT_TAB)
    notch = G.rect(TW + C, Z_FRONT_TOP - POLE_V[0] + 0.01, TW + W_IN / 2 - (TW + C) / 2, POLE_V[0] - zf)
    front = front.difference(notch)
    sm = G.rect(SHELF_TAB_W + C, TW + C, TW + W_IN / 2 - (SHELF_TAB_W + C) / 2, Z_SHELF - zf - C / 2)
    rear, seat = rear.difference(sm), seat.difference(sm)
    rot = (90, 0, 90)
    return [
        Part("rear_panel", WAL, rear, poses=[Pose((X_REAR, YF_OUT, zf), rot)],
             note="Rear wall under the scroll; side tabs"),
        Part("seat_front", WAL, seat, poses=[Pose((X_SEAT, YF_OUT, zf), rot)],
             note="Closes the seat between floor and deck"),
        Part("front_panel", WAL, front, poses=[Pose((X_FRONT, YF_OUT, zf), rot)],
             note="Front wall; the top notch takes the reindeer's draw pole"),
    ]


# ---------------------------------------------------------------- tiles
TILE_COUNT = {d: (2 if d <= 3 else 1) for d in range(10)}   # 14 tiles: tens 0-3 + ones 0-9 -> 00-39


def tile_part(d, poses):
    """Plain birch tile with a big engraved digit, no border (as in the concept; FIX 2026-10-29: the
    old engraved border frame was ~$1.8 of engraving per tile)."""
    shape = G.rrect(TILE_W, TILE_H, TILE_R)
    num = G.text(str(d), "serif_book_bold", 36.0, 0, 0, "center")
    num = G.fit_block_center(num, TILE_W / 2, 37 + (TILE_H - 40) / 2)
    n = TILE_COUNT[d]
    return Part(f"tile_{d}", MAP, shape, engrave=num, poses=poses, count=n,
                note=f"{n} per kit. Digit on the front face only; lower 34 mm is the foot")


def tile_parts(shown):
    poses = {d: [] for d in range(10)}
    for x, ch in zip(TILE_X, shown):
        poses[int(ch)].append(upright(x, TM / 2, Z_SHELF + TW))
    spares = []
    for d in range(10):
        spares += [d] * (TILE_COUNT[d] - len(poses[d]))
    z0 = Z_FLOOR + TW
    xs = (X_SEAT + TW + 1.0, X_SEAT + TW + 3.0 + TILE_W)
    for i, d in enumerate(spares):
        stack, k = i % 2, i // 2
        poses[d].append(flat(xs[stack], -TILE_H / 2, z0 + k * (TM + 0.05)))
    return [tile_part(d, poses[d]) for d in range(10)]


# ---------------------------------------------------------------- reindeer
def _limb(pts, w0, w1):
    segs = []
    n = len(pts) - 1
    for i in range(n):
        w = w0 + (w1 - w0) * i / max(n - 1, 1)
        segs.append(LineString([pts[i], pts[i + 1]]).buffer(w / 2, cap_style="round"))
    hoof = LineString(pts[-2:]).interpolate(1.0, normalized=True)
    return unary_union(segs + [G.circle(hoof.x, hoof.y, w1 / 2 + 0.6)])


def antler_lines():
    """Two branched antlers above the head (local reindeer coords)."""
    hx, hy = HEAD_C
    L = []
    # far antler (sweeps back)
    L.append([(hx - 6, hy + 6), (hx - 14, hy + 26), (hx - 26, hy + 44), (hx - 44, hy + 52)])
    L.append([(hx - 14, hy + 26), (hx - 6, hy + 44)])
    L.append([(hx - 26, hy + 44), (hx - 22, hy + 60)])
    L.append([(hx - 36, hy + 49), (hx - 38, hy + 64)])
    L.append([(hx - 12, hy + 20), (hx - 26, hy + 26)])
    # near antler (sweeps up and forward)
    L.append([(hx + 2, hy + 8), (hx + 6, hy + 30), (hx + 2, hy + 50), (hx - 6, hy + 66)])
    L.append([(hx + 6, hy + 30), (hx + 20, hy + 40)])
    L.append([(hx + 4, hy + 44), (hx + 16, hy + 58)])
    L.append([(hx + 0, hy + 56), (hx + 8, hy + 72)])
    return L


def _torso():
    return unary_union([G.ellipse(70, 106, 54, 23, angle=10),      # barrel, chest raised (leap)
                        G.ellipse(112, 116, 24, 25),                # chest
                        G.ellipse(26, 100, 26, 24)])                # haunch


def reindeer_shapes():
    """Leaping reindeer (FIX 2026-10-29, audit #70 'stiff, standing'): chest raised, near foreleg
    tucked up, far foreleg reaching forward to the table, one hind leg planted and one stretched back.
    Three hooves touch the table; the cross-lapped draw pole and the lower rail (butting the sled's
    front panel) carry the rest, like the concept's two shafts."""
    hx, hy = HEAD_C
    body = unary_union([
        _torso(),
        Polygon([(96, 110), (122, 122), (hx + 8, hy - 8), (hx - 14, hy + 2), (104, 134), (90, 120)]),
        G.ellipse(hx, hy, 17, 13, angle=-10),
        G.ellipse(hx + 22, hy - 7, 15, 9, angle=-18),
        G.ellipse(hx - 15, hy + 10, 11, 4.8, angle=25),       # ear
        G.ellipse(0, 114, 9, 5.5, angle=35),                  # tail
    ])
    legs = unary_union([
        _limb([(44, 94), (52, 60), (38, 34), (44, 2.5)], 19, 9.5),         # hind, planted
        _limb([(20, 96), (2, 66), (-22, 40), (-36, 2.5)], 18, 9.5),        # hind, stretched back
        _limb([(118, 100), (146, 62), (172, 2.5)], 16, 9.5),               # front, reaching to the table
        _limb([(106, 102), (132, 82), (124, 60), (136, 52)], 15, 9.0),     # front, tucked up (in the air)
    ])
    antlers = unary_union([LineString(p).buffer(4.3, cap_style="round") for p in antler_lines()])
    pole = G.rrect(40.0 - POLE_U0, POLE_V[1] - POLE_V[0], 3.0, POLE_U0, POLE_V[0])
    rail2 = LineString([(U_PANEL_FACE + 4.0, sum(RAIL2_V) / 2), (34.0, sum(RAIL2_V) / 2), (72.0, 88.0)]).buffer(
        (RAIL2_V[1] - RAIL2_V[0]) / 2, cap_style="flat", join_style="round")
    rail2 = unary_union([rail2, G.rect(4.0, RAIL2_V[1] - RAIL2_V[0], U_PANEL_FACE, RAIL2_V[0])])
    strut = G.rect(STRUT_U[1] - STRUT_U[0], POLE_V[1] - RAIL2_V[0], STRUT_U[0], RAIL2_V[0])
    g = unary_union([body, legs, antlers, pole, rail2, strut])
    g = g.buffer(1.2, join_style="round").buffer(-1.2, join_style="round")
    g = unary_union([g, _torso().convex_hull])
    # flat hooves: trim below the table line
    g = g.intersection(G.rect(600, 400, -200, 0))
    notch = G.rect(TW + C, POLE_NOTCH, X_FRONT - X_R - C / 2, POLE_V[0] - 0.01)
    g = g.difference(notch)
    g = G.drop_small_holes(g, 60.0)
    g = g.difference(unary_union([G.circle(u, v, 0.75, res=8) for u, v in NAILS_DEER]))
    return g, antlers


def reindeer_parts():
    hx, hy = HEAD_C
    shape, antlers = reindeer_shapes()
    eye = G.ellipse(hx + 3, hy + 2, 2.6, 2.2)
    nose = G.ellipse(hx + 31, hy - 6, 3.2, 2.6, angle=-18)
    eng = unary_union([eye, nose]).intersection(shape.buffer(-0.5))
    deer = Part("reindeer", WAL, shape, engrave=eng, poses=[upright(X_R, TW / 2, 0)],
                note="Leaping reindeer, antlers, draw pole and lower rail in one piece. Eye/nose engraved on the front face")
    # antler overlay (front face): the antlers above the head, inset 1.4 mm
    head_cut = G.ellipse(hx, hy, 15, 11, angle=-10).buffer(-2.0)
    ov = antlers.intersection(shape).buffer(-1.4, join_style="round").difference(head_cut)
    ov = unary_union([p for p in G.polys(ov) if p.area > 40])
    antler = Part("antler_overlay", MAP, ov, poses=[upright(X_R, -TW / 2, 0)],
                  note="Glue on the reindeer's front face over the walnut antlers (1.4 mm walnut edge shows)")
    # harness (FIX 2026-10-29): upper trace on the pole, lower trace on the rail, breast collar and
    # belly band, all one piece per face, with three brass studs
    v1, v2 = sum(POLE_V) / 2, sum(RAIL2_V) / 2
    straps = [
        LineString([(STRUT_U[0] + 2.0, v1), (112.0, v1 + 6.0), (123.0, 100.0)]).buffer(4.0, cap_style="flat", join_style="round"),
        LineString([(STRUT_U[0] + 2.0, v2), (34.0, v2), (74.0, 90.0)]).buffer(3.0, cap_style="flat", join_style="round"),
        LineString([(STRUT_U[0] + 4.0, v2 - 1.0), (STRUT_U[0] + 4.0, v1 + 1.0)]).buffer(3.0),   # buckle strap on the strut
        LineString([(104, 136), (118, 122), (126, 106), (124, 92)]).buffer(4.5, cap_style="round"),   # breast collar
        LineString([(80, 128), (78, 106), (76, 86)]).buffer(4.5, cap_style="round"),                 # belly band
    ]
    h = unary_union(straps).intersection(shape.buffer(-1.5))
    h = unary_union([p for p in G.polys(h.buffer(-1.0).buffer(1.0)) if p.area > 30])
    h = h.buffer(0.6).buffer(-0.6)
    h = h.difference(unary_union([G.circle(u, v, 0.75, res=8) for u, v in NAILS_DEER]))
    harness = Part("harness", MAP, h, poses=[upright(X_R, -TW / 2, 0), upright(X_R, TW / 2 + TM, 0)],
                   note="2 per kit, one on each face of the reindeer: shaft traces, breast collar and belly band")
    return [deer, antler, harness]


# ---------------------------------------------------------------- components
def components():
    r, h = 4.8, 2.4
    poses = []
    for u, v in tack_points_side():
        poses.append(Pose((u, YF_OUT - TM, v), (90, 0, 0)))
        poses.append(Pose((u, YB_OUT + TM, v), (-90, 0, 0)))
    for pu, pv in NAILS_DEER:
        poses.append(Pose((X_R + pu, -TW / 2 - TM, pv), (90, 0, 0)))
        poses.append(Pose((X_R + pu, TW / 2 + TM, pv), (-90, 0, 0)))
    return [Component("brass_dome_nail", "cyl", (r, h), "brass", poses)]


# ---------------------------------------------------------------- product
def build(headline=HEADLINE, shown=SHOWN):
    parts = side_parts(headline) + trim_parts() + [floor_part(), shelf_part(), deck_part()]
    parts += yz_parts() + reindeer_parts() + tile_parts(shown)
    allb = [p.shape.bounds for p in parts]
    deer = parts[[p.name for p in parts].index("reindeer")].shape.bounds
    L_all = X_R + deer[2]
    H_all = max(Z_SHELF + TW + TILE_H, deer[3])
    D_all = W_IN + 2 * TW + 2 * TM
    summary = (f"Countdown sled, {L_all:.0f} x {D_all:.0f} x {H_all:.0f} mm "
               f"({L_all / 25.4:.1f} x {D_all / 25.4:.1f} x {H_all / 25.4:.1f} in) incl. the reindeer. "
               f"Walnut sled engraved \"{headline}\" on its front side, birch runner and rim trims, and 14 "
               f"birch digit tiles ({TILE_W:.0f} x {TILE_H:.0f} mm: 0-9 plus a second 0, 1, 2 and 3) that slide "
               f"into a slot in the seat to show any number 00-39; the spares stack in the front tub. A leaping "
               f"walnut reindeer with birch antlers, two shaft rails and a birch harness (shaft traces, breast "
               f"collar, belly band, brass studs) pulls it. Shown at {shown}.")
    hardware = [
        "12 x brass dome upholstery nails, 3/8 in (9.5 mm) head, 1/4 in (6 mm) shank (6 studs on the runners, "
        "3 on each side of the harness; pilot holes are cut in the birch and walnut)",
        "Wood glue (Titebond II), 1 small bottle - trims, overlays and the tab joints",
        "4 x clear self-adhesive bumper pads 8 mm (under the runners)",
    ]
    assembly = [
        "Sort the parts. Walnut: 2 sled sides (the front one is engraved), floor, tile shelf, tile deck "
        "(with the long slot), rear panel (arched top), seat front, front panel (notch on top), reindeer. "
        "Birch: 2 runner trims, 2 rim trims, antler overlay, 2 harness pieces, 14 digit tiles.",
        "Glue a runner trim onto the outer face of each sled side so the bottom edges and the front curl line "
        "up, and a rim trim along the top edge, about 1 mm in from the edge. Weigh them down for 30 minutes.",
        "Fit the tile shelf's two end tabs into the middle slots of the rear panel (arched top) and the seat "
        "front, so the three make an H.",
        "Lay the plain side (back) flat, outer face down. Push in the floor (lowest slots), the shelf/rear/seat "
        "assembly, the front panel (notch on top) and the tile deck (highest slots, long slot facing up). A drop "
        "of glue in each slot.",
        "Press the engraved side down onto all the tabs, headline facing out. Stand the sled on its runners, "
        "check it is square and let the glue set for 1 hour.",
        "Tap a brass nail into each of the 3 pilot holes on both runners (light hammer, a cloth over the head).",
        "Glue the birch antler overlay onto the reindeer's front face (the face with the engraved eye) and a "
        "harness piece on each face, lined up with the two shaft rails, the collar and the belly band. Tap a "
        "brass nail through each of the 3 harness holes on both faces.",
        "Stand the reindeer in front of the sled and lower its upper rail (the draw pole) so the notch under it "
        "drops into the notch on top of the sled's front panel; the lower rail rests against the front panel. "
        "Three hooves rest on the table; the near front leg is lifted mid-leap.",
        "Stick the 4 bumper pads under the runners. Slide two tiles into the seat slot to show the count; keep "
        "the other 12 in the front tub. Change the tiles every morning.",
    ]
    fulfil = (
        "\n\n## Fulfilment / touch points\n\n"
        "| Step | Who |\n|---|---|\n"
        "| Cut + engrave walnut 6.4 mm (sled, inner panels, reindeer) and birch 3 mm (trims, overlays, 14 "
        "tiles); bag per kit with a printed parts sheet and assembly card | Fabricator (Ponoko, one order) |\n"
        "| 12 brass upholstery nails, glue, 4 bumper pads | Hardware supplier (catalog items), shipped in bulk "
        "to the fabricator for packing, or drop-shipped |\n"
        "| Headline text per order: change `HEADLINE` (e.g. \"DAYS UNTIL OUR WEDDING\"), run "
        "`python run_kits.py countdown-sled`, send `countdown-sled__side_front.svg` | Andrew (2 minutes; "
        "none for the standard Christmas version) |\n"
        "| Gluing trims, overlays and tab joints; tapping in the nails | Customer |\n\n"
        "Still needs Andrew's hands: only custom headlines. Remove it with a web form that writes the text and "
        "runs the generator, or sell the Christmas headline as a stock SKU the fabricator cuts in batches. No "
        "sanding, staining, oiling or painting by anyone; walnut and birch come off the laser finished.")
    return Product(
        SLUG, "Christmas Countdown Sled", 79, "holiday", summary, parts,
        components=components(), camera="front_3q", priority=1,
        hardware=hardware, assembly=assembly,
        sample_text=f"{headline} / tiles 0-9 + 0,1,2,3 / shown {shown}",
        personalization="Headline on the sled side (one line, up to ~24 characters, e.g. \"DAYS UNTIL OUR "
                        "WEDDING\", \"DAYS UNTIL VACATION\").",
        process_notes=(
            "FIX 2026-10-29 (audit 2 #70: reindeer stiff and standing instead of leaping; harness, rails and "
            "brass straps simplified). The reindeer is redrawn mid-leap (chest raised, near foreleg tucked up, far "
            "foreleg reaching forward, one hind leg stretched back); it now has the concept's two shaft rails (the "
            "cross-lapped draw pole plus a lower rail that butts the sled's front panel, joined by a strut) and a "
            "birch harness on each face (shaft traces, breast collar, belly band) with 3 brass studs per face. "
            "Maple became birch (trims, antler overlay, harness, tiles). The tiles lost their engraved border "
            "(the concept has none; it was ~$1.80 of engraving each) and dropped from 20 to 14 (0-9 plus a second "
            "0-3: shows 00-39 incl. 11, 22, 33). The old module is _replaced/kit_countdown_sled_pre_fix.py. "
            "Vendor split: everything goes to Ponoko in one order: solid walnut 6.4 mm (sled sides, inner panels, "
            "reindeer; Pololu has no walnut) and birch ply 3 mm (trims, antler overlay, harness, tiles; Ponoko "
            "stocks birch, so a Pololu order for the birch alone would only add a second minimum and shipment). "
            "No acrylic, no paint, stain or solvent. Brass nails, pads and glue come from a hardware supplier. "
            "PRICE: kept at $79 (a guess). At the costing.py rates (unverified $0.25/in cut on 6 mm, $1/sq in "
            "engraving, Ponoko assumed equal to Pololu) the kit costs about $223 per unit at batch 10 (was $269), "
            "so it LOSES money at $79 (-183%, was -240%); 50% margin would need ~$450, which this product cannot "
            "carry. The walnut 6.4 mm cut length (two 87 in side profiles, the 80 in reindeer) is most of it. "
            "Get a real Ponoko quote before listing; if it confirms, Andrew should drop or redesign the kit "
            "(e.g. birch sled with a walnut reindeer only). Engraving is on the top face only for every part: "
            "the headline on the front side's outer face, the digits on the tiles' front faces, the reindeer's "
            "eye/nose on its front face. Fonts: geom FONTS 'serif' (headline) and 'serif_book_bold' (digits). "
            "NEEDS A TEST CUT: the cross-lap of the draw pole into the front panel (6.55 mm notches) and that the "
            "reindeer stands steadily on three hooves plus the two rails; the 3.15 mm tile slot with 3 mm birch "
            "(tiles should slide without wobbling). Sheet use (nesting estimate, 305 x 508 mm): walnut 6.4 mm 2 "
            "sheets; birch 3 mm 2 sheets." + fulfil),
    )


@product
def countdown_sled():
    return build()
