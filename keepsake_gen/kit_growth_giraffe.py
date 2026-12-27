"""growth-giraffe (REBUILD_PLAN.md family 7 "Kids, baby and school"; replaces growth-ruler, whose old kit is not
touched). Round 3: NEW CONCEPT (the round-2 kit is kept as kit_growth_giraffe_r2.py.bak).

THE PIECE: a giraffe stands turned toward the viewer. Her neck swings round to her right and her head bends right down
to meet a little red-billed oxpecker clinging to a walnut acacia trunk beside her. The trunk carries the child's
growth marks: a maple ruler blaze with eight level ruler lines, ages 1-8, each running into a perch hole. The bird
rides on a brass peg; every birthday the child moves it up one hole, so the bird climbs toward the giraffe's face as
the child grows (at 8 it is nose to beak).

  HONEST SCALE: a tabletop keepsake, NOT a wall ruler. The marks are evenly spaced by AGE (one step per birthday) and
  claim no real height; nothing on the piece says inches, centimetres or "life size".

  Emotion test (A4): "Every birthday the little bird climbs one mark closer to the giraffe who is bending down to
  meet it: a parent sees their child grow up, one year at a time."

WORLD: X right, Y back (viewer at -Y), Z up, mm. Desk at z = 0; the maple base is 6.4 thick (top at z = 6.4).

Construction: CROSS-SLOT (egg-crate) solid wood, grain VERTICAL in every standing piece (up the legs, neck, trunk):
  * gir_body: one 6.4 maple side profile (torso, lower neck, tail) with the patch windows cut through; a 3.2 walnut
    panel glued on its far face shows through them (lattice-over-walnut, whole on the side the buyer sees).
  * gir_rib_front / gir_rib_rear: 6.4 maple cross-ribs (chest / hips section + a pair of legs splayed in depth),
    half-lap cross-slotted onto the body; their leg tenons pass through the base (flush underneath).
  * gir_neck: the upper neck + head, one 6.4 maple piece standing across the body plane, cross-slotted on the top of
    the lower neck: the neck turns 90 deg toward the viewer and the head bends down to the bird. Its own walnut panel
    behind its neck windows. Face (rule 54): soft almond eye with one lash flick, nostril, soft closed mouth line
    (engraved); ear and ossicones in the outline, ossicone tips engraved.
  * trunk: 6.4 walnut acacia trunk with a 6.4 maple ruler blaze inlaid flush (puzzle fit, edge glued); tenon
    through the base.
  * bird: slim oxpecker, walnut 3.2 body + walnut 3.2 wing onlay, red cast-acrylic beak inlaid in the body (stock
    colour), brass peg.
  * grass: four tufts of 3-4 blades, green cast acrylic, each with a hidden foot tab in a base slot.

Buildability: every colour is through-coloured stock (solid maple / walnut, red and green cast acrylic, brass) or
engraving; no paint, stain or print; every part >= 2 mm wide (gate 3 asserted in build()).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union, voronoi_diagram  # noqa: E402

import costing  # noqa: E402  (READ ONLY: runtime rates below live in this process only)
import geom as G  # noqa: E402
from model import MATERIALS, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "growth-giraffe"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
for key, src, t, label, render in [
        ("maple_solid_6", "maple_6", 6.4, 'Solid hard maple 1/4" (6.4 mm), planed hardwood', "maple"),
        ("walnut_solid_6", "walnut_6", 6.4, 'Solid black walnut 1/4" (6.4 mm), planed hardwood', "walnut"),
        ("walnut_solid_3", "walnut_3", 3.2, 'Solid black walnut 1/8" (3.2 mm), planed hardwood', "walnut")]:
    MATERIALS.setdefault(key, dict(t=t, label=label, render=render, laser=True))
    _r = costing.RATES[src]
    costing.RATES.setdefault(key, (_r[0], _r[1], _r[2], f"ESTIMATE (costing.py {src} hardwood rate, solid stock; "
                                   "set at runtime)", _r[4]))
for key, label, render in [
        ("acrylic_green_3", "Cast acrylic, opaque leaf green 3 mm (stock colour, coloured right through)",
         "paint_green_photo"),
        ("acrylic_red_3", "Cast acrylic, opaque signal red 3 mm (stock colour, coloured right through)",
         "paint_red_photo")]:
    MATERIALS.setdefault(key, dict(t=3.0, label=label, render=render, laser=True))
    costing.RATES.setdefault(key, ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm; set at "
                                   "runtime)", "ponoko"))

M6, W6, W3, GR, RD = "maple_solid_6", "walnut_solid_6", "walnut_solid_3", "acrylic_green_3", "acrylic_red_3"
tM, tP, tA = 6.4, 3.2, 3.0
GRAIN = "grain vertical (up the legs, neck and trunk)"

# ------------------------------------------------------------------ personalisation (defaults = sample order)
NAME = "MILLIE"
BORN = "14 MAY 2021"
AGE_NOW = 5                          # the bird's peg sits in this age's perch hole in the renders
AGES = list(range(1, 9))             # ages 1-8, evenly spaced (NOT a height scale)
FONT = "fraunces_medium"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
CAP = 9.5                            # house minimum for engraved serif caps / numerals (never shrunk)
NAME_CAP = 10.5                      # the name leads
PRICE = 1                            # set from growth_giraffe_cost.py (lowest whole $ with >= 52 % at batch 10)
Z0 = tM                              # base top

# ------------------------------------------------------------------ rotation helpers (Blender XYZ euler)


def _rx(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [[1, 0, 0], [0, c, -s], [0, s, c]]


def _ry(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [[c, 0, s], [0, 1, 0], [-s, 0, c]]


def _rz(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def mm3(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def mv(A, v):
    return tuple(sum(A[i][k] * v[k] for k in range(3)) for i in range(3))


def euler_m(e):
    return mm3(_rz(e[2]), mm3(_ry(e[1]), _rx(e[0])))


def m_euler(M):
    ry = -math.asin(max(-1.0, min(1.0, M[2][0])))
    rx = math.atan2(M[2][1], M[2][2])
    rz = math.atan2(M[1][0], M[0][0])
    return tuple(math.degrees(a) for a in (rx, ry, rz))


def frame_pose(F_loc, F_M, pose):
    loc = tuple(F_loc[i] + mv(F_M, pose.loc)[i] for i in range(3))
    return Pose(loc, m_euler(mm3(F_M, euler_m(pose.rot))))


XZ = (90.0, 0.0, 0.0)


def xz_local(y_front, t, z0=0.0):
    """XZ-plane part drawn in (x, z); occupies local y in [y_front, y_front + t]. Its 'top' face looks to -y."""
    return Pose((0.0, y_front + t, z0), XZ)


def flat(z0, x=0.0, y=0.0):
    return Pose((x, y, z0))


def rr(g, r):
    return g.buffer(-r, join_style="round").buffer(r, join_style="round")


def smooth(g, r):
    """Round convex AND concave corners."""
    return g.buffer(r, join_style="round").buffer(-2 * r, join_style="round").buffer(r, join_style="round")


def _stroke(pts, w=2.0):
    return LineString(pts).buffer(w / 2, cap_style="round", join_style="round")


def taper(pts, rads, n=48):
    cs = [Point(p).buffer(r, n) for p, r in zip(pts, rads)]
    return unary_union([unary_union([a, b]).convex_hull for a, b in zip(cs, cs[1:])])


def ell(c, a, b, rot=0.0):
    return affinity.translate(affinity.rotate(affinity.scale(Point(0, 0).buffer(1.0, 64), a, b), rot,
                                              origin=(0, 0)), c[0], c[1])


def _almond(c, w, h, tilt, k=0.25):
    pts = [(w / 2 * math.cos(t), h / 2 * math.sin(t) * (1.0 - k + k * math.cos(t))) for t in
           np.linspace(0, 2 * math.pi, 72)]
    return affinity.translate(affinity.rotate(Polygon(pts), tilt, origin=(0, 0)), c[0], c[1])


def big(g):
    return max(G.polys(g), key=lambda p: p.area)


SW = tM + 0.2                        # cross-slot width (6.4 stock + 0.2 fit)
PIN_D, PIN_HOLE = 3.175, 3.35        # 1/8 in brass peg / perch hole

# ================================================================== LAYOUT (world)
GIR_XY = (20.0, 8.0)                # giraffe frame origin on the base top
GIR_YAW = -75.0                      # deg; heading +x, a little toward the viewer; her RIGHT flank is the show side
TRUNK_XY = None                      # set from the muzzle: the bird's perch column stands right under her face
TRUNK_YAW = -22.0                    # its ruler face looks at the 3/4 camera
TEXT_C = (24.0, -54.0)              # centre of the two text lines


def gframe():
    return (GIR_XY[0], GIR_XY[1], Z0), _rz(GIR_YAW)


def tframe():
    if TRUNK_XY is None:                 # perch column (trunk-local x = HOLE_X + 4) right under the muzzle
        F, M = gframe()
        mx, my = to_world((F, M), X_N, -65.0)
        v = mv(_rz(TRUNK_YAW), (HOLE_X + 4.0, 0.0, 0.0))
        return (mx - v[0], my - v[1] + 4.0, Z0), _rz(TRUNK_YAW)
    return (TRUNK_XY[0], TRUNK_XY[1], Z0), _rz(TRUNK_YAW)


def to_world(frame, x, y):
    F, M = frame
    v = mv(M, (x, y, 0.0))
    return F[0] + v[0], F[1] + v[1]


def shape_to_world(frame, g):
    F, M = frame
    ang = math.degrees(math.atan2(M[1][0], M[0][0]))
    return affinity.translate(affinity.rotate(g, ang, origin=(0, 0)), F[0], F[1])


# ================================================================== GIRAFFE (local: x forward, y her LEFT, z up)
X_F, X_R, X_N = 14.0, -27.0, 34.0     # front rib, rear rib, neck cross-slot stations (local x)


def body_outline():
    """Side profile (local x, z): torso, lower neck reaching forward-up, tail with tuft."""
    torso = unary_union([ell((-7, 99), 33, 15.5, 7.0), Point(18, 102).buffer(15.5, 64),
                         Point(-33, 99).buffer(13.0, 64)])
    neck = taper([(16, 108), (24, 130), (31, 150), (36, 164)], [14.5, 11.0, 9.0, 8.5])
    tail = taper([(-42, 104), (-49, 90), (-51, 76)], [2.6, 2.3, 2.3])
    tuft = ell((-51.5, 71.5), 3.6, 6.5, -4.0)
    return smooth(unary_union([torso, neck, tail, tuft]), 1.2), tuft


def rib_outline(front):
    """Cross rib (local y = u, z): chest / hips section and two legs splayed in depth, tenons below z = 0."""
    if front:
        sec = ell((0, 97), 12.5, 17.0)
        top, knee, fet, foot = (7.5, 90), (13.5, 52), (18.0, 14), (19.5, 3.5)
        rads = [4.8, 3.7, 2.9, 3.6]
    else:
        sec = ell((0, 96), 13.5, 16.0)
        top, knee, fet, foot = (8.0, 90), (15.5, 46), (18.5, 14), (19.5, 3.5)
        rads = [5.4, 4.0, 2.9, 3.6]
    parts_, tenons, hooves = [sec], [], []
    for s in (-1, 1):
        pts = [(s * p[0], p[1]) for p in (top, knee, fet, foot)]
        parts_.append(taper(pts, rads))
        cx = s * foot[0]
        parts_.append(box(cx - 3.6, -tM, cx + 3.6, 2.0))                    # tenon (through the base)
        tenons.append((cx - 3.6, cx + 3.6))
        hooves.append(box(cx - 6, 0.0, cx + 6, 6.5))
    g = smooth(unary_union(parts_), 1.0)
    g = unary_union([g, *[box(a, -tM, b, 0.5) for a, b in tenons]])     # keep the tenons square
    hoof = unary_union(hooves).intersection(g.buffer(-0.9)).intersection(box(-99, 0.6, 99, 6.5))
    return g, tenons, hoof


def neck_outline():
    """Upper neck + head (local y = u, z). u < 0 is her RIGHT (toward the viewer): the neck rises from the cross-slot,
    arcs over to her right and the head bends down, muzzle toward the bird."""
    post = taper([(0, 150), (0, 176)], [7.4, 7.4])
    arc = taper([(0, 176), (-12, 190), (-30, 194), (-46, 186)], [7.4, 7.0, 6.6, 7.0])
    cran = Point(-52, 176).buffer(10.0, 64)
    muz = taper([(-52, 176), (-59, 161), (-63, 150)], [10.0, 7.2, 5.8])
    ear = taper([(-44, 182), (-36, 186), (-30, 189)], [3.2, 3.2, 1.3])
    oss = [taper([(-50, 184), (-45, 195)], [2.5, 2.7]), taper([(-56, 184), (-55, 196)], [2.5, 2.7])]
    g = smooth(unary_union([post, arc, cran, muz, ear, *oss]), 0.9)
    tips = unary_union([Point(-45, 195).buffer(2.7, 32), Point(-55, 196).buffer(2.7, 32)]).intersection(
        g.buffer(-0.6))
    eye = _almond((-57.2, 172.8), 6.6, 3.5, 67.0)
    lash = _stroke([(-56.0, 176.0), (-54.4, 178.4)], 0.9)
    nostril = _almond((-64.4, 154.2), 3.2, 1.7, 67.0)
    mouth = _stroke([(-61.4, 149.4), (-59.6, 153.6), (-57.4, 157.2)], 0.9)
    face = unary_union([eye, lash, nostril, mouth]).intersection(g.buffer(-0.8))
    return g, unary_union([tips, face])


def zspan(g, x):
    seg = g.intersection(LineString([(x, -100), (x, 400)]))
    b = seg.bounds
    return b[1], b[3]


def patch_windows(region, sp, seed, jit=0.25):
    rng = np.random.default_rng(seed)
    b = region.bounds
    pts = []
    for x in np.arange(b[0] - sp, b[2] + sp, sp):
        for j, z in enumerate(np.arange(b[1] - sp, b[3] + sp, sp * 0.87)):
            p = (x + (sp / 2 if j % 2 else 0.0) + rng.uniform(-jit, jit) * sp, z + rng.uniform(-jit, jit) * sp)
            pts.append(p)
    vd = voronoi_diagram(MultiPoint(pts), envelope=box(b[0] - 3 * sp, b[1] - 3 * sp, b[2] + 3 * sp, b[3] + 3 * sp))
    out = []
    for c in vd.geoms:
        w = rr(c.buffer(-1.35, join_style="round"), 1.6).intersection(region)
        w = rr(w, 1.6) if not w.is_empty else w
        for p in G.polys(w):
            if p.area >= 22.0 and p.buffer(-1.6).area > 0:
                out.append(p)
    return out


def giraffe_parts():
    from export import min_web
    F, M = gframe()
    parts, info = [], {}
    body, tuft = body_outline()
    ribs = {k: rib_outline(k == "front") for k in ("front", "rear")}
    neck, neck_eng = neck_outline()

    # ---- half-lap cross slots: body on the ribs (body slotted from below), neck piece on the body (body from above)
    slot_cuts_body, joints = [], {}
    for k, xs in (("front", X_F), ("rear", X_R)):
        p0, _ = zspan(body, xs)
        _, r1 = zspan(ribs[k][0], 0.0)
        assert r1 > p0 + 12.0, f"{k} rib overlaps the body by only {r1 - p0:.1f} mm"
        zm = (p0 + r1) / 2
        joints[k] = (p0, r1, zm)
        slot_cuts_body.append(box(xs - SW / 2, -100, xs + SW / 2, zm))
        g, ten, hoof = ribs[k]
        ribs[k] = (g.difference(box(-SW / 2, zm, SW / 2, 999)), ten, hoof)
    _, p1 = zspan(body, X_N)
    u0, _ = zspan(neck, 0.0)
    assert p1 > u0 + 12.0, f"neck piece overlaps the lower neck by only {p1 - u0:.1f} mm"
    zn = (u0 + p1) / 2
    joints["neck"] = (u0, p1, zn)
    slot_cuts_body.append(box(X_N - SW / 2, zn, X_N + SW / 2, 999))
    neck = neck.difference(box(-SW / 2, -100, SW / 2, zn))
    body = body.difference(unary_union(slot_cuts_body))

    # ---- patch windows: whole on the show side (her right, local -y), walnut panel on the far face
    keep_out = unary_union([box(X_F - 9, 0, X_F + 9, joints["front"][2] + 6),
                            box(X_R - 9, 0, X_R + 9, joints["rear"][2] + 6),
                            box(X_N - 10, zn - 8, 999, 999), Point(-51, 74).buffer(16)])
    regB = body.buffer(-4.0).difference(keep_out)
    regB = big(regB.difference(box(-999, -99, -44, 999)))
    winB = patch_windows(regB, 15.5, 7)
    body_cut = body.difference(unary_union(winB))
    panelB = rr(unary_union(winB).buffer(3.6).intersection(body.buffer(-1.6)).difference(
        unary_union([b.buffer(2.0) for b in slot_cuts_body])), 1.5)
    panelB = big(panelB)
    regN = neck.buffer(-3.4).intersection(box(-44, 179, -6, 999))
    winN = patch_windows(big(regN), 9.5, 3, 0.18) if not regN.is_empty else []
    neck_cut = neck.difference(unary_union(winN)) if winN else neck
    panelN = big(rr(unary_union(winN).buffer(3.0).intersection(neck.buffer(-1.4)), 1.2)) if winN else None

    # engraved details on the body show face: tail tuft hatching
    tuft_eng = unary_union([_stroke([(-53.5 + 1.6 * i, 67.0), (-52.5 + 1.2 * i, 75.0)], 0.8) for i in range(3)])
    tuft_eng = tuft_eng.intersection(body_cut.buffer(-0.7))

    # ---- poses
    rib_frame = lambda xs: ((F[0] + mv(M, (xs, 0, 0))[0], F[1] + mv(M, (xs, 0, 0))[1], Z0), mm3(M, _rz(90.0)))  # noqa
    # body: show face (top) to local -y; walnut panel behind it (+y)
    parts.append(Part("gir_body", M6, body_cut, engrave=tuft_eng, engrave_face="top",
                      poses=[frame_pose(F, M, xz_local(-tM / 2, tM))],
                      note=f"Giraffe body side profile (torso, lower neck, tail), solid maple 6.4, {GRAIN}: "
                           f"{len(winB)} patch windows cut through; half-lap slots for the two ribs (from below) and "
                           f"the neck piece (from above); tail tuft engraved; edges sanded round."))
    parts.append(Part("gir_panel_body", W3, panelB, poses=[frame_pose(F, M, xz_local(tM / 2, tP))],
                      note="Walnut patch panel, solid walnut 3.2, glued on the body's far face behind the windows: the "
                           "walnut shows through as the giraffe's patches. Edges sanded."))
    for k, xs in (("front", X_F), ("rear", X_R)):
        g, ten, hoof = ribs[k]
        rf = rib_frame(xs)
        parts.append(Part(f"gir_rib_{k}", M6, g, engrave=hoof, engrave_face="top",
                          poses=[frame_pose(rf[0], rf[1], xz_local(-tM / 2, tM))],
                          note=f"{'Chest' if k == 'front' else 'Hip'} cross-rib with the {k} legs splayed in depth, "
                               f"solid maple 6.4, {GRAIN}: half-lap slot from the top onto the body; hooves engraved "
                               f"dark; two 7.2 x 6.4 tenons pass through the base (flush underneath)."))
    nf = rib_frame(X_N)
    parts.append(Part("gir_neck", M6, neck_cut, engrave=neck_eng, engrave_face="top",
                      poses=[frame_pose(nf[0], nf[1], xz_local(-tM / 2, tM))],
                      note=f"Upper neck and head, solid maple 6.4, {GRAIN}; stands across the body plane on a half-lap "
                           f"slot (from below) so the neck turns toward the viewer and the head bends down to the "
                           f"bird. Engraved: almond eye with one lash flick, nostril, soft closed mouth line, ossicone "
                           f"tips. {len(winN)} patch windows."))
    if panelN is not None:
        parts.append(Part("gir_panel_neck", W3, panelN, poses=[frame_pose(nf[0], nf[1], xz_local(tM / 2, tP))],
                          note="Walnut patch panel for the neck windows, solid walnut 3.2, glued on the neck "
                               "piece's back face."))

    # ---- footprints for the base (world)
    tenons = []
    for k, xs in (("front", X_F), ("rear", X_R)):
        for a, b in ribs[k][1]:
            r = box(xs - tM / 2, a, xs + tM / 2, b).buffer(0.15, join_style="mitre")
            tenons.append(shape_to_world((F, M), r))
    head_loc = (X_N, -65.0, 145.0)
    hw = to_world((F, M), head_loc[0], head_loc[1])
    info.update(head_low=Z0 + neck.intersection(box(-999, 0, -45, 999)).bounds[1], tenons=tenons, joints=joints, n_win=(len(winB), len(winN)), muzzle_world=(hw[0], hw[1], Z0 + head_loc[2]),
                footprint=unary_union([shape_to_world((F, M), box(-55, -22, 60, 22))]))
    for p in parts:
        assert min_web(p.shape) >= 2.0, f"GATE 3: {p.name} min web {min_web(p.shape):.2f}"
    return parts, info


# ================================================================== TRUNK + RULER (trunk local: x along the face, z up)
Z_AGE1, DZ_AGE = 38.0, 11.0          # evenly spaced by AGE (not height)
BL_X0, BL_X1 = -14.0, 11.6           # maple blaze (ruler) across the trunk face
HOLE_X = 7.0
TICK_W = 1.6
BIRD_GAP = 2.5                       # bird body stands this far off the trunk face on its peg
PEG_L = 11.0                         # 2.5 gap + 3.2 through the bird body + 5.3 into the perch hole


def trunk_outline():
    zs = [-tM, 6, 30, 70, 110, 128]
    cx = [0.0, 0.0, 0.0, 0.3, 0.0, -0.3]
    hw = [12.0, 20.5, 17.6, 17.6, 17.4, 17.0]
    left = [(c - w, z) for c, w, z in zip(cx, hw, zs)]
    right = [(c + w, z) for c, w, z in zip(cx, hw, zs)][::-1]
    trunk = Polygon(left + right)
    fork = taper([(-5, 124), (-14, 136), (-22, 141)], [7.0, 4.6, 3.4])
    g = smooth(unary_union([trunk, fork]), 1.5)
    g = g.difference(box(-99, -tM - 1, -9.0, 0.0)).difference(box(9.0, -tM - 1, 99, 0.0))  # 18 mm tenon, shoulders
    return g


def ruler():
    blaze = rr(box(BL_X0, Z_AGE1 - 8.5, BL_X1, Z_AGE1 + 7 * DZ_AGE + 8.5), 3.0)
    ticks, nums, holes, hc = [], [], [], {}
    for i, age in enumerate(AGES):
        z = Z_AGE1 + i * DZ_AGE
        n = G.text(str(age), FONT, CAP, 0.0, 0.0, "left")
        nb = n.bounds
        n = affinity.translate(n, BL_X0 + 1.6 - nb[0], z - (nb[1] + nb[3]) / 2)
        x_t0 = n.bounds[2] + 1.4
        holes.append(Point(HOLE_X, z).buffer(PIN_HOLE / 2, 32))
        hc[age] = (HOLE_X, z)
        t = box(x_t0, z - TICK_W / 2, HOLE_X - PIN_HOLE / 2 + 0.2, z + TICK_W / 2).difference(holes[-1])
        assert t.bounds[2] - t.bounds[0] >= 8.0, f"age {age} tick only {t.bounds[2] - t.bounds[0]:.1f} mm"
        ticks.append(t)
        nums.append(n)
    eng = unary_union(ticks + nums)
    assert eng.within(blaze.buffer(-1.0)), "ruler marks leave the blaze"
    return blaze, eng, unary_union(holes), hc


BIRD_TILT = 14.0                     # deg: the bird leans its head toward the giraffe's muzzle
BIRD_K = 1.15                        # oxpecker scale (about 56 mm beak to tail)


def bird_shapes(hx, hz):
    """Slim red-billed oxpecker clinging upright to the trunk face, beak up toward the giraffe. Drawn facing +x with
    the peg at the origin, then mirrored + rotated so the head points up and the body sits right of the peg."""
    body = unary_union([ell((0.5, 0.0), 11.0, 4.7, 4.0), Point(10.5, 2.0).buffer(4.3, 48)])
    tail = taper([(-8.0, -0.4), (-18.0, -2.4), (-27.0, -3.6)], [3.0, 2.3, 2.2])
    notch = Polygon([(-29.5, -3.6), (-26.4, -3.3), (-29.5, -2.4)])
    beak = rr(Polygon([(12.2, 3.6), (14.0, 4.1), (21.0, 2.1), (21.4, 1.4), (14.0, 0.1), (12.2, 0.4)]), 0.6)
    beak = beak.union(Point(20.6, 1.75).buffer(1.05, 24))
    g = smooth(unary_union([body, tail]), 0.6).difference(notch)
    g = unary_union([g, beak])
    wing = rr(unary_union([ell((-1.5, 0.3), 9.6, 3.9, 5.0), taper([(-6, 0.3), (-13, -1.0)], [3.0, 1.6])]), 0.8)
    feathers = unary_union([_stroke([(-3.0 - 3.0 * i, 1.8), (-6.5 - 2.4 * i, -1.4)], 0.8) for i in range(3)])
    feathers = feathers.intersection(wing.buffer(-0.8))
    eye = _almond((11.6, 3.0), 2.6, 1.7, 8.0)

    def tf(x):
        x = affinity.scale(x, -BIRD_K, BIRD_K, origin=(0, 0))
        x = affinity.rotate(x, -90.0 + BIRD_TILT, origin=(0, 0))
        return affinity.translate(x, hx, hz)
    g, wing, feathers, eye, beak = map(tf, (g, wing, feathers, eye, beak))
    hole = Point(hx, hz).buffer(PIN_HOLE / 2, 24)
    assert g.buffer(-2.0).contains(hole), "bird body does not hold its peg hole with 2 mm of wood"
    assert wing.buffer(-1.4).contains(hole), "wing does not cap the peg hole"
    body_cut = big(g.difference(beak).difference(hole))
    return body_cut, wing, beak, dict(feathers=feathers, eye=eye.intersection(body_cut.buffer(-0.5)))


def trunk_parts():
    from export import min_web
    F, M = tframe()
    parts, comps = [], []
    tr = trunk_outline()
    blaze, eng, holes, hc = ruler()
    assert blaze.within(tr.buffer(-3.0)), "blaze closer than 3 mm to the bark edge"
    bark = unary_union([_stroke([(x, 4 + 3 * k), (x + 1.2 * math.sin(k), 30 + 6 * k)], 0.8)
                        for k, x in enumerate((-15.0, -11.5, 14.0, 11.5, -6.0, 4.0))])
    bark = bark.union(unary_union([_stroke([(x, 110 + k), (x + 1.0, 128)], 0.8) for k, x in enumerate((-13, 12.5))]))
    bark = bark.intersection(tr.buffer(-1.5)).difference(blaze.buffer(1.5))
    parts.append(Part("trunk", W6, tr.difference(blaze), engrave=bark, engrave_face="top",
                      poses=[frame_pose(F, M, xz_local(-tM / 2, tM))],
                      note=f"Acacia trunk, solid walnut 6.4, {GRAIN}, forked crown; the maple ruler blaze is inlaid "
                           f"flush (puzzle fit, edge glued); 18 x 6.4 tenon through the base; bark lines engraved."))
    parts.append(Part("trunk_ruler", M6, blaze.difference(holes), engrave=eng, engrave_face="top",
                      poses=[frame_pose(F, M, xz_local(-tM / 2, tM))],
                      note=f"Ruler blaze, solid maple 6.4 inlaid flush in the trunk, {GRAIN}: eight level ruler lines "
                           f"(ages 1-8, every numeral {CAP} mm caps) each running into its 1/8 in perch hole (cut "
                           f"through). Evenly spaced by age: not a height scale."))
    hx, hz = hc[AGE_NOW]
    bird, wing, beak, bi = bird_shapes(hx, hz)
    yb = -tM / 2 - BIRD_GAP - tP
    parts.append(Part("bird_body", W3, bird, engrave=bi["eye"], engrave_face="top",
                      poses=[frame_pose(F, M, xz_local(yb, tP))],
                      note="Oxpecker body, solid walnut 3.2, slim with a long forked tail; the red beak is inlaid in "
                           "it; eye engraved (no ring); through hole for the brass peg, capped by the wing."))
    parts.append(Part("bird_beak", RD, beak, poses=[frame_pose(F, M, xz_local(yb + 0.1, tA))],
                      note="Oxpecker's red beak, red cast acrylic 3 mm (stock colour), inlaid in the bird body "
                           "(puzzle fit, CA glued)."))
    parts.append(Part("bird_wing", W3, wing, engrave=bi["feathers"], engrave_face="top",
                      poses=[frame_pose(F, M, xz_local(yb - tP, tP))],
                      note="Oxpecker wing, solid walnut 3.2 onlay with engraved feather lines; glued on, capping the "
                           "peg."))
    comps.append(Component("bird_peg", "cyl", (PIN_D / 2, PEG_L), "brass",
                           [frame_pose(F, M, Pose((hx, yb, hz), (-90.0, 0.0, 0.0)))],
                           note=f"1/8 in brass peg {PEG_L:.0f} mm glued through the bird body: {BIRD_GAP} mm shows, "
                                f"5.3 mm slides into the perch hole of the current age."))
    for p in parts:
        assert min_web(p.shape) >= 2.0, f"GATE 3: {p.name} min web {min_web(p.shape):.2f}"
    tenon = shape_to_world((F, M), box(-9.0, -tM / 2, 9.0, tM / 2).buffer(0.15, join_style="mitre"))
    bird_fp = shape_to_world((F, M), box(-12, -tM / 2 - 9, 22, tM / 2))
    root = shape_to_world((F, M), box(-21.0, -tM / 2, 21.0, tM / 2))
    return parts, comps, dict(tenon=tenon, holes=hc, footprint=bird_fp, root=root,
                              blaze_top=Z0 + Z_AGE1 + 7 * DZ_AGE + 8.5)


# ================================================================== GRASS TUFTS + BASE
TUFTS = [  # (world x, y, yaw, seed, n blades, height scale)
    (-18.0, -20.0, 25.0, 1, 4, 1.0),
    (16.0, 18.0, 20.0, 2, 3, 0.85),
    (56.0, 10.0, -40.0, 3, 4, 0.9),
    (-30.0, 30.0, -15.0, 4, 3, 1.0),
]


def tuft_shape(seed, n, k):
    rng = np.random.default_rng(seed + 10)
    tab = box(-6.0, -tM + 0.4, 6.0, 0.6)
    blades = []
    for i in range(n):
        a = (i - (n - 1) / 2) * 15.0 + rng.uniform(-5, 5)
        h = rng.uniform(16.0, 36.0) * k
        x0 = (i - (n - 1) / 2) * 2.6
        tip = (x0 + h * math.sin(math.radians(a)) + rng.uniform(-3, 3), h)
        mid = (x0 + 0.45 * (tip[0] - x0) - 0.5 * math.copysign(2.0, a + 1e-6), h * 0.5)
        blades.append(taper([(x0, -1.0), mid, tip], [1.9, 1.5, 1.2]))
    g = smooth(unary_union([tab, *blades]), 0.5)
    g = g.buffer(-1.0, join_style="round").buffer(1.0, join_style="round")
    return big(g)


def grass_parts():
    parts, slots = [], []
    for i, (x, y, yaw, seed, n, k) in enumerate(TUFTS):
        g = tuft_shape(seed, n, k)
        fr = ((x, y, Z0), _rz(yaw))
        parts.append(Part(f"tuft_{i + 1}", GR, g, poses=[frame_pose(fr[0], fr[1], xz_local(-tA / 2, tA))],
                          note=f"Grass tuft {i + 1}: {n} blades 16-36 mm, green cast acrylic 3 mm, coloured right "
                               f"through, NOT engraved; its 12 mm foot tab sits wholly in a base slot."))
        slots.append(shape_to_world(fr, box(-6.1, -(tA + 0.15) / 2, 6.1, (tA + 0.15) / 2)))
    return parts, slots


def text_geoms():
    n = G.text(NAME.upper(), FONT, NAME_CAP, 0.0, 0.0, "center", 0.45)
    d = G.text(BORN.upper(), FONT, CAP, 0.0, 0.0, "center", 0.2)
    gap = 5.0
    nb, db = n.bounds, d.bounds
    h = NAME_CAP + gap + CAP
    y_top = TEXT_C[1] + h / 2
    n = affinity.translate(n, TEXT_C[0] - (nb[0] + nb[2]) / 2, y_top - nb[3])
    d = affinity.translate(d, TEXT_C[0] - (db[0] + db[2]) / 2, y_top - NAME_CAP - gap - db[3])
    return n, d


def base_parts(stand_fp, holes_):
    n, d = text_geoms()
    txt = unary_union([n, d])
    feats = unary_union([*stand_fp, txt.envelope.buffer(1.5)])
    outline = feats.convex_hull.buffer(-16.0, join_style="round").buffer(22.5, join_style="round")
    outline = unary_union([outline, txt.envelope.buffer(8.0, join_style="round")]).convex_hull
    outline = outline.buffer(-8.0, join_style="round").buffer(8.0, join_style="round")
    assert txt.within(outline.buffer(-6.0)), "text closer than 6 mm to the base edge"
    g = outline.difference(unary_union(holes_))
    part = Part("base", M6, g, engrave=txt, engrave_face="top", poses=[flat(0.0)],
                note=f"Base, solid maple 6.4, edge rounded: '{NAME}' ({NAME_CAP} mm caps) over '{BORN}' ({CAP} mm "
                     f"caps) engraved at the front; through slots for the four leg tenons, the trunk tenon and the "
                     f"four grass tufts; 4 felt pads underneath.")
    return part, dict(name=n, line=d, outline=outline)


# ================================================================== ASSEMBLY
def build():
    gp, ginfo = giraffe_parts()
    tp, tc, tinfo = trunk_parts()
    grp, gslots = grass_parts()
    b8 = bird_shapes(*tinfo["holes"][8])[0]
    top8 = Z0 + b8.bounds[3]
    assert top8 < ginfo["head_low"] - 1.0, f"age-8 bird ({top8:.1f}) would hit the muzzle ({ginfo['head_low']:.1f})"
    ginfo["nose_to_beak_8"] = ginfo["head_low"] - top8
    stand = [*ginfo["tenons"], tinfo["tenon"], tinfo["footprint"], *gslots,
             *[s.buffer(4.0) for s in gslots]]
    bp, binfo = base_parts(stand, ginfo["tenons"] + [tinfo["tenon"]] + gslots)
    txt = unary_union([binfo["name"], binfo["line"]])
    # rule 30: every standing piece >= 15 mm from the text
    standing = unary_union(ginfo["tenons"] + [tinfo["root"]] + gslots)
    d_txt = standing.distance(txt)
    assert d_txt >= 15.0, f"standing pieces only {d_txt:.1f} mm from the text (rule 30)"
    parts = [bp] + gp + tp + grp
    from export import min_web
    for p in parts:                                   # gate line 3 (hard): no part or bridge under 2.0 mm
        w = min_web(p.shape)
        assert w >= 2.0, f"GATE 3: {p.name} min web {w:.2f} mm < 2.0"
    return parts, tc, dict(text={"base": txt}, giraffe=ginfo, trunk=tinfo, base=binfo, text_clear=d_txt)


# ------------------------------------------------------------------ costing (runtime EXTRAS; costing.py untouched)
EXTRAS_COST = 7.0
EXTRAS = (EXTRAS_COST, f"1/8 in brass peg {PEG_L:.0f} mm (the bird's perch), wood glue 10 ml, CA 3 g, hardwax oil "
                       "5 ml, sanding share, 4 felt pads, 170 x 140 x 230 box + foam (ships assembled), card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def text_lines():
    return [(NAME.upper(), NAME_CAP, "base"), (BORN.upper(), CAP, "base")]


ASSEMBLY_STEPS = [
    (4, "Prep: peel and sort the parts; dry-fit the three cross-slots and the trunk blaze."),
    (8, "Blaze + bird: edge-glue the maple ruler blaze into the trunk and the red beak into the bird body (flat waxed "
        "caul, weight 20 min); rub both flush on 120 grit."),
    (5, "Panels: glue the walnut patch panels on the far faces of the body and the neck piece (self-locating on "
        "their windows)."),
    (14, "Sand: round every exposed edge of the body, ribs, neck piece, trunk and bird to 1 mm, 120 -> 180 -> 220; "
         "leave the slot walls and tenons square."),
    (10, "Finish: hardwax oil on all wood, wipe off after 10 min."),
    (10, "Giraffe: glue the two ribs' tenons through the base (flush underneath), drop the body onto the rib slots, "
         "then the neck piece onto the body slot; check square, set 30 min (cure)."),
    (4, "Trunk + grass: glue the trunk tenon through the base; press the four tufts into their slots (CA dot)."),
    (4, "Bird: glue the brass peg through the bird body, then the wing over it; set the bird on the current age."),
    (6, "QC + pack: name / date spelling, slots tight, the peg fits every perch hole; felt pads; foam box, ships "
        "assembled."),
]
ASSEMBLY_MIN = sum(m for m, _ in ASSEMBLY_STEPS)
ASSEMBLY = [f"({m} min) {t}" for m, t in ASSEMBLY_STEPS]


@product
def growth_giraffe():
    parts, comps, info = build()
    n_pieces = sum(p.qty for p in parts)
    summary = ("Growth Giraffe: a solid maple giraffe (cross-slotted body, splayed legs and a neck that turns toward "
               "you, walnut patches showing through her coat) bends her head right down to a little red-billed "
               "oxpecker clinging to a walnut acacia trunk. The trunk's maple ruler blaze carries the growth marks, "
               "ages 1-8 (by age, not height); the bird's brass peg moves up one perch hole every birthday until it "
               "is nose to beak with her. Green acrylic grass tufts; name and birth date engraved on the maple base.")
    return Product(
        SLUG, "Growth Giraffe", PRICE, "kids", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=[f"1/8 in brass peg {PEG_L:.0f} mm (the bird's perch)", "4 felt pads"],
        assembly=ASSEMBLY,
        sample_text=f"{NAME} / {BORN} (maple base)",
        personalization=f"Child's name ({NAME_CAP} mm caps) and birth date ({CAP} mm caps) engraved on the maple "
                        f"base; the bird is set at the child's current age. See personalization.json.",
        process_notes=f"{len(parts)} distinct parts, {n_pieces} pieces + 1 brass peg. Assembly: "
                      f"{len(ASSEMBLY_STEPS)} numbered steps, {ASSEMBLY_MIN} min hands-on (ESTIMATE; labour "
                      f"ASSUMPTION $20/h = ${ASSEMBLY_MIN / 3:.2f}). Ships assembled. Growth marks are by age, evenly "
                      f"spaced: not a height scale.")


if __name__ == "__main__":
    parts, comps, info = build()
    gi, ti = info["giraffe"], info["trunk"]
    print(len(parts), "parts; windows body/neck", gi["n_win"], "joints", {k: [round(v, 1) for v in j]
                                                                         for k, j in gi["joints"].items()})
    print("muzzle world", [round(v, 1) for v in gi["muzzle_world"]], "trunk blaze top z", round(ti["blaze_top"], 1),
          "age-8 hole z", round(Z0 + Z_AGE1 + 7 * DZ_AGE, 1), "text clearance", round(info["text_clear"], 1),
          "age-8 beak-to-muzzle gap", round(gi["nose_to_beak_8"], 1))
    b = info["base"]["outline"].bounds
    print("base", round(b[2] - b[0], 1), "x", round(b[3] - b[1], 1), "bounds", [round(v, 1) for v in b])
    from export import min_web
    for p in parts:
        w = min_web(p.shape)
        bb = p.shape.bounds
        print(f"  {p.name:18} {p.material:16} web {w:4.1f}  {bb[2] - bb[0]:6.1f} x {bb[3] - bb[1]:6.1f}"
              f"  area {p.shape.area:7.0f}")
