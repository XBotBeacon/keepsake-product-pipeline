"""STEP 0 ONLY (HELD 12-26: no version near the ~$260 ceiling; nothing built). Renamed from kit_*.py so run_kits.py never exports it.
tree-of-life-sculpture "Tree of Life" (anchor-class rebuild of REBUILD_PLAN.md section 10, "Family tree of life";
merges family-name-cutout, grandchildren-memorial-plaque, unity-puzzle-frame, married-years-memorial,
century-decade-timeline-plaque and mentor-match-two-piece-keepsake; process anchor_build_brief_1224.md). Built new
12-26; copies techniques (not files) from the our-place-diorama and pet-hero-sculpture kits and edits nothing shared.
None of the six source kits (nor family-tree-wall-art) is touched.

THE MOMENT: an old walnut tree stands on a little maple knoll. Its trunk is a real sanded volume (five contour
layers), its limbs reach out at three depths, and its maple canopy holds a leaf for every member of the family, each
name on its own maple leaf with a green companion leaf, pinned on a brass stem so the leaves float at different
depths. From the low "swing" limb hang two interlocked brass rings: the couple the whole tree grew from.

THE TREE (the hero):
  * trunk: five contour layers across its depth (front walnut skin 3.2, three walnut 6.4 layers, back walnut skin
    3.2; 25.6 mm deep), each cut to the trunk's section at its mid-plane (outer layers narrower), glued and sanded
    round after glue-up (a costed labour step), root flare running down onto the knoll; bark furrows and two knots
    engraved on the faces that show;
  * limbs at three depths: the centre layer carries the two main limbs, the leader and two sub-branches; the front
    layer the low swing limb and a front-right limb; the back layer a back-left leader and a long back-right limb;
  * canopy in maple layers: one large lobed solid-maple canopy behind the limbs, three lobed maple clusters glued on
    the front of the limbs (shingled over them);
  * name leaves: solid maple leaves (three sizes, sized to the name at 9.5 mm caps, never shrunk), each with a
    smaller translucent-green cast-acrylic companion leaf behind it, both on one brass pin with a brass tube stem that
    stands them 5-24 mm proud of the canopy. Names are engraved on maple only (rule 15: never on the green acrylic).
  * the hero add-on module (married years): two 32 mm brass bands, interlocked, hanging on a brass wire hook from the
    swing limb.

BASE: a stepped laminate: walnut 6.4 / maple 3.2 stripe / walnut 6.4 (a 16.0 mm face with the brass family band,
9.5 mm caps), and the maple knoll (3.2) on top as the step, with root lobes.

WORLD: X right, Y back (viewer at -Y), Z up, mm. Desk at z = 0.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402  (READ ONLY: runtime rates below live in this process only)
import geom as G  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "tree-of-life-sculpture"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
# Same runtime definitions and ESTIMATE rates as the our-place-diorama kit (solid hardwood wherever an edge shows,
# so no ply core on any cut edge: gate line 2). Never written to costing.py.
MATERIALS.setdefault("walnut_solid_6", dict(t=6.4, label='Solid black walnut 1/4" (6.4 mm), S2S, not ply',
                                            render="walnut", laser=True))
costing.RATES.setdefault("walnut_solid_6", ("Pololu", 14.0, 0.25, "ESTIMATE (solid hardwood 1/4 in: walnut ply "
                                            "$10/sqft + 40 %; cut as 6 mm hardwood)", "estimate"))
MATERIALS.setdefault("walnut_solid_3", dict(t=3.2, label='Solid black walnut 1/8" (3.2 mm), S2S, not ply',
                                            render="walnut", laser=True))
costing.RATES.setdefault("walnut_solid_3", ("Pololu", 11.0, 0.15, "ESTIMATE (solid hardwood 1/8 in: walnut ply "
                                            "$8/sqft + 40 %; cut as 3 mm)", "estimate"))
MATERIALS.setdefault("maple_solid_3", dict(t=3.2, label='Solid hard maple 1/8" (3.2 mm), S2S, not ply',
                                           render="maple", laser=True))
costing.RATES.setdefault("maple_solid_3", ("Pololu", 11.0, 0.15, "ESTIMATE (solid hardwood 1/8 in: maple ply "
                                           "$8/sqft + 40 %)", "estimate"))
MATERIALS.setdefault("acrylic_green_3", dict(
    t=3.0, label="Cast acrylic, translucent leaf green 3 mm (stock colour, through-coloured)",
    render="acrylic_clear", laser=True))
costing.RATES.setdefault("acrylic_green_3", ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm; "
                                             "set at runtime)", "ponoko"))
MATERIALS.setdefault("brass_ring_tube", dict(t=4.0, label="Brass band 32 mm OD x 0.8 mm wall x 4 mm wide, sliced "
                                             "from 1-1/4 in brass tube, polished + clear-lacquered", render="brass",
                                             laser=False))
costing.BLANKS.setdefault("brass_ring_tube", (2.25, "ESTIMATE (1-1/4 in x 0.032 in brass tube ~$14/ft -> 4 mm slice "
                                              "~$0.20 + saw, deburr, polish, lacquer; ring B's slit and epoxy are "
                                              "in the workshop labour)", "hobby-metal tube"))

WS6, WS3, MS3, GR, BR, RING = ("walnut_solid_6", "walnut_solid_3", "maple_solid_3", "acrylic_green_3", "brass_plate",
                               "brass_ring_tube")
tW, t3, tA = 6.4, 3.2, 3.0

# ------------------------------------------------------------------ text (personalization)
FONT = "fraunces_medium"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
CAP = 9.5                      # rule 14: every engraved text >= 9.5 mm caps, never shrunk
FAMILY = "The Delgados"
NAMES = ["Walter", "Rosa", "Daniel", "Elena", "Marco", "Sofia", "Lucas", "Mia", "Theo", "Isabella"]
# leaf sizes: (name, max text width mm at 9.5 caps, leaf length, leaf width)
LEAF_SIZES = [("S", 46.0, 80.0, 33.0), ("M", 61.0, 96.0, 36.0), ("L", 78.0, 114.0, 39.0)]
PRICE = 0            # set from tree_of_life_sculpture_cost.py at Step 0


# ------------------------------------------------------------------ geometry helpers (copied from our-place)
def smooth(g, r=1.0):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def fillet(g, r):
    """Round the concave corners (crotches) only."""
    return g.buffer(r, quad_segs=8).buffer(-r, quad_segs=8)


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def catmull(pts, n=8):
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3_ = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3_) for j in range(len(p1))))
    out.append(tuple(pts[-1]))
    return out


def limb(ctrl, n=8):
    """A tapered limb: hull-chained circles along a smooth spine [(x, z, half-width)]."""
    pts = catmull(ctrl, n)
    hulls = []
    for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
        hulls.append(MultiPoint(list(Point(x0, y0).buffer(r0, 16).exterior.coords) +
                                list(Point(x1, y1).buffer(r1, 16).exterior.coords)).convex_hull)
    return unary_union(hulls)


def score(pts, w=0.45, n=6):
    return LineString(catmull(pts, n) if len(pts) > 2 else pts).buffer(w / 2, quad_segs=4)


def hash01(*a):
    v = math.sin(sum((i + 1) * 12.9898 * x for i, x in enumerate(a)) + 78.233) * 43758.5453
    return v - math.floor(v)


def rrect(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r).buffer(r, quad_segs=16)


def vpose_t(cx, cy, z0, phi, t, yc=0.0):
    """Upright plate (local x along the plane, local y up, engraved face toward the rotated -Y), its mid-plane
    through (cx, cy) shifted yc along the rotated +Y; yaw phi (deg). Blender XYZ (90, 0, phi)."""
    a = math.radians(phi)
    dx, dy = -math.sin(a) * (yc + t / 2), math.cos(a) * (yc + t / 2)
    return Pose((cx + dx, cy + dy, z0), (90.0, 0.0, phi))


def tab_slot(x, y, yaw, w, t):
    s = box(-w / 2 - SC / 2, -t / 2 - SC / 2, w / 2 + SC / 2, t / 2 + SC / 2)
    return affinity.translate(affinity.rotate(s, yaw, origin=(0, 0)), x, y)


# ------------------------------------------------------------------ base
PX, PY = 100.0, 56.0                 # plinth half-size (200 x 112)
Z_STRIPE = tW                        # maple stripe between the two walnut plinth layers
Z_UP = tW + t3                       # upper walnut plinth layer
Z_PL = 2 * tW + t3                   # plinth top (16.0): the band face is 16.0 mm tall
Z_G = Z_PL + t3                      # knoll top = the tree's ground (19.2)
TAB_D = t3 + tW                      # trunk tabs: through the knoll into blind sockets in the upper plinth layer
BAND_W, BAND_H = 150.0, 14.0
TY = 10.0                            # trunk centre plane (world y): a little behind centre, room for the rings
# trunk layers: (name, material, thickness, width scale, y mid-plane offset from TY, height limit)
LAYERS = [("trunk_skin_front", WS3, t3, 0.60, -(1.5 * tW + t3 / 2), 112.0),
          ("trunk_front", WS6, tW, 0.86, -tW, None),
          ("trunk_core", WS6, tW, 1.00, 0.0, None),
          ("trunk_back", WS6, tW, 0.86, tW, None)]
Y_FRONT = {nm: TY + off - t / 2 for nm, mat, t, s, off, h in LAYERS}    # each layer's front (viewer-side) face y
Y_BACK = {nm: TY + off + t / 2 for nm, mat, t, s, off, h in LAYERS}


def spine_x(v):
    return 5.0 * math.sin(v / 46.0) - 2.0


def trunk_hw(v):
    tbl = [(0, 40.0), (8, 31.0), (22, 24.0), (45, 20.0), (75, 18.5), (100, 20.0), (118, 23.0), (130, 24.0)]
    for (v0, h0), (v1, h1) in zip(tbl, tbl[1:]):
        if v <= v1:
            u = (v - v0) / (v1 - v0)
            return h0 + (h1 - h0) * u
    return tbl[-1][1]


def trunk_body(sc, vtop=130.0, point=False):
    """The trunk contour at width scale sc. point=True (the skins): the width eases to a soft point at vtop, so the
    skin melts into the layer behind instead of ending in a flat cut."""
    vs = [k * 2.0 for k in range(int(vtop / 2.0) + 1)]

    def hw(v):
        w = trunk_hw(v) * sc
        if point:
            w *= max(0.0, min(1.0, (vtop - v) / 55.0)) ** 0.55
        return max(w, 0.6)
    left = [(spine_x(v) - hw(v), v) for v in vs]
    right = [(spine_x(v) + hw(v), v) for v in vs]
    return Polygon(left + right[::-1]).buffer(0)


ROOTS = [[(-14, 16, 8.0), (-34, 6, 5.5), (-58, 1.5, 3.0)],
         [(-6, 12, 6.0), (-20, 3, 4.0), (-30, 0.5, 2.6)],
         [(10, 14, 7.0), (28, 5, 5.0), (50, 1.5, 3.0)],
         [(18, 20, 6.0), (44, 9, 4.0), (66, 1.5, 2.6)]]

LIMBS = {
    "trunk_core": [
        [(-6, 100, 16), (-40, 140, 12), (-85, 166, 8.5), (-118, 178, 5.5)],                     # main left
        [(6, 98, 16), (42, 133, 12), (85, 156, 8.5), (114, 170, 5.5)],                         # main right
        [(0, 104, 15), (-6, 150, 11), (4, 200, 7.5), (-2, 232, 4.5)],                          # leader
    ],
    "trunk_front": [
        [(-4, 74, 11), (-40, 93, 8.5), (-80, 101, 6.5), (-112, 100, 5.0), (-122, 103, 4.4)],   # low swing limb
        [(4, 110, 11), (30, 158, 8), (52, 204, 5.5), (58, 232, 4)],                            # front right
    ],
    "trunk_back": [
        [(-2, 108, 11), (-30, 165, 8), (-52, 214, 6), (-58, 252, 4)],                          # back-left leader
        [(3, 104, 11), (60, 126, 8), (110, 138, 6), (156, 148, 4)],                            # long back-right
    ],
}
RING_HOLE = (-108.0, 100.5)          # wire hole through the swing limb (local u, v)


def layer_shape(nm):
    sc = {n: s for n, m, t, s, o, h in LAYERS}[nm]
    vtop = {n: h for n, m, t, s, o, h in LAYERS}[nm]
    if vtop is None:
        g = trunk_body(sc)
        roots = [limb([(x * sc, v, r * (0.6 + 0.4 * sc)) for x, v, r in rc]) for rc in ROOTS]
        g = unary_union([g] + roots + ([limb(c) for c in LIMBS.get(nm, [])] if nm == "trunk_core" else []))
        g = fillet(g, 7.0)
    else:
        g = trunk_body(sc, vtop, point=True)
        roots = [limb([(x * 0.8, v, r * 0.75) for x, v, r in rc[:2]]) for rc in ROOTS]
        g = unary_union([g] + roots)
        g = fillet(g, 5.0)
    g = smooth(g, 0.8).intersection(box(-300, 0.0, 300, 400))
    if nm == "trunk_front":
        g = g.difference(Point(*RING_HOLE).buffer(1.0, 16))
    return largest(g)


def bark_limb(c, shape):
    out = []
    sp = catmull(c, 8)
    for side in (-0.45, 0.0, 0.45):
        pts = []
        for k in range(len(sp) - 1):
            (x0, y0, r0), (x1, y1, r1) = sp[k], sp[k + 1]
            m = math.hypot(x1 - x0, y1 - y0) or 1.0
            pts.append((x0 - (y1 - y0) / m * r0 * side, y0 + (x1 - x0) / m * r0 * side))
        n = len(pts)
        for a, b in ((0.08, 0.45), (0.52, 0.85)):
            seg = pts[int(a * n):int(b * n)]
            if len(seg) >= 2 and hash01(side, a, len(c)) > 0.15:
                out.append(LineString(seg).buffer(0.25, quad_segs=3))
    return unary_union(out).intersection(shape.buffer(-1.4))


def bark(nm, shape, cover=None):
    """Bark furrows: broken wavy lines that follow the trunk and run along each limb; two knots (engraved)."""
    sc = {n: s for n, m, t, s, o, h in LAYERS}[nm]
    out = []
    for j in range(-3, 4):
        f = j / 3.6
        v = 4.0
        while v < 150:
            seg = 10.0 + 18.0 * hash01(j, v, sc)
            if hash01(v, j + 2.0, sc) > 0.22:
                pts = [(spine_x(vv) + f * trunk_hw(vv) * sc + 1.2 * math.sin(vv / 7.0 + j), vv)
                       for vv in [v + seg * q / 5 for q in range(6)]]
                out.append(LineString(pts).buffer(0.25, quad_segs=3))
            v += seg + 3.0 + 4.0 * hash01(j, v + 1.0, sc)
    for c in LIMBS.get(nm, []):
        sp = catmull(c, 8)
        for side in (-0.45, 0.0, 0.45):
            pts = []
            for k in range(len(sp) - 1):
                (x0, y0, r0), (x1, y1, r1) = sp[k], sp[k + 1]
                dx, dy = x1 - x0, y1 - y0
                m = math.hypot(dx, dy) or 1.0
                nx, ny = -dy / m, dx / m
                pts.append((x0 + nx * r0 * side, y0 + ny * r0 * side))
            # broken into 2-3 runs
            n = len(pts)
            for a, b in ((0.05, 0.42), (0.5, 0.78)):
                seg = pts[int(a * n):int(b * n)]
                if len(seg) >= 2 and hash01(side, a, len(c)) > 0.15:
                    out.append(LineString(seg).buffer(0.25, quad_segs=3))
    if nm in ("trunk_front", "trunk_skin_front"):
        for (kx, kv, kr) in ((spine_x(58) - 5 * sc, 58.0, 4.2), (spine_x(30) + 9 * sc, 30.0, 3.0)):
            out.append(Point(kx, kv).buffer(kr, 24).exterior.buffer(0.25))
            out.append(Point(kx, kv).buffer(kr * 0.45, 16).exterior.buffer(0.22))
    g = unary_union(out).intersection(shape.buffer(-1.6))
    if cover is not None:
        g = g.difference(cover.buffer(0.5))
    return g


# ------------------------------------------------------------------ canopy
CAN_C, CAN_A, CAN_B = (0.0, 218.0), 178.0, 114.0     # canopy centre (u, v) and half axes


def canopy_back():
    lobes = []
    n = 13
    for k in range(n):
        a = 2 * math.pi * k / n + 0.2
        r = 40.0 + 16.0 * hash01(k, 3.0)
        x = CAN_C[0] + (CAN_A - r * 0.9) * math.cos(a)
        y = CAN_C[1] + (CAN_B - r * 0.9) * math.sin(a)
        lobes.append(Point(x, y).buffer(r, 48))
        # small scallops on each lobe: a leafy edge
        for s in (-0.5, 0.5):
            b = a + s * 0.22
            lobes.append(Point(CAN_C[0] + (CAN_A - 10) * math.cos(b), CAN_C[1] + (CAN_B - 8) * math.sin(b))
                         .buffer(13.0 + 5.0 * hash01(k, s), 24))
    core = affinity.scale(Point(*CAN_C).buffer(1.0, 96), CAN_A * 0.82, CAN_B * 0.80)
    sca = CANOPY_SCALE
    g = unary_union(lobes + [core])
    # sky gaps between lobes (read as an airy crown, not a board)
    gaps = [((-112, 262), 9.0, 6.0, 25), ((104, 270), 8.0, 5.5, -20), ((-20, 312), 7.0, 4.5, 0),
            ((132, 214), 6.5, 4.5, 70)]
    for (x, y), a_, b_, rot in gaps:
        g = g.difference(affinity.rotate(affinity.scale(Point(x, y).buffer(1.0, 32), a_, b_), rot))
    g = fillet(smooth(g, 1.5), 4.0)
    # keep the trunk below the fork clear (the back skin sits there)
    g = g.difference(box(-60, -10, 60, 102)).difference(box(-200, -10, 200, 108).difference(
        affinity.scale(Point(*CAN_C).buffer(1.0, 96), CAN_A, CAN_B)))
    g = affinity.scale(largest(smooth(g, 1.0)), sca, sca, origin=CAN_C)
    return g


CANOPY_SCALE = 0.84


# (name, host layer, centre (u, v), lobes [(dx, dy, r)])
CLUSTERS = [
    ("cluster_left", "trunk_core", (-104, 196), [(-14, 6, 24), (12, 12, 20), (2, -10, 18), (-30, -8, 14), (24, -4, 14)]),
    ("cluster_right", "limb_front_2", (56, 214), [(-10, 8, 22), (14, 2, 20), (0, -14, 16), (-24, -8, 13), (22, 18, 13)]),
    ("cluster_crown", "trunk_core", (-2, 232), [(-14, 4, 20), (12, 6, 19), (0, 16, 15), (-26, -6, 12), (24, -6, 12)]),
]


def cluster_shape(c, lobes):
    g = unary_union([Point(c[0] + dx, c[1] + dy).buffer(r, 40) for dx, dy, r in lobes])
    for k, (dx, dy, r) in enumerate(lobes):          # leafy scallops
        for s in range(4):
            a = 2 * math.pi * (s + hash01(k, s)) / 4
            g = g.union(Point(c[0] + dx + r * math.cos(a), c[1] + dy + r * math.sin(a)).buffer(4.5 + 2 * hash01(s, k),
                                                                                               16))
    return largest(fillet(smooth(g, 1.0), 3.0))


# ------------------------------------------------------------------ leaves
def leaf_outline(L, W):
    """A broad leaf, stem end at x = -L/2, tip at +L/2 (centred), with a short stem stub."""
    pts_u, pts_l = [], []
    n = 40
    for k in range(n + 1):
        s = -1.0 + 2.0 * k / n
        w = W / 2 * max(0.0, 1 - s * s) ** 0.5 * (1.0 - 0.22 * s) * (1.0 + 0.06 * math.cos(3 * s))
        if s > 0.6:
            w *= 1.0 - 0.55 * ((s - 0.6) / 0.4) ** 1.4      # drawn-out tip
        x = s * L / 2
        pts_u.append((x, w))
        pts_l.append((x, -w))
    g = Polygon(pts_u + pts_l[::-1]).buffer(0)
    stem = box(-L / 2 - 6.0, -2.4, -L / 2 + 6, 2.4)
    return smooth(unary_union([g, stem]), 0.8)


def leaf_size(name):
    w = G.text_width(name, FONT, CAP)
    for sz, tmax, L, W in LEAF_SIZES:
        if w <= tmax:
            return sz, L, W
    return None


def name_text(name):
    txt = G.text(name, FONT, CAP, 0.0, 0.0, "center", 0.0)
    cap = G.text("H", FONT, CAP, 0.0, 0.0, "center", 0.0).bounds      # centre the CAP band, not the descenders
    tb = txt.bounds
    return affinity.translate(txt, -(tb[0] + tb[2]) / 2 - 3.0, -(cap[1] + cap[3]) / 2 + 0.6)


def leaf_parts_local(name):
    """(maple leaf, engraving, green companion) in leaf-local coords (stem at -x), plus the pin point."""
    sz, L, W = leaf_size(name)
    leaf = leaf_outline(L, W)
    txt = name_text(name)
    assert txt.within(leaf.buffer(-2.0)), f"name '{name}' does not fit its {sz} leaf"
    vein = unary_union([score([(-L / 2 - 4, 0), (-L / 2 + 6, 0.3)], 0.5),
                        score([(L / 2 - 16, 0.4), (L / 2 - 6, 0.6)], 0.45)]).intersection(leaf.buffer(-0.8))
    comp = affinity.translate(leaf_outline(L * 0.52, W * 0.70), -L / 2 + L * 0.26 - 3, 0)
    pin = (-L / 2 + 3.0, 0.0)
    return sz, leaf, txt, vein, comp, pin


# leaf sites: (centre u, v, tilt deg, stem side -1 left / +1 right, companion turn deg, extra stand-off mm)
RING_K = 0.90


def _ring_sites():
    """Ten leaf sites in a ring round the crown edge (the centre stays open for the limbs and clusters): stems point
    in toward the trunk, names stay within +-24 deg of level."""
    out = []
    for k, (th, rr, extra, turn) in enumerate([(68, 0.80, 6, 30), (112, 0.80, 0, -30), (32, 0.84, 3, -28),
                                               (148, 0.84, 9, 30), (0, 0.86, 2, 30), (180, 0.86, 10, -30),
                                               (-34, 0.80, 5, -28), (214, 0.80, 0, 28), (90, 0.36, 14, 30),
                                               (-90, 0.18, 4, -30)]):
        a = math.radians(th)
        cx = CAN_C[0] + CAN_A * rr * RING_K * math.cos(a)
        cv = CAN_C[1] + CAN_B * rr * RING_K * math.sin(a)
        side = 1 if math.cos(a) < -0.05 else -1          # left half: stem on the right (toward the trunk)
        tilt = max(-24.0, min(24.0, (th if side < 0 else 180 - th) * 0.42)) * (1 if side < 0 else -1)
        if abs(math.cos(a)) <= 0.05:
            side, tilt = (-1 if k % 2 else 1), 0.0
        out.append((cx, cv, tilt, side, turn, extra))
    return out


SITES = _ring_sites()


def leaves():
    """[(name, size, leaf_world2d, eng2d, comp2d, pin(u, v), stand-off extra)] in the canopy (u, v) frame."""
    out = []
    for nm, (cx, cv, tilt, side, turn, extra) in zip(NAMES, SITES):
        sz, leaf, txt, vein, comp, pin = leaf_parts_local(nm)
        comp = affinity.rotate(comp, turn, origin=pin)
        if side > 0:                                     # stem on the right: mirror the leaf, never the text
            leaf, comp, vein = (affinity.scale(g, -1, 1, origin=(0, 0)) for g in (leaf, comp, vein))
            txt = affinity.translate(txt, 6.0, 0)        # the text keeps its shift toward the stem end
            pin = (-pin[0], pin[1])
        assert txt.within(leaf.buffer(-2.0)), f"name '{nm}' does not fit its leaf"
        eng = unary_union([txt, vein])
        f = lambda g: affinity.translate(affinity.rotate(g, tilt, origin=(0, 0)), cx, cv)  # noqa: E731
        pr = affinity.rotate(Point(*pin), tilt, origin=(0, 0))
        out.append((nm, sz, f(leaf), f(eng), f(comp), (pr.x + cx, pr.y + cv), extra))
    return out


# ------------------------------------------------------------------ rings (hero add-on: married years)
RING_R, RING_W, RING_T = 16.0, 4.0, 0.8
RC = RING_R - RING_T / 2
RING_YAW_A = -28.0


def ring_poses():
    hx, hv = RING_HOLE
    x = hx
    y = Y_FRONT["trunk_front"] - 9.0                   # hangs in front of the swing limb
    zA = Z_G + hv - 4.6 - 6.0 - RC                      # wire hook 6 mm below the limb's underside
    zB = zA - 2 * RC + RING_T
    pa = vpose_t(x, y, zA, RING_YAW_A, RING_W, 0.0)
    pb = vpose_t(x, y, zB, RING_YAW_A + 90.0, RING_W, 0.0)
    return (x, y, zA), (x, y, zB), pa, pb


def build():
    parts, comps = [], []
    text_geoms = {}

    # ---- trunk layers
    shapes = {nm: layer_shape(nm) for nm, *_ in LAYERS}
    slots = []
    for i, (nm, mat, t, sc, off, vtop) in enumerate(LAYERS):
        shp = shapes[nm]
        cover = None
        if nm == "trunk_core":
            cover = shapes["trunk_front"]
        elif nm == "trunk_front":
            cover = shapes["trunk_skin_front"]
        eng = bark(nm, shp, cover) if nm != "trunk_back" else None
        if mat == WS6:
            tabx = spine_x(0) + {"trunk_front": -6.0, "trunk_core": 4.0, "trunk_back": -2.0}[nm]
            shp = unary_union([shp, box(tabx - 7.0, -TAB_D, tabx + 7.0, 0.8)])
            slots.append(tab_slot(tabx, TY + off, 0.0, 14.0, t))
        parts.append(Part(nm, mat, shp, engrave=eng if eng is not None and not eng.is_empty else None,
                          poses=[vpose_t(0.0, TY, Z_G, 0.0, t, off)],
                          note=LAYER_NOTES[nm]))

    # ---- canopy
    # ---- limbs at the front and back depths: 3.2 mm walnut pieces rooted on the trunk faces
    for side, host, mat_y in (("front", "trunk_front", Y_FRONT["trunk_front"] - t3), ("back", "trunk_back",
                                                                                     Y_BACK["trunk_back"])):
        for j, c in enumerate(LIMBS[host]):
            g = limb(c)
            if side == "front":
                g = g.difference(shapes["trunk_skin_front"].buffer(0.3))
            g = largest(smooth(g, 0.6))
            land = g.intersection(shapes[host]).area
            assert land >= 120.0, f"limb {side}{j}: glue land {land:.0f}"
            hole = None
            if side == "front" and j == 0:
                g = g.difference(Point(*RING_HOLE).buffer(1.0, 16))
            nm = f"limb_{side}_{j + 1}"
            shapes[nm] = g
            Y_FRONT[nm], Y_BACK[nm] = mat_y, mat_y + t3
            eng = bark_limb(c, g) if side == "front" else None
            parts.append(Part(nm, WS3, g, engrave=eng, poses=[vpose_t(0.0, mat_y, Z_G, 0.0, t3, t3 / 2)],
                              note=f"{side.title()} limb: solid walnut 3.2 mm, rooted on the {host.replace('_', ' ')} "
                                   f"face ({land:.0f} mm2 glue land), sanded round into it"
                                   + ("; bark engraved." if side == "front" else ".")))
    cb = largest(canopy_back())
    y_cb = Y_BACK["trunk_back"] + t3
    hosts = {"canopy_back": (cb, y_cb, t3)}
    parts.append(Part("canopy_back", MS3, cb, poses=[vpose_t(0.0, y_cb, Z_G, 0.0, t3, t3 / 2)],
                      note="Solid maple canopy (3.2 mm), the crown's back layer: lobed leafy outline with four sky "
                           "gaps; glued to the back faces of the back and core limbs; pin holes for the leaves."))
    for nm, host, c, lobes in CLUSTERS:
        g = cluster_shape(c, lobes)
        land = g.intersection(shapes[host]).area
        assert land >= 150.0, f"{nm}: glue land {land:.0f} mm2 < 150"
        yf = Y_FRONT[host] if host != "trunk_core" else Y_FRONT["trunk_core"]
        hosts[nm] = (g, yf - t3, t3)
        parts.append(Part(nm, MS3, g, poses=[vpose_t(0.0, yf - t3, Z_G, 0.0, t3, t3 / 2)],
                          note=f"Solid maple canopy cluster (3.2 mm), glued on the front of the {host.replace('_', ' ')}"
                               f" limbs ({land:.0f} mm2 glue land), shingled over them."))

    # ---- name leaves
    occ = [(shapes[nm], TY + off - t / 2) for nm, mat, t, sc, off, vt in LAYERS]
    occ += [(g, y0) for k, (g, y0, t) in hosts.items()]
    leaf_info = []
    placed = []
    for nm, sz, leaf, eng, comp, pin, extra in leaves():
        foot = unary_union([leaf, comp])
        front = min([y0 for g, y0 in occ if g.intersects(foot.buffer(1.0))] + [y_cb])
        # host: the frontmost plate under the pin
        hk = min([(k, g, y0) for k, (g, y0, t) in hosts.items() if g.contains(Point(*pin))]
                 + [(k, g, Y_FRONT[k]) for k, g in shapes.items() if g.contains(Point(*pin))],
                 key=lambda r: r[2])
        y_host = hk[2]
        y_comp_back = front - 2.0 - extra
        y_leaf_back = y_comp_back - tA
        stand = y_host - y_comp_back
        for p in placed:
            assert not leaf.buffer(-1.0).intersects(p), f"leaf {nm} overlaps another leaf"
        placed.append(leaf)
        parts.append(Part(f"leaf_{nm.lower()}", MS3, leaf, engrave=eng,
                          poses=[vpose_t(0.0, y_leaf_back - t3, Z_G, 0.0, t3, t3 / 2)],
                          note=f"Name leaf ({sz}), solid maple 3.2 mm: '{nm}' at {CAP} mm caps (Fraunces Medium), "
                               "stem and tip vein engraved; brass pin through the stem."))
        parts.append(Part(f"leafgreen_{nm.lower()}", GR, comp,
                          poses=[vpose_t(0.0, y_comp_back - tA, Z_G, 0.0, tA, tA / 2)],
                          note=f"Green companion leaf for '{nm}': translucent green cast acrylic 3 mm, not engraved "
                               "(rule 15); on the same brass pin, behind the name leaf."))
        text_geoms[f"leaf_{nm.lower()}"] = name_text(nm)
        px, pv = pin
        # brass stem (tube spacer) from the host face to the companion; pin through all
        comps.append(Component(f"stem_{nm.lower()}", "cyl", (1.2, max(stand, 0.5)), "brass",
                               [Pose((px, y_comp_back, Z_G + pv), (90.0, 0.0, 180.0))],
                               note="3/32 in brass tube stand-off (stem)."))
        comps.append(Component(f"pinhead_{nm.lower()}", "cyl", (1.5, 0.8), "brass",
                               [Pose((px, y_leaf_back - t3 - 0.8, Z_G + pv), (90.0, 0.0, 180.0))],
                               note="Brass escutcheon pin head (#18 x 1 in) on the leaf face."))
        leaf_info.append(dict(name=nm, size=sz, standoff_mm=round(stand, 1), host=hk[0]))

    # ---- base
    plinth = rrect(-PX, -PY, PX, PY, 18.0)
    plinth_top = plinth.difference(unary_union(slots))
    parts.append(Part("plinth_lower", WS6, plinth, poses=[Pose((0, 0, 0))],
                      note="Solid walnut plinth, lower layer (224 x 124, 18 mm corners): the floor of the sockets."))
    parts.append(Part("plinth_stripe", MS3, plinth, poses=[Pose((0, 0, Z_STRIPE))],
                      note="Solid maple stripe (3.2 mm), flush: the pale laminate line round the plinth."))
    parts.append(Part("plinth_upper", WS6, plinth_top, poses=[Pose((0, 0, Z_UP))],
                      note="Solid walnut plinth, upper layer, flush: blind sockets for the three trunk tabs. With the "
                           "stripe and the lower layer it makes the 16.0 mm face for the brass family band."))
    knoll = knoll_shape().difference(unary_union(slots))
    parts.append(Part("knoll", MS3, knoll, poses=[Pose((0, 0, Z_PL))],
                      note="Solid maple knoll (3.2 mm), the step the tree stands on: a soft organic outline with root "
                           "lobes; slots for the trunk tabs."))
    band, txt = band_geom()
    text_geoms["family_band"] = txt
    parts.append(Part("family_band", BR, band, engrave=txt, cut=False,
                      poses=[Pose((0, -PY, (Z_PL - BAND_H) / 2), (90.0, 0.0, 0.0))],
                      note=f"Brass band {BAND_W:.0f} x {BAND_H:.0f} x 0.8 mm (bought engraving-brass blank, sheared), "
                           f"marked dark by fibre laser: '{FAMILY.upper()}' ({CAP} mm caps). Thin CA on the plinth "
                           "front."))

    # ---- rings + wire
    ann = Point(0, 0).buffer(RING_R, 128).difference(Point(0, 0).buffer(RING_R - RING_T, 128))
    (xa, ya, za), (xb, yb, zb), pa, pb = ring_poses()
    parts.append(Part("ring_a", RING, ann, cut=False, thickness=RING_W, poses=[pa],
                      note="Brass band A (32 mm, sliced from brass tube), hanging from the swing limb on a brass "
                           "wire hook."))
    parts.append(Part("ring_b", RING, ann, cut=False, thickness=RING_W, poses=[pb],
                      note="Brass band B, saw-slit once, sprung through A and the slit closed with epoxy (no "
                           "solder); hangs from A, turned 90 deg."))
    hx, hv = RING_HOLE
    ztop = za + RING_R
    zl = Z_G + hv
    comps.append(Component("ring_wire", "cyl", (0.5, zl - ztop + 0.5), "brass", [Pose((xa, ya, ztop - 0.3))],
                           note="0.040 in brass wire hook: through the swing limb's hole, down to ring A."))
    comps.append(Component("ring_wire_loop", "cyl", (0.5, Y_BACK["trunk_front"] - ya + 1.0), "brass",
                           [Pose((xa, ya, zl), (-90.0, 0.0, 0.0))], note="The wire's turn through the limb."))
    return parts, comps, dict(text=text_geoms, leaves=leaf_info)


def knoll_shape():
    g = affinity.scale(Point(0, 0).buffer(1.0, 96), 86.0, 40.0)
    g = affinity.translate(g, 0.0, TY + 2.0)
    lobes = [((-70, TY - 8), 20), ((64, TY - 10), 18), ((-40, TY - 30), 16), ((30, TY - 30), 17), ((80, TY + 20), 14),
             ((-82, TY + 22), 13)]
    g = unary_union([g] + [Point(x, y).buffer(r, 40) for (x, y), r in lobes])
    return largest(fillet(smooth(g, 2.0), 8.0))


def band_geom():
    txt = G.text(FAMILY.upper(), FONT, CAP, 0.0, 0.0, "center", 0.0)
    tb = txt.bounds
    assert tb[2] - tb[0] <= BAND_W - 12.0, f"band text {tb[2] - tb[0]:.1f} mm too long"
    txt = affinity.translate(txt, -(tb[0] + tb[2]) / 2, BAND_H / 2 - (tb[1] + tb[3]) / 2)
    return box(-BAND_W / 2, 0, BAND_W / 2, BAND_H), txt


LAYER_NOTES = {
    "trunk_skin_front": "Trunk front skin: solid walnut 3.2 mm, the narrowest contour (60 %), trunk and root flare "
                        "only, tapering into the layer behind; bark furrows and two knots engraved. Glued on.",
    "trunk_front": "Trunk front layer: solid walnut 6.4 mm contour (86 %) with the low swing limb (wire hole for the "
                   "rings) and the front-right limb; bark engraved. Tab into the plinth.",
    "trunk_core": "Trunk core layer: solid walnut 6.4 mm, full contour with root flare, both main limbs, the leader "
                  "and two sub-branches; bark engraved where it shows. Tab into the plinth.",
    "trunk_back": "Trunk back layer: solid walnut 6.4 mm contour (86 %) with the back-left leader and the long "
                  "back-right limb. Tab into the plinth.",
    "trunk_skin_back": "Trunk back skin: solid walnut 3.2 mm (60 %), trunk and root flare only. Glued on.",
}

ASSEMBLY = [
    "Workshop: Trunk: glue the five trunk layers face to face on the engraved registration (skin, front, core, back, "
    "skin); clamp 30 min. Sand every layer step round (1 mm) into its neighbour, 120 then 220 grit; oil.",
    "Workshop: Canopy: glue the maple canopy to the back faces of the back and core limbs, and the three maple "
    "clusters to the front of their limbs (wood glue, weighted 20 min).",
    "Workshop: Rings: saw-slit ring B, twist it open along its axis, pass ring A through, twist closed, epoxy the "
    "slit; polish and lacquer. Bend the brass wire hook.",
    "Workshop: Family band: mark the text dark by fibre laser, shear to size.",
    "Customer: Glue the lower walnut layer, the maple stripe and the upper walnut layer flush; clamp 20 min.",
    "Customer: Glue the maple knoll on top, slots over the sockets.",
    "Customer: Push the tree's three tabs down through the knoll into the sockets (a drop of glue in each).",
    "Customer: Leaves: for each name, thread the brass pin through the maple name leaf, the green companion leaf and "
    "its brass stem tube, and press it into its hole in the canopy (a drop of CA on the pin tip).",
    "Customer: Hook the rings' wire through the swing limb's hole and close the loop. Band: thin CA on the plinth "
    "front.",
]

EXTRAS_COST = 9.0
EXTRAS = (EXTRAS_COST, "10 brass escutcheon pins + 10 brass tube stems cut from 3/32 in tube (~$1.60), 150 mm brass "
                       "wire (~$0.20), wood glue + CA + 5-min epoxy + hardwax oil (~$1.60), 4 felt pads (~$0.40), "
                       "box with die-cut foam for the tree and the leaves (~$4.90), care card (~$0.30) (ESTIMATE)")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


@product
def tree_of_life_sculpture():
    parts, comps, info = build()
    n_pieces = sum(len(G.polys(p.shape)) * p.qty for p in parts)
    summary = ("Tree of Life: a sculpted walnut tree (five sanded contour layers, limbs at three depths, engraved "
               "bark) on a maple knoll, its maple canopy carrying a maple leaf for every name, each with a green "
               "companion leaf on a brass stem. Two interlocked brass rings hang from the low limb. Stepped walnut / "
               "maple / walnut base with a brass family band.")
    return Product(
        SLUG, "Tree of Life Sculpture", PRICE, "family", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["2 x brass band 32 mm (sliced brass tube, interlocked; costed as bought blanks)",
                  "10 brass escutcheon pins + 10 brass tube stems; brass wire hook",
                  "Wood glue, CA, 5-min epoxy, hardwax oil; 4 felt pads; box with die-cut foam"],
        assembly=ASSEMBLY,
        sample_text=FAMILY.upper() + " / " + ", ".join(NAMES),
        personalization="Family name (band) and one first name per leaf (8-16 leaves).",
        process_notes=f"{len(parts)} distinct parts, {n_pieces} pieces.")


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(len(G.polys(p.shape)) * p.qty for p in parts), "pieces")
    for li in info["leaves"]:
        print(li)
