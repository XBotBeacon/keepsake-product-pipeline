"""chess-victory (REBUILD_PLAN.md family 3 "Games and tabletop"; merges chess-king + chess-rating-ladder, neither of
which is touched): CHECKMATE. A tall sliced maple king stands on the top step of a three-step inlaid walnut/maple
chessboard that climbs like a staircase (the rating ladder: the three milestones run along a maple strip on the
lowest step, echoed by three milestone rings on the chart). The rival's walnut king lies toppled on the middle step
at his feet; three captured walnut pieces (pawn, rook, knight) stand along the lowest step. Behind, a smoked-acrylic
area-chart panel rises left to right (glass-like). Stepped walnut / maple base,
event line engraved in the maple keyline, brushed-gold anodised name band on the plinth's front edge.

WORLD: X right, Y back (viewer at -Y), Z up, mm. Desk at z = 0.

Real volume (lesson from the swimmer / chess-king): every chess piece is a SLICE STACK, 3.2 mm solid-hardwood discs on
a hidden 1/8 in brass rod, so it is a true turned volume from every side (as the snowman / game ball). The knight is
a 3-layer laminated head (mane ridge on the centre layer) on a sliced foot. The rook's crenellated crown is two
notched ring slices. Two-tone accent rings are slices of the other species (through-coloured, like the bass inlay).

Buildability:
  * every colour is through-coloured stock (solid walnut, solid maple, smoke-tinted cast acrylic, anodised gold
    aluminium) or engraving; no paint, stain or print;
  * walnut and maple are SOLID hardwood (no ply core on any edge). Every slice-stack piece is hand-sanded after
    glue-up (removes the laser char and softens the 3.2 mm steps): a costed labour step (see BUILD_NOTES);
  * the checkerboard is a walnut 3.2 layer with chamfered-corner maple windows (3.1 mm diagonal bridges, no zero-width
    corners) and identical maple tiles pressed in flush; every part >= 2 mm.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402  (READ ONLY: runtime rates below live in this process only)
import geom as G  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "chess-victory"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
for key, src, t, label, render in [
        ("walnut_solid_3", "walnut_3", 3.2, 'Solid black walnut 1/8" (3.2 mm), planed hardwood', "walnut"),
        ("walnut_solid_6", "walnut_6", 6.4, 'Solid black walnut 1/4" (6.4 mm), planed hardwood', "walnut"),
        ("maple_solid_3", "maple_3", 3.2, 'Solid hard maple 1/8" (3.2 mm), planed hardwood', "maple"),
        ("maple_solid_6", "maple_6", 6.4, 'Solid hard maple 1/4" (6.4 mm), planed hardwood', "maple")]:
    MATERIALS.setdefault(key, dict(t=t, label=label, render=render, laser=True))
    _r = costing.RATES[src]
    costing.RATES.setdefault(key, (_r[0], _r[1], _r[2], f"ESTIMATE (costing.py {src} hardwood rate, solid stock; "
                                   "set at runtime)", _r[4]))
MATERIALS.setdefault("acrylic_smoke_3", dict(
    t=3.0, label="Cast acrylic, grey/smoke tinted transparent 3 mm (Ponoko stock colour, tinted right through)",
    render="acrylic_clear", laser=True))
costing.RATES.setdefault("acrylic_smoke_3", ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm; "
                                             "set at runtime)", "ponoko"))

W3, W6, M3, M6 = "walnut_solid_3", "walnut_solid_6", "maple_solid_3", "maple_solid_6"
SM = "acrylic_smoke_3"
BAND = "anod_gold_0_5"
tW3, tW6, tA = 3.2, 6.4, 3.0
P = 3.2                              # slice pitch (solid 1/8 in stock)

# ------------------------------------------------------------------ personalisation (defaults = sample order)
NAME = "MAYA OKAFOR"
EVENT = "CITY OPEN"
YEAR = "2026"
RATINGS = ("1200", "1650", "2105")   # low step -> top step (the ladder)
FONT = "fraunces_medium"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
FONT_NUM = "engrave_sans"
CAP = 9.5                            # house minimum for engraved serif caps (never shrunk)
BAND_FMT = "{N}"
EVENT_FMT = "{E} {Y}"
PRICE = 393                          # from chess_victory_cost.py (lowest whole $ with >= 52 % at batch 10)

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


def cols(a, b, c):
    return [[a[i], b[i], c[i]] for i in range(3)]


def vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def frame_pose(F_loc, F_M, pose):
    """Pose given in a piece's local frame -> world pose (frame origin F_loc, rotation matrix F_M)."""
    loc = tuple(F_loc[i] + mv(F_M, pose.loc)[i] for i in range(3))
    return Pose(loc, m_euler(mm3(F_M, euler_m(pose.rot))))


XZ = (90.0, 0.0, 0.0)


def xz(y_front, t):
    """XZ-plane part drawn in world (x, z); occupies y in [y_front, y_front + t]."""
    return Pose((0.0, y_front + t, 0.0), XZ)


def flat(z0, x=0.0, y=0.0):
    return Pose((x, y, z0))


def rr(g, r):
    return g.buffer(-r, join_style="round").buffer(r, join_style="round")


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def disc(r, res=64):
    return Point(0, 0).buffer(r, res)


# ================================================================== LAYOUT (base + three board steps)
SQ = 22.0                            # board square
NCOL = 6
BX = NCOL * SQ / 2 + 7.0             # 79: tier half-width (7 mm side border)
BF = (14.0, 7.0, 7.0)                # front border per step (A carries the rating-ladder line)
BORDER_S, BORDER_B = 7.0, 7.0
Y_A = -108.5                         # tier A front edge
TIER_ROWS = ((0, 2), (2, 4), (4, 7))  # rows [r0, r1) shown on tiers A, B, C
TIER_COLS = ((0, 6), (0, 6), (2, 5))  # columns [c0, c1) per tier: the stair also steps in from the left


def tier_front(i):
    y = Y_A
    for j in range(i):
        r0, r1 = TIER_ROWS[j]
        y += BF[j] + (r1 - r0) * SQ
    return y


Y_BACK = tier_front(2) + BF[2] + 3 * SQ + BORDER_B
KL = (-BX - 7.0, BX + 7.0, Y_A - 17.0, Y_BACK + 13.0)       # maple keyline (17 mm front margin: event line)
PL = (KL[0] - 4.0, KL[1] + 4.0, KL[2] - 4.0, KL[3] + 4.0)     # walnut plinth
PL_R, KL_R = 10.0, 6.0
Z_P2, Z_KL = tW6, 2 * tW6
Z_TA = Z_KL + tW3                                             # 16.0 tier A tile layer (sits on the keyline)
Z_TOP = [Z_TA + tW3, Z_TA + tW3 + tW6 + tW3, Z_TA + 2 * (tW3 + tW6) + tW3]   # 19.2 / 28.8 / 38.4
ROD_D, ROD_HOLE = 3.175, 3.35        # 1/8 in brass rod
Y_DROP = Y_BACK + 4.0                # rating-chart panel front face


def row_y(r):
    """front edge of board row r (rows 0..6 run front to back across the three tiers)."""
    for i, (r0, r1) in enumerate(TIER_ROWS):
        if r0 <= r < r1:
            return tier_front(i) + BF[i] + (r - r0) * SQ
    raise ValueError(r)


def col_x(c):
    return -NCOL * SQ / 2 + c * SQ


CH = 2.2                              # corner chamfer on each maple window: diagonal bridge = 2*CH*0.707 = 3.1 mm


def square(c, r, shrink=0.0):
    x0, y0 = col_x(c), row_y(r)
    s = shrink
    c_ = CH + s * 0.414
    return Polygon([(x0 + s + c_, y0 + s), (x0 + SQ - s - c_, y0 + s), (x0 + SQ - s, y0 + s + c_),
                    (x0 + SQ - s, y0 + SQ - s - c_), (x0 + SQ - s - c_, y0 + SQ - s), (x0 + s + c_, y0 + SQ - s),
                    (x0 + s, y0 + SQ - s - c_), (x0 + s, y0 + s + c_)])


def is_light(c, r):
    return (c + r) % 2 == 1


# ================================================================== PIECES (slice stacks)
# Profiles at scale 1: list of bands (n_slices, radius, accent). Accent = the other species (two-tone ring).
KING = ([(1, 28.0, 0), (1, 27.2, 0), (1, 25.8, 0), (1, 23.0, 0), (1, 21.6, 0), (1, 23.4, 1), (1, 20.4, 0),
         (1, 19.0, 0)]
        + [(1, round(11.2 + 6.6 * (1 - i / 21) ** 1.7 + (1.5 if i == 10 else 0.0), 2), int(i == 10))
           for i in range(22)]                                           # mid-shaft walnut ring (round 2)
        + [(1, 12.6, 0), (1, 18.6, 1), (1, 16.2, 0), (1, 13.0, 0), (1, 11.6, 0), (1, 12.0, 0),
           (1, 13.2, 0), (1, 14.6, 0), (1, 16.0, 0), (1, 17.4, 0), (1, 18.6, 0), (1, 19.4, 0), (1, 20.4, 1),
           (1, 17.6, 0), (1, 14.6, 0), (1, 10.8, 0)])
ROOK = [(1, 15.5, 0), (1, 14.6, 0), (1, 12.8, 1), (1, 11.2, 0), (1, 11.0, 0), (1, 12.4, 0), (1, 13.4, 1),
        (1, 13.8, 0), (1, 13.8, 0)]          # squat captured rook (9 slices): stays below the rival's body
ROOK_CRENEL = 2                      # top two slices are notched rings (battlements)
PAWN = [(1, 14.0, 0), (1, 13.2, 0), (1, 11.6, 0), (1, 11.8, 1), (1, 8.8, 0), (1, 7.4, 0), (1, 6.4, 0),
        (1, 5.8, 0), (1, 8.8, 1), (1, 6.2, 0), (1, 8.0, 0), (1, 8.5, 0), (1, 7.6, 0), (1, 4.8, 0)]
KNIGHT_FOOT = [(1, 15.0, 0), (1, 14.4, 0), (1, 12.8, 0), (1, 13.4, 1)]


def resample(bands, s):
    """Slices (r, accent) for a profile scaled by s (slices stay 3.2 mm)."""
    flat_ = []
    for n, r, a in bands:
        flat_ += [(r, a)] * n
    H = len(flat_) * P
    n = max(1, round(H * s / P))
    out = []
    for k in range(n):
        z = (k + 0.5) * P / s
        i = min(len(flat_) - 1, int(z / P))
        out.append([flat_[i][0] * s, 0])
    for i, (r, a) in enumerate(flat_):            # accents: nearest slice to each accent band, keeps its bulge
        if a:
            k = min(n - 1, int(((i + 0.5) * P * s) / P))
            out[k] = [r * s, 1]
    return [tuple(o) for o in out]


def cross_shape(s):
    """Cross pattee (one flat piece, as on a real king) in local (u, z); z = 0 at the dome top; stem tab below."""
    bar, arm_t, span, h, flare = 9.0, 9.0, 26.0, 30.0, 13.5
    zc = h * 0.58
    v = Polygon([(-bar / 2, 0), (bar / 2, 0), (bar * 0.42, zc - arm_t / 2), (bar * 0.42, zc + arm_t / 2),
                 (flare / 2, h), (-flare / 2, h), (-bar * 0.42, zc + arm_t / 2), (-bar * 0.42, zc - arm_t / 2)])
    a = Polygon([(-span / 2, zc - flare / 2), (-bar * 0.42, zc - arm_t * 0.42), (bar * 0.42, zc - arm_t * 0.42),
                 (span / 2, zc - flare / 2), (span / 2, zc + flare / 2), (bar * 0.42, zc + arm_t * 0.42),
                 (-bar * 0.42, zc + arm_t * 0.42), (-span / 2, zc + flare / 2)])
    g = rr(unary_union([v, a]), 0.9)
    tab = box(-5.0, -3 * P + 0.3, 5.0, 0.5)
    g = unary_union([g, tab])
    return affinity.scale(g, s, s, origin=(0, 0))


def slice_label(text, r, below_r, above_r):
    """Order marks dropped at Step 0 (cost): we assemble in-house and bag each piece's slices in order straight off
    the cut sheet (the sheet lays them out in order). Kept as a hook; returns no mark."""
    return None, None
    lab = G.text(text, FONT_NUM, 2.6, 0, 0, "center", 0.2)
    b = lab.bounds
    lab = affinity.translate(lab, -(b[0] + b[2]) / 2, ROD_HOLE / 2 + 1.2 - b[1])
    ext = math.hypot(max(abs(lab.bounds[0]), abs(lab.bounds[2])), lab.bounds[3]) + 0.8
    if below_r is not None and below_r >= ext and r >= ext:
        return lab, "bottom"
    if above_r is not None and above_r >= ext and r >= ext:
        return lab, "top"
    return None, None


def slice_stack(tag, slices, mat, acc_mat, F_loc, F_M, rod=True, blind_ends=(False, False), notches=None,
                flat_cut=None, label_prefix="", note=""):
    """Parts for a slice-stack piece in its local frame (axis +z from z = 0), placed by frame (F_loc, F_M).
    notches: {k: shapely region to subtract}; flat_cut: fn(k) -> half-plane polygon to keep (toppled glue flats)."""
    parts = []
    n = len(slices)
    for k, (r, a) in enumerate(slices):
        g = disc(r, 72)
        hole = rod and not ((k == 0 and blind_ends[0]) or (k == n - 1 and blind_ends[1]))
        if notches and k in notches:
            g = g.difference(notches[k])
            hole = hole and notches[k].is_empty
        if hole:
            g = g.difference(Point(0, 0).buffer(ROD_HOLE / 2, 24))
        if flat_cut is not None:
            keep = flat_cut(k)
            if keep is not None:
                g = g.intersection(keep)
        g = largest(g) if len(G.polys(g)) > 1 and not (notches and k in notches) else g
        below = slices[k - 1][0] if k > 0 else None
        above = slices[k + 1][0] if k < n - 1 else None
        lab, face = slice_label(f"{label_prefix}{k + 1}", r, below, above)
        if lab is not None and not lab.within(g.buffer(-0.5)):
            lab, face = None, None
        m = acc_mat if a else mat
        parts.append(Part(f"{tag}_{k + 1:02d}", m, g, engrave=lab, engrave_face=face or "top",
                          poses=[frame_pose(F_loc, F_M, flat(k * P))],
                          note=f"{note} slice {k + 1} of {n} (r {r:.1f} mm"
                               + (", accent ring" if a else "") + ")" + ("; order mark on the hidden face" if lab
                                                                          else "") + "."))
    return parts


def cross_part(tag, s, mat, F_loc, F_M, z_top, psi=0.0, note="", t=None):
    """Cross in the local plane at angle psi about the axis; its stem tab drops into the slotted top slices."""
    g = cross_shape(s)
    c, s_ = math.cos(math.radians(psi)), math.sin(math.radians(psi))
    u = (c, s_, 0.0)
    nrm = (-s_, c, 0.0)
    tm = MATERIALS[mat]["t"]
    t = t or tm
    M = cols(u, (0.0, 0.0, 1.0), nrm)                       # local x = u, local y = axis, thickness along nrm
    poses = []
    for j in range(int(round(t / tm))):                     # laminations stacked along nrm, centred on the axis
        o = -t / 2 + j * tm
        poses.append(frame_pose(F_loc, F_M, Pose((nrm[0] * o, nrm[1] * o, z_top), m_euler(M))))
    return Part(tag, mat, g, poses=poses, note=note)


def stem_slot(s, psi, t):
    """Slot in the top slices for the cross stem (10 x t, scaled width)."""
    w = 10.0 * s + SC
    sl = box(-w / 2, -t / 2 - SC / 2, w / 2, t / 2 + SC / 2)
    return affinity.rotate(sl, psi, origin=(0, 0))


IDENT = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]

# ---- winner king (maple, walnut accents), upright on tier C
KING_S = 0.90
KING_XY = (11.0, row_y(5) + SQ / 2)
K_SL = resample(KING, KING_S)


def king_parts():
    F = (KING_XY[0], KING_XY[1], Z_TOP[2])
    n = len(K_SL)
    slot = stem_slot(KING_S, 0.0, tW6)
    notches = {k: slot for k in range(n - 3, n)}
    parts = slice_stack("king", K_SL, M3, W3, F, IDENT, notches=notches, label_prefix="K",
                        note="Winner's king, solid maple (walnut accent rings at the foot bead, collar and crown rim);"
                             " threaded on the brass rod, sanded after glue-up;")
    cp = cross_part("king_cross", KING_S, M3, F, IDENT, n * P, 0.0, t=tW6,
                    note="King's cross pattee, two solid maple 3.2 layers glued face to face (6.4 thick, one flat "
                         "piece as on a real king); stem tab glued into the slotted top three slices; sanded.")
    parts.append(cp)
    rod_len = (n - 3) * P + tW6 + tW3 - 1.0
    comps = [Component("king_rod", "cyl", (ROD_D / 2, rod_len), "brass", [Pose((F[0], F[1], Z_TOP[2] - tW3 - tW6 + 0.5))],
                       note="1/8 in brass rod: spine of the king's slices, 9 mm into tier C (hidden).")]
    return parts, comps


# ---- toppled rival king (walnut, maple accents), lying on tier B
RIVAL_S = 0.54
R_SL = resample(KING, RIVAL_S)
RIVAL_PHI = 196.0                    # plan direction foot -> crown (pointing left, toward the viewer)
RIVAL_FOOT = (55.0, -15.5)            # plan position of the foot's centre
RIVAL_PSI = 45.0                     # cross plane rolled 45 deg about the axis (arms clear the board)
FLAT = 1.0                           # glue flats: the piece sits 1 mm "into" its contact slices


def rival_hull():
    """Upper hull of the profile (z, r) points: the line the toppled king rests on (foot rim + crown rim)."""
    pts = []
    for k, (r, a) in enumerate(R_SL):
        pts += [(k * P, r), ((k + 1) * P, r)]
    # centre of mass along the axis
    vol = [(math.pi * r * r * P, (k + 0.5) * P) for k, (r, _) in enumerate(R_SL)]
    zc = sum(v * z for v, z in vol) / sum(v for v, _ in vol)
    best = None
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            (z1, r1), (z2, r2) = pts[i], pts[j]
            if z2 - z1 < 20.0 or not (z1 <= zc <= z2):
                continue
            b = (r2 - r1) / (z2 - z1)
            a = r1 - b * z1
            if all(r <= a + b * z + 1e-6 for z, r in pts):
                if best is None or (z2 - z1) > best[3]:
                    best = (a, b, (z1, z2), z2 - z1)
    return best[0], best[1], zc, best[2]


def rival_frame():
    a, b, zc, span = rival_hull()
    al = math.atan(b)                                 # axis tilt (negative: dips toward the crown)
    d = (math.cos(math.radians(RIVAL_PHI)), math.sin(math.radians(RIVAL_PHI)))
    A = (math.cos(al) * d[0], math.cos(al) * d[1], math.sin(al))
    D = (math.sin(al) * d[0], math.sin(al) * d[1], -math.cos(al))
    X = (-D[0], -D[1], -D[2])
    Y = vcross(A, X)
    M = cols(X, Y, A)
    z0 = Z_TOP[1] + (a - FLAT) * math.cos(al)
    F = (RIVAL_FOOT[0], RIVAL_FOOT[1], z0)
    return F, M, (a, b, zc, span, math.degrees(al))


def rival_parts():
    F, M, (a, b, zc, span, al) = rival_frame()
    n = len(R_SL)

    def keep(k):                                       # half-plane x >= -(line(z) - FLAT): 1 mm glue flats
        zz = [k * P, (k + 1) * P]
        x0 = -(min(a + b * z for z in zz) - FLAT)
        if R_SL[k][0] <= -x0 + 0.05:
            return None
        return box(x0, -99, 99, 99)
    slot = stem_slot(RIVAL_S, RIVAL_PSI, tW3)
    notches = {k: slot for k in range(n - 3, n)}
    parts = slice_stack("rival", R_SL, W3, M3, F, M, blind_ends=(True, False), notches=notches, flat_cut=keep,
                        label_prefix="R",
                        note="Rival's king, toppled: solid walnut (maple accent rings), on a hidden brass rod; the "
                             "contact slices carry 1 mm glue flats;")
    parts.append(cross_part("rival_cross", RIVAL_S, W3, F, M, n * P, RIVAL_PSI,
                            note="Rival king's cross pattee, solid walnut 3.2 (in scale with the smaller king), rolled 45 deg so its arms clear the "
                                 "board; stem tab glued into the slotted top slices."))
    rod_len = (n - 4) * P - 1.0
    comps = [Component("rival_rod", "cyl", (ROD_D / 2, rod_len), "brass", [frame_pose(F, M, Pose((0, 0, P + 0.5)))],
                       note="1/8 in brass rod inside the toppled king (blind: the foot slice is solid).")]
    return parts, comps, dict(hull=(a, b, zc, span), tilt_deg=al, frame=(F, M))


# ---- captured pieces (walnut, maple accents) on tier A
CAPTURED = [("pawn", (-57.0, -80.0)), ("rook", (22.0, -78.0)), ("knight", (54.0, -74.0))]


def rook_parts(xy):
    F = (xy[0], xy[1], Z_TOP[0])
    sl = ROOK
    sl = [(r, a) for n_, r, a in sl for _ in range(n_)]
    n = len(sl)
    ring = disc(9.4, 48)
    gaps = unary_union([affinity.rotate(box(-2.6, 0, 2.6, 20), 45 + 90 * i, origin=(0, 0)) for i in range(4)])
    notches = {n - 2: ring, n - 1: unary_union([ring, gaps])}
    parts = slice_stack("rook", sl, W3, M3, F, IDENT, notches=notches, label_prefix="T",
                        note="Captured rook, solid walnut (maple accent rings); top two slices are rings, the top one "
                             "notched into four battlements;")
    comps = [Component("rook_rod", "cyl", (ROD_D / 2, (n - 2) * P + tW3 + tW3 - 1.0), "brass",
                       [Pose((F[0], F[1], Z_TA - tW3 + 0.5))], note="1/8 in brass rod (hidden), pins into tier A.")]
    return parts, comps


def pawn_parts(xy):
    F = (xy[0], xy[1], Z_TOP[0])
    sl = [(r, a) for n_, r, a in PAWN for _ in range(n_)]
    n = len(sl)
    parts = slice_stack("pawn", sl, W3, M3, F, IDENT, blind_ends=(False, True), label_prefix="P",
                        note="Captured pawn, solid walnut (maple accent rings);")
    comps = [Component("pawn_rod", "cyl", (ROD_D / 2, (n - 1) * P + 2 * tW3 - 1.0), "brass",
                       [Pose((F[0], F[1], Z_TA - tW3 + 0.5))], note="1/8 in brass rod (hidden), pins into tier A.")]
    return parts, comps


KNIGHT_PTS = [(-11.0, 0.0), (-12.2, 8.0), (-12.6, 16.0), (-11.4, 23.5), (-8.8, 30.0), (-5.2, 35.2), (-2.0, 39.0),
              (-0.6, 42.6), (1.4, 46.8), (3.0, 44.0), (4.6, 41.4), (8.0, 39.2), (12.0, 35.6), (15.4, 30.6),
              (17.6, 26.0), (18.0, 23.6), (16.6, 21.6), (13.6, 21.0), (10.6, 20.6), (7.8, 18.4), (6.0, 15.6),
              (6.6, 11.6), (8.2, 6.4), (9.6, 0.0)]


def knight_profile():
    g = Polygon(KNIGHT_PTS)
    g = rr(g.buffer(0.8, join_style="round").buffer(-0.8, join_style="round"), 0.9)
    return g


def knight_parts(xy):
    F = (xy[0], xy[1], Z_TOP[0])
    foot = [(r, a) for n_, r, a in KNIGHT_FOOT for _ in range(n_)]
    n = len(foot)
    t = tW6
    tab_w = 12.0
    slot = box(-tab_w / 2 - SC / 2, -t / 2 - SC / 2, tab_w / 2 + SC / 2, t / 2 + SC / 2)
    parts = slice_stack("knight_foot", foot, W3, M3, F, IDENT, notches={n - 1: slot}, label_prefix="N",
                        note="Captured knight's foot, solid walnut (maple accent ring); top slice slotted for the "
                             "head tab;")
    head = knight_profile()
    z0 = n * P
    tab = box(-tab_w / 2, -P, tab_w / 2, 0.5)
    centre = unary_union([head, tab])
    mane = Polygon([(-13.0, 4.0), (-13.4, 16.0), (-12.2, 24.0), (-9.4, 31.0), (-5.6, 36.4), (-2.2, 40.4),
                    (-0.4, 44.0), (3.0, 48.0), (3.0, 41.0), (-1.0, 36.0), (-4.6, 31.6), (-7.0, 25.0),
                    (-8.4, 16.0), (-8.2, 4.0)])
    side = rr(head.buffer(-1.3).difference(mane), 0.8)
    side = largest(side.intersection(box(-50, 0.0, 50, 80)))
    eye = affinity.rotate(Point(0, 0).buffer(1.0, 24), 0).union(
        affinity.scale(Point(0, 0).buffer(1.0, 24), 2.1, 1.25)).buffer(0)
    eye = affinity.translate(affinity.scale(Point(0, 0).buffer(1.0, 24), 2.0, 1.2), 7.6, 31.0)
    nostril = affinity.translate(affinity.scale(Point(0, 0).buffer(1.0, 24), 1.1, 1.1), 15.0, 25.6)
    mouth = Polygon([(17.4, 23.0), (13.0, 23.6), (12.6, 22.6), (17.0, 22.2)])
    jaw = affinity.translate(affinity.scale(Point(0, 0).buffer(1.0, 32), 3.2, 3.0), 8.6, 22.6).difference(
        affinity.translate(affinity.scale(Point(0, 0).buffer(1.0, 32), 2.2, 2.0), 8.6, 22.6))
    eng = unary_union([eye, nostril]).intersection(side.buffer(-0.6))
    proud = centre.difference(side.buffer(0.4)).buffer(-0.5)
    mane_ln = unary_union([LineString([(x0, y0), (x0 + 6.0, y0 - 3.4)]).buffer(1.0, cap_style='round')
                           for x0, y0 in [(-13.6, 12.0), (-13.2, 20.0), (-11.0, 27.6), (-7.0, 34.2)]])
    mane_eng = mane_ln.intersection(proud)
    # head layers stand in the local x-z plane (facing +x), stacked along local y
    parts.append(Part("knight_head_mid", W6, centre, engrave=mane_eng, poses=[frame_pose(F, IDENT, Pose((0.0, t / 2, z0), XZ))],
                      note="Knight head, centre layer: solid walnut 6.4 with the mane ridge (four Staunton mane lines engraved on the proud "
                           "ridge, front face); tab into the foot slot."))
    side_note = ("Knight head, side layer: solid walnut 6.4, inset 1.3 mm and cut back behind the mane so the centre "
                 "layer's mane stands proud; eye and nostril engraved on the OUTER face")
    parts.append(Part("knight_head_side_f", W6, side, engrave=eng, engrave_face="top",
                      poses=[frame_pose(F, IDENT, Pose((0.0, -t / 2, z0), XZ))], note=side_note + " (front)."))
    parts.append(Part("knight_head_side_b", W6, side, engrave=eng, engrave_face="bottom",
                      poses=[frame_pose(F, IDENT, Pose((0.0, 3 * t / 2, z0), XZ))],
                      note=side_note + " (back; same outline, engraving on the other face)."))
    comps = [Component("knight_rod", "cyl", (ROD_D / 2, (n - 1) * P + 2 * tW3 - 1.0), "brass",
                       [Pose((F[0], F[1], Z_TA - tW3 + 0.5))], note="1/8 in brass rod (hidden), pins into tier A.")]
    return parts, comps


# ================================================================== BOARD STEPS + BASE
def chevron(x, y, h=8.0, w=4.6, st=2.2):
    """Rising chevron (a right-pointing arrow head) drawn as geometry, never a glyph; stroke >= 2 mm."""
    return Polygon([(x, y - h / 2), (x + st, y - h / 2), (x + st + w, y), (x + st, y + h / 2), (x, y + h / 2),
                    (x + w, y)])


def rating_text(i):
    """The rating ladder: all three milestones in one line on the lowest step's front border (always in view),
    '1200 > 1650 > 2105', the arrows drawn as chevrons. Steps B and C carry no text."""
    if i:
        return Polygon()
    gap = 5.0
    gs = [G.text(s, FONT, CAP, 0.0, 0.0, "left", 0.3) for s in RATINGS]
    ws = [g.bounds[2] - g.bounds[0] for g in gs]
    cw = 4.6 + 2.2
    total = sum(ws) + 2 * (2 * gap + cw)
    x = -total / 2
    yc = tier_front(0) + BF[0] / 2
    out = []
    for j, g in enumerate(gs):
        b = g.bounds
        out.append(affinity.translate(g, x - b[0], yc - (b[1] + b[3]) / 2))
        x += ws[j]
        if j < 2:
            out.append(chevron(x + gap, yc))
            x += 2 * gap + cw
    return unary_union(out)


def board_parts(king_cover, piece_holes):
    parts = []
    tiles = []
    for i, (r0, r1) in enumerate(TIER_ROWS):
        y0 = tier_front(i)
        c0, c1 = TIER_COLS[i]
        outline = rr(box(col_x(c0) - BORDER_S, y0, col_x(c1) + BORDER_S, Y_BACK), 2.0)
        z_tile = Z_TA if i == 0 else Z_TOP[i] - tW3
        hidden_from = TIER_ROWS[i + 1][0] if i < 2 else None
        wins = []
        for r in range(r0, r1):
            for c in range(c0, c1):
                if not is_light(c, r):
                    continue
                sq = square(c, r)
                if king_cover is not None and i == 2 and sq.within(king_cover):
                    continue                                # fully under the king's foot: no window, no tile
                wins.append(sq)
                tiles.append((c, r, i))
        layer = outline.difference(unary_union(wins)) if wins else outline
        txt = None
        if i == 0:                                          # front border = a separate maple rating strip
            strip_box = box(-999, y0 - 1, 999, y0 + BF[0])
            strip = outline.intersection(strip_box)
            layer = layer.difference(strip_box)
            parts.append(Part("rating_strip", M3, strip, engrave=rating_text(0), poses=[flat(z_tile)],
                              note=f"Rating-ladder strip, solid maple 3.2, butted to the front of step A's board "
                                   f"(its front border): '{' > '.join(RATINGS)}' engraved dark on maple, the arrows "
                                   f"drawn as chevrons."))
        holes = piece_holes.get(i, Polygon())
        layer = layer.difference(holes)
        parts.append(Part(f"tier_{'ABC'[i]}_board", W3, layer, engrave=txt, poses=[flat(z_tile)],
                          note=f"Step {'ABC'[i]} board layer, solid walnut 3.2: the dark squares and the border; "
                               f"{len(wins)} chamfered windows take the maple tiles"
                               + ("; its front border is the maple rating strip" if i == 0 else "")
                               + ("" if hidden_from is None else "; plain where the next step covers it") + "."))
        if i > 0:
            parts.append(Part(f"tier_{'ABC'[i]}_riser", W6, outline.difference(holes), poses=[flat(z_tile - tW6)],
                              note=f"Step {'ABC'[i]} riser, solid walnut 6.4: lifts the step one 9.6 mm stair."))
    tile = affinity.translate(square(0, 0, SC / 2), -col_x(0), -row_y(0))
    poses = [flat((Z_TA if i == 0 else Z_TOP[i] - tW3), col_x(c), row_y(r)) for c, r, i in tiles]
    parts.append(Part("tile_maple", M3, tile, poses=poses,
                      note=f"Light square, solid maple 3.2 with chamfered corners ({len(poses)} identical tiles): "
                           "pressed flush into the walnut windows and glued."))
    return parts


def event_text():
    g = G.text(EVENT_FMT.format(E=EVENT.upper(), Y=YEAR), FONT, CAP, 0.0, 0.0, "center", 0.2)
    b = g.bounds
    yc = (KL[2] + Y_A) / 2
    return affinity.translate(g, -(b[0] + b[2]) / 2, yc - (b[1] + b[3]) / 2)


def band_text():
    return G.text(BAND_FMT.format(N=NAME.upper()), FONT, CAP, 0.0, 0.0, "center", 0.45)


CHART_X = (-64.0, 76.0)
CHART_H = (20.0, 86.0)                # top-edge height above the keyline at the left / right end
MILESTONES = (-52.0, -24.0, 64.0)      # x of the three milestone rings (1200 / 1650 / 2105), rising like the steps
RING_R, RING_HOLE = 6.6, 3.2         # boss on the top edge / hole cut through it (web 3.4 mm)


def chart_z(x):
    """Smooth rising rating curve (gentle season-to-season wobble), height above the keyline."""
    x0, x1 = CHART_X
    f = (x - x0) / (x1 - x0)
    return CHART_H[0] + (CHART_H[1] - CHART_H[0]) * f ** 1.25 + 3.2 * math.sin(f * 3 * math.pi) * (1 - f)


def chart_parts():
    """Smoked-acrylic rating chart: a filled area-chart panel (one piece of glass-like tinted acrylic) whose top
    edge is the smooth rising rating curve, with three round milestone bosses on that edge, each cut through with a
    ring hole (1200 / 1650 / 2105, as on the maple strip). Full-length bottom edge on the keyline with two tabs
    into the base slots. Cut only, no engraving on tinted acrylic."""
    x0, x1 = CHART_X
    z0 = Z_TA
    n = 120
    top = [(x0 + (x1 - x0) * i / n, z0 + chart_z(x0 + (x1 - x0) * i / n)) for i in range(n + 1)]
    area = Polygon([(x0, z0)] + top + [(x1, z0)])
    bosses = [Point(x, z0 + chart_z(x)).buffer(RING_R, 48) for x in MILESTONES]
    g = unary_union([area] + bosses).intersection(box(x0 - 20, z0, x1 + 20, z0 + 200))   # flat full-length bottom
    g = g.difference(unary_union([Point(x, z0 + chart_z(x)).buffer(RING_HOLE, 32) for x in MILESTONES]))
    g = rr(g.buffer(1.0, join_style="round").buffer(-1.0, join_style="round"), 0.6)
    tx = (x0 + 12.0, x1 - 12.0)
    tabs = unary_union([box(x - 9.0, z0 - tW3 - tW6 + 0.3, x + 9.0, z0 + 1.0) for x in tx])
    g = unary_union([g, tabs])
    assert g.geom_type == "Polygon", "rating_chart must be one piece"
    part = Part("rating_chart", SM, g, poses=[xz(Y_DROP, tA)],
                note="Rating chart, smoked cast acrylic 3 mm (the glass element): a filled area-chart panel, its top "
                     "edge the smooth rising rating curve, three round milestone rings cut through bosses on that "
                     "edge (1200 / 1650 / 2105, as on the maple strip); flat full-length bottom edge on the keyline "
                     "with two tabs through the keyline into the upper plinth; cut only, no engraving.")
    slot_xy = unary_union([box(x - 9.0 - SC / 2, Y_DROP - SC / 2, x + 9.0 + SC / 2, Y_DROP + tA + SC / 2)
                           for x in tx])
    return [part], slot_xy


def base_parts(chart_slots, rod_holes):
    parts = []
    x0, x1, y0, y1 = PL
    plinth = rr(box(x0, y0, x1, y1), PL_R)
    parts.append(Part("plinth_lower", W6, plinth, poses=[flat(0.0)],
                      note="Walnut plinth, lower layer, solid walnut 6.4 (the chart tabs bottom on it)."))
    parts.append(Part("plinth_upper", W6, plinth.difference(chart_slots), poses=[flat(Z_P2)],
                      note="Walnut plinth, upper layer, solid walnut 6.4: slots for the chart tabs."))
    kx0, kx1, ky0, ky1 = KL
    kl = rr(box(kx0, ky0, kx1, ky1), KL_R)
    ev = event_text()
    parts.append(Part("keyline", M3, kl.difference(chart_slots).difference(rod_holes), engrave=ev, poses=[flat(Z_KL)],
                      note=f"Maple keyline, solid maple 3.2, inset 5 mm on the walnut (the step): the event line "
                           f"'{EVENT_FMT.format(E=EVENT.upper(), Y=YEAR)}' engraved in its 17 mm front margin; slots "
                           f"for the chart tabs."))
    txt = band_text()
    tb = txt.bounds
    bw = min(x1 - x0 - 2 * PL_R - 4.0, tb[2] - tb[0] + 20.0)
    band = rr(box(-bw / 2, 0.4, bw / 2, Z_KL - 0.4), 0.8)
    txt = affinity.translate(txt, -(tb[0] + tb[2]) / 2, Z_KL / 2 - (tb[1] + tb[3]) / 2)
    parts.append(Part("nameplate", BAND, band, engrave=txt, poses=[xz(y0 - 0.5, 0.5)],
                      note=f"Name band on the plinth's front edge: laser-markable anodised aluminium, brushed gold "
                           f"(marks black): '{BAND_FMT.format(N=NAME.upper())}' ({CAP} mm caps)."))
    return parts, dict(band_text=txt, band=band, event=ev)


# ================================================================== ASSEMBLY
def build():
    kp, kc = king_parts()
    rp, rc, rinfo = rival_parts()
    cap_parts, cap_comps = [], []
    holes = {0: [], 2: [Point(KING_XY).buffer(ROD_HOLE / 2, 24)]}
    for name, xy in CAPTURED:
        fn = {"rook": rook_parts, "pawn": pawn_parts, "knight": knight_parts}[name]
        p_, c_ = fn(xy)
        cap_parts += p_
        cap_comps += c_
        holes[0].append(Point(xy).buffer(ROD_HOLE / 2, 24))
    piece_holes = {i: unary_union(v) for i, v in holes.items()}
    king_cover = Point(KING_XY).buffer(K_SL[0][0] - 1.0, 96)
    bp = board_parts(king_cover, piece_holes)
    cparts, cslots = chart_parts()
    base, info = base_parts(cslots, piece_holes[0])
    parts = base + bp + cparts + kp + rp + cap_parts
    text = {"nameplate": info["band_text"], "keyline": info["event"]}
    text["rating_strip"] = rating_text(0)
    return parts, kc + rc + cap_comps, dict(text=text, rival=rinfo, band=info["band"])


# ------------------------------------------------------------------ costing (runtime EXTRAS; costing.py untouched)
EXTRAS_COST = 12.5
EXTRAS = (EXTRAS_COST, "5 brass rods 1/8 in (130, 66, 47, 28, 15 mm), acrylic-safe CA 3 g, wood glue 10 ml, 180-grit "
                       "sanding sponge share, hardwax oil 5 ml, 4 felt pads, 220 x 290 x 260 box + foam (ships "
                       "assembled), card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def text_lines():
    """(string, cap mm, part) of every personalised text line, for the truck anchor's naive-box text billing (x3)."""
    out = [(BAND_FMT.format(N=NAME.upper()), CAP, "nameplate"),
           (EVENT_FMT.format(E=EVENT.upper(), Y=YEAR), CAP, "keyline")]
    out += [(" ".join(RATINGS) + "  ", CAP, "rating_strip")]          # 3 ratings + 2 chevrons
    return out

ASSEMBLY = [   # in-house, shipped assembled; minutes in brackets (total 140 = 100 steps + 40 sanding)
    "Unpack the cut sheet; check the bagged-in-order slice sets (king 41 + cross 2, rival 25 + cross 1, rook 9, "
    "pawn 14, knight foot 4 + head 3) and the 16 maple tiles. [5]",
    "Plinth: glue plinth_upper on plinth_lower, using the acrylic chart's two tabs dry in the slots as locating pins "
    "(remove them after clamping). [6]",
    "Keyline: glue the engraved maple keyline on the upper plinth (4 mm walnut reveal all round), slots over slots. [4]",
    "Step A: press and glue 6 maple tiles into tier_A_board's windows; glue the engraved rating_strip to its front "
    "edge; glue the assembly on the keyline with the three captured-piece rod holes over the keyline holes. [10]",
    "Step B: glue tier_B_riser under tier_B_board, press and glue its 6 tiles, glue it on step A (back edges flush). [7]",
    "Step C: same with tier_C_riser / tier_C_board and its 4 tiles, on step B (back and right edges flush). [6]",
    "King: thread the 130 mm brass rod, glue the slices on in bag order (walnut accents are slices 5, 17, 29 and 39), glue "
    "the two maple cross laminations together and into the top slice's slot. [12]",
    "Rival: thread the 66 mm rod (blind in the foot slice), glue the 25 slices and its walnut cross. [8]",
    "Rook (28 mm rod, 9 slices, top two battlement rings), pawn (47 mm rod, 14 slices), knight foot (15 mm rod, 4 "
    "slices); glue the knight's two engraved side layers to its 6.4 mm mane layer, tab into the foot's slot. [14]",
    "Sand every stack smooth with the 180-grit sponge, keeping the slice steps crisp: king 15, rival 10, rook 5, "
    "pawn 5, knight foot 5 min; sand the rival's two 1 mm glue flats dead flat. [40]",
    "Oil all wood with hardwax oil (end grain takes it darker, as rendered); wipe, let dry. [10]",
    "Mount: king rod 9 mm into tier C; rook, pawn and knight rods through tier A into the keyline; rival on its glue "
    "flats on step B with CA, crown toward the front-left. [6]",
    "Chart: peel the acrylic film, slide the two tabs through the keyline slots into the plinth, one CA drop each. [3]",
    "Press the gold name band onto the plinth's front edge (adhesive back + CA dots); four felt pads under. [3]",
    "Inspect, dust, box in foam (220 x 290 x 260). [6]",
]


@product
def chess_victory():
    parts, comps, info = build()
    n_pieces = sum(p.qty for p in parts)
    summary = ("Chess Victory, about 168 x 227 mm base and 197 mm tall, shipped assembled. Checkmate: a sliced solid-"
               "maple king (walnut accent rings, maple cross) stands on the top step of a three-step inlaid "
               "walnut/maple chessboard that climbs like a staircase; a maple strip on the lowest step carries the "
               "rating ladder (e.g. 1200 > 1650 > 2105). The rival's sliced walnut king lies toppled at his feet; a captured walnut rook, knight "
               "and pawn stand on the lowest step. A smoked-acrylic area chart rises behind, its "
               "three milestone rings echoing the ladder. Stepped walnut/maple "
               "base, event line in the maple keyline, brushed-gold name band.")
    return Product(
        SLUG, "Chess Victory", PRICE, "games", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["5 x 1/8 in (3.175 mm) brass rod: 130, 66, 47, 28, 15 mm (piece spines, hidden)",
                  "Acrylic-safe CA 3 g, wood glue 10 ml, hardwax oil 5 ml, 180-grit sanding sponge; 4 felt pads"],
        assembly=ASSEMBLY,
        sample_text=f"{BAND_FMT.format(N=NAME)} (band) / {EVENT_FMT.format(E=EVENT, Y=YEAR)} (keyline) / "
                    f"{' > '.join(RATINGS)} (rating strip)",
        personalization="Name on the gold band; event + year in the maple keyline; three rating milestones "
                        "(3-4 digits each) on the maple rating strip. See personalization.json (hook "
                        "personalize()).",
        process_notes=f"{len(parts)} distinct parts, {n_pieces} pieces.")


# ------------------------------------------------------------------ personalization hook (personalize.py)
DENY = [" FIDE", " USCF", " US CHESS", " ECF ", " CFC ", " CHESS.COM", " LICHESS", " CHESSKID", " CHESSBASE",
        " OLYMPIAD", " UNIVERSITY", " COLLEGE", " HIGH SCHOOL", " ACADEMY", " SCHOOL"]


def personalize(fields, outdir=None):
    """Rebuilds the three personalised parts for one order: the gold name band (nameplate), the maple keyline
    (event + year) and the maple rating strip (three ratings). Text stays at 9.5 mm caps, never shrunk: a line that
    does not fit its part fails 'layout' and the order goes to NEEDS_REVIEW. Writes no files."""
    global NAME, EVENT, YEAR, RATINGS
    keep = (NAME, EVENT, YEAR, RATINGS)
    NAME = (fields.get("name") or "").strip().upper()
    EVENT = (fields.get("event") or "").strip().upper()
    YEAR = (fields.get("year") or "").strip()
    RATINGS = tuple((fields.get(k) or "").strip() for k in ("rating1", "rating2", "rating3"))
    try:
        parts, _, info = build()
    finally:
        NAME, EVENT, YEAR, RATINGS = keep
    out = [p for p in parts if p.name in ("nameplate", "keyline", "rating_strip")]
    by = {p.name: p for p in out}
    band, kl, strip = by["nameplate"], by["keyline"], by["rating_strip"]
    margin = box(KL[0] + KL_R, KL[2] + 1.0, KL[1] - KL_R, Y_A - 1.0)      # the keyline's front margin, 1 mm in
    words = " " + " ".join([fields.get(k) or "" for k in ("name", "event")]).upper() + " "
    checks = {"layout": bool(band.engrave.within(band.shape.buffer(-0.1))
                             and kl.engrave.within(margin)
                             and strip.engrave.within(strip.shape.buffer(-1.0))),
              "no_institution": not any(d in words for d in DENY)}
    w = lambda g: round(g.bounds[2] - g.bounds[0], 1)
    return dict(parts=out, caps={k: CAP for k in ("name", "event", "year", "rating1", "rating2", "rating3")},
                checks=checks, info=dict(band_text_mm=w(band.engrave), band_mm=w(band.shape),
                                         event_text_mm=w(kl.engrave), ratings_text_mm=w(strip.engrave)))


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(p.qty for p in parts), "pieces; rival", info["rival"]["hull"],
          "tilt", round(info["rival"]["tilt_deg"], 2))
    from export import min_web
    for p in parts:
        w = min_web(p.shape)
        flag = "  <-- THIN" if w < 2.0 else ""
        b = p.shape.bounds
        if flag or not any(p.name.startswith(s) for s in ("king_", "rival_", "rook_", "pawn_", "knight_foot")):
            print(f"  {p.name:22} {p.material:16} x{p.qty:<2} web {w:4.1f}  {b[2] - b[0]:6.1f} x {b[3] - b[1]:6.1f}"
                  f"{flag}")
