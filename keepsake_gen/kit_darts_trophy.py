"""Advanced flat-pack kit: dartboard trophy ("TUESDAY NIGHT DARTS — 180 CLUB").

Concept: 09_Ideabook/concepts/round6/49-darts.png (round6/PROMPT.md concept 49).

World: mm, X right, -Y toward the viewer, Z up. The board pivots about the world X axis
(y = 0, z = ZC) on two brass pins running in flanged bronze bushings in the two uprights.

Board stack, back -> front (each layer is a 280 mm disc, local origin = board centre):
  board_back        walnut 6.4   y  12.8 ..  6.4
  board_accent      birch 3      y   6.4 ..  3.4   (stripe in the edge; rear copy has no slots)
  board_core        walnut 6.4   y   3.4 .. -3.0   two radial pin channels at 3 and 9 o'clock
  board_accent      birch 3      y  -3.0 .. -6.0   front copy: 3 dart sockets at the bull
  board_face        birch 6      y  -6.0 .. -12.0  ONE disc UV-printed with the whole board (audit fix
                                                    2026-10-29: replaces the walnut spider + 63 inlays in
                                                    6 mm red/black acrylic, which is not stocked); 3 sockets
Real 20-segment layout (20 at the top, then 1, 18, 4, 13 ... clockwise); the "dark"
segments (20, 18, 13 ...) are printed walnut-brown with red rings, the light ones birch-cream
with black rings; red outer bull, gold-ink bull, dark number ring with cream numbers.

Darts: each dart is 3 laser parts - a flat birch body (point, engraved barrel, shaft and a
straight tab that drops into a socket in the bull), an acrylic "vertical" flight that locks
onto the body's tail with an in-plane puzzle knob, and an acrylic "cross" flight that
cross-laps with it (slotted flights). The tab is perpendicular to the board while the dart
itself leans 52 deg to the side, so the darts look thrown in at an angle but sit tight.

Plate text is a parameter: PLATE_TEXT below, or build(plate_text=...).
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import geom as G
import model
from builders import T, finger_box
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "darts-trophy"
PLATE_TEXT = "TUESDAY NIGHT DARTS — 180 CLUB"

# ------------------------------------------------------------------ extra materials
# AUDIT FIX 2026-10-29: the board face is birch 6 UV-printed (Pololu); flights are Ponoko red / black
# 3 mm; maple -> birch; the plate is gold mirror acrylic. Ponoko acrylic colours: red, black, gold mirror.
import fixkit_post  # noqa: E402

model.MATERIALS.setdefault("acrylic_red_3", dict(
    t=3.0, label='Cast acrylic, red 3 mm (Ponoko stock colour)', render="burgundy_photo", laser=True))
model.MATERIALS.setdefault("acrylic_black_3", dict(
    t=3.0, label='Cast acrylic, black 3 mm (Ponoko stock colour)', render="black_metal", laser=True))
model.MATERIALS.setdefault("birch_6_uv", dict(
    t=6.0, label='Baltic birch ply 6 mm, UV colour printed (Pololu)', render="birch", laser=True))

W6, W3, M6, M3 = "walnut_6", "walnut_3", "birch_6", "birch_3"
RED3, BLK3, GOLD3, FACE = "acrylic_red_3", "acrylic_black_3", "acrylic_gold_3", "birch_6_uv"
tW6, tM6, tM3, tA6, tA3 = T(W6), T(M6), T(M3), T(FACE), T(RED3)
INK = dict(dark=(78, 44, 26), light=(232, 210, 168), red=(186, 24, 30), black=(22, 22, 22),
           gold=(212, 168, 70), ring=(46, 28, 18), num=(236, 222, 190))
C = SLOT_CLEARANCE

# ------------------------------------------------------------------ board dimensions
R_BOARD = 140.0       # 280 mm board (fits the 305 x 508 sheet whole)
R_DO, R_DI = 112.0, 100.0   # double ring
R_TO, R_TI = 70.0, 60.0     # treble ring
R_OB, R_IB = 18.0, 7.0      # outer bull / bull (bull drawn larger than regulation for the darts)
WEB = 2.2             # walnut "spider" between the inlay windows
FIT = 0.10            # inlay pieces are this much smaller than their windows, per side
R_NUM = 126.0         # number ring
NUMBERS = [20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5]
PIN_D = 6.35          # 1/4 in brass pivot pin
PIN_CH_LEN = 28.0     # radial pin channel depth in the core
PIN_LEN = 60.0

# Y planes of the board (axis at y = 0)
Y_BACK = tW6 / 2 + tM3 + tW6          # 12.8: back face of the board
Y_ACC_R = Y_BACK - tW6                # 6.4
Y_CORE = Y_ACC_R - tM3                # 3.2
Y_ACC_F = Y_CORE - tW6                # -3.2
Y_SPIDER = Y_ACC_F - tM3              # back face of the printed board face
Y_FACE = Y_SPIDER - tW6               # -12.8
Y_RING_FACE = Y_SPIDER - tA6          # front of the printed board face

# ------------------------------------------------------------------ darts
# (dart in-board direction alpha (deg, CCW from +X seen from the front), socket centre angle,
#  flight material)
DARTS = [(30.0, 58.0, RED3), (6.0, -2.0, BLK3), (-18.0, -62.0, RED3)]
R_SOCKET = 12.5
THETA = 52.0          # lean of the dart from the board normal
TAB_W, TAB_D = 4.5, tA6 + tM3          # tab goes through the printed face + front accent layer
DART_LEN = 152.0

# ------------------------------------------------------------------ frame + base
UP_LAYERS = [W6, M3, W6]               # upright laminate, inside -> outside
UP_T = sum(T(m) for m in UP_LAYERS)    # 16.0
GAP = 5.0                              # board edge -> upright
X_UP_IN = R_BOARD + GAP                # 145
X_UP_OUT = X_UP_IN + UP_T              # 161
BUSH_D = 9.55                          # 3/8 in OD bushing, press fit
FOOT_U = 47.0                          # upright foot half-depth
TAB_U = (24.0, 44.0)                   # upright tabs (|u| range)

BASE_L, BASE_D = 340.0, 150.0
BASE_Y0 = -30.0                        # base centre (shifted forward under the darts)
BOX_H = 38.0                           # birch/walnut finger-jointed box
Z_BOX = tW6                            # box sits on the walnut bottom plate
Z_TOP = Z_BOX + BOX_H                  # 44.4: base top plate bottom
HB = Z_TOP + tW6                       # 50.8: base top


# ------------------------------------------------------------------ helpers
def pol(r, a):
    return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))


def sector(r0, r1, a0, a1, n=48):
    pts = [pol(r1, a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    pts += [pol(r0, a1 - (a1 - a0) * i / n) for i in range(n + 1)]
    return Polygon(pts)


def seg_angle(k):
    """Centre angle of segment k (k = 0 is the 20 at the top, then clockwise)."""
    return 90.0 - 18.0 * k


def cell(r0, r1, k=0):
    a = seg_angle(k)
    return sector(r0, r1, a - 9.0, a + 9.0)


def window(r0, r1, k=0):
    return cell(r0, r1, k).buffer(-WEB / 2, join_style="mitre")


def norm(v):
    L = math.sqrt(sum(c * c for c in v))
    return tuple(c / L for c in v)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def add(*vs):
    return tuple(sum(c) for c in zip(*vs))


def mul(v, k):
    return tuple(c * k for c in v)


def basis_pose(loc, ex, ey, ez):
    """Pose whose local x/y/z axes point along world ex/ey/ez (Blender XYZ euler)."""
    beta = math.asin(max(-1.0, min(1.0, -ex[2])))
    alpha = math.atan2(ey[2], ez[2])
    gamma = math.atan2(ex[1], ex[0])
    return Pose(tuple(loc), tuple(math.degrees(x) for x in (alpha, beta, gamma)))


def board_pose(y_back, phi=0.0):
    """Upright board layer, local origin at the board centre, turned phi deg (CCW, front view)."""
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    return basis_pose((0.0, y_back, ZC), (c, 0.0, s), (-s, 0.0, c), (0.0, -1.0, 0.0))


# ------------------------------------------------------------------ darts geometry
def dart_frames(alpha):
    e1 = (0.0, -1.0, 0.0)                                   # out of the board
    e2 = (math.cos(math.radians(alpha)), 0.0, math.sin(math.radians(alpha)))
    n = cross(e1, e2)
    th = math.radians(THETA)
    a = add(mul(e1, math.cos(th)), mul(e2, math.sin(th)))   # dart axis
    b = add(mul(e1, -math.sin(th)), mul(e2, math.cos(th)))
    return e1, e2, n, a, b


def sw_to_pq(g):
    """(s along the dart, w across) -> (p out of the board, q along the board)."""
    th = math.radians(THETA)
    c, s = math.cos(th), math.sin(th)
    return affinity.affine_transform(g, [c, -s, s, c, 0, 0])


def flight_kite():
    pts = [(100, 5.0), (136, 16.5), (152, 12.5), (152, -12.5), (136, -16.5), (100, -5.0)]
    return Polygon(pts).buffer(-1.0, join_style="round").buffer(1.0, join_style="round")


KNOB_C, KNOB_R, NECK_W = 98.6, 3.0, 3.2
SHAFT_END = 93.0
NOSE = (94.4, 105.0, 6.2)      # s0, s1, half height of the flight's nose
CROSS_S = 126.0                # cross-lap meeting point of the two flights


def dart_body_sw():
    pts = [(0, 1.3), (18, 2.2), (21, 4.4), (50, 4.4), (54, 2.5), (SHAFT_END, 2.5),
           (SHAFT_END, -2.5), (54, -2.5), (50, -4.4), (21, -4.4), (18, -2.2), (0, -1.3)]
    body = Polygon(pts)
    knob = unary_union([G.rect(KNOB_C - SHAFT_END + 0.5, NECK_W, SHAFT_END - 0.5, -NECK_W / 2),
                        G.circle(KNOB_C, 0, KNOB_R, 24)])
    body = unary_union([body, knob]).buffer(0)
    barrel = Polygon([(21, 4.4), (50, 4.4), (50, -4.4), (21, -4.4)])
    rings = unary_union([G.rect(2.4, 20, s0, -10) for s0 in (25.0, 30.5, 36.0, 41.5)])
    eng = rings.intersection(barrel.buffer(-0.5, join_style="mitre"))
    return body, eng


def dart_body_pq():
    body, eng = dart_body_sw()
    body, eng = sw_to_pq(body), sw_to_pq(eng)
    body = body.intersection(box(0.0, -200, 400, 200))
    tab = G.rect(TAB_D + 0.6, TAB_W, -TAB_D, -TAB_W / 2)
    body = unary_union([body, tab]).buffer(0.3, join_style="round").buffer(-0.3, join_style="round")
    return body, eng


def flight_v_sw():
    s0, s1, h = NOSE
    nose = G.rrect(s1 - s0, 2 * h, 1.5, s0, -h)
    socket = unary_union([G.rect(KNOB_C - s0 + 1, NECK_W, s0 - 1, -NECK_W / 2),
                          G.circle(KNOB_C, 0, KNOB_R, 24)]).buffer(C / 2, join_style="mitre")
    slot = G.rect(160 - CROSS_S, tA3 + C, CROSS_S, -(tA3 + C) / 2)
    return unary_union([nose, flight_kite()]).difference(socket).difference(slot).buffer(0)


def flight_h_sw():
    slot = G.rect(CROSS_S - 95, tM3 + C, 95, -(tM3 + C) / 2)   # also clears the 3.2 mm knob
    return flight_kite().difference(slot).buffer(0)


def socket_centres():
    return [pol(R_SOCKET, beta) for _, beta, _ in DARTS]


def socket_slots():
    out = []
    for (alpha, _, _), (cx, cy) in zip(DARTS, socket_centres()):
        r = G.rect(TAB_W + C, T(M3) + C, -(TAB_W + C) / 2, -(T(M3) + C) / 2)
        out.append(affinity.translate(affinity.rotate(r, alpha, origin=(0, 0)), cx, cy))
    return unary_union(out)


def dart_parts():
    body, eng = dart_body_pq()
    fv = sw_to_pq(flight_v_sw())
    fh = flight_h_sw()
    body_poses, fv_poses = [], []
    fh_poses = {RED3: [], BLK3: []}
    fv_by_mat = {RED3: [], BLK3: []}
    for (alpha, _, mat), (cx, cy) in zip(DARTS, socket_centres()):
        e1, e2, n, a, b = dart_frames(alpha)
        O = (cx, Y_RING_FACE, ZC + cy)
        body_poses.append(basis_pose(add(O, mul(n, -tM3 / 2)), e1, e2, n))
        fv_by_mat[mat].append(basis_pose(add(O, mul(n, -tA3 / 2)), e1, e2, n))
        ez = cross(a, n)
        fh_poses[mat].append(basis_pose(add(O, mul(ez, -tA3 / 2)), a, n, ez))
    parts = [Part("dart_body", M3, body, engrave=eng, poses=body_poses,
                  note="3 identical birch darts; barrel grip rings engraved on the top face. "
                       "The straight tab drops into a socket in the bull")]
    for mat, cname in ((RED3, "red"), (BLK3, "black")):
        if fv_by_mat[mat]:
            parts.append(Part(f"dart_flight_main_{cname}", mat, fv, poses=fv_by_mat[mat],
                              note="Main flight: its nose locks onto the dart's tail knob (puzzle joint, "
                                   "drop of CA); rear slot takes the cross flight"))
            parts.append(Part(f"dart_flight_cross_{cname}", mat, fh, poses=fh_poses[mat],
                              note="Cross flight: front slot cross-laps with the main flight"))
    return parts


def dart_points_world():
    """All dart outline vertices in world coordinates (for the swing clearance)."""
    body, _ = dart_body_pq()
    fv = sw_to_pq(flight_v_sw())
    fh = flight_h_sw()
    pts = []
    for (alpha, _, _), (cx, cy) in zip(DARTS, socket_centres()):
        e1, e2, n, a, b = dart_frames(alpha)
        O = (cx, Y_RING_FACE, cy)          # z relative to the axis
        for g in (body, fv):
            for x, y in g.exterior.coords:
                pts.append(add(O, mul(e1, x), mul(e2, y)))
        for x, y in fh.exterior.coords:
            for k in (-1, 1):
                pts.append(add(O, mul(a, x), mul(n, y), mul(cross(a, n), k * tA3 / 2)))
    return pts


_pts = dart_points_world()
SWING = max(math.hypot(p[1], p[2]) for p in _pts)          # max radius about the pivot axis
DART_FRONT = min(p[1] for p in _pts)
DART_RIGHT = max(p[0] for p in _pts)
ZC = HB + max(R_BOARD, SWING) + 8.0     # board centre height: the board + darts flip clear of the base
Z_UP_TOP = ZC + 27.0


# ------------------------------------------------------------------ board parts
def board_parts():
    fixkit_post.reset(SLUG)
    fixkit_post.tints(SLUG, {RED3: ((0.55, 0.01, 0.015), 0.08, 0.6)})
    disc = G.circle(0, 0, R_BOARD, 180)
    parts = []
    parts.append(Part("board_back", W6, disc, poses=[board_pose(Y_BACK)],
                      note="Plain back disc"))
    slots = socket_slots()
    parts.append(Part("board_accent_rear", M3, disc, poses=[board_pose(Y_ACC_R)],
                      note="Birch stripe between back and core (plain)"))
    parts.append(Part("board_accent_front", M3, disc.difference(slots), poses=[board_pose(Y_ACC_F)],
                      note="Birch stripe under the face; the 3 small slots continue the dart sockets"))
    ch = unary_union([G.rect(PIN_CH_LEN + 2, PIN_D + C, R_BOARD - PIN_CH_LEN, -(PIN_D + C) / 2),
                      G.rect(PIN_CH_LEN + 2, PIN_D + C, -R_BOARD - 2, -(PIN_D + C) / 2)])
    parts.append(Part("board_core", W6, disc.difference(ch), poses=[board_pose(Y_CORE)],
                      note="Two radial channels at 3 and 9 o'clock take the brass pivot pins"))

    # face: ONE birch disc UV-printed with the whole board, with the 3 dart sockets cut through
    layers = [(disc, INK["ring"])]
    for k in range(20):
        dark = k % 2 == 0
        layers += [(cell(R_OB, R_TI, k), INK["dark" if dark else "light"]),
                   (cell(R_TI, R_TO, k), INK["red" if dark else "black"]),
                   (cell(R_TO, R_DI, k), INK["dark" if dark else "light"]),
                   (cell(R_DI, R_DO, k), INK["red" if dark else "black"])]
    layers.append((G.circle(0, 0, R_OB, 96), INK["red"]))
    layers.append((G.circle(0, 0, R_IB, 64), INK["gold"]))
    # thin wire lines between segments and round the rings (the printed "spider")
    wires = [G.ring(G.circle(0, 0, r + 0.5, 180), G.circle(0, 0, r - 0.5, 180))
             for r in (R_IB, R_OB, R_TI, R_TO, R_DI, R_DO)]
    for k in range(20):
        a0 = math.radians(seg_angle(k) - 9.0)
        wires.append(LineString([pol(R_OB, math.degrees(a0)), pol(R_DO, math.degrees(a0))]).buffer(0.5))
    layers.append((unary_union(wires), (200, 200, 196)))
    nums = []
    for k, num in enumerate(NUMBERS):
        x, y = pol(R_NUM, seg_angle(k))
        nums.append(G.fit_block_center(G.text(str(num), "sans_bold", 11.0, 0, 0), x, y))
    layers.append((unary_union(nums), INK["num"]))
    face = disc.difference(slots)
    fixkit_post.uv_print(SLUG, "board_face", face, layers, bg=INK["ring"])
    parts.append(Part("board_face", FACE, face, photo=disc.buffer(-0.01), poses=[board_pose(Y_SPIDER)],
                      note="Birch 6 mm board face, UV-printed with the whole dartboard (uv_print/board_face_600dpi"
                           ".png, one fixed layout). The 3 slots at the bull are the dart sockets."))
    return parts


# ------------------------------------------------------------------ frame
def upright_shape():
    post = Polygon([(-33, HB + 40), (33, HB + 40), (27, ZC), (-27, ZC)])
    top = G.circle(0, ZC, 27, 64)
    foot = G.rect(2 * FOOT_U, 12, -FOOT_U, HB)
    neck = G.rect(66, 40, -33, HB + 5)
    prof = unary_union([post, top, foot, neck])
    prof = prof.buffer(30, join_style="round").buffer(-30, join_style="round")
    prof = prof.buffer(-3, join_style="round").buffer(3, join_style="round")
    tabs = unary_union([G.rect(TAB_U[1] - TAB_U[0], HB - Z_BOX + 1, sg * TAB_U[0] if sg > 0 else -TAB_U[1], Z_BOX)
                        for sg in (-1, 1)])
    prof = unary_union([prof, tabs]).buffer(0)
    return prof.difference(G.circle(0, ZC, BUSH_D / 2, 48))


def upright_poses(layer_idx):
    """Upright layer in the YZ plane (local x -> world Y, local y -> world Z, thickness -> world X)."""
    poses = []
    x_in = X_UP_IN + sum(T(m) for m in UP_LAYERS[:layer_idx])
    t = T(UP_LAYERS[layer_idx])
    # right side: thickness toward +X from x_in; left side mirrored
    poses.append(Pose((x_in, 0.0, 0.0), (90, 0, 90)))
    poses.append(Pose((-x_in - t, 0.0, 0.0), (90, 0, 90)))
    return poses


def frame_parts():
    shp = upright_shape()
    w_poses = upright_poses(0) + upright_poses(2)
    return [
        Part("upright_walnut", W6, shp, poses=w_poses,
             note="4 identical: inner and outer layer of each upright. Bushing hole 3/8 in"),
        Part("upright_birch_stripe", M3, shp, poses=upright_poses(1),
             note="2 identical: the birch stripe in the middle of each upright"),
    ]


def base_parts(plate_text):
    L, D = BASE_L, BASE_D
    ox, oy = -L / 2, BASE_Y0 - D / 2
    # upright tab slots, world XY
    slots_w = []
    for sx in (-1, 1):
        x0 = X_UP_IN - C / 2 if sx > 0 else -X_UP_OUT - C / 2
        for u0, u1 in ((TAB_U[0], TAB_U[1]), (-TAB_U[1], -TAB_U[0])):
            slots_w.append(G.rect(UP_T + C, u1 - u0 + C, x0, u0 - C / 2))
    slots_local = affinity.translate(unary_union(slots_w), -ox, -oy)

    box_parts = finger_box(L, D, BOX_H, M6, name="base", lid=False)
    out = []
    for p in box_parts:
        p.poses = [Pose((q.loc[0], q.loc[1] + BASE_Y0, q.loc[2] + Z_BOX), q.rot) for q in p.poses]
        if p.name in ("base_left", "base_right"):
            p.material = W6
            p.note = "Walnut end wall: the finger joints show walnut / birch at the corners"
        if p.name == "base_bottom":
            p.shape = p.shape.difference(slots_local)
            p.note = "Box floor; the upright tabs stand in its 4 slots"
        out.append(p)
    top = G.rrect(L, D, 3.0).difference(slots_local)
    out.append(Part("base_top", W6, top, poses=[Pose((ox, oy, Z_TOP))],
                    note="Walnut top plate on the box walls; the 4 upright tabs pass through it"))
    out.append(Part("base_bottom_plate", W6, G.rrect(L, D, 3.0), poses=[Pose((ox, oy, 0.0))],
                    note="Walnut plinth under the box (glued)"))

    # name plate on the front wall
    PW, PH = 240.0, 24.0
    holes = unary_union([G.circle(7.0, PH / 2, 0.9, 16), G.circle(PW - 7.0, PH / 2, 0.9, 16)])
    txt = G.text(plate_text, "serif_book_bold", 8.0, PW / 2, 0, "center", 0.4, PW - 34)
    txt = G.fit_block_center(txt, PW / 2, PH / 2)
    eng = unary_union([txt, G.border_line(PW, PH, 2.2, 0.6, r=1.5)])
    zc_plate = Z_BOX + BOX_H / 2
    out.append(Part("name_plate", GOLD3, G.rrect(PW, PH, 1.5).difference(holes),
                    engrave=eng, engrave_render="eng_dark",
                    poses=[Pose((-PW / 2, oy, zc_plate - PH / 2), (90, 0, 0))],
                    note="Gold mirror acrylic (Ponoko), REVERSE-engraved: engrave the mirror backing on the BACK "
                         "face (mirror the engraving layer) so the text shows dark on gold. 3M tape + 2 brass "
                         "escutcheon pins on the front wall"))
    return out


def components():
    comps = []
    # pins, bushings, collars (right side along +X, left along -X)
    for sx in (-1, 1):
        rot = (0, 90 * sx, 0)
        comps.append(Component("brass_pivot_pin", "cyl", (PIN_D / 2, PIN_LEN), "brass",
                               [Pose((sx * (R_BOARD - PIN_CH_LEN + 0.5), 0.0, ZC), rot)]))
        comps.append(Component("bronze_bushing", "cyl", (BUSH_D / 2 - 0.05, UP_T), "brass",
                               [Pose((sx * X_UP_IN, 0.0, ZC), rot)]))
        comps.append(Component("bronze_bushing_flange", "cyl", (6.35, 1.6), "brass",
                               [Pose((sx * X_UP_OUT, 0.0, ZC), rot)]))
        comps.append(Component("brass_shaft_collar", "cyl", (7.94, 8.0), "brass",
                               [Pose((sx * (X_UP_OUT + 1.6), 0.0, ZC), rot)]))
    oy = BASE_Y0 - BASE_D / 2
    for x in (-113.0, 113.0):
        comps.append(Component("brass_escutcheon_pin_head", "cyl", (1.6, 0.8), "brass",
                               [Pose((x, oy - 3.0, Z_BOX + BOX_H / 2), (90, 0, 0))]))
    return comps


FULFILMENT = """

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| UV-print + cut the birch 6 mm board face (one fixed layout, $50 setup once) | Pololu | Birch and UV print are Pololu stock |
| Cut walnut 6.4 mm (board back + core, 4 upright layers, base top / bottom plates, 2 end walls), birch 6 / 3 mm (box floor / front / back walls, 2 accent discs, 2 upright stripes, 3 darts), red + black 3 mm acrylic (6 flights), gold mirror 3 mm (plate). Engrave the dart barrels and the plate. Leave the film on the acrylic. | Ponoko | Pololu has no walnut or colour acrylic. Every part fits the 305 x 508 mm sheet; the largest is the 280 mm board disc |
| 2 flanged bronze bushings, 2 brass rods cut to 60 mm, 2 brass shaft collars + hex key, 2 escutcheon pins, 3M tape strip, wood glue, medium CA, 5-minute epoxy, 4 felt pads | Hardware supplier (McMaster-Carr / Amazon Business) | All standard catalogue items; ship bulk to the fabricator, who drops one pre-counted bag in each kit (or the supplier ships the bag straight to the customer) |
| Per-order plate text: edit `PLATE_TEXT` (or call `build(plate_text=...)`), run `python run_kits.py darts-trophy`, send the plate SVG | Andrew (2 minutes) | Remove it with an order form that writes the text and runs the generator, then emails the plate SVG + proof to the fabricator. Only the plate file changes per order |
| Glue the board stack, assemble the base and frame, fit the pins | Customer | About 1 hour plus glue time; printed steps / QR video in the box |
| First test cut (bushing press fit, dart sockets) | Andrew (once) | Fold it into the batched test-cut order for all kits |

No sanding, staining, painting or gluing by us: walnut, birch, the printed face and acrylic come off the laser finished. No oil, paint or wax step for the customer either.
"""


def build(plate_text=PLATE_TEXT, slug=SLUG):
    parts = board_parts() + dart_parts() + frame_parts() + base_parts(plate_text)
    total_h = max(ZC + R_BOARD, Z_UP_TOP)
    width = 2 * (X_UP_OUT + 1.6 + 8.0)
    depth = BASE_D
    summary = (f"Spinning dartboard trophy, {BASE_L:.0f} W x {depth:.0f} D x {total_h:.0f} H mm "
               f"({BASE_L / 25.4:.1f} x {depth / 25.4:.1f} x {total_h / 25.4:.1f} in; {width:.0f} mm across the "
               f"brass collars). A 280 mm layered dartboard in the real 20-segment layout - a UV-printed "
               f"birch face (walnut-brown and cream singles, red/black trebles and doubles, red outer bull, gold "
               f"bull, numbers) on a walnut/birch stack - pivots on brass pins in flanged bronze bushings between two striped walnut uprights. "
               f"Three slotted flat birch darts with red/black acrylic flights stand in the bull. "
               f"Finger-jointed birch/walnut base with a gold mirror plate: {plate_text}.")
    return Product(
        slug, "Dartboard Trophy (180 Club)", 149, "award", summary, parts,
        components=components(), camera="front_3q", stand="table", priority=1,
        hardware=[
            "2 x flanged sintered-bronze (oil-impregnated) sleeve bushing, 1/4 in ID x 3/8 in OD x 5/8 in long, "
            "1/2 in flange (press-fit into the uprights)",
            "2 x solid brass round rod 1/4 in (6.35 mm), cut to 60 mm (pivot pins)",
            "2 x shaft collar, 1/4 in bore, about 5/8 in OD x 5/16 in wide, set-screw, brass (or brass-finish); "
            "+ the matching hex key",
            "2 x brass escutcheon pins #18 x 1/2 in (plate corners)",
            "1 x 3M VHB / 300LSE double-sided tape, 220 x 12 mm (name plate)",
            "Wood glue (Titebond II), 1 oz; medium CA glue, 5 g (dart flights); "
            "5-minute 2-part epoxy, small pack (pins into the board)",
            "4 x self-adhesive felt pads, 12 mm",
        ],
        assembly=[
            "Sort the parts. Keep the film on the acrylic until each step that uses it.",
            "Board stack: glue, in this order, the walnut back disc, the plain birch accent disc, the walnut core "
            "(with the two pin channels) and the birch accent disc with the 3 small slots. Line the edges up, "
            "put the two channels level at 3 and 9 o'clock, and push a brass pin into each channel to check it "
            "slides in. Weigh flat for 1 hour.",
            "Glue the printed board face onto the stack (20 at the top, above the channel line), edges flush and "
            "its 3 bull slots lined up with the slots in the birch layer underneath. Weigh flat for 1 hour.",
            "Darts: push each dart's tail knob into the nose of a main flight (drop of CA), slide the cross flight "
            "onto the main flight's rear slot until the two slots meet (drop of CA), then make the other two the "
            "same way: red, black, red.",
            "Base box: fit the birch floor into the birch front and back walls and the two walnut end walls "
            "(finger joints), glue, and glue the box onto the walnut bottom plate. Check it is square.",
            "Uprights: glue each upright as walnut + birch stripe + walnut, tab ends and bushing holes lined up "
            "(push a pin through the holes to align). Clamp 1 hour. Press a bronze bushing into each from the "
            "outside face until the flange sits on the wood.",
            "Lay the walnut top plate on the box. Push the two uprights down through its slots until the tabs "
            "stand in the box floor and the feet sit on the top plate, bushing flanges facing out.",
            "Pivot: mix a little epoxy and put it in the two pin channels. Hold the board between the uprights "
            "(20 at the top), slide a brass pin through each bushing into its channel until it bottoms out, and "
            "centre the board. Slide a shaft collar onto each pin end against the flange and tighten the set "
            "screw. Let the epoxy cure 1 hour without moving the board.",
            "Push the three darts' tabs into the 3 sockets in the bull (a dot of CA if loose). The board now "
            "turns on its pins; loosen or tighten a collar to set how stiffly it turns.",
            "Peel the plate film, stick the plate on the birch front with the tape, centred, and tap the two "
            "escutcheon pins through its corner holes. Stick the felt pads under the base.",
        ],
        sample_text=plate_text,
        personalization="Plate text: one line, up to about 34 characters (it shrinks to fit). Optional: names or a "
                        "league on the back disc or the base top (back face of the board on request).",
        process_notes=(
            "AUDIT FIX 2026-10-29 (audit 2 #49): the board face was a walnut spider with 63 inlays (20 maple "
            "singles, 41 red/black 6 mm acrylic pieces: 6 mm colour acrylic is not stocked), a maple bull filler "
            "and a gold mirror bull. It is now ONE birch 6 mm disc UV-printed with the whole board (fixed layout, "
            "$50 setup once; the 3 dart sockets are cut through it). The spinning pivot (brass pins in bronze "
            "bushings) is unchanged. Maple -> birch; the gold/black plastic plate -> gold mirror, reverse-engraved; "
            "the optional customer oil/wax step is dropped. Vendor split: Pololu UV-prints and cuts the birch "
            "face (UV print is only at Pololu). Ponoko cuts the walnut (Pololu has no walnut), the other birch "
            "parts (same order) and the red / black flights and gold mirror plate (3 Ponoko acrylic colours). "
            "No paint, stain or solvent work. "
            "Price $149 is a retail guess (it was unset). "
            "BOARD: real 20-segment order with 20 at the top; printed dark segments with red rings and light "
            "segments with black rings. Ring widths are stylised (bull r 18 / 7, trebles 60-70, doubles 100-112 mm). "
            "Numbers are printed cream on a dark ring. "
            f"PIVOT: the board turns about a horizontal axis on two 1/4 in brass pins epoxied into radial channels "
            f"in the core layer, running in flanged bronze bushings; the collars set the friction. The board centre "
            f"is {ZC:.0f} mm up so the board and darts (swing radius {SWING:.0f} mm) can turn a full circle over "
            f"the base. "
            f"DARTS: each dart = birch body + 2 acrylic flights (main flight joined by an in-plane puzzle knob, cross "
            f"flight cross-lapped into it). The dart's straight tab is cut perpendicular to the board while the dart "
            f"leans {THETA:.0f} deg sideways, so it sits tight in a plain 4.65 x 3.35 mm socket. Darts reach "
            f"{-DART_FRONT:.0f} mm in front of the axis (about {-(DART_FRONT - (BASE_Y0 - BASE_D / 2)):.0f} mm past the "
            f"base front edge); the base is set {-BASE_Y0:.0f} mm forward to keep them over it. "
            "MATERIALS / SHEETS (305 x 508 mm): walnut 6.4 x 3 (board back + core, uprights, base top + bottom, "
            "end walls), birch 6 x 1 UV-printed (board face) + birch 6 offcut (box floor / front / back walls), "
            "birch 3 x 1 (2 accent discs + 2 stripes + 3 darts), red 3 mm and black 3 mm acrylic offcuts about "
            "120 x 120 mm (flights), gold mirror 3 mm 240 x 24 mm (plate). "
            "NEEDS A TEST CUT: the 3/8 in bushing press fit (9.55 mm hole), the dart tab sockets through the "
            "printed face and the dart knob / flight joints. "
            "DIFFERENCES FROM THE CONCEPT: the board is a print on one flat face (no layered inlay relief); numbers "
            "are printed on the number ring; the darts' points are birch, not brass; the flights are flat acrylic "
            "crosses; the pivot knobs are brass shaft collars over bronze bushing flanges; the plate is gold mirror "
            "acrylic rather than real brass."
            + FULFILMENT),
    )


@product
def darts_trophy():
    return build(PLATE_TEXT)
