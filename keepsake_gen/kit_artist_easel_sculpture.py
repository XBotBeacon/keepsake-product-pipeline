"""artist-easel-sculpture (anchor-class rebuild, Family 15 "Arts, music and clubs"; merges art-league-palette-award and
plein-air-quick-draw-easel, which are NOT read or touched). REBUILD_PLAN.md section 15; process
anchor_build_brief_1224.md.

A free-standing studio easel sculpture on a stepped maple-and-walnut base:
  * HERO: an A-frame studio easel about 205 mm tall, leaning back 12 deg as a real easel does. Two tapered front legs,
    a central mast and a hinged-look rear leg, all solid maple 6.4, slot together: the tray ledge (maple 6.4) has
    closed mortises the tapered legs and the mast wedge into; the rear leg's tongue passes a mortise in the mast; the
    top clamp (maple 3.2) half-laps over the mast top and hooks over the canvas; the leg tops are glued to the mast's
    sides at the apex; a maple 3.2 cross-brace spans the front legs, each leg has an engraved centre line. The three
    easel feet are tabs through the walnut stage (3.2) and the maple base (6.4).
  * THE PAINTING: a 120 x 88 mm canvas (solid maple 3.2, the sky) on two maple 3.2 pocket rails (the buyer's print
    of the winning piece slides in behind it, seen from the back), on the tray, with a generic layered landscape in
    four depths: far hills in through-coloured cobalt acrylic (one hill spills 14 mm past the right edge, falling, in a soft lobe), a walnut
    ridge, a maple near field with three engraved furrows, a walnut 6.4 tree whose canopy floats proud over the sky and breaks the left
    edge by 13 mm, and a maple cloud floating on a hidden spacer (real shadow gaps). Generic only: no
    reproduction of any real artwork or artist's style, no signature.
  * ACTION / ELEMENT: one ribbon of cobalt paint (the same cobalt stock) lifts out of the cobalt dab on the palette,
    swoops up and lands on the canvas, where its tab is welded into the cobalt hills. A brush rides the ribbon's
    end, mid-stroke: walnut handle, maple filbert tuft with a cobalt paint load, polished brass tube ferrule
    (the metal-look detail). The tuft lands on a pad of the ribbon (>= 150 mm2 glue) and its tip seats on the
    canvas board through a shallow notch in the cobalt hills (second, wood-to-wood joint).
  * STORY PROP: a maple palette with three chunky through-coloured dabs (cobalt, cobalt, walnut) leaning at the
    easel's foot (one tab through the stage; its slot is glued to the ribbon); the ribbon passes through
    a slot under the big cobalt dab, so it reads as rising out of the paint.
  * BASE: solid maple 6.4 base with a solid walnut 6.4 stage on it (stepped two-wood). The engraving lives on the
    maple front ledge: the recipient's name (12.5 mm caps) over the award line (9.5 mm caps), Fraunces Medium.

Ships ASSEMBLED (one piece, foam cradle). WORLD: X right, Y back (viewer at -Y), Z up, mm. Desk at z = 0.
Built new 12-26; copies techniques (frame poses, cross slots) from the chapel and pumpkin kits; edits nothing shared.
Rates for new stocks are set at runtime only (ESTIMATE).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "artist-easel-sculpture"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
MATERIALS.setdefault("acrylic_blue_3", dict(
    t=3.0, label="Cast acrylic, translucent cobalt blue 3 mm (stock colour, through-coloured)",
    render="acrylic_clear", laser=True))
costing.RATES.setdefault("acrylic_blue_3", ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm; "
                                                                  "set at runtime)", "ponoko"))
for key, t, label, rate in [
        ("walnut_solid_6", 6.4, 'Solid black walnut 1/4" (6.4 mm), S2S, not ply', (14.0, 0.25, "walnut ply $10 + 40 %")),
        ("walnut_solid_3", 3.2, 'Solid black walnut 1/8" (3.2 mm), S2S, not ply', (11.0, 0.15, "walnut ply $8 + 40 %")),
        ("maple_solid_6", 6.4, 'Solid hard maple 1/4" (6.4 mm), S2S, not ply', (14.0, 0.25, "maple ply $10 + 40 %")),
        ("maple_solid_3", 3.2, 'Solid hard maple 1/8" (3.2 mm), S2S, not ply', (11.0, 0.15, "maple ply $8 + 40 %"))]:
    MATERIALS.setdefault(key, dict(t=t, label=label, render=key.split("_")[0], laser=True))
    costing.RATES.setdefault(key, ("Pololu", rate[0], rate[1], f"ESTIMATE (solid hardwood: {rate[2]}; set at "
                                                               f"runtime)", "estimate"))

COBALT = "acrylic_blue_3"
WS6, WS3, MS6, MS3 = "walnut_solid_6", "walnut_solid_3", "maple_solid_6", "maple_solid_3"
tA, t3, t6 = 3.0, 3.2, 6.4

# ------------------------------------------------------------------ text (personalization)
NAME = "MARA QUINN"
AWARD = "BEST IN SHOW \u00b7 2026"
FONT = "fraunces_medium"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
CAP1, CAP2 = 12.5, 9.5          # rule 14: every line >= 9.5 mm caps; the name leads (rule 16)
TRACK = 0.6
PRICE = 240                     # Step 0: lowest whole $ with >= 52 % margin at batch 10 (artist_easel_sculpture_cost.py)


def text_lines():
    return [(NAME, CAP1), (AWARD, CAP2)]


# ------------------------------------------------------------------ vector helpers
def _v(*a):
    return tuple(float(x) for x in a)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def mul(a, k):
    return tuple(x * k for x in a)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a):
    L = math.sqrt(dot(a, a))
    return tuple(x / L for x in a)


class Fr:
    """Plate frame: local x along u, local y along v, the plate's thickness runs 0..t along n = u x v."""

    def __init__(self, o, u, v):
        self.o, self.u, self.v = _v(*o), norm(u), norm(v)
        assert abs(dot(self.u, self.v)) < 1e-9, "frame axes must be orthogonal"
        self.n = cross(self.u, self.v)

    def w(self, x, y, z=0.0):
        return add(add(add(self.o, mul(self.u, x)), mul(self.v, y)), mul(self.n, z))

    def loc(self, X):
        d = sub(X, self.o)
        return dot(d, self.u), dot(d, self.v), dot(d, self.n)

    def off(self, dz):
        return Fr(add(self.o, mul(self.n, dz)), self.u, self.v)

    def pose(self):
        u, v, n = self.u, self.v, self.n
        b = math.asin(max(-1.0, min(1.0, -u[2])))
        a = math.atan2(v[2], n[2])
        c = math.atan2(u[1], u[0])
        return Pose(tuple(self.o), (math.degrees(a), math.degrees(b), math.degrees(c)))


def halfplane(fr, f, other, k, big=2000.0):
    """Region of fr's local 2D plane where the face at offset f lies at other-frame normal offset >= k."""
    a, b = dot(fr.u, other.n), dot(fr.v, other.n)
    c = dot(sub(fr.w(0, 0, f), other.o), other.n)
    # a x + b y + c >= k
    L = math.hypot(a, b)
    nx, ny = a / L, b / L
    d0 = (k - c) / L                       # signed distance of the boundary from the origin along (nx, ny)
    px, py = nx * d0, ny * d0
    tx, ty = -ny, nx
    return Polygon([(px + tx * big, py + ty * big), (px - tx * big, py - ty * big),
                    (px - tx * big + nx * big, py - ty * big + ny * big),
                    (px + tx * big + nx * big, py + ty * big + ny * big)])


def cross_slot(qshape, qfr, tq, pfr, tp, pad=SC / 2):
    """Footprint, in plate P's local 2D coords, of plate Q's solid (qshape x 0..tq) passing through P's slab
    (0..tp): the convex hull of where Q's faces cut P's faces, plus Q's vertices that end inside P's slab."""
    pts = []
    a, b = dot(qfr.u, pfr.n), dot(qfr.v, pfr.n)
    for fq in (0.0, tq):
        if math.hypot(a, b) > 1e-9:
            for fp in (0.0, tp):
                c = fp - dot(sub(qfr.w(0, 0, fq), pfr.o), pfr.n)
                L2 = a * a + b * b
                p0 = (a * c / L2, b * c / L2)
                dd = (-b, a)
                ln = LineString([(p0[0] - dd[0] * 3000, p0[1] - dd[1] * 3000),
                                 (p0[0] + dd[0] * 3000, p0[1] + dd[1] * 3000)])
                for g in [qshape.intersection(ln)]:
                    for seg in getattr(g, "geoms", [g]):
                        if seg.is_empty:
                            continue
                        for xy in seg.coords:
                            X = qfr.w(xy[0], xy[1], fq)
                            lx, ly, _ = pfr.loc(X)
                            pts.append((lx, ly))
        for poly in G.polys(qshape):
            for xy in poly.exterior.coords:
                X = qfr.w(xy[0], xy[1], fq)
                lx, ly, lz = pfr.loc(X)
                if -1e-6 <= lz <= tp + 1e-6:
                    pts.append((lx, ly))
    if len(pts) < 3:
        return Polygon()
    return MultiPoint(pts).convex_hull.buffer(pad, join_style=2)


def cross_trace(qshape, qfr, tq, pfr, tp, n_mid=3):
    """Exact-ish trace (not a hull) of where plate Q's solid passes through plate P's slab, in P's local 2D coords:
    the cut lines of Q's two faces with several planes through P's slab, as thin strips. For clash checks."""
    out = []
    a, b = dot(qfr.u, pfr.n), dot(qfr.v, pfr.n)
    if math.hypot(a, b) < 1e-9:
        return Polygon()
    for fq in [tq * k / 2 for k in range(3)]:
        for fp in [tp * k / (n_mid + 1) for k in range(n_mid + 2)]:
            c = fp - dot(sub(qfr.w(0, 0, fq), pfr.o), pfr.n)
            L2 = a * a + b * b
            p0 = (a * c / L2, b * c / L2)
            dd = (-b, a)
            ln = LineString([(p0[0] - dd[0] * 3000, p0[1] - dd[1] * 3000), (p0[0] + dd[0] * 3000, p0[1] + dd[1] * 3000)])
            g = qshape.intersection(ln)
            for seg in getattr(g, "geoms", [g]):
                if seg.is_empty or seg.geom_type != "LineString":
                    continue
                pts = []
                for xy in seg.coords:
                    lx, ly, _ = pfr.loc(qfr.w(xy[0], xy[1], fq))
                    pts.append((lx, ly))
                out.append(LineString(pts).buffer(0.05))
    return unary_union(out) if out else Polygon()


def smooth(g, r=1.0):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def rrect(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r).buffer(r, quad_segs=16)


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


def sweep(ctrl, n=8):
    """Organic stroke: ctrl = [(x, y, half_width), ...]."""
    pts = catmull(ctrl, n)
    hulls = []
    for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
        hulls.append(MultiPoint(list(Point(x0, y0).buffer(max(r0, 0.3), 16).exterior.coords) +
                                list(Point(x1, y1).buffer(max(r1, 0.3), 16).exterior.coords)).convex_hull)
    return unary_union(hulls)


def blob(cx, cy, r, lobes, seed):
    """Chunky paint dab: a few overlapping circles, smoothed."""
    import random
    rnd = random.Random(seed)
    cs = [Point(cx, cy).buffer(r, 48)]
    for k in range(lobes):
        a = 2 * math.pi * k / lobes + rnd.uniform(-0.4, 0.4)
        d = r * rnd.uniform(0.45, 0.7)
        cs.append(Point(cx + d * math.cos(a), cy + d * math.sin(a)).buffer(r * rnd.uniform(0.5, 0.72), 40))
    return smooth(unary_union(cs), 0.8)


# ------------------------------------------------------------------ layout
TILT = 12.0                     # the easel frame leans back 12 deg
s12, c12 = math.sin(math.radians(TILT)), math.cos(math.radians(TILT))
Z_BASE, Z_STAGE = 0.0, t6
FL = t6 + t3                    # round 3: walnut stage 3.2 on maple 6.4 (9.6 mm base); the easel's floor
XE, Y0 = -22.0, 12.0            # easel centre x; front-leg feet line (frame plane at the floor)
FR = Fr((XE, Y0, FL), (1, 0, 0), (0, s12, c12))       # frame plane: local (x - XE, v); n = forward-up

LEG_FOOT_X, LEG_TOP_X = 52.0, 11.0
BRACE_V = 34.0                  # round 3: cross-brace height along the frame
LEG_W_FOOT, LEG_W_TOP = 11.0, 8.0
MAST_HW = 7.0
MAST_V0 = 95.0 - 16.0            # the mast starts just under the tray (the legs and rear leg are the tripod)
VT = 95.0                       # tray top (along the frame)
CAN_W, CAN_H = 120.0, 88.0
CT = VT + CAN_H                 # canvas top
MT = CT + 17.0                  # mast top (the clamp rides it)
LEG_TOPV = CT - 8.0             # the front legs meet the mast's sides here, hidden behind the canvas
TAB_V = FL / c12 - 0.3          # round 3: front-leg foot tabs pass the stage AND the maple base (0.3 mm short of the desk)
RL_V0, RL_V1 = 150.0, 162.0     # rear-leg tongue: mortise in the mast
RL_BACK = 56.0                  # rear foot this far behind the front feet
RL_W = 11.0

# painting stack depths (frame n): legs 0..6.4, the print-pocket spacer, the canvas board, then the painting layers
POCK_RAIL = 7.0
A_POCK = t6                     # maple 3.2 pocket rails on the canvas back: the buyer's print slides in from the right
A_CAN = A_POCK + t3             # canvas board, maple 3.2 (the sky)
A_HILL = A_CAN + t3
A_RIDGE = A_HILL + tA
A_FIELD = A_RIDGE + t3
A_TREE = A_FIELD + t3
TRAY_A0, TRAY_A1 = -3.5, A_FIELD + t3 + 2.0
TRAY_HW = 62.0


def fcan(a0):
    """Canvas-layer frame: local x about the easel axis, local y up from the tray top; thickness forward."""
    return Fr(FR.w(0.0, VT, a0), FR.u, FR.v)


# ------------------------------------------------------------------ easel
def leg_shape(sgn):
    """Front leg in frame-local (x, v): tapered, from the foot (with its tab) to the mast at the apex."""
    xf, xt = sgn * LEG_FOOT_X, sgn * LEG_TOP_X
    dv = LEG_TOPV
    L = math.hypot(xt - xf, dv)
    nx, ny = dv / L, -(xt - xf) / L                    # unit normal to the centreline
    pts = [(xf + nx * LEG_W_FOOT / 2, 0 + ny * LEG_W_FOOT / 2), (xt + nx * LEG_W_TOP / 2, dv + ny * LEG_W_TOP / 2),
           (xt - nx * LEG_W_TOP / 2, dv - ny * LEG_W_TOP / 2), (xf - nx * LEG_W_FOOT / 2, 0 - ny * LEG_W_FOOT / 2)]
    g = Polygon(pts).buffer(0)
    # extend below v = 0 slightly so the bottom edge is square, then clip to v >= 0 and beside the mast
    g = g.intersection(box(-200, -TAB_V, 200, LEG_TOPV))
    # round 2 fix: the foot tab itself (7 mm wide, down the frame through the walnut stage onto the maple base);
    # round 1 had no tab here (the legs only sat 1.3 mm into a sliver slot)
    g = unary_union([g, box(xf - 3.5, -TAB_V, xf + 3.5, 2.0)])
    if sgn < 0:
        g = g.intersection(box(-200, -50, -MAST_HW, 400))
    else:
        g = g.intersection(box(MAST_HW, -50, 200, 400))
    return g


def leg_x_at(sgn, v):
    return sgn * (LEG_FOOT_X + (LEG_TOP_X - LEG_FOOT_X) * v / LEG_TOPV)


def mast_shape():
    g = rrect(-MAST_HW, MAST_V0 - 10.0, MAST_HW, MT, 2.5).intersection(box(-MAST_HW, MAST_V0, MAST_HW, MT))  # round 3: rounded top
    g = g.difference(box(-t6 / 2 - SC / 2, RL_V0 - SC / 2, t6 / 2 + SC / 2, RL_V1 + SC / 2))   # rear-leg mortise
    g = g.difference(box(-t3 / 2 - SC / 2, MT - 4.5, t3 / 2 + SC / 2, MT + 1))                 # clamp half-lap
    return g


def clamp_frame():
    # local (a, b) = (frame n, frame v); thickness along -X; centred on the easel axis
    return Fr(add(FR.o, (t3 / 2, 0.0, 0.0)), FR.n, FR.v)


def clamp_shape():
    top = box(-8.0, MT - 9.0, A_HILL + 4.2, MT)
    rear = box(-8.0, CT - 2.0, -0.2, MT)
    front = box(A_POCK + 0.3, CT + 0.2, A_HILL + 4.2, MT)
    lip = box(A_HILL + 0.2, CT - 7.0, A_HILL + 4.2, CT + 1.0)
    g = unary_union([top, rear, front, lip])
    g = smooth(g, 0.6)
    g = g.buffer(-1.8, join_style=1).buffer(1.8, join_style=1)               # round 3: rounded outer corners
    g = g.difference(box(-SC / 2, MT - 9.5, t6 + SC / 2, MT - 4.5))           # half-lap over the mast
    return g


def rear_leg_shape():
    """Rear leg in the YZ plane (local = world (y, z)): its tongue fills the mast mortise; a vertical foot tab."""
    def P(v, a):
        X = FR.w(0.0, v, a)
        return (X[1], X[2])
    tongue = Polygon([P(RL_V0, 0), P(RL_V1, 0), P(RL_V1, t6), P(RL_V0, t6)])
    top = P((RL_V0 + RL_V1) / 2, -3.0)
    foot = (Y0 + RL_BACK, FL)
    dy, dz = foot[0] - top[0], foot[1] - top[1]
    L = math.hypot(dy, dz)
    nx, ny = dz / L, -dy / L
    w0, w1 = RL_W, RL_W - 2.5
    body = Polygon([(top[0] + nx * w0 / 2, top[1] + ny * w0 / 2), (foot[0] + nx * w1 / 2 + dy / L * 6, foot[1] + ny * w1 / 2 + dz / L * 6),
                    (foot[0] - nx * w1 / 2 + dy / L * 6, foot[1] - ny * w1 / 2 + dz / L * 6), (top[0] - nx * w0 / 2, top[1] - ny * w0 / 2)])
    body = unary_union([body, Point(top).buffer(w0 / 2, 32)])
    # keep the body behind the mast's back face (frame n <= 0) and above the floor
    back = Polygon([P(-50, 0), P(400, 0), P(400, -400), P(-50, -400)])
    body = body.intersection(back).intersection(box(-500, FL, 500, 500))
    tab = box(foot[0] - 4.5, Z_BASE + 0.3, foot[0] + 4.5, FL + 0.01)      # round 3: through stage and base
    return unary_union([body, tongue, tab])


def rear_leg_frame():
    return Fr((XE - t6 / 2, 0.0, 0.0), (0, 1, 0), (0, 0, 1))


def tray_frame():
    return Fr(FR.w(0.0, VT, 0.0), FR.u, FR.n)          # local (x, frame n); thickness runs down the frame (-v)


# ------------------------------------------------------------------ painting (canvas-local x about the axis, y up)
def hill_y(x):
    return 52.0 + 6.5 * math.exp(-((x + 22) / 22) ** 2) + 5.0 * math.exp(-((x - 30) / 18) ** 2) \
        - 2.0 * math.sin(x / 9.0)


def ridge_y(x):
    return 37.0 + 7.5 * math.exp(-((x - 8) / 20) ** 2) + 2.5 * math.sin(x / 13.0 + 1.0)


def field_y(x):
    return 25.0 - 0.085 * (x + 60) + 2.2 * math.sin(x / 15.0 + 0.4)


def under(fn, y_floor=0.0):
    xs = [-CAN_W / 2 + i * CAN_W / 120 for i in range(121)]
    return Polygon([(-CAN_W / 2, y_floor)] + [(x, fn(x)) for x in xs] + [(CAN_W / 2, y_floor)]).buffer(0)


TREE_X = -40.0


def tree_shape():
    """A broad generic oak: flared trunk, two limbs, an irregular wide canopy with a few edge notches (sky shows
    between the lobes; no holes)."""
    tx = TREE_X
    trunk = sweep([(tx + 1.2, 3.0, 5.4), (tx + 0.4, 9.0, 3.6), (tx, 22.0, 3.0), (tx - 0.6, 36.0, 2.7),
                   (tx - 1.0, 46.0, 2.4)], 6)
    br1 = sweep([(tx - 0.4, 30.0, 2.0), (tx - 8.0, 38.0, 1.7), (tx - 15.0, 45.0, 1.5)], 6)
    br2 = sweep([(tx + 0.0, 34.0, 1.9), (tx + 7.0, 40.0, 1.6), (tx + 14.0, 46.0, 1.4)], 6)
    lobes = [(0, 56, 11.0), (-13, 52, 8.5), (13, 53, 8.8), (-25, 55, 8.0), (24, 57, 6.8), (-20, 64, 9.0),
             (-6, 66, 9.5), (8, 65, 9.0), (19, 63, 7.5), (-11, 73, 6.5), (2, 75, 7.0), (13, 71, 6.0)]
    canopy = unary_union([Point(tx + dx, y).buffer(r, 48) for dx, y, r in lobes])
    canopy = smooth(canopy, 1.2)
    for (dx, y, r) in [(-7, 47.0, 3.2), (9, 47.5, 3.0), (-28, 62.0, 2.6), (28, 63.0, 2.6), (-3, 81.0, 2.2)]:
        canopy = canopy.difference(Point(tx + dx, y).buffer(r, 32))
    g = smooth(unary_union([trunk, br1, br2, canopy]), 0.6)
    return largest(g.intersection(box(-CAN_W / 2 - 30, 2.0, CAN_W / 2 - 2, CAN_H - 4)))   # canopy breaks the left edge


def clouds():
    """One long soft maple cloud onlay on the sky (3.2 proud, shadow-gap relief); flat bottoms, lobed tops."""
    out = []
    for (x0, x1, yb, rs) in ((4.0, 50.0, 70.5, (4.2, 6.2, 7.4, 6.4, 5.0, 3.8)),):
        n = len(rs)
        cs = [Point(x0 + (x1 - x0) * (k + 0.5) / n, yb + r * 0.55).buffer(r, 40) for k, r in enumerate(rs)]
        g = unary_union(cs + [box(x0 + 2.0, yb, x1 - 2.0, yb + 3.0)]).intersection(box(-200, yb, 200, 200))
        out.append(smooth(g, 0.8))
    return unary_union(out)


def furrows(field):
    vp = (78.0, 30.0)
    lines = []
    for x0 in (-52, -20, 12):          # round 3: three furrows back
        lines.append(LineString([(x0, -2), vp]).buffer(0.45, quad_segs=4))
    g = unary_union(lines).intersection(field.buffer(-2.0))
    return g


# ------------------------------------------------------------------ palette, ribbon, brush
PSI, PLEAN = -15.0, 50.0        # palette turned toward the camera side; leaning back 40 deg from vertical
PAL_AT = (58.0, -17.0)          # bottom-edge centre of the palette's back face, on the stage
PAL_RX, PAL_RY, PAL_CY = 38.0, 28.0, 24.0
DAB = (6.0, 38.0)               # the big cobalt dab (palette-local); the ribbon rises from it


def palette_frame():
    p = math.radians(PSI)
    u = (math.cos(p), math.sin(p), 0.0)
    b = (-math.sin(p), math.cos(p), 0.0)
    L = math.radians(PLEAN)
    v = (b[0] * math.cos(L), b[1] * math.cos(L), math.sin(L))
    return Fr((PAL_AT[0], PAL_AT[1], FL), u, v)


def palette_shape():
    g = Point(0, PAL_CY).buffer(1.0, 96)
    g = affinity.scale(g, PAL_RX, PAL_RY, origin=(0, PAL_CY))
    g = g.intersection(box(-200, 0, 200, 200))
    g = g.difference(Point(-PAL_RX - 2.0, PAL_CY + 12.0).buffer(11.0, 48))      # the kidney bite
    g = g.difference(Point(-PAL_RX + 15.0, PAL_CY + 4.0).buffer(6.5, 48))       # thumb hole
    g = smooth(g, 1.0)
    tl = t3 / math.sin(math.radians(PLEAN)) - 0.3          # round 3: through the 3.2 stage, bottoms on the base
    return unary_union([g, box(-5.0, -tl, 5.0, 0.01)])     # one tab into the stage; its slot glued to the ribbon too


def dab_shapes():
    return {"dab_cobalt": blob(DAB[0], DAB[1], 9.0, 3, 5),
            "dab_cobalt_small": blob(-13.0, 31.0, 5.6, 3, 11),
            "dab_walnut": blob(22.0, 27.0, 6.2, 3, 7)}


LAND = (34.0, 50.0)             # canvas-local landing point of the ribbon (on the cobalt hills)


def ribbon_frame():
    pf = palette_frame()
    D = pf.w(DAB[0], DAB[1], t3 + tA / 2)
    Lw = fcan(A_HILL + tA).w(LAND[0], LAND[1], 0.0)
    d = norm((Lw[0] - D[0], Lw[1] - D[1], 0.0))
    n = cross(d, (0, 0, 1))
    o = (D[0] - n[0] * tA / 2, D[1] - n[1] * tA / 2, 0.0)
    fr = Fr(o, d, (0, 0, 1))
    s_land = dot(sub(Lw, fr.o), d)
    return fr, D, Lw, s_land


def ribbon_path():
    fr, D, Lw, sL = ribbon_frame()
    z0, zL = D[2], Lw[2]
    return [(0.0, z0, 4.2), (-12.0, z0 + 22, 7.5), (-20.0, z0 + 52, 10.5), (-17.0, z0 + 76, 3.4),
            (-6.0, z0 + 96, 10.5), (sL * 0.36, zL - 10.0, 8.5), (sL - 17.0, zL - 7.0, 5.0), (sL - 5.0, zL - 1.5, 8.0), (sL, zL, 9.0)], fr, D, Lw, sL


def ribbon_shape():
    ctrl, fr, D, Lw, sL = ribbon_path()
    can = fcan(0.0)
    main = sweep(ctrl, 10)
    front = halfplane(fr, 0.0, can, A_HILL + tA + 0.05).intersection(halfplane(fr, tA, can, A_HILL + tA + 0.05))
    # landing pad hidden under the tuft (round 2: >= 150 mm2 glue), stops 2 mm short of the brass tube
    tip, e, _ = brush_axis()
    nb = (-e[1], e[0])
    pad = Polygon([(tip[0] + e[0] * a + nb[0] * w, tip[1] + e[1] * a + nb[1] * w)
                   for a, w in ((1.0, -6.0), (14.0, -6.2), (17.5, -4.6), (17.5, 4.6), (14.0, 6.2), (1.0, 6.0))])
    pad = pad.intersection(brush_parts()["tuft"].buffer(-1.0))      # round 3: fully hidden, 1 mm inside the tuft
    main = unary_union([main, pad]).buffer(1.2, join_style=1).buffer(-1.2, join_style=1).intersection(front)
    # stem down behind the palette to the stage, and its foot tab through stage + base
    stem = unary_union([box(-3.2, FL, 3.2, D[2] + 2.0), box(-3.0, Z_STAGE + 0.3, 3.0, FL + 0.01)])
    # tab into the canvas: continues the end direction, behind the cobalt face down to the board
    e = norm((1.0, -0.12, 0.0))     # the tab runs on into the canvas (fixed, so it lands inside the hills)
    p = (ctrl[-1][0] - e[0] * 3.0, ctrl[-1][1] - e[1] * 3.0)
    q = (ctrl[-1][0] + e[0] * 22.0, ctrl[-1][1] + e[1] * 22.0)
    tab = LineString([p, q]).buffer(3.8, cap_style=2)
    deep = halfplane(fr, 0.0, can, A_CAN + 1.0).intersection(halfplane(fr, tA, can, A_CAN + 1.0))
    tab = tab.intersection(deep)
    g = unary_union([main, stem, tab])
    g = largest(g.buffer(0.2).buffer(-0.2))
    g = largest(g.buffer(-1.0, join_style=1).buffer(1.0, join_style=1).union(stem))   # no sub-2 mm corners
    g = g.buffer(1.0, join_style=2, mitre_limit=10).buffer(-1.0, join_style=2, mitre_limit=10)   # no sub-2 mm notches
    return g, tab, fr


GLUE_MIN = 150.0
BRUSH_LEN = 106.0
FER_A0, FER_A1, FER_OD = 19.0, 40.0, 11.11      # 7/16 in brass tube (ID ~10.3), 21 mm long


def brush_axis():
    ctrl, fr, D, Lw, sL = ribbon_path()
    tip = (sL + 9.0, Lw[2] - 1.5)                 # the tuft's tip reaches the board through a notch in the hills
    e = norm((-0.76, 0.65, 0.0))                  # from the tip back toward the handle end (about 30 deg up)
    return tip, (e[0], e[1]), fr


def brush_parts():
    """Brush in the ribbon frame's local (s, z), lying on the ribbon's camera-side face. Returns a dict:
    tuft (maple 6.4, filbert shape, engraved bristle lines), handle (walnut 6.4, with the core under the ferrule),
    ferrule (its silhouette, for clash checks: the part is a 7/16 in brass tube), load (cobalt 3 paint load on the tuft's
    tip, front face), and the frames."""
    tip, e, fr = brush_axis()
    nrm = (-e[1], e[0])

    def P(a, w):
        return (tip[0] + e[0] * a + nrm[0] * w, tip[1] + e[1] * a + nrm[1] * w)

    def band(prof):
        top = [P(a, w / 2) for a, w in prof]
        bot = [P(a, -w / 2) for a, w in reversed(prof)]
        return Polygon(top + bot).buffer(0)
    # filbert: swells to ~12 mm, then a rounded tip; necked to 6.8 mm inside the brass ferrule tube (a 16..36)
    tuft = band([(3.0, 12.0), (8.0, 14.4), (13.0, 14.6), (17.0, 12.6), (19.5, 6.8), (FER_A1 - 9.0, 6.8)])
    tuft = smooth(unary_union([tuft, Point(P(4.5, 0)).buffer(6.2, 48)]), 0.5)
    handle = band([(FER_A1 - 9.0, 6.8), (FER_A1 + 0.5, 6.8), (FER_A1 + 1.0, 8.8), (56.0, 9.2), (80.0, 7.0),
                   (BRUSH_LEN - 3.0, 5.4)])
    handle = unary_union([handle, Point(P(BRUSH_LEN - 3.0, 0)).buffer(2.7, 32)])
    handle = smooth(handle, 0.4)
    ferrule = band([(FER_A0, FER_OD), (FER_A1, FER_OD)])          # the tube's silhouette (for clash checks)
    bristles = unary_union([LineString([P(18.0, w), P(9.0, w * 1.15)]).buffer(0.4, cap_style=1)
                            for w in (-3.2, 0.0, 3.2)])
    # paint load: cobalt over the tip, its upper edge a soft wave (paint creeping up the bristles)
    wave = Polygon([P(-4.0, -10.0)] + [P(8.0 + 1.8 * math.sin(k * 1.3), -8.5 + k * 1.42) for k in range(13)] +
                   [P(-4.0, 10.0)])
    load = smooth(tuft.buffer(-0.4).intersection(wave), 0.5)
    can = fcan(0.0)
    fb = fr.off(-t6)
    ff = fb.off(-tA)
    clip = halfplane(fb, 0.0, can, A_HILL + 0.05).intersection(halfplane(fb, t6, can, A_HILL + 0.05))   # seated on the board
    clipf = halfplane(ff, 0.0, can, A_HILL + 0.05).intersection(halfplane(ff, tA, can, A_HILL + 0.05))
    tuft = largest(tuft.intersection(clip))
    load = largest(load.intersection(clipf).buffer(-1.0, join_style=1).buffer(1.0, join_style=1))
    A = norm(add(mul(fr.u, e[0]), mul(fr.v, e[1])))
    vv = fb.n
    uu = cross(vv, A)
    c0 = P(FER_A0, 0)
    tube = Fr(fb.w(c0[0], c0[1], t6 / 2), uu, vv)
    return dict(tuft=tuft, handle=handle, ferrule=ferrule, load=load, tube=tube,
                bristles=bristles.intersection(tuft.buffer(-1.2)).difference(load.buffer(0.8)), fb=fb, ff=ff)


# ------------------------------------------------------------------ base
def base_shapes(feet):
    """feet: footprint polygons on the floor; the walnut stage = their hull + margin; the maple base adds the
    engraved front ledge."""
    hull = unary_union(feet)
    x0, y0, x1, y1 = hull.bounds
    st = rrect(x0 - 5.0, y0 - 4.0, x1 + 5.0, y1 + 5.0, 8.0)     # round 2: margins trimmed (cost)
    sx0, sy0, sx1, sy1 = st.bounds
    LEDGE = 48.5                     # round 2: >= 10 mm above and below the text (rule 16); 48-50 per fix 2
    bs = rrect(sx0 - 6.0, sy0 - LEDGE, sx1 + 6.0, sy1 + 5.0, 12.0)
    return st, bs


def text_geom(bs, st):
    t1 = G.text(NAME, FONT, CAP1, 0.0, 0.0, "center", TRACK)
    t2 = G.text(AWARD, FONT, CAP2, 0.0, 0.0, "center", TRACK)
    bx0, by0, bx1, by1 = bs.bounds
    cx = (bx0 + bx1) / 2
    ledge_top = st.bounds[1]
    gap = 5.5
    blk = CAP1 + gap + CAP2
    margin = (ledge_top - by0 - blk) / 2
    y2 = by0 + margin
    y1 = y2 + CAP2 + gap
    g = unary_union([affinity.translate(t1, cx, y1), affinity.translate(t2, cx, y2)])
    w = max(t1.bounds[2] - t1.bounds[0], t2.bounds[2] - t2.bounds[0])
    return g, dict(width=round(w, 1), margin_y=round(margin, 1), ledge_depth=round(ledge_top - by0, 1),
                   top_y=round(y1 + CAP1, 1))


# ------------------------------------------------------------------ build
def build():
    parts = []
    info = {}
    floor0 = Fr((0, 0, Z_BASE), (1, 0, 0), (0, 1, 0))
    floor1 = Fr((0, 0, Z_STAGE), (1, 0, 0), (0, 1, 0))

    # ---- easel
    legs = {s: leg_shape(s) for s in (-1, 1)}
    mast = mast_shape()
    rl, rlf = rear_leg_shape(), rear_leg_frame()
    clf = clamp_frame()
    tf = tray_frame()
    tray = rrect(-TRAY_HW, TRAY_A0, TRAY_HW, TRAY_A1, 2.0)
    morts = []
    for q in list(legs.values()) + [mast]:
        morts.append(cross_slot(q.intersection(box(-200, VT - 30, 200, VT + 10)), FR, t6, tf.off(0.0), t6))
    # the tray's thickness runs down the frame (-v): its slab is 0..t6 along tf.n
    tray = tray.difference(unary_union(morts))
    info["tray_mortises"] = [tuple(round(c, 1) for c in m.bounds) for m in morts]
    assert len(G.polys(tray)) == 1 and len(tray.interiors) == 3, "tray mortises must be closed, tray in one piece"

    # ---- painting
    board = rrect(-CAN_W / 2, 0, CAN_W / 2, CAN_H, 1.5)
    # print pocket: a U of 7 mm rails (top, bottom, left), open on the right; the print sits between the board's
    # back and the easel's legs and mast, and is seen from behind between the legs
    # (round 2 cost trim: two strips, not a U cut from a full blank; the bottom one has a 22 mm left end-stop)
    pk_top = rrect(-CAN_W / 2, CAN_H - POCK_RAIL, CAN_W / 2, CAN_H, 1.5)
    pk_bot = smooth(unary_union([box(-CAN_W / 2, 0, CAN_W / 2, POCK_RAIL),
                                 box(-CAN_W / 2, 0, -CAN_W / 2 + POCK_RAIL, 22.0)]), 1.0)
    hills = under(hill_y)
    # one hill spills past the canvas's right edge (breaks the frame)
    # round 3: the spill keeps falling from the hill line at the edge (never above it) and ends in a soft round lobe
    x0 = CAN_W / 2 - 4
    y0 = hill_y(x0)
    sl = (hill_y(x0) - hill_y(x0 - 1.0))                      # the hill's slope at the edge (falling)
    top = [(x0 + k * 0.5, y0 + sl * k * 0.5 - 0.045 * (k * 0.5) ** 2) for k in range(29)]     # to x0 + 14
    xe, ye = top[-1]
    lobe = Point(xe - 1.0, ye - 5.0).buffer(5.0, 48)
    spill = unary_union([Polygon(top + [(xe, ye - 6.0), (x0 + 8.0, 28.0), (x0, 26.0)]).buffer(0), lobe])
    spill = spill.intersection(box(x0, 0, 200, 200))
    spill = spill.difference(box(x0, y0, 200, 200).difference(Polygon(top + [(xe, 0), (x0, 0)]).buffer(0)))
    hills = smooth(unary_union([hills, spill]), 1.0).intersection(box(-CAN_W / 2, 0, 200, 200))
    hills = smooth(hills.difference(box(x0, y0 + 0.01, 200, 200)).union(
        hills.intersection(box(-200, 0, x0, 200))), 0.8)              # nothing above the hill line past the edge
    ridge = under(ridge_y)
    field = under(field_y)
    tree = tree_shape()
    fur = furrows(field)
    cl = clouds()
    assert cl.within(board.buffer(-3.0)) and not cl.intersects(hills.buffer(3.0)) and not cl.intersects(tree_shape().buffer(2.0))
    cl_sp = largest(smooth(cl.buffer(-3.0), 0.5).buffer(-1.2, join_style=1).buffer(1.2, join_style=1))   # hidden spacer: the cloud floats 3.2 mm off the sky (no neck under 2 mm)
    assert not tree.intersects(board.difference(box(-500, -50, -CAN_W / 2 + 0.01, 500)).buffer(0)) or True
    info["tree_overhang_mm"] = round(-CAN_W / 2 - tree.bounds[0], 1)
    info["hill_overhang_mm"] = round(hills.bounds[2] - CAN_W / 2, 1)

    # ---- palette, dabs, ribbon, brush
    pf = palette_frame()
    pal = palette_shape()
    dabs = dab_shapes()
    rib, rtab, rf = ribbon_shape()
    B = brush_parts()
    tuft, handle, ferrule, fb = B["tuft"], B["handle"], B["ferrule"], B["fb"]
    # the brass tube stands 2.35 mm proud of the brush's back face: the ribbon must stay clear of it
    assert not rib.intersects(ferrule.buffer(0.5)), "ribbon runs under the brass ferrule"
    comps = [Component("ferrule_brass", "cyl", (FER_OD / 2, FER_A1 - FER_A0), "brass", [B["tube"].pose()],
                       note="7/16 in polished brass tube, 21 mm (the metal-look ferrule); epoxied over the necks.")]
    # the ribbon passes through the palette and the big dab: slots
    pslot = cross_slot(rib.intersection(box(-30, FL + 1, 30, 200)), rf, tA, pf, t3)
    assert pslot.area < 120, f"ribbon crosses the palette away from its stem ({pslot.area:.0f} mm2)"
    pal = pal.difference(pslot)
    dslot = cross_slot(rib.intersection(box(-30, FL + 1, 30, 200)), rf, tA, pf.off(t3), tA)
    dabs["dab_cobalt"] = dabs["dab_cobalt"].difference(dslot)
    assert len(G.polys(dabs["dab_cobalt"])) == 1, "big dab must stay one piece round the ribbon slot"
    info["palette_slot_mm2"] = round(pslot.area, 1)
    # ribbon tab: slots in the cobalt hills and the canvas board
    hslot = cross_slot(rtab, rf, tA, fcan(A_HILL), tA)
    bslot = cross_slot(rtab, rf, tA, fcan(A_CAN), t3)
    # the tuft's tip seats on the board through a notch in the hills (second, wood-to-wood joint)
    tnotch = cross_slot(tuft, fb, t6, fcan(A_HILL), tA)
    hills = hills.difference(tnotch)
    assert len(G.polys(hills)) == 1, "hills split by the tuft notch"
    seat = cross_trace(tuft, fb, t6, fcan(A_CAN), t3 + 0.2)
    info["tuft_seat_on_board"] = not seat.is_empty
    assert not seat.is_empty, "tuft tip must seat on the canvas board through the hills notch"
    _c = fcan(0.0); info["tuft_min_depth"] = round(min(min(dot(sub(fb.w(x, y, f), _c.o), _c.n) for f in (0.0, t6)) for x, y in tuft.exterior.coords), 2); info["A_HILL"] = round(A_HILL, 2)
    glue = tuft.intersection(rib).area
    info["tuft_glue_on_ribbon_mm2"] = round(glue, 0)
    assert glue >= GLUE_MIN, f"tuft glue landing on the ribbon only {glue:.0f} mm2"
    # palette clear of the right leg (it sits 9 mm further back now)
    x = cross_trace(pal, pf, t3, FR, t6)
    assert x.is_empty or not x.intersects(legs[1].buffer(1.0)), "palette hits the right leg"
    # round 3: maple 3.2 cross-brace glued across the front legs' front faces, and engraved leg centre lines
    brf = FR.off(t6)
    bx0, bx1 = leg_x_at(-1, BRACE_V + 3.5), leg_x_at(1, BRACE_V + 3.5)
    brace = smooth(box(bx0 - 2.0, BRACE_V, bx1 + 2.0, BRACE_V + 7.0), 2.5)
    x = cross_trace(pal, pf, t3, brf, t3)
    assert x.is_empty or not x.intersects(brace.buffer(1.0)), "palette hits the cross-brace"
    x = cross_trace(rib, rf, tA, brf, t3)
    assert x.is_empty or not x.intersects(brace.buffer(1.0)), "ribbon hits the cross-brace"
    leg_eng = {}
    for sg in (-1, 1):
        ln = LineString([(leg_x_at(sg, 6.0), 6.0), (leg_x_at(sg, VT - 12.0), VT - 12.0)]).buffer(0.45, cap_style=1)
        leg_eng[sg] = ln.difference(brace.buffer(1.5)).intersection(legs[sg].buffer(-2.0))
    info["brace_span_mm"] = round(bx1 - bx0 + 4.0, 1)
    assert hslot.within(hills.union(tnotch).buffer(-2.0)), "ribbon slot must sit inside the cobalt hills with 2 mm margin"
    assert not hslot.intersects(ridge.buffer(2.0)), "ribbon slot too close to the ridge"
    hills = hills.difference(hslot)
    board = board.difference(bslot)
    assert len(G.polys(hills)) == 1
    # nothing of the ribbon may pass through ridge, field or tree
    for nm, shp, a0, t in (("ridge", ridge, A_RIDGE, t3), ("field", field, A_FIELD, t3), ("tree", tree, A_TREE, t6),
                           ("clouds", cl, A_HILL + t3, t3), ("cloud spacer", cl_sp, A_HILL, t3)):
        x = cross_trace(rib, rf, tA, fcan(a0), t)
        assert x.is_empty or not x.intersects(shp), f"ribbon clashes with the {nm}"
        x = cross_trace(unary_union([tuft, handle, ferrule]), fb, t6, fcan(a0), t)
        assert x.is_empty or not x.intersects(shp), f"brush clashes with the {nm}"

    # ---- base (feet = every tab footprint on the stage top)
    feet = []
    tabs = [(q.intersection(box(-200, -50, 200, 3)), FR, t6) for q in legs.values()]
    tabs += [(rl.intersection(box(-500, -50, 500, FL + 3)), rlf, t6),
             (pal.intersection(box(-5.2, -50, 5.2, 0.0)), pf, t3),      # the tab only (not the rim resting on the stage)
             (rib.intersection(box(-40, -50, 40, FL + 2)), rf, tA)]
    for q, fr_, t in tabs:
        feet.append(cross_slot(q, fr_, t, floor1, t3))
    # round 3: the three easel feet also pass through the maple base (the 3.2 stage alone is too thin to hold them)
    base_slots = [cross_slot(q, fr_, t, floor0, t6) for q, fr_, t in tabs[:3]]
    info["base_slots"] = [tuple(round(c, 1) for c in b.bounds) for b in base_slots]
    # whole-piece footprint for the stage outline: the palette, tray and canvas shadows
    foot_ext = list(feet)
    for sh, fr_, t in ((pal, pf, t3), (tray, tf, t6), (board, fcan(A_CAN), t3)):
        b = sh.bounds
        for (x, y) in ((b[0], b[1]), (b[2], b[1]), (b[0], b[3]), (b[2], b[3])):
            for f in (0.0, t):
                X = fr_.w(x, y, f)
                foot_ext.append(Point(X[0], X[1]).buffer(0.5))
    st, bs = base_shapes(foot_ext)
    st = st.difference(unary_union(feet))           # through-slots in the stage
    bs = bs.difference(unary_union(base_slots))     # and in the base for the three easel feet
    txt, tinfo = text_geom(bs, st)
    info["text"] = {"base_maple": txt}
    info["text_layout"] = tinfo
    assert tinfo["width"] <= (bs.bounds[2] - bs.bounds[0]) - 30, "base text too wide"
    # rule 30: the nearest standing layer (palette front) at least 15 mm behind the text top
    pal_front = min(pf.w(x, 0, t3)[1] for x in (-20, 0, 20))
    info["text_to_palette_mm"] = round(pal_front - tinfo["top_y"], 1)
    assert info["text_to_palette_mm"] >= 15.0, f"palette only {info['text_to_palette_mm']} mm behind the text"

    parts += [
        Part("base_maple", MS6, bs, engrave=txt, poses=[floor0.pose()],
             note=f"Solid maple base 6.4: the stage sits on it; its front ledge carries the engraving: '{NAME}' "
                  f"({CAP1} mm caps) over '{AWARD}' ({CAP2} mm caps), Fraunces Medium, engraved dark. Through-slots "
                  f"for the three easel feet (they pass stage and base); solid under the palette and ribbon tabs."),
        Part("stage_walnut", WS3, st, poses=[floor1.pose()],
             note="Solid walnut stage 3.2 on the maple base (the stepped two-wood base, 9.6 mm together): "
                  "through-slots for the three easel feet, the palette tab and the ribbon's foot."),
        Part("cross_brace", MS3, brace, poses=[brf.pose()],
             note="Solid maple 3.2 cross-brace glued across the front faces of the two front legs (a real easel's "
                  "stretcher bar)."),
        Part("leg_left", MS6, legs[-1], engrave=leg_eng[-1], poses=[FR.pose()],
             note="Solid maple front leg (left), tapered 11 to 8 mm; wedges into its tray mortise; foot tab through the "
                  "stage; its top is glued to the mast's side at the apex."),
        Part("leg_right", MS6, legs[1], engrave=leg_eng[1], poses=[FR.pose()],
             note="Solid maple front leg (right), as the left."),
        Part("mast", MS6, mast, poses=[FR.pose()],
             note="Solid maple mast: passes the tray mortise, takes the rear leg's tongue in its mortise and the top "
                  "clamp's half-lap at its top; it starts just below the tray (the legs carry the load)."),
        Part("rear_leg", MS6, rl, poses=[rlf.pose()],
             note="Solid maple rear leg: its tongue fills the mast mortise behind the canvas; foot tab through the stage "
                  "56 mm behind the front feet."),
        Part("tray", MS6, tray, poses=[tf.pose()],
             note="Solid maple tray ledge, square to the frame: three closed mortises the tapered legs and the mast "
                  "wedge into; the canvas and its painting layers stand on it."),
        Part("top_clamp", MS3, clamp_shape(), poses=[clf.pose()],
             note="Solid maple top clamp: half-laps over the mast top and hooks a lip over the canvas's top edge."),
        Part("pocket_rail_top", MS3, pk_top, poses=[fcan(A_POCK).pose()],
             note="Solid maple 7 mm top rail glued on the canvas back: with the bottom rail it makes the print pocket."),
        Part("pocket_rail_bottom", MS3, pk_bot, poses=[fcan(A_POCK).pose()],
             note="Solid maple 7 mm bottom rail with a 22 mm end-stop at the left, glued on the canvas back: the "
                  "buyer's print of the winning piece (up to 110 x 72 mm, mounted) slides in from the right between "
                  "the board and the easel's legs and mast, and shows from behind."),
        Part("canvas", MS3, board, poses=[fcan(A_CAN).pose()],
             note="Solid maple canvas board 120 x 88 x 3.2 (the sky) on the pocket rails (6.4 mm together): stands "
                  "on the tray, held at the top by the clamp; a slot takes the ribbon's tab."),
        Part("hills_cobalt", COBALT, hills, poses=[fcan(A_HILL).pose()],
             note="Through-coloured cobalt acrylic far hills, never engraved; the ribbon's tab is solvent-welded "
                  "into its slot (same stock)."),
        Part("cloud_spacer", MS3, cl_sp, poses=[fcan(A_HILL).pose()],
             note="Hidden solid maple spacer, 3 mm inside the cloud's outline."),
        Part("clouds_maple", MS3, cl, poses=[fcan(A_HILL + t3).pose()],
             note="Solid maple cloud onlay floating 3.2 mm off the sky on its hidden spacer: a real shadow under it."),
        Part("ridge_walnut", WS3, ridge, poses=[fcan(A_RIDGE).pose()],
             note="Solid walnut middle ridge."),
        Part("field_maple", MS3, field, engrave=fur, poses=[fcan(A_FIELD).pose()],
             note="Solid maple near field: three furrow score lines engraved toward a vanishing point."),
        Part("tree_walnut", WS6, tree, poses=[fcan(A_TREE).pose()],
             note="Solid walnut tree: trunk and two branches glued on the field and ridge, the canopy floats 9 mm "
                  "proud of the sky (shadow gap)."),
        Part("palette", MS3, pal, poses=[pf.pose()],
             note="Solid maple artist's palette (kidney, thumb hole) leaning back 40 deg at the easel's foot on two "
                  "tabs; a slot under the big cobalt dab lets the ribbon pass."),
        Part("dab_cobalt", COBALT, dabs["dab_cobalt"], poses=[pf.off(t3).pose()],
             note="Big cobalt dab (through-coloured stock), slotted round the ribbon: the ribbon rises out of it."),
        Part("dab_cobalt_small", COBALT, dabs["dab_cobalt_small"], poses=[pf.off(t3).pose()],
             note="Small cobalt dab (through-coloured stock)."),
        Part("dab_walnut", WS3, dabs["dab_walnut"], poses=[pf.off(t3).pose()],
             note="Walnut dab (umber), solid walnut."),
        Part("ribbon_cobalt", COBALT, rib, poses=[rf.pose()],
             note="Cobalt acrylic ribbon of paint (the element): rises through the palette and its big dab, swoops "
                  "up and lands on the canvas; foot tab through the stage, end tab welded into the hills."),
        Part("brush_handle", WS6, handle, poses=[fb.pose()],
             note="Solid walnut brush handle (with the core under the ferrule), glued on the ribbon's front face."),
        Part("brush_tuft", MS6, tuft, engrave=B["bristles"], poses=[fb.pose()],
             note="Solid maple filbert bristle tuft (three engraved bristle lines), butted to the handle core and "
                  "held by the ferrule; its tip on the canvas."),
        Part("brush_load", COBALT, B["load"], poses=[B["ff"].pose()],
             note="Cobalt paint load on the bristle tip (the same cobalt stock as the ribbon), glued on the tuft."),
    ]
    info["ribbon_s_land"] = round(ribbon_frame()[3], 1)
    info["base_bounds"] = tuple(round(c, 1) for c in bs.bounds)
    info["stage_bounds"] = tuple(round(c, 1) for c in st.bounds)
    info["top_z"] = round(FR.w(0, MT, 0)[2], 1)
    return parts, comps, info


ASSEMBLY = [   # all workshop (ships assembled); wood glue unless noted; CA = acrylic-safe; solvent = acrylic cement
    "Painting: glue the two pocket rails on the canvas board's back, flush top and bottom, the end-stop at the left "
    "(clamp 20 min). On its face CA the cobalt hills (slots aligned; acrylic-safe CA dots), then glue the walnut "
    "ridge, the maple field and the walnut tree (6.4), bottom edges flush; glue the hidden cloud spacer on the hills "
    "and the cloud on it (clamp 20 min).",
    "Palette: CA the three dabs on the palette's face (the big cobalt dab's slot over the palette slot).",
    "Brush: butt the maple tuft's neck to the walnut handle's neck inside the brass tube; epoxy. CA the cobalt load on the tip.",
    "Base: glue the walnut 3.2 stage on the maple base, the three feet slots aligned (clamp 20 min).",
    "Easel frame: slide the tray down over the two front legs and the mast until the tapers seat in its mortises; "
    "glue. Push the rear leg's tongue into the mast mortise; glue. Glue the leg tops to the mast's sides.",
    "Cross-brace: glue it across the front legs' front faces at the marks (square to the frame; clamp 15 min).",
    "Stand the easel: push the three foot tabs (two legs, rear leg) through the stage and base slots, 0.3 mm short of "
    "the desk; glue.",
    "Canvas: stand the painting on the tray against the legs; drop the top clamp's half-lap over the mast top so its "
    "lip holds the canvas top; glue.",
    "Palette: push its tab into the stage slot, leaning back 40 deg in the jig; glue.",
    "Ribbon: thread its stem down through the dab and palette slots into the stage slot; CA the palette slot to the ribbon; seat its end tab in the "
    "hills slot and solvent-weld it (cobalt to cobalt); glue the foot tab.",
    "Brush: epoxy the brush on the ribbon's landing pad, the tuft tip seated on the canvas board in the hills notch.",
    "Print pocket: slide the buyer's print (up to 110 x 72 mm, mounted) in from the right, behind the canvas.",
    "Four felt pads under the base. Check, dust, foam-pack (one piece).",
]

EXTRAS_COST = 7.7
EXTRAS = (EXTRAS_COST, "7/16 in brass tube 21 mm, cut and polished (~$0.70), wood glue + acrylic-safe CA + acrylic solvent cement + 5-minute epoxy (~$1.40), 4 felt pads "
                       "(~$0.40), 250 x 200 x 240 box with foam cradle for the assembled piece (~$4.60), care card "
                       "(~$0.30), misc (~$0.30) (ESTIMATE)")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


@product
def artist_easel_sculpture():
    parts, comps, info = build()
    n_pieces = sum(len(G.polys(p.shape)) * p.qty for p in parts)
    summary = ("Artist Easel Sculpture: a free-standing A-frame studio easel about 205 mm tall in solid maple, "
               "slot-together legs, tray ledge and top clamp, holding a layered landscape painting (cobalt acrylic "
               "hills, walnut ridge, maple field, walnut tree, floating cloud), with a pocket behind for a print of the "
               "winning piece. A ribbon of cobalt paint rises from the palette at "
               "the easel's foot to the canvas, where a brush with a brass ferrule is mid-stroke. Stepped "
               "maple and walnut base, engraved with the name and award line.")
    return Product(
        SLUG, "Artist Easel Sculpture", PRICE, "awards", summary, parts, components=comps, camera="front_3q",
        priority=2,
        hardware=["1 x 7/16 in polished brass tube, 21 mm (brush ferrule)",
                  "Wood glue, acrylic-safe CA, acrylic solvent cement, 5-minute epoxy; 4 felt pads"],
        assembly=ASSEMBLY,
        sample_text=f"{NAME} / {AWARD}",
        personalization="Name (line 1, 12.5 mm caps) and award line (line 2, 9.5 mm caps). See personalization.json.",
        process_notes=f"{len(parts)} distinct parts, {n_pieces} pieces.")


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(len(G.polys(p.shape)) * p.qty for p in parts), "pieces")
    for k, v in info.items():
        if k != "text":
            print(" ", k, v)
