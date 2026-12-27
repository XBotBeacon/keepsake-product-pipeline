"""game-ball-trophy (family 1 "Sports trophies", product 2 of REBUILD_PLAN.md): a correct-seam game ball bursting
through its sport's goal. Hero variant built here: BASKETBALL, mid-swish on the rim.

Round 2 (midcheck_game_ball.md, FIX FIRST): bigger ball resting on a smaller gold rim, mostly above it; whole slices
with a recessed black equator ring; a swept six-panel diamond-mesh net; a smaller backboard, no block behind it.
Round 3 (CONTINUE, cost-down to about $375): 90 mm ball; two-layer walnut plinth + maple court (riser box and
sub-deck dropped); the nameplate is a satin brass band (laser-marked dark) across the plinth's front edge; the net has
no side frames (joints hidden in the mesh), tapers to 58 % and kicks out 10 mm; the ball is turned so the slice
stack's edge-on side faces away; a clean two-layer walnut post (no hidden gooseneck lamination).

WORLD: X right, Y back (viewer at -Y), Z up, mm. Desk at z = 0.

Three modules, so later variants (soccer ball + net, volleyball, baseball on home plate, football through uprights)
swap the ball and the goal and keep the base (interface in 05_3D_Models/game-ball-trophy/BUILD_NOTES.md):
  base_parts(anchors)   -> two-layer walnut plinth, maple court/field top with its inlay, brass band nameplate
  ball_basketball()     -> the ball's parts in its own frame (centre at the origin); ball_place() poses it
  goal_hoop()           -> rim, net, backboard, pole; returns anchors (ball centre, pole slot, hoop xy)

THE BALL is a real 3D construction: 29 whole vertical slices of 3 mm cast acrylic stacked along the ball's own X axis
on two hidden brass pins. The seams are CORRECT basketball seams, all four in black acrylic and all recessed:
  * two great circles that cross at right angles: the centre slice (plane x = 0) and the equator ring (plane z = 0,
    a true circle in two C-halves that slide into notches in every slice);
  * the two curved side seams: small circles in planes x = +-27 mm, parallel to the x = 0 great circle.
The black slices are 1 mm smaller in radius than the sphere and the equator ring sits 1.2 mm under it, so every seam
reads as a dark recessed line.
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

SLUG = "game-ball-trophy"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
MODEL_DIR = os.path.join(ROOT, "05_3D_Models", SLUG)
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; runtime only)
_COL = ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm)", "ponoko")
for key, label, render in [
        ("acrylic_orange_3", "Cast acrylic, orange 3 mm (Ponoko stock colour)", "orange_photo"),
        ("acrylic_black_3", "Cast acrylic, black 3 mm", "black_metal")]:
    MATERIALS.setdefault(key, dict(t=3.0, label=label, render=render, laser=True))
    costing.RATES.setdefault(key, _COL)

OR, BK, WH, GD, CL = "acrylic_orange_3", "acrylic_black_3", "acrylic_white_3", "acrylic_gold_3", "acrylic_clear_3"
W3, W6, M3, M6 = "walnut_3", "walnut_6", "maple_3", "maple_6"
tA, tW3, tW6 = 3.0, 3.2, 6.4

# ------------------------------------------------------------------ text
NAME = "MAYA ORTIZ"
YEAR = "2027"
LINE2 = "1,000 POINTS"
NUMBER = "14"
CAP = 9.5
NUM_CAP = 18.0
FONT = "fraunces_medium"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
TRACK = 0.9
PRICE = 379

# ------------------------------------------------------------------ small rotation library (Blender XYZ euler)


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


def compose(frame_loc, frame_rot, pose):
    """Pose given in a local frame -> world pose."""
    Mf = euler_m(frame_rot)
    loc = tuple(frame_loc[i] + mv(Mf, pose.loc)[i] for i in range(3))
    return Pose(loc, m_euler(mm3(Mf, euler_m(pose.rot))))


def v_sub(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def v_add(a, b):
    return tuple(a[i] + b[i] for i in range(3))


def v_mul(a, k):
    return tuple(a[i] * k for i in range(3))


def v_dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def v_cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def v_norm(a):
    L = math.sqrt(v_dot(a, a))
    return tuple(c / L for c in a)


YZ = (90.0, 0.0, 90.0)          # local x -> world y, local y -> z, thickness -> +x
XZ = (90.0, 0.0, 0.0)           # local x -> x, local y -> z, thickness -> -y (front face at loc.y - t)


def xz_pose(y_front, t, x=0.0, z=0.0):
    return Pose((x, y_front + t, z), XZ)


def rr(g, r):
    return g.buffer(-r, join_style="round").buffer(r, join_style="round")


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


# ================================================================== BALL MODULE (basketball)
BALL_R = 45.0
PITCH = 3.0
NK = 14                                 # slices k = -14..14 (29 x 3 mm = 87 mm; the poles are the end caps)
SEAM_K = {0, 9}                         # |k| of the black slices: centre great circle + side seams (x = +-27)
SEAM_RECESS = 1.0
EQ_RO, EQ_RI = BALL_R - 1.2, BALL_R - 4.4   # equator ring (true circle, recessed 1.2 mm)
EQ_H = tA + SC                          # notch height in the slices
PIN_Z = 19.0
PIN_KMAX = 12
PIN_HOLE = 3.3                          # 1/8 in brass rod, slip fit (glued)


def slice_r(k):
    x = abs(k) * PITCH
    return math.sqrt(max(BALL_R ** 2 - x ** 2, 0.0))


def ball_basketball():
    """Parts in the BALL FRAME (centre at the origin, slices along +X, equator ring in z = 0).
    Returns (parts, components)."""
    parts, comps = [], []
    for ak in range(0, NK + 1):
        x = ak * PITCH
        seam = ak in SEAM_K
        r = slice_r(ak) - (SEAM_RECESS if seam else 0.0)
        disc = Point(0, 0).buffer(r, 128)
        # equator notches: the ring's footprint in this slice's plane (open to the outside)
        if x < EQ_RI:
            yin = math.sqrt(EQ_RI ** 2 - x ** 2) - 0.2
            notch = unary_union([box(yin, -EQ_H / 2, r + 1, EQ_H / 2), box(-r - 1, -EQ_H / 2, -yin, EQ_H / 2)])
        else:
            notch = box(-r - 1, -EQ_H / 2, r + 1, EQ_H / 2)
        sl = disc.difference(notch)
        if ak <= PIN_KMAX:
            sl = sl.difference(unary_union([Point(0, s * PIN_Z).buffer(PIN_HOLE / 2, 24) for s in (1, -1)]))
        pieces = G.polys(sl)
        ks = [ak] if ak == 0 else [ak, -ak]
        what = ("centre great-circle seam" if ak == 0 else "curved side seam") if seam else "panel slice"
        for pi, pc in enumerate(sorted(pieces, key=lambda p: -p.bounds[3])):
            nm = (f"ball_seam_{ak:02d}" if seam else f"ball_s{ak:02d}") + ("" if len(pieces) == 1 else "ab"[pi])
            poses = [Pose((k * PITCH - tA / 2, 0.0, 0.0), YZ) for k in ks]
            parts.append(Part(nm, BK if seam else OR, pc, poses=poses,
                              note=f"Ball {what}: whole slice r {r:.1f} mm at x = {x:.0f} mm"
                                   + (" (1 mm under the sphere: a recessed black seam)" if seam else "")
                                   + "; notched front and back for the equator ring"
                                   + ("; threaded on both brass pins." if ak <= PIN_KMAX else "; glued.")
                                   + (" The equator splits this end slice into an upper and a lower piece."
                                      if len(pieces) > 1 else "")))
    ring = Point(0, 0).buffer(EQ_RO, 192).difference(Point(0, 0).buffer(EQ_RI, 192))
    half = ring.intersection(box(-EQ_RO - 1, -EQ_RO - 1, EQ_RO + 1, 0.0))
    parts.append(Part("ball_equator", BK, half,
                      poses=[Pose((0.0, 0.0, -tA / 2)), Pose((0.0, 0.0, -tA / 2), (0, 0, 180))],
                      note="Black equator ring (the great-circle seam crossing the centre seam at right angles), a "
                           "true circle 0.8 mm under the sphere, in two C-halves that slide into the slices' notches "
                           "from the front and the back."))
    L = (2 * PIN_KMAX + 1) * PITCH - 1.0
    comps.append(Component("ball_pin", "cyl", (3.175 / 2, L), "brass",
                           [Pose((-L / 2, 0.0, s * PIN_Z), (0, 90, 0)) for s in (1, -1)],
                           note="1/8 in brass rod, hidden inside the ball (aligns the slices)."))
    return parts, comps


def ball_place(parts, comps, centre, rot):
    for obj in list(parts) + list(comps):
        obj.poses = [compose(centre, rot, q) for q in obj.poses]


# ================================================================== GOAL MODULE (hoop)
Z_DECK = 2 * 6.4 + 3.0        # court top (two walnut 6.4 plinth layers + the maple 3 court)
ZR = Z_DECK + 86.0            # top of the rim
RIM_RO, RIM_RI = 47.0, 40.0
HOOK_RI, HOOK_RO = 38.5, 50.0
BALL_UP = math.sqrt(BALL_R ** 2 - RIM_RI ** 2)    # the ball rests on the rim's inner edge
BB_W, BB_H = 110.0, 78.0
BB_FRONT = 50.0               # front face of the clear board
YC = BB_FRONT - tA - 6.0 - RIM_RO                 # hoop centre (y): rim 6 mm clear of the board's front layers
BB_Z0 = ZR - 14.0
PAD_H = 18.0                  # black bottom pad band (the rim mounts through it)
POLE_Y = (62.0, 76.0)
POLE_X = 6.4                  # two walnut 6.4 layers = 12.8 mm
TONGUE_W = 22.0
# net: hexagonal diamond-mesh frustum, swept as if the ball is still moving
N_PAN = 6
NET_TOP_IN, NET_BOT_IN = 40.4, 23.5     # inscribed radius at the top (under the hook plate) and at the bottom
NET_H = 54.0
NET_SWEEP = (10.0, -2.0)                # bottom offset (x, y): the net kicks out to the right
NET_FACE = -112.0                       # one panel faces the camera
CORD = 2.2


def net_panels():
    """Six planar diamond-mesh panels (a sheared hexagonal frustum: every face is planar). Returns
    [(shape2d, pose, tab_hulls_xy)]."""
    z0 = ZR - 2 * tA
    out = []
    Rt = NET_TOP_IN / math.cos(math.pi / N_PAN)
    Rb = NET_BOT_IN / math.cos(math.pi / N_PAN)
    for j in range(N_PAN):
        a0 = math.radians(NET_FACE + 60 * j - 30)
        a1 = math.radians(NET_FACE + 60 * j + 30)
        T1 = (Rt * math.cos(a0), YC + Rt * math.sin(a0), z0)
        T2 = (Rt * math.cos(a1), YC + Rt * math.sin(a1), z0)
        B1 = (Rb * math.cos(a0) + NET_SWEEP[0], YC + Rb * math.sin(a0) + NET_SWEEP[1], z0 - NET_H)
        B2 = (Rb * math.cos(a1) + NET_SWEEP[0], YC + Rb * math.sin(a1) + NET_SWEEP[1], z0 - NET_H)
        u = v_norm(v_sub(T2, T1))
        mid = v_mul(v_add(T1, T2), 0.5)
        outward = v_norm((mid[0], mid[1] - YC, 0.0))
        n0 = v_cross(u, v_sub(B1, T1))
        w = v_norm(n0)
        if v_dot(w, outward) < 0:
            w = v_mul(w, -1)
        v = v_cross(w, u)
        M = [[u[i], v[i], w[i]] for i in range(3)]
        to2 = lambda P: (v_dot(v_sub(P, T1), u), v_dot(v_sub(P, T1), v))
        q = [to2(T1), to2(T2), to2(B2), to2(B1)]
        trap = Polygon(q)
        side = trap.buffer(-0.8, join_style="mitre")          # clear of the neighbour panels at the shared edges
        # lattice: frame on the top and both sides + two families of diagonal cords; free cord ends at the bottom
        frame_in = trap.buffer(-CORD - 0.8, join_style="mitre")
        vb = max(p[1] for p in q[2:])                          # bottom edge (v < 0: v points up)
        # top cord only: no side frames, so the panel joints are hidden in the mesh (the diagonal cords of
        # neighbouring panels meet at the shared edge like one continuous net)
        frame = side.difference(frame_in).intersection(box(-200, -CORD - 0.8, 200, 50))
        cords = []
        span = 15.0
        ang = math.radians(62)
        for s in (1, -1):
            for kk in range(-12, 13):
                x0 = q[0][0] - 20 + kk * span
                p0 = (x0, 10.0)
                p1 = (x0 + s * 120 / math.tan(ang), -110.0)
                cords.append(LineString([p0, p1]).buffer(CORD / 2, cap_style="flat"))
        lat = unary_union([frame, unary_union(cords).intersection(side)])
        lat = largest(lat)
        # round the diamond openings (knots) and drop slivers: no web under 2 mm anywhere
        holes = Polygon(lat.exterior).difference(lat).buffer(-1.2, join_style="round").buffer(1.2, join_style="round")
        lat = largest(Polygon(lat.exterior).difference(holes))
        lat = Polygon(lat.exterior, [i for i in lat.interiors if Polygon(i).area > 6.0])
        # tabs (2) at the top edge, up into the hook plate's open slots
        L = q[1][0]
        tabs = unary_union([box(L / 2 + s * 10 - 3, -0.5, L / 2 + s * 10 + 3, tA + 0.3) for s in (-1, 1)])
        shape = unary_union([lat, tabs])
        pose = Pose(T1, m_euler(M))
        # footprint of each tab in the hook plate (projected tab volume, opened toward the centre)
        hulls = []
        for s in (-1, 1):
            pts = []
            for a in (L / 2 + s * 10 - 3, L / 2 + s * 10 + 3):
                for b in (-0.5, tA + 0.3):
                    for c in (0.0, tA):
                        P = v_add(T1, v_add(v_mul(u, a), v_add(v_mul(v, b), v_mul(w, c))))
                        pts.append((P[0], P[1]))
            hull = MultiPoint(pts).convex_hull
            inward = v_mul(outward, -6.0)
            hull = unary_union([hull, affinity.translate(hull, inward[0], inward[1])]).convex_hull
            hulls.append(hull.buffer(SC / 2 + 0.2, join_style="mitre"))
        out.append((shape, pose, hulls))
    return out


def goal_hoop():
    parts, comps = [], []
    zhook = ZR - 2 * tA
    ring = Point(0, YC).buffer(RIM_RO, 160).difference(Point(0, YC).buffer(RIM_RI, 160))
    parts.append(Part("rim", GD, ring, poses=[Pose((0, 0, ZR - tA))],
                      note="Gold-mirror rim (the metal-look rim): the ball rests on its inner edge, glued."))
    panels = net_panels()
    tongue_y1 = BB_FRONT + 2 * tA                       # through the front pad, the board and the back pad
    hook = unary_union([Point(0, YC).buffer(HOOK_RO, 160),
                        box(-TONGUE_W / 2, YC, TONGUE_W / 2, tongue_y1)]).difference(Point(0, YC).buffer(HOOK_RI, 160))
    hook = hook.difference(unary_union([h for _, _, hs in panels for h in hs]))
    parts.append(Part("rim_hook_plate", BK, largest(hook), poses=[Pose((0, 0, zhook))],
                      note="Black hook plate under the rim: twelve open slots take the net panels' tabs; its tongue "
                           "runs back through the black pads and the clear board into the pole's arm."))
    for j, (shape, pose, _) in enumerate(panels):
        parts.append(Part(f"net_panel_{j + 1}", WH, shape, poses=[pose],
                          note="Net panel, white acrylic diamond mesh (2.2 mm cords), one of six forming a swept "
                               "hexagonal net; two tabs up into the hook plate; the cords' free ends are the fringe."))
    # ---- backboard: clear board, black bottom pads front and back, white border front and back, raised square
    bb = rr(box(-BB_W / 2, BB_Z0, BB_W / 2, BB_Z0 + BB_H), 3.0)
    tslot = box(-(TONGUE_W + SC) / 2, zhook - SC / 2, (TONGUE_W + SC) / 2, zhook + tA + SC / 2)
    pad = bb.intersection(box(-BB_W, BB_Z0 - 1, BB_W, BB_Z0 + PAD_H))
    border = bb.difference(rr(box(-BB_W / 2 + 5, BB_Z0 + PAD_H, BB_W / 2 - 5, BB_Z0 + BB_H - 5), 1.5)) \
        .difference(pad.buffer(0.01))
    parts.append(Part("backboard", CL, bb.difference(tslot), poses=[xz_pose(BB_FRONT, tA)],
                      note="Clear acrylic backboard (110 x 78); the rim tongue passes through its slot."))
    parts.append(Part("backboard_pad", BK, pad.difference(tslot),
                      poses=[xz_pose(BB_FRONT - tA, tA), xz_pose(BB_FRONT + tA, tA)],
                      note="Black bottom pad, one on each face of the board: the rim tongue passes through both and "
                           "the pole arm is glued to the back one (nothing shows through the glass)."))
    parts.append(Part("backboard_border", WH, largest(border), poses=[xz_pose(BB_FRONT - tA, tA)],
                      note="White border on the board's face (with the pads the board edge reads 6-9 mm thick)."))
    sq = box(-21, ZR + 6.0, 21, ZR + 36.0)
    square = sq.difference(sq.buffer(-3.0, join_style="mitre"))
    parts.append(Part("backboard_square", WH, square, poses=[xz_pose(BB_FRONT - tA, tA)],
                      note="White shooter's square, raised 3 mm on the board's face."))
    # ---- pole: a clean walnut post (two laminations) with a short arm shoe to the board's back pad; black collar
    y0, y1 = POLE_Y
    yb = BB_FRONT + 2 * tA
    post = box(y0, Z_DECK - 1, y1, ZR + 24)
    shoe = box(yb, BB_Z0, y1, ZR + 24)
    ptab = box(y0 + 2, 0.0, y1 - 2, Z_DECK)
    pole = rr(unary_union([post, shoe, ptab]), 1.5)
    pole = unary_union([pole, ptab])
    parts.append(Part("pole", W6, pole, poses=[Pose((x, 0, 0), YZ) for x in (-POLE_X, 0.0)],
                      note="Pole, two laminated walnut 6.4 profiles (12.8 mm): a straight post with its arm shoe "
                           "glued to the board's back pad; the tab drops through the court into the lower plinth."))
    cx0, cx1, cy0, cy1 = -12.0, 12.0, y0 - 5, y1 + 5
    collar = rr(box(cx0, cy0, cx1, cy1), 3.0).difference(box(-POLE_X - SC / 2, y0 - SC / 2, POLE_X + SC / 2, y1 + SC / 2))
    parts.append(Part("pole_collar", BK, collar, poses=[Pose((0, 0, Z_DECK + i * tA)) for i in range(2)],
                      note="Black padded collar, two layers round the foot of the pole."))
    anchors = dict(ball_centre=(0.0, YC, ZR + BALL_UP),
                   pole_tab=box(-POLE_X - SC / 2, y0 + 2 - SC / 2, POLE_X + SC / 2, y1 - 2 + SC / 2),
                   hoop_xy=(0.0, YC))
    return parts, comps, anchors


# ================================================================== BASE MODULE (two-layer walnut plinth, maple court, brass band)
PL = (-112.0, 112.0, -94.0, 84.0)         # walnut plinth x0 x1 y0 y1
PL_R = 10.0
DECK = (-104.0, 104.0, -88.0, 78.0)          # maple court (a 6 mm step in from the plinth)
COURT_S = 12.0                             # court scale, mm per metre
BASELINE_Y = 12.0
LINE_W = 1.2
BAND = "anod_gold_0_5"


def court_geom(hoop_xy):
    hx = hoop_xy[0]
    hy = BASELINE_Y - 1.575 * COURT_S
    hw = LINE_W / 2
    lane_w, lane_d = 4.9 * COURT_S, 5.8 * COURT_S
    ft_y = BASELINE_Y - lane_d
    lane = box(hx - lane_w / 2, ft_y, hx + lane_w / 2, BASELINE_Y)
    lines = [LineString([(-200, BASELINE_Y), (200, BASELINE_Y)]).buffer(hw, cap_style="flat")]
    ftc = Point(hx, ft_y).buffer(1.8 * COURT_S, 96).exterior.buffer(hw)
    lines.append(ftc.difference(box(-200, ft_y, 200, 200)))
    r3, xc = 6.75 * COURT_S, 6.6 * COURT_S
    ym = hy - math.sqrt(r3 ** 2 - xc ** 2)
    lines.append(Point(hx, hy).buffer(r3, 160).exterior.buffer(hw).difference(box(-200, ym, 200, 200)))
    lines += [LineString([(hx + s * xc, BASELINE_Y), (hx + s * xc, ym)]).buffer(hw, cap_style="flat") for s in (-1, 1)]
    lines.append(Point(hx, hy).buffer(1.25 * COURT_S, 64).exterior.buffer(hw).difference(box(-200, hy, 200, 200))
                 .difference(lane.buffer(-0.01)))
    return lane, unary_union(lines)


def band_text():
    t = G.text(f"{NAME} \u00b7 {LINE2}", FONT, CAP, 0.0, 0.0, "center", 0.2)
    return t


def base_parts(anchors):
    parts = []
    pole_slot = anchors["pole_tab"]
    x0, x1, y0, y1 = PL
    plinth = rr(box(x0, y0, x1, y1), PL_R)
    lane, lines = court_geom(anchors["hoop_xy"])
    num = G.text(NUMBER, FONT, NUM_CAP, lane.centroid.x, lane.centroid.y + 4.0, "center", 1.0)
    yr = G.text(YEAR, FONT, CAP, lane.centroid.x, lane.centroid.y - 4.0 - CAP - 6.0, "center", 0.8)
    lane_txt = unary_union([num, yr])
    parts.append(Part("plinth_lower", W6, plinth, poses=[Pose((0, 0, 0))],
                      note="Walnut plinth, lower layer (the pole tab stands on it)."))
    parts.append(Part("plinth_upper", W6, plinth.difference(pole_slot), engrave=lane_txt, poses=[Pose((0, 0, tW6))],
                      note=f"Walnut plinth, upper layer: shows through the maple court as the lane (the painted key), "
                           f"with the jersey number '{NUMBER}' ({NUM_CAP:.0f} mm) and the year '{YEAR}' engraved in it."))
    deck = rr(box(*[DECK[0], DECK[2], DECK[1], DECK[3]]), 6.0)
    court = deck.difference(lane).difference(pole_slot)
    parts.append(Part("court", M3, court, engrave=lines.intersection(court.buffer(-0.6)),
                      poses=[Pose((0, 0, 2 * tW6))],
                      note="Maple court: the lane is cut out (the walnut plinth shows), the other lines (baseline, "
                           "free-throw arc, restricted arc, three-point line) are engraved 1.2 mm."))
    # ---- nameplate: a satin brass band (laser-marked dark) across the plinth's front edge
    bw = (x1 - x0) - 2 * PL_R - 4.0
    band = rr(box(-bw / 2, 0.2, bw / 2, 2 * tW6 - 0.2), 0.8)
    txt = band_text()
    tb = txt.bounds
    txt = affinity.translate(txt, 0, (0.2 + 2 * tW6 - 0.2) / 2 - (tb[1] + tb[3]) / 2)
    parts.append(Part("nameplate", BAND, band, engrave=txt, poses=[xz_pose(y0 - 0.5, 0.5)],
                      note=f"Satin brass-look nameplate band (laser-markable anodized aluminium, brushed gold; marks "
                           f"black), across the plinth's front edge: '{NAME} \u00b7 {LINE2}' ({CAP} mm caps)."))
    return parts, dict(text=unary_union([txt, lane_txt]))


# ================================================================== assembly
BALL_TURN = -16.0       # round-3 polish: the slice stack's edge-on (sawtooth) side turned away from the camera
# ball frame -> world: spin 30 deg about the seam-crossing axis (-Y), then tip the crossing up 25 deg and turn it to
# the camera (az -22): the crossing and one side seam face the viewer above the rim
BALL_ROT = m_euler(mm3(euler_m((-25.0, 0.0, -22.0 + BALL_TURN)), _ry(30.0)))


def build():
    gparts, gcomps, anc = goal_hoop()
    bparts, bcomps = ball_basketball()
    ball_place(bparts, bcomps, anc["ball_centre"], BALL_ROT)
    base, info = base_parts(anc)
    return base + gparts + bparts, gcomps + bcomps, info


# ------------------------------------------------------------------ costing
EXTRAS_COST = 7.5
EXTRAS = (EXTRAS_COST, "2 brass rods 1/8 in x 74 mm (ball pins), wood glue + acrylic-safe CA, 4 felt pads, "
                       "240 x 200 x 200 box + foam, card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


@product
def game_ball_trophy():
    parts, comps, info = build()
    n_pieces = sum(p.qty for p in parts)
    summary = ("Game Ball Trophy, basketball: about 224 x 179 mm base and 181 mm tall. A 90 mm sliced-acrylic "
               "basketball with true recessed seams sits mid-swish on a gold-mirror rim above a swept white "
               "diamond-mesh net, in front of a clear backboard on a walnut post; two-layer walnut plinth with a maple "
               "court, the walnut lane showing the jersey number and year, and a satin brass name band.")
    return Product(
        SLUG, "Game Ball Trophy (Basketball)", PRICE, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["2 x brass rod 1/8 in x 74 mm (ball alignment pins)",
                  "Wood glue 10 ml + acrylic-safe CA glue 3 g; 4 felt pads"],
        assembly=["Base: glue the two walnut plinth layers (pole slots lined up), then the maple court on top "
                  "(the lane opening over the engraved number). Glue the brass band on the plinth's "
                  "front edge (thin CA).",
                  "Ball: thread the slices on the two brass pins in order (black at the centre and at the 9th slice "
                  "each side), then slide the two black equator C-halves into the notches from the front and back.",
                  "Net: push the six panels' tabs up into the hook plate; glue the gold rim on top.",
                  "Goal: glue the black pads, white border and square on the board; laminate the two pole layers, "
                  "tab them through the court into the plinth, slide on the black collar; push the rim tongue through "
                  "the pads and board and glue the pole's arm shoe to the back pad. Set the ball on the rim and glue."],
        sample_text=f"{NAME} \u00b7 {LINE2} (band); lane {NUMBER} / {YEAR}",
        personalization="Brass band: player name + feat line (1,000 POINTS / MVP), about 25 characters at 9.5 mm. "
                        "Lane: jersey number (2 digits) and year. See personalization.json (hook personalize()).",
        process_notes=f"{len(parts)} distinct parts, {n_pieces} pieces.")


# ------------------------------------------------------------------ per-order personalisation (personalize.py hook)
DENY = ("UNIVERSITY", "COLLEGE", "STATE", "INSTITUTE", "ACADEMY", "U OF", "HIGH SCHOOL", " HS", "NBA", "WNBA",
        "NCAA", "AAU", "LAKERS", "CELTICS", "BULLS", "WARRIORS", "KNICKS", "HEAT", "SPURS", "JORDAN", "NIKE",
        "ADIDAS", "SPALDING", "WILSON")


def personalize(fields, outdir=None):
    """Rebuilds the brass band (name + feat line) and the upper plinth (jersey number + year in the lane) for one
    order. Text stays at 9.5 mm caps (never shrunk): a line that doesn't fit the band fails 'layout' and goes to
    NEEDS_REVIEW. Writes no files."""
    global NAME, LINE2, NUMBER, YEAR
    keep = (NAME, LINE2, NUMBER, YEAR)
    NAME = (fields.get("name") or "").strip().upper()
    LINE2 = (fields.get("feat") or "").strip().upper()
    NUMBER = (fields.get("number") or "").strip()
    YEAR = (fields.get("year") or "").strip()
    try:
        _, _, anc = goal_hoop()
        parts, info = base_parts(anc)
    finally:
        NAME, LINE2, NUMBER, YEAR = keep
    out = [p for p in parts if p.name in ("nameplate", "plinth_upper")]
    band = [p for p in out if p.name == "nameplate"][0]
    plin = [p for p in out if p.name == "plinth_upper"][0]
    lane, _ = court_geom(anc["hoop_xy"])
    words = " ".join([fields.get("name") or "", fields.get("feat") or ""]).upper()
    checks = {"layout": bool(band.engrave.within(band.shape.buffer(-0.1))),
              "lane_text": bool(plin.engrave.within(lane.buffer(-3.0))),
              "no_institution": not any(d in " " + words for d in DENY)}
    return dict(parts=out, caps={"name": CAP, "feat": CAP, "number": NUM_CAP, "year": CAP}, checks=checks,
                info=dict(band_text_mm=round(band.engrave.bounds[2] - band.engrave.bounds[0], 1)))


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(p.qty for p in parts), "pieces")
