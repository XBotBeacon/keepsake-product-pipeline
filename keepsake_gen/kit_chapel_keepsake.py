"""chapel-keepsake (anchor-class rebuild, Faith family; replaces communion-keepsake-cross and
pastor-appreciation-plaque). REBUILD_PLAN.md section 14; process anchor_build_brief_1224.md.

A free-standing layered chapel on a stepped maple-and-walnut base (round 2, after the midcheck review):
  * the chapel has real volume: a 3.2 mm solid-maple front gable rising into a square belfry tower, 3.2 mm maple
    side walls (a walnut side door on the left wall) and back gable, two pitched solid-walnut roof planes (50 deg),
    a walnut cornice and a four-faced walnut spire, truncated 10 mm below its apex and capped with a walnut block
    whose square socket holds a plain brass cross (two 3 mm square brass bars, halved and epoxied);
  * THE STAINED-GLASS WINDOW: a tall lancet in the front gable. Solid-walnut tracery (two lights, two transoms, an
    oculus with a plain cross) is glued over the opening; behind the gable four through-coloured translucent
    acrylic panes (cobalt, ruby, amber) lap 3 mm behind the opening's edge, backed by a satin-opal diffuser. The
    panes are never engraved. The back gable has the same lancet opening, so room light passes through the nave
    and lights the glass from behind (no LED, no emission);
  * a descending dove (two layers of satin-opal acrylic, five primaries a side) with a walnut olive sprig lying
    across the hub of a glory of light rays in translucent amber acrylic. The rays pass behind the steeple and a
    walnut spacer glues the glory to the tower back, so chapel and glory are one piece. The glory's tapered beam
    (two slits as light shafts, doubled to 6 mm by an amber doubler up to the hub) falls to the base and carries
    a brass rosary peg in a laser-cut hole, with an end bead (the hook: it holds the buyer's own rosary or pendant);
  * a solid-maple nameplate leaning back 45 deg at the front of the base: two lines, 13 mm (name and year; 11 mm
    fallback for long names) and 9.5 mm caps, engraved dark.

Faith imagery is generic Christian only: a plain cross, a dove, an olive sprig. No denominational seals or logos,
and no scripture beyond what the customer supplies. Customer text that names a real church is allowed: it goes to
NEEDS_REVIEW (a person checks it), never auto-rejected. Faith imagery to be checked with a reviewer from that faith
before launch (REBUILD_PLAN s14).

Ships ASSEMBLED (one piece, foam-packed): every assembly step below is workshop labour.

WORLD: X right, Y back (viewer at -Y), Z up, mm. Desk at z = 0. Built new 12-26; copies techniques (not files)
from the pumpkin-patch and our-place kits; edits nothing shared. Rates for new stocks are set at runtime (ESTIMATE).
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

SLUG = "chapel-keepsake"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
_COL = ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm; set at runtime)", "ponoko")
for key, label in [
        ("acrylic_blue_3", "Cast acrylic, translucent cobalt blue 3 mm (stock colour, through-coloured)"),
        ("acrylic_red_3", "Cast acrylic, translucent ruby red 3 mm (stock colour, through-coloured)"),
        ("acrylic_amber_3", "Cast acrylic, translucent amber 3 mm (stock colour, through-coloured)"),
        ("acrylic_opal_3", "Cast acrylic, satin opal white 3 mm (light-diffusing, ~50 % transmission, through-coloured)")]:
    MATERIALS.setdefault(key, dict(t=3.0, label=label, render="acrylic_clear", laser=True))
    costing.RATES.setdefault(key, _COL)
# solid hardwood wherever an edge shows (ply would show pale core plies on every cut edge: gate line 2)
for key, t, label, rate in [
        ("walnut_solid_6", 6.4, 'Solid black walnut 1/4" (6.4 mm), S2S, not ply', (14.0, 0.25, "walnut ply $10 + 40 %")),
        ("walnut_solid_3", 3.2, 'Solid black walnut 1/8" (3.2 mm), S2S, not ply', (11.0, 0.15, "walnut ply $8 + 40 %")),
        ("maple_solid_6", 6.4, 'Solid hard maple 1/4" (6.4 mm), S2S, not ply', (14.0, 0.25, "maple ply $10 + 40 %")),
        ("maple_solid_3", 3.2, 'Solid hard maple 1/8" (3.2 mm), S2S, not ply', (11.0, 0.15, "maple ply $8 + 40 %"))]:
    MATERIALS.setdefault(key, dict(t=t, label=label, render=key.split("_")[0], laser=True))
    costing.RATES.setdefault(key, ("Pololu", rate[0], rate[1], f"ESTIMATE (solid hardwood: {rate[2]}; set at "
                                                               f"runtime)", "estimate"))

BLUE, RUBY, AMBER, OPAL = "acrylic_blue_3", "acrylic_red_3", "acrylic_amber_3", "acrylic_opal_3"
WS6, WS3, MS6, MS3 = "walnut_solid_6", "walnut_solid_3", "maple_solid_6", "maple_solid_3"
tA, t3, t6 = 3.0, 3.2, 6.4

# ------------------------------------------------------------------ text (personalization)
NAME = "EMMA"
YEAR = "2026"
OCCASION = "FIRST COMMUNION"
FONT = "fraunces_medium"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
CAP1, CAP2 = 13.0, 9.5          # rule 14: every line >= 9.5 mm caps; the name leads (rule 16)
CAP1_FALLBACK = 11.0            # long names (line 1 too wide at 13 mm) drop to 11 mm, never below 9.5
PLATE_W, PLATE_H = 162.0, 35.0
LEAN = 45.0                     # the nameplate leans back 45 deg (lectern-style), so it sits low
TEXT_MAX = PLATE_W - 16.0
PRICE = 262          # Step 0: lowest whole $ with >= 52 % margin at batch 10 (chapel_keepsake_cost.py)


def line1():
    return f"{NAME} \u00b7 {YEAR}"


def line2():
    return OCCASION


def text_lines():
    return [(line1(), CAP1), (line2(), CAP2)]


# ------------------------------------------------------------------ helpers
def smooth(g, r=1.0):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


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


def sweep(ctrl, n=8):
    """Organic stroke: ctrl = [(x, y, r), ...]."""
    pts = catmull(ctrl, n)
    hulls = []
    for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
        hulls.append(MultiPoint(list(Point(x0, y0).buffer(max(r0, 0.3), 16).exterior.coords) +
                                list(Point(x1, y1).buffer(max(r1, 0.3), 16).exterior.coords)).convex_hull)
    return unary_union(hulls)


def rrect(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r).buffer(r, quad_segs=16)


def _norm(v):
    L = math.sqrt(sum(c * c for c in v))
    return tuple(c / L for c in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def frame_pose(origin, u, v):
    """Plate whose local (0,0,0) sits at `origin`, local +x along u, local +y along v; the thickness runs along
    n = u x v. Returns a Pose with Blender XYZ euler degrees (R = Rz Ry Rx, columns u, v, n)."""
    u, v = _norm(u), _norm(v)
    n = _cross(u, v)
    b = math.asin(max(-1.0, min(1.0, -u[2])))
    a = math.atan2(v[2], n[2])
    c = math.atan2(u[1], u[0])
    return Pose(tuple(origin), (math.degrees(a), math.degrees(b), math.degrees(c)))


def front_plate(x0, y_back, z0):
    """Upright plate in the XZ plane facing the viewer (-Y): local x = world x - x0, local y = world z - z0;
    the plate spans y_back - t .. y_back."""
    return frame_pose((x0, y_back, z0), (1, 0, 0), (0, 0, 1))


def side_plate(x_in, y0, z0, right=True):
    """Upright plate in the YZ plane. right: outer face +X, local x = world y - y0, plate spans x_in .. x_in + t.
    left: outer face -X, local x = y0 - world y, plate spans x_in - t .. x_in."""
    if right:
        return frame_pose((x_in, y0, z0), (0, 1, 0), (0, 0, 1))
    return frame_pose((x_in, y0, z0), (0, -1, 0), (0, 0, 1))


def lancet(cx, z0, span, z_spring):
    """Equilateral pointed (lancet) arch opening: straight jambs z0 .. z_spring, then two arcs of radius `span`."""
    h = span * math.sin(math.radians(60))
    pts = [(cx - span / 2, z0), (cx + span / 2, z0), (cx + span / 2, z_spring)]
    # right arc: centre at the left springing point, from the right springing point up to the apex
    for i in range(1, 41):
        a = math.radians(60.0 * i / 40)
        pts.append((cx - span / 2 + span * math.cos(a), z_spring + span * math.sin(a)))
    for i in range(1, 41):
        a = math.radians(120.0 + 60.0 * i / 40)
        pts.append((cx + span / 2 + span * math.cos(a), z_spring + span * math.sin(a)))
    pts.append((cx - span / 2, z0))
    return Polygon(pts).buffer(0), z_spring + h


def tab_slot(x, y, w, t, yaw=0.0):
    s = box(-w / 2 - SC / 2, -t / 2 - SC / 2, w / 2 + SC / 2, t / 2 + SC / 2)
    return affinity.translate(affinity.rotate(s, yaw, origin=(0, 0)), x, y)


# ------------------------------------------------------------------ layout
BX, BY = 90.0, 74.0             # base L1 half-size
L2_IN = 6.0                     # walnut step inset
Z_L1, Z_L2 = 0.0, t6
FL = 2 * t6                     # chapel floor (top of the 6.4 mm walnut step): a 12.8 mm base
DEEP = FL                       # through both layers: the beam tab

CX = -36.0                      # chapel axis (nave runs along Y, gable to the viewer)
HW = 44.0                       # half width of the walls
Y_F = -19.0                     # front face of the front gable (>= 15 mm behind the nameplate's top)
TF = t3                         # front gable thickness (solid maple 3.2; the panes are glued behind it)
PANE_LAP = 3.0                  # panes and diffuser lap 3 mm behind the opening's edge
DEPTH = 80.0                    # front face of front gable to back face of back gable
Y_B = Y_F + DEPTH
HE = 62.0                       # eaves height above the floor
PITCH = 50.0
RISE = HW * math.tan(math.radians(PITCH))
Z_RIDGE = FL + HE + RISE        # ridge line on the gables' top edges (roof underside)
EAVE = 7.0                      # eave overhang along the slope
ROOF_BACK = 5.0                 # back overhang
TOWER = 15.0                    # tower half width
TOWER_D = 30.0                  # tower depth from the gable front face
TOWER_UP = 28.0                 # tower top above the ridge
Z_TT = Z_RIDGE + TOWER_UP
CORNICE = 19.0                  # cornice half size
SPIRE_B = 16.0                  # spire base half size
SPIRE_H = 56.0
SPIRE_CUT = 10.0                # the spire is truncated 10 mm below its apex and capped
CAP = 5.0                       # cap half size (walnut 6.4, square socket for the cross)
Y_TC = Y_F + TOWER_D / 2        # tower centre y

WIN_SPAN = 44.0
WIN_Z0 = FL + 28.0              # window sill
DOOR_W, DOOR_H = 20.0, 26.0
BAR = 3.0                       # tracery bar width
FRAME = 4.0                     # tracery frame width round the opening

SPACER_T = t3                   # walnut spacer between the tower back and the glory
GY = Y_F + TOWER_D + SPACER_T + tA / 2      # glory mid-plane: glued to the tower back through the spacer
HUB = (14.0, 147.0)             # glory hub (x, z): the rays pass behind the steeple
HUB_R = 26.0                    # hub disc radius
FOOT = (27.0, FL)               # beam foot
PEG_Z = 112.0                    # just below the hub: the rosary hangs clear of the glory and the roof
PEG_HOLE = 2.4                  # laser-cut hole for the 3/32 in rod
ROD_D = 2.381                   # 3/32 in brass rod

c50, s50 = math.cos(math.radians(PITCH)), math.sin(math.radians(PITCH))


def roof_top_z(dx):
    """Top surface of the roof at lateral offset dx from the ridge (both planes; 3.2 mm walnut)."""
    return Z_RIDGE + t3 / c50 - abs(dx) * math.tan(math.radians(PITCH))


# ------------------------------------------------------------------ the window
def window_outline():
    """In front-gable local coords (x about the chapel axis, y = z above the floor)."""
    span = WIN_SPAN
    h = span * math.sin(math.radians(60))
    apex = Z_RIDGE - FL - 13.0
    g, top = lancet(0.0, WIN_Z0 - FL, span, apex - h)
    return g, apex - h, top


def tracery():
    """Tracery bars, pane openings (with colour), and the frame. Local front-gable coords."""
    win, zs, top = window_outline()
    z0 = WIN_Z0 - FL
    sub = (WIN_SPAN - BAR) / 2
    # the two sub-lancets (lights), springing at the main spring line
    la, la_top = lancet(-(BAR / 2 + sub / 2), z0, sub, zs)
    lb, _ = lancet(+(BAR / 2 + sub / 2), z0, sub, zs)
    # oculus between the sub-arch apexes and the main apex
    oc_c = (0.0, (la_top + top) / 2 - 1.0)
    oc_r = min(9.5, (top - la_top) / 2 - 1.0)
    oculus = Point(oc_c).buffer(oc_r, 96)
    t1, t2 = z0 + 0.36 * (zs - z0), z0 + 0.72 * (zs - z0)
    mull = box(-BAR / 2, z0 - 1, BAR / 2, zs + 1)
    head = win.difference(unary_union([la, lb, mull]))
    trans = unary_union([box(-WIN_SPAN, tz - BAR / 2, WIN_SPAN, tz + BAR / 2) for tz in (t1, t2)])
    cross = unary_union([box(-BAR / 2, oc_c[1] - oc_r - 1, BAR / 2, oc_c[1] + oc_r + 1),
                         box(-oc_r - 1, oc_c[1] + 1.8 - BAR / 2, oc_r + 1, oc_c[1] + 1.8 + BAR / 2)])
    opens = []
    for L_ in (la, lb):
        opens += G.polys(L_.buffer(-BAR / 2, join_style=2).difference(trans))
    opens += G.polys(head.buffer(-BAR / 2, join_style=2).difference(oculus.buffer(BAR)))
    opens += G.polys(oculus.difference(cross))
    panes = [smooth(o, 0.3) for o in opens if o.area > 4.0]
    tr = win.buffer(FRAME, join_style=1).difference(unary_union(panes))
    # colour by position: lower and upper lights cobalt, middle band ruby, oculus amber, head field cobalt
    col = []
    for p in panes:
        c = p.centroid
        if p.within(oculus.buffer(0.5)):
            col.append(AMBER)
        elif c.y < t1:
            col.append(BLUE)
        elif c.y < t2:
            col.append(RUBY)
        elif c.y < zs + 6:
            col.append(AMBER)
        else:
            col.append(BLUE)
    return dict(win=win, tracery=tr, panes=panes, colours=col, zs=zs, top=top, oculus=(oc_c, oc_r), t=(t1, t2))


def pane_pieces():
    """Colour pieces that tile the opening: each opening grows under the bars by half a bar; same-colour neighbours
    merge into one piece. Different colours meet on bar centre lines (0.1 mm gap)."""
    T = tracery()
    win = T["win"]
    lap = win.buffer(PANE_LAP, join_style=1)
    out = {}
    grown = {}
    for p, c in zip(T["panes"], T["colours"]):
        outer = p.buffer(PANE_LAP + BAR, join_style=1).intersection(lap.difference(win))
        grown.setdefault(c, []).append(unary_union([p.buffer(BAR / 2 + 0.05, join_style=1), outer]))
    taken = Polygon()
    for c in (AMBER, RUBY, BLUE):           # amber first (the oculus disc), ruby, then cobalt fills the rest
        if c not in grown:
            continue
        g = unary_union(grown[c]).intersection(lap).difference(taken.buffer(0.1))
        out[c] = [smooth(q, 0.3) for q in G.polys(g) if q.area > 6.0]
        taken = unary_union([taken, g])
    return out, T


# ------------------------------------------------------------------ chapel walls
def gable_profile(half_w, with_tower):
    pts = [(-half_w, 0), (half_w, 0), (half_w, HE), (0, HE + RISE), (-half_w, HE)]
    g = Polygon(pts)
    if with_tower:
        g = unary_union([g, box(-TOWER, HE, TOWER, Z_TT - FL)])
    return g


def wall_tabs(xs, w=12.0):
    return unary_union([box(x - w / 2, -t6, x + w / 2, 0.01) for x in xs])


def belfry(cx, z_top, w=10.0, h=17.0):
    g, _ = lancet(cx, z_top - h - w * 0.866 + 3, w, z_top - w * 0.866)
    return g


def front_gable():
    win, zs, top = window_outline()
    g = gable_profile(HW, True)
    g = g.difference(win)
    g = g.difference(belfry(0.0, Z_TT - FL - 4.0))
    g = unary_union([g, wall_tabs([-HW + 12, HW - 12])])
    return g


def back_gable():
    win, zs, top = window_outline()
    g = gable_profile(HW, False).difference(win)
    return unary_union([g, wall_tabs([-HW + 12, HW - 12])])


def side_wall(xs=(0.32, 0.68)):
    """Side wall between the gables, standing on the step (glued to both gables; no tabs)."""
    L = DEPTH - TF - t3
    g = box(0, 0, L, HE)
    for x in xs:
        w, _ = lancet(L * x, 20.0, 9.0, 40.0)
        g = g.difference(w)
    return g, L


def door_shape():
    g, _ = lancet(0.0, 0.0, DOOR_W, DOOR_H - DOOR_W * 0.866)
    return g


# ------------------------------------------------------------------ tower + spire
def tower_side():
    """YZ-plane tower side wall: local x = distance back from the gable's back face, local y = world z - FL."""
    L = TOWER_D - TF - t3
    zb = roof_top_z(TOWER) - FL
    g = box(0, zb, L, Z_TT - FL)
    g = g.difference(belfry(L / 2, Z_TT - FL - 4.0, w=9.0, h=15.0))
    return g, L


def tower_back():
    """XZ-plane tower back wall (local x about the axis): bottom edge follows the roof ridge (inverted V)."""
    pts = [(-TOWER, roof_top_z(TOWER) - FL), (0, roof_top_z(0) - FL), (TOWER, roof_top_z(TOWER) - FL),
           (TOWER, Z_TT - FL), (-TOWER, Z_TT - FL)]
    return Polygon(pts)              # solid: the glory and its spacer are glued to it (no belfry arch on the back)


def spire_faces():
    """Four walnut faces. Front/back are full triangles (thickness inward); the side faces are clipped where they
    meet the inner faces of the front/back faces. Returns [(shape, pose), ...]."""
    zb = Z_TT + t3
    A = (CX, Y_TC, zb + SPIRE_H)
    b = SPIRE_B
    out = []
    # front (-Y) and back (+Y): outer triangle, thickness inward
    for sgn in (-1, 1):
        mid = (CX, Y_TC + sgn * b, zb)
        v = _norm((A[0] - mid[0], A[1] - mid[1], A[2] - mid[2]))
        slant = math.dist(A, mid)
        u = (-1, 0, 0) if sgn < 0 else (1, 0, 0)
        origin = (CX + b, Y_TC + sgn * b, zb) if sgn < 0 else (CX - b, Y_TC + sgn * b, zb)
        tri = Polygon([(0, 0), (2 * b, 0), (b, slant)]).intersection(box(-1, -1, 2 * b + 1, slant * (1 - SPIRE_CUT / SPIRE_H)))
        out.append((tri, frame_pose(origin, u, v), "front" if sgn < 0 else "back"))
    # sides (-X, +X)
    fb = []
    for sgn in (-1, 1):
        mid = (CX, Y_TC + sgn * b, zb)
        nf = _norm(_cross((0, 0, 0) if False else (1, 0, 0), _norm((A[0] - mid[0], A[1] - mid[1], A[2] - mid[2]))))
        # outward normal of the front (sgn -1) / back (+1) face
        if _dot(nf, (0, sgn, 0)) < 0:
            nf = tuple(-c for c in nf)
        fb.append((nf, mid))
    for sgn in (-1, 1):
        mid = (CX + sgn * b, Y_TC, zb)
        v = _norm((A[0] - mid[0], A[1] - mid[1], A[2] - mid[2]))
        slant = math.dist(A, mid)
        u = (0, 1, 0) if sgn < 0 else (0, -1, 0)
        origin = (CX + sgn * b, Y_TC - b, zb) if sgn < 0 else (CX + sgn * b, Y_TC + b, zb)
        n = _cross(_norm(u), v)
        tri = Polygon([(0, 0), (2 * b, 0), (b, slant)]).intersection(box(-1, -1, 2 * b + 1, slant * (1 - SPIRE_CUT / SPIRE_H)))
        # clip: keep the part of the side face that lies inside both front/back plates' inner faces
        for nf, P in fb:
            # point X(a, c) = origin + a u + c v ; inside if nf . (X - P) <= -t3
            k0 = _dot(nf, tuple(origin[i] - P[i] for i in range(3))) + t3
            ka, kc = _dot(nf, _norm(u)), _dot(nf, v)
            # half-plane k0 + ka a + kc c <= 0  -> polygon
            big = 400.0
            if abs(kc) > 1e-9:
                pts = []
                for a_ in (-big, big):
                    pts.append((a_, -(k0 + ka * a_) / kc))
                side = 1 if kc > 0 else -1
                half = Polygon([pts[0], pts[1], (pts[1][0], pts[1][1] - side * big), (pts[0][0], pts[0][1] - side * big)])
            else:
                a_lim = -k0 / ka
                half = box(-big, -big, a_lim, big) if ka > 0 else box(a_lim, -big, big, big)
            tri = tri.intersection(half)
        out.append((largest(tri), frame_pose(origin, u, v), "left" if sgn < 0 else "right"))
    return out, A


# ------------------------------------------------------------------ roof
def roof_planes():
    """Left and right walnut roof planes. Notched round the tower front (the gable rises through the roof)."""
    eave_z = FL + HE - EAVE * s50
    L = (Y_B + ROOF_BACK) - Y_F
    out = []
    # right plane: u = +Y, v = up the slope toward the ridge (-x), thickness outward (+x, +z)
    sR = HW / c50 + EAVE
    # left plane extends until its underside meets the right plane's top surface
    sL = (t3 + 2 * HW * s50 + 2 * EAVE * s50 * c50) / math.sin(math.radians(2 * PITCH))
    for side, S in (("right", sR), ("left", sL)):
        g = box(0, 0, L, S)
        # notch round the tower front (gable thickness + 0.2 mm): local x 0 .. t6 + 0.2 from the front
        # distance along slope where the lateral offset is TOWER: S_at = (HW - TOWER)/c50 + EAVE
        s_at = (HW - TOWER - 0.2) / c50 + EAVE
        notch_x = (0, TF + 0.2) if side == "right" else (L - TF - 0.2, L)
        g = g.difference(box(notch_x[0], s_at, notch_x[1], S + 5))
        if side == "right":
            origin = (CX + HW + EAVE * c50, Y_F, eave_z)
            pose = frame_pose(origin, (0, 1, 0), (-c50, 0, s50))
        else:
            origin = (CX - HW - EAVE * c50, Y_B + ROOF_BACK, eave_z)
            pose = frame_pose(origin, (0, -1, 0), (c50, 0, s50))
        # no shingle raster (Step 0 cost trim)
        lines = []
        pass                       # plain walnut: no shingle raster (cost; the grain carries the plane)
        eng = unary_union(lines).intersection(g.buffer(-0.8)) if lines else None
        out.append((side, g, eng, pose))
    return out


# ------------------------------------------------------------------ dove + glory
def dove_layers():
    """The descending dove, seen from the front: head and beak down, wings spread up and out, tail fanned above.
    Local frame (mm), body axis on x = 0. Returns (back, front, sprig): back = full silhouette (opal), front = body,
    head and wing coverts (opal, a raised second layer), sprig = olive sprig in the beak (walnut)."""
    body = sweep([(0.0, -13.0, 4.6), (0.0, -4.0, 6.4), (0.0, 6.0, 6.0), (0.0, 13.0, 4.4)], 8)
    head = Point(0.0, -18.5, ).buffer(5.4, 48)
    beak = Polygon([(-2.0, -22.8), (0.0, -28.5), (2.0, -22.8)])
    tail = []
    for k in range(5):
        a = math.radians(90 + (k - 2) * 9.0)
        tail.append(sweep([(0.0, 11.0, 3.2), (13.0 * math.cos(a), 11.0 + 13.0 * math.sin(a), 3.0),
                           (21.0 * math.cos(a), 11.0 + 21.0 * math.sin(a), 2.4)], 6))
    wings, coverts = [], []
    for sgn in (-1, 1):
        sh = (sgn * 4.5, 3.0)
        for k, L in enumerate([35, 40, 41, 38, 32]):                # five primaries, clear gaps at the tips
            a = math.radians(6 + 13.0 * k)
            d = (sgn * math.cos(a), math.sin(a))
            wings.append(sweep([(sh[0], sh[1], 5.0), (sh[0] + 0.6 * L * d[0], sh[1] + 0.6 * L * d[1], 4.4),
                                (sh[0] + 0.9 * L * d[0], sh[1] + 0.9 * L * d[1], 3.2),
                                (sh[0] + L * d[0], sh[1] + L * d[1], 2.0)], 8))
        for k, L in enumerate([21, 24, 23, 20]):                    # coverts: a shorter fan on the front layer
            a = math.radians(12 + 14.0 * k)
            d = (sgn * math.cos(a), math.sin(a))
            coverts.append(sweep([(sh[0], sh[1], 5.0), (sh[0] + 0.65 * L * d[0], sh[1] + 0.65 * L * d[1], 4.4),
                                  (sh[0] + L * d[0], sh[1] + L * d[1], 2.6)], 8))
    back = smooth(unary_union([body, head, beak] + tail + wings), 0.5)
    front = smooth(unary_union([body.buffer(-0.8), head.buffer(-0.6)] + coverts), 0.5).intersection(back.buffer(-0.6))
    front = largest(front)
    # olive sprig held in the beak and lying across the amber hub (its whole back is a glue face on the hub):
    # a 3 mm stem and five 3.4 mm leaves
    stem = sweep([(0.0, -26.5, 1.5), (5.0, -27.0, 1.5), (10.0, -25.5, 1.5), (14.0, -23.0, 1.5)], 6)
    leaves = []
    for (x, y, ang) in [(2.5, -26.8, 330), (5.5, -27.0, 35), (8.5, -26.2, 325), (11.5, -24.8, 45),
                        (14.0, -23.0, 20)]:                    # leaves point forward along the stem, as olive does
        leaves.append(G.ellipse(x + 3.6 * math.cos(math.radians(ang)), y + 3.6 * math.sin(math.radians(ang)),
                                4.4, 1.7, 32, ang))
    sprig = unary_union([stem] + leaves).buffer(1.2, quad_segs=8).buffer(-1.2, quad_segs=8)
    sprig = smooth(sprig, 0.3)
    return back, front, sprig


DOVE_ROT = -16.0                # head turned down toward the chapel (descending)
DOVE_AT = (HUB[0], HUB[1] + 12.0)


def place_dove(g):
    g = affinity.rotate(g, DOVE_ROT, origin=(0, 0))
    return affinity.translate(g, *DOVE_AT)


def roof_clear_z(x):
    """Lowest z a glory ray may reach at x (glory plane, behind the tower): roof top + 4 mm."""
    dx = x - CX
    if abs(dx) > HW + EAVE * c50 + 2:
        return FL
    return roof_top_z(dx) + 4.0


def glory():
    """Glory plate in world (x, z): hub disc, light rays (long / short; any ray that would dip into the roof is
    shortened), and the beam falling to the base."""
    hx, hz = HUB
    rays = [Point(hx, hz).buffer(HUB_R, 96)]
    info = []
    for k in range(12):
        a = math.radians(90.0 + 30.0 * k)
        if abs(((math.degrees(a) - 265.0 + 180) % 360) - 180) < 20:
            continue                                         # the beam takes this direction
        L = 58.0 if k % 2 == 1 else 44.0
        d = (math.cos(a), math.sin(a))
        while L > HUB_R + 8:                                 # keep every ray clear of the roof
            ok = all(hz + t * L * d[1] - 2.0 >= roof_clear_z(hx + t * L * d[0]) for t in (0.5, 0.75, 1.0))
            if ok:
                break
            L -= 2.0
        r0 = HUB_R - 4.0
        w0, w1 = 7.0, 3.4
        if abs(math.degrees(a) - 180.0) < 1:
            w0, w1 = 8.0, 6.0                                # the tie ray: the spacer's glue land on the tower
        nrm = (-d[1], d[0])
        p0 = (hx + r0 * d[0], hz + r0 * d[1])
        p1 = (hx + L * d[0], hz + L * d[1])
        rays.append(Polygon([(p0[0] + nrm[0] * w0 / 2, p0[1] + nrm[1] * w0 / 2), (p1[0] + nrm[0] * w1 / 2, p1[1] + nrm[1] * w1 / 2),
                             (p1[0] - nrm[0] * w1 / 2, p1[1] - nrm[1] * w1 / 2), (p0[0] - nrm[0] * w0 / 2, p0[1] - nrm[1] * w0 / 2)]))
        rays.append(Point(p1).buffer(w1 / 2, 16))
        info.append(round(L))
    g = unary_union(rays)
    beam = beam_shape()
    g = smooth(unary_union([g, beam]), 0.6)
    g = g.difference(beam_cuts())
    return g


W_BOT, W_TOP = 14.0, 6.0        # beam taper (mm)
SLIT_W = 1.4


def beam_at(z):
    hx, hz = HUB
    fx, fz = FOOT
    t = (z - fz) / (hz - fz)
    return fx + (hx - fx) * t, W_BOT + (W_TOP - W_BOT) * t


def beam_shape(top=None):
    hx, hz = HUB
    fx, fz = FOOT
    top = hz if top is None else top
    xb, wb = beam_at(fz)
    xt, wt = beam_at(top)
    g = Polygon([(xb - wb / 2, fz), (xb + wb / 2, fz), (xt + wt / 2, top), (xt - wt / 2, top)])
    g = unary_union([g, box(xb - 8.0, fz - DEEP, xb + 8.0, fz + 0.01)])          # foot tab through step and base
    return g


def beam_cuts():
    """Two long internal slits (light shafts) where the beam is wide enough to keep three >= 2.2 mm bars, and the
    laser-cut peg hole."""
    fx, fz = FOOT
    z0 = fz + 10.0
    z1 = z0
    while beam_at(z1 + 1)[1] >= 3 * 2.2 + 2 * SLIT_W:
        z1 += 1
    cuts = []
    for sgn in (-1, 1):
        pts = []
        for z in (z0, z1):
            x, w = beam_at(z)
            off = sgn * (w / 6 + SLIT_W / 4)
            pts.append((x + off, z))
        cuts.append(LineString(pts).buffer(SLIT_W / 2, quad_segs=8))
    px, _ = beam_at(PEG_Z)
    cuts.append(Point(px, PEG_Z).buffer(PEG_HOLE / 2, 24))
    return unary_union(cuts)


def doubler_shape():
    """Amber doubler behind the beam, from the foot up to the hub's rim (6 mm beam all the way). It has the peg hole
    but no slits: seen through the front layer's slits it reads as a lighter single-thickness light shaft."""
    from shapely.geometry import Point as _P
    g = beam_shape(top=HUB[1] - HUB_R + 3.0)
    px, _ = beam_at(PEG_Z)
    return smooth(g, 0.6).difference(_P(px, PEG_Z).buffer(PEG_HOLE / 2, 24))


def spacer_shape():
    """Walnut spacer between the tower back and the glory: the overlap of the glory with the tower back, inset."""
    tb = affinity.translate(tower_back(), CX, FL)
    ov = tb.intersection(glory()).buffer(-1.0)
    return largest(smooth(ov, 0.5)) if not ov.is_empty else Polygon()


# ------------------------------------------------------------------ nameplate
def line1_cap():
    """13 mm caps; a name too wide at 13 mm falls back to 11 mm (still >= 9.5); wider still -> layout fails
    (NEEDS_REVIEW)."""
    if G.text_width(line1(), FONT, CAP1) + 0.6 * len(line1()) <= TEXT_MAX:
        return CAP1
    return CAP1_FALLBACK


def plate_geom():
    c1 = line1_cap()
    t1 = G.text(line1(), FONT, c1, 0.0, 0.0, "center", 0.6)
    t2 = G.text(line2(), FONT, CAP2, 0.0, 0.0, "center", 0.6)
    b1, b2 = t1.bounds, t2.bounds
    w = max(b1[2] - b1[0], b2[2] - b2[0])
    assert w <= TEXT_MAX, f"nameplate text {w:.1f} mm too long"
    # line 1 baseline / line 2 baseline (caps only: baseline = bottom of caps)
    gap = 4.5
    total = c1 + gap + CAP2
    m = (PLATE_H - total) / 2
    y2 = m
    y1 = m + CAP2 + gap
    t1 = affinity.translate(t1, 0, y1)
    t2 = affinity.translate(t2, 0, y2)
    plate = rrect(-PLATE_W / 2, 0, PLATE_W / 2, PLATE_H, 3.0)
    tl = t6 / math.cos(math.radians(LEAN))             # the tabs run down along the lean through the step
    plate = unary_union([plate, box(-PLATE_W / 2 + 18, -tl, -PLATE_W / 2 + 36, 0.01),
                         box(PLATE_W / 2 - 36, -tl, PLATE_W / 2 - 18, 0.01)])
    return plate, unary_union([t1, t2])


PLATE_Y = -59.0                 # the nameplate's back face where it meets the step


def plate_pose():
    a = math.radians(LEAN)
    return frame_pose((0.0, PLATE_Y, FL), (1, 0, 0), (0, math.sin(a), math.cos(a)))


def plate_slots(za, zb):
    """Slots for the leaning tabs in the layer za..zb (below the floor)."""
    a = math.radians(LEAN)
    s0, s1 = (FL - zb) / math.cos(a), (FL - za) / math.cos(a)
    y0 = PLATE_Y - s1 * math.sin(a) - t3 * math.cos(a) - SC / 2
    y1 = PLATE_Y - s0 * math.sin(a) + SC / 2
    return unary_union([box(x0 - SC / 2, y0, x0 + 18 + SC / 2, y1) for x0 in (-PLATE_W / 2 + 18, PLATE_W / 2 - 36)])


def plate_top():
    a = math.radians(LEAN)
    return PLATE_Y + PLATE_H * math.sin(a), FL + PLATE_H * math.cos(a)


# ------------------------------------------------------------------ build
def build():
    parts, comps = [], []
    info = {}
    # ---- base
    L1 = rrect(-BX, -BY, BX, BY, 10.0)
    L2 = rrect(-BX + L2_IN, -BY + L2_IN, BX - L2_IN, BY - L2_IN, 7.0)
    slots, deep = [], []
    # wall tabs (through the walnut step, resting on the maple base)
    for x in (-HW + 12, HW - 12):
        slots.append(tab_slot(CX + x, Y_F + TF / 2, 12.0, TF))
        slots.append(tab_slot(CX + x, Y_B - t3 / 2, 12.0, t3))
    sw, SL = side_wall((0.30,))
    deep.append(tab_slot(FOOT[0] + 0.0, GY + tA / 2, 16.0, 2 * tA))                 # beam + doubler
    L2 = L2.difference(unary_union(slots + deep + [plate_slots(Z_L2, FL)]))
    L1 = L1.difference(unary_union(deep))
    py, pz = plate_top()
    assert Y_F - py >= 15.0, f"chapel only {Y_F - py:.1f} mm behind the nameplate top (rule 30)"
    info["plate_gap"] = round(Y_F - py, 1)
    parts += [
        Part("base_maple", MS6, L1, poses=[Pose((0, 0, Z_L1))],
             note="Solid maple base (rounded rectangle 180 x 148): the floor of the gable and nameplate tab slots; "
                  "the beam tab passes through it (a 12.8 mm socket; felt pads lift the base off the desk)."),
        Part("step_walnut", WS6, L2, poses=[Pose((0, 0, Z_L2))],
             note="Solid walnut step 6.4 mm, inset 6 mm: the dark field the chapel stands on; through-slots for the "
                  "gable, beam and nameplate tabs."),
    ]

    # ---- nameplate
    plate, txt = plate_geom()
    info["text"] = {"nameplate": txt}
    parts.append(Part("nameplate", MS3, plate, engrave=txt, poses=[plate_pose()],
                      note=f"Solid maple nameplate leaning back {LEAN:.0f} deg at the front of the step: '{line1()}' ({line1_cap()} mm "
                           f"caps) over '{line2()}' ({CAP2} mm caps), Fraunces Medium, engraved dark. Two leaning tabs "
                           f"through the step, resting on the base."))

    # ---- chapel walls
    parts.append(Part("gable_front", MS3, front_gable(), poses=[front_plate(CX, Y_F + TF, FL)],
                      note="Solid maple front gable rising into the tower front: the lancet window opening (the panes "
                           "lap 3 mm behind its edge), the belfry arch, two tabs."))
    parts.append(Part("gable_back", MS3, back_gable(), poses=[front_plate(CX, Y_B, FL)],
                      note="Solid maple back gable: the same lancet opening, open, so room light passes through the "
                           "nave and lights the stained glass from behind."))
    parts.append(Part("side_wall_left", MS3, sw, poses=[side_plate(CX - HW + t3, Y_F + TF + SL, FL, right=False)],
                      note="Solid maple side wall (left, seen in the 3/4 view), between the gables and glued to "
                           "them: one small lancet opening and the walnut side door."))
    swr, _ = side_wall((0.5,))
    parts.append(Part("side_wall_right", MS3, swr, poses=[side_plate(CX + HW - t3, Y_F + TF, FL, right=True)],
                      note="Solid maple side wall (right), between the gables and glued to them: one lancet opening "
                           "(it lets side light into the nave)."))
    # side door (walnut onlay on the left wall, near the front)
    parts.append(Part("door", WS3, affinity.translate(door_shape(), SL * 0.74, 0.0),
                      poses=[side_plate(CX - HW, Y_F + TF + SL, FL, right=False)],
                      note="Solid walnut arched side door, glued on the left wall near the front."))
    # ---- tracery + panes + diffuser
    pieces, T = pane_pieces()
    parts.append(Part("tracery", WS3, T["tracery"], poses=[front_plate(CX, Y_F, FL)],
                      note="Solid walnut tracery over the window: frame, mullion, two pointed lights, two transoms, "
                           "an oculus with a plain cross. 3 mm bars. Glued on the gable front."))
    k = 0
    for c, ps in pieces.items():
        cname = {BLUE: "cobalt", RUBY: "ruby", AMBER: "amber"}[c]
        for i, p in enumerate(ps):
            k += 1
            parts.append(Part(f"pane_{cname}_{i + 1}", c, p, poses=[front_plate(CX, Y_F + TF + tA, FL)],
                              note=f"Through-coloured {cname} acrylic pane, not engraved: glued behind the gable, lapping "
                                   f"3 mm behind the opening's edge; its seams to the other colours lie behind the bars."))
    parts.append(Part("diffuser", OPAL, T["win"].buffer(PANE_LAP, join_style=1), poses=[front_plate(CX, Y_F + TF + 2 * tA, FL)],
                      note="Satin opal diffuser glued behind the panes: it spreads the light that "
                           "comes through the nave so the glass glows evenly."))
    info["panes"] = {c: len(ps) for c, ps in pieces.items()}

    # ---- roof
    for side, g, eng, pose in roof_planes():
        parts.append(Part(f"roof_{side}", WS3, g, engrave=eng, poses=[pose],
                          note=f"Solid walnut roof plane ({side}), 50 deg pitch, eave overhang 7 mm, plain; "
                               f"notched round the tower front."))

    # ---- tower
    ts, TL = tower_side()
    parts.append(Part("tower_side", MS3, ts,
                      poses=[side_plate(CX + TOWER - t3, Y_F + TF, FL, right=True),
                             side_plate(CX - TOWER + t3, Y_F + TF + TL, FL, right=False)],
                      note="Solid maple tower side (x2): belfry arch; bottom edge rests on the roof."))
    parts.append(Part("tower_back", MS3, tower_back(), poses=[front_plate(CX, Y_F + TOWER_D, FL)],
                      note="Solid maple tower back (solid, the glory spacer is glued to it); its bottom edge straddles the ridge."))
    cor = rrect(-CORNICE, -CORNICE, CORNICE, CORNICE, 1.0)
    parts.append(Part("cornice", WS3, cor, poses=[Pose((CX, Y_TC, Z_TT))],
                      note="Solid walnut cornice on the tower top; the spire stands on it."))
    sf, apex = spire_faces()
    for shp, pose, nm in sf:
        parts.append(Part(f"spire_{nm}", WS3, shp, poses=[pose],
                          note="Solid walnut spire face (four faces glued edge to face round a square)."))
    info["apex"] = apex
    z_cut = apex[2] - SPIRE_CUT
    sock = 3.0 + SC
    cap = rrect(-CAP, -CAP, CAP, CAP, 0.8).difference(box(-sock / 2, -sock / 2, sock / 2, sock / 2))
    parts.append(Part("spire_cap", WS6, cap, poses=[Pose((CX, Y_TC, z_cut))],
                      note="Solid walnut cap, 10 x 10 x 6.4, on the truncated spire top; its laser-cut square socket "
                           "takes the cross upright."))
    z_top = z_cut + t6
    # brass cross: two 3 mm square bars, halved and epoxied; the upright passes through the cap 14 mm into the spire
    comps.append(Component("cross_upright", "box", (3.0, 3.0, 44.0), "brass",
                           [Pose((apex[0] - 1.5, apex[1] - 1.5, z_top - 14.0))]))
    comps.append(Component("cross_arm", "box", (16.0, 3.0, 3.0), "brass",
                           [Pose((apex[0] - 8.0, apex[1] - 1.5 - 0.01, z_top + 18.0))]))
    info["cross_top"] = z_top + 30.0

    # ---- glory, beam, dove
    gl = glory()
    parts.append(Part("glory", AMBER, gl, poses=[front_plate(0.0, GY + tA / 2, 0.0)],
                      note="Translucent amber acrylic glory: light rays round the dove, passing behind the steeple, and "
                           "the tapered beam that falls to the base (two slits as light shafts, the laser-cut peg "
                           "hole; foot tab through step and base). Not engraved."))
    parts.append(Part("beam_doubler", AMBER, doubler_shape(), poses=[front_plate(0.0, GY + tA / 2 + tA + 0.05, 0.0)],
                      note="Amber doubler glued behind the beam from the foot up to the hub's rim: a 6 mm beam all the "
                           "way, the same peg hole; no slits (the front layer's slits show it as lighter light shafts)."))
    sp = spacer_shape()
    assert sp.area > 100.0, f"spacer glue land only {sp.area:.0f} mm2"
    parts.append(Part("glory_spacer", WS3, sp, poses=[front_plate(0.0, GY - tA / 2, 0.0)],
                      note="Solid walnut spacer glued between the tower back and the glory where the rays pass behind "
                           "the tower: chapel and glory become one piece and the beam is braced."))
    info["spacer_mm2"] = round(sp.area)
    back, front, sprig = dove_layers()
    db = place_dove(back)
    sg = place_dove(sprig).difference(db.buffer(0.3))
    sg = largest(sg)
    assert sg.within(gl.buffer(-0.3)), "olive sprig must lie wholly on the amber (full glue face)"
    parts.append(Part("dove_body", OPAL, db, poses=[front_plate(0.0, GY - tA / 2, 0.0)],
                      note="Satin opal dove, back layer: the full silhouette, wings spread, five primaries a side, "
                           "tail fanned."))
    parts.append(Part("dove_wing", OPAL, place_dove(front), poses=[front_plate(0.0, GY - tA / 2 - tA, 0.0)],
                      note="Satin opal dove, front layer: body, head and wing coverts, raised over the primaries."))
    parts.append(Part("olive_sprig", WS3, sg, poses=[front_plate(0.0, GY - tA / 2, 0.0)],
                      note="Solid walnut olive sprig, in the dove's own plane, held at the beak and lying across the "
                           "amber hub (its whole back glued to the amber)."))
    # rosary peg: 3/32 in brass rod through the laser-cut hole in beam + doubler, 18 mm proud, brass end bead
    bx, _ = beam_at(PEG_Z)
    y_back = GY + tA / 2 + tA + 0.05
    comps.append(Component("rosary_peg", "cyl", (ROD_D / 2, 2 * tA + 18.0), "brass",
                           [Pose((bx, y_back, PEG_Z), (90.0, 0.0, 0.0))]))
    comps.append(Component("rosary_peg_bead", "cyl", (2.4, 3.0), "brass",
                           [Pose((bx, y_back - 2 * tA - 18.0 + 1.0, PEG_Z), (90.0, 0.0, 0.0))]))
    info["peg"] = (round(bx, 1), PEG_Z)
    return parts, comps, info


ASSEMBLY = [   # all workshop (ships assembled); wood glue unless noted; CA = acrylic-safe cyanoacrylate
    "Brass cross: halve the two 3 mm square bars at the crossing, epoxy, polish and lacquer.",
    "Window: glue the walnut tracery on the front gable's face, opening aligned (clamp 20 min). Lay the gable face "
    "down; lay the amber, ruby and cobalt panes on its back over the opening (each laps 3 mm behind the opening's "
    "edge, seams under the bars) and tack each with CA; lay the opal diffuser over them and tack it at the edges.",
    "Base: glue the walnut step on the maple base, slots aligned (clamp 20 min).",
    "Walls: push the front and back gables' tabs into their step slots; glue the two side walls between the gables "
    "(they stand on the step, no tabs); glue the walnut side door on the left wall's face.",
    "Roof: glue the right roof plane, then the left plane over it at the ridge.",
    "Tower: glue the two sides and the back onto the roof behind the gable's tower front; glue the cornice on top; "
    "glue the four spire faces (front and back first, then the sides between them); glue the walnut cap on the "
    "truncated tip; epoxy the cross upright through the cap's socket.",
    "Glory: CA the amber doubler behind the beam (peg holes aligned; it runs from the foot to the hub rim); CA the opal wing layer on the body "
    "layer, the dove on the hub, the walnut sprig across the hub at the beak; epoxy the brass peg through the "
    "laser-cut hole and the brass bead on its end.",
    "Join: glue the walnut spacer on the tower back; push the beam's foot tab through step and base and press the "
    "glory onto the spacer (CA on the spacer, glue on the tab).",
    "Nameplate: push its two leaning tabs into their step slots; a drop of glue each. Four felt pads under the base.",
    "Check, dust, foam-pack (one piece).",
]

EXTRAS_COST = 8.0
EXTRAS = (EXTRAS_COST, "two 3 mm square brass bars (cross, ~$0.90), 3/32 in brass rod 30 mm (rosary peg, ~$0.30), "
                       "brass end bead for the peg (~$0.25), "
                       "wood glue + acrylic-safe CA + 5-minute epoxy (~$1.30), 4 felt pads (~$0.40), 230 x 170 x 270 "
                       "box with foam cradle for the assembled piece (~$4.55), care card (~$0.30) (ESTIMATE)")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


@product
def chapel_keepsake():
    parts, comps, info = build()
    n_pieces = sum(len(G.polys(p.shape)) * p.qty for p in parts)
    summary = ("Chapel Keepsake: a free-standing layered chapel about 180 x 148 mm and 241 mm tall, shipped "
               "assembled. Maple walls, a pitched walnut roof and a belfry tower with a walnut spire and a brass cross. "
               "A tall lancet window of through-coloured cobalt, ruby and amber acrylic in walnut tracery glows with "
               "the light that comes through the nave. A descending opal dove with an olive sprig in amber light rays "
               "that pass behind the steeple; the beam of light carries a brass peg for the buyer's rosary or pendant. "
               "Stepped maple and walnut base with an engraved maple nameplate.")
    return Product(
        SLUG, "Chapel Keepsake", PRICE, "faith", summary, parts, components=comps, camera="front_3q", priority=1,
        hardware=["Brass cross: two 3 mm square brass bars, halved and epoxied",
                  "1 x brass rod 3/32 in, 30 mm (rosary peg) + brass end bead",
                  "Wood glue, acrylic-safe CA, 5-minute epoxy; 4 felt pads"],
        assembly=ASSEMBLY,
        sample_text=f"{line1()} / {line2()}",
        personalization="Name and year (line 1, 13 mm caps; 11 mm for long names) and occasion (line 2, 9.5 mm caps). See "
                        "personalization.json.",
        process_notes=f"{len(parts)} distinct parts, {n_pieces} pieces.")


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(len(G.polys(p.shape)) * p.qty for p in parts), "pieces", info["panes"],
          "apex", tuple(round(a, 1) for a in info["apex"]))
    T = tracery()
    print("panes", len(T["panes"]), "zs", round(T["zs"], 1), "top", round(T["top"], 1))
