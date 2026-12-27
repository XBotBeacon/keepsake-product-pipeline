"""camera-tripod-sculpture: "Camera Club Award" (anchor-class rebuild, family 15 "Arts, music and clubs",
REBUILD_PLAN section 15: "a slotted camera on a tripod"). Replaces the flat camera-club-image-plaque, whose files are
NOT read or touched. Process: 09_Ideabook/briefs/anchor_build_brief_1224.md + kit_brief_1224.md.

  * HERO: a generic vintage rangefinder camera (no brand, logo, badge or trademark shape), 124 x 62 mm body, firing
    its flash. Body = 4 laminations of one outline along the lens axis: walnut 3.2 back, two 6.4 cores (walnut lower
    body / solid-maple top plate, butt seam at 40 mm, both faces glued to the full walnut skins), walnut 3.2 front; a
    solid-maple 3.2 top-plate band on the front face with two viewfinder windows inlaid in smoke acrylic. Lens: a
    stack of 5 discs 22 mm proud (walnut mount, knurled maple focus ring, walnut barrel, gold-mirror lens ring with
    the smoke-acrylic front glass inlaid in it). On top: knurled walnut rewind knob with a maple cap; knurled walnut
    shutter-speed dial with a maple dial and a gold-mirror shutter button; a walnut flash gun on the hot shoe.
  * ACTION / ELEMENT: the flash fires: a gold-mirror reflector in an amber cast-acrylic starburst (one ring, 11 rays
    in 3 lengths, round tips, fanned up and out; never engraved).
  * TRIPOD (slotted): three solid-maple 6.4 legs in radial planes (120 deg), tapered upper section, a walnut lock
    collar on both faces at the section change, slender lower section; top tabs into a walnut head plate, through a
    walnut Y-spreader, foot tabs through both base layers. 1/2 in brass centre column through spreader and head.
    Maple pan disc under the camera; walnut pan handle in an open notch of the head plate.
  * HOOK / STORY PROP: a walnut print frame (3 layers: back, maple U spacer, front with window) leaning back 8 deg
    beside the tripod: the buyer's own winning print (wallet size 64 x 89 mm, not included) slides in from the top.
  * BASE: stepped solid walnut 6.4 plinth + solid maple 6.4 tier. Buyer text on a walnut 6.4 nameplate leaning
    back on the plinth's front ledge: line 1 (name or club) 11 mm caps, line 2 (award) 9.5 mm caps, Fraunces Medium,
    engraved dark on walnut (never the brightest element).

Acrylic colours: smoke (lens glass, windows), amber (flash burst), gold mirror (lens ring, reflector, button) = 3.
GUARDRAIL: typed club and person names -> NEEDS_REVIEW (never rejected): deny_hit().
Ships ASSEMBLED (one piece, foam cradle). WORLD: X right, Y back (viewer at -Y), Z up, mm. Desk at z = 0.
Built new 12-26; frame / cross-slot helpers copied from kit_artist_easel_sculpture.py (not imported, not edited).
Solid-maple / solid-walnut / smoke / amber rates are set at runtime only (ESTIMATE, quote pending).
"""
import math
import os
import re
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

SLUG = "camera-tripod-sculpture"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
_KROOT = os.path.normcase(os.path.abspath(ROOT))
for _d in (os.path.join(ROOT, "05_3D_Models", SLUG), os.path.join(ROOT, "06_Production_Files", SLUG)):
    assert os.path.normcase(os.path.abspath(_d)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
for key, t, label, rate in [
        ("walnut_solid_6", 6.4, 'Solid black walnut 1/4" (6.4 mm), S2S, not ply', (14.0, 0.25, "walnut ply $10 + 40 %")),
        ("walnut_solid_3", 3.2, 'Solid black walnut 1/8" (3.2 mm), S2S, not ply', (11.0, 0.15, "walnut ply $8 + 40 %")),
        ("maple_solid_6", 6.4, 'Solid hard maple 1/4" (6.4 mm), S2S, not ply', (14.0, 0.25, "maple ply $10 + 40 %")),
        ("maple_solid_3", 3.2, 'Solid hard maple 1/8" (3.2 mm), S2S, not ply', (11.0, 0.15, "maple ply $8 + 40 %"))]:
    MATERIALS.setdefault(key, dict(t=t, label=label, render=key.split("_")[0], laser=True))
    costing.RATES.setdefault(key, ("Ponoko", rate[0], rate[1], f"ESTIMATE, quote pending (solid hardwood: "
                                                               f"{rate[2]}; set at runtime)", "estimate"))
for key, label in [("acrylic_smoke_3", "Cast acrylic, grey/smoke transparent 3 mm (Ponoko stock colour, "
                                       "through-tinted; never engraved)"),
                   ("acrylic_amber_3", "Cast acrylic, amber transparent 3 mm (Ponoko stock colour, through-tinted; "
                                       "never engraved)")]:
    MATERIALS.setdefault(key, dict(t=3.0, label=label, render="acrylic_clear", laser=True))
    costing.RATES.setdefault(key, ("Ponoko", 6.0, 0.15, "ESTIMATE, quote pending (COSTING.md coloured cast acrylic "
                                                        "3 mm; set at runtime)", "estimate"))
W6, W3, M6, M3 = "walnut_solid_6", "walnut_solid_3", "maple_solid_6", "maple_solid_3"
SM, AM, GM = "acrylic_smoke_3", "acrylic_amber_3", "acrylic_gold_3"   # 3 acrylic colours
t3, t6, tA = 3.2, 6.4, 3.0

# ------------------------------------------------------------------ personalization (defaults = sample order)
LINE1 = "ELENA MARSH"
LINE2 = "PHOTO OF THE YEAR 2026"
CAP1, CAP2 = 11.0, 9.5          # rule 14: every line >= 9.5 mm caps; line 1 leads
LINE_GAP = 6.0
TRACK = 0.2
FONT = "fraunces_medium"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
PRICE = 329                     # Step 0: lowest whole $ with >= 52 % at batch 10 (camera_tripod_sculpture_cost.py)

# GUARDRAIL: every typed club or person name goes to NEEDS_REVIEW (never rejected, never auto-accepted).
CLUB_WORDS = [r"\bCLUB\b", r"\bSOCIETY\b", r"\bGUILD\b", r"\bASSOCIATION\b", r"\bASSN\b", r"\bLEAGUE\b",
              r"\bPHOTOGRAPHIC\b", r"\bCAMERA\b", r"\bCOUNCIL\b", r"\bFEDERATION\b", r"\bPSA\b", r"\bNECCC\b",
              r"\bUNIVERSITY\b", r"\bCOLLEGE\b", r"\bACADEMY\b", r"\bINSTITUTE\b", r"\bSCHOOL\b", r"\bINC\b",
              r"\bLLC\b", r"\u2122", r"\u00ae", r"\u00a9", r"&"]
GENERIC_LINE2 = re.compile(r"^\s*((PHOTO|PHOTOGRAPHER|IMAGE|PRINT|PICTURE)\s+OF\s+THE\s+(YEAR|MONTH)|BEST\s+IN\s+SHOW|"
                           r"(FIRST|SECOND|THIRD)\s+PLACE|HONOU?RABLE\s+MENTION|JUDGES'?\s+CHOICE|PEOPLE'?S\s+CHOICE)"
                           r"(\s+(19|20)\d\d)?\s*$")


def deny_hit(text, field="line1"):
    """Reason the string must be reviewed, or None. Never a rejection: a hit means NEEDS_REVIEW.
    line1 is always a typed club or person name -> always reviewed (task rule)."""
    raw = (text or "").strip()
    if not raw:
        return None
    up = raw.upper()
    for p in CLUB_WORDS:
        if re.search(p, up):
            return "club / institution word " + p.replace("\\b", "") + " (check it is not a mark or logo name)"
    if field == "line1":
        return "typed club or person name (review before production)"
    return None if GENERIC_LINE2.match(up) else "non-standard award line (check for a club or brand name)"


def text_lines():
    return [(LINE1, CAP1), (LINE2, CAP2)]


# ------------------------------------------------------------------ vector / frame helpers (copied from the easel kit)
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

    def at(self, x, y, dz=0.0):
        return Fr(self.w(x, y, dz), self.u, self.v)

    def pose(self):
        u, v, n = self.u, self.v, self.n
        b = math.asin(max(-1.0, min(1.0, -u[2])))
        a = math.atan2(v[2], n[2])
        c = math.atan2(u[1], u[0])
        return Pose(tuple(self.o), (math.degrees(a), math.degrees(b), math.degrees(c)))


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
                g = qshape.intersection(ln)
                for seg in getattr(g, "geoms", [g]):
                    if seg.is_empty:
                        continue
                    for xy in seg.coords:
                        lx, ly, _ = pfr.loc(qfr.w(xy[0], xy[1], fq))
                        pts.append((lx, ly))
        for poly in G.polys(qshape):
            for xy in poly.exterior.coords:
                lx, ly, lz = pfr.loc(qfr.w(xy[0], xy[1], fq))
                if -1e-6 <= lz <= tp + 1e-6:
                    pts.append((lx, ly))
    if len(pts) < 3:
        return Polygon()
    return MultiPoint(pts).convex_hull.buffer(pad, join_style=2)


def smooth(g, r=1.0):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def rrect(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r).buffer(r, quad_segs=16)


def band(p0, p1, w0, w1):
    """Tapered strip from p0 (width w0) to p1 (width w1)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    return Polygon([(p0[0] + nx * w0 / 2, p0[1] + ny * w0 / 2), (p1[0] + nx * w1 / 2, p1[1] + ny * w1 / 2),
                    (p1[0] - nx * w1 / 2, p1[1] - ny * w1 / 2), (p0[0] - nx * w0 / 2, p0[1] - ny * w0 / 2)])


def knurl(r_root, r_tip, n, tooth_w, cx=0.0, cy=0.0, phase=0.0):
    """Knurled disc: root circle + n rounded teeth (every tooth and every root gap >= 2 mm)."""
    gap_root = 2 * math.pi * r_root / n - tooth_w
    assert tooth_w >= 2.4 and gap_root >= 2.2, f"knurl too fine: tooth {tooth_w}, root gap {gap_root:.2f}"
    teeth = []
    for k in range(n):
        a = phase + 2 * math.pi * k / n
        c, s = math.cos(a), math.sin(a)
        tooth = LineString([(cx + c * (r_root - 1.0), cy + s * (r_root - 1.0)),
                            (cx + c * (r_tip - tooth_w / 2), cy + s * (r_tip - tooth_w / 2))]).buffer(
            tooth_w / 2, quad_segs=8)
        teeth.append(tooth)
    return unary_union([Point(cx, cy).buffer(r_root, 96)] + teeth)


def disc(r, cx=0.0, cy=0.0):
    return Point(cx, cy).buffer(r, 96)


# ------------------------------------------------------------------ layout
Z_PL, Z_TIER = 0.0, t6          # walnut plinth 0..6.4, maple tier 6.4..12.8
FL = 2 * t6                     # floor of the hero (tier top)
XC, YC = -28.0, 22.0            # tripod axis
YAW = 10.0                      # the camera points 10 deg to the right of straight at the viewer
F_DIR = (math.sin(math.radians(YAW)), -math.cos(math.radians(YAW)), 0.0)      # lens direction
U_DIR = (math.cos(math.radians(YAW)), math.sin(math.radians(YAW)), 0.0)       # across the camera front, viewer's L->R
AZ_F = math.degrees(math.atan2(F_DIR[1], F_DIR[0]))                           # -80
LEG_AZ = [AZ_F + 60.0, AZ_F + 180.0, AZ_F - 60.0]                            # two front legs, one straight back

Z_HB = 118.0                    # head plate bottom
Z_HT = Z_HB + t6                # head plate top / pan disc bottom
Z_CAM = Z_HT + t6               # camera bottom
Z_SP = 40.0                     # spreader bottom
R_TOP, R_FOOT = 12.5, 58.0      # leg centreline radius at the head plate / at the floor
W_TOP, W_COL_U, W_LOW = 12.0, 10.0, 8.0
S_COL = 0.36                    # collar position along the leg (from the top)
COL_LEN = 16.0
R_COLUMN = 12.7 / 2             # 1/2 in brass tube centre column
HEAD_R, PAN_R = 21.0, 20.0
HANDLE_AZ = AZ_F + 180.0 + 40.0  # pan handle: back, 40 deg round toward the viewer's left

# camera (local x across the front from the axis, y up from the camera bottom, depth a along the lens axis)
BODY_W, BODY_H, SEAM = 124.0, 62.0, 40.0
A_BACK, A_C1, A_C2, A_FRONT, A_BAND = 0.0, t3, t3 + t6, t3 + 2 * t6, 2 * t3 + 2 * t6     # 0, 3.2, 9.6, 16.0, 19.2
BAND_T = t6                     # the maple top-plate band on the front skin (windows recessed 3.4 mm)
DEPTH = A_BAND                  # body skins 19.2 (the band adds 3.2 on the front face)
A_AXIS = DEPTH / 2              # the tripod axis passes the body's mid-depth
LENS = (4.0, 26.0)              # lens centre (camera local)
REWIND_X, SHUTTER_X, FLASH_X = -42.0, 38.0, -4.0
A_DIAL = (DEPTH + t6) / 2       # dials centred on the top surface's depth (0..25.6 with the band)

# print frame (story prop / hook)
PRINT_W, PRINT_H = 64.0, 89.0   # wallet print, portrait
PF_W, PF_H = 84.0, 110.0
PF_AT, PF_YAW, PF_LEAN = (56.0, 58.0), -15.0, 8.0

# nameplate
NP_LEAN = 28.0


def cam_frame():
    o = add((XC, YC, Z_CAM), mul(F_DIR, -A_AXIS))
    return Fr(o, U_DIR, (0, 0, 1))      # n = U x Z = F_DIR (forward)


def leg_frame(az):
    u = (math.cos(math.radians(az)), math.sin(math.radians(az)), 0.0)
    n = (u[1], -u[0], 0.0)
    return Fr(add((XC, YC, 0.0), mul(n, -t6 / 2)), u, (0, 0, 1))


def flat(z, x=0.0, y=0.0):
    return Fr((x, y, z), (1, 0, 0), (0, 1, 0))


# ------------------------------------------------------------------ tripod
def leg_axis():
    T, F = (R_TOP, Z_HB), (R_FOOT, FL)
    C = (T[0] + S_COL * (F[0] - T[0]), T[1] + S_COL * (F[1] - T[1]))
    return T, C, F


def leg_shape():
    T, C, F = leg_axis()
    dx, dy = F[0] - T[0], F[1] - T[1]
    L = math.hypot(dx, dy)
    e = (dx / L, dy / L)
    up = band((T[0] - e[0] * 12, T[1] - e[1] * 12), C, W_TOP, W_COL_U)
    low = band(C, (F[0] + e[0] * 12, F[1] + e[1] * 12), W_LOW, W_LOW)
    g = unary_union([up, low]).intersection(box(7.2, FL, 200, Z_HB))
    top_tab = box(10.0, Z_HB - 1.0, 16.0, Z_HT)
    foot_tab = box(F[0] - 3.5, Z_TIER + 0.3, F[0] + 3.5, FL + 1.0)      # blind: into the tier only
    g = unary_union([g, top_tab, foot_tab])
    g = g.buffer(-0.6, join_style=1).buffer(0.6, join_style=1)
    return g.simplify(0.02, preserve_topology=True)      # no micro-slivers at the section step (DXF ring check)


def leg_r_at(z):
    T, C, F = leg_axis()
    return T[0] + (z - T[1]) / (F[1] - T[1]) * (F[0] - T[0])


def collar_shape():
    T, C, F = leg_axis()
    dx, dy = F[0] - T[0], F[1] - T[1]
    L = math.hypot(dx, dy)
    e = (dx / L, dy / L)
    p0 = (C[0] - e[0] * COL_LEN / 2, C[1] - e[1] * COL_LEN / 2)
    p1 = (C[0] + e[0] * COL_LEN / 2, C[1] + e[1] * COL_LEN / 2)
    return band(p0, p1, W_COL_U + 4.0, W_COL_U + 4.0).buffer(-1.5).buffer(1.5, quad_segs=8)


def head_shape(leg_slots, handle_notch):
    g = disc(HEAD_R).difference(disc(R_COLUMN + SC / 2 + 0.1)).difference(unary_union(leg_slots))
    return g.difference(handle_notch)


def spreader_shape():
    arms = []
    for az in LEG_AZ:
        c, s = math.cos(math.radians(az)), math.sin(math.radians(az))
        r_end = leg_r_at(Z_SP + t3 / 2) + 11.0
        arms.append(LineString([(0, 0), (c * r_end, s * r_end)]).buffer(8.0, quad_segs=12))
    g = unary_union(arms + [disc(15.0)])
    g = smooth(g, 2.5).difference(disc(R_COLUMN + SC / 2 + 0.1))
    return g


def handle_frame():
    return leg_frame(HANDLE_AZ)


def handle_shape():
    """Pan handle in its radial plane (r, z): a tongue in the head plate's open notch, then a bar sloping down."""
    tongue = box(13.0, Z_HB, HEAD_R + 1.0, Z_HT)
    bar = band((HEAD_R - 2.0, Z_HB + t6 / 2), (88.0, Z_HB - 16.0), 7.0, 6.0)
    grip = band((62.0, Z_HB - 9.6), (90.0, Z_HB - 16.4), 9.5, 8.0)
    g = unary_union([tongue, bar, grip, Point(90.0, Z_HB - 16.4).buffer(4.0, 32)])
    return g.buffer(-0.6, join_style=1).buffer(0.6, join_style=1)


# ------------------------------------------------------------------ camera
def body_outline():
    # rangefinder's rounded ends: top corners R6, bigger R10 at the bottom corners
    bot =rrect(-BODY_W / 2, -20, BODY_W / 2, BODY_H, 6.0).intersection(box(-200, 20, 200, 200))
    g = unary_union([bot, rrect(-BODY_W / 2, 0, BODY_W / 2, 40, 10.0)])
    return g


def core_split(outline):
    lower = outline.intersection(box(-200, -1, 200, SEAM))
    upper = outline.intersection(box(-200, SEAM, 200, 200))
    return lower, upper


WIN_VF = (-40.0, 51.5, 16.0, 9.0)       # viewfinder window: centre x, y, w, h (camera local)
WIN_RF = (40.0, 51.5, 11.0, 8.0)        # rangefinder window


def band_shape(lens_r):
    g = rrect(-BODY_W / 2, SEAM + 1.0, BODY_W / 2, BODY_H, 6.0)
    g = unary_union([g.intersection(box(-200, SEAM + 1.0, 200, BODY_H - 8)),
                     rrect(-BODY_W / 2, SEAM - 20, BODY_W / 2, BODY_H, 6.0).intersection(box(-200, SEAM + 1, 200, 200))])
    g = g.difference(disc(lens_r + 1.5, *LENS))
    for (x, y, w, h) in (WIN_VF, WIN_RF):
        g = g.difference(rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 1.5))
    return largest(g)


def window_inlays():
    out = []
    for (x, y, w, h) in (WIN_VF, WIN_RF):
        out.append(rrect(x - w / 2 + SC, y - h / 2 + SC, x + w / 2 - SC, y + h / 2 - SC, 1.35))
    return unary_union(out)


R_MOUNT, R_FOCUS_ROOT, R_FOCUS_TIP, R_BARREL, R_GLASS_HOLE = 23.0, 20.5, 22.5, 19.0, 13.5


def lens_parts():
    """Camera-local (x, y) shapes of the lens discs and their depth a0 (along the lens axis)."""
    lx, ly = LENS
    return [
        ("lens_mount", W6, disc(R_MOUNT, lx, ly), A_BAND),
        ("lens_focus_ring", M6, knurl(R_FOCUS_ROOT, R_FOCUS_TIP, 24, 2.8, lx, ly), A_BAND + t6),
        ("lens_barrel", W6, disc(R_BARREL, lx, ly), A_BAND + 2 * t6),
        ("lens_ring_gold", GM, disc(R_BARREL, lx, ly).difference(disc(R_GLASS_HOLE, lx, ly)), A_BAND + 3 * t6),
        ("lens_glass_smoke", SM, disc(R_GLASS_HOLE - SC, lx, ly), A_BAND + 3 * t6),
    ]


# flash gun (camera local x, y; laminations along a)
FL_HEAD = (FLASH_X, BODY_H + 26.0)
FL_HEAD_R = 15.5
A_FLASH0 = A_DIAL - t6          # two walnut 6.4 laminations centred on the dial depth
R_REFL = 12.0
R_RING_IN, R_RING_OUT = R_REFL + SC + 0.15, 16.0


def flash_shape():
    hx, hy = FL_HEAD
    foot = rrect(hx - 9.0, BODY_H - 0.01, hx + 9.0, BODY_H + 4.5, 1.2)
    stem = box(hx - 5.5, BODY_H + 3.0, hx + 5.5, hy - 8.0)
    head = disc(FL_HEAD_R, hx, hy)
    return smooth(unary_union([foot, stem, head]), 0.8)


RAYS = [(-8, 24.0), (10, 33.0), (27, 27.0), (44, 38.0), (61, 30.0), (79, 41.0), (97, 31.0), (114, 36.0),
        (131, 26.0), (150, 34.0), (169, 23.0), (188, 29.0)]


def burst_shape():
    """Amber starburst round the reflector: ring + 12 tapered rays in 3+ lengths, round tips (>= 2.6 mm)."""
    hx, hy = FL_HEAD
    ring = disc(R_RING_OUT, hx, hy)
    rays = []
    for ang, L in RAYS:
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        r0, r1 = R_RING_OUT - 2.0, R_RING_OUT + L
        w0 = 5.6 if L > 30 else 4.8
        rays.append(band((hx + c * r0, hy + s * r0), (hx + c * r1, hy + s * r1), w0, 2.8))
        rays.append(Point(hx + c * r1, hy + s * r1).buffer(1.4, 24))
    g = unary_union([ring] + rays)
    g = g.buffer(0.8, join_style=1).buffer(-0.8, join_style=1)        # fillet the ray roots
    return g.difference(disc(R_RING_IN, hx, hy))


# ------------------------------------------------------------------ print frame (story prop / buyer's print pocket)
def print_frame_frame():
    p = math.radians(PF_YAW)
    u = (math.cos(p), math.sin(p), 0.0)
    n0 = (u[1], -u[0], 0.0)
    L = math.radians(PF_LEAN)
    v = (-n0[0] * math.sin(L), -n0[1] * math.sin(L), math.cos(L))
    return Fr((PF_AT[0], PF_AT[1], FL), u, v)


def pf_shapes():
    """Back, U spacer (open at the top: the print slides in from above), front with window. Local x centred."""
    outer = rrect(-PF_W / 2, 0, PF_W / 2, PF_H, 5.0)
    px0, py0 = -PRINT_W / 2 - 0.75, 9.0
    pocket = box(px0, py0, -px0, PF_H + 5)
    spacer = outer.difference(pocket)
    win = rrect(-PRINT_W / 2 + 4.0, py0 + 4.0, PRINT_W / 2 - 4.0, py0 + PRINT_H - 4.0, 2.0)
    front = outer.difference(win)
    tl = t6 / math.cos(math.radians(PF_LEAN)) - 0.3        # blind: into the tier only
    tabs = unary_union([box(x - 6.0, -tl, x + 6.0, 0.01) for x in (-24.0, 24.0)])
    return unary_union([outer, tabs]), unary_union([spacer, tabs]), unary_union([front, tabs]), (px0, py0)


# ------------------------------------------------------------------ base + nameplate
def np_frame(y_back_bottom, x_mid=0.0):
    L = math.radians(NP_LEAN)
    v = (0.0, math.sin(L), math.cos(L))
    return Fr((x_mid, y_back_bottom, Z_TIER), (1, 0, 0), v)


def nameplate_text():
    t1 = G.text(LINE1, FONT, CAP1, 0.0, 0.0, "center", TRACK)
    t2 = G.text(LINE2, FONT, CAP2, 0.0, 0.0, "center", TRACK)
    return t1, t2


def nameplate_shape():
    t1, t2 = nameplate_text()
    w = max(t1.bounds[2] - t1.bounds[0], t2.bounds[2] - t2.bounds[0])
    W = w + 2 * 9.0
    mb, mt = 7.0, 7.0
    H = mb + CAP2 + LINE_GAP + CAP1 + mt
    plate = rrect(-W / 2, 0, W / 2, H, 3.0)
    txt = unary_union([affinity.translate(t2, 0, mb), affinity.translate(t1, 0, mb + CAP2 + LINE_GAP)])
    tl = t6 / math.cos(math.radians(NP_LEAN)) - 0.3
    tabs = unary_union([box(x - 9.0, -tl, x + 9.0, 0.01) for x in (-W / 2 + 26.0, W / 2 - 26.0)])
    return unary_union([plate, tabs]), txt, dict(W=round(W, 1), H=round(H, 1), text_w=round(w, 1))


# ------------------------------------------------------------------ build
def build():
    parts, comps, info = [], [], {}
    CF = cam_frame()
    floor_pl, floor_t = flat(Z_PL), flat(Z_TIER)

    # ---- tripod
    leg = leg_shape()
    LF = [leg_frame(az) for az in LEG_AZ]
    head_fr, sp_fr, pan_fr = flat(Z_HB, XC, YC), flat(Z_SP, XC, YC), flat(Z_HT, XC, YC)
    hf = handle_frame()
    hshape = handle_shape()
    # only the top TAB passes the head plate (the leg's top edge just meets its underside)
    leg_slots_head = [cross_slot(leg.intersection(box(0, Z_HB + 0.05, 30, Z_HT + 2)), f, t6, head_fr, t6) for f in LF]
    notch = cross_slot(hshape.intersection(box(0, Z_HB - 1, HEAD_R + 2, Z_HT + 1)), hf, t6, head_fr, t6)
    notch = unary_union([notch, cross_slot(hshape.intersection(box(13.0, Z_HB, 60, Z_HT)), hf, t6, head_fr, t6)])
    head = head_shape(leg_slots_head, notch)
    assert len(G.polys(head)) == 1, "head plate split"
    sp = spreader_shape()
    sp_slots = [cross_slot(leg.intersection(box(0, Z_SP - 12, 200, Z_SP + 15)), f, t6, sp_fr, t3) for f in LF]
    sp = sp.difference(unary_union(sp_slots))
    assert len(G.polys(sp)) == 1 and len(sp.interiors) == 4, "spreader: 3 closed leg slots + column hole"
    info["spreader_slots"] = [tuple(round(c, 1) for c in s.bounds) for s in sp_slots]
    pan = disc(PAN_R)
    col = collar_shape()
    comps.append(Component("brass_centre_column", "cyl", (R_COLUMN, Z_HT - (Z_SP - 22.0)), "brass",
                           [Pose((XC, YC, Z_SP - 22.0), (0, 0, 0))],
                           note="1/2 in polished brass tube, centre column through the spreader and the head plate "
                                "(epoxied); its top is flush with the head plate."))
    info["leg_r_spreader"] = round(leg_r_at(Z_SP + t3 / 2), 1)

    # ---- camera body
    outline = body_outline()
    lower, upper = core_split(outline)
    lens = lens_parts()
    bnd = band_shape(R_MOUNT)
    inl = window_inlays()

    # ---- top dials (horizontal, world-aligned discs at the top surface)
    top_z = Z_CAM + BODY_H
    def dial_fr(x, z):
        X = CF.w(x, BODY_H, A_DIAL)
        return Fr((X[0], X[1], z), (1, 0, 0), (0, 1, 0))
    rew_fr, sh_fr = dial_fr(REWIND_X, top_z), dial_fr(SHUTTER_X, top_z)
    rew_knurl = knurl(7.0, 9.0, 9, 2.6)
    sh_knurl = knurl(8.0, 10.0, 10, 2.6)

    # ---- flash
    fl = flash_shape()
    burst = burst_shape()
    hx, hy = FL_HEAD
    refl = disc(R_REFL, hx, hy)
    a_fl_front = A_FLASH0 + 2 * t6
    info["burst_bounds"] = tuple(round(c, 1) for c in burst.bounds)
    info["burst_glue_on_head_mm2"] = round(burst.intersection(disc(FL_HEAD_R, hx, hy)).area, 0)
    assert info["burst_glue_on_head_mm2"] >= 150, "amber burst glue landing on the flash head too small"

    # ---- print frame
    PF = print_frame_frame()
    pf_back, pf_sp, pf_front, (px0, py0) = pf_shapes()
    comps.append(Component("customer_print", "photo", (PRINT_W, PRINT_H), "photo",
                           [PF.at(-PRINT_W / 2, py0, t3 + 0.2).pose()],
                           note="DISPLAY PROP: the buyer's own wallet print (64 x 89 mm), not included."))

    # ---- base: feet + frame tabs -> tier & plinth
    tabs = [(leg.intersection(box(0, -5, 200, FL + 0.5)), f, t6) for f in LF]
    for shp, a0 in ((pf_back, 0.0), (pf_sp, t3), (pf_front, 2 * t3)):
        tabs.append((shp.intersection(box(-200, -50, 200, 0.0)), PF.off(a0), t3))
    tier_slots = [cross_slot(q1, f, t, floor_t, t6) for q, f, t in tabs for q1 in G.polys(q)]   # one slot per tab
    # stage footprint = tier slots + the print frame's shadow + the camera's shadow, then a margin
    pts = []
    for s in tier_slots:
        pts += list(s.exterior.coords)
    for (x, y) in ((-PF_W / 2, 0), (PF_W / 2, 0)):
        for a in (0.0, 3 * t3):
            X = PF.w(x, y, a)
            pts.append((X[0], X[1]))
    hull = MultiPoint(pts).convex_hull
    x0, y0, x1, y1 = hull.bounds
    tier = rrect(x0 - 12.0, y0 - 26.0, x1 + 10.0, y1 + 10.0, 14.0)
    tx0, ty0, tx1, ty1 = tier.bounds
    npl, txt, ninfo = nameplate_shape()
    # nameplate leans back; its back face touches the tier's front edge at the tier top
    y_bb = ty0 - t6 * math.tan(math.radians(NP_LEAN)) - 0.2
    x_mid = (tx0 + tx1) / 2
    NF = np_frame(y_bb, x_mid)
    np_front_y = NF.w(0, 0, t6)[1]
    LEDGE = (ty0 - np_front_y) + 9.0
    plinth = rrect(min(tx0, x_mid - ninfo["W"] / 2) - 9.0, ty0 - LEDGE, max(tx1, x_mid + ninfo["W"] / 2) + 9.0, ty1 + 9.0, 16.0)
    np_slots = unary_union([cross_slot(q1, NF, t6, floor_pl, t6)
                            for q1 in G.polys(npl.intersection(box(-300, -50, 300, 0.0)))])
    tier = tier.difference(unary_union(tier_slots))
    plinth = plinth.difference(np_slots)
    info["tier_bounds"] = tuple(round(c, 1) for c in tier.bounds)
    info["plinth_bounds"] = tuple(round(c, 1) for c in plinth.bounds)
    info["nameplate"] = ninfo
    # rule 30: the nearest standing layer (a leg foot) at least 15 mm behind the nameplate's top edge
    np_top = NF.w(0, ninfo["H"], t6)
    feet_y = [s.bounds[1] for s in tier_slots[:3]]
    feet_x = [((s.bounds[0] + s.bounds[2]) / 2) for s in tier_slots[:3]]
    gaps = [fy - np_top[1] for fy, fx in zip(feet_y, feet_x) if abs(fx - x_mid) <= ninfo["W"] / 2 + 10]
    info["text_top_to_nearest_foot_mm"] = round(min(gaps), 1) if gaps else None
    assert not gaps or min(gaps) >= 15.0, f"leg foot only {min(gaps):.1f} mm behind the nameplate top"
    info["text_top_z"] = round(np_top[2], 1)

    # ---- clash checks (camera vs tripod head / frame / handle)
    cam_bot = Z_CAM
    assert cam_bot - (Z_HT) >= t6 - 1e-6
    lens_bottom = Z_CAM + LENS[1] - R_FOCUS_TIP
    info["lens_bottom_above_pan_mm"] = round(lens_bottom - Z_HT - t6, 1)
    assert lens_bottom > Z_HT + t6 + 1.0, "lens touches the pan disc"
    pf_top = PF.w(0, PF_H, 0)[2]
    info["frame_top_z"] = round(pf_top, 1)
    body_right = CF.w(BODY_W / 2, 0, 0)
    info["camera_right_end_xy"] = (round(body_right[0], 1), round(body_right[1], 1))

    # ---- parts
    parts += [
        Part("base_plinth", W6, plinth, poses=[floor_pl.pose()],
             note="Solid walnut plinth 6.4 (lower step): solid under the tier (it closes the tier's blind sockets); "
                  "two slots for the nameplate tabs on its front ledge."),
        Part("base_tier", M6, tier, poses=[floor_t.pose()],
             note="Solid maple tier 6.4 (upper step), glued on the plinth: sockets (through the tier, closed by the "
                  "plinth) for the three leg feet and the print-frame tabs."),
        Part("nameplate", W6, npl, engrave=txt, poses=[NF.pose()],
             note=f"Solid walnut nameplate 6.4, leaning back {NP_LEAN:.0f} deg against the tier's front edge, two "
                  f"tabs in the plinth. Engraved dark: '{LINE1}' ({CAP1} mm caps) over '{LINE2}' ({CAP2} mm caps), "
                  f"Fraunces Medium."),
        Part("tripod_leg", M6, leg, poses=[f.pose() for f in LF],
             note="Solid maple tripod leg (x3, radial planes 120 deg apart): tapered upper section 12 -> 10 mm, "
                  "slender lower section 8 mm; top tab in the head plate, passes the spreader slot, foot tab in its "
                  "tier socket."),
        Part("leg_collar", W3, col, poses=[f.off(-t3).pose() for f in LF] + [f.off(t6).pose() for f in LF],
             note="Solid walnut leg-lock collar (x6), glued on both faces of each leg over the section change."),
        Part("spreader", W3, sp, poses=[sp_fr.pose()],
             note="Solid walnut Y-spreader: three closed slots the legs pass through, centre hole for the brass "
                  "column."),
        Part("head_plate", W6, head, poses=[head_fr.pose()],
             note="Solid walnut tripod head plate: three slots take the leg top tabs, an open notch takes the pan "
                  "handle's tongue, centre hole for the brass column."),
        Part("pan_disc", M6, pan, poses=[pan_fr.pose()],
             note="Solid maple pan disc glued on the head plate (covers the tab ends); the camera is glued on it."),
        Part("pan_handle", W6, hshape, poses=[hf.pose()],
             note="Solid walnut pan handle: tongue in the head plate's open notch, bar sloping down and back."),
        Part("body_back", W3, outline, poses=[CF.off(A_BACK).pose()],
             note="Camera body, back skin (solid walnut 3.2), full outline."),
        Part("body_core_lower", W6, lower, poses=[CF.off(A_C1).pose(), CF.off(A_C2).pose()],
             note="Camera body cores (x2), lower body in solid walnut 6.4 (the dark leatherette)."),
        Part("body_core_top", M6, upper, poses=[CF.off(A_C1).pose(), CF.off(A_C2).pose()],
             note="Camera body cores (x2), top plate in solid maple 6.4 (butt seam at 40 mm; both faces glued to the "
                  "walnut skins)."),
        Part("body_front", W3, outline, poses=[CF.off(A_FRONT).pose()],
             note="Camera body, front skin (solid walnut 3.2), full outline."),
        Part("top_band", M6, bnd, poses=[CF.off(A_BAND).pose()],
             note="Solid maple 6.4 top-plate band on the front face, cut round the lens mount; two window openings."),
        Part("windows_smoke", SM, inl, poses=[CF.off(A_BAND).pose()],
             note="Viewfinder and rangefinder windows: smoke acrylic, inlaid in the band openings on the walnut skin."),
    ]
    for nm, mat, shp, a0 in lens:
        parts.append(Part(nm, mat, shp, poses=[CF.off(a0).pose()],
                          note={"lens_mount": "Lens mount disc, solid walnut 6.4.",
                                "lens_focus_ring": "Knurled focus ring, solid maple 6.4 (24 teeth, 2.8 mm).",
                                "lens_barrel": "Lens barrel disc, solid walnut 6.4.",
                                "lens_ring_gold": "Gold-mirror lens ring (the metal-look trim), acrylic side out.",
                                "lens_glass_smoke": "Front glass: smoke acrylic disc inlaid in the gold ring."}[nm]))
    parts += [
        Part("rewind_knob", W6, rew_knurl, poses=[rew_fr.pose()],
             note="Knurled rewind knob, solid walnut 6.4, glued on the top plate."),
        Part("rewind_cap", M6, disc(5.5), poses=[rew_fr.off(t6).pose()],
             note="Rewind knob cap, solid maple 6.4."),
        Part("shutter_dial_knurl", W3, sh_knurl, poses=[sh_fr.pose()],
             note="Knurled shutter-speed dial skirt, solid walnut 3.2."),
        Part("shutter_dial", M6, disc(8.0), poses=[sh_fr.off(t3).pose()],
             note="Shutter-speed dial, solid maple 6.4."),
        Part("shutter_button_gold", GM, disc(3.6), poses=[sh_fr.off(t3 + t6).pose()],
             note="Gold-mirror shutter button."),
        Part("flash_body", W6, fl, poses=[CF.off(A_FLASH0).pose(), CF.off(A_FLASH0 + t6).pose()],
             note="Flash gun (x2 laminations), solid walnut 6.4: hot-shoe foot, stem, round head."),
        Part("flash_reflector_gold", GM, refl, poses=[CF.off(a_fl_front).pose()],
             note="Gold-mirror flash reflector, centred in the amber burst."),
        Part("flash_burst_amber", AM, burst, poses=[CF.off(a_fl_front).pose()],
             note="Amber cast-acrylic starburst (the element): ring round the reflector + 12 rays, glued on the "
                  "flash head; never engraved."),
        Part("frame_back", W3, pf_back, poses=[PF.pose()],
             note="Print frame back, solid walnut 3.2, two tabs in the tier sockets."),
        Part("frame_spacer", W3, pf_sp, poses=[PF.off(t3).pose()],
             note="Print frame U spacer, solid walnut 3.2: the pocket, open at the top (the print slides in from "
                  "above)."),
        Part("frame_front", W3, pf_front, poses=[PF.off(2 * t3).pose()],
             note="Print frame front, solid walnut 3.2, with the 56 x 81 mm window."),
    ]
    info["top_z"] = round(CF.w(FL_HEAD[0], FL_HEAD[1] + R_RING_OUT + max(L for _, L in RAYS), 0)[2], 1)
    info["camera_top_z"] = round(top_z, 1)
    return parts, comps, info


ASSEMBLY = [   # workshop (ships assembled); wood glue unless noted; CA = acrylic-safe CA
    "Base: glue the maple tier on the walnut plinth, slots aligned with two spare tabs (clamp 20 min).",
    "Camera body: glue the two walnut lower cores and the two maple top cores between the walnut back and front "
    "skins, the seam at 40 mm, edges flush (clamp 20 min). Glue the maple band on the front face; CA the two smoke "
    "windows into its openings.",
    "Lens: glue mount, focus ring and barrel concentric on the front skin (centring pin through a scrap jig); CA the "
    "gold ring on the barrel and the smoke glass inside it.",
    "Top: glue the rewind knob + cap and the shutter dial skirt + dial; CA the gold shutter button. Glue the two flash "
    "laminations on the hot-shoe mark; CA the gold reflector and the amber burst on the flash head.",
    "Tripod: slide the spreader up over the three legs' feet to the slots; set the leg top tabs in the head plate; "
    "push the brass column through spreader and head plate; epoxy. Push the pan handle's tongue into the head plate's "
    "notch; glue. Glue the pan disc on the head plate. Glue the six collars on the legs.",
    "Stand the tripod: push the three foot tabs into the tier sockets (0.3 mm short of the plinth); glue.",
    "Camera: glue the camera on the pan disc, lens square to the front-leg bisector (jig).",
    "Print frame: glue back, spacer and front (tabs aligned); push the tabs into the tier sockets leaning back "
    "8 deg in the jig; glue.",
    "Nameplate: push its tabs into the plinth slots, its back against the tier's front edge; glue.",
    "Four felt pads under the plinth. Check, dust, foam-pack (one piece). The buyer slides in their own print.",
]

EXTRAS_COST = 9.30
EXTRAS = (EXTRAS_COST, "1/2 in brass tube ~120 mm cut and polished (~$1.30), wood glue + acrylic-safe CA + 5-minute "
                       "epoxy (~$1.40), 4 felt pads (~$0.40), 250 x 200 x 300 box with foam cradle for the assembled "
                       "piece (~$5.30), care / print-size card (~$0.30), misc (~$0.60) (ESTIMATE)")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


@product
def camera_tripod_sculpture():
    parts, comps, info = build()
    n_pieces = sum(len(G.polys(p.shape)) * p.qty for p in parts)
    summary = ("Camera Club Award: a generic vintage rangefinder camera in laminated walnut and solid maple, firing its "
               "flash (gold-mirror reflector in an amber acrylic starburst), with a smoke-acrylic lens in a gold ring, "
               "on a slot-together three-leg maple tripod with a walnut head, spreader, pan handle and brass centre "
               "column. Beside it a walnut frame holds the winner's own print. Stepped walnut and maple base; "
               "walnut nameplate engraved with the name and award line.")
    return Product(
        SLUG, "Camera Club Award", PRICE or 1, "awards", summary, parts, components=comps, camera="front_3q",
        priority=2,
        hardware=["1 x 1/2 in polished brass tube, ~95 mm (tripod centre column)",
                  "Wood glue, acrylic-safe CA, 5-minute epoxy; 4 felt pads"],
        assembly=ASSEMBLY,
        sample_text=f"{LINE1} / {LINE2}",
        personalization="Line 1 (name or club, 11 mm caps) and line 2 (award, 9.5 mm caps). Typed club and person "
                        "names go to NEEDS_REVIEW. The print is the buyer's own (wallet 64 x 89 mm).",
        process_notes=f"{len(parts)} distinct parts, {n_pieces} pieces. Price set at Step 0 "
                      f"(camera_tripod_sculpture_cost.py).")


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(len(G.polys(p.shape)) * p.qty for p in parts), "pieces")
    for p in parts:
        b = p.shape.bounds
        print(f"  {p.name:22} {p.material:16} x{p.qty:<2} {b[2] - b[0]:6.1f} x {b[3] - b[1]:6.1f}  "
              f"polys {len(G.polys(p.shape))}")
    for k, v in info.items():
        print(" ", k, v)
