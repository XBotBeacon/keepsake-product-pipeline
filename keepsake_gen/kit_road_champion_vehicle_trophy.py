"""road-champion-vehicle-trophy "Road Champion" (family 9, REBUILD_PLAN.md), 24 Dec 2026.

A NEW kit built on the truck anchor's system (kit_truck_championship_sculpture.py; code copied, that file is
untouched): a walnut base stepped over a birch keyline, a birch road ribbon in an S-curve, a tinted far ridge and a
short walnut near ridge with pines, chrome-look mirror acrylic, and wheels that turn on stainless axles.

ONE swappable vehicle body drops onto the road through two locating tabs (the BODY INTERFACE below). This pass
builds the hero body: a generic conventional SCHOOL BUS (no maker logos, names or badges), school-bus yellow from
Ponoko stock yellow acrylic, with a WORKING STOP ARM: a red octagon on a mirror backer that swings out 90 deg on a
vertical stainless pin (two laminated black-acrylic knuckles running between two laminated black-acrylic brackets)
and folds flat against the black rub rails.

Round 4 (25 Dec, finish): STOP re-lettered on a 34 mm octagon (10 mm caps, 2.2 mm strokes, 1.6 mm apart); cones
strung out along the road ahead of the bus; BUILDABILITY GATE: solid walnut (edges match faces), every web >= 2 mm
(grille, louvres, i-dots, digits, knuckle bosses, ridge tips, road tips, ridge slots re-cut).

Personalisation: the driver's name INLAID through the camera-side yellow skin (the walnut under-skin shows through,
dark and recessed 3 mm); the bus number inlaid through the rear wall (black backer shows: a black number on yellow,
as on a real bus); header, class and event engraved dark into the walnut plinth.

WORLD: X right, Y back (viewer at -Y), Z up, mm. Desk z = 0. The bus is built straight in a BUS FRAME (front bumper
face at x = 0, rear at +x, z measured from the road top, mirrored about y = 0) and then yawed about the interface
datum into the road.

BODY INTERFACE (every Road Champion body, now and later):
  * a chassis of one walnut 6.4 layer, y = -3.2..+3.2, carrying the axles (3 mm black spacer discs each side
    bring the wheel stacks out to |y| = 6.4);
  * two locating tabs, 8.0 mm long x 6.4 mm deep, centres TAB_PITCH = 80.0 mm apart on the body's centreline,
    dropping through the birch road (3 mm) to stand on the walnut plinth (tab foot = road underside);
  * the datum is the midpoint between the tab centres; it sits at world DATUM_W with the body heading at yaw A_BUS;
  * the tyres run 0.8 mm clear of the road (the tabs carry the body); body footprint inside 200 x 64 mm (bus frame)
    so it clears the ridges and the base edge.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "road-champion-vehicle-trophy"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
MODEL_DIR = os.path.join(ROOT, "05_3D_Models", SLUG)
_KROOT = os.path.normcase(os.path.abspath(ROOT))
assert os.path.normcase(os.path.abspath(MODEL_DIR)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {MODEL_DIR}"

# ------------------------------------------------------------------ materials (one Ponoko order)
_COL = ("Ponoko", 6.0, 0.15, "ESTIMATE (09_Ideabook/COSTING.md: coloured cast acrylic 3 mm, $6/sq ft, $0.15/in)",
        "ponoko")
for key, label, render in [
        ("acrylic_yellow_3", "Cast acrylic, opaque yellow 3 mm, through-coloured (vendor stock colour; the school-bus "
                             "yellow; rate ESTIMATE per COSTING.md coloured cast acrylic)", "yellow_photo"),
        ("acrylic_black_3", "Cast acrylic, black 3 mm", "black_metal"),
        ("acrylic_smoke_3", "Cast acrylic, grey/smoke tinted transparent 3 mm (Ponoko stock colour)", "acrylic_clear"),
        ("acrylic_red_3", "Cast acrylic, red 3 mm (Ponoko stock colour)", "red_photo"),
        ("acrylic_orange_3", "Cast acrylic, orange 3 mm (Ponoko stock colour; traffic cones)", "orange_photo")]:
    MATERIALS.setdefault(key, dict(t=3.0, label=label, render=render, laser=True))
    costing.RATES.setdefault(key, _COL)
MATERIALS.setdefault("mirror_silver_3", dict(t=3.0, label="Mirror acrylic, silver 3 mm (grey-glass cut edges)",
                                             render="brushed_alu", laser=True))
# Buildability gate (12-25): walnut ply shows a pale core on its cut edges, so every walnut part here is SOLID walnut
# (through-coloured; edges match faces). Same costing.py walnut hardwood rates (ESTIMATE), set at runtime.
for key, src, t, label in [("walnut_solid_3", "walnut_3", 3.2, 'Solid black walnut 1/8" (3.2 mm), planed hardwood'),
                           ("walnut_solid_6", "walnut_6", 6.4, 'Solid black walnut 1/4" (6.4 mm), planed hardwood')]:
    MATERIALS.setdefault(key, dict(t=t, label=label, render="walnut", laser=True))
    _r = costing.RATES[src]
    costing.RATES.setdefault(key, (_r[0], _r[1], _r[2], f"ESTIMATE (costing.py {src} hardwood rate, solid stock)",
                                   _r[4]))
costing.RATES.setdefault("mirror_silver_3", ("Ponoko", 9.0, 0.15, "ESTIMATE (mirror acrylic, as acrylic_gold_3)",
                                             "ponoko"))

YL, BK, SM, RD, MR = "acrylic_yellow_3", "acrylic_black_3", "acrylic_smoke_3", "acrylic_red_3", "mirror_silver_3"
W3, W6, B3 = "walnut_solid_3", "walnut_solid_6", "birch_3"
tA, tW3, tW6, tB3 = 3.0, 3.2, 6.4, 3.0
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ text
NAME = "Linda Ortiz"                 # inlaid on the camera-side skin (walnut shows through)
NAME_CAP = 9.5
BUS_NO = "14"                        # inlaid on the rear wall (black backer shows through)
NO_CAP = 9.5
NO_TRACK = 2.4                      # >= 2 mm of yellow between the cut-through digits
GROUND_LINES = [("GRAND CHAMPION", 9.2), ("Conventional Bus", 9.2), ("State Bus Roadeo 2027", 9.2)]   # 9.2 mm caps = 2.0 mm stems
G.FONTS.setdefault("clean_heavy", os.path.join(G.LOCAL_FONT_DIR, "Outfit-Bold.ttf"))
FONT = "clean_heavy"
TRACK = 0.6
NAME_TRACK = 1.1                    # skin strips between inlaid letters stay >= 2 mm
PRICE = 404   # lowest whole dollar at >=52% batch 10, text at 3x (round 4 finish: $357 -> $425 -> $402 -> $404)

# ------------------------------------------------------------------ base stack (z, mm)
Z_FOOT, Z_KEY, Z_PL, Z_RD = 0.0, 6.4, 9.4, 15.8    # walnut foot | birch keyline | walnut plinth | birch road
ZROAD = Z_RD + tB3                                # 18.8
CLEAR = 0.8

# ------------------------------------------------------------------ bus frame (x from the bumper face, z above road)
# round 2 (midcheck review): R 10.5 wheels, a 221 mm bus, 42 mm wide, stepped roof, chrome trim
WHEEL_R = 10.5
ZC = WHEEL_R + CLEAR                 # axle height above the road
X_STEER, X_REAR = 23.0, 150.0
TAB_X = (55.0, 135.0)
TAB_PITCH = TAB_X[1] - TAB_X[0]
X_DATUM = (TAB_X[0] + TAB_X[1]) / 2
ARCH_SKIN, ARCH_CORE = WHEEL_R + 1.8, WHEEL_R + 1.4

X_BF, X_BR = 40.0, 212.0             # body front face, body rear face
Z_SKIRT, Z_FLOOR, Z_WALLTOP = 8.5, 23.5, 56.8
Z_ROOF1, Z_ROOF2 = Z_WALLTOP + tA, Z_WALLTOP + 2 * tA
# side stack (|y|): skin 18-21 | walnut under-skin 14.8-18 | hollow | chassis 0-6.4
Y_OUT, Y_SKIN_IN, Y_US_IN = 21.0, 18.0, 14.8
Y_CH = 6.4                           # wheel-stack datum (washer face); the chassis itself is +-Y_CHB
Y_CHB = 3.2                          # round 3: one walnut 6.4 chassis layer (6.4 mm bearing), spacers out to Y_CH
WASH = 1.6
Y_WIN = Y_CH + WASH + 0.26
AXLE_FREE, PRESS, SLIP = 3.48, 3.05, 3.2
PIN_STEER = 34.925                   # 1/8 x 1-3/8 in: single steer wheels
PIN_DUAL = 41.275                    # 1/8 x 1-5/8 in: rear duals, and the stop-arm hinge
PIN_ARM = 41.275
PIN_SHORT = 12.7                     # 1/8 x 1/2 in: stop-arm open stop

# hood (laminated: 6 yellow cores, walnut under-skin, yellow skin each side), |y| <= 15.2
X_HOOD0 = 8.0
HOOD_CORE_FRONTS = [-9.0, -6.0, -3.0, 0.0, 3.0, 6.0]
Y_HUS, Y_HSK = 9.0, 12.2
Y_FEND = 15.2                        # fender inner face (2 black layers: 15.2-18.2, 18.2-21.2)

# windows, rails and bands (bus frame z above the road)
Z_LOWRAIL = (13.2, 15.7)
Z_WINRAIL = (37.6, 39.8)
Z_WIN = (40.8, 49.8)
Z_BAND = (50.6, 54.2)                # black lettering band (blank, generic)
Z_TRIM = (54.5, 56.8)                # mirror roof-line trim (the chrome line)
X_DRV = (45.5, 55.0)                 # driver window (camera side)
X_DOOR = (44.0, 56.0)                # entry door (far side)
PASS_X0, PASS_W, PASS_GAP, PASS_N = 66.5, 11.0, 2.4, 10
RAIL_X0 = 67.0                       # rails start behind the stop-arm hinge
NAME_X = (100.0, 190.0)              # name band (clear of the stowed stop arm, x <= 94)
EXIT_X, EXIT_Z = (194.0, 207.0), (16.6, 36.8)   # side emergency-door outline at the rear corner
MARK_LOW = [(100.0, "A"), (130.0, "A"), (175.0, "A"), (204.0, "R")]
MARK_WIN = [(100.0, "A"), (205.0, "R")]

# stop arm (camera side, y < 0): vertical hinge axis
XH, YH = 60.5, -(Y_OUT + tA + 0.3 + tA)
OCT_AF, OCT_U = 34.0, 23.5           # octagon across flats, its centre's distance from the axis (round 4: 27 -> 34)
OCT_ZC = 25.8
Z_ARM = (OCT_ZC - 13.8, OCT_ZC + 13.8)   # moving arm (black knuckles at both ends)
ARM_U0 = 4.2
KN_U = 8.0
ARM_DEPLOY = True

# ------------------------------------------------------------------ world placement of the body
A_BUS = 14.0                         # yaw (nose toward the viewer): back-right to front-left like the truck
DATUM_W = (-6.0, 10.0)


def ZB(z):
    return ZROAD + z


def _rot(v, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def bus_to_world(x, y):
    r = _rot((x - X_DATUM, y), A_BUS)
    return (DATUM_W[0] + r[0], DATUM_W[1] + r[1])


def to_world(g):
    from shapely.ops import transform
    return transform(lambda x, y, z=None: bus_to_world(x, y), g)


def place_body(objs):
    for obj in objs:
        new = []
        for q in obj.poses:
            x, y, z = q.loc
            X, Y = bus_to_world(x, y)
            rx, ry, rz = q.rot
            new.append(Pose((X, Y, z), (rx, ry, rz + A_BUS)))
        obj.poses = new


# ------------------------------------------------------------------ helpers (copied from the truck anchor's kit)
def eline(p0, p1, w=0.6):
    return LineString([p0, p1]).buffer(w / 2, quad_segs=4)


def smooth(g, r=0.8):
    return g.buffer(r, quad_segs=6).buffer(-2 * r, quad_segs=6).buffer(r, quad_segs=6)


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def mirror_x(g):
    return affinity.scale(g, -1, 1, origin=(0, 0))


def rbox(x0, z0, x1, z1, r):
    return box(x0, z0, x1, z1).buffer(-r).buffer(r)


def sever_islands(shp, radii=(0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.05), passes=2):
    """Truck kit's inlay helper: near-islands of skin joined by a neck under ~2 mm get one 0.15 mm kerf so they
    become clean islands glued back on the walnut like a closed counter."""
    from shapely.ops import nearest_points
    if passes > 1:
        shp = sever_islands(shp, radii, passes - 1)
    base = G.polys(shp)
    found = []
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


def cuttable_cut(holes, web=2.2):
    """Buildability: a cut-through text group leaves no skin web under 2 mm. Small dots (the i's tittle) sitting
    closer than `web` above a stem are lifted to `web`; then a 1 mm closing fills any acute crotch or sliver."""
    ps = G.polys(holes)
    out = []
    for q in ps:
        for o in ps:
            if o is q or o.area <= q.area:
                continue
            d = q.distance(o)
            if d < web and q.bounds[1] >= o.bounds[3] - 0.05:
                q = affinity.translate(q, 0, web - d + 0.05)
                break
        out.append(q)
    g = unary_union(out)
    return g.buffer(1.0, quad_segs=8).buffer(-1.0, quad_segs=8)


def opened(g, r=1.0):
    """Morphological opening: removes any tip or sliver of the part narrower than 2r."""
    return largest(g.buffer(-r, quad_segs=8).buffer(r, quad_segs=8))


def layer_poses(t, y_fronts):
    return [Pose((0.0, yf + t, 0.0), (90, 0, 0)) for yf in y_fronts]


def side_pose(s, y_in):
    """Upright X-Z part on side s, engraved ('top') face outward, occupying |y| in [y_in, y_in + t].
    s = -1 takes the bus-frame shape as is; s = +1 takes mirror_x(shape)."""
    if s < 0:
        return Pose((0.0, -y_in, 0.0), (90, 0, 0))
    return Pose((0.0, y_in, 0.0), (90, 0, 180))


def side_parts(name, mat, shp, y_in, note, sides=(-1, 1), shp_p=None):
    """One Part per side when the two sides differ, else one Part with two poses (mirror-symmetric shape)."""
    out = []
    if shp_p is None:
        # the same cut file serves both sides: the +Y copy is flipped over (top face out on both)
        poses = []
        for s in sides:
            if s < 0:
                poses.append(side_pose(-1, y_in))
            else:
                # flipped copy of the same cut file (bottom face out): front stays at -x
                poses.append(Pose((0.0, y_in + MATERIALS[mat]["t"], 0.0), (90, 0, 0)))
        out.append(Part(name, mat, shp, poses=poses, note=note))
    else:
        out.append(Part(name + "_n", mat, shp, poses=[side_pose(-1, y_in)], note=note + " (camera side)"))
        out.append(Part(name + "_p", mat, mirror_x(shp_p), poses=[side_pose(1, y_in)], note=note + " (far side)"))
    return out


YZ_FRONT = (90.0, 0.0, -90.0)   # local x -> world -y, local y -> z, thickness -> -x (top face toward -X)
YZ_BACK = (90.0, 0.0, 90.0)     # local x -> world y, local y -> z, thickness -> +x


def yz(g, facing_front=True):
    return mirror_x(g) if facing_front else g


def zb_shape(g):
    """bus-frame (x, z above road) -> part-local (x, absolute z)."""
    return affinity.translate(g, 0, ZROAD)


# ------------------------------------------------------------------ bus profiles (bus frame, z above road)
def hood_profile():
    pts = [(X_HOOD0, Z_FLOOR), (X_HOOD0, 34.5), (X_HOOD0 + 1.4, 36.6), (X_HOOD0 + 4.5, 37.4), (X_BF, 38.6),
           (X_BF, Z_FLOOR)]
    return smooth(Polygon(pts), 0.8)


def hood_vents():
    return unary_union([rbox(28.0, z, 37.0, z + 2.0, 0.8) for z in (25.7, 29.9, 34.1)])


def fender_profile():
    pts = [(3.2, 10.0), (3.2, 24.0), (5.5, 28.5), (10.0, 30.2), (33.0, 30.2), (37.5, 28.2), (X_BF, 24.0),
           (X_BF, 10.0)]
    g = smooth(Polygon(pts), 1.2)
    return largest(g.difference(Point(X_STEER, ZC).buffer(ARCH_SKIN, 64)))


def body_side_profile(inner=False):
    """Side wall outline: full length below the floor (x from X_BF), behind the front wall above it."""
    x_front_hi = X_BF + tA + (tA if inner else 0.0)
    x_end = X_BR - (2 * tA if inner else tA)
    g = unary_union([box(X_BF, Z_SKIRT, x_end, Z_FLOOR), box(x_front_hi, Z_FLOOR - 0.01, x_end, Z_WALLTOP)])
    g = smooth(g, 0.5)
    ar = ARCH_CORE if inner else ARCH_SKIN
    g = g.difference(Point(X_REAR, ZC).buffer(ar, 64))
    g = g.difference(Point(X_STEER, ZC).buffer(ar, 64))
    return largest(g)


def pass_windows():
    out = []
    for k in range(PASS_N):
        x0 = PASS_X0 + k * (PASS_W + PASS_GAP)
        out.append(rbox(x0, Z_WIN[0], x0 + PASS_W, Z_WIN[1], 1.0))
    return out


def drv_window():
    return rbox(X_DRV[0], Z_WIN[0], X_DRV[1], Z_WIN[1], 1.0)


def door_windows():
    x0, x1 = X_DOOR
    xm = (x0 + x1) / 2
    return [rbox(x0 + 0.8, 26.0, xm - 1.0, Z_WIN[1], 0.8), rbox(xm + 1.0, 26.0, x1 - 0.8, Z_WIN[1], 0.8)]


def name_text(name=None, cap=None):
    name = NAME if name is None else name
    cap = NAME_CAP if cap is None else cap
    x0, x1 = NAME_X
    w = x1 - x0
    k = min(1.0, (w - NAME_TRACK * max(len(name) - 1, 0)) / max(G.text_width(name, FONT, cap), 1e-6))
    cap = cap * k

    def mk(c, b):
        """the name at cap c on baseline b, its INK centred in the NAME_X band and no wider than it"""
        g = G.text(name, FONT, c, (x0 + x1) / 2, b, "center", NAME_TRACK)
        gb = g.bounds
        if gb[2] - gb[0] > w:
            return None
        return affinity.translate(g, (x0 + x1) / 2 - (gb[0] + gb[2]) / 2, 0)
    base = max((Z_LOWRAIL[1] + Z_WINRAIL[0] - cap) / 2, ZC + ARCH_SKIN + 2.2)
    t = mk(cap, base)
    while t is None:
        cap *= 0.98
        t = mk(cap, base)
    # descenders (g j p q y) over the rear wheel arch: raise the line (top kept 0.6 mm under the window rail) and,
    # if that is not enough, shrink the cap, until >= 2.2 mm of yellow skin is left above the arch
    arch = Point(X_REAR, ZC).buffer(ARCH_SKIN, 64)
    top_lim = Z_WINRAIL[0] - 0.6
    for _ in range(12):
        gap = t.distance(arch)
        if gap >= 2.15:
            break
        short = 2.2 - gap + 0.05
        if base + short + cap > top_lim:
            cap *= 0.96
        base = min(base + short, top_lim - cap)
        t = mk(cap, base)
    return t, cap


def stop_letters(cx, cz, cap=10.0, w=6.4, gap=1.6, s=2.2):
    """'STOP' as our own block letters (2.2 mm strokes, 1.6 mm letter spacing) for white-acrylic letters applied on
    the red octagon (round 4: 10 mm caps on a 34 mm octagon; was 9 mm caps 0.6 mm apart on 27 mm)."""
    def S(x):
        return unary_union([box(x, cap - s, x + w, cap), box(x, (cap - s) / 2, x + w, (cap + s) / 2), box(x, 0, x + w, s),
                            box(x, (cap - s) / 2, x + s, cap), box(x + w - s, 0, x + w, (cap + s) / 2)])

    def T(x):
        return unary_union([box(x, cap - s, x + w, cap), box(x + w / 2 - s / 2, 0, x + w / 2 + s / 2, cap)])

    def O(x):
        return box(x, 0, x + w, cap).difference(box(x + s, s, x + w - s, cap - s))

    def P(x):
        return unary_union([box(x, 0, x + s, cap),
                            box(x, (cap - s) / 2, x + w, cap).difference(box(x + s, (cap + s) / 2, x + w - s, cap - s))])
    W = 4 * w + 3 * gap
    x0 = -W / 2
    g = unary_union([f(x0 + k * (w + gap)) for k, f in enumerate((S, T, O, P))])
    g = unary_union([q.buffer(-0.35, join_style="round").buffer(0.35, join_style="round") for q in G.polys(g)])
    return affinity.translate(g, cx, cz - cap / 2)


ARM_INFO = {}


def stop_arm(parts, comps):
    """Camera side. Built deployed (pointing -Y in the bus frame); the studio script turns it +90 deg to stow it."""
    z0, z1 = ZB(Z_ARM[0]), ZB(Z_ARM[1])
    kn = 2 * tA
    c = (OCT_U, ZB(OCT_ZC))
    R = OCT_AF / 2 / math.cos(math.pi / 8)
    octa = Polygon([(c[0] + R * math.cos(math.pi / 8 + k * math.pi / 4), c[1] + R * math.sin(math.pi / 8 + k * math.pi / 4))
                    for k in range(8)])
    strip = box(ARM_U0, z0, OCT_U, z1)
    plate = unary_union([octa, strip])
    notches = unary_union([box(ARM_U0 - 1, z0 - 1, KN_U, z0 + kn), box(ARM_U0 - 1, z1 - kn, KN_U, z1 + 1)])
    plate_m = plate.difference(notches)
    red = largest(unary_union([octa.buffer(-1.2, join_style="mitre"),
                               box(ARM_U0, z0 + kn, OCT_U - 6, z1 - kn)]).intersection(plate_m))
    letters = stop_letters(c[0], c[1])
    assert letters.within(red.buffer(-0.4)), "STOP letters must sit inside the red face"

    def arm_pose(x_face):
        return Pose((x_face, YH, 0.0), YZ_FRONT)
    parts.append(Part("arm_sign", RD, red, poses=[arm_pose(XH)],
                      note="Stop arm: red octagon face (34 mm across flats on the backer), no engraving, glued on the "
                           "mirror backer."))
    parts.append(Part("arm_letters", "acrylic_white_3", letters, poses=[arm_pose(XH - tA)],
                      note="'STOP' in white acrylic, our own block letters (10 mm caps, 2.2 mm strokes, 1.6 mm apart), "
                           "four pieces glued on the red face (paper placement template in the box)."))
    parts.append(Part("arm_backer", MR, plate_m, poses=[arm_pose(XH + tA)],
                      note="Stop arm backer, mirror acrylic: the octagon 1.2 mm larger than the red (a silver border "
                           "ring) plus the hinge strip, notched top and bottom for the black knuckles."))
    # knuckles (moving) and brackets (fixed): black acrylic, 2 x 3 mm laminated (6 mm) at every bearing, trimmed
    BOSS = 4.0                           # 4 mm boss: >= 2.2 mm of acrylic round the 3.48 / 3.05 mm pin holes
    kn_shape = unary_union([Point(0, 0).buffer(BOSS, 48), box(0, -3.0, KN_U, 3.0)]).difference(
        Point(0, 0).buffer(AXLE_FREE / 2, 24))
    kz = [z0, z0 + tA, z1 - kn, z1 - kn + tA]
    parts.append(Part("arm_knuckle", BK, kn_shape, poses=[Pose((XH, YH, z), (0.0, 0.0, -90.0)) for z in kz],
                      note="Stop-arm knuckles, black acrylic 2 x 3 mm laminated (6 mm) at the top and bottom of the "
                           "arm's hinge end, filling the plate's notches: the arm's two bearings (free fit 3.48 mm)."))
    yo = -Y_OUT
    boss = Point(XH, YH).buffer(BOSS, 48)
    br = unary_union([boss, box(XH - 3.0, YH, XH + 3.0, yo)])
    stop_c = (XH - 4.6, YH - 6.2)
    lug = unary_union([Point(stop_c).buffer(BOSS, 48), boss]).convex_hull
    br_top = unary_union([br, lug]).difference(Point(XH, YH).buffer(PRESS / 2, 24)).difference(
        Point(stop_c).buffer(PRESS / 2, 24))
    br_bot = br.difference(Point(XH, YH).buffer(PRESS / 2, 24))
    gap = 0.3
    zb0 = z0 - gap - kn
    zt0 = z1 + gap
    parts.append(Part("arm_bracket_bot", BK, br_bot, poses=[Pose((0, 0, zb0)), Pose((0, 0, zb0 + tA))],
                      note="Lower hinge bracket, black acrylic 2 x 3 mm laminated (6 mm), trimmed to the pin boss, "
                           "glued to the skin below the arm; the hinge pin is pressed into it."))
    parts.append(Part("arm_bracket_top", BK, br_top, poses=[Pose((0, 0, zt0)), Pose((0, 0, zt0 + tA))],
                      note="Upper hinge bracket, black acrylic 2 x 3 mm laminated (6 mm), glued to the skin above the "
                           "arm; the hinge pin is pressed into it and its forward lug carries the open-stop pin."))
    comps.append(Component("arm_hinge_pin", "cyl", (3.175 / 2, PIN_ARM), "brushed_alu", [Pose((XH, YH, zb0))]))
    comps.append(Component("arm_stop_pin", "cyl", (3.175 / 2, PIN_SHORT), "brushed_alu",
                           [Pose((stop_c[0], stop_c[1], zt0 + kn - PIN_SHORT))]))
    ARM_INFO.update(axis=(XH, YH), z=(z0, z1), deployed=ARM_DEPLOY, pin_top=zb0 + PIN_ARM, bracket_top=zt0 + kn)


# ------------------------------------------------------------------ cones (roadeo course)
CONE_H, CONE_B, CONE_T = 13.0, 10.0, 2.6        # round 4: 11 -> 13 mm tall


def cone_profile():
    body = Polygon([(-CONE_B / 2, 0), (CONE_B / 2, 0), (CONE_T / 2, CONE_H), (-CONE_T / 2, CONE_H)])
    body = unary_union([body, Point(0, CONE_H - 0.4).buffer(CONE_T / 2 + 0.1, 24)])
    body = smooth(body, 0.3)
    tab = box(-2.0, -2 * tB3, 2.0, 0.01)
    return unary_union([body, tab]).buffer(0)


def cone_collar():
    prof = Polygon([(-CONE_B / 2, 0), (CONE_B / 2, 0), (CONE_T / 2, CONE_H), (-CONE_T / 2, CONE_H)])
    z0 = 0.40 * CONE_H
    return prof.intersection(box(-10, z0, 10, z0 + 2.6)).buffer(-0.15, join_style="mitre")


def cones(cone_list):
    """cone_list: [(x, y, surface_z, yaw_deg)]. Each cone: a 2-layer orange body (6 mm), a mirror collar on each
    face, a black square base; the body's tab drops through the base into a slot in the road or the plinth."""
    parts, slots = [], []
    body_p, col_p, base_p = [], [], []
    for x, y, zs, rz in cone_list:
        n = (math.sin(math.radians(rz)), -math.cos(math.radians(rz)))    # plate normal (toward the viewer)

        def at(off):
            return Pose((x + n[0] * off, y + n[1] * off, zs + tB3), (90.0, 0.0, rz))
        body_p += [at(-tA), at(0.0)]
        col_p += [at(-2 * tA), at(tA)]
        base_p.append(Pose((x, y, zs), (0.0, 0.0, rz)))
        slot = affinity.rotate(box(-2.0 - SC / 2, -tA - SC / 2, 2.0 + SC / 2, tA + SC / 2), rz, origin=(0, 0))
        slots.append((affinity.translate(slot, x, y), zs))
    base_sq = rbox(-6.0, -6.0, 6.0, 6.0, 1.0).difference(box(-2.0 - SC / 2, -tA - SC / 2, 2.0 + SC / 2, tA + SC / 2))
    # the body shape is drawn with its bottom at local y = 0 (the base top), tab below
    prof = affinity.translate(cone_profile(), 0, 0)
    parts.append(Part("cone_body", "acrylic_orange_3", prof, poses=body_p,
                      note="Traffic cone body, orange acrylic, two layers laminated (6 mm); its tab drops through the "
                           "black base into the slot in the road or the plinth."))
    parts.append(Part("cone_collar", MR, cone_collar(), poses=col_p,
                      note="Mirror reflective collar, one glued on each face of every cone."))
    parts.append(Part("cone_base", BK, base_sq, poses=base_p, note="Black square cone base with the tab slot."))
    return parts, slots


# ------------------------------------------------------------------ build
def build(name=None, bus_no=None, ground=None):
    name = NAME if name is None else name
    bus_no = BUS_NO if bus_no is None else bus_no
    ground = GROUND_LINES if ground is None else ground
    body, comps = [], []
    text_geoms = {}

    # ================= HOOD
    hp = zb_shape(hood_profile())
    vents = zb_shape(hood_vents())
    body.append(Part("hood_core", YL, hp, poses=layer_poses(tA, HOOD_CORE_FRONTS),
                     note="Six yellow hood core layers (laminated, 18 mm): the hood reads as solid yellow from above."))
    body += side_parts("hood_underskin", W3, hp, Y_HUS, "Walnut hood under-skin: shows dark in the side louvres.")
    body += side_parts("hood_skin", YL, hp.difference(vents), Y_HSK,
                       "Yellow hood skin with three louvres cut through to the walnut.")
    fend = zb_shape(fender_profile())
    body += side_parts("fender_in", BK, fend, Y_FEND, "Black front fender, inner layer, glued to the hood skin.")
    body += side_parts("fender_out", BK, fend.buffer(-1.0, join_style="round").buffer(0.0), Y_FEND + tA,
                       "Black front fender, outer layer (1 mm smaller: a stepped flare).")
    g_bot, g_top = ZB(14.5), ZB(35.5)
    grille = rbox(-12.5, g_bot, 12.5, g_top, 1.5)
    lamps = unary_union([Point(sg * 7.8, g_bot + 4.8).buffer(2.3, 40) for sg in (-1, 1)])
    bars = unary_union([rbox(-5.0, g_bot + 8.6 + k * 4.1, 5.0, g_bot + 8.6 + k * 4.1 + 2.0, 0.5) for k in range(3)])
    plate_cut = unary_union([bars, lamps])
    xg = 2.0
    body.append(Part("grille", MR, yz(grille.difference(plate_cut)), poses=[Pose((xg + tA, 0.0, 0.0), YZ_FRONT)],
                     note="Mirror-acrylic grille: three bar slots and two round lamp openings show the black backer."))
    body.append(Part("grille_backer", BK, yz(grille), poses=[Pose((xg + 2 * tA, 0.0, 0.0), YZ_FRONT)],
                     note="Black backer behind the grille, glued to the hood front and the chassis nose."))
    body.append(Part("headlight", MR, yz(lamps.buffer(-0.8)), poses=[Pose((xg + tA, 0.0, 0.0), YZ_FRONT)],
                     note="Mirror headlight reflectors in the grille's lamp openings (one part, two lamps)."))
    bump = rbox(-22.0, ZB(6.0), 22.0, ZB(14.0), 2.0)
    body.append(Part("bumper", BK, yz(bump), poses=[Pose((tA, 0.0, 0.0), YZ_FRONT)],
                     note="Black front bumper, glued to the chassis nose and the fenders."))
    body.append(Part("bumper_face", MR, yz(rbox(-20.5, ZB(8.3), 20.5, ZB(11.7), 1.0)),
                     poses=[Pose((0.0, 0.0, 0.0), YZ_FRONT)],
                     note="Mirror strip on the black bumper: the chrome line across the nose."))
    # crossover mirrors on the fender fronts: mirror posts, angled oval heads (mirror on a black backer)
    post = rbox(5.3, ZB(27.0), 7.7, ZB(44.5), 0.6)
    body += side_parts("xover_post", MR, post, Y_FEND + 2 * tA, "Mirror (chrome) crossover-mirror post.")
    hy = Y_FEND + 2 * tA + 2.6
    oval = lambda a, b: affinity.scale(Point(0, 0).buffer(1.0, 48), a, b)
    heads_bk = unary_union([affinity.translate(oval(2.9, 3.6), sg * hy, ZB(47.0)) for sg in (-1, 1)])
    heads_mr = unary_union([affinity.translate(oval(2.2, 2.9), sg * hy, ZB(47.0)) for sg in (-1, 1)])
    body.append(Part("xover_back", BK, yz(heads_bk), poses=[Pose((9.5, 0.0, 0.0), YZ_FRONT)],
                     note="Black backs of the two crossover-mirror heads (oval), glued on the post tops."))
    body.append(Part("xover_glass", MR, yz(heads_mr), poses=[Pose((9.5 + tA, 0.0, 0.0), YZ_BACK)],
                     note="Oval mirror glass of the crossover mirrors, on the rear face of the black backs (facing "
                          "the driver)."))

    # ================= BODY
    skin = zb_shape(body_side_profile(False))

    wins = [zb_shape(w) for w in pass_windows()]
    drv = zb_shape(drv_window())
    doors = [zb_shape(w) for w in door_windows()]
    nm, cap = name_text(name)
    nm = zb_shape(nm)
    nm = unary_union([q.buffer(0.6, join_style="mitre").buffer(-0.6, join_style="mitre") for q in G.polys(nm)])
    nm = cuttable_cut(nm)
    text_geoms["name"] = nm
    # round 3 cost-down: the skins carry no window holes and there are no full walnut side walls. The windows are
    # gloss-black panes glued proud of the skin (a 3 mm shadow line round each); a walnut strip backs the name only.
    skin_n = sever_islands(skin.difference(nm))
    skin_p = skin
    body += side_parts("body_skin", YL, skin_n, Y_SKIN_IN, "Yellow body skin, no engraving", shp_p=skin_p)
    body[-2].note = (f"Yellow body skin, camera side: the driver's name '{name}' ({cap:.1f} mm caps, Outfit Bold) cut "
                     "through so the walnut strip shows (counters glued back). Windows are applied panes.")
    body[-1].note = "Yellow body skin, far side (plain; the windows are applied panes)."
    nb = nm.bounds
    name_strip = rbox(nb[0] - 3.0, nb[1] - 2.5, nb[2] + 3.0, nb[3] + 2.5, 1.0)
    body.append(Part("name_backer", W3, name_strip, poses=[side_pose(-1, Y_SKIN_IN - tW3)],
                     note="Walnut strip behind the camera-side skin: shows through the cut-through driver's name "
                          "(the name's counters are glued back on it)."))
    body += side_parts("win_pass", BK, unary_union(wins), Y_OUT,
                       "Gloss black passenger-window panes (10 per side), glued proud of the skin between the rails")
    body.append(Part("win_driver", BK, drv, poses=[side_pose(-1, Y_OUT)],
                     note="Gloss black driver's-window pane, glued proud of the skin."))
    body.append(Part("win_door", BK, mirror_x(unary_union(doors)), poses=[side_pose(1, Y_OUT)],
                     note="Gloss black entry-door panes (far side), glued proud of the skin."))
    rx1 = X_BR - tA - 1.5
    rail_lo = zb_shape(box(RAIL_X0, Z_LOWRAIL[0], rx1, Z_LOWRAIL[1]).difference(
        Point(X_REAR, ZC).buffer(ARCH_SKIN + 1.0, 64)))
    for k, q in enumerate(sorted(G.polys(rail_lo), key=lambda q: q.bounds[0])):
        body += side_parts(f"rail_low_{'ab'[k]}", BK, q, Y_OUT, "Black low rub rail, glued proud of the skin.")
    body += side_parts("rail_win", BK, zb_shape(box(RAIL_X0, Z_WINRAIL[0], rx1, Z_WINRAIL[1])), Y_OUT,
                       "Black rub rail under the windows.")
    body += side_parts("band_top", BK, zb_shape(box(X_BF + tA + 1.5, Z_BAND[0], rx1, Z_BAND[1])), Y_OUT,
                       "Black lettering band above the windows (blank and generic).")
    body += side_parts("trim_roof", MR, zb_shape(box(X_BF + tA + 0.5, Z_TRIM[0], X_BR - tA - 0.5, Z_TRIM[1])), Y_OUT,
                       "Mirror roof-line trim strip: the chrome line along the bus.")
    # marker lights on the rails (amber = yellow acrylic on black, red at the rear), both sides
    mk = lambda x, z0, z1: rbox(x - 1.5, (z0 + z1) / 2 - 1.25, x + 1.5, (z0 + z1) / 2 + 1.25, 0.6)
    am = unary_union([mk(x, *Z_LOWRAIL) for x, c in MARK_LOW if c == "A"] + [mk(x, *Z_WINRAIL) for x, c in MARK_WIN if c == "A"])
    rd = unary_union([mk(x, *Z_LOWRAIL) for x, c in MARK_LOW if c == "R"] + [mk(x, *Z_WINRAIL) for x, c in MARK_WIN if c == "R"])
    body += side_parts("marker_amber", YL, zb_shape(am), Y_OUT + tA, "Amber marker lights on the rub rails.")
    body += side_parts("marker_red", RD, zb_shape(rd), Y_OUT + tA, "Red rear marker lights on the rub rails.")
    # side emergency-door outline at the rear corner (black frame + mirror handle), both sides
    ex = rbox(EXIT_X[0], EXIT_Z[0], EXIT_X[1], EXIT_Z[1], 1.0)
    body += side_parts("exit_frame", BK, zb_shape(ex.difference(ex.buffer(-2.4, join_style="mitre"))), Y_OUT,
                       "Black outline of the side emergency door, glued on the skin at the rear corner.")
    body += side_parts("exit_handle", MR, zb_shape(rbox(EXIT_X[0] + 3.0, 25.0, EXIT_X[0] + 8.0, 27.2, 0.6)), Y_OUT,
                       "Mirror handle of the side emergency door.")
    # floor, roof
    body.append(Part("floor", B3, box(X_BF + 2 * tA, -Y_SKIN_IN + 0.1, X_BR - 2 * tA, Y_SKIN_IN - 0.1),
                     poses=[Pose((0, 0, ZB(Z_FLOOR)))], note="Birch floor between the two skins; the skins glue to its edges."))
    body.append(Part("roof", YL, rbox(X_BF, -Y_OUT, X_BR, Y_OUT, 2.5), poses=[Pose((0, 0, ZB(Z_WALLTOP)))],
                     note="Yellow roof, glued on the wall tops."))
    body.append(Part("roof_cap", YL, rbox(X_BF + 3.0, -17.0, X_BR - 3.0, 17.0, 6.0), poses=[Pose((0, 0, ZB(Z_ROOF1)))],
                     note="Yellow roof cap, 4 mm in from the roof edge: the stepped crown of the bus roof."))
    # front wall + windshield (tinted panes on a black backer), header with warning lights
    fw = rbox(-Y_OUT, ZB(Z_FLOOR), Y_OUT, ZB(Z_WALLTOP), 1.0)
    ws = unary_union([rbox(sg * 1.3, ZB(41.0), sg * 17.4, ZB(50.2), 1.2) for sg in (-1, 1)])
    body.append(Part("front_wall", YL, yz(fw.difference(ws)), poses=[Pose((X_BF + tA, 0.0, 0.0), YZ_FRONT)],
                     note="Yellow front wall with the two windshield openings."))
    body.append(Part("windshield", SM, yz(ws.buffer(-0.12, join_style="mitre")),
                     poses=[Pose((X_BF + tA, 0.0, 0.0), YZ_FRONT)], note="Tinted windshield panes, inlaid."))
    body.append(Part("front_backer", BK, yz(rbox(-Y_SKIN_IN + 0.1, ZB(Z_FLOOR), Y_SKIN_IN - 0.1, ZB(Z_WALLTOP), 0.5)),
                     poses=[Pose((X_BF + 2 * tA, 0.0, 0.0), YZ_FRONT)],
                     note="Black backer behind the windshield: the glass reads dark, as on a real bus."))
    hdr = rbox(-18.5, ZB(50.7), 18.5, ZB(Z_ROOF1 - 0.2), 1.0)
    hl_pos = [(-14.4, RD), (-6.4, YL), (6.4, YL), (14.4, RD)]
    body.append(Part("header_front", BK, yz(hdr), poses=[Pose((X_BF, 0.0, 0.0), YZ_FRONT)],
                     note="Black header band over the windshield, carrying the four warning lights."))
    lamp_r = unary_union([rbox(y - 2.0, ZB(53.0), y + 2.0, ZB(56.6), 0.8) for y, m in hl_pos if m == RD])
    lamp_y = unary_union([rbox(y - 2.0, ZB(53.0), y + 2.0, ZB(56.6), 0.8) for y, m in hl_pos if m == YL])
    body.append(Part("warn_red", RD, yz(lamp_r), poses=[Pose((X_BF - tA, 0.0, 0.0), YZ_FRONT),
                                                         Pose((X_BR + tA, 0.0, 0.0), YZ_BACK)],
                     note="Red warning lights (outer pair) on the front and rear headers."))
    body.append(Part("warn_amber", YL, yz(lamp_y), poses=[Pose((X_BF - tA, 0.0, 0.0), YZ_FRONT),
                                                           Pose((X_BR + tA, 0.0, 0.0), YZ_BACK)],
                     note="Amber warning lights (inner pair, yellow acrylic on black) on both headers."))
    # side mirrors at the windshield corners (chrome arm, mirror head on a black back), both sides
    arm = rbox(X_BF + 2.6, ZB(41.0), X_BF + 4.8, ZB(48.0), 0.4)
    mhead = rbox(X_BF - 1.5, ZB(37.5), X_BF + 4.2, ZB(49.5), 1.2)
    body += side_parts("mirror_arm", MR, arm, Y_OUT, "Mirror (chrome) side-mirror arm at the windshield corner.")
    body += side_parts("mirror_back", BK, mhead, Y_OUT + tA, "Black back of the side mirror head.")
    body += side_parts("mirror_glass", MR, mhead.buffer(-0.9, join_style="mitre"), Y_OUT + 2 * tA,
                       "Mirror glass of the side mirror.")
    # rear wall: emergency-door and rear windows (tinted on a black backer), the bus number inlaid
    rw = rbox(-Y_OUT, ZB(Z_SKIRT), Y_OUT, ZB(Z_WALLTOP), 1.0)
    rwin = unary_union([rbox(-6.0, ZB(40.8), 6.0, ZB(50.2), 1.0)] +
                       [rbox(sg * 9.0, ZB(40.8), sg * 17.8, ZB(50.2), 1.0) for sg in (-1, 1)])
    no = cuttable_cut(G.text(bus_no, FONT, NO_CAP, 0.0, ZB(25.5), "center", NO_TRACK))
    text_geoms["rear_wall"] = no
    body.append(Part("rear_wall", YL, sever_islands(rw.difference(rwin).difference(no)),
                     poses=[Pose((X_BR - tA, 0.0, 0.0), YZ_BACK)],
                     note=f"Yellow rear wall: emergency-door and rear windows cut out, the bus number '{bus_no}' "
                          "(9.5 mm caps) cut through to the black backer."))
    body.append(Part("rear_glass", SM, rwin.buffer(-0.12, join_style="mitre"),
                     poses=[Pose((X_BR - tA, 0.0, 0.0), YZ_BACK)], note="Tinted rear windows, inlaid."))
    body.append(Part("rear_backer", BK, rbox(-Y_SKIN_IN + 0.1, ZB(Z_SKIRT + 0.5), Y_SKIN_IN - 0.1, ZB(Z_WALLTOP), 0.5),
                     poses=[Pose((X_BR - 2 * tA, 0.0, 0.0), YZ_BACK)],
                     note="Black backer inside the rear wall: dark glass and a black bus number."))
    body.append(Part("header_rear", BK, hdr, poses=[Pose((X_BR, 0.0, 0.0), YZ_BACK)],
                     note="Black rear header band with the rear warning lights."))
    tails = unary_union([Point(sg * 16.0, ZB(z)).buffer(2.0, 32) for sg in (-1, 1) for z in (30.0, 35.5)])
    body.append(Part("tail_light", RD, tails, poses=[Pose((X_BR, 0.0, 0.0), YZ_BACK)],
                     note="Four round red tail lights on the rear wall."))
    body.append(Part("bumper_rear", BK, rbox(-21.5, ZB(6.0), 21.5, ZB(13.0), 2.0),
                     poses=[Pose((X_BR, 0.0, 0.0), YZ_BACK)], note="Black rear bumper."))

    # ================= CHASSIS + interface tabs
    def tab(x, w=8.0):
        return box(x - w / 2, Z_RD, x + w / 2, ZB(14.5) + 0.5)
    ch = unary_union([box(X_HOOD0, ZB(14.5), X_BR - 2 * tA - 0.5, ZB(Z_FLOOR)),
                      box(X_STEER - 4.6, ZB(ZC), X_STEER + 4.6, ZB(15.0)), box(X_REAR - 4.6, ZB(ZC), X_REAR + 4.6, ZB(15.0)),
                      Point(X_STEER, ZB(ZC)).buffer(4.6, 40), Point(X_REAR, ZB(ZC)).buffer(4.6, 40),
                      tab(TAB_X[0]), tab(TAB_X[1])])
    ch = ch.difference(unary_union([Point(x, ZB(ZC)).buffer(AXLE_FREE / 2, 24) for x in (X_STEER, X_REAR)]))
    body.append(Part("chassis", W6, ch, poses=layer_poses(tW6, [-Y_CHB]),
                     note="Chassis, one walnut 6.4 layer (the 6.4 mm bearing for both axles) and the two interface tabs "
                          f"({TAB_PITCH:.0f} mm apart) that drop through the road onto the plinth."))
    flap = rbox(Y_CHB + 0.2, ZB(3.0), Y_US_IN - 0.2, ZB(Z_FLOOR - 0.1), 0.6)
    xf = X_REAR + WHEEL_R + 3.0
    body.append(Part("mudflap", BK, flap, poses=[Pose((xf, 0.0, 0.0), YZ_BACK), Pose((xf + tA, 0.0, 0.0), YZ_FRONT)],
                     note="Black mud flaps behind the rear duals, glued to the chassis sides and the floor."))

    # ================= WHEELS (truck anchor recipe, bigger chrome hubs)
    for g, x, dual in [("whl_front", X_STEER, False), ("whl_rear", X_REAR, True)]:
        rad = WHEEL_R
        rim_r = 0.68 * rad
        tyre = Point(0, 0).buffer(rad, 72).difference(Point(0, 0).buffer(SLIP / 2, 24))
        rim = Point(0, 0).buffer(rim_r, 64).difference(Point(0, 0).buffer(SLIP / 2, 24))
        lr = (SLIP / 2 + rim_r) / 2 + 0.4
        lugs = unary_union([Point(lr * math.cos(k * math.pi / 4), lr * math.sin(k * math.pi / 4)).buffer(0.55, 12)
                            for k in range(8)])
        core_r = 0.72 * rad if dual else rad - 1.2
        core = Point(0, 0).buffer(core_r, 64).difference(Point(0, 0).buffer(PRESS / 2, 24))
        stack = ([("tyre_in", BK, tA)] if dual else []) + [("core", W3, tW3), ("tyre", BK, tA), ("rim", MR, tA)]
        y = Y_WIN
        for nm_, mat, t in stack:
            poses = []
            for s in (-1, 1):
                q = side_pose(s, y)
                poses.append(Pose((x, q.loc[1], ZB(ZC)), q.rot))
            shape = {"tyre_in": tyre, "tyre": tyre, "rim": rim, "core": core}[nm_]
            eng = lugs if nm_ == "rim" else None
            note = {"tyre_in": "Inner black tyre of the dual pair (slip bore, glued to the core).",
                    "tyre": "Black tyre (slip bore), plain black face.",
                    "rim": "Mirror-acrylic hub, 68% of the tyre's diameter, with eight engraved lug nuts.",
                    "core": "Hidden walnut core disc: the only part pressed on the axle (3.05 mm); tyre and rim "
                            "glue to it."}[nm_]
            body.append(Part(f"{g}_{nm_}", mat, shape, engrave=eng, poses=poses, note=note))
            y += t
        L_pin = PIN_DUAL if dual else PIN_STEER
        comps.append(Component(f"{g}_axle", "cyl", (3.175 / 2, L_pin), "brushed_alu",
                               [Pose((x, L_pin / 2, ZB(ZC)), (90, 0, 0))]))
        comps.append(Component(f"{g}_washer", "cyl", (3.2, WASH), "cream",
                               [Pose((x, s * (Y_CH + (WASH if s > 0 else 0)), ZB(ZC)), (90, 0, 0)) for s in (-1, 1)]))

    spacer = unary_union([Point(x, ZB(ZC)).buffer(3.9, 40) for x in (X_STEER, X_REAR)]).difference(
        unary_union([Point(x, ZB(ZC)).buffer(AXLE_FREE / 2, 24) for x in (X_STEER, X_REAR)]))
    body.append(Part("axle_spacer", BK, spacer, poses=layer_poses(tA, [Y_CHB]) + layer_poses(tA, [-Y_CHB - tA]),
                     note="Black acrylic spacer discs (free on the axle) between the chassis and the washers: keep "
                          "the wheel stacks out at the body sides."))

    # ================= STOP ARM
    stop_arm(body, comps)
    place_body(body + comps)

    # ================= BASE, ROAD, SCENERY, CONES (world)
    parts = list(body)
    rig_tabs = []
    for x in TAB_X:
        t = box(x - 4.0 - SC / 2, -Y_CHB - SC / 2, x + 4.0 + SC / 2, Y_CHB + SC / 2)
        rig_tabs.append(to_world(t))
    cl = road_centreline()
    road_band = cl.buffer(ROAD_HALF, cap_style="flat", quad_segs=16)
    cone_list = []
    cones_w, stop_line = course()
    for (wx, wy, rz) in cones_w:
        on_road = road_band.contains(Point(wx, wy).buffer(7.0))
        cone_list.append((wx, wy, ZROAD if on_road else Z_RD, rz))
    cparts, cslots = cones(cone_list)
    road_slots = unary_union([s for s, z in cslots if z == ZROAD] or [Polygon()])
    plinth_slots = unary_union([s for s, z in cslots if z != ZROAD] or [Polygon()])
    rb, rm = ridge_poly(RIDGE_BACK), ridge_poly(RIDGE_MID)
    tabs_of = lambda xs: unary_union([box(x - 5.0, Z_PL, x + 5.0, Z_RD + 0.5) for x in xs])
    tab_b, tab_m = RIDGE_TABS_B, RIDGE_TABS_M
    pine_xs = [(RIDGE_MID[0][0] + 7 + k * 9.0, 8 + (k * 7) % 5) for k in range(5)]
    rm_eng = pines(pine_xs, Z_RD + 5.0).intersection(rm.buffer(-0.9))
    rb = opened(unary_union([rb, tabs_of(tab_b)]))
    rm = opened(unary_union([rm, tabs_of(tab_m)]))
    feet = [box(x - 5.0 - SC / 2, Y_BACKR - SC / 2, x + 5.0 + SC / 2, Y_BACKR + tA + SC / 2) for x in tab_b]
    feet += [box(x - 5.0 - SC / 2, Y_MID - SC / 2, x + 5.0 + SC / 2, Y_MID + tW3 + SC / 2) for x in tab_m]
    parts.append(Part("ridge_back", SM, rb, poses=layer_poses(tA, [Y_BACKR]),
                      note="Far ridge, grey tinted acrylic, along the back edge: soft peaks, silhouette only, no "
                           "engraving. Its tabs stand on the birch keyline."))
    parts.append(Part("ridge_mid", W3, rm, engrave=rm_eng, poses=layer_poses(tW3, [Y_MID]),
                      note="Near ridge in walnut at the left end, with engraved pines."))
    # engraved ground lines, right-aligned in the front-right triangle the road leaves
    gl = []
    yb = GROUND_AT[1]
    for txt, cap_ in reversed(ground):
        w_ = G.text_width(txt, FONT, cap_) + TRACK * max(len(txt) - 1, 0)
        gl.append(G.text(txt, FONT, cap_, GROUND_AT[0] - w_ / 2, yb, "center", TRACK))
        yb += cap_ + 4.6
    ground_txt = unary_union(gl)
    text_geoms["base_plinth"] = ground_txt
    feet_u = unary_union(feet)
    plinth = plinth_outline(PL_INSET, 8.0).difference(feet_u).difference(plinth_slots)
    road = opened(asphalt_shape().intersection(plinth_outline(PL_INSET + 1.5, 7.0).buffer(-0.01)), 1.2)
    road = largest(road.difference(unary_union(rig_tabs)).difference(feet_u).difference(road_slots))
    for (wx, wy, zs, rz) in cone_list:
        bs = affinity.translate(affinity.rotate(box(-6.0, -6.0, 6.0, 6.0), rz, origin=(0, 0)), wx, wy)
        assert zs != ZROAD or bs.buffer(-0.01).within(unary_union([road, road_slots]).buffer(-1.0).buffer(0.0)
                                                      .union(road_slots.buffer(1.0))), "cone base off the road"
    road_eng = road_marks(road, cones_w, stop_line)
    GROUND_CHECK.update(text=ground_txt, road=road, plinth=plinth)
    parts += cparts
    parts += [
        Part("base_foot", W6, plinth_outline(0.0, 11.0), poses=[Pose((0, 0, Z_FOOT))],
             note="Walnut foot, the lowest and widest step of the base."),
        Part("base_key", B3, plinth_outline(KEY_INSET, 9.5), poses=[Pose((0, 0, Z_KEY))],
             note="Birch keyline step between the two walnut layers (a pale line round the base); the ridge tabs "
                  "stand on it."),
        Part("base_plinth", W6, plinth, engrave=ground_txt, poses=[Pose((0, 0, Z_PL))],
             note="Walnut plinth: the dark ground. The header, class and event (9.2 mm caps) are engraved dark into "
                  "it in the front-right triangle the road leaves. Ridge tabs and ground-cone tabs pass through it."),
        Part("road", B3, road, engrave=road_eng, poses=[Pose((0, 0, Z_RD))],
             note="Birch road cut as an S-curve band, corner to corner, with the centre dashes cut out (the walnut "
                  "shows through) and a scored stop line where the bus stops. The body's two tabs and the road "
                  "cones' tabs drop through it onto the plinth (the swappable-body interface)."),
    ]
    piv = dict(arm=dict(axis_bus=[XH, YH], axis_world=list(bus_to_world(XH, YH)), deployed=ARM_DEPLOY,
                        stow_turn_deg=90.0), yaw=A_BUS, datum_world=list(DATUM_W), tab_pitch=TAB_PITCH)
    return parts, comps, dict(text=text_geoms, pivots=piv, name_cap=cap, cones=cone_list)


# ------------------------------------------------------------------ base and scene (world)
BX0, BX1, BY0, BY1 = -130.0, 130.0, -82.0, 70.0
KEY_INSET, PL_INSET = 3.0, 6.0


def plinth_outline(inset=0.0, r=9.0):
    return box(BX0 + inset, BY0 + inset, BX1 - inset, BY1 - inset).buffer(-r).buffer(r)


def road_centreline():
    """S-curve corner to corner: in at the back-right corner, along the bus, out through the front-left corner."""
    pts = [(BX1 + 30, BY1 + 2)] + [bus_to_world(x, 0.0) for x in (215.0, 150.0, 95.0, 40.0, 0.0)] + \
          [bus_to_world(-12.0, 0.0), (-108.0, -32.0), (-96.0, -58.0), (-72.0, -84.0), (-44.0, -112.0)]
    for _ in range(3):
        new = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            new += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        new.append(pts[-1])
        pts = new
    return LineString(pts)


ROAD_EDGE_IN, LINE_W, DASH_L, DASH_GAP = 3.0, 1.2, 9.0, 9.0   # scored road markings
# round 4: the four cones are strung along the whole visible run of road ahead of the bumper (the road runs toward
# the camera there, so the spacing was chosen on the main camera's projection, scratch opt.py): 20-22 mm apart along
# the road, following its curve from just outside the centre line to the inside of the bend, >= 24 px clear between
# cones in main.png; every 12 mm base sits >= 1 mm inside the road (asserted). The scored stop line crosses the road
# 8 mm ahead of the bumper, where the bus has stopped with its arm out.
CONE_DS, CONE_OFFS = (22.0, 44.0, 64.0, 78.0), (-5.0, 0.0, 2.0, 16.0)
STOP_D, STOP_W = 8.0, 2.8
ROAD_HALF = 27.0                     # 54 mm: a 6 mm birch shoulder shows each side of the 42 mm bus


def asphalt_shape():
    """The birch road band (the markings are scored, not cut: see road_marks)."""
    return road_centreline().buffer(ROAD_HALF, cap_style="flat", quad_segs=16)


def course():
    """The roadeo course ahead of the bumper: four cones strung along the road (CONE_DS along the centre line,
    CONE_OFFS across it) and the stop line STOP_D ahead of the bumper.
    Returns (cones [(x, y, yaw)], stop-line polygon)."""
    cl = road_centreline()
    d_b = cl.project(Point(*bus_to_world(0.0, 0.0)))

    def frame(d):
        p, q, c = cl.interpolate(d - 1.0), cl.interpolate(d + 1.0), cl.interpolate(d)
        return c, (q.x - p.x) / 2.0, (q.y - p.y) / 2.0
    out = []
    for k, dd in enumerate(CONE_DS):
        c, tx, ty = frame(d_b + dd)
        sg = CONE_OFFS[k]
        out.append((round(c.x - ty * sg, 2), round(c.y + tx * sg, 2), -26.0))
    c, tx, ty = frame(d_b + STOP_D)
    L = ROAD_HALF + 6.0
    stop = LineString([(c.x - ty * L, c.y + tx * L), (c.x + ty * L, c.y - tx * L)]).buffer(STOP_W / 2, cap_style="flat")
    return out, stop


def road_marks(road, cone_list, stop):
    """Scored markings on the birch: two edge lines 3 mm in from the edges and a dashed centre line along the whole
    S, kept off the bus footprint (hidden there) and off the cone bases; plus the stop line."""
    cl = road_centreline()
    band = asphalt_shape()
    edges = band.buffer(-ROAD_EDGE_IN).difference(band.buffer(-ROAD_EDGE_IN - LINE_W))
    dashes = []
    d = 3.0
    while d + DASH_L < cl.length:
        dashes.append(LineString([cl.interpolate(d + k * DASH_L / 8) for k in range(9)]).buffer(LINE_W / 2, cap_style="flat"))
        d += DASH_L + DASH_GAP
    bus_fp = to_world(box(-1.0, -Y_OUT - 0.5, X_BR + 1.0, Y_OUT + 0.5))
    keep_off = unary_union([Point(x, y).buffer(7.5) for x, y, _ in cone_list])
    centre = unary_union(dashes).difference(bus_fp).difference(keep_off).difference(stop.buffer(2.0))
    marks = unary_union([edges.difference(keep_off), centre, stop])
    return marks.intersection(road.buffer(-1.0))


def ridge_poly(pts, base_z=Z_RD):
    top = list(pts)
    for _ in range(2):
        new = [top[0]]
        for a, b in zip(top, top[1:]):
            new += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        new.append(top[-1])
        top = new
    return Polygon([(top[0][0], base_z)] + top + [(top[-1][0], base_z)])


RIDGE_BACK = [(-116, Z_RD), (-108, 50), (-92, 78), (-74, 88), (-54, 80), (-34, 60), (-16, 58), (8, 72), (26, 80), (40, 74),
              (52, 56), (60, Z_RD)]
RIDGE_MID = [(-118, Z_RD), (-112, 30), (-100, 40), (-86, 36), (-76, 26), (-68, Z_RD)]
RIDGE_TABS_B, RIDGE_TABS_M = [-90.0, -20.0, 40.0], [-104.0, -82.0]
Y_MID, Y_BACKR = 54.6, 58.0          # round 4: 1.4 mm forward (>= 2.8 mm plinth web behind the slots)
GROUND_AT = (116.0, -72.0)           # right edge and bottom baseline of the engraved lines (world x, y)
GROUND_CHECK = {}


def pines(xs, z_base):
    out = []
    for x, h in xs:
        tri = Polygon([(x - h * 0.32, z_base), (x, z_base + h), (x + h * 0.32, z_base)])
        out.append(tri.exterior.buffer(0.3, quad_segs=2))
        out.append(eline((x, z_base - 2.0), (x, z_base), 0.6))
    return unary_union(out)


# ------------------------------------------------------------------ costing (truck anchor's packet method)
EXTRAS_COST = 12.0
EXTRAS = (EXTRAS_COST, "1 stainless 1/8 x 1-3/8 in pin (steer axle), 1 stainless 1/8 x 1-5/8 in pin (rear dual axle), "
          "1 stainless 1/8 x 1-1/4 in pin (stop-arm hinge), 1 stainless 1/8 x 1/2 in pin (stop-arm open stop), "
          "4 nylon washers 1/8 in x 1.6 mm, CA + wood glue, 4 felt pads, 290 x 180 x 140 box + foam, card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def naive_text_sqin(name=NAME, ground=None):
    ground = GROUND_LINES if ground is None else ground
    return sum(len(s) * 0.62 * c * 1.35 * c for s, c in ground) / 645.16


def cost_sheet(parts, price=PRICE, batch=10, text_geoms=None):
    """Truck anchor's sheet: Ponoko-only, batch of 10, costing.py rates. Cut = outline (incl. holes). Text billed as
    the naive box at 2.5x and 3x; other engraving at measured area; +$15 per added material per order."""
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
    out = dict(rows=rows, materials=mats, fab_no_text=fab_no_text, naive_text_sqin=naive_text_sqin(),
               measured_text_sqin=sum(r["text_sqin"] for r in rows), fee=fee, extras=EXTRAS_COST,
               cut_in=sum(r["cut_in"] for r in rows))
    for b in (batch, 3):
        addmat = 15.0 * (len(mats) - 1) / b
        for k in (2.5, 3.0):
            fab = fab_no_text + naive_text_sqin() * k * costing.ENGRAVE_PER_SQIN
            unit = max(fab * b, 50.0) / b + addmat + EXTRAS_COST + fee
            out[f"unit_{k}_b{b}"] = unit
            out[f"margin_{k}_b{b}"] = (price - unit) / price * 100
    out["unit_2.5"], out["margin_2.5"] = out[f"unit_2.5_b{batch}"], out[f"margin_2.5_b{batch}"]
    out["unit_3.0"], out["margin_3.0"] = out[f"unit_3.0_b{batch}"], out[f"margin_3.0_b{batch}"]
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
    os.makedirs(MODEL_DIR, exist_ok=True)
    with open(os.path.join(MODEL_DIR, f"{SLUG}.pivots.json"), "w", encoding="utf-8") as f:
        json.dump(piv, f, indent=1)


# ------------------------------------------------------------------ per-order personalisation (personalize.py hook)
DENY = ("BLUE BIRD", "BLUEBIRD", "THOMAS BUILT", "SAF-T-LINER", "IC BUS", "NAVISTAR", "FREIGHTLINER", "COLLINS BUS",
        "MICRO BIRD", "MICROBIRD", "LION ELECTRIC", "STARCRAFT", "GILLIG", "WAYNE BUS", "CARPENTER BUS")
NAME_MIN_CAP = 7.0
GROUND_BOX_W = (170.0, 165.0, 155.0)     # header, class, event: room right-aligned at GROUND_AT, clear of the road


def _thin_areas(shape, r=1.0):
    """Buildability test: material regions narrower than 2r mm (opening), ignoring sub-0.6 mm2 corner crumbs."""
    from geom import polys
    op = shape.buffer(-r, quad_segs=8).buffer(r, quad_segs=8)
    return [q for q in polys(shape.difference(op.buffer(0.02))) if q.area > 0.6 and q.buffer(-0.25).area > 0.05]


def personalize(fields, outdir=None):
    """Rebuilds the four personalised parts for one order: the camera-side yellow skin (driver's name cut through)
    and its walnut name strip, the yellow rear wall (bus number cut through) and the walnut plinth (header, class,
    event engraved). The module defaults are put back afterwards. Writes no files.
    Checks: layout (name >= 7 mm caps inside its band; number inside the rear wall), ground_clear (ground lines
    inside the plinth by 3 mm and 2 mm clear of the road), min_web (no material under 2 mm in any personalised cut
    part), no_maker (no bus maker names or badges)."""
    name = (fields.get("driver_name") or "").strip()
    bus_no = (fields.get("bus_number") or "").strip()
    gl = [(fields.get(k) or "").strip() for k in ("header", "class_line", "event")]
    ground = [(t, c) for t, (_, c) in zip(gl, GROUND_LINES)]
    parts, _, info = build(name=name or NAME, bus_no=bus_no or BUS_NO, ground=ground)
    want = ("body_skin_n", "name_backer", "rear_wall", "base_plinth")
    out = [p for p in parts if p.name in want]
    P = {p.name: p for p in out}
    nm = info["text"]["name"]
    nb = nm.bounds
    gc = GROUND_CHECK
    ground_txt = gc["text"]
    layout = (info["name_cap"] >= NAME_MIN_CAP - 1e-6 and nb[0] >= NAME_X[0] - 0.5 and nb[2] <= NAME_X[1] + 0.5
              and info["text"]["rear_wall"].within(P["rear_wall"].shape.envelope.buffer(-2.0)))
    widths = []
    for (t, c), w in zip(ground, GROUND_BOX_W):
        widths.append(G.text_width(t, FONT, c) + TRACK * max(len(t) - 1, 0) <= w + 1e-6)
    ground_clear = (all(widths) and (ground_txt.is_empty or (ground_txt.within(gc["plinth"].buffer(-3.0))
                                                             and ground_txt.distance(gc["road"]) >= 2.0)))
    min_web = not any(_thin_areas(P[k].shape) for k in ("body_skin_n", "rear_wall", "name_backer"))
    words = " ".join([name, bus_no] + gl).upper()
    checks = {"layout": bool(layout), "ground_clear": bool(ground_clear), "min_web": bool(min_web),
              "no_maker": not any(d in words for d in DENY)}
    return dict(parts=out, checks=checks,
                caps={"driver_name": round(info["name_cap"], 2), "bus_number": NO_CAP, "header": GROUND_LINES[0][1],
                      "class_line": GROUND_LINES[1][1], "event": GROUND_LINES[2][1]},
                info=dict(name_cap_mm=round(info["name_cap"], 2), name_len_mm=round(nb[2] - nb[0], 1)))


@product
def road_champion_vehicle_trophy():
    parts, comps, info = build()
    _write_pivots(info["pivots"])
    cs = cost_sheet(parts, text_geoms=info["text"])
    n_pieces = sum(p.qty for p in parts)
    n_phys = sum(p.qty * len(G.polys(p.shape)) for p in parts)
    summary = (f"Road Champion vehicle desk sculpture, about 260 x 152 mm base and 86 mm tall. A generic conventional "
               f"school bus built as a layered 3D body in school-bus yellow acrylic stops on a birch road that "
               f"S-curves across a stepped solid-walnut-and-birch base, past a line of four orange roadeo cones, "
               f"to a scored stop line: its octagonal red STOP arm (white letters) swings out on a stainless pin, "
               f"a chrome bumper strip, roof trim and mirror arms, mirror grille, headlights, crossover and side mirrors, black rub rails and fenders, tinted windows, "
               f"red and amber warning and marker lights, a rear emergency-door outline, and six tyres on two axles that really turn. The driver's name "
               f"'{NAME}' is cut through the yellow skin over a walnut strip along the side, the bus number on the back; '{GROUND_LINES[0][0]}' / "
               f"'{GROUND_LINES[1][0]}' / '{GROUND_LINES[2][0]}' are engraved into the walnut ground; a tinted ridge "
               f"runs behind. The bus is one swappable body on the Road Champion base.")
    return Product(
        SLUG, "Road Champion Vehicle Trophy", PRICE, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=[
            "1 x stainless dowel pin 1/8 x 1-3/8 in (steer axle)",
            "1 x stainless dowel pin 1/8 x 1-5/8 in (rear dual axle)",
            "1 x stainless dowel pin 1/8 x 1-1/4 in (stop-arm hinge)",
            "1 x stainless dowel pin 1/8 x 1/2 in (stop-arm open stop)",
            "4 x nylon washer, 1/8 in ID x 1.6 mm",
            "Wood glue 10 ml + acrylic-safe CA glue 3 g; 4 felt pads",
        ],
        assembly=[
            "Peel all masking. Sort the 175 cut pieces into five trays: base and scenery, chassis and wheels, hood, "
            "body, stop arm and cones. Hardware: 4 stainless pins, 4 nylon washers, 4 felt pads.",
            "Base (wood glue, clamp 20 min): the birch keyline on the solid-walnut foot, the walnut plinth on the "
            "keyline, the birch road on the plinth with its slots over the plinth's. Push in the ridge tabs (far "
            "tinted ridge, then the short walnut ridge); a drop of CA at each tab.",
            "Hood (CA): stack the six yellow cores, a walnut under-skin and a yellow skin each side, the two black "
            "fender layers each side, the grille backer, mirror grille and the two headlight discs, the bumper and "
            "its mirror strip, the two crossover-mirror posts with their black backs and mirror glass.",
            "Body (CA): glue the walnut name strip behind the camera-side skin's name and set the name's three yellow "
            "counters back on it; the black window panes, rails, band, mirror roof trim, marker lights and "
            "emergency-door outline on both skins; then both skins to the birch floor edges, the front wall with "
            "its black backer and two tinted panes, the rear wall with its black backer and three tinted panes, "
            "roof, roof cap, both headers with their red and amber lights, tail lights, side mirrors, rear bumper "
            "and the mud flaps.",
            "Chassis: one solid-walnut layer (no glue-up). Glue the hood to its nose and the body on it behind the "
            "hood.",
            "Stop arm: lay the paper template on the red octagon and glue the four white letters S-T-O-P; glue the "
            "red face on the mirror backer and the black knuckles (two layers top, two bottom) into its notches. "
            "Glue the two lower and two upper bracket layers to the skin behind the driver's window. Hold the arm "
            "between them, press the 1-1/4 in hinge pin up through the lower bracket, both knuckles and into the "
            "upper bracket, and the 1/2 in stop pin down through the upper bracket's lug. Check: the arm swings "
            "from flat on the rails to straight out, where it stops on the pin.",
            "Wheels: glue tyre(s) and mirror hub to each walnut core. Push each axle through its bearing with a "
            "black spacer disc and a washer each side and press a wheel on each end. Spin both axles.",
            "Cones (CA): glue each pair of orange cone layers with a mirror collar on each face, push its tab "
            "through a black base and into its slot in the road (four cones strung along the bend).",
            "Set the bus's two tabs into the road's slots behind the scored stop line; stick the four felt pads "
            "under the foot. Workshop time about 95 min per unit (see BUILD_NOTES, Buildability).",
        ],
        sample_text=f"{NAME} (bus side) / {BUS_NO} (rear) / " + " / ".join(t for t, _ in GROUND_LINES) + " (ground)",
        personalization="Driver's name on the camera side of the bus, up to 14 characters, 9.5 mm caps shrinking "
                        "to no less than 7 mm (cut through to walnut). Bus number on the rear, up to 3 digits. "
                        "Ground: header, class and event lines up to 22 characters at 9.2 mm (2.0 mm strokes). "
                        "See personalization.json (personalize.py hook).",
        process_notes=(f"Road Champion finish, round 4 (25 Dec 2026). {len(parts)} distinct laser parts, {n_pieces} pieces "
                       f"({n_phys} physical cut pieces: letters, counters and multi-island parts counted singly), "
                       f"{len(cs['materials'])} materials. Every colour is through-coloured stock (yellow, black, red, "
                       f"orange, white and smoke cast acrylic, silver mirror acrylic, solid walnut, Baltic birch) or "
                       f"a costed engrave; no part or web under 2 mm. Buildability gate: PASS on all four lines (see BUILD_NOTES); "
                       f"shipped assembled, about 95 min of workshop time ({n_phys} cut pieces + 12 hardware items). Cost (batch 10, costing.py rates; text "
                       f"at the naive box): unit ${cs['unit_2.5']:.2f} at 2.5x ({cs['margin_2.5']:.1f}%), "
                       f"${cs['unit_3.0']:.2f} at 3x ({cs['margin_3.0']:.1f}%) at ${PRICE}; batch 3 at 3x "
                       f"${cs['unit_3.0_b3']:.2f} ({cs['margin_3.0_b3']:.1f}%). Vendors as costing.py routes them: "
                       "coloured and mirror acrylics at Ponoko, birch and solid walnut at Pololu (rates ESTIMATE where "
                       "marked). See 05_3D_Models/road-champion-vehicle-trophy/BUILD_NOTES.md."),
    )


if __name__ == "__main__":
    parts, comps, info = build()
    cs = cost_sheet(parts, text_geoms=info["text"])
    print(f"parts {len(parts)}  pieces {sum(p.qty for p in parts)}  materials {cs['materials']}  "
          f"cut {cs['cut_in']:.0f} in  name cap {info['name_cap']:.2f}")
    for m, d in sorted(cs["by_mat"].items()):
        print(f"  {m:18} pcs {d['pieces']:3}  mat ${d['mat']:6.2f}  cut {d['cut_in']:7.1f} in ${d['cut']:6.2f}  "
              f"eng {d['eng']:.2f} sqin")
    print(f"fab (no text) ${cs['fab_no_text']:.2f}; text naive {cs['naive_text_sqin']:.2f} sq in")
    for k in ("unit_2.5_b10", "unit_3.0_b10", "unit_2.5_b3", "unit_3.0_b3"):
        print(f"  {k}: ${cs[k]:.2f}  margin {cs[k.replace('unit', 'margin')]:.1f}%")
