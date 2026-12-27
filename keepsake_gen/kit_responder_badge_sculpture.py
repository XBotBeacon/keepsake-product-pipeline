"""responder-badge-sculpture (anchor-class rebuild, First responders family, REBUILD_PLAN section 8). Round 3 (cheaper crown).

Merges academy-class-plaque, collar-pinning-rank-plaque, fire-shield, k9-retirement-plaque and
dispatcher-headset-desk-sign (none of those kits is touched). FIRE VERSION (the hero swaps for police / K9 / dispatch,
see BUILD_NOTES). NO REAL INSIGNIA: generic shapes and customer wording only; personalize() has a DENY list.

THE HELMET stands free in real volume: a traditional fire helmet as a sanded contour-slice shell.
  * crown: ten through-black 6 mm cast-acrylic contour slices (each the dome's section at its bottom face, so the
    blank contains the surface), solvent-welded into a stack and sanded to a smooth dome, buffed to a soft gloss - no stair steps, no
    see-through. Slice 0 is cut 3.5 mm proud all round and left square: the crown BAND. A band wedge under the back
    of the crown is sanded to the tail's 9 deg facet so the band runs unbroken. The top two slices are split left and
    right by the COMB: one 3 mm black plate, the raised ridge (10 mm proud at the top, fading into the brim at both
    ends), set 5 mm into notches in the slices.
  * brim: the sweeping signature brim in three through-black 6 mm plates - the level front/side ring, and a rear
    tail in two facets (9 deg, then 19 deg) so the sweep reads as a curve.
  * front shield (the tall leather-front plate): red cast acrylic on a gold-mirror backing (3 mm gold border), raised
    gold-mirror company numerals, and arched solid-maple rank (top) and company (bottom) rockers, engraved dark at
    9.5 mm caps. Generic shape only.
  * shield holder: two gold-mirror plain scroll cheeks either side of the comb.
  * the helmet rests nose-down 10 deg on three brass posts.
TWO CROSSED PICK-HEAD FIRE AXES, one emblem with the helmet: they cross directly behind the crown (the crossing is
hidden by it from the front), pass through a keyed slot / edge notch in the swept tail, and socket 9.4 mm through the walnut top step and the red
layer onto the plinth; glued at the cross. Each axe: one solid maple piece (handle + head core) sandwiched between two
gold-mirror head plates. BASE: solid walnut plinth, a red cast-acrylic THIN RED LINE layer, a stepped walnut top step
with a pocket for the honoree's own challenge coin or badge pin; brass name band on the front.

WORLD: X right, Y back (viewer at -Y), Z up, mm. Desk at z = 0.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import MultiPoint, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402  (READ ONLY: runtime rates below live in this process only)
import geom as G  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "responder-badge-sculpture"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
_COL = ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm; set at runtime)", "ponoko")
for key, label, render in [
        ("acrylic_black_3", "Cast acrylic, black 3 mm, gloss (through-coloured stock colour)", "black_metal"),
        ("acrylic_red_3", "Cast acrylic, red 3 mm, opaque (through-coloured stock colour)", "red_photo")]:
    MATERIALS.setdefault(key, dict(t=3.0, label=label, render=render, laser=True))
    costing.RATES.setdefault(key, _COL)
for key, src, t, label, render in [
        ("walnut_solid_6", "walnut_6", 6.4, 'Solid black walnut 1/4" (6.4 mm), planed hardwood, not ply', "walnut"),
        ("maple_solid_6", "maple_6", 6.4, 'Solid hard maple 1/4" (6.4 mm), planed hardwood, not ply', "maple")]:
    MATERIALS.setdefault(key, dict(t=t, label=label, render=render, laser=True))
    costing.RATES.setdefault(key, ("Pololu", 14.0, 0.25, f"ESTIMATE (solid hardwood 1/4 in: {src} ply $10/sqft + 40 %;"
                                   " cut as 6 mm hardwood; set at runtime)", "estimate"))
MATERIALS.setdefault("maple_solid_3", dict(t=3.2, label='Solid hard maple 1/8" (3.2 mm), planed hardwood, not ply',
                                           render="maple", laser=True))
_r = costing.RATES["maple_3"]
costing.RATES.setdefault("maple_solid_3", (_r[0], _r[1], _r[2], "ESTIMATE (costing.py maple_3 hardwood rate, solid "
                                           "stock; set at runtime)", _r[4]))

MATERIALS.setdefault("acrylic_black_6", dict(t=6.0, label="Cast acrylic, black 6 mm, through-coloured (sanded satin)",
                                             render="black_metal", laser=True))
costing.RATES.setdefault("acrylic_black_6", ("Ponoko", 12.0, 0.25, "ESTIMATE (acrylic_clear_6 $10/sqft VERIFIED x 1.2 "
                                             "coloured premium as at 3 mm; cut rate as clear 6 mm, ESTIMATE; set at "
                                             "runtime)", "ponoko"))
BK, RD, GM = "acrylic_black_3", "acrylic_red_3", "acrylic_gold_3"
BK6, T6 = "acrylic_black_6", 6.0
WS, MS, M3, BR = "walnut_solid_6", "maple_solid_6", "maple_solid_3", "brass_plate"
tA, tW = 3.0, 6.4

# ------------------------------------------------------------------ personalization (defaults = sample order)
NUMBER = "12"            # company / station number (raised gold numerals)
RANK = "CAPTAIN"         # top rocker
COMPANY = "ENGINE"       # bottom rocker (company type / role)
NAME = "DANIEL REYES"     # the rank is on the shield's rocker
YEARS = "1998-2026"
FONT_BAND = "fraunces_medium"
G.FONTS.setdefault(FONT_BAND, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
FONT_NUM = "clean_bold"
FONT_ROCK = "engrave_sans"
NUM_CAP, ROCK_CAP, BAND_CAP = 22.0, 9.5, 9.5   # rule 14: every engraved line at 9.5 mm caps or more
PRICE = 382              # Step 0 (responder_badge_sculpture_cost.py): lowest whole $ at >= 52 % margin, batch 10

# DENY list (no real insignia): agency / department names that would pass as official marks. A hit never
# auto-accepts: the order goes to NEEDS_REVIEW.
DENY_WORDS = ["FDNY", "LAFD", "LAPD", "NYPD", "CHP", "CALFIRE", "CAL FIRE", "IAFF", "FOP", "FEMA", "NFPA", "LACOFD",
              "BFD", "CFD", "DCFD", "SFFD", "SFPD", "HFD", "PFD", "MPD", "CPD", "BPD", "DPD", "SPD", "NHP", "NYSP",
              "CBP", "ICE", "FBI", "ATF", "DEA", "USSS", "USFS", "TSA", "DHS", "USMS"]
DENY_PHRASES = ["FIRE DEPARTMENT", "FIRE DEPT", "POLICE DEPARTMENT", "POLICE DEPT", "SHERIFF DEPARTMENT",
                "SHERIFFS DEPARTMENT", "SHERIFFS OFFICE", "SHERIFF OFFICE", "STATE POLICE", "STATE PATROL",
                "HIGHWAY PATROL", "STATE TROOPER", "FIRE DISTRICT", "FIRE PROTECTION DISTRICT", "FIRE AUTHORITY",
                "FIRE RESCUE DEPARTMENT", "FIRE AND RESCUE SERVICE", "FIRE SERVICE", "POLICE SERVICE",
                "EMS AGENCY", "EMS DEPARTMENT", "AMBULANCE SERVICE", "BUREAU OF", "DEPARTMENT OF", "COUNTY FIRE",
                "CITY FIRE", "COUNTY SHERIFF", "STAR OF LIFE", "UNION LOCAL", "LOCAL UNION", "FRATERNAL ORDER"]


def deny_hit(text):
    """The DENY entry a customer string hits (normalised: upper case, punctuation dropped), or None."""
    t = re.sub(r"[^A-Z0-9 ]+", " ", (text or "").upper().replace("'", ""))
    t = " " + re.sub(r"\s+", " ", t).strip() + " "
    for w in DENY_WORDS:
        if f" {w} " in t:
            return w
    for ph in DENY_PHRASES:
        if f" {ph} " in t or t.strip().endswith(ph) or f" {ph}" in t:
            return ph
    return None


def band_text():
    return f"{NAME}  \u00b7  {YEARS}"


# ------------------------------------------------------------------ geometry helpers (copied technique, pumpkin kit)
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
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(len(p1))))
    out.append(tuple(pts[-1]))
    return out


def sweep(ctrl, n=8):
    pts = catmull(ctrl, n)
    hulls = []
    for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
        hulls.append(MultiPoint(list(Point(x0, y0).buffer(max(r0, 0.3), 16).exterior.coords) +
                                list(Point(x1, y1).buffer(max(r1, 0.3), 16).exterior.coords)).convex_hull)
    return unary_union(hulls)


def vpose_t(cx, cy, z0, phi, t, yc=0.0):
    """Upright plate (local x along the plane, local y up), mid-plane through (cx, cy) shifted yc along rotated +Y."""
    a = math.radians(phi)
    dx, dy = -math.sin(a) * (yc + t / 2), math.cos(a) * (yc + t / 2)
    return Pose((cx + dx, cy + dy, z0), (90.0, 0.0, phi))


# rotation helpers (Blender XYZ euler; copied technique from kit_chess_victory.py)
def _rx(a):
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [[1, 0, 0], [0, c, -s_], [0, s_, c]]


def _ry(a):
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [[c, 0, s_], [0, 1, 0], [-s_, 0, c]]


def _rz(a):
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [[c, -s_, 0], [s_, c, 0], [0, 0, 1]]


def mm3(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def mv(A, v):
    return tuple(sum(A[i][k] * v[k] for k in range(3)) for i in range(3))


def mT(A):
    return [[A[j][i] for j in range(3)] for i in range(3)]


def euler_m(e):
    return mm3(_rz(e[2]), mm3(_ry(e[1]), _rx(e[0])))


def m_euler(M):
    ry = -math.asin(max(-1.0, min(1.0, M[2][0])))
    rx = math.atan2(M[2][1], M[2][2])
    rz = math.atan2(M[1][0], M[0][0])
    return tuple(math.degrees(a) for a in (rx, ry, rz))


def part_pts(part):
    out = []
    for q in part.poses:
        M = euler_m(q.rot)
        for g in G.polys(part.shape):
            for x, y in g.exterior.coords:
                for z in (0.0, part.t):
                    d = mv(M, (x, y, z))
                    out.append((q.loc[0] + d[0], q.loc[1] + d[1], q.loc[2] + d[2]))
    return out


def part_zmin(part):
    return min(p[2] for p in part_pts(part))


def plate_slot(plate_pose, t_plate, bar_pose, half_u, w0, w1, clr=0.25):
    """Slot (in the plate's own 2D coords) where a straight bar crosses a plate. The bar lives in its own plate frame
    (bar_pose): |u| <= half_u across, local z in [w0, w1] through its thickness, unbounded along v. Returns the convex
    hull of the crossing at the plate's two faces, grown by clr (so the bar slides in along its own axis)."""
    Mp, Lp = euler_m(plate_pose.rot), plate_pose.loc
    Ma, La = euler_m(bar_pose.rot), bar_pose.loc
    MaT = mT(Ma)
    ex, ey = mv(MaT, mv(Mp, (1, 0, 0))), mv(MaT, mv(Mp, (0, 1, 0)))
    K = [[ex[0], ey[0]], [ex[2], ey[2]]]
    det = K[0][0] * K[1][1] - K[0][1] * K[1][0]
    assert abs(det) > 1e-6, "bar parallel to plate"
    Ki = [[K[1][1] / det, -K[0][1] / det], [-K[1][0] / det, K[0][0] / det]]
    pts = []
    for w in (0.0, t_plate):
        p0 = tuple(Lp[i] + mv(Mp, (0, 0, w))[i] - La[i] for i in range(3))
        c = mv(MaT, p0)
        for au in (-half_u, half_u):
            for aw in (w0, w1):
                r0, r1 = au - c[0], aw - c[2]
                pts.append((Ki[0][0] * r0 + Ki[0][1] * r1, Ki[1][0] * r0 + Ki[1][1] * r1))
    return MultiPoint(pts).convex_hull.buffer(clr, join_style=2)


def rrect(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r).buffer(r, quad_segs=16)


# ------------------------------------------------------------------ the helmet (helmet frame: origin = crown centre
# on the front brim's top surface; -Y = front)
A_X, B_Y, H = 48.0, 58.0, 56.0       # crown footprint semi-axes (side, front-back) and crown height
PEXP = 2.3                           # crown superellipse exponent (a full, slightly squared dome)
COMB_UP, COMB_F, COMB_B = 10.0, 1.5, 3.0   # comb ridge: proud at the top, fading to the brim front / back
YC, A1 = 22.0, 9.0                   # first tail crease (plan y) and facet angle
YC2, A2 = 58.0, 19.0                 # second crease and the tail's full sweep angle
BRIM_F, BRIM_S, BRIM_B = 82.0, 69.0, 104.0  # brim plan extents: front, side half-width, back (tail)
TRIM = 2.5                           # gold edge line
SLICE_Z = [T6 * k for k in range(10)]   # crown slice bottom faces (slice 0 = the crown band, left square)
EMBED = 5.0                          # the comb sits 5 mm into the sanded crown (notches in the slices)
BAND_W_C = 3.5                       # crown band: slice 0 cut 3.5 mm proud of the crown all round
T1, T2 = math.tan(math.radians(A1)), math.tan(math.radians(A2))


def Rf(th):
    s, c = math.sin(math.radians(th)), math.cos(math.radians(th))
    return 1.0 / math.sqrt((s / A_X) ** 2 + (c / B_Y) ** 2)


def dome_r(R, z, Hh=H):
    u = z / Hh
    return R * max(0.0, 1 - u ** PEXP) ** (1 / PEXP) if 0 <= u < 1 else (R if u < 0 else 0.0)


def dome_z(R, r, Hh=H):
    u = r / R
    return Hh * max(0.0, 1 - u ** PEXP) ** (1 / PEXP) if u < 1 else 0.0


def brim_z(y):
    """Top surface of the brim at plan y (helmet frame): level, then two tail facets."""
    if y <= YC:
        return 0.0
    if y <= YC2:
        return -(y - YC) * T1
    return -(YC2 - YC) * T1 - (y - YC2) * T2


def brim_plan(grow=0.0):
    pts = []
    q = 2.4
    for i in range(720):
        t = 2 * math.pi * i / 720
        s, c = math.sin(t), math.cos(t)
        F = BRIM_F if c > 0 else BRIM_B
        W = BRIM_S + (4.0 * (-c) if c < 0 else 0.0)        # the tail is a little wider
        x = W * math.copysign(abs(s) ** (2 / q), s)
        y = -F * math.copysign(abs(c) ** (2 / q), c)
        pts.append((x, y))
    g = Polygon(pts).buffer(0)
    return g.buffer(grow, quad_segs=16) if grow else g


def crown_plan(z0, grow=0.0):
    """Plan section of the crown at height z0 (helmet frame), the largest within a slice whose bottom is z0: the cut
    blank contains the dome surface, and sanding takes it down to it."""
    a, b = dome_r(A_X, max(z0, 0.0)) + grow, dome_r(B_Y, max(z0, 0.0)) + grow
    return affinity.scale(Point(0, 0).buffer(1.0, 180), a, b)


def comb_yz():
    """The comb plate's outline in (y, z): the raised ridge (10 mm proud at the top, fading to the brim at both ends),
    set EMBED mm into the sanded crown; where the crown runs out it sits on the brim."""
    ys = [-B_Y - COMB_F + (2 * B_Y + COMB_F + COMB_B) * i / 200 for i in range(201)]
    top, bot = [], []
    for y in ys:
        Bc = B_Y + (COMB_F if y < 0 else COMB_B)
        top.append((y, dome_z(Bc, abs(y), H + COMB_UP)))
        bot.append((y, max(brim_z(y), dome_z(B_Y, abs(y)) - EMBED)))
    g = Polygon(top + bot[::-1]).buffer(0)
    return largest(g)


def comb_outline():
    return smooth(comb_yz(), 0.4)


def slice_notch(z0, z1):
    """Plan notches (x, y) where the comb passes through a crown slice spanning z0..z1."""
    g = comb_yz().intersection(box(-300, z0, 300, z1))
    out = []
    for q in G.polys(g):
        y0, _, y1, _ = q.bounds
        out.append(box(-(tA + SC) / 2, y0 - SC / 2, (tA + SC) / 2, y1 + SC / 2))
    return unary_union(out) if out else Polygon()


# ---- shield (shield frame: u right, v up, origin = bottom centre of the red panel's back face)
SH_K = 1.0                           # shield scale (76 x 94): room for 9.5 mm rocker caps
LEAN = 6.0
Y_SH = -64.0


def shield_outline():
    k = SH_K
    half = [(0, 0), (14, 1.0), (24, 6), (31, 16), (35.5, 32), (38, 52), (38, 66), (36.5, 74), (32, 80), (25, 84),
            (16, 86.5), (8, 89.5), (0, 94)]
    pts = [(x * k, y * k) for x, y in catmull(half, 6)]
    right = [(x, y) for x, y in pts]
    left = [(-x, y) for x, y in reversed(pts)]
    return Polygon(right + left[1:-1]).buffer(0)


def arc_text(s, font, cap, cx, cy, R, up=True, tracking=0.6):
    """Characters set along an arc (centre cx, cy, baseline radius R), reading left to right."""
    widths = [max(G.text_width(ch, font, cap), cap * 0.32) + tracking for ch in s]
    total = sum(widths)
    ang_total = total / R
    a = math.pi / 2 + ang_total / 2 if up else -math.pi / 2 - ang_total / 2
    out = []
    for ch, w in zip(s, widths):
        mid = a - (w / 2) / R if up else a + (w / 2) / R
        g = G.text(ch, font, cap, 0, 0, "center")
        if not g.is_empty:
            rot = math.degrees(mid) - 90 if up else math.degrees(mid) + 90
            g = affinity.rotate(g, rot, origin=(0, 0))
            x, y = cx + R * math.cos(mid), cy + R * math.sin(mid)
            out.append(affinity.translate(g, x, y))
        a = a - w / R if up else a + w / R
    return unary_union(out) if out else Polygon()


ROCK = dict(top=(24.0, 49.0, 62.0), bot=(88.0, 66.0, 79.0))   # (centre v, inner R, outer R)


def shield_parts():
    sh = shield_outline()
    back = smooth(sh.buffer(3.0, quad_segs=16), 0.5).intersection(box(-60, 0, 60, 120))
    tabs = [box(u - 4, -tA, u + 4, 0.01) for u in (-15.0, 15.0)]
    back = unary_union([back, *tabs])
    cy, R1, R2 = ROCK["top"]
    ring = Point(0, cy).buffer(R2, 180).difference(Point(0, cy).buffer(R1, 180))
    wedge = Polygon([(0, cy), (-120, cy + 75), (120, cy + 75)])
    top_rocker = smooth(ring.intersection(wedge).intersection(sh.buffer(-3.0)), 1.0)
    rank = arc_text(RANK, FONT_ROCK, ROCK_CAP, 0, cy, R1 + (R2 - R1 - ROCK_CAP) / 2)
    cyb, Rb1, Rb2 = ROCK["bot"]
    ringb = Point(0, cyb).buffer(Rb2, 180).difference(Point(0, cyb).buffer(Rb1, 180))
    wedgeb = Polygon([(0, cyb), (-120, cyb - 100), (120, cyb - 100)])
    bot_rocker = smooth(ringb.intersection(wedgeb).intersection(sh.buffer(-3.5)), 1.0)
    comp = arc_text(COMPANY, FONT_ROCK, ROCK_CAP, 0, cyb, Rb1 + (Rb2 - Rb1 - ROCK_CAP) / 2 + ROCK_CAP, up=False)
    num = G.text(NUMBER, FONT_NUM, NUM_CAP, 0, 0, "center", 1.0)
    nb = num.bounds
    num = affinity.translate(num, 0, 45.0 * SH_K - (nb[1] + nb[3]) / 2)
    return sh, back, top_rocker, rank, bot_rocker, comp, num


# ---- axes (axe frame: v along the handle from its foot, u across; blade toward +u)
AX_L = 170.0
AX_BETA = 38.0
X_AX = 53.0                          # foot offset from the emblem's centre line
EMB_X, EMB_Y = 20.0, 48.0           # emblem centre line (world x) and plane (world y of the front handle's front face):
#                                      faces the front, just behind the crown, centred on the crown along the 3/4 view
AX_HEAD_K = 0.78
AX_HALF_U = 7.3                      # the widest handle half-width that passes the tail slot (knob / grip <= 7.0)


def axe_handle(beta_sign):
    spine = [(0.0, 0.0, 7.0), (0.0, 9.0, 6.2), (0.0, 36.0, 5.6), (0.0, 0.55 * AX_L, 6.0), (0.0, 0.80 * AX_L, 6.8),
             (0.0, AX_L - 8, 7.4)]
    g = sweep(spine, 6)
    g = unary_union([g, box(-7.4, AX_L - 34, 7.4, AX_L - 6)]).intersection(box(-30, -60, 30, AX_L - 6))
    tb = math.tan(math.radians(AX_BETA)) * beta_sign
    cut = Polygon([(-40, -40 * tb), (40, 40 * tb), (40, -80), (-40, -80)])   # foot: horizontal once tilted
    return g.difference(cut).buffer(0)


def axe_head():
    L = AX_L
    eye = box(-12.0, L - 34, 12.0, L - 6)
    blade = Polygon(catmull([(10, L - 30), (22, L - 36), (36, L - 46), (47, L - 52), (50, L - 30), (51, L - 10),
                             (48, L + 6), (36, L + 2), (22, L - 6), (10, L - 9)], 6)).buffer(0)
    pick = Polygon([(-10, L - 31), (-26, L - 28), (-50, L - 23), (-26, L - 15), (-10, L - 10)])
    g = smooth(unary_union([eye, blade, pick]), 0.8)
    return affinity.scale(g, AX_HEAD_K, AX_HEAD_K, origin=(0, L - 20))


# ------------------------------------------------------------------ base
PX, PY0, PY1 = 112.0, -98.0, 74.0       # plinth x half-width, front y, back y
Z_L1, Z_RED, Z_L2 = 0.0, tW, tW + tA
Z_TOP = Z_L2 + tW
STEP_IN = 10.0
HX, HY, HYAW = 6.0, -16.0, 20.0     # the helmet turns 20 deg (front toward +X) so its comb and tail read
HPITCH = 10.0                        # nose down, resting like a helmet set on a shelf
ROD, ROD_HOLE, ROD_HOLE_BRIM = 4.7625, 4.9, 6.2   # 4.76 rod through 6 mm of brim tilted 10 deg needs ~5.9
ROD_XY = [(28 * math.sin(math.radians(a)), -28 * math.cos(math.radians(a))) for a in (37.5, -37.5)] + [(0.0, 14.0)]
COIN_XY, COIN_D = (-58.0, -58.0), 46.0
BAND_WH = (204.0, 14.0)  # pocket for the honoree's own coin (up to 1.75 in) or badge pin


def build():
    parts, comps = [], []
    text_geoms = {}
    hx, hy, hz = HX, HY, 0.0          # hz is set after the helmet is built (its lowest point 3 mm over the top step)
    HM = mm3(_rz(HYAW), _rx(HPITCH))

    def hp(p):          # helmet-frame pose -> world: pitch HPITCH (front down) then yaw HYAW about the helmet origin
        d = mv(HM, p.loc)
        return Pose((hx + d[0], hy + d[1], hz + d[2]), m_euler(mm3(HM, euler_m(p.rot))))

    def hw3(x, y, z=0.0):
        d = mv(HM, (x, y, z))
        return hx + d[0], hy + d[1], d[2]

    # ---- crown: a few thick through-black contour slices, solvent-welded and sanded to the dome (a satin shell)
    for k, z0 in enumerate(SLICE_Z):
        if k == 0:
            g = crown_plan(0.0, BAND_W_C)
            what = (f"crown BAND (6 mm tall, {BAND_W_C} mm proud all round, left square-edged; only its top arris "
                    f"eased)")
        else:
            if dome_r(B_Y, z0) < 10.0:
                break
            g = crown_plan(z0)
            what = f"crown slice {k} (z {z0:.0f}-{z0 + T6:.0f} mm), sanded and buffed with the stack to the domed crown"
        g = g.difference(slice_notch(z0, z0 + T6))
        pcs = sorted(G.polys(g), key=lambda q: q.centroid.x)
        nms = [f"helmet_slice_{k:02d}"] if len(pcs) == 1 else [f"helmet_slice_{k:02d}_L", f"helmet_slice_{k:02d}_R"]
        for nm, q in zip(nms, pcs):
            parts.append(Part(nm, BK6, smooth(q, 0.3), poses=[hp(Pose((0, 0, z0)))],
                              note=f"Black 6 mm cast acrylic {what}; notched for the comb."))
    tail_band = crown_plan(0.0, BAND_W_C).intersection(box(-200, YC, 200, 200)).difference(slice_notch(-T6, 0.0))
    parts.append(Part("helmet_band_tail", BK6, largest(tail_band), poses=[hp(Pose((0, 0, -T6)))],
                      note=f"Black 6 mm crown-band wedge under the back of the crown, behind the first tail crease: its "
                           f"underside is sanded to the tail's {A1:.0f} deg facet (feathering to nothing at the crease), "
                           f"so the band runs unbroken round the crown. The model shows the cut blank."))
    parts.append(Part("helmet_comb", BK, comb_outline(), poses=[hp(vpose_t(0, 0, 0, 90.0, tA))],
                      note="Black 3 mm comb: the raised ridge (10 mm proud at the top, fading into the brim at both "
                           "ends), set 5 mm into notches in the crown slices; glued (solvent weld) after sanding."))
    # ---- brim: one 6 mm through-black layer - the level ring, then two tail facets
    plan_b = brim_plan()
    slots_ring = []
    sl_t = tA / math.cos(math.radians(LEAN)) + tA * math.tan(math.radians(LEAN)) + SC
    for u in (-15.0, 15.0):
        slots_ring.append(box(u - 4 - SC / 2, Y_SH - tA - 0.5, u + 4 + SC / 2, Y_SH - tA - 0.5 + sl_t))
    rod_holes = [Point(x, y).buffer(ROD_HOLE_BRIM / 2, 24) for x, y in ROD_XY]
    ring_b = plan_b.intersection(box(-200, -200, 200, YC)).difference(unary_union(slots_ring + rod_holes))
    parts.append(Part("brim_front", BK6, ring_b, poses=[hp(Pose((0, 0, -T6)))],
                      note="Black 6 mm level front/side brim, solid under the crown: slots for the shield's two tabs; "
                           "the three brass posts' 6.2 mm holes."))
    facets = [("a", YC, YC2, A1, A1), ("b", YC2, 400.0, A2, A2 - A1)]
    for nm, y0, y1, ang, dang in facets:
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        z0 = brim_z(y0)
        off = -T6
        s0 = (-off) * math.tan(math.radians(dang / 2))
        g = plan_b.intersection(box(-200, y0, 200, y1))
        g = affinity.scale(affinity.translate(g, 0, -y0), 1.0, 1.0 / ca, origin=(0, 0))
        g = g.intersection(box(-200, s0, 200, 400))
        pose = hp(Pose((0.0, y0 + off * sa, z0 + off * ca), (-ang, 0.0, 0.0)))
        parts.append(Part(f"brim_tail_{nm}", BK6, largest(g), poses=[pose],
                          note=f"Black 6 mm rear tail facet '{nm}', swept down {ang:.0f} deg (two facets read as one "
                               f"curve), mitred and solvent-welded at the crease"
                               + ("; two keyed slots let the axe handles pass through" if nm == "b" else "") + "."))
    n_helmet = len(parts)
    # ---- rest height: lowest helmet point 3 mm over the top step
    zmin = min(part_zmin(q) for q in parts[:n_helmet])
    dz = Z_TOP + 3.0 - zmin
    for q in parts[:n_helmet]:
        q.poses = [Pose((p_.loc[0], p_.loc[1], p_.loc[2] + dz), p_.rot) for p_ in q.poses]
    hz = dz
    post_xy = []
    for k, (x, y) in enumerate(ROD_XY):
        wx, wy, wz = hw3(x, y, 0.0)
        ztop = hz + wz
        post_xy.append((wx, wy))
        comps.append(Component(f"helmet_post_{k + 1}", "cyl", (ROD / 2, ztop - tW), "brass", [Pose((wx, wy, tW))],
                               note="3/16 in brass rod, ends ground 10 deg to sit flush: through the top step and red "
                                    "line onto the plinth, up through both level-brim layers (flush with the black "
                                    "top, inside the crown)."))
    # ---- shield
    sh, back, top_rk, rank, bot_rk, comp, num = shield_parts()
    lr = math.radians(LEAN)
    n = (0.0, -math.cos(lr), math.sin(lr))

    def sp(d):
        return hp(Pose((0.0, Y_SH + n[1] * d, n[2] * d), (90.0 - LEAN, 0.0, 0.0)))
    text_geoms["shield_rocker_top"] = rank
    text_geoms["shield_rocker_bottom"] = comp
    parts += [
        Part("shield_back_gold", GM, back, poses=[sp(0)],
             note="Gold-mirror shield backing, 3 mm larger than the red front (the gold border); two tabs into the "
                  "level brim."),
        Part("shield_front_red", RD, sh, poses=[sp(tA)],
             note="Red cast-acrylic front shield (the tall leather-front plate), generic outline, no insignia."),
        Part("shield_rocker_top", M3, top_rk, engrave=rank, poses=[sp(2 * tA)],
             note=f"Solid maple arched rank rocker, engraved dark '{RANK}' ({ROCK_CAP} mm caps)."),
        Part("shield_rocker_bottom", M3, bot_rk, engrave=comp, poses=[sp(2 * tA)],
             note=f"Solid maple arched company rocker, engraved dark '{COMPANY}' ({ROCK_CAP} mm caps)."),
    ]
    for i, g in enumerate(G.polys(num)):
        parts.append(Part(f"shield_numeral_{i + 1}", GM, g, poses=[sp(2 * tA)],
                          note=f"Raised gold-mirror numeral of the company number '{NUMBER}' (cut, glued on the red)."))
    ly = lambda v: Y_SH + v * math.sin(lr)     # noqa: E731  (shield back face y at height v)
    hold = sweep([(-36.0, 56.0, 5.5), (-44.0, 64.0, 5.0), (-51.0, 72.0, 4.4), (ly(80) - 2.0, 80.0, 4.0)], 8)
    behind = Polygon([(ly(0) + 0.2, 0), (ly(140) + 0.2, 140), (60, 140), (60, 0)])
    hold = smooth(hold.intersection(behind), 0.5)
    for sgn, nm in ((1, "R"), (-1, "L")):
        parts.append(Part(f"shield_holder_{nm}", GM, hold,
                          poses=[hp(Pose((tA / 2 if sgn > 0 else -tA / 2 - tA, 0.0, 0.0), (90.0, 0.0, 90.0)))],
                          note="Gold-mirror shield-holder cheek (a plain scroll; generic, no eagle or emblem), glued "
                               "on the comb's face and the shield's back."))
    # ---- axes: one emblem with the helmet (a front-facing vertical plane just behind the crown)
    def ap(x, y, z, beta):        # emblem-frame pose -> world
        return Pose((EMB_X + x, EMB_Y + y, z), (90.0, beta, 0.0))
    axe_poses = []
    for i, (sgn, yoff) in enumerate(((1, 0.0), (-1, tW))):
        beta = -AX_BETA * sgn
        handle = axe_handle(-sgn)
        head = axe_head()
        if sgn > 0:
            head = affinity.scale(head, -1, 1, origin=(0, 0))
        body = largest(unary_union([handle, head.buffer(-1.0)]))
        hpose = ap(sgn * X_AX, yoff + tW, tW, beta)          # handle plate spans emblem y in [yoff, yoff + tW]
        axe_poses.append(hpose)
        parts.append(Part(f"axe_{i + 1}_body", MS, body, poses=[hpose],
                          note="Solid maple fire axe in one piece (handle with swelled grip and knob, plus the head "
                               "core inset 1 mm), socketed 9.4 mm through the top step and the red layer onto the "
                               "plinth, through a keyed slot in the swept tail; glued face to face at the cross."))
        for face, yy in (("front", yoff), ("back", yoff + tW + tA)):
            parts.append(Part(f"axe_{i + 1}_head_{face}", GM, head, poses=[ap(sgn * X_AX, yy, tW, beta)],
                              note=f"Gold-mirror pick-head axe plate ({face} face): the maple head core is "
                                   f"sandwiched between two, so the axe is gold on both sides."))
    # brim plates: keyed slots where the handles pass through (checked: whole slot inside, >= 2.5 mm web)
    slot_report = []
    for part in parts[:n_helmet]:
        if not part.name.startswith("brim"):
            continue
        q = part.poses[0]
        for k, ap_ in enumerate(axe_poses):
            sl = plate_slot(q, part.t, ap_, AX_HALF_U, -0.2, tW + 0.2)
            if not sl.intersects(part.shape):
                continue
            web = part.shape.exterior.distance(sl) if sl.within(part.shape) else -1.0
            diff = part.shape.difference(sl)
            n_pc = len([q for q in G.polys(diff) if q.area > 1.0])
            slot_report.append((part.name, k + 1, round(web, 1), n_pc))   # web -1 = an open notch at the edge
            if web < 0:          # an open notch: clear any sliver it leaves at the plate's edge (>= 2.2 mm webs)
                core = largest(diff.buffer(-1.25, join_style=2))
                diff = core.buffer(1.25, join_style=2).intersection(diff)
            part.shape = largest(diff)
    # ---- base
    plinth = rrect(-PX, PY0, PX, PY1, 14.0)
    # the top step is flush at the front (a 15.8 mm face for the 14 mm band) and stepped 10 mm at the sides and back
    top = rrect(-PX + STEP_IN, PY0, PX - STEP_IN, PY1 - STEP_IN, 10.0).union(
        rrect(-PX, PY0, PX, PY0 + 30.0, 14.0).intersection(box(-PX + STEP_IN + 10, PY0 - 1, PX - STEP_IN - 10, PY0 + 30)))
    post_holes = [Point(x, y).buffer(ROD_HOLE / 2, 24) for x, y in post_xy]
    top_pose, red_pose = Pose((0, 0, Z_L2)), Pose((0, 0, Z_RED))
    ax_top = [plate_slot(top_pose, tW, a_, AX_HALF_U, -0.1, tW + 0.1, 0.15) for a_ in axe_poses]
    ax_red = [plate_slot(red_pose, tA, a_, AX_HALF_U, -0.1, tW + 0.1, 0.15) for a_ in axe_poses]
    coin = Point(COIN_XY).buffer(COIN_D / 2, 96)
    notch = Point(COIN_XY[0] - COIN_D / 2 * 0.7, COIN_XY[1] - COIN_D / 2 * 0.7).buffer(7.0, 32)
    top = top.difference(unary_union(ax_top + post_holes + [coin, notch]))
    red = plinth.difference(unary_union(post_holes + ax_red))
    bt = band_text()
    BAND_W, BAND_H = BAND_WH
    txt = G.text(bt, FONT_BAND, BAND_CAP, 0.0, 0.0, "center", 0.3)
    tb = txt.bounds
    assert tb[2] - tb[0] < BAND_W - 8, f"band text {tb[2] - tb[0]:.1f} mm too long"
    txt = affinity.translate(txt, 0, BAND_H / 2 - (tb[1] + tb[3]) / 2)
    bandp = box(-BAND_W / 2, 0, BAND_W / 2, BAND_H)
    text_geoms["name_band"] = txt
    parts += [
        Part("plinth", WS, plinth, poses=[Pose((0, 0, Z_L1))],
             note=f"Solid walnut plinth (rounded rectangle {2 * PX:.0f} x {PY1 - PY0:.0f}): the floor of the axe "
                  f"and post sockets. (Walnut-faced ply was costed in round 3: it saves $1.75 of fab but adds a "
                  f"ninth stock, +$1.50 a unit in set-up, and shows ply lines on the edge - not taken.)"),
        Part("thin_red_line", RD, red, poses=[Pose((0, 0, Z_RED))],
             note="Red cast-acrylic THIN RED LINE layer, flush with the plinth (a 3 mm red stripe all round); the "
                  "lower part of the axe sockets; the floor of the coin pocket."),
        Part("top_step", WS, top, poses=[Pose((0, 0, Z_L2))],
             note=f"Solid walnut top step, inset 10 mm: axe sockets, post holes, and a {COIN_D:.0f} mm pocket (with a "
                  f"thumb notch) through to the red layer for the honoree's own challenge coin or badge pin."),
        Part("name_band", BR, bandp, engrave=txt, cut=False,
             poses=[Pose((0, PY0, Z_L1 + (Z_TOP - BAND_H) / 2), (90.0, 0.0, 0.0))],
             note=f"Brass band {BAND_W:.0f} x {BAND_H:.0f} x 0.8 mm (bought engraving-brass blank), marked dark: "
                  f"'{bt}' ({BAND_CAP} mm caps), on the flush 15.8 mm front face (plinth, red line, top step)."),
    ]
    return parts, comps, dict(text=text_geoms, hz=hz, posts=post_xy, axes=axe_poses, slots=slot_report)


ASSEMBLY = [
    "Workshop: Crown: solvent-weld (Weld-On 4 class) the ten black slices in order on the comb's notch line (a 3 mm "
    "spacer in the notches keeps them aligned), and the band wedge under the back; cure 1 h.",
    "Workshop: Sand the stack to the dome (80 grit on a soft disc, 180, 320 by hand; about 20 min): the band and the "
    "wedge's outer edge stay square; sand the wedge's underside to the 9 deg facet. Buff to a soft gloss (compound, buffing wheel).",
    "Workshop: Comb into its notches (solvent weld). Brim: weld facet a then facet b at their mitred creases; set the "
    "crown on the brim (weld).",
    "Workshop: Shield: gold backing, red front, maple rockers (engraved) and gold numerals laminated (CA); tabs into "
    "the brim; the two holder cheeks on the comb and the shield's back.",
    "Workshop: Axes: CA a gold head plate on each face of each maple axe body.",
    "Workshop: Brass band: mark the text dark (fibre laser), shear to size.",
    "Customer (about 60 min in all, ships with the helmet and the axes assembled): glue the plinth, the red line and "
    "the top step (axe sockets and post holes aligned; clamp 20 min).",
    "Customer: epoxy the three brass posts in their holes (ground ends up); set the helmet on them (posts through the "
    "brim holes, epoxy).",
    "Customer: slide each axe down along its own axis through its slot / notch in the helmet's tail into its socket; "
    "a drop of CA where the two handles cross face to face; felt pads; brass band on the front (thin CA).",
    "Customer: set the honoree's own challenge coin or badge pin in the pocket (not supplied; a removable glue dot "
    "is in the box).",
]

EXTRAS_COST = 10.5
EXTRAS = (EXTRAS_COST, "3 brass rods 3/16 in x 40 mm, ends ground (~$1.50), 2-part epoxy, wood glue + acrylic-safe CA "
                       "sachets, hardwax oil share, 4 felt pads, 2 removable glue dots (coin), 300 x 260 x 260 box + "
                       "foam inserts (helmet nest, axe channel), card (ESTIMATE)")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


@product
def responder_badge_sculpture():
    parts, comps, info = build()
    n_pieces = sum(len(G.polys(p.shape)) * p.qty for p in parts)
    summary = ("Responder Badge Sculpture (fire): a free-standing black fire helmet in real volume - a sanded satin "
               "crown shell of solid black contour slices with a raised comb and a crown band, the long tail brim "
               "swept in two facets, a tall red front shield with raised gold company numerals and engraved "
               "maple rank and company rockers - with two gold-headed pick-head fire axes crossed behind the crown "
               "through its tail, on a stepped solid walnut base with a red thin-line layer, a pocket for the "
               "honoree's own coin or badge pin, and a brass name band.")
    return Product(
        SLUG, "Responder Badge Sculpture", PRICE, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["3 x brass rod 3/16 in (helmet posts), ends ground 10 deg, epoxied",
                  "Wood glue 10 ml + acrylic-safe CA 3 g + epoxy; 4 felt pads; 2 removable glue dots (coin)"],
        assembly=ASSEMBLY,
        sample_text=f"{NUMBER} / {RANK} / {COMPANY} (shield); {band_text()} (band)",
        personalization="Company number, rank, company word (shield); name and years of service (band). Customer "
                        "wording only; DENY list for agency / department marks (NEEDS_REVIEW).",
        process_notes=f"{len(parts)} distinct parts, {n_pieces} pieces.")


def personalize(fields, outdir=None):
    """Rebuilds the shield text parts and the brass band for one order. Text stays at its caps (never shrunk). Checks:
    layout (text inside its part) and no_agency_marks (DENY list: a hit sends the order to NEEDS_REVIEW). Writes no
    files."""
    global NUMBER, RANK, COMPANY, NAME, YEARS
    keep = (NUMBER, RANK, COMPANY, NAME, YEARS)
    vals = {k: (fields.get(k) or "").strip().upper() for k in ("number", "rank", "company", "name", "years")}
    hits = {k: deny_hit(v) for k, v in vals.items() if deny_hit(v)}
    NUMBER, RANK, COMPANY = vals["number"] or keep[0], vals["rank"] or keep[1], vals["company"] or keep[2]
    NAME, YEARS = vals["name"] or keep[3], vals["years"] or keep[4]
    try:
        sh, back, top_rk, rank, bot_rk, comp, num = shield_parts()
        bt = band_text()
        bw = G.text(bt, FONT_BAND, BAND_CAP, 0, 0, "center", 0.3).bounds
        layout = bool(rank.within(top_rk.buffer(-0.5)) and comp.within(bot_rk.buffer(-0.5))
                      and num.within(sh.buffer(-2.0)) and (bw[2] - bw[0]) < BAND_WH[0] - 8)
    finally:
        NUMBER, RANK, COMPANY, NAME, YEARS = keep
    # department / agency NAMES are allowed as plain engraved text after a human look: a DENY hit FLAGS the order
    # (NEEDS_REVIEW), it never rejects it. Logos, seals, patches and badge designs are never reproduced at all.
    status = "OK" if (layout and not hits) else "NEEDS_REVIEW"
    return dict(parts=[], status=status,
                caps={"rank": ROCK_CAP, "company": ROCK_CAP, "number": NUM_CAP, "band": BAND_CAP},
                checks={"layout": layout, "no_agency_marks": not hits}, info=dict(deny_hits=hits))


def selftest():
    """Personalization self-test (no files written). Returns [(case, expected, got, ok)]."""
    cases = [
        ("sample order", dict(number="12", rank="CAPTAIN", company="ENGINE", name="DANIEL REYES", years="1998-2026"),
         "OK"),
        ("department name in the band -> review, not rejected",
         dict(number="12", rank="CAPTAIN", company="ENGINE", name="ENGINE 12 · SPRINGFIELD FIRE DEPARTMENT",
              years=""), "NEEDS_REVIEW"),
        ("agency acronym on a rocker -> review", dict(number="7", rank="LIEUTENANT", company="LAFD"), "NEEDS_REVIEW"),
        ("plain role words", dict(number="3", rank="CHIEF", company="LADDER"), "OK"),
    ]
    out = []
    for nm, f, exp in cases:
        r = personalize(f)
        out.append((nm, exp, r["status"], r["status"] == exp and r["status"] != "REJECT", r["info"]["deny_hits"]))
    return out


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(len(G.polys(p.shape)) * p.qty for p in parts), "pieces", "hz", round(info["hz"], 1))
    print("brim slots (part, axe, web mm; -1 = cuts the edge):", info["slots"])
    pts = [p for q in parts if q.name.startswith(("brim", "helmet", "shield", "axe")) for p in part_pts(q)]
    print("assembly world bbox x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f" % (
        min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts),
        min(p[2] for p in pts), max(p[2] for p in pts)))
    for nm in ("brim_tail_b", "top_step", "thin_red_line"):
        q = [p for p in parts if p.name == nm][0]
        print(nm, "pieces", len(G.polys(q.shape)), "holes", sum(len(g.interiors) for g in G.polys(q.shape)))
    for p in parts:
        b = p.shape.bounds
        thin = p.shape.buffer(-1.0).is_empty if p.shape.area < 400 else False
        print(f"  {p.name:26} {p.material:16} x{p.qty} {b[2] - b[0]:6.1f} x {b[3] - b[1]:6.1f}"
              f"{'  THIN?' if thin else ''}")
    for row in selftest():
        print("selftest", row)
