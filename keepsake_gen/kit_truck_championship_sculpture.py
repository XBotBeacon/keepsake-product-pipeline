"""Truck pilot iter9 (21 Dec 2026): truck-championship-sculpture "Champion Doubles", a freestanding desk sculpture.

A NEW kit. It does not touch the live truck-championship-class-plaque files.

Concept: 09_Ideabook/image_queue/out/concept/truck-championship-class-plaque/main.png (orange semi, twin trailers).
iter8 applied review_iter7 (sign removed, walnut livery, ground text, satin trailers, dashed DOT tape, no guardrail,
rear state, birch fifth-wheel throat). iter9 applies review_iter8 fixes 1-7:
  1 no engraving at all on coloured or tinted acrylic (no ridge contours, rays, posts or cab score lines)
  2 the base lines are straight, parallel to the front edge, centred in the open ground (>= 8 mm, >= 20 mm corner)
  3 the trailer lettering is INLAID: cut through the satin skin over a walnut backer, counters glued back
  4 no sun, no hill; the walnut near ridge only at the cab end; the tinted far ridge is silhouette only
  5 "47" inlaid on both cab doors (cut through the skin to the walnut under-skin)
  6 (not possible: the door inner faces are 13 x 23 mm; see BUILD_NOTES)
  7 hero turned 15 deg in its .blend (more end-on), 16:9 renders, a lift state for the fifth wheel

TRACE: the concept's orange truck was masked and rectified from its 3/4 view (1D projective model); truck
coordinates are in rectified concept units (u, row; rows grow downward, trailer roof row 140, ground row 380),
scaled by S mm per unit.

WORLD: X right, Y back (the viewer is at -Y), Z up, mm. Desk at z = 0, road top at ZROAD. The rig is built
straight in a "truck frame" (cab at -X) and each unit (tractor, trailer 1, trailer 2 + dolly) is then yawed about
its real coupling point (kingpin, dolly) into the curve.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "truck-championship-sculpture"
MODEL_DIR = os.path.join(HERE, "..", "..", "05_3D_Models", SLUG)

# ------------------------------------------------------------------ materials (one Ponoko order)
_COL = ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm)", "ponoko")
for key, label, render in [
        ("acrylic_orange_3", "Cast acrylic, orange 3 mm (Ponoko stock colour)", "orange_photo"),
        ("acrylic_black_3", "Cast acrylic, black 3 mm", "black_metal"),
        ("acrylic_smoke_3", "Cast acrylic, grey/smoke tinted transparent 3 mm (Ponoko stock colour)", "acrylic_clear"),
        ("acrylic_red_3", "Cast acrylic, red 3 mm (Ponoko stock colour)", "red_photo")]:
    MATERIALS.setdefault(key, dict(t=3.0, label=label, render=render, laser=True))
    costing.RATES.setdefault(key, _COL)
MATERIALS.setdefault("acrylic_orange_satin_3", dict(
    t=3.0, label="Cast acrylic, orange 3 mm, matte/satin one side, matte face out (ESTIMATE: confirm the stock; "
                 "fallback = the gloss orange sheet with its outer face satin-sanded)", render="orange_photo", laser=True))
costing.RATES.setdefault("acrylic_orange_satin_3", ("Ponoko", 6.0, 0.15, "ESTIMATE (as coloured cast acrylic 3 mm; "
                                                    "matte-one-side stock to confirm)", "ponoko"))
MATERIALS.setdefault("mirror_silver_3", dict(t=3.0, label="Mirror acrylic, silver 3 mm", render="brushed_alu",
                                             laser=True))
costing.RATES.setdefault("mirror_silver_3", ("Ponoko", 9.0, 0.15, "ESTIMATE (mirror acrylic, as acrylic_gold_3)",
                                             "ponoko"))

ORS = "acrylic_orange_satin_3"
LIVERY = {}
OR, BK, SM, RD, MR = "acrylic_orange_3", "acrylic_black_3", "acrylic_smoke_3", "acrylic_red_3", "mirror_silver_3"
W3, W6, B3 = "walnut_3", "walnut_6", "birch_3"
tO, tW3, tW6, tB3 = 3.0, 3.2, 6.4, 3.0
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ text (concept lines, case and size order kept)
HEADER, NAME, CLASS, EVENT = "FIRST PLACE", "Dale Ruiz", "Twin Trailer Class", "State Truck Driving 2027"
NAME_CAP, HEADER_CAP = 13.5, 9.5            # applied walnut 3.2 letters (livery) on the camera-side trailer walls
GROUND_LINES = [(CLASS, 9.5), (EVENT, 9.5)]  # engraved dark into the walnut plinth inside the road's curve
LETTER = [("Home safe,", 9.5), ("every mile.", 9.5)]                        # the hidden letter (buyer's words)
LETTER_W = 79.0              # usable width on the letter card (the 83 mm that clears the doorway, 2 mm each side)
LETTER_CAP = [9.5]           # cap the last build() gave the letter (both lines share it; personalize() reports it)
TRUCK_NO = "47"                              # inlaid walnut (cut through the cab skin) on the far-side door only
NUM_ROW = 296.0                              # baseline row of the number on the cab door
G.FONTS.setdefault("clean_heavy", os.path.join(G.LOCAL_FONT_DIR, "Outfit-Bold.ttf"))
FONT = "clean_heavy"
TRACK = 0.6
PRICE = 479

# ------------------------------------------------------------------ concept units -> mm
S = 0.24
UC = 551.5
GROUND_ROW = 380.0
CLEAR = 0.8

# base stack (z, mm): walnut 6.4 plinth (the dark ground) | birch 3 road cut as the S-curve band
Z_B1, Z_R1, Z_R2 = 0.0, 6.4, 9.4
ZROAD = 9.4


def U(u):
    return (u - UC) * S


def Z(row):
    return ZROAD + CLEAR + (GROUND_ROW - row) * S


def P(pts):
    return Polygon([(U(u), Z(r)) for u, r in pts])


def R(u0, r0, u1, r1):
    return box(min(U(u0), U(u1)), min(Z(r0), Z(r1)), max(U(u0), U(u1)), max(Z(r0), Z(r1)))


def C(u, r, rad_u):
    return Point(U(u), Z(r)).buffer(rad_u * S, 48)


def eline(p0, p1, w=0.6):
    """Engraved score line (mm coordinates)."""
    return LineString([p0, p1]).buffer(w / 2, quad_segs=4)


def eline_u(u0, r0, u1, r1, w=0.6):
    return eline((U(u0), Z(r0)), (U(u1), Z(r1)), w)


def sever_islands(shp, radii=(0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.05), passes=2):
    """Inlay cut-outs leave near-islands of skin (the 4's tiny counter, the inside of a C, a pocket in the S)
    joined to the rest by a neck thinner than 2 mm. Each is severed ONCE, with a single 0.15 mm kerf across its
    narrowest neck, so it becomes a clean island glued back on the walnut like a closed counter. One pass on the
    original shape (no iteration), so no stray kerfs."""
    from shapely.ops import nearest_points
    if passes > 1:
        shp = sever_islands(shp, radii, passes - 1)
    base = G.polys(shp)
    found = []                                    # (core, r, others) at the smallest radius each near-island appears
    for r in radii:
        cs = G.polys(shp.buffer(-r, quad_segs=4))
        for q0 in base:
            inside = sorted([c for c in cs if q0.buffer(0.01).contains(c)], key=lambda c: -c.area)
            for q in inside[1:]:
                if any(q.centroid.distance(f.centroid) < 1.5 or f.buffer(0.2).intersects(q) for f, _, _ in found):
                    continue
                found.append((q, r, [c for c in inside if c is not q]))
    cuts = []
    for q, r, mains in found:
        a, b = nearest_points(q, unary_union(mains))
        dx, dy = b.x - a.x, b.y - a.y
        L = math.hypot(dx, dy) or 1.0
        if L > 2 * r + 0.5:
            # the cores are joined by a channel (an S or e aperture): cut ACROSS it at its middle
            mx, my = (a.x + b.x) / 2, (a.y + b.y) / 2
            h = r + 0.4
            nx, ny = -dy / L, dx / L
            line = LineString([(mx - nx * h, my - ny * h), (mx + nx * h, my + ny * h)])
        else:
            ext = r + 0.4
            line = LineString([(a.x - dx / L * ext, a.y - dy / L * ext), (b.x + dx / L * ext, b.y + dy / L * ext)])
        cuts.append(line.buffer(0.075, cap_style="flat"))
    if cuts:
        shp = shp.difference(unary_union(cuts))
    keep = [Polygon(q.exterior, [i for i in q.interiors if Polygon(i).area >= 1.0]) for q in G.polys(shp)
            if q.area >= 1.0]
    return unary_union(keep)


def smooth(g, r=0.8):
    return g.buffer(r, quad_segs=6).buffer(-2 * r, quad_segs=6).buffer(r, quad_segs=6)


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def mirror_x(g):
    return affinity.scale(g, -1, 1, origin=(0, 0))


# Y stack (mm, mirrored about y = 0)
Y_SKIN, Y_USKIN, Y_CORE = 18.2, 15.2, 12.0
Y_CH = 6.4                    # chassis: 2 x walnut 6.4 (every axle bearing is 12.8 mm of laminated walnut)
CH_FRONTS = [-6.4, 0.0]
WASH = 1.6
Y_WIN = Y_CH + WASH + 0.26    # wheel inner face: 0.26 mm end play each side
AXLE_FREE, PRESS, SLIP = 3.48, 3.05, 3.2
PIN_STEER = 34.925            # 1/8 x 1-3/8 in: single steer wheels (stack 9.2 mm, flush)
PIN_DUAL = 41.275             # 1/8 x 1-5/8 in: duals (stack 12.2 mm, pin end stands 0.18 mm proud = hub nut)
PIN_SHORT = 12.7              # 1/8 x 1/2 in: kingpin, door hinge pins


def layer_poses(t, y_fronts):
    return [Pose((0.0, yf + t, 0.0), (90, 0, 0)) for yf in y_fronts]


def side_pose(s, y_in, a_plus_b=0.0):
    """Upright X-Z part on side s whose engraved ('top') face faces outward. s=-1: local = world.
    s=+1: rotated 180 deg about Z, so a shape symmetric about its own x-centre lands on [a, b] with loc x = a+b."""
    if s < 0:
        return Pose((0.0, -y_in, 0.0), (90, 0, 0))
    return Pose((a_plus_b, y_in, 0.0), (90, 0, 180))


YZ_FRONT = (90.0, 0.0, -90.0)   # local x -> world -y, local y -> z, thickness -> -x (top face toward -X)
YZ_BACK = (90.0, 0.0, 90.0)     # local x -> world y, local y -> z, thickness -> +x


def yz_shape(g, facing_front=True):
    return mirror_x(g) if facing_front else g


# ------------------------------------------------------------------ the tractor (concept units)
BODY_TRACTOR = [(42, 326), (42, 250), (60, 244), (82, 240), (100, 200), (106, 190), (118, 176), (136, 163),
                (160, 152), (190, 144), (220, 140), (286, 140), (292, 146), (292, 310), (182, 310), (182, 326)]
STEER = (135.0, 342.0, 38.0)
DRIVE = [(351.0, 351.0, 29.0), (407.0, 351.0, 29.0)]
T1_AX = [(662.0, 351.0, 29.0), (719.0, 351.0, 29.0)]
T2_AX = [(731.0, 351.0, 29.0), (792.0, 351.0, 29.0), (987.0, 351.0, 29.0), (1051.0, 351.0, 29.0)]
ARCH_CORE, ARCH_SKIN = 45.0, 50.0
STACK_NOTCH = (266.0, 292.5)
STACK_U, STACK_Y, STACK_D = 279.0, 13.5, 6.35
FW_U = 340.0
TRAILER1 = (300.0, 750.0)     # iter8: both pups 450 units (108 mm), as real doubles: room for the walnut livery
TRAILER2 = (662.0, 1112.0)
T_SHIFT = 95.0                # trailer 2 group moves back by trailer 1's extra length (concept units)
ROOF_ROW = 140.0
FLOOR_ROW = GROUND_ROW - (19.12 - CLEAR) / S
FRAME_TOP_ROW = GROUND_ROW - (13.12 - CLEAR) / S
FRAME_BOT_ROW = 366.0
FRAME_REAR_U = 452.0
GRILLE_U = 20.0
BUMPER_U = 8.0
OFF1 = 9.0                    # trailer 1 sits 9 mm further back than the concept (room for the reefer unit)
OFF2 = OFF1 + 3.0 + T_SHIFT * S   # trailer 2 a further 3 mm back (boxes clear at 10 deg) + trailer 1's extra length
A_TR, A_T1, A_T2 = 24.0, 14.0, 4.0   # world yaw of each unit (nose toward the viewer); 10 deg at each coupling


def tractor_body():
    return smooth(P(BODY_TRACTOR), 0.6)


def arch(r_u):
    return C(STEER[0], STEER[1], r_u)


def notch():
    return R(STACK_NOTCH[0], 120, STACK_NOTCH[1] + 3, 300)


WIN_A = [(106, 207), (166, 207), (158, 234), (94, 234)]
WIN_D = [(186, 208), (214, 208), (214, 244), (186, 244)]


def hood_vents():
    return unary_union([R(52, 264 + 16 * k, 88, 272 + 16 * k) for k in range(4)])


def skin_lines():
    """Concept door / sleeper / fairing lines as engraved score lines (review fix 4: no black cut-outs)."""
    return unary_union([eline_u(176, 232, 176, 300), eline_u(262, 200, 262, 300), eline_u(124, 188, 184, 188),
                        eline_u(222, 190, 252, 190), eline_u(252, 190, 252, 160), eline_u(180, 300, 258, 300)])


NUM_CX = U(219)                # door centre (world x, tractor frame)


def tractor_frame():
    """Two identical walnut 6.4 layers, bumper to tail: steer + drive bearings, both tabs, kingpin relief."""
    g = unary_union([R(19, 330, 42, 362), R(42, 326, 182, FRAME_BOT_ROW), R(182, 310, 292, FRAME_BOT_ROW),
                     R(292, FRAME_TOP_ROW, FRAME_REAR_U, FRAME_BOT_ROW)])
    bosses = unary_union([C(u, r, 4.6 / S) for u, r, _ in [STEER] + DRIVE])
    g = unary_union([g, bosses.intersection(R(19, 300, FRAME_REAR_U, 400)), tab(379.0), tab(226.0)])
    holes = unary_union([C(u, r, AXLE_FREE / 2 / S) for u, r, _ in [STEER] + DRIVE])
    xk = U(FW_U) + OFF1
    relief = box(xk - 2.4, Z(FRAME_TOP_ROW) - 1.2, xk + 2.4, Z(FRAME_TOP_ROW) + 1)
    return g.difference(holes).difference(relief)


def tab(u, w=8.0):
    """Locating tab: down through the asphalt and the birch bed, rests on the walnut plinth."""
    return box(U(u) - w / 2, Z_R1, U(u) + w / 2, Z(FRAME_BOT_ROW) + 0.5)


TABS = [("T", 379.0), ("T", 226.0), ("1", 690.5), ("2", 761.5), ("2", 1019.0)]


def hanger(u0, u1, axles, extra=None):
    g = R(u0, FLOOR_ROW - 2 * tB3 / S, u1, FRAME_BOT_ROW)
    g = unary_union([g] + [C(u, r, 4.6 / S) for u, r, _ in axles] + ([extra] if extra is not None else []))
    holes = unary_union([C(u, r, AXLE_FREE / 2 / S) for u, r, _ in axles])
    return g.difference(holes)


# ------------------------------------------------------------------ articulation (truck frame -> world)
K_T = (U(FW_U) + OFF1, 0.0)                                    # kingpin (tractor frame)
D_T = ((U(TRAILER1[1]) + OFF1 + U(TRAILER2[0]) + OFF2) / 2, 0.0)   # dolly pivot (between the boxes)
KW = (-67.0, -4.0)                                             # kingpin in the world (sets the rig on the base)


def _rot(v, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def unit_map(unit):
    """Returns (f(x, y) -> world (x, y), world yaw) for unit 'T', '1' or '2'."""
    if unit == "T":
        return (lambda x, y: tuple(KW[i] + _rot((x - K_T[0], y), A_TR)[i] for i in (0, 1))), A_TR
    if unit == "1":
        return (lambda x, y: tuple(KW[i] + _rot((x + OFF1 - K_T[0], y), A_T1)[i] for i in (0, 1))), A_T1
    dw = tuple(KW[i] + _rot((D_T[0] - K_T[0], 0.0), A_T1)[i] for i in (0, 1))
    return (lambda x, y: tuple(dw[i] + _rot((x + OFF2 - D_T[0], y), A_T2)[i] for i in (0, 1))), A_T2


def unit_of(name):
    if name.startswith(("t1_", "trailer1")):
        return "1"
    if name.startswith(("t2_", "trailer2", "dolly")):
        return "2"
    return "T"


def place_rig(parts, comps):
    for obj in list(parts) + list(comps):
        f, a = unit_map(unit_of(obj.name))
        new = []
        for q in obj.poses:
            x, y, z = q.loc
            X, Y = f(x, y)
            rx, ry, rz = q.rot
            new.append(Pose((X, Y, z), (rx, ry, rz + a)))
        obj.poses = new


def to_world(g, unit):
    f, _ = unit_map(unit)
    from shapely.ops import transform
    return transform(lambda x, y, z=None: f(x, y), g)


# ------------------------------------------------------------------ base and scene (world)
BX0, BX1, BY0, BY1 = -150.0, 150.0, -64.0, 67.0


def plinth_outline(inset=0.0, r=9.0):
    return box(BX0 + inset, BY0 + inset, BX1 - inset, BY1 - inset).buffer(-r).buffer(r)


def road_centreline():
    """S-curve: off the front-left edge, along the articulated rig, then bending back the other way."""
    fT, _ = unit_map("T")
    f1, _ = unit_map("1")
    f2, _ = unit_map("2")
    nose = fT(U(BUMPER_U), 0)
    hd = _rot((-1.0, 0.0), A_TR)
    pts = [(nose[0] + hd[0] * 90, nose[1] + hd[1] * 90), nose, fT(U(180), 0), K_T and f1(U(FW_U), 0),
           f1(U(600), 0), f2(U(TRAILER2[0]), 0), f2(U(880), 0), f2(U(TRAILER2[1]), 0)]
    end = pts[-1]
    tail = _rot((1.0, 0.0), A_T2 - 16)          # iter8: the S bends back toward the front at the right end
    pts += [(end[0] + tail[0] * 30, end[1] + tail[1] * 30), (end[0] + 70, end[1] + tail[1] * 70)]
    for _ in range(3):
        new = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            new += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        new.append(pts[-1])
        pts = new
    return LineString(pts)


ROAD_HALF = 25.5


def asphalt_shape():
    cl = road_centreline()
    band = cl.buffer(ROAD_HALF, cap_style="flat", quad_segs=16)
    dashes = []
    L = cl.length
    d = 4.0
    while d + 12 < L:
        seg = LineString([cl.interpolate(d + k * 1.5) for k in range(9)])
        dashes.append(seg.buffer(1.2, cap_style="flat"))
        d += 34.0
    return band.difference(unary_union(dashes))


def ridge_poly(pts, base_z=Z_R1):
    top = list(pts)
    for _ in range(2):
        new = [top[0]]
        for a, b in zip(top, top[1:]):
            new += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        new.append(top[-1])
        top = new
    return Polygon([(top[0][0], base_z)] + top + [(top[-1][0], base_z)])


# three ridge layers (x, z), each tapering into the bed at both ends
# iter8 scenery: two low rolling ridges the full length of the back edge (x, z); both taper into the plinth
RIDGE_BACK = [(-147, 6.4), (-138, 44), (-120, 68), (-98, 76), (-74, 71), (-50, 64), (-30, 63), (-8, 68), (16, 73),
              (42, 67), (72, 69), (102, 71), (126, 58), (140, 34), (147, 6.4)]      # tinted far ridge, 3 soft peaks
RIDGE_MID = [(-148, 6.4), (-142, 22), (-130, 30), (-114, 34), (-98, 30), (-86, 20), (-78, 6.4)]  # walnut, cab end
Y_MID, Y_BACKR = 56.0, 59.4                  # near ridge front face; far ridge front face
GROUND_AT = (46.0, -56.0)                    # centre-x and bottom of the engraved event lines (world x, y)
GROUND_CHECK = {}


def pines(xs, z_base):
    out = []
    for x, h in xs:
        tri = Polygon([(x - h * 0.32, z_base), (x, z_base + h), (x + h * 0.32, z_base)])
        out.append(tri.exterior.buffer(0.3, quad_segs=2))
        out.append(eline((x, z_base - 2.0), (x, z_base), 0.6))
    return unary_union(out)


# ------------------------------------------------------------------ build
def build():
    parts, comps = [], []
    text_geoms = {}
    sym = lambda yo, t: [-yo, yo - t]

    # ================= TRACTOR
    body = tractor_body()
    wins = [P(WIN_A), P(WIN_D)]
    nt = notch()
    lines = skin_lines()
    skin = largest(body.difference(arch(ARCH_SKIN)).difference(nt).difference(hood_vents())
                   .difference(unary_union(wins)))
    # iter9: no engraving on the orange; the buyer's truck number is INLAID: cut through the skin so the walnut
    # under-skin shows through it (dark, recessed 3 mm); the 4's counter is a skin island glued back on the walnut
    # touch-up (iter9 final): the camera-side number is dropped: it crowded the grab handle / door seam / stack,
    # and the sleeper panel aft of the seam has no room for it with 4 mm clearances (54 mm2 in all; nothing is
    # left after a 4 mm inset). The number stays on the far-side door only.
    for s, nm in [(-1, "cab_skin_n"), (1, "cab_skin_p")]:
        if s < 0:
            shp, pose = skin, side_pose(-1, Y_USKIN)
            note = "Glossy orange outer skin of the tractor (camera side), no engraving: the hood vents are cut through."
        else:
            num = G.text(TRUCK_NO, FONT, 9.5, -NUM_CX, Z(NUM_ROW), "center", TRACK)
            num = unary_union([q.buffer(1.3, join_style="mitre").buffer(-1.3, join_style="mitre")
                               for q in G.polys(num)])          # close the 4's sliver counter (glyph by glyph)
            shp, pose = sever_islands(mirror_x(skin).difference(num)), side_pose(1, Y_USKIN, 0.0)
            note = (f"Glossy orange outer skin of the tractor (far side), no engraving: the hood vents and the truck "
                    f"number '{TRUCK_NO}' (9.5 mm caps, door) are cut through to the walnut under-skin (the 4's "
                    "counter is glued back).")
        parts.append(Part(nm, OR, shp, poses=[pose], note=note))
    uskin = body.difference(arch(ARCH_CORE)).difference(nt)
    ws_a, ws_b = (U(82), Z(240)), (U(100), Z(200))
    ws_strip = LineString([ws_a, ws_b]).buffer(tO + 0.1, cap_style="flat", single_sided=True)
    ws_recess = LineString([ws_a, ws_b]).buffer(-(tO + 0.1), cap_style="flat", single_sided=True)
    ws_recess = ws_recess if ws_recess.intersection(body).area > ws_strip.intersection(body).area else ws_strip
    ws_recess = affinity.scale(ws_recess, 1.25, 1.25, origin=ws_recess.centroid).intersection(body.buffer(1))
    core_out = body.difference(arch(ARCH_CORE)).difference(nt).difference(ws_recess)
    core_in = body.difference(arch(ARCH_CORE)).difference(ws_recess)
    parts += [
        Part("cab_underskin", W3, largest(uskin), poses=layer_poses(tW3, sym(Y_USKIN, tW3)),
             note="Walnut under-skin, one each side: shows in the vents and round the tinted windows, and as the "
                  "fender trim ring."),
        Part("cab_core_outer", OR, largest(core_out), poses=layer_poses(tO, sym(Y_CORE, tO)),
             note="Outer orange core layer each side (notched at the rear corners for the exhaust stacks)."),
        Part("cab_core", OR, largest(core_in), poses=layer_poses(tO, [-9.0, -6.0, -3.0, 0.0, 3.0, 6.0]),
             note="Six inner orange core layers: the cab reads as solid glossy orange from above."),
    ]
    win_parts = [w.buffer(-0.12, join_style="mitre") for w in wins]
    parts.append(Part("cab_window_side", SM, win_parts[0], poses=layer_poses(tO, sym(Y_SKIN, tO)),
                      note="Tinted window inlay, glued onto the walnut in its skin opening."))
    parts.append(Part("cab_window_door", SM, win_parts[1], poses=layer_poses(tO, sym(Y_SKIN, tO)),
                      note="Tinted door-window inlay."))
    # West-Coast mirror (mirror head on a black arm), grab handle: glued to the skin face, both sides
    arm = R(108, 205, 115, 236).buffer(0.4)
    head = R(102, 196, 117, 244).buffer(-1.0).buffer(1.6)
    grab = R(166, 246, 175, 298).buffer(-0.4).buffer(0.4)
    parts.append(Part("cab_mirror_arm", BK, arm, poses=layer_poses(tO, sym(Y_SKIN + tO, tO)),
                      note="Black mirror arm block, glued on the skin at the A-pillar (one each side)."))
    parts.append(Part("cab_mirror_head", MR, head, poses=layer_poses(tO, sym(Y_SKIN + 2 * tO, tO)),
                      note="Mirror-acrylic West-Coast mirror head, glued on its arm (one each side)."))
    parts.append(Part("cab_grab_handle", MR, grab, poses=layer_poses(tO, sym(Y_SKIN + tO, tO)),
                      note="Mirror-acrylic grab handle beside the door line (one each side)."))

    # front end: mirror grille (bars cut, black backer behind), headlight inlays, black bumper + mirror face
    g_top, g_bot = Z(250), Z(326)
    grille = box(-Y_SKIN, g_bot, Y_SKIN, g_top).buffer(-1.2).buffer(1.2)
    lamps = unary_union([box(sg * 13.2 - 1.9, g_bot + 4.0, sg * 13.2 + 1.9, g_bot + 9.0).buffer(0.9) for sg in (-1, 1)])
    nbar = int((g_top - g_bot - 3.6 - 2.4 - 2.0) // 4.4) + 1
    bars = unary_union([box(-7.6, g_bot + 3.6 + k * 4.4, 7.6, g_bot + 3.6 + k * 4.4 + 2.4).buffer(0.3)
                        for k in range(nbar)])
    xg = U(GRILLE_U)
    parts.append(Part("grille", MR, yz_shape(grille.difference(bars).difference(lamps)),
                      poses=[Pose((xg + tO, 0.0, 0.0), YZ_FRONT)],
                      note="Mirror-acrylic grille: four bar slots and two lamp openings show the black backer."))
    parts.append(Part("grille_backer", BK, yz_shape(grille), poses=[Pose((xg + 2 * tO, 0.0, 0.0), YZ_FRONT)],
                      note="Black backer behind the grille, glued to the hood front."))
    parts.append(Part("headlight", MR, yz_shape(lamps.buffer(-0.8)), poses=[Pose((xg + tO, 0.0, 0.0), YZ_FRONT)],
                      note="Mirror headlight reflectors, set into the grille's lamp openings on the black backer "
                           "(one part, two lamps)."))
    bump = box(-19.4, Z(362), 19.4, Z(312)).buffer(-2.5).buffer(2.5)
    xb_ = U(BUMPER_U) + tO
    parts.append(Part("bumper", BK, yz_shape(bump), poses=[Pose((xb_, 0.0, 0.0), YZ_FRONT)],
                      note="Black bumper, glued to the frame nose and the grille foot."))
    parts.append(Part("bumper_face", MR, yz_shape(bump.buffer(-1.4)), poses=[Pose((xb_ - tO, 0.0, 0.0), YZ_FRONT)],
                      note="Mirror bumper face laminated on the black bumper (black edge line shows round it)."))
    # windshield
    a, b = (U(82), Z(240)), (U(100), Z(200))
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    n_out = (-d[1], d[0])
    if n_out[0] > 0:
        n_out = (-n_out[0], -n_out[1])
    rot = euler_from_axes((0.0, -1.0, 0.0), (d[0], 0.0, d[1]), (n_out[0], 0.0, n_out[1]))
    a = (a[0] - n_out[0] * (tO + 0.1), a[1] - n_out[1] * (tO + 0.1))
    parts.append(Part("windshield", SM, box(-Y_CORE + 0.15, 0.4, Y_CORE - 0.15, L - 0.4),
                      poses=[Pose((a[0], 0.0, a[1]), rot)], note="Tinted windshield, flush in its recess."))

    # frame, fifth wheel (birch under, mirror top)
    parts.append(Part("tr_frame", W6, tractor_frame(), poses=layer_poses(tW6, CH_FRONTS),
                      note="Tractor chassis, two walnut 6.4 layers bumper to tail: steer and drive axle bearings "
                           "(12.8 mm of walnut each), both locating tabs, the kingpin relief; the cab sits on it."))
    xk = U(FW_U) + OFF1
    fw = Point(xk, 0).buffer(9.4, 64)
    throat = unary_union([box(xk, -AXLE_FREE / 2, xk + 12, AXLE_FREE / 2),
                          Polygon([(xk + 5.0, -AXLE_FREE / 2), (xk + 10.0, -5.4), (xk + 10.0, 5.4),
                                   (xk + 5.0, AXLE_FREE / 2)]),
                          box(xk + 9.9, -5.4, xk + 12, 5.4),
                          Point(xk, 0).buffer(AXLE_FREE / 2, 24)])
    fw_plate = fw.difference(throat)
    R_IN = 7.0
    fw_core = fw_plate.intersection(Point(xk, 0).buffer(R_IN, 64))
    fw_ring = largest(fw_plate.difference(Point(xk, 0).buffer(R_IN, 64)))
    zf = Z(FRAME_TOP_ROW)
    jaw = unary_union([eline((xk - 4.4, -3.6), (xk - 4.4, 3.6)), Point(xk - 2.6, -4.4).buffer(0.8, 16)])
    parts.append(Part("fifth_wheel_base", B3, fw_plate, poses=[Pose((0, 0, zf))],
                      note="Fifth wheel, lower birch plate with the V throat."))
    parts.append(Part("fifth_wheel_core", B3, fw_core, engrave=jaw.intersection(fw_core.buffer(-0.8)),
                      poses=[Pose((0, 0, zf + tB3))],
                      note="Fifth wheel, upper birch plate (same throat): the kingpin's guide and running seat are "
                           "6 mm of laminated birch only (B12); the round end is the 0.3 mm running seat and stop."))
    parts.append(Part("fifth_wheel_ring", MR, fw_ring, poses=[Pose((0, 0, zf + tB3))],
                      note="Mirror-acrylic cosmetic ring round the birch core (C-shape, open at the throat). The "
                           "kingpin never touches it."))

    # stacks (1.4x taller), fuel tanks (visible), mirror tank straps, tractor mud flaps
    z_ledge = Z(300)
    comps.append(Component("exhaust_stack", "cyl", (STACK_D / 2, 70.0), "brushed_alu",
                           [Pose((U(STACK_U), s * STACK_Y, z_ledge)) for s in (-1, 1)]))
    tank_r, tank_y, tank_z = 6.35, 15.0, Z(310) - 8.7
    tx0, tx1 = U(186), U(286)
    comps.append(Component("fuel_tank", "cyl", (tank_r, tx1 - tx0), "brushed_alu",
                           [Pose((tx0, s * tank_y, tank_z), (0, 90, 0)) for s in (-1, 1)]))
    strap = unary_union([Point(tank_y, tank_z).buffer(8.5, 48),
                         box(tank_y - 4.0, tank_z, tank_y + 4.0, Z(310))]).difference(
        Point(tank_y, tank_z).buffer(tank_r + 0.1, 48))
    parts.append(Part("tank_strap", MR, strap, poses=[Pose((x, 0.0, 0.0), YZ_BACK) for x in (U(198), U(268))] +
                      [Pose((x + tO, 0.0, 0.0), YZ_FRONT) for x in (U(198), U(268))],
                      note="Mirror-acrylic tank straps (two each side), glued to the chassis side and the cab "
                           "underside; the aluminium tanks are glued into them."))
    flap_shape = lambda ztop: box(Y_CH, ZROAD + 3.0, 20.5, ztop).buffer(-0.6).buffer(0.6)
    xfl = U(DRIVE[1][0]) + 9.0
    parts.append(Part("tr_mudflap", BK, flap_shape(Z(FRAME_TOP_ROW)),
                      poses=[Pose((xfl, 0.0, 0.0), YZ_BACK), Pose((xfl + tO, 0.0, 0.0), YZ_FRONT)],
                      note="Black mud flaps behind the drive axles, glued to the chassis sides."))

    # ================= TRAILERS
    zfl, zroof = Z(FLOOR_ROW), Z(ROOF_ROW)
    LIVERY.clear()
    for unit, (u0, u1), axles in [("1", TRAILER1, T1_AX), ("2", TRAILER2, T2_AX)]:
        p = f"t{unit}_"
        xa, xb = U(u0), U(u1)
        x_in0 = xa + tO
        x_in1 = xb - tO if unit == "1" else xb
        wall = box(x_in0, zfl, x_in1, zroof - tO)
        xc = (x_in0 + x_in1) / 2
        z_rail = zfl + 6.0
        z_top = zroof - tO
        # walnut livery, INLAID (iter9, review_iter8 fix 3): the letters are cut through the camera-side satin skin
        # and a walnut 3.2 backer glued to the skin's inside face shows through them, dark and recessed 3 mm. The
        # counters (D, e, R, a, P, A) are the skin's own islands, glued back on the backer on an engraved outline.
        cap = NAME_CAP if unit == "1" else HEADER_CAP
        base_z = z_rail + (z_top - z_rail - NAME_CAP) / 2
        livery = G.text(NAME if unit == "1" else HEADER, FONT, cap, xc, base_z, "center", TRACK)
        lv_b = livery.bounds
        LIVERY[unit] = dict(text=livery, wall=(x_in0, x_in1, z_rail, z_top))
        x_bk1 = lv_b[2] + 2.5 if unit == "1" else min(lv_b[2] + 2.5, xb - 6.2 - 0.5)   # clear of the door liners
        backer = box(lv_b[0] - 2.5, lv_b[1] - 2.5, x_bk1, lv_b[3] + 2.5)
        counters = unary_union([Polygon(r) for q in G.polys(livery) for r in q.interiors])
        reg = counters.boundary.buffer(0.1, quad_segs=2) if not counters.is_empty else None
        parts.append(Part(f"{p}livery_backer", W3, backer, engrave=reg, poses=[side_pose(-1, Y_USKIN - tW3)],
                          note=f"Walnut 3.2 backer behind the inlaid '{NAME if unit == '1' else HEADER}' ({cap} mm "
                               "caps, Outfit Bold), glued to the inside face of the camera-side skin; the counters' "
                               "registration outline is engraved on it (0.2 mm)."))
        for s, sn in [(-1, "n"), (1, "p")]:
            shp = sever_islands(wall.difference(livery)) if s < 0 else wall
            parts.append(Part(f"{p}wall_{sn}", ORS, shp, poses=[side_pose(s, Y_USKIN, x_in0 + x_in1)],
                              note="Satin orange trailer side wall (matte face out), no engraving." +
                                   (" The camera-side wall has the livery cut through it; its counter islands are "
                                    "glued back on the walnut backer." if s < 0 else "")))
        # black lower rail with notches along its top edge; red DOT tape pieces sit in the notches (6 red / 6 black)
        rail = box(x_in0 + 1.5, zfl, x_in1 - 1.5, z_rail)
        L_r = x_in1 - x_in0 - 3.0
        nd = int((L_r - 6.0) / 12.0)
        x_d0 = xc - (nd * 12.0 - 6.0) / 2
        dash_cut = [box(x_d0 + k * 12.0, z_rail - 2.6, x_d0 + k * 12.0 + 6.0, z_rail + 1) for k in range(nd)]
        rail = rail.difference(unary_union(dash_cut))
        dashes = unary_union([box(x_d0 + k * 12.0 + 0.1, z_rail - 2.5, x_d0 + k * 12.0 + 5.9, z_rail)
                              for k in range(nd)])
        parts.append(Part(f"{p}lower_rail", BK, rail, poses=[side_pose(s, Y_SKIN, x_in0 + x_in1) for s in (-1, 1)],
                          note="Black lower rail, 6 mm, glued proud of each wall; its top edge is notched every "
                               "12 mm for the red DOT tape pieces."))
        parts.append(Part(f"{p}dot_tape", RD, dashes,
                          poses=[side_pose(s, Y_SKIN, x_in0 + x_in1) for s in (-1, 1)],
                          note=f"Red DOT conspicuity tape: {nd} red 6 x 2.5 mm pieces per side, set in the rail's "
                               "notches (alternating 6 mm red / 6 mm black rail)."))
        cl = box(0, z_top - 3.0, 3.0, z_top - 0.8).buffer(-0.4).buffer(0.4)
        cl_poses = []
        for x0 in (x_in0 + 0.8, x_in1 - 3.8):
            cl_poses += [Pose((x0, -Y_SKIN, 0.0), (90, 0, 0)), Pose((x0 + 3.0, Y_SKIN, 0.0), (90, 0, 180))]
        parts.append(Part(f"{p}clearance_light", RD, cl, poses=cl_poses,
                          note="Small red clearance lights tucked into the top corners of each side."))
        roof = box(xa, -Y_SKIN, xb, Y_SKIN).buffer(-1.0).buffer(1.0)
        floor_ = box(x_in0, -Y_USKIN + 0.1, x_in1, Y_USKIN - 0.1)
        if unit == "2":
            hinge = [(xb - 3.1, s * 10.5) for s in (-1, 1)]
            lobes = unary_union([Point(h).buffer(3.6, 32) for h in hinge])
            press = unary_union([Point(h).buffer(PRESS / 2, 24) for h in hinge])
            roof = unary_union([roof, lobes]).difference(press)
            liner = unary_union([box(x_in0, -Y_USKIN + 0.1, xb, Y_USKIN - 0.1), lobes]).difference(press)
            liner = liner.difference(box(x_in0 + 6.0, -1.8, xb + 1.0, 1.8))
            parts.append(Part("t2_roof_liner", W3, liner, poses=[Pose((0, 0, zroof - tO - tW3))],
                              note="Walnut liner under trailer 2's roof: with the roof it is the 6.2 mm laminated "
                                   "upper bearing for both door hinge pins (press fit); the letter's top edge runs "
                                   "in its centre slot (0.3 mm each side), open at the rear."))
            slot_ = box(x_in0 + 6.0, -1.8, xb + 1.0, 1.8)
            floor_ = unary_union([floor_, lobes]).difference(press).difference(slot_)
            sill = box(xb - 14.0, 6.6, xb, Y_USKIN - 0.1)
            sill = unary_union([sill, Point(hinge[1]).buffer(3.6, 32)]).difference(
                Point(hinge[1]).buffer(PRESS / 2, 24))
            parts.append(Part("t2_sill", W3, sill, poses=[Pose((0, 0, zfl + 2 * tB3 - tW3))],
                              count=None, note="Walnut sill under the floor at each rear corner: with the floor it "
                                               "is the 6.2 mm laminated lower bearing for a door hinge pin."))
            parts[-1].poses = [Pose((0, 0, zfl + 2 * tB3 - tW3)), Pose((0, 0, zfl + 2 * tB3), (180, 0, 0))]
        parts.append(Part(f"{p}roof", ORS, roof, poses=[Pose((0, 0, zroof - tO))],
                          note="Satin orange roof (matte face up), glued on the wall tops."))
        parts.append(Part(f"{p}floor", B3, floor_, poses=[Pose((0, 0, zfl + 2 * tB3))],
                          note="Birch floor between the walls, 6 mm up from their bottom edge."))
        end = box(-Y_SKIN, zfl, Y_SKIN, zroof).buffer(-0.8).buffer(0.8)
        end_poses = [Pose((xa, 0.0, 0.0), YZ_BACK)] + ([Pose((xb - tO, 0.0, 0.0), YZ_BACK)] if unit == "1" else [])
        parts.append(Part(f"{p}end", ORS, yz_shape(end, False), poses=end_poses,
                          note="Satin orange end plate(s)."))

    # running gear (2 x walnut 6.4 each; tabs in both layers)
    parts.append(Part("t1_gear", W6, unary_union([hanger(631, 750, T1_AX), tab(690.5)]),
                      poses=layer_poses(tW6, CH_FRONTS), note="Trailer 1 tandem, two layers with the locating tab."))
    parts.append(Part("t2_dolly", W6, unary_union([hanger(700, 824, T2_AX[:2]), tab(761.5)]),
                      poses=layer_poses(tW6, CH_FRONTS), note="Converter dolly under trailer 2, two layers."))
    parts.append(Part("t2_gear", W6, unary_union([hanger(956, 1109, T2_AX[2:], extra=R(1093, FLOOR_ROW, 1109, 346)),
                                                  tab(1019.0)]),
                      poses=layer_poses(tW6, CH_FRONTS), note="Trailer 2 rear tandem + underride bar, two layers."))
    xfl2 = U(T2_AX[3][0]) + 9.0
    parts.append(Part("t2_mudflap", BK, flap_shape(zfl - 0.2),
                      poses=[Pose((xfl2, 0.0, 0.0), YZ_BACK), Pose((xfl2 + tO, 0.0, 0.0), YZ_FRONT)],
                      note="Black mud flaps behind trailer 2's tandem, glued to the running-gear sides."))
    # coupler plates + kingpin (trailer 1)
    cp = box(U(FW_U) - 6.8, -8.8, U(FW_U) + 6.8, 8.8).difference(Point(U(FW_U), 0).buffer(PRESS / 2, 24))
    parts.append(Part("t1_coupler_plate", B3, cp, poses=[Pose((0, 0, zfl)), Pose((0, 0, zfl + tB3))],
                      note="Two birch plates under trailer 1's nose (6 mm laminated); the kingpin is pressed "
                           "through them."))
    comps.append(Component("t1_kingpin", "cyl", (3.175 / 2, PIN_SHORT), "brushed_alu",
                           [Pose((U(FW_U), 0.0, zfl + 2 * tB3 - PIN_SHORT))]))
    # reefer unit on trailer 1's nose: black body + mirror face with engraved grille
    xa1 = U(TRAILER1[0])
    rf = box(-12.0, Z(215), 12.0, Z(150)).buffer(-1.5).buffer(1.5)
    rf_face = rf.buffer(-1.0)
    rf_eng = unary_union([eline((-8.5, z), (8.5, z)) for z in
                          [Z(210) + 2.0 + k * 2.2 for k in range(6)]]).intersection(rf_face.buffer(-1.0))
    parts.append(Part("t1_reefer_body", BK, yz_shape(rf, False), poses=[Pose((xa1 - tO, 0.0, 0.0), YZ_BACK)],
                      note="Reefer unit body (black), glued on trailer 1's front plate."))
    parts.append(Part("t1_reefer_face", MR, yz_shape(rf_face), engrave=yz_shape(rf_eng),
                      poses=[Pose((xa1 - tO, 0.0, 0.0), YZ_FRONT)],
                      note="Mirror reefer face with an engraved condenser grille."))

    # ================= TRAILER 2 REAR: hinged doors (B12) + the letter
    xb2 = U(TRAILER2[1])
    z_leaf0, z_leaf1 = zfl + 2 * tB3 + tB3 + 0.3, zroof - tO - tW3 - 0.3
    door_info = []
    piv_travel = [0.0]
    for s, sn in [(-1, "n"), (1, "p")]:
        ax = (xb2 - 3.1, s * 10.5)
        y_lo, y_hi = sorted((s * 0.25, s * 13.6))
        ny_lo, ny_hi = sorted((s * 6.6, s * 13.6))
        leaf = box(y_lo, z_leaf0, y_hi, z_leaf1)
        notches = unary_union([box(ny_lo, z_leaf0 - 1, ny_hi, z_leaf0 + 6.4 + 0.01),
                               box(ny_lo, z_leaf1 - 6.4 - 0.01, ny_hi, z_leaf1 + 1)])
        leaf = leaf.difference(notches)
        pre = f"t2_door_{sn}_"
        parts.append(Part(pre + "leaf", ORS, yz_shape(leaf, False), poses=[Pose((xb2 - tO, 0.0, 0.0), YZ_BACK)],
                          note="Orange rear door leaf (notched at its hinge corners for the knuckles)."))
        parts.append(Part(pre + "liner", W3, yz_shape(leaf, False), poses=[Pose((xb2 - 2 * tO - 0.2, 0.0, 0.0),
                                                                                 YZ_BACK)],
                          note="Walnut inner skin of the door (6.2 mm door; the inside shows walnut when open)."))
        kn = unary_union([Point(ax).buffer(3.9, 40),
                          box(xb2 - 6.2, ny_lo, xb2, ny_hi)]).difference(Point(ax).buffer(AXLE_FREE / 2, 24))
        parts.append(Part(pre + "knuckle", W3, kn,
                          poses=[Pose((0, 0, z_leaf0)), Pose((0, 0, z_leaf0 + tW3)),
                                 Pose((0, 0, z_leaf1 - 2 * tW3)), Pose((0, 0, z_leaf1 - tW3))],
                          note="Door knuckle blocks, 2 x walnut 3.2 = 6.4 mm laminated, top and bottom of the door, "
                               "filling the leaf's corner notches: the door's two bearings (free fit 3.48 mm)."))
        bars = [box(s * yb - 1.25, z_leaf0 + 7.4, s * yb + 1.25, z_leaf1 - 7.4) for yb in (3.4, 8.6)]
        parts.append(Part(pre + "lockbar", MR, yz_shape(bars[0], False),
                          poses=[Pose((xb2, 0.0, 0.0), YZ_BACK)],
                          note="Mirror lock bar on the door face."))
        parts.append(Part(pre + "lockbar2", MR, yz_shape(bars[1], False),
                          poses=[Pose((xb2, 0.0, 0.0), YZ_BACK)],
                          note="Second mirror lock bar on the door face."))
        ly = sorted((s * 1.4, s * 6.2))
        parts.append(Part(pre + "taillight", RD, box(ly[0], z_leaf0 + 1.4, ly[1], z_leaf0 + 4.6).buffer(-0.5).buffer(0.5),
                          poses=[Pose((xb2, 0.0, 0.0), YZ_BACK)], note="Red tail light on the door foot."))
        door_info.append((sn, ax, s))
    # channels and the letter card (slides out of the rear when the doors are open)
    xa2 = U(TRAILER2[0])
    x_in0 = xa2 + tO
    stop = box(xb2 - 10.4, zfl + 3 * tB3, xb2 - 6.2, zfl + 3 * tB3 + 4.0)
    parts.append(Part("t2_stop_block", W3, stop, poses=layer_poses(tW3, [-5.3, 2.1]),
                      note="Two walnut stop blocks on the floor either side of the letter slot: the doors close "
                           "against their rear ends; the letter's stop block hits their front ends."))
    card_front, card_rear = x_in0 + 0.3, xb2 - 6.5
    CL = card_rear - card_front
    z_c0 = zfl + 3 * tB3 - 2.0                      # bottom edge runs 2 mm down in the floor slot
    CH = zroof - tO - tW3 + 2.0 - z_c0              # top edge runs 2 mm up in the liner slot
    card = box(0, 0, CL, CH).difference(box(-1, -1, 6.3, 2.0)).difference(box(-1, CH - 2.0, 6.3, CH + 1))
    card = card.buffer(-0.6).buffer(0.6)
    travel = (xb2 - 10.4) - (card_front + 4.5) - 0.3
    piv_travel[0] = travel
    parts.append(Part("t2_card_stop", W3, box(0, 2.0, 4.0, 6.0),
                      poses=[Pose((card_front + 4.5, tB3 / 2, z_c0), (90, 0, 180))],
                      note="Walnut stop block glued on the letter's front foot (+Y face): it rides above the floor "
                           "and stops the letter on the floor stop block after %.0f mm of travel." % travel))
    msg = []
    x_mid = CL - (travel - 6.5) / 2              # centred on the part that clears the doorway when pulled out
    # both lines share one cap: 9.5 mm, shrunk so the wider line fits LETTER_W (up to ~14 characters -> ~7.5 mm)
    cap0 = min(c for _, c in LETTER)
    ks = [(LETTER_W - TRACK * max(len(t) - 1, 0)) / G.text_width(t, FONT, cap0) for t, _ in LETTER if t.strip()]
    lcap = cap0 * max(0.1, min([1.0] + ks))      # tracking stays 0.6 mm, only the letters shrink
    LETTER_CAP[0] = lcap
    gap = 3.4 * lcap / 9.5
    y = (CH + 2 * lcap + gap) / 2 + 0.2           # block centred on the card (at 9.5 mm: as before)
    for txt, _ in LETTER:
        y -= lcap
        if txt:
            msg.append(G.text(txt, FONT, lcap, x_mid, y, "center", TRACK))
        y -= gap
    msg = unary_union(msg)
    if not msg.is_empty:                          # centre the engraved block (descenders included) on the card
        _, my0, _, my1 = msg.bounds
        msg = affinity.translate(msg, 0, CH / 2 - (my0 + my1) / 2)
    text_geoms["t2_card"] = msg
    parts.append(Part("t2_card", B3, card, engrave=msg,
                      poses=[Pose((card_front, tB3 / 2, z_c0), (90, 0, 0))],
                      note="The letter: a birch card standing on edge in trailer 2, its bottom edge runs in a slot "
                           "in the floor and its top edge in a slot in the roof liner (0.3 mm each side; both slots "
                           "open at the rear). Open the doors and pull: it slides out until its stop block meets "
                           "the floor stop blocks. The buyer's message is engraved on it."))

    # ================= WHEELS (per unit): mirror rim | black tyre(s) | hidden walnut press core
    groups = [("tr_steer", [STEER], False), ("tr_drive", DRIVE, True), ("t1_whl", T1_AX, True),
              ("t2_whl", T2_AX, True)]
    for g, axles, dual in groups:
        rad = axles[0][2] * S
        rim_r = 0.58 * rad
        tyre = Point(0, 0).buffer(rad, 72).difference(Point(0, 0).buffer(SLIP / 2, 24))
        rim = Point(0, 0).buffer(rim_r, 64).difference(Point(0, 0).buffer(SLIP / 2, 24))
        lr = (SLIP / 2 + rim_r) / 2
        lugs = unary_union([Point(lr * math.cos(k * math.pi / 4), lr * math.sin(k * math.pi / 4)).buffer(0.5, 12)
                            for k in range(8)])
        core_r = 0.72 * rad if dual else rad - 1.2
        core = Point(0, 0).buffer(core_r, 64).difference(Point(0, 0).buffer(PRESS / 2, 24))
        stack = ([("tyre_in", BK, tO)] if dual else []) + [("core", W3, tW3), ("tyre", BK, tO), ("rim", MR, tO)]
        if not dual:
            stack = [("core", W3, tW3), ("tyre", BK, tO), ("rim", MR, tO)]
        y = Y_WIN
        for nm, mat, t in stack:
            poses = []
            for u, r, _ in axles:
                for s in (-1, 1):
                    q = side_pose(s, y)
                    poses.append(Pose((U(u), q.loc[1], Z(r)), q.rot))
            shape = {"tyre_in": tyre, "tyre": tyre, "rim": rim, "core": core}[nm]
            eng = {"tyre_in": None, "tyre": None, "rim": lugs, "core": None}[nm]   # touch-up: no tread rings
            note = {"tyre_in": "Inner black tyre of the dual pair (slip bore, glued to the core).",
                    "tyre": "Black tyre (slip bore), plain black face (no engraved rings: they read as whitewalls).",
                    "rim": "Mirror-acrylic rim with eight engraved lug nuts (slip bore, glued to the tyre).",
                    "core": "Hidden walnut core disc: the only part pressed on the axle (3.05 mm); tyres and rim "
                            "glue to it." + (" Its smaller diameter is the gap between the duals." if dual else "")}[nm]
            parts.append(Part(f"{g}_{nm}", mat, shape, engrave=eng,
                              poses=poses, note=note))
            y += t
        L_pin = PIN_DUAL if dual else PIN_STEER
        comps.append(Component(f"{g}_axle", "cyl", (3.175 / 2, L_pin), "brushed_alu",
                               [Pose((U(u), L_pin / 2, Z(r)), (90, 0, 0)) for u, r, _ in axles]))
        comps.append(Component(f"{g}_washer", "cyl", (3.2, WASH), "cream",
                               [Pose((U(u), s * (Y_CH + (WASH if s > 0 else 0)), Z(r)), (90, 0, 0))
                                for u, r, _ in axles for s in (-1, 1)]))

    # door hinge pins (unit 2): top pressed down through roof + liner, bottom pressed up through sill + floor
    hp = []
    for sn, ax, s in door_info:
        hp.append(Pose((ax[0], ax[1], zroof - PIN_SHORT - 0.2)))
        hp.append(Pose((ax[0], ax[1], zfl + 2 * tB3 - tW3 + 0.2)))
    comps.append(Component("t2_hinge_pin", "cyl", (3.175 / 2, PIN_SHORT), "brushed_alu", hp))

    # ================= articulate
    place_rig(parts, comps)

    # pivots for the rear (open) render state
    f2, a2 = unit_map("2")
    piv = dict(doors={sn: dict(axis=list(f2(*ax)), sign=s) for sn, ax, s in door_info},
               card_dir=[math.cos(math.radians(a2)), math.sin(math.radians(a2))], card_travel=piv_travel[0],
               lift=0.0)

    # ================= base, road, scenery (world)
    rig_tabs = []
    for unit, u in TABS:
        t = box(U(u) - 4.0 - SC / 2, -Y_CH - SC / 2, U(u) + 4.0 + SC / 2, Y_CH + SC / 2)
        rig_tabs.append(to_world(t, unit))
    # ridges (iter9): full-length tinted far ridge, silhouette only (no engraving on tinted acrylic); the walnut
    # near ridge is cut back to the cab end, where the camera sees its pines. No sun.
    rb, rm = ridge_poly(RIDGE_BACK), ridge_poly(RIDGE_MID)
    tabs_of = lambda xs: unary_union([box(x - 5.0, Z_B1, x + 5.0, Z_R1 + 0.5) for x in xs])
    tab_b, tab_m = [-110.0, -10.0, 100.0], [-122.0, -96.0]
    pine_xs = [(-138 + k * 11.0, 9 + (k * 7) % 5) for k in range(6)]
    rm_eng = pines(pine_xs, Z_R1 + 6.0).intersection(rm.buffer(-0.9))
    rb = unary_union([rb, tabs_of(tab_b)])
    rm = unary_union([rm, tabs_of(tab_m)])
    ridge_feet = [box(x - 5.0 - SC / 2, Y_BACKR - SC / 2, x + 5.0 + SC / 2, Y_BACKR + tO + SC / 2) for x in tab_b]
    ridge_feet += [box(x - 5.0 - SC / 2, Y_MID - SC / 2, x + 5.0 + SC / 2, Y_MID + tW3 + SC / 2) for x in tab_m]
    parts.append(Part("ridge_back", SM, rb, poses=layer_poses(tO, [Y_BACKR]),
                      note="Far ridge, grey tinted acrylic, the full length of the back edge: three soft peaks "
                           "(highest behind the cab), silhouette only, no engraving."))
    parts.append(Part("ridge_mid", W3, rm, engrave=rm_eng, poses=layer_poses(tW3, [Y_MID]),
                      note="Near ridge in walnut at the cab end only (about 70 mm), with engraved pines."))
    # event lines engraved dark into the walnut ground, front-left inside the road's curve
    gl = []
    yb = 0.0
    for k, (txt, cap) in enumerate(GROUND_LINES):
        gl.append(G.text(txt, FONT, cap, 0.0, yb, "center", TRACK))
        yb -= cap + 5.0
    ground_txt = unary_union(gl)
    gb = ground_txt.bounds
    ground_txt = affinity.translate(ground_txt, GROUND_AT[0] - (gb[0] + gb[2]) / 2, GROUND_AT[1] - gb[1])
    text_geoms["base_plinth"] = ground_txt

    feet = unary_union(ridge_feet)
    rfeet = unary_union(rig_tabs)
    plinth = plinth_outline(0.0, 9.0).difference(feet)
    inner = plinth_outline(1.5, 8.0)
    road = largest(asphalt_shape().intersection(inner.buffer(-0.01)).difference(rfeet).difference(feet))
    GROUND_CHECK.update(text=ground_txt, road=road, plinth=plinth)
    parts += [
        Part("base_plinth", W6, plinth, engrave=ground_txt, poses=[Pose((0, 0, Z_B1))],
             note=f"Walnut plinth: the dark ground. '{CLASS}' / '{EVENT}' (9.5 mm caps) are engraved dark into it "
                  "inside the road's curve. The ridge tabs pass through it (flush underneath, felt pads lift it)."),
        Part("road", B3, road, poses=[Pose((0, 0, Z_R1))],
             note="Birch road cut as an S-curve band with the centre dashes cut out (the walnut shows through); "
                  "it runs off the base's left edge with the truck's nose. The rig's five tabs drop through it "
                  "onto the plinth."),
    ]
    return parts, comps, dict(text=text_geoms, pivots=piv)




def euler_from_axes(ex, ey, ez):
    M = [[ex[0], ey[0], ez[0]], [ex[1], ey[1], ez[1]], [ex[2], ey[2], ez[2]]]
    ry = -math.asin(max(-1.0, min(1.0, M[2][0])))
    rx = math.atan2(M[2][1], M[2][2])
    rz = math.atan2(M[1][0], M[0][0])
    return tuple(math.degrees(a) for a in (rx, ry, rz))


# ------------------------------------------------------------------ costing (packet method)
EXTRAS_COST = 18.0
EXTRAS = (EXTRAS_COST, "1 stainless 1/8 x 1-3/8 in pin (steer axle), 8 stainless 1/8 x 1-5/8 in pins (dual axles), "
          "5 stainless 1/8 x 1/2 in pins (kingpin + 4 door hinge pins), 18 nylon washers 1/8 in x 1.6 mm, 2 aluminium "
          "1/2 in bar 28 mm (tanks), 2 aluminium 1/4 in tube 70 mm (stacks), CA + wood glue, 4 felt pads, "
          "340 x 190 x 170 box + foam, card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def naive_text_sqin():
    lines = GROUND_LINES + LETTER
    return sum(len(s) * 0.62 * c * 1.35 * c for s, c in lines) / 645.16


def cost_sheet(parts, price=PRICE, batch=10, text_geoms=None):
    """Ponoko-only, batch of 10, costing.py rates. Cut = outline (incl. holes) + open cuts. Text billed as the
    naive box at 2.5x and at 3x; other engraving at measured area x1; +$15 per added material per order."""
    text_geoms = text_geoms or {}
    rows = []
    for p in parts:
        mn, mny, mx, mxy = p.shape.bounds
        w_in, h_in = (mx - mn) / 25.4, (mxy - mny) / 25.4
        cut_in = (p.shape.boundary.length + sum(l.length for l in p.open_cuts)) / 25.4
        _, sqft, cut_rate, *_ = costing.RATES[p.material]
        mat = w_in * h_in / 144 * costing.WASTE * sqft
        eng = costing.engrave_sqin(p.engrave) if p.engrave is not None else 0.0
        teng = costing.engrave_sqin(text_geoms[p.name]) if p.name in text_geoms else 0.0
        rows.append(dict(part=p.name, material=p.material, qty=p.qty, mat=mat * p.qty, cut_in=cut_in * p.qty,
                         cut=cut_in * cut_rate * p.qty, eng_sqin=max(0.0, eng - teng) * p.qty, text_sqin=teng * p.qty))
    mats = sorted({r["material"] for r in rows})
    fab_no_text = sum(r["mat"] + r["cut"] + r["eng_sqin"] * costing.ENGRAVE_PER_SQIN for r in rows)
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    addmat = 15.0 * (len(mats) - 1) / batch
    out = dict(rows=rows, materials=mats, fab_no_text=fab_no_text, naive_text_sqin=naive_text_sqin(),
               measured_text_sqin=sum(r["text_sqin"] for r in rows), fee=fee, addmat=addmat, extras=EXTRAS_COST,
               cut_in=sum(r["cut_in"] for r in rows))
    for k in (2.5, 3.0):
        fab = fab_no_text + naive_text_sqin() * k * costing.ENGRAVE_PER_SQIN
        unit = max(fab * batch, 50.0) / batch + addmat + EXTRAS_COST + fee
        out[f"unit_{k}"] = unit
        out[f"margin_{k}"] = (price - unit) / price * 100
    unit_m = fab_no_text + out["measured_text_sqin"] + EXTRAS_COST + fee
    out["unit_costing_py"] = unit_m
    out["margin_costing_py"] = (price - unit_m) / price * 100
    by_mat = {}
    for r in rows:
        d = by_mat.setdefault(r["material"], dict(pieces=0, mat=0.0, cut=0.0, cut_in=0.0, eng=0.0))
        d["pieces"] += r["qty"]
        d["mat"] += r["mat"]
        d["cut"] += r["cut"]
        d["cut_in"] += r["cut_in"]
        d["eng"] += r["eng_sqin"]
    out["by_mat"] = by_mat
    return out


def _write_pivots(piv):
    try:
        os.makedirs(MODEL_DIR, exist_ok=True)
        with open(os.path.join(MODEL_DIR, f"{SLUG}.pivots.json"), "w", encoding="utf-8") as f:
            json.dump(piv, f, indent=1)
    except OSError:
        pass


def personalize(fields, outdir=None):
    """personalize.py hook (PERSONALIZATION.md): the hidden letter card. Runs build() with the order's two letter
    lines in place of LETTER (both lines share one cap, shrunk to fit the card) and puts the module default back,
    so run_kits output is unchanged. Returns only the birch letter card; writes no files itself."""
    global LETTER
    keep = LETTER
    l1 = (fields.get("letter_line1") or "").strip()
    l2 = (fields.get("letter_line2") or "").strip()
    if not (l1 or l2):
        l1, l2 = keep[0][0], keep[1][0]
    LETTER = [(l1, 9.5), (l2, 9.5)]
    try:
        parts, _, info = build()
        cap = LETTER_CAP[0]
    finally:
        LETTER = keep
    card = [p for p in parts if p.name == "t2_card"]
    if len(card) != 1:
        raise ValueError("letter card not built")
    ok = card[0].engrave is not None and card[0].engrave.within(card[0].shape.buffer(-1.0))
    return dict(parts=card, caps={"letter_line1": cap, "letter_line2": cap}, checks={"layout": bool(ok)},
                info=dict(letter_cap_mm=round(cap, 2)))


@product
def truck_championship_sculpture():
    parts, comps, info = build()
    _write_pivots(info["pivots"])
    cs = cost_sheet(parts, text_geoms=info["text"])
    n_pieces = sum(p.qty for p in parts)
    summary = (f"Truck-driving championship desk sculpture, about 300 x 132 mm base and 90 mm tall. A twin-trailer "
               f"orange semi built as a layered 3D rig snakes through an S-curve on a walnut road: glossy orange cab "
               f"with mirror grille, bumper, rims, straps and lock bars and his number {TRUCK_NO} inlaid in walnut on the far door; "
               f"satin orange trailers with inlaid walnut lettering ('{NAME}' on the first, '{HEADER}' on the "
               f"second); red DOT tape and lights; 34 tyres on 9 "
               f"axles that really turn; a working fifth wheel; and rear doors that swing open on pins so a hidden "
               f"engraved letter slides out. '{CLASS}' / '{EVENT}' are engraved into the walnut ground; behind the "
               f"rig a tinted mountain ridge runs the length of the base.")
    return Product(
        SLUG, "Truck Championship Sculpture", PRICE, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=[
            "1 x stainless dowel pin 1/8 x 1-3/8 in (steer axle)",
            "8 x stainless dowel pin 1/8 x 1-5/8 in (dual axles)",
            "5 x stainless dowel pin 1/8 x 1/2 in (kingpin, 4 door hinge pins)",
            "18 x nylon washer, 1/8 in ID x 1.6 mm",
            "2 x aluminium round bar 1/2 in, 28 mm (fuel tanks), 2 x aluminium tube 1/4 in, 70 mm (stacks)",
            "Wood glue 10 ml + acrylic-safe CA glue 3 g; 4 felt pads",
        ],
        assembly=[
            "Peel all masking. Sort by unit: tractor, trailer 1, trailer 2, wheels, base and scenery.",
            "Base: glue the birch road on the walnut plinth, slots lined up. Push in the ridge tabs (far tinted "
            "ridge, then the short walnut ridge at the cab end).",
            "Tractor: stack the cores, under-skins and skins (dry pins as alignment), add windows, mirror arms and "
            "heads, grab handles, the grille, backer, headlights, bumper and bumper face, the windshield. Glue the "
            "two frame layers, set the cab on them, the fifth wheel (two birch plates, the mirror ring round the top one, throat to the rear), "
            "the tank straps with the tanks, the stacks and the mud flaps.",
            "Trailers: walls, ends, floor, roof, rails, tape pieces in the rail notches and lights; glue the walnut "
            "backers inside the camera-side walls and set the orange counters back in the letters on their engraved outlines; running gear under the floors; coupler "
            "plates and kingpin under trailer 1, the reefer on its nose. Trailer 2: glue the floor channel strips, "
            "stand the letter in them (tab in the floor slot), glue the roof liner and roof channel strips under "
            "the roof, then the roof.",
            "Doors: glue each leaf to its walnut inner skin and its two knuckle pairs. Hold the door in its opening, "
            "press a hinge pin down through the roof and liner into the top knuckle and one up through the sill "
            "and floor into the bottom knuckle. Check: each door swings freely from closed (on the channel ends) "
            "to about 113 deg (on the wall end).",
            "Wheels: glue tyre(s) and rim to each walnut core. Push an axle through each bearing with a washer each "
            "side, press a wheel on each end (0.26 mm end play). Spin every wheel.",
            "Set the tractor's tabs in its slots, lower trailer 1 so the kingpin drops through the fifth-wheel "
            "throat and its tab finds its slot, then set trailer 2.",
        ],
        sample_text=f"{NAME} (trailer 1) / {HEADER} (trailer 2) / {CLASS} / {EVENT} (ground); letter: "
                    f"{LETTER[0][0]} {LETTER[1][0]}",
        personalization="Trailer 1 livery: driver name, up to ~9 characters at 13.5 mm caps (inlaid walnut). Trailer "
                        "2 livery: header (FIRST PLACE, CHAMPION...), up to ~11 characters at 9.5 mm. Ground: two "
                        "event lines up to ~24 characters at 9.5 mm. Hidden letter: two lines (letter_line1 / letter_line2) of up to ~14 characters, fitted to the card; "
                        "defaults 'Home safe,' / 'every mile.'. Truck number: up to 3 digits, inlaid on the far-side "
                        "cab door. See personalization.json.",
        process_notes=(f"Truck pilot iter9 (21 Dec 2026). {len(parts)} distinct laser parts, {n_pieces} pieces, "
                       f"{len(cs['materials'])} materials, one Ponoko order. Cost (batch 10, costing.py rates; text "
                       f"at the naive box): unit ${cs['unit_2.5']:.2f} at 2.5x ({cs['margin_2.5']:.1f}%), "
                       f"${cs['unit_3.0']:.2f} at 3x ({cs['margin_3.0']:.1f}%) at ${PRICE}. See BUILD_NOTES.md."),
    )


if __name__ == "__main__":
    parts, comps, info = build()
    cs = cost_sheet(parts, text_geoms=info["text"])
    print(f"parts {len(parts)}  pieces {sum(p.qty for p in parts)}  materials {cs['materials']}  "
          f"cut {cs['cut_in']:.0f} in")
    for m, d in sorted(cs["by_mat"].items()):
        print(f"  {m:18} pcs {d['pieces']:3}  mat ${d['mat']:6.2f}  cut {d['cut_in']:7.1f} in ${d['cut']:6.2f}  "
              f"eng {d['eng']:.2f} sqin")
    print(f"fab (no text) ${cs['fab_no_text']:.2f}; text naive {cs['naive_text_sqin']:.2f} sq in, measured "
          f"{cs['measured_text_sqin']:.2f}; addmat ${cs['addmat']:.2f}; extras ${cs['extras']:.2f}; fee ${cs['fee']:.2f}")
    for pr in (449, 479, 499):
        c2 = cost_sheet(parts, price=pr, text_geoms=info["text"])
        print(f"  ${pr}: 2.5x unit ${c2['unit_2.5']:.2f} {c2['margin_2.5']:.1f}% | 3x unit ${c2['unit_3.0']:.2f} "
              f"{c2['margin_3.0']:.1f}%")
    top = sorted(cs["rows"], key=lambda r: -(r["mat"] + r["cut"]))[:14]
    for r in top:
        print(f"    {r['part']:24} {r['material']:16} x{r['qty']:2}  ${r['mat'] + r['cut']:6.2f}  {r['cut_in']:6.1f} in")
