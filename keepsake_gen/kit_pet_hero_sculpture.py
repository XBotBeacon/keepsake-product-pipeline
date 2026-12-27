"""pet-hero-sculpture (REBUILD_PLAN.md family 6 "Pets and animals"; merges adoption-bell-board, dog-sport-title-board,
pet-of-the-month-frame, rabbit-show-wood-rosette and dog-memorial-collar-frame, none of which is touched).

THE PIECE: a sculpted sitting dog, head up and cocked, on a stepped walnut / maple base with a walnut winner's
podium under him. Beside him a bent brass crook rises from the base, and his blue acrylic show rosette hangs from its
tip (pleated two-layer ring, ribbon tails, brushed-gold centre with an engraved paw). The pet's name is on a
brushed-gold band on the plinth's front edge; the title + year line is engraved in the maple step's front margin.

  * Memorial option: the rosette is left off and the pet's REAL collar hangs on the same brass crook (customer's own,
    not included); the title line reads e.g. "FOREVER LOVED 2012-2026".
  * Other species: the figure is a smooth implicit body (smooth-union of ellipsoids / round cones, dog_sdf) sliced
    into the layer stack, so a cat, rabbit or horse bust swaps in by changing the primitive table (PRIMS); the base,
    crook, rosette and personalisation stay the same.

WORLD: X right, Y back (viewer at -Y), Z up, mm. Desk at z = 0.

Real volume: the dog is a CONTOUR-SLICE STACK across his width: nine 6.4 mm solid-hardwood layers, each cut to the
body's section at its mid-plane (smooth contoured slices, not discs), glued on two hidden brass pins and hand-sanded
after glue-up so every layer edge is rounded over toward its neighbour (a costed labour step). The centre layer is
solid maple (the blaze down the face, chest and back); the outer layers are walnut. Ears are separate walnut flaps;
eyes, brows, nose and mouth are engraved on the layer faces where they show.

Buildability:
  * every colour is through-coloured stock (solid walnut, solid maple, blue cast acrylic, anodised gold aluminium,
    brass rod) or engraving; no paint, stain or print;
  * walnut and maple are SOLID hardwood (no ply core on any edge);
  * every part >= 2 mm wide (min_web checked in __main__).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from contourpy import contour_generator  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
import shapely  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402  (READ ONLY: runtime rates below live in this process only)
import geom as G  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "pet-hero-sculpture"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
for key, src, t, label, render in [
        ("walnut_solid_6", "walnut_6", 6.4, 'Solid black walnut 1/4" (6.4 mm), planed hardwood', "walnut"),
        ("maple_solid_6", "maple_6", 6.4, 'Solid hard maple 1/4" (6.4 mm), planed hardwood', "maple")]:
    MATERIALS.setdefault(key, dict(t=t, label=label, render=render, laser=True))
    _r = costing.RATES[src]
    costing.RATES.setdefault(key, (_r[0], _r[1], _r[2], f"ESTIMATE (costing.py {src} hardwood rate, solid stock; "
                                   "set at runtime)", _r[4]))
MATERIALS.setdefault("acrylic_blue_3", dict(
    t=3.0, label="Cast acrylic, opaque royal blue 3 mm (stock colour, coloured right through)",
    render="paint_blue_photo", laser=True))
costing.RATES.setdefault("acrylic_blue_3", ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm; "
                                            "set at runtime)", "ponoko"))

W6, M6, BL, GOLD = "walnut_solid_6", "maple_solid_6", "acrylic_blue_3", "anod_gold_0_5"
tW, tA, tG = 6.4, 3.0, 0.5

# ------------------------------------------------------------------ personalisation (defaults = sample order)
NAME = "BISCUIT"
TITLE = "BEST IN SHOW"
YEAR = "2026"
FONT = "fraunces_medium"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
CAP = 9.5                            # house minimum for engraved serif caps (never shrunk)
NAME_FMT = "{N}"
LINE_FMT = "{T}  {Y}"
PRICE = 275                          # from pet_hero_sculpture_cost.py (lowest whole $ with >= 52 % at batch 10)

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
    """Pose given in a piece's local frame -> world pose (frame origin F_loc, rotation matrix F_M)."""
    loc = tuple(F_loc[i] + mv(F_M, pose.loc)[i] for i in range(3))
    return Pose(loc, m_euler(mm3(F_M, euler_m(pose.rot))))


XZ = (90.0, 0.0, 0.0)


def xz_local(y_front, t, z0=0.0):
    """XZ-plane part drawn in (x, z); occupies local y in [y_front, y_front + t]."""
    return Pose((0.0, y_front + t, z0), XZ)


def flat(z0, x=0.0, y=0.0):
    return Pose((x, y, z0))


def rr(g, r):
    return g.buffer(-r, join_style="round").buffer(r, join_style="round")


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


# ================================================================== THE DOG: implicit body -> contour slices
# Dog local frame: x forward (nose), y to the dog's LEFT, z up; paws on z = 0.
# Primitive table (labrador-type sitting dog, head top ~140 mm). Kinds:
#   ("ell", centre, radii)               ellipsoid
#   ("cap", a, b, ra, rb, ysc)           round cone a -> b, radii ra -> rb, y squashed by ysc (1 = round)
# Group "head" primitives are posed by the head rotation (cock + lift) about HEAD_PIVOT.
PRIMS = [
    # hindquarters
    ("body", "ell", (-24.0, 14.0, 26.0), (26.0, 13.0, 25.0)),
    ("body", "ell", (-24.0, -14.0, 26.0), (26.0, 13.0, 25.0)),
    ("body", "cap", (-38.0, 16.5, 10.0), (-4.0, 17.0, 4.6), 6.4, 5.0, 1.0),
    ("body", "cap", (-38.0, -16.5, 10.0), (-4.0, -17.0, 4.6), 6.4, 5.0, 1.0),
    ("body", "ell", (4.0, 17.0, 4.6), (12.0, 6.6, 4.6)),
    ("body", "ell", (4.0, -17.0, 4.6), (12.0, 6.6, 4.6)),
    # torso, chest
    ("body", "cap", (-22.0, 0.0, 32.0), (3.0, 0.0, 75.0), 24.0, 20.0, 0.92),
    ("body", "ell", (11.0, 0.0, 62.0), (15.0, 18.0, 22.0)),
    # front legs + paws
    ("body", "cap", (9.0, 10.5, 58.0), (16.0, 10.5, 6.0), 7.6, 6.0, 1.0),
    ("body", "cap", (9.0, -10.5, 58.0), (16.0, -10.5, 6.0), 7.6, 6.0, 1.0),
    ("body", "ell", (21.0, 10.5, 4.6), (10.0, 6.6, 4.6)),
    ("body", "ell", (21.0, -10.5, 4.6), (10.0, 6.6, 4.6)),
    # neck
    ("head", "cap", (3.0, 0.0, 76.0), (12.0, 0.0, 104.0), 15.5, 13.5, 0.95),
    # head
    ("head", "ell", (14.0, 0.0, 116.0), (18.5, 16.0, 16.0)),
    ("head", "ell", (24.0, 0.0, 106.0), (14.0, 15.0, 11.0)),
    ("head", "cap", (28.0, 0.0, 106.5), (49.0, 0.0, 104.0), 9.4, 8.2, 1.0),
    ("head", "cap", (26.0, 0.0, 99.5), (44.0, 0.0, 98.5), 6.2, 5.0, 1.0),
    ("head", "ell", (50.5, 0.0, 105.5), (5.0, 6.0, 4.6)),
    # tail, curled forward along the ground on the dog's left
    ("body", "cap", (-46.0, 4.0, 7.0), (-38.0, 17.0, 5.0), 5.4, 5.0, 1.0),
    ("body", "cap", (-38.0, 17.0, 5.0), (-14.0, 21.5, 4.4), 5.0, 4.0, 1.0),
]
HEAD_PIVOT = (8.0, 0.0, 86.0)
HEAD_COCK, HEAD_LIFT = -6.0, 7.0      # deg: head tilted (top toward his left, the classic cock), chin lifted
K_SMOOTH = 7.0                        # smooth-union blend radius (mm)


def _head_inv():
    """Inverse head rotation (world-local -> head frame)."""
    R = mm3(_rx(HEAD_COCK), _ry(-HEAD_LIFT))
    return [[R[j][i] for j in range(3)] for i in range(3)]


def _prim_sdf(kind, X, Y, Z, args):
    if kind == "ell":
        (cx, cy, cz), (a, b, c) = args
        q = np.sqrt(((X - cx) / a) ** 2 + ((Y - cy) / b) ** 2 + ((Z - cz) / c) ** 2)
        return (q - 1.0) * min(a, b, c)
    (ax, ay, az), (bx, by, bz), ra, rb, ysc = args
    ux, uy, uz = bx - ax, by - ay, bz - az
    L2 = ux * ux + uy * uy + uz * uz
    px, py, pz = X - ax, Y - ay, Z - az
    t = np.clip((px * ux + py * uy + pz * uz) / L2, 0.0, 1.0)
    dx, dy, dz = px - t * ux, (py - t * uy) / ysc, pz - t * uz
    return np.sqrt(dx * dx + dy * dy + dz * dz) - (ra + (rb - ra) * t)


def _smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h - k * h * (1 - h)


DOG_SCALE = (1.2, 1.07, 1.2)          # x, y, z scale of the primitive table (finished head top ~158 mm)


def dog_sdf(X, Y, Z):
    sx, sy, sz = DOG_SCALE
    X, Y, Z = X / sx, Y / sy, Z / sz
    return _dog_sdf_unit(X, Y, Z) * min(DOG_SCALE)


def _dog_sdf_unit(X, Y, Z):
    Hi = _head_inv()
    px, py, pz = X - HEAD_PIVOT[0], Y - HEAD_PIVOT[1], Z - HEAD_PIVOT[2]
    HX = Hi[0][0] * px + Hi[0][1] * py + Hi[0][2] * pz + HEAD_PIVOT[0]
    HY = Hi[1][0] * px + Hi[1][1] * py + Hi[1][2] * pz + HEAD_PIVOT[1]
    HZ = Hi[2][0] * px + Hi[2][1] * py + Hi[2][2] * pz + HEAD_PIVOT[2]
    d = None
    for grp, kind, *args in PRIMS:
        a = _prim_sdf(kind, HX, HY, HZ, args) if grp == "head" else _prim_sdf(kind, X, Y, Z, args)
        d = a if d is None else _smin(d, a, K_SMOOTH)
    return np.maximum(d, -Z)                       # flat underside on the podium


def head_pt(p):
    """Head-frame point -> dog-local point (applies the head rotation)."""
    R = mm3(_rx(HEAD_COCK), _ry(-HEAD_LIFT))
    q = mv(R, tuple(p[i] - HEAD_PIVOT[i] for i in range(3)))
    return tuple((q[i] + HEAD_PIVOT[i]) * DOG_SCALE[i] for i in range(3))


N_LAYERS = 9
LAYER_Y = [(k - N_LAYERS // 2) * tW for k in range(N_LAYERS)]      # layer mid-planes: -25.6 ... 25.6
GRID = 0.5


def section(y, xr=(-80.0, 80.0), zr=(-1.0, 175.0)):
    """Body section in the plane local y = const, as a shapely (multi)polygon in (x, z)."""
    xs = np.arange(xr[0], xr[1] + GRID, GRID)
    zs = np.arange(zr[0], zr[1] + GRID, GRID)
    Xg, Zg = np.meshgrid(xs, zs)
    D = dog_sdf(Xg, np.full(Xg.shape, y), Zg)
    gen = contour_generator(xs, zs, D, name="serial", fill_type="OuterOffset")
    polys = []
    for pts, offs in zip(*gen.filled(-1e9, 0.0)):
        rings = [pts[offs[i]:offs[i + 1]] for i in range(len(offs) - 1)]
        if len(rings[0]) < 4:
            continue
        polys.append(Polygon(rings[0], [r for r in rings[1:] if len(r) >= 4]))
    g = unary_union(polys).buffer(0)
    g = g.intersection(box(-999, 0.0, 999, 999))   # paws stand on z = 0
    return g.simplify(0.08)


def dog_layers():
    out = []
    for k, y in enumerate(LAYER_Y):
        g = section(y)
        g = unary_union([p for p in G.polys(g) if p.area > 150.0])   # drop crumbs (a tail-tip sliver)
        if g.is_empty:
            continue
        g = rr(g, 0.8)
        out.append((k - N_LAYERS // 2, y, g))
    return out


# ---- ears: drop ears hanging against the cheeks (head frame (x, z) at the skull's side), slight outward splay,
#      with a thinner walnut fold layer over the top (where a real drop ear folds over)
EAR = [(2.0, 128.0), (7.0, 131.0), (14.0, 130.5), (18.5, 127.0), (20.5, 119.0), (20.5, 109.0), (19.0, 100.0),
       (15.5, 93.5), (11.0, 92.0), (7.5, 95.5), (5.0, 103.0), (3.0, 113.0), (1.5, 121.0)]
EAR_FOLD = [(1.0, 126.0), (5.0, 132.0), (15.0, 132.0), (20.5, 127.0), (21.5, 120.5), (16.5, 117.5), (9.5, 117.0),
            (3.5, 119.5)]
EAR_Y = 16.0                          # head-frame lateral position of the ear (skull side)
EAR_SPLAY = 8.0                       # deg: the ear's lower edge stands off the cheek
EAR_GLUE_DZ = 10.0                    # the top 10 mm of the ear is the glue band on the head layer


def _hmap(g, hy):
    """Head-frame (x, z) shape at lateral hy -> dog-local (x, z) (head rotation + scale, vertex by vertex)."""
    def f(arr):
        pts = [head_pt((a, hy, b)) for a, b in arr]
        return np.array([[p[0], p[2]] for p in pts]).reshape(-1, 2)
    return shapely.transform(g, f)


def _bmap(g):
    """Body-frame (unscaled x, z) shape -> dog-local (x, z)."""
    return affinity.scale(g, DOG_SCALE[0], DOG_SCALE[2], origin=(0, 0))


def ear_shape(sgn=1):
    g = rr(Polygon(EAR).buffer(1.5, join_style="round").buffer(-1.5, join_style="round"), 1.0)
    return _hmap(g, sgn * EAR_Y)


EAR_FOLD_LINE = [(-2.0, 122.5), (11.0, 121.0), (24.0, 118.5)]      # edge to edge: reads as a crease


def ear_fold_line(sgn=1):
    """The fold of the drop ear, engraved as a line on the ear's outer face (price trim: replaces the separate
    3.2 mm walnut fold piece and its fifth material); 1.2 mm wide, running edge to edge."""
    ear = rr(Polygon(EAR).buffer(1.5, join_style="round").buffer(-1.5, join_style="round"), 1.0)
    g = LineString(EAR_FOLD_LINE).buffer(0.6, cap_style="flat", join_style="round").intersection(ear.buffer(-0.4))
    return _hmap(g, sgn * EAR_Y)


def ear_shapes():
    return [ear_shape(1), ear_shape(-1)]


# ================================================================== LAYOUT
PL = (-85.0, 85.0, -55.0, 55.0)       # walnut plinth (two 6.4 layers), 170 x 110 (price trim from 190 x 122)
PL_R = 12.0
KL_IN = 5.0                           # maple step inset
KL = (PL[0] + KL_IN, PL[1] - KL_IN, PL[2] + KL_IN, PL[3] - KL_IN)
KL_R = 8.0
Z_P2, Z_KL = tW, 2 * tW
Z_TOP = Z_KL + tW                     # 19.2 top of the maple step
Z_POD = Z_TOP + tW                    # 25.6 top of the podium
MARGIN = 17.0                         # maple step's front text margin
DOG_XY = (14.0, 3.0)                  # dog-local origin on the podium
DOG_YAW = 200.0                       # dog faces left toward his rosette, turned 20 deg toward the viewer
CROOK_XY = (-74.0, 32.0)
ROD_D, ROD_HOLE = 4.76, 4.95          # 3/16 in brass rod
PIN_D, PIN_HOLE = 3.175, 3.35         # 1/8 in brass pins through the layer stack


def dog_frame():
    return (DOG_XY[0], DOG_XY[1], Z_POD), _rz(DOG_YAW)


# ---- engraved features, drawn in the head frame (x, z) at a head-frame lateral offset y (mirrored per side),
#      or in the body frame (unscaled x, z) for the paws
EYE_C, EYE_Y = (27.0, 117.5), 11.0
NOSE_C = (51.5, 105.5)
PIN_PTS = [(-16.0, 44.0), (2.0, 78.0)]               # hidden 1/8 in brass pins through the inner layers
NECK_A, NECK_B = (3.0, 76.0), (12.0, 104.0)          # neck axis (head frame), for the collar
COLLAR_T, COLLAR_W, COLLAR_PROUD = 0.5, 7.0, 0.8      # collar at mid-neck, 7 mm wide, standing 0.8 mm proud
TAG_D = 20.0                                          # every initial A-Z fits 1.5 mm inside (W needs 19.7)
INLAY_MIN = 4.5                                       # mm: smallest inlay / island across (must-fix 2)
DEBUG_FREE = False


def _almond(c, w, h, tilt):
    pts = [(w / 2 * math.cos(t), h / 2 * math.sin(t) * (0.75 + 0.25 * math.cos(t))) for t in
           np.linspace(0, 2 * math.pi, 64)]
    e = Polygon(pts)
    return affinity.translate(affinity.rotate(e, tilt, origin=(0, 0)), c[0], c[1])


def _stroke(pts, w=2.0):
    return LineString(pts).buffer(w / 2, cap_style="round", join_style="round")


def face_features():
    """[(name, frame, lateral y, shape)] for the dog's LEFT side (+y); mirrored for the right. Every engraved
    stroke and dot >= 2 mm (house engraving floor).
      eye: almond with a large unburnt catch-light; brow: a lifted, alert arc; lip line with an upturned corner tick;
      whisker dots on the maple muzzle; toe lines on the front paws."""
    ex, ez = EYE_C
    eye = _almond((ex, ez), 8.6, 5.8, -12.0).difference(Point(ex - 1.1, ez + 0.5).buffer(1.5, 24))
    brow = _stroke([(ex - 5.2, ez + 4.8), (ex - 1.6, ez + 6.4), (ex + 2.0, ez + 6.2), (ex + 4.4, ez + 4.6)])
    lip = _stroke([(52.5, 100.8), (48.0, 99.2), (42.0, 99.0), (36.8, 100.2), (35.4, 102.4)])
    whisk = unary_union([Point(x, z).buffer(1.05, 16) for x, z in
                         [(41.0, 104.2), (44.2, 104.9), (47.4, 104.7), (42.6, 101.9), (45.8, 102.4)]])
    toes = unary_union([_stroke([(28.4, 0.9), (28.0, 5.6)]), _stroke([(24.6, 1.1), (24.4, 7.0)])])
    return [("eye", "head", EYE_Y, eye), ("brow", "head", EYE_Y, brow), ("lip", "head", 7.0, lip),
            ("whisker dots", "head", 8.5, whisk), ("toe lines", "body", 15.0, toes)]


def _feature_local(frame, hy, g, sgn):
    if frame == "head":
        return _hmap(g, sgn * hy)
    return _bmap(g)


def _open(g, r):
    return g.buffer(-r, join_style="round").buffer(r, join_style="round")


def collar_band():
    """Collar band (dog-local x, z): a 7 mm strip square to the neck axis at mid-neck."""
    ax, az = NECK_A
    bx, bz = NECK_B
    L = math.hypot(bx - ax, bz - az)
    d = ((bx - ax) / L, (bz - az) / L)
    n = (d[1], -d[0])
    c = (ax + (bx - ax) * COLLAR_T, az + (bz - az) * COLLAR_T)
    hw = COLLAR_W / 2 / DOG_SCALE[2]
    band = Polygon([(c[0] + s * hw * d[0] + t * 45 * n[0], c[1] + s * hw * d[1] + t * 45 * n[1])
                    for s, t in ((-1, -1), (-1, 1), (1, 1), (1, -1))])
    return _hmap(band, 0.0)


def inlay_zones():
    """Maple inlay zones (dog-local): the blaze down the forehead, the muzzle, the chest bib. All edge-glued into the
    walnut layers (puzzle inlay, the method of the walnut nose)."""
    nose = _hmap(affinity.scale(Point(54.5, 106.5).buffer(1.0, 48), 8.0, 6.8), 0.0)
    muzzle = _hmap(Polygon([(33.5, 114.0), (75.0, 114.0), (75.0, 86.0), (28.0, 86.0), (30.5, 100.0)]), 0.0)
    forehead = _hmap(box(24.0, 108.0, 38.0, 129.0), 0.0)   # up the forehead to between the eyes only
    bib = _bmap(Polygon([(12.0, 60.0), (48.0, 60.0), (48.0, 88.0), (16.0, 88.0)]))
    bib = bib.difference(collar_band().buffer(7.0))
    return dict(nose=nose, muzzle=muzzle.difference(nose), forehead=forehead, bib=bib)


def dog_parts():
    from export import min_web
    F, M = dog_frame()
    parts = []
    layers = dog_layers()
    Y = {k: y for k, y, g in layers}
    L = {k: g for k, y, g in layers}
    ks = sorted(L)
    nl = lambda k: k + N_LAYERS // 2 + 1                      # noqa: E731  layer number 1..9

    # ---- ears: on the outer face of the outermost layer on its side that carries the ear's glue band
    head_k = {}
    ear_cover = {}
    for sgn, nm in ((1, "left"), (-1, "right")):
        ear = ear_shape(sgn)
        eb = ear.bounds
        z_top = eb[3] - EAR_GLUE_DZ / 2
        glue = ear.intersection(box(-999, eb[3] - EAR_GLUE_DZ, 999, 999))
        kk = max([k for k in ks if k * sgn > 0 and L[k].intersection(glue).area > 60.0], key=abs)
        head_k[nm] = kk
        ear_cover[kk] = glue
        y_face = sgn * (abs(kk) * tW + tW / 2)
        Fe = (0.0, y_face, z_top)
        Me = _rx(sgn * EAR_SPLAY)
        sh = affinity.translate(ear, 0.0, -z_top)
        fold = affinity.translate(ear_fold_line(sgn), 0.0, -z_top)
        pe = frame_pose(Fe, Me, xz_local(0.0 if sgn > 0 else -tW, tW))
        # outer face: the left ear (+y) looks out through its bottom face (+y), the right ear through its top (-y)
        parts.append(Part(f"dog_ear_{nm}", W6, sh, engrave=fold, engrave_face="bottom" if sgn > 0 else "top",
                          poses=[frame_pose(F, M, pe)],
                          note=f"Drop ear ({nm}), solid walnut 6.4: its top {EAR_GLUE_DZ:.0f} mm glued to the outer "
                               f"face of layer {nl(kk)}, hanging against the cheek with the lower edge splayed "
                               f"{EAR_SPLAY:.0f} deg out (a scrap shim holds the splay while the glue sets); edges sanded "
                               f"round; the fold line is engraved on its outer face."))

    def exposed(k, sgn):
        nxt = L.get(k + sgn)
        g = L[k] if nxt is None else L[k].difference(nxt)
        if k in ear_cover and (k > 0) == (sgn > 0) and k != 0:
            g = g.difference(ear_cover[k])
        return g

    # ---- maple inlays + collar, per layer
    Z = inlay_zones()
    band = collar_band()
    total, maple = {}, {}
    for k in ks:
        g = L[k]
        m = []
        if abs(k) <= 2:
            m.append(g.intersection(Z["muzzle"]))
        if k == 0:
            m.append(g.intersection(Z["forehead"]).difference(g.buffer(-6.5)))
        if abs(k) <= 1:
            m.append(g.intersection(Z["bib"]))
        # collar (price trim): only the five neck layers L3-L7, ONE maple band piece straight across each layer's
        # neck (no separate front / nape rim crumbs), standing 0.8 mm proud all round
        collar = Polygon()
        if abs(k) <= 2:
            near = g.intersection(band.buffer(12.0))
            ext = g.buffer(COLLAR_PROUD, join_style="round")
            if len(G.polys(near)) > 1:                   # head and body apart in this layer: the collar bridges them
                ext = ext.union(near.convex_hull)
            collar = _open(band.intersection(ext), 1.2)
            assert len(G.polys(collar)) == 1, f"layer {nl(k)}: collar is not one band piece"
        m.append(collar)
        tot = g.union(collar)
        mm_ = _open(unary_union([x for x in m if not x.is_empty]).intersection(tot), 1.5)
        # an inlay under ~5 mm across cannot be cut, handled and glued cleanly: it stays walnut (the collar band
        # only stands proud of the layer, so it is never dropped)
        mm_ = unary_union([q for q in G.polys(mm_) if min_web(q) >= INLAY_MIN or q.difference(g).area > 1.0])
        w = tot.difference(mm_)
        # walnut slivers between inlays become maple (never a web under 2.5 mm)
        keep = []
        for p in G.polys(w):
            if p.area < 25.0 or min_web(p) < 2.5:
                mm_ = mm_.union(p)
            else:
                keep.append(p)
        w = unary_union(keep)
        total[k], maple[k] = tot, mm_.difference(w.buffer(0.0))
        L[k + 1000] = w                                         # walnut part of the layer (kept apart from L)

    # ---- engraved features: on the outermost layer whose exposed outward face holds the feature's centre
    eng = {}                                                    # (k, sgn) -> [geom]
    placed = []
    for sgn in (1, -1):
        for name, frame, hy, shp in face_features():
            g = _feature_local(frame, hy, shp, sgn)
            c = g.centroid
            cand = [k for k in ks if k * sgn >= 0 and exposed(k, sgn).buffer(-0.6).contains(c)]
            if not cand or max(cand, key=abs) == 0:
                placed.append((name, sgn, None))
                continue
            k = max(cand, key=abs)
            eng.setdefault((k, sgn), []).append((name, g.intersection(exposed(k, sgn).buffer(-0.6))))
            placed.append((name, sgn, k))

    # ---- hidden alignment pins (walnut cores of the inner layers)
    pins = []
    for px, pz in PIN_PTS:
        pp = Point(px * DOG_SCALE[0], pz * DOG_SCALE[2])
        inner = [k for k in ks if L[k + 1000].buffer(-3.0).contains(pp)]
        inner = [k for k in inner if min(inner) < k < max(inner)] or inner
        pins.append((pp, min(inner), max(inner)))

    # ---- pieces; a piece touching nothing else in its layer (a head island above the collar in an outer layer) is
    #      registered by a hidden witness line (0.6 mm engraved outline) on the inner neighbour's face it glues to
    layer_pieces = {}
    witnessed = []
    for k in ks:
        pieces = [(p, W6) for p in G.polys(L[k + 1000])] + [(p, M6) for p in G.polys(maple[k])]
        main = max((p for p, m in pieces if m == W6), key=lambda p: p.area)
        layer_pieces[k] = (pieces, main)
        for p, mat in pieces:
            if p is main or any(p.distance(q) < 0.4 for q, _ in pieces if q is not p):
                continue
            sgn = 1 if k > 0 else -1
            nb = k - sgn
            assert L[nb].buffer(0.5).contains(p), f"layer {nl(k)} island not backed by layer {nl(nb)}"
            wl = p.exterior.buffer(0.3).intersection(L[nb].buffer(-0.5))
            eng.setdefault((nb, sgn), []).append(("witness line (hidden)", wl))
            witnessed.append((nl(k), nl(nb)))
    free = []
    n_inlay = 0
    for k in ks:
        y = Y[k]
        side = "centre" if k == 0 else ("left" if k > 0 else "right")
        pieces, main = layer_pieces[k]
        e_by = {s_: eng[(k, s_)] for s_ in (1, -1) if (k, s_) in eng}
        others = []
        for i, (p, mat) in enumerate(pieces):
            g = p
            for pp, k0, k1 in pins:
                if k0 <= k <= k1 and g.contains(pp.buffer(PIN_HOLE / 2 + 2.0)):
                    g = g.difference(pp.buffer(PIN_HOLE / 2, 24))
            es = {}
            for s_, lst in e_by.items():
                hit = [(n, e.intersection(p.buffer(-0.5))) for n, e in lst]
                hit = [(n, e) for n, e in hit if not e.is_empty and e.area > 0.5]
                if hit:
                    es[s_] = hit
            assert len(es) < 2, f"layer {nl(k)} piece {i}: features on both faces"
            egeom, eface, what = None, "top", []
            if es:
                s_, hit = next(iter(es.items()))
                egeom = unary_union([e for _, e in hit])
                what = [n for n, _ in hit]
                eface = "top" if s_ < 0 else "bottom"     # top face looks to local -y (right), bottom to +y (left)
            if p is main:
                name = f"dog_L{nl(k):02d}"
                note = (f"Dog layer {nl(k)} of {len(layers)} ({side}, mid-plane y {y:+.1f} mm), walnut body: solid "
                        f"walnut 6.4 cut to the body's contour at its mid-plane, with the maple inlays and collar "
                        f"edge-glued into it; sanded round after glue-up")
            else:
                if mat == M6:
                    zone = ("collar" if not p.intersection(band).is_empty and p.intersection(band).area > 0.5 * p.area
                            else "muzzle" if p.centroid.y > 95 * DOG_SCALE[2] and p.centroid.x > 25 else
                            "blaze" if p.centroid.y > 95 * DOG_SCALE[2] else "bib")
                    tag = {"collar": "c", "muzzle": "m", "blaze": "b", "bib": "s"}[zone]
                elif p.centroid.y > band.centroid.y and p.area > 400.0:
                    zone, tag = "head (walnut, above the collar)", "h"
                else:
                    zone, tag = ("nose" if p.centroid.x > 40 and p.centroid.y > 100 else "walnut island"), "w"
                n_same = sum(1 for o in others if o[0].startswith(f"dog_L{nl(k):02d}{tag}"))
                name = f"dog_L{nl(k):02d}{tag}{n_same + 1}"
                note = (f"Dog layer {nl(k)} {zone} piece: solid {'maple' if mat == M6 else 'walnut'} 6.4, puzzle-"
                        f"inlaid (edge-glued) into the layer and sandwiched by its neighbours"
                        + ("; the collar stands 0.8 mm proud of the neck" if zone == "collar" else ""))
                n_inlay += 1
                touching = any(p.distance(q) < 0.4 for q, _ in pieces if q is not p)
                if not touching:
                    if nl(k) not in [a for a, b in witnessed]:
                        free.append(name)
                    note += (f"; a free island, located by the hidden witness line engraved on layer "
                             f"{nl(k - (1 if k > 0 else -1))}'s face")
            if what:
                note += "; engraved " + ", ".join(dict.fromkeys(what)) + (" (left face)" if eface == "bottom" else
                                                                         " (right face)")
            others.append((name, mat, g))
            parts.append(Part(name, mat, g, engrave=egeom, engrave_face=eface,
                              poses=[frame_pose(F, M, xz_local(y - tW / 2, tW))], note=note + "."))
    if free:
        print("FREE", free, [(o[0], round(o[2].area), [round(v) for v in o[2].bounds]) for o in others])
    assert not free or DEBUG_FREE, f"free islands with nothing to register on: {free}"

    # ---- collar tag: brushed gold disc with the pet's initial, glued to the chest front under the collar
    bc = band.centroid
    zt = bc.y - COLLAR_W / 2 - 1.0                           # tag top just under the collar (local z)
    front = []
    for k in ks:
        if abs(k) <= 1:
            strip = total[k].intersection(box(-999, zt - TAG_D, 999, zt))
            if not strip.is_empty:
                front.append(strip.bounds[2])
    xf = max(front) + 0.1
    tag = Point(0, 0).buffer(TAG_D / 2, 64)
    ini = G.text(NAME[:1].upper(), FONT, CAP, 0.0, 0.0, "center", 0.0)
    ib = ini.bounds
    ini = affinity.translate(ini, -(ib[0] + ib[2]) / 2, -(ib[1] + ib[3]) / 2)
    assert ini.within(tag.buffer(-1.5)), "initial does not fit the tag"
    tpose = Pose((xf, 0.0, zt - TAG_D / 2), (90.0, 0.0, 90.0))   # disc plane = local y-z, facing forward (+x)
    parts.append(Part("collar_tag", GOLD, tag, engrave=ini, poses=[frame_pose(F, M, tpose)],
                      note=f"Collar tag: laser-markable anodised aluminium, brushed gold 0.5 mm, {TAG_D:.0f} mm disc "
                           f"with the pet's initial '{NAME[:1].upper()}' ({CAP} mm cap, marks black); CA-glued to the "
                           f"chest front just under the collar."))

    comps = []
    for i, (pp, k0, k1) in enumerate(pins):
        y0 = LAYER_Y[k0 + N_LAYERS // 2] - tW / 2 + 0.5
        ln = (k1 - k0 + 1) * tW - 1.0
        comps.append(Component(f"dog_pin_{i + 1}", "cyl", (PIN_D / 2, ln), "brass",
                               [frame_pose(F, M, Pose((pp.x, y0, pp.y), (-90.0, 0.0, 0.0)))],
                               note="1/8 in brass alignment pin through the inner dog layers (hidden)."))
    return parts, comps, dict(layers=layers, head_k=head_k, features=placed, pins=[(k0, k1) for _, k0, k1 in pins],
                              inlay_pieces=n_inlay, witnessed=witnessed)


# ---- crook + rosette: the rosette hangs with its centre on the dog's eye line, so his gaze lands on it
ROS_S = 0.85
R1, R2, RC = 29.0 * ROS_S, 21.0 * ROS_S, 12.0 * ROS_S
TAB_H = R1 + 6.0                      # rosette centre -> hanging hole
CROOK_R, J_R, LEG = 10.0, 6.0, 6.0


def eye_z():
    F, M = dog_frame()
    return F[2] + head_pt((EYE_C[0], EYE_Y, EYE_C[1]))[2]


def crook_points():
    """Centre line of the bent brass crook (world): a shepherd's-crook top, a short drop, then a J that turns toward
    the viewer (the rosette's hanging hole sits in its bottom) and finishes in a small upward curl."""
    x0, y0 = CROOK_XY
    zj = eye_z() + TAB_H                                    # J bottom = the rosette's hanging hole
    zs = zj + J_R + LEG                                     # top arc centre
    pts = [(x0, y0, Z_KL - tW + 0.5), (x0, y0, zs)]
    for i in range(1, 25):
        a = math.pi * i / 24
        pts.append((x0 + CROOK_R - CROOK_R * math.cos(a), y0, zs + CROOK_R * math.sin(a)))
    xe = x0 + 2 * CROOK_R
    pts.append((xe, y0, zj + J_R))
    n = 30
    for i in range(1, n + 1):                               # J (180 deg) then the curl (another 90 deg, tightening)
        a = 1.5 * math.pi * i / n
        r = J_R if a <= math.pi else J_R * (1 - 0.4 * (a - math.pi) / (0.5 * math.pi))
        pts.append((xe, y0 - J_R + r * math.cos(a), zj + J_R - r * math.sin(a)))
    return pts


def crook_components():
    pts = crook_points()
    comps = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        v = tuple(b[j] - a[j] for j in range(3))
        L = math.sqrt(sum(c * c for c in v))
        th = math.degrees(math.atan2(math.hypot(v[0], v[1]), v[2]))
        ph = math.degrees(math.atan2(v[1], v[0]))
        # Blender XYZ euler (0, th, ph): Ry(th) tips +z toward +x, then Rz(ph) turns it to v
        comps.append(Component(f"crook_{i:02d}", "cyl", (ROD_D / 2, L + (0.6 if i else 0.0)), "brass",
                               [Pose(a, (0.0, th, ph))],
                               note="3/16 in brass rod, bent into a shepherd's crook with a curled J tip (one piece; "
                                    "modelled as segments, merged into one swept rod by the grade script)."))
    return comps


def rosette_parts():
    x0, y0 = CROOK_XY
    xe = x0 + 2 * CROOK_R
    zc = eye_z()
    yh = y0 - J_R                                          # the J bottom's y: the rod passes through the hole here

    def pleats(R, n, depth, phase=0.0):
        p = []
        for i in range(n * 12):
            a = 2 * math.pi * i / (n * 12) + phase
            f = abs(math.cos(n * a / 2))
            p.append((R - depth * (1 - f) ** 1.6, a))
        return Polygon([(r * math.cos(a), r * math.sin(a)) for r, a in p])
    back = pleats(R1, 22, 4.5 * ROS_S)
    tails = []
    for s in (-1, 1):
        L, w = 66.0 * ROS_S, 13.5 * ROS_S
        tl = Polygon([(-w / 2, 0), (w / 2, 0), (w / 2 + 1.5, -L), (0, -L + 8.0), (-w / 2 - 1.5, -L)])
        tails.append(affinity.rotate(affinity.translate(tl, 0, -R1 * 0.55), s * 13.0, origin=(0, 0)))
    hole = Point(0, TAB_H).buffer(ROD_D / 2 + 0.5, 32)
    tab = rr(box(-6.0, R1 - 4.0, 6.0, TAB_H + ROD_D / 2 + 0.5 + 3.2), 2.5)
    back = rr(unary_union([back] + tails + [tab]).buffer(0.3, join_style="round").buffer(-0.3, join_style="round"),
              0.4).difference(hole)
    web_hole = back.exterior.distance(Point(0, TAB_H)) - (ROD_D / 2 + 0.5)
    assert web_hole >= 3.0, f"rosette hanging-hole web {web_hole:.2f} mm < 3"
    front = pleats(R2, 18, 3.5 * ROS_S, math.pi / 18)
    centre = Point(0, 0).buffer(RC, 64)
    paw = G.paw(0, 0, 11.0)
    pb = paw.bounds
    paw = affinity.translate(paw, -(pb[0] + pb[2]) / 2, -(pb[1] + pb[3]) / 2)

    def pose(yf, t):
        return Pose((xe, yf + t, zc), XZ)
    out = [Part("rosette_back", BL, back, poses=[pose(yh - tA / 2, tA)],
                note=f"Rosette back: blue cast acrylic 3 mm, 22-pleat ring with the two ribbon tails (V-cut ends) and "
                     f"the hanging tab (its hole threads on the crook's J; web round the hole {web_hole:.1f} mm), one "
                     f"piece."),
           Part("rosette_front", BL, front, poses=[pose(yh - tA / 2 - tA, tA)],
                note="Rosette front ring: blue cast acrylic 3 mm, 18 pleats offset half a pleat; glued on."),
           Part("rosette_centre", GOLD, centre, engrave=paw, poses=[pose(yh - tA / 2 - tA - tG, tG)],
                note="Rosette centre: anodised aluminium, brushed gold 0.5 mm, engraved paw (marks black); glued on.")]
    return out, dict(web_hole=web_hole)


# ---- base
# podium oval (price trim): the smallest oval that holds the dog's seat and paws with 1 mm to spare, keeps 2 mm off the
# title line and sits inside the maple step (found by a grid search; see BUILD_NOTES)
POD_C, POD_A, POD_B, POD_ROT = (22.0, 4.0), 54.0, 32.0, 10.0


def podium_shape():
    g = affinity.scale(Point(0, 0).buffer(1.0, 96), POD_A, POD_B)
    g = affinity.rotate(g, POD_ROT, origin=(0, 0))
    return affinity.translate(g, *POD_C)


def line_text():
    g = G.text(LINE_FMT.format(T=TITLE.upper(), Y=YEAR), FONT, CAP, 0.0, 0.0, "center", 0.2)
    b = g.bounds
    yc = KL[2] + MARGIN / 2
    return affinity.translate(g, -(b[0] + b[2]) / 2, yc - (b[1] + b[3]) / 2)


def name_text():
    return G.text(NAME_FMT.format(N=NAME.upper()), FONT, CAP, 0.0, 0.0, "center", 0.45)


def base_parts():
    parts = []
    x0, x1, y0, y1 = PL
    plinth = rr(box(x0, y0, x1, y1), PL_R)
    crook_hole = Point(CROOK_XY).buffer(ROD_HOLE / 2, 32)
    parts.append(Part("plinth_lower", W6, plinth, poses=[flat(0.0)],
                      note="Walnut plinth, lower layer, solid walnut 6.4 (the crook rod bottoms on it)."))
    parts.append(Part("plinth_upper", W6, plinth.difference(crook_hole), poses=[flat(Z_P2)],
                      note="Walnut plinth, upper layer, solid walnut 6.4: socket hole for the crook."))
    kx0, kx1, ky0, ky1 = KL
    kl = rr(box(kx0, ky0, kx1, ky1), KL_R)
    lt = line_text()
    parts.append(Part("maple_step", M6, kl.difference(crook_hole), engrave=lt, poses=[flat(Z_KL)],
                      note=f"Maple step, solid maple 6.4, inset {KL_IN:.0f} mm on the walnut: the title line "
                           f"'{LINE_FMT.format(T=TITLE.upper(), Y=YEAR)}' engraved in its {MARGIN:.0f} mm front "
                           f"margin; socket hole for the crook."))
    pod = podium_shape()
    parts.append(Part("podium", W6, pod, poses=[flat(Z_TOP)],
                      note="Winner's podium under the dog: solid walnut 6.4 oval, edge sanded round."))
    txt = name_text()
    tb = txt.bounds
    bw = min(x1 - x0 - 2 * PL_R - 4.0, tb[2] - tb[0] + 24.0)     # never past the plinth's rounded corners
    band = rr(box(-bw / 2, 0.4, bw / 2, Z_KL - 0.4), 0.8)
    txt = affinity.translate(txt, -(tb[0] + tb[2]) / 2, Z_KL / 2 - (tb[1] + tb[3]) / 2)
    parts.append(Part("nameplate", GOLD, band, engrave=txt, poses=[Pose((0.0, y0 - 0.5 + tG, 0.0), XZ)],
                      note=f"Name band on the plinth's front edge: laser-markable anodised aluminium, brushed gold "
                           f"(marks black): '{NAME_FMT.format(N=NAME.upper())}' ({CAP} mm caps)."))
    return parts, dict(name=txt, band=band, line=lt)


# ================================================================== ASSEMBLY
def build():
    dp, dc, dinfo = dog_parts()
    rp, rinfo = rosette_parts()
    bp, binfo = base_parts()
    comps = crook_components()
    parts = bp + dp + rp
    from export import min_web
    for p in parts:                                   # gate line 3 (hard): no part or bridge under 2.0 mm
        w = min_web(p.shape)
        assert w >= 2.0, f"GATE 3: {p.name} min web {w:.2f} mm < 2.0"
        if p.name.startswith("dog_L") and len(p.name) > 7 and p.name[7] in "cmbsw":   # inlays + islands: about 5 mm across or more
            assert w >= INLAY_MIN, f"inlay {p.name} min web {w:.2f} mm < {INLAY_MIN}"
    text = {"nameplate": binfo["name"], "maple_step": binfo["line"]}
    return parts, dc + comps, dict(text=text, dog=dinfo, band=binfo["band"], rosette=rinfo)


# ------------------------------------------------------------------ costing (runtime EXTRAS; costing.py untouched)
EXTRAS_COST = 10.0
EXTRAS = (EXTRAS_COST, "3/16 in brass rod 240 mm (crook, bent in-house), 2 x 1/8 in brass pins 50 mm (dog stack), "
                       "wood glue 10 ml, CA 3 g, hardwax oil 5 ml, sanding share, 4 felt pads, 230 x 160 x 220 box + "
                       "foam (ships assembled), card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def text_lines():
    """(string, cap mm, part) of every personalised text line, for the truck anchor's naive-box text billing (x3)."""
    return [(NAME_FMT.format(N=NAME.upper()), CAP, "nameplate"),
            (LINE_FMT.format(T=TITLE.upper(), Y=YEAR), CAP, "maple_step")]


# numbered in-house assembly (ships assembled); minutes are hands-on time (glue cure is not labour), ESTIMATE
ASSEMBLY_STEPS = [
    (5, "Prep: peel the masking from all 42 laser-cut parts; sort the dog pieces by layer L01-L09 on the layer map "
        "(parts.csv), inlays beside their walnut layer."),
    (25, "Inlay glue-up, one layer at a time on a flat waxed caul, face down, packing tape across the seams: (a) the "
         "maple collar band first, joining each neck layer's walnut head piece (L03h1-L07h1) to its body; (b) the "
         "maple muzzle with the walnut nose island inside it (on L05 one piece with the blaze strip up the "
         "forehead); (c) the maple bib. Thin "
         "wood glue on the edges only; weight flat under a board 30 min (cure, not labour). The two loose islands "
         "(L03w1, L08w1) are NOT edge-glued here: they go on in step 4 on their witness lines."),
    (10, "Flatten: scrape squeeze-out, then rub each inlaid layer both faces on 120 grit on the flat plate until "
         "every seam is flush (the collar keeps its 0.8 mm proud edge: mask it)."),
    (15, "Stack + pin: dry-fit L01-L09 on the two hidden 1/8 in brass pins (L03-L07 and L03-L06); glue the faces, "
         "seat the islands L03w1 / L08w1 on the 0.6 mm witness lines engraved on L04 / L07; clamp 1 h (cure)."),
    (8, "Ears: glue each ear's top 10 mm glue band to the outer face of L07 (left) and L04 (right), lower edge "
        "splayed 8 deg on a scrap shim; the engraved fold line faces out."),
    (35, "Sand the stack: round every layer step to the 1.0 mm sanded edge, 120 -> 180 -> 220, maple inlays rounded "
         "with the walnut; seams inside a face stay flush; ear edges rounded. Blow off dust."),
    (10, "Base: glue plinth_lower + plinth_upper (crook sockets aligned with a scrap of rod), the maple step (5 mm "
         "inset all round) and the podium oval on its pencil mark; clamp (cure)."),
    (10, "Crook: bend the 240 mm 3/16 in brass rod on the shop jig: 24 mm shepherd's top, drop, 12 mm J turning toward "
         "the viewer, small closing curl; file the tip round, polish."),
    (12, "Finish: hardwax oil on all wood (dog, ears, base), wipe off after 10 min; buff the brass; second coat on the "
         "dog next day (not labour)."),
    (4, "Rosette: glue the front ring half a pleat offset on the back, the gold centre on top (CA)."),
    (8, "Mount: glue the dog to the podium (wood glue + 2 CA dots); epoxy the crook in its socket; CA the gold collar "
        "tag under the collar and the gold name band on the plinth front; hang the rosette on the J; 4 felt pads."),
    (8, "QC + pack: check name/title spelling against the order, seams flush, no squeeze-out; foam box, ships "
        "assembled."),
]
ASSEMBLY_MIN = sum(m for m, _ in ASSEMBLY_STEPS)
ASSEMBLY = [f"({m} min) {t}" for m, t in ASSEMBLY_STEPS]


@product
def pet_hero_sculpture():
    parts, comps, info = build()
    n_pieces = sum(p.qty for p in parts)
    summary = ("Pet Hero Sculpture: a sculpted sitting dog (nine contour-cut solid walnut / maple layers, maple blaze, "
               "walnut ears) on a walnut podium and stepped walnut / maple base; his blue acrylic show rosette hangs "
               "from a bent brass crook beside him. Name on a brushed-gold band, title + year engraved in the maple "
               "step. Memorial option: the pet's own collar hangs on the crook.")
    return Product(
        SLUG, "Pet Hero Sculpture", PRICE, "pets", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["3/16 in (4.76 mm) brass rod 240 mm, bent into the crook", "2 x 1/8 in brass pins 50 mm (hidden)"],
        assembly=ASSEMBLY,
        sample_text=f"{NAME} (band) / {LINE_FMT.format(T=TITLE, Y=YEAR)} (maple step)",
        personalization="Pet's name on the gold band; title + year on the maple step. See personalization.json.",
        process_notes=f"{len(parts)} distinct parts, {n_pieces} pieces + the bent brass crook rod + 2 hidden "
                      f"brass pins. Assembly: {len(ASSEMBLY_STEPS)} numbered steps, {ASSEMBLY_MIN} min hands-on "
                      f"(ESTIMATE; labour ASSUMPTION $20/h = ${ASSEMBLY_MIN / 3:.2f}). Ships assembled. Memorial "
                      f"option: no extra parts; the customer's own collar hangs on the crook in place of (or with) the "
                      f"rosette, title e.g. FOREVER + years. Other species: only the dog's primitives change (cat, "
                      f"rabbit); base, crook, rosette, text and the inlay / collar method are reused.")


# ------------------------------------------------------------------ per-order personalisation hook
DENY = [" AKC", " UKC", " CKC", " FCI", " KENNEL CLUB", " WESTMINSTER", " CRUFTS", " AMERICAN KENNEL", " ARBA",
        " UNIVERSITY", " COLLEGE", " HIGH SCHOOL", " ACADEMY", " SCHOOL"]


def personalize(fields, outdir=None):
    """Rebuilds the personalised parts for one order: the gold name band (nameplate), the maple step (title + year
    line) and the gold collar tag (the name's initial). Text stays at 9.5 mm caps, never shrunk: a line that does not
    fit its part fails 'layout' and the order goes to NEEDS_REVIEW. Writes no files."""
    global NAME, TITLE, YEAR
    keep = (NAME, TITLE, YEAR)
    NAME = (fields.get("name") or "").strip().upper()
    TITLE = (fields.get("title") or "").strip().upper()
    YEAR = (fields.get("year") or "").strip()
    try:
        parts, _, info = build()
    finally:
        NAME, TITLE, YEAR = keep
    out = [p for p in parts if p.name in ("nameplate", "maple_step", "collar_tag")]
    by = {p.name: p for p in out}
    band, step, tag = by["nameplate"], by["maple_step"], by["collar_tag"]
    kl = rr(box(KL[0], KL[2], KL[1], KL[3]), KL_R)
    margin = kl.buffer(-1.5).intersection(box(-999, -999, 999, KL[2] + MARGIN - 0.5)).difference(
        podium_shape().buffer(2.0))
    words = " " + " ".join([fields.get(k) or "" for k in ("name", "title")]).upper() + " "
    checks = {"layout": bool(band.engrave.within(band.shape.buffer(-0.1))
                             and step.engrave.within(margin)
                             and tag.engrave.within(tag.shape.buffer(-1.5))),
              "no_institution": not any(d in words for d in DENY)}
    w = lambda g: round(g.bounds[2] - g.bounds[0], 1)     # noqa: E731
    return dict(parts=out, caps={k: CAP for k in ("name", "title", "year")},
                checks=checks, info=dict(band_text_mm=w(band.engrave), band_mm=w(band.shape),
                                         line_text_mm=w(step.engrave)))


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(p.qty for p in parts), "pieces; head_k", info["dog"]["head_k"])
    from export import min_web
    for p in parts:
        w = min_web(p.shape)
        b = p.shape.bounds
        print(f"  {p.name:16} {p.material:16} x{p.qty:<2} web {w:4.1f}  {b[2] - b[0]:6.1f} x {b[3] - b[1]:6.1f}"
              f"  area {p.shape.area:7.0f}{'  <-- THIN' if w < 2.0 else ''}")
