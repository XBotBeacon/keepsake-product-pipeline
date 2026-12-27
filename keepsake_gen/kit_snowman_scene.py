"""snowman-scene (Christmas scenes, product 3 of christmas_scenes_BRIEFS.md; replaces snowman-figure, which is NOT
touched): a fully sliced 3D snowman TIPPING HIS TOP HAT to the viewer, his striped scarf streaming in the wind, a
cardinal perched on his other arm and the family's slatted sled leaning against him, in front of two snow-capped
pines and a frosted snowfall panel, on a stepped walnut/maple base with snow drifts and a brushed-gold name band.

Round 2 (09_Ideabook/briefs/snowman_r2_fixes.md): whole scene at 80 % (slices stay 3 mm); pebble coals in vertical
planes seated in pockets; an X-section carrot; swan-neck sled runners with a cord and real slat gaps; frosted
snowfall panel with cut-through flakes; the slices keyed on a 1/4 in D-profile shaft; the hat brim rests on the head
and is gripped by the mitten; 5.5 mm cardinal mortise; fringe fingers >= 3 mm; twigs >= 4 mm; no solvent on slices.

WORLD: X right, Y back (viewer at -Y), Z up, mm. Desk at z = 0.

Why sliced, not cross-slot discs (the brief's risk list): crossed 3 mm discs with 45-degree fins read as a flat-pack
toy, and maple snowballs read as wood. Here the body is a real volume: horizontal slices of WHITE cast
acrylic (white right through, so every stepped edge is white too), threaded on one hidden D-profile shaft (keyed,
cannot turn), like the game-ball trophy's sliced ball. Everything that touches the body keys into it:
  * the red / green / red scarf wrap IS three slices of the stack (through-coloured knit stripes); the two flying
    tails (red-green-red laminations, stripes cut through the red) plug into a notch at the knot;
  * coal eyes, smile and buttons are black acrylic pebbles standing in vertical planes, each seated in a pocket cut
    across 2-3 slices;
  * the carrot nose is an X-section (one orange blade + a second blade in two halves glued square across it), its root
    in a socket across four head slices;
  * the stick arms (walnut 6.4) tab into rectangular notches across four middle slices;
  * the raised right mitten grips the hat brim in a slot and the brim's far edge rests on the head: the hat (stacked
    walnut discs + red band slices + holly) is lifted and tilted 22 degrees: the "tipping his hat" moment.
Buildability: every colour is a through-coloured stock (walnut, maple, white / frosted / red / green / orange /
black cast acrylic, gold-mirror acrylic, anodised brushed-gold aluminium band) or engraving. No paint, no print.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402  (READ ONLY: rates below are added at runtime in this process only)
import geom as G  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "snowman-scene"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
MODEL_DIR = os.path.join(ROOT, "05_3D_Models", SLUG)
SC = SLOT_CLEARANCE
S = 0.75                          # round-3 scene scale (sheet thicknesses and minimum features are NOT scaled)

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
_COL = ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm; set at runtime)", "ponoko")
for key, label, render in [
        ("acrylic_red_3", "Cast acrylic, red 3 mm (through-coloured stock)", "red_photo"),
        ("acrylic_green_3", "Cast acrylic, green 3 mm (through-coloured stock)", "paint_green_photo"),
        ("acrylic_orange_3", "Cast acrylic, orange 3 mm (through-coloured stock)", "orange_photo"),
        ("acrylic_black_3", "Cast acrylic, black 3 mm (through-coloured stock)", "black_metal"),
        ("acrylic_frost_3", "Cast acrylic, frosted clear 3 mm (matte both sides, stock)", "acrylic_frost")]:
    MATERIALS.setdefault(key, dict(t=3.0, label=label, render=render, laser=True))
    costing.RATES.setdefault(key, _COL)

W6, W3, M6, M3 = "walnut_6", "walnut_3", "maple_6", "maple_3"
SN, FR, RD, GR, OR, BK, GD = ("acrylic_white_3", "acrylic_frost_3", "acrylic_red_3", "acrylic_green_3",
                              "acrylic_orange_3", "acrylic_black_3", "acrylic_gold_3")
BAND = "anod_gold_0_5"
tA, tW3, tW6 = 3.0, 3.2, 6.4

# ------------------------------------------------------------------ personalisation (defaults = sample order)
FAMILY = "Miller"                 # sled centre slat (script) and the band
YEAR = "2026"
BAND_FMT = "THE {F} FAMILY \u00b7 CHRISTMAS {Y}"
FONT_SCRIPT = "script_neon"       # Yellowtail (bundled, OFL)
FONT_BAND = "fraunces_medium"
G.FONTS.setdefault(FONT_BAND, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
FONT_NUM = "engrave_sans"
SLED_CAP = 6.6                    # script cap on the centre slat (fits the 10.4 mm slat)
BAND_CAP = 5.5
PRICE = 429                       # snowman_scene_cost.py, finish pass (lowest whole $ at >= 52 % at batch 10)

# ------------------------------------------------------------------ rotation library (Blender XYZ euler; as game-ball)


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
    Mf = euler_m(frame_rot)
    loc = tuple(frame_loc[i] + mv(Mf, pose.loc)[i] for i in range(3))
    return Pose(loc, m_euler(mm3(Mf, euler_m(pose.rot))))


def vadd(a, b):
    return tuple(a[i] + b[i] for i in range(3))


def vmul(a, k):
    return tuple(c * k for c in a)


def vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def cols(a, b, c):
    """3x3 matrix with columns a, b, c."""
    return [[a[i], b[i], c[i]] for i in range(3)]


# ------------------------------------------------------------------ 2D helpers
def cap(p0, r0, p1, r1, res=32):
    return unary_union([Point(p0).buffer(r0, res), Point(p1).buffer(r1, res)]).convex_hull


def chain(pts):
    return unary_union([cap(pts[i][:2], pts[i][2], pts[i + 1][:2], pts[i + 1][2]) for i in range(len(pts) - 1)])


def ell(c, rx, ry, ang=0.0, res=40):
    return affinity.rotate(affinity.scale(Point(c).buffer(1, res), rx, ry), ang, origin=c)


def rr(g, r):
    return g.buffer(-r, join_style="round").buffer(r, join_style="round")


def close(g, r):
    return g.buffer(r, join_style="round").buffer(-r, join_style="round")


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def clean(g, r=1.0, min_area=4.0):
    g = g.buffer(-r, join_style="round").buffer(r, join_style="round")
    ps = [p for p in G.polys(g) if p.area >= min_area]
    return unary_union(ps) if ps else Polygon()


XZ = (90.0, 0.0, 0.0)


def xz(y_front, t):
    """XZ-plane part drawn in world (x, z); occupies y in [y_front, y_front + t]."""
    return Pose((0.0, y_front + t, 0.0), XZ)


def flat(z0, x=0.0, y=0.0):
    return Pose((x, y, z0))


def vplane(P0, phi, t0):
    """Vertical-plane part: local x along (cos phi, sin phi), local y = world z, thickness along
    n = (sin phi, -cos phi); occupies t in [t0, t0 + thickness] from the plane through P0 (shape z absolute)."""
    n = (math.sin(math.radians(phi)), -math.cos(math.radians(phi)))
    return Pose((P0[0] + t0 * n[0], P0[1] + t0 * n[1], 0.0), (90.0, 0.0, phi))


def az(deg):
    return (math.cos(math.radians(deg)), math.sin(math.radians(deg)))


# ================================================================== BASE GEOMETRY
PL = (-109.0, 109.0, -62.0, 62.0)          # walnut plinth (two identical 6.4 layers), 218 x 124
PL_R = 11.0
DK_IN = 6.0                                # maple deck inset (the step)
Z_W2, Z_DECK = tW6, 2 * tW6
Z_DTOP = Z_DECK + tW6                      # deck top 19.2
Z_D1 = Z_DTOP                              # lower white drift layer
Z_D2 = Z_D1 + tA                           # upper white drift layer
Z_SNOW = Z_D2 + tA                         # 25.2: the snowman stands here
ROD_D = 6.35                               # 1/4 in D-profile shaft (one 0.6 mm flat): keys every slice
ROD_HOLE = 6.55
ROD_FLAT = 0.6

# ================================================================== BODY (sliced snowman)
PITCH = tA
SX, SY = 8.0 * S, -8.0 * S
RB, RM, RH = 46.0 * S, 35.0 * S, 27.0 * S
CUT_B, OV_BM, OV_MH = 6.0 * S, 9.0 * S, 7.0 * S
ZB = Z_SNOW - CUT_B + RB
ZM = ZB + RB - OV_BM + RM
ZH = ZM + RM - OV_MH + RH
BALLS = [(SX, SY, ZB, RB), (SX + 2.0 * S, SY, ZM, RM), (SX + 4.0 * S, SY, ZH, RH)]
ROD_XY = (SX + 2.0 * S, SY)
ROD_TOP = ZH + 3.0
FACE_AZ = -108.0                           # the face looks at the camera (front-left)
Z_NECK = ZM + RM - OV_MH / 2


def zlo(k):
    return Z_SNOW + k * PITCH


N_SLICES = int(math.floor((ZH + RH - 1.0 - Z_SNOW) / PITCH)) + 1
K_WRAP0 = int(round((Z_NECK - 4.5 - Z_SNOW) / PITCH))
WRAP_K = {K_WRAP0: RD, K_WRAP0 + 1: GR, K_WRAP0 + 2: RD}
WRAP_C = (SX + 3.0 * S, SY)
KNOT_AZ = -150.0
TAIL_PHI = 158.0                         # tails stream left and back; their faces square to the camera


def circles(k):
    zm_ = zlo(k) + PITCH / 2
    out = []
    for i, (cx, cy, cz, R) in enumerate(BALLS):
        d = zm_ - cz
        if abs(d) < R:
            r = math.sqrt(R * R - d * d)
            if r >= 3.0:
                out.append((i, cx, cy, r))
    return out


def r_of(k, ball):
    for i, cx, cy, r in circles(k):
        if i == ball:
            return cx, cy, r
    return None


def k_at(z):
    return int(math.floor((z - Z_SNOW) / PITCH))


def wrap_outline(k):
    rmax = max(r for _, _, _, r in circles(k))
    base = max(rmax, 14.0) + 5.2
    pts = []
    for i in range(180):
        t = 2 * math.pi * i / 180
        rr_ = base + 0.9 * math.sin(7 * t + 1.7 * (k - K_WRAP0)) + 0.5 * math.sin(13 * t + 0.4)
        pts.append((WRAP_C[0] + rr_ * math.cos(t), WRAP_C[1] + rr_ * math.sin(t)))
    knot = Point(WRAP_C[0] + (base + 2.4) * az(KNOT_AZ)[0], WRAP_C[1] + (base + 2.4) * az(KNOT_AZ)[1]).buffer(7.0, 48)
    return unary_union([Polygon(pts), knot]), base


def knot_point():
    _, base = wrap_outline(K_WRAP0 + 1)
    return (WRAP_C[0] + (base + 5.0) * az(KNOT_AZ)[0], WRAP_C[1] + (base + 5.0) * az(KNOT_AZ)[1])


def d_hole():
    """D-profile hole for the keyed shaft (flat towards +x)."""
    c = Point(ROD_XY).buffer(ROD_HOLE / 2, 40)
    return c.difference(box(ROD_XY[0] + ROD_HOLE / 2 - ROD_FLAT + SC / 2, -1e3, 1e3, 1e3))


# ------------------------------------------------------------------ face: pebble coals in vertical planes
def pebble_shape(w, h, seed):
    rnd = random.Random(seed)
    pts = []
    p3, p2 = rnd.uniform(0, 6), rnd.uniform(0, 6)              # phases drawn once: a smooth organic pebble
    for i in range(144):                                         # finish pass: fine outline (no facets at 3x zoom)
        t = 2 * math.pi * i / 144
        k = 1.0 + 0.05 * math.sin(2 * t + p2) + 0.04 * math.sin(3 * t + p3)
        pts.append((w / 2 * k * math.cos(t), h / 2 * k * math.sin(t)))
    return Polygon(pts).buffer(-0.6, quad_segs=32).buffer(0.6, quad_segs=32)


PLUG_IN = 0.65                  # round-3: the visible cap is 0.65 mm larger all round than its plug / pocket


def pebble(ball, azd, zc, w, h, seed, inset=PLUG_IN):
    """A black pebble coal in the vertical plane at azimuth azd, made of two laminated black pieces:
    a CAP (the visible pebble) whose back sits on the snow at the largest slice radius it spans, and a PLUG behind it:
    a rectangle exactly one slice tall whose corners stay inside the cap inset by `inset`, seated in a pocket cut in
    that one slice. The
    pebble's height is snapped (< 1.5 mm) so the plug band is centred on it: the pocket is filled top to bottom (no
    open slot above or below) and the cap overlaps the pocket's sides by inset - SC/2.
    Returns (cap shape (s, z), cap pose, plug shape, plug pose, {k: [notch]}, snapped zc)."""
    n = 1                                        # one slice: the plug's corners stay inside the cap
    k0 = int(round((zc - n * PITCH / 2 - Z_SNOW) / PITCH))
    zc = zlo(k0) + n * PITCH / 2
    cx, cy, _ = r_of(k0, ball)
    rs = [r_of(kk, ball)[2] for kk in range(k_at(zc - h / 2), k_at(zc + h / 2) + 1) if r_of(kk, ball)]
    rc = max(rs) + 0.1
    u = az(azd)
    phi = azd + 90.0
    hdir = az(phi)
    cap = affinity.translate(pebble_shape(w, h, seed), 0.0, zc)
    # the pocket opening (notch width x slice height) must lie inside the cap with `inset` to spare at its corners
    cw = min((lambda g: g.bounds[2] - g.bounds[0])(cap.intersection(LineString([(-99, zz), (99, zz)])))
             for zz in (zlo(k0), zlo(k0 + n)))
    wp = cw - 2 * inset - SC
    assert wp >= 2.2, (w, h, wp)
    plug = rr(box(-wp / 2, zlo(k0) + 0.1, wp / 2, zlo(k0 + n) - 0.1), 0.3)
    rp = rc - tA
    notches = {}
    b0, b1 = -wp / 2 - SC / 2, wp / 2 + SC / 2
    a = (cx + (rp - SC / 2) * u[0], cy + (rp - SC / 2) * u[1])
    q = Polygon([(a[0] + s_ * hdir[0] + d * u[0], a[1] + s_ * hdir[1] + d * u[1]) for s_, d in
                 ((b0, 0.0), (b1, 0.0), (b1, 20.0), (b0, 20.0))])
    for kk in range(k0, k0 + n):
        notches.setdefault(kk, []).append(q)
    Pc = (cx + rc * u[0], cy + rc * u[1])
    Pp = (cx + rp * u[0], cy + rp * u[1])
    return cap, vplane(Pc, phi, 0.0), plug, vplane(Pp, phi, 0.0), notches, zc


def coal_set():
    """[(part name, shape, poses, note)], {k: notches}"""
    feats, notches = [], {}

    def add(name, ball, azd, zc, w, h, seed, note):
        inset = PLUG_IN if min(w, h) >= 5.5 else 0.5     # small smile pebbles: plug stays >= 2.2 mm
        cap, pose, plug, ppose, n, _ = pebble(ball, azd, zc, w, h, seed, inset)
        for k, v in n.items():
            notches.setdefault(k, []).extend(v)
        feats.append((name, cap, [pose], note + "; the visible cap, laminated on its plug"))
        feats.append((name + "_plug", plug, [ppose], f"Plug behind {name.replace('_', ' ')}: black acrylic, the cap "
                      f"inset {inset} mm a side, exactly as tall as the slices it sits in (hidden)"))
    for j, sgn in enumerate((-1, 1)):
        add(f"coal_eye_{j + 1}", 2, FACE_AZ + sgn * 21.0, ZH + 6.0, 6.2, 7.0, 11 + j,
            "Coal eye: black acrylic pebble (6.2 x 7.0 mm) standing in a vertical plane")
    for j, (da, dz, w) in enumerate([(-39, -6.0, 4.8), (-19.5, -9.2, 5.0), (0, -10.6, 5.2), (19.5, -9.2, 5.0),
                                     (39, -6.0, 4.8)]):
        add(f"coal_smile_{j + 1}", 2, FACE_AZ + da, ZH + dz, w, w, 21 + j,
            f"Coal smile pebble {j + 1} of 5 (graduated, {w:.1f} mm), black acrylic")
    for j, dz in enumerate((13.0, 1.0, -11.0)):
        add(f"coal_button_{j + 1}", 1, FACE_AZ + 6.0, ZM + dz, 7.6, 7.0, 31 + j,
            "Coal button: black acrylic pebble (7.6 mm)")
    return feats, notches


# ------------------------------------------------------------------ carrot: X section
CARROT_AZ = FACE_AZ - 4.0
CARROT_L = 30.0                  # length beyond the root socket entry
CARROT_ROOT = 6.0                          # length inside the socket
CARROT_W = 8.4


def carrot_parts():
    """One orange blade at +45 deg about the carrot axis, a second blade at -45 deg in two halves glued square on its
    faces: an X section. Root in a socket across the head slices. Returns (parts, {k: notches})."""
    k = k_at(ZH)
    cx, cy, r = r_of(k, 2)
    u2 = az(CARROT_AZ)
    u = (u2[0], u2[1], 0.0)
    v = (-u2[1], u2[0], 0.0)
    z_ax = ZH + 0.5
    root = (cx + (r - CARROT_ROOT) * u2[0], cy + (r - CARROT_ROOT) * u2[1], z_ax)
    Ltot = CARROT_ROOT + CARROT_L
    blade = Polygon([(0.0, CARROT_W / 2), (Ltot, 0.0), (0.0, -CARROT_W / 2)])
    blade = rr(unary_union([blade, Point(Ltot - 0.6, 0).buffer(1.2, 24)]).convex_hull, 0.6)
    for f in (0.40, 0.58):                                       # carrot rings (cut notches on the edges)
        x = Ltot * f
        hw = CARROT_W / 2 * (1 - f)
        for sgn in (1, -1):
            blade = blade.difference(Point(x, sgn * (hw + 0.5)).buffer(0.75, 16))
    blade = largest(clean(blade, 1.0, 2.0))
    parts = []
    for name, psi in (("carrot_blade", 45.0), ("carrot_half", -45.0)):
        c, s_ = math.cos(math.radians(psi)), math.sin(math.radians(psi))
        Y = (v[0] * c, v[1] * c, s_)                             # local y: across the blade
        Zt = vcross(u, Y)                                        # local z: thickness
        M = cols(u, Y, Zt)
        if name == "carrot_blade":
            loc = vadd(root, vmul(Zt, -tA / 2))
            parts.append(Part(name, OR, blade, poses=[Pose(loc, m_euler(M))],
                              note="Carrot nose, orange acrylic blade 1 of the X (full, tapered, notched rings); root "
                                   "in the socket across the head slices."))
        else:
            halves = [largest(blade.intersection(box(-1, tA / 2, 999, 99))),
                      largest(blade.intersection(box(-1, -99, 999, -tA / 2)))]
            g = unary_union(halves)
            loc = vadd(root, vmul(Zt, -tA / 2))
            parts.append(Part(name, OR, g, poses=[Pose(loc, m_euler(M))],
                              note="Carrot nose, orange acrylic second blade of the X in two halves (one part file, "
                                   "two pieces), glued square on the first blade's faces."))
    # socket: in each head slice, exactly the X's own footprint within that slice's height band (+ clearance), so
    # the opening at the snow surface is the carrot's cross-section and nothing else (round 3: no open socket rim)
    notches = {}
    z_half = CARROT_W / 2 * 0.72 + tA
    d0 = r - CARROT_ROOT - 0.3
    for kk in range(k_at(z_ax - z_half), k_at(z_ax + z_half) + 1):
        zb0, zb1 = zlo(kk) - z_ax, zlo(kk) + PITCH - z_ax
        strip = box(-99, zb0, 99, zb1)
        pieces = []
        for i in range(60):
            d = d0 + (r + 6.0 - d0) * i / 60
            dd = (r + 6.0 - d0) / 60
            t = d - (r - CARROT_ROOT)                             # distance along the blade from its root end
            seg = blade.intersection(LineString([(max(t, 0.05), -99), (max(t, 0.05), 99)]))
            if seg.is_empty:
                continue
            hw = max(abs(seg.bounds[1]), abs(seg.bounds[3]))
            vs = []
            for psi in (45.0, -45.0):
                c, s_ = math.cos(math.radians(psi)), math.sin(math.radians(psi))
                sec = affinity.rotate(box(-hw, -tA / 2, hw, tA / 2), psi, origin=(0, 0)).intersection(strip)
                if not sec.is_empty:
                    vs += [sec.bounds[0], sec.bounds[2]]
            if vs:
                v0, v1 = min(vs) - SC / 2, max(vs) + SC / 2
                pieces.append(Polygon([(cx + dq * u2[0] + w * v[0], cy + dq * u2[1] + w * v[1]) for dq, w in
                                       ((d - 0.05, v0), (d + dd + 0.05, v0), (d + dd + 0.05, v1), (d - 0.05, v1))]))
        if pieces:
            notches.setdefault(kk, []).append(unary_union(pieces))
    return parts, notches


def arm_notches():
    """Rectangular notches across four middle slices for each arm tab (arm plane y = SY, walnut 6.4)."""
    out = {}
    for side, zc in ((1, ZM + 3.0), (-1, ZM + 2.0)):
        k0 = k_at(zc - 6.0)
        for k in range(k0, k0 + 4):
            cx, cy, r = r_of(k, 1)
            xa = cx + side * (r - 11.0)
            xb = cx + side * (r + 6.0)
            out.setdefault(k, []).append(box(min(xa, xb), SY - tW6 / 2 - SC / 2, max(xa, xb), SY + tW6 / 2 + SC / 2))
    return out


def tail_notch():
    P0 = knot_point()
    h = az(TAIL_PHI)
    n = (math.sin(math.radians(TAIL_PHI)), -math.cos(math.radians(TAIL_PHI)))
    t0, t1 = -4.5 - SC / 2, 13.5 + SC / 2
    s0, s1 = -13.0, 6.0
    return Polygon([(P0[0] + s * h[0] + t * n[0], P0[1] + s * h[1] + t * n[1]) for s, t in
                    ((s0, t0), (s1, t0), (s1, t1), (s0, t1))])


def body_parts():
    parts = []
    notches = {}

    def add(d):
        for k, v in d.items():
            notches.setdefault(k, []).extend(v)
    feats, cn = coal_set()
    add(cn)
    cparts, carn = carrot_parts()
    add(carn)
    add(arm_notches())
    tn = tail_notch()
    for k in WRAP_K:
        add({k: [tn]})
    hole = d_hole()
    slices = []
    for k in range(N_SLICES):
        cs = circles(k)
        if not cs:
            continue
        if k in WRAP_K:
            g, _ = wrap_outline(k)
            mat = WRAP_K[k]
        else:
            g = unary_union([Point(cx, cy).buffer(r, 128) for _, cx, cy, r in cs])
            mat = SN
        for nt in notches.get(k, []):
            g = g.difference(nt)
        if zlo(k) < ROD_TOP:
            g = g.difference(hole)
        g = largest(clean(g, 0.9, 4.0))
        slices.append((k, g, mat))
    shapes = {k: g for k, g, _ in slices}
    for k, g, mat in slices:
        lab = G.text(str(k + 1), FONT_NUM, 2.6, 0, 0, "center", 0.2)
        lb = lab.bounds
        c = (ROD_XY[0] - 7.5, ROD_XY[1]) if zlo(k) < ROD_TOP else (ROD_XY[0], ROD_XY[1])
        lab = affinity.translate(lab, c[0] - (lb[0] + lb[2]) / 2, c[1] - (lb[1] + lb[3]) / 2)
        face = None
        if k + 1 in shapes and lab.within(shapes[k + 1].buffer(-1.0)) and lab.within(g.buffer(-1.0)):
            face = "top"
        elif k - 1 in shapes and lab.within(shapes[k - 1].buffer(-1.0)) and lab.within(g.buffer(-1.0)):
            face = "bottom"
        what = ("scarf wrap slice (" + ("red" if mat == RD else "green") + " knit stripe)") if k in WRAP_K else \
            "snow slice"
        parts.append(Part(f"body_{k + 1:02d}", mat, g, engrave=lab if face else None, engrave_face=face or "top",
                          engrave_render="eng_frost", poses=[flat(zlo(k))],
                          note=f"Body {what} {k + 1} of {len(slices)} at z {zlo(k):.1f}; D-hole keys it on the shaft"
                               + (", notched for its inserts (coal pocket / carrot socket / arm tab / scarf knot)"
                                  if notches.get(k) else "") + "; order number engraved on the hidden face."))
    for name, shp, poses, note in feats:
        parts.append(Part(name, BK, shp, poses=poses, note=note + "."))
    parts += cparts
    comps = [Component("body_shaft", "cyl", (ROD_D / 2, ROD_TOP - Z_W2), "brass", [Pose((ROD_XY[0], ROD_XY[1], Z_W2))],
                       note="1/4 in D-profile shaft (one flat), hidden spine: socketed in the base, keys every slice "
                            "against turning.")]
    return parts, comps, dict(shapes=shapes)


def silhouette_xz(shapes, y):
    out = []
    for k, g in shapes.items():
        seg = g.intersection(LineString([(-500, y), (500, y)]))
        for s_ in ([seg] if seg.geom_type == "LineString" else list(getattr(seg, "geoms", []))):
            if s_.is_empty:
                continue
            xs = [c[0] for c in s_.coords]
            out.append(box(min(xs), zlo(k), max(xs), zlo(k) + PITCH))
    return unary_union(out)


# ================================================================== HAT (tipped; brim rests on the head)
HAT_TILT = -22.0
HAT_DX = 13.0 * S
BRIM_RX, BRIM_RY = 21.8, 19.5
CROWN_R = (13.0, 13.3, 13.6, 14.0)
BAND_R = 14.0


def hat_world(p, loc):
    return vadd(loc, mv(euler_m((0.0, HAT_TILT, 0.0)), p))


def _hat_points(loc):
    pts = []
    for i in range(72):
        t = 2 * math.pi * i / 72
        for f in (1.0, 0.8, 0.6):
            pts.append(hat_world((BRIM_RX * f * math.cos(t), BRIM_RY * f * math.sin(t), 0.0), loc))
    return pts


def solve_hat():
    """Lower the tilted hat until its brim rests on the head (0.3 mm clearance): the brim's left underside sits on
    the snow, the right edge is gripped by the mitten."""
    x, y = SX + 4.0 * S + HAT_DX, SY
    lo, hi = ZH, ZH + RH + 40.0
    for _ in range(40):
        z = (lo + hi) / 2
        if any(_inside_body(p, 0.3) for p in _hat_points((x, y, z))):
            lo = z
        else:
            hi = z
    return (x, y, hi)


def hat_parts(hat_loc):
    parts, comps = [], []
    rot = (0.0, HAT_TILT, 0.0)
    pin = Point(0, 0).buffer(3.3 / 2, 24)
    z = 0.0
    parts.append(Part("hat_brim", W3, ell((0, 0), BRIM_RX, BRIM_RY, 0, 96), poses=[compose(hat_loc, rot, flat(z))],
                      note="Top-hat brim, walnut 3.2, slightly oval; its left underside rests on the head (glued), "
                           "its right edge sits in the mitten's grip slot (glued)."))
    z += tW3
    parts.append(Part("hat_band", RD, Point(0, 0).buffer(BAND_R, 96).difference(pin),
                      poses=[compose(hat_loc, rot, flat(z)), compose(hat_loc, rot, flat(z + tA))],
                      note="Red hat band, two red acrylic slices in the hat stack (proud of the crown)."))
    zb0 = z
    z += 2 * tA
    for i, r in enumerate(CROWN_R):
        parts.append(Part(f"hat_crown_{i + 1}", W6, Point(0, 0).buffer(r, 96).difference(pin),
                          poses=[compose(hat_loc, rot, flat(z))],
                          note=f"Top-hat crown slice {i + 1} of {len(CROWN_R)}, walnut 6.4 (r {r} mm: the crown "
                               "flares)."))
        z += tW6
    parts.append(Part("hat_top", W3, Point(0, 0).buffer(14.3, 96), poses=[compose(hat_loc, rot, flat(z))],
                      note="Top-hat crown top, walnut 3.2."))
    z += tW3
    comps.append(Component("hat_pin", "cyl", (3.175 / 2, z - zb0 - tW3), "brass",
                           [compose(hat_loc, rot, flat(zb0))],
                           note="1/8 in brass pin through the band and crown slices (hidden): aligns the hat stack."))
    th = -118.0
    Rb = BAND_R
    zc = zb0 + tA
    leaf = unary_union([ell((-4.4, 0.0), 6.2, 2.7, 22), ell((4.4, 0.0), 6.2, 2.7, -22)])
    for s_ in (-1, 1):
        for f in (0.35, 0.7):
            for sgn in (1, -1):
                cxl = s_ * 4.4 + s_ * (f - 0.5) * 8.0 * math.cos(math.radians(22))
                leaf = leaf.difference(Point(cxl, sgn * 3.1 + (f - 0.5) * s_ * 2.6).buffer(1.1, 16))
    leaf = largest(clean(leaf, 1.0, 4.0))
    leaf = affinity.translate(leaf, 0, zc)
    P = (Rb * math.cos(math.radians(th)), Rb * math.sin(math.radians(th)))
    lp = Pose((P[0], P[1], 0.0), (90.0, 0.0, th + 90.0))
    parts.append(Part("hat_holly", GR, leaf, poses=[compose(hat_loc, rot, lp)],
                      note="Holly sprig, green acrylic (two scalloped leaves in one piece), glued on the red band."))
    bp = []
    for bx, bz in [(-1.5, zc + 1.3), (1.5, zc + 1.3), (0.0, zc - 1.3)]:
        q = Pose((P[0] + tA * math.cos(math.radians(th)) + bx * math.cos(math.radians(th + 90)),
                  P[1] + tA * math.sin(math.radians(th)) + bx * math.sin(math.radians(th + 90)), bz),
                 (90.0, 0.0, th + 90.0))
        bp.append(compose(hat_loc, rot, q))
    parts.append(Part("hat_berry", RD, Point(0, 0).buffer(1.5, 24), poses=bp,
                      note="Holly berry, red acrylic disc 3 mm, three glued on the leaves."))
    return parts, comps


# ================================================================== ARMS, MITTENS, CARDINAL
def brim_slot_xz(hat_loc):
    pts = []
    for xl, zl in ((BRIM_RX - 8.0, -SC / 2), (BRIM_RX + 1.0, -SC / 2), (BRIM_RX + 1.0, tW3 + SC / 2),
                   (BRIM_RX - 8.0, tW3 + SC / 2)):
        w = hat_world((xl, 0.0, zl), hat_loc)
        pts.append((w[0], w[2]))
    return Polygon(pts)


def hand_right(hat_loc):
    w = hat_world((BRIM_RX - 2.0, 0.0, tW3 / 2), hat_loc)
    return (w[0], w[2])


def mitten(hand, dirv, scale=1.0, thumb_side=1):
    L = math.hypot(*dirv)
    d = (dirv[0] / L, dirv[1] / L)
    nrm = (-d[1], d[0])
    ang = math.degrees(math.atan2(d[1], d[0]))
    c = (hand[0] + d[0] * 1.6, hand[1] + d[1] * 1.6)
    palm = ell(c, 7.6 * scale, 6.2 * scale, ang)
    th = ell((c[0] - d[0] + nrm[0] * thumb_side * 6.0 * scale, c[1] - d[1] + nrm[1] * thumb_side * 6.0 * scale),
             4.0 * scale, 2.6 * scale, ang + thumb_side * 50)
    cuff = affinity.rotate(box(-5.5 * scale, -6.6 * scale, -0.8 * scale, 6.6 * scale), ang, origin=(0, 0))
    cuff = affinity.translate(cuff, c[0] - d[0] * 6.0 * scale, c[1] - d[1] * 6.0 * scale)
    return rr(close(unary_union([palm, th, cuff]), 1.5), 0.8)


PERCH_DX = -58.0 * S - 12.0
MORTISE_D = 5.5


def arm_parts(body_shapes, hat_loc):
    parts = []
    sil = silhouette_xz(body_shapes, SY)
    cxm = SX + 2.0 * S
    hand = hand_right(hat_loc)
    elbow = (cxm + 56.0 * S + 6.0, ZM + 34.0 * S)
    up = chain([(cxm + 14.0, ZM + 3.0, 3.4), (cxm + 36.0 * S + 4.0, ZM + 10.0 * S, 3.2), (elbow[0], elbow[1], 3.0),
                (hand[0] + 5.0, hand[1] - 9.0, 2.8), (hand[0], hand[1], 2.7)])
    twig1 = chain([(elbow[0] - 2, elbow[1] - 2, 2.2), (elbow[0] + 9.0, elbow[1] + 7.0, 2.1),
                   (elbow[0] + 13.0, elbow[1] + 14.0, 2.0)])
    twig2 = chain([(cxm + 32.0 * S + 4.0, ZM + 8.0 * S, 2.2), (cxm + 42.0 * S + 4.0, ZM + 4.0 * S, 2.1),
                   (cxm + 47.0 * S + 4.0, ZM + 6.0 * S, 2.0)])
    r_arm = close(unary_union([up, twig1, twig2]), 1.0)
    k0 = k_at(ZM + 3.0 - 6.0)
    cx, cy, r = r_of(k0, 1)
    tab = box(cx + (r - 11.0), zlo(k0), cx + 60.0, zlo(k0 + 4))
    r_arm = unary_union([r_arm.difference(sil.buffer(0.01)), tab.intersection(sil)])
    slot = brim_slot_xz(hat_loc)
    r_arm = largest(r_arm.difference(slot))
    parts.append(Part("arm_right", W6, r_arm, poses=[xz(SY - tW6 / 2, tW6)],
                      note="Right stick arm, walnut 6.4, raised and bent: tab across four middle slices; the hand end "
                           "is slotted for the hat brim; two twigs (>= 4 mm)."))
    m_r = largest(mitten(hand, (-5.0, 9.0), 0.94, -1).difference(slot))
    parts.append(Part("mitten_right", GR, m_r, poses=[xz(SY - tW6 / 2 - tA, tA), xz(SY + tW6 / 2, tA)],
                      note="Green acrylic mitten (two, flip one) sandwiching the hand; the grip slot takes the hat "
                           "brim's edge (glued)."))
    # ---- left arm, held out; a cardinal perched in a 5.5 mm mortise on a thickened perch
    end = (cxm - 75.0 * S - 6.0, ZM - 10.0 * S)
    px = cxm + PERCH_DX
    la = chain([(cxm - 14.0, ZM + 2.0, 3.5), (cxm - 38.0 * S - 3.0, ZM - 2.0 * S, 3.4), (px, ZM - 5.5 * S, 3.4),
                (end[0], end[1], 2.8)])
    knob = ell((px, ZM - 5.5 * S - 2.0), 7.5, 6.4, 0, 40)
    tw1 = chain([(px - 9.0, ZM - 7.0 * S, 2.2), (px - 12.0, ZM - 7.0 * S - 9.0, 2.1), (px - 10.0, ZM - 7.0 * S - 15.0,
                                                                                         2.0)])
    tw2 = chain([(cxm - 30.0 * S - 3.0, ZM - 1.0 * S, 2.2), (cxm - 34.0 * S - 3.0, ZM - 1.0 * S - 9.0, 2.0)])
    l_arm = close(unary_union([la, knob, tw1, tw2]), 1.0)
    k0 = k_at(ZM + 2.0 - 6.0)
    cx, cy, r = r_of(k0, 1)
    tab = box(cx - 60.0, zlo(k0), cx - (r - 11.0), zlo(k0 + 4))
    l_arm = unary_union([l_arm.difference(sil.buffer(0.01)), tab.intersection(sil)])
    seg = l_arm.intersection(LineString([(px, 0), (px, 400)]))
    ztop = seg.bounds[3]
    mort = box(px - 4.0 - SC / 2, ztop - MORTISE_D, px + 4.0 + SC / 2, ztop + 5.0)
    l_arm = largest(l_arm.difference(mort))
    parts.append(Part("arm_left", W6, l_arm, poses=[xz(SY - tW6 / 2, tW6)],
                      note="Left stick arm, walnut 6.4, held out: tab across four middle slices; a thickened perch "
                           "with a 5.5 mm deep mortise for the cardinal's feet; two twigs (>= 4 mm)."))
    m_l = mitten(end, (end[0] - px, end[1] - (ZM - 5.5 * S)), 0.9, 1)
    parts.append(Part("mitten_left", GR, m_l, poses=[xz(SY - tW6 / 2 - tA, tA), xz(SY + tW6 / 2, tA)],
                      note="Green acrylic mitten (two, flip one) sandwiching the left hand."))
    parts += cardinal_parts(px, ztop - MORTISE_D)
    return parts


def cardinal_parts(bx, zf):
    """Cardinal facing the snowman (+x), scaled 0.86: 2 laminated red layers (6 mm), black mask and orange beak
    overlays on both faces. Feet tab 8 x 5.5 into the arm mortise."""
    k = 0.86

    def T(g):
        return affinity.translate(affinity.scale(g, k, k, origin=(0, 0)), bx, zf + MORTISE_D)
    body = ell((0, 10.5), 10.5, 7.2, 14)
    head = Point(8.5, 17.5).buffer(5.8, 40)
    crest = Polygon([(4.5, 20.5), (2.0, 28.5), (6.0, 25.0), (7.2, 29.5), (10.5, 22.5)])
    beak = Polygon([(12.6, 19.4), (18.8, 17.0), (12.6, 14.6)])
    tail = Polygon([(-7.0, 8.0), (-20.5, 1.5), (-20.0, -1.5), (-6.0, 4.0)])
    feet = box(-4.0 / k, -MORTISE_D / k, 4.0 / k, 6.0)
    core = rr(close(unary_union([body, head, crest, beak, tail]), 1.2), 0.8)
    core = unary_union([clean(core, 1.0), feet])
    mask = Polygon([(8.0, 20.5), (13.4, 20.0), (14.0, 13.2), (9.0, 11.5), (7.0, 16.0)]).intersection(core.buffer(-0.6))
    mask = clean(mask.difference(beak.buffer(0.8)), 1.0)
    bk = clean(beak.intersection(core.buffer(-0.5)), 1.0)
    wing = unary_union([LineString([(-6.0, 13.0), (2.0, 10.0), (7.0, 8.5)]).buffer(0.55),
                        LineString([(-7.5, 10.0), (0.0, 7.0), (5.0, 6.0)]).buffer(0.55)])
    y0 = SY - tA
    return [Part("cardinal_body", RD, T(core), engrave=T(wing), engrave_render="eng_frost",
                 poses=[xz(y0, tA), xz(SY, tA)],
                 note="Cardinal, red acrylic (two laminated layers = 6 mm, flip one); wing lines engraved (a pale red "
                      "frost); feet tab 8 x 5.5 into the left arm's mortise, glued."),
            Part("cardinal_mask", BK, T(mask), poses=[xz(y0 - tA, tA), xz(SY + tA, tA)],
                 note="Cardinal's black mask, black acrylic, one on each face."),
            Part("cardinal_beak", OR, T(bk), poses=[xz(y0 - tA, tA), xz(SY + tA, tA)],
                 note="Cardinal's beak, orange acrylic, one on each face (2.2 mm narrowest: nest 2 spares per order).")]


# ================================================================== SCARF TAILS
FINGER_W, FINGER_GAP = 3.0, 2.2


def tail_shape(L, rise, amp, w0, w1, zroot, s_root=-13.0):
    up, lo = [], []
    n = 60
    for i in range(n + 1):
        s_ = -2.0 + (L + 2.0) * i / n
        zc = zroot + rise * s_ + amp * math.sin(s_ / 11.0) * min(1.0, s_ / 15.0)
        hw = w0 / 2 + (w1 - w0) / 2 * min(1.0, max(0.0, s_) / 18.0)
        up.append((s_, zc + hw))
        lo.append((s_, zc - hw))
    body = Polygon(up + lo[::-1])
    tab = box(s_root, zroot - 4.5, 0.5, zroot + 4.5)
    se = L
    zc = zroot + rise * se + amp * math.sin(se / 11.0)
    ang = math.degrees(math.atan2(rise + amp / 11.0 * math.cos(se / 11.0), 1.0))
    nf = int((w1 + FINGER_GAP) // (FINGER_W + FINGER_GAP))
    span = nf * FINGER_W + (nf - 1) * FINGER_GAP
    fing = [box(se - 1.0, -span / 2 + j * (FINGER_W + FINGER_GAP), se + 7.0,
                -span / 2 + j * (FINGER_W + FINGER_GAP) + FINGER_W) for j in range(nf)]
    fr = affinity.rotate(affinity.translate(unary_union(fing), 0, zc), ang, origin=(se, zc))
    return unary_union([body, tab, fr])


def scarf_tail_parts():
    P0 = knot_point()
    zroot = Z_NECK
    parts = []
    specs = [("scarf_tail_a", 0.0, 69.0, 0.34, 4.0, 9.0, 13.0), ("scarf_tail_b", 9.0, 47.0, 0.12, 3.2, 9.0, 11.0)]
    for name, toff, L, rise, amp, w0, w1 in specs:
        g = clean(tail_shape(L, rise, amp, w0, w1, zroot), 1.0)
        inner = g.buffer(-2.6)
        wins = unary_union([box(p, -500, p + 3.6, 500) for p in (13.0, 26.0, 39.0, 52.0) if p + 4 < L - 4])
        red = largest(g.difference(wins.intersection(inner)))
        parts.append(Part(name + "_core", GR, g, poses=[vplane(P0, TAIL_PHI, toff - 1.5)],
                          note="Scarf tail core, green acrylic: shows through the stripe windows of the red layers."))
        parts.append(Part(name + "_face", RD, red, poses=[vplane(P0, TAIL_PHI, toff - 4.5),
                                                          vplane(P0, TAIL_PHI, toff + 1.5)],
                          note="Scarf tail face, red acrylic (two, flip one): stripe windows cut through to the green "
                               "core, a fringe of 3 mm fingers; root tab plugs into the knot notch of the wrap "
                               "slices."))
    return parts


# ================================================================== SLED (leaning prop)
SL_L = 84.0                    # runner rail length region
DECK_U = (3.0, 60.0)           # slats run u in this range
SLAT_W = 5.2                   # slat half width
SLAT_C = (-12.9, 0.0, 12.9)    # slat centres across w: 2.5 mm gaps
RUN_W = 12.9                   # runners under the outer slats
DECK_V = 11.3                  # slat underside above the rail bottom
POSTS = (14.0, 47.0)
BATTENS = (6.5, 30.5)
SL_ALPHA = 66.0
SL_B = az(151.0)               # round-3: plan direction foot -> ball; the sled leans in from the front-RIGHT, runners
                               # near broadside to the camera, so the bottom ball's left/front silhouette reads
SL_YAW = -35.0                 # finish pass: the sled body turned 35 deg toward the camera (name reads)
SL_D = az(151.0 + SL_YAW)      # sled frame plan direction (runner rails); SL_B stays the approach direction


RS = 0.9375                    # round-3: runner drawing scaled with the scene (rail width / curl stroke kept)
CURL_C = (60.5 * RS, 18.4 * RS)


def runner2d():
    rail = LineString([(1.5, 1.6), (60.0 * RS, 1.6)]).buffer(1.6, cap_style="round")
    neck = LineString([(58.0 * RS, 1.6)] + [(u * RS, v * RS) for u, v in
                                            ((66.0, 2.4), (72.0, 6.5), (75.0, 12.0), (74.5, 17.5), (70.5, 21.5),
                                             (64.5, 23.0), (59.0, 21.6))]).buffer(1.6)
    cc = CURL_C
    spts = [(cc[0] + (3.6 - 2.0 * i / 40) * math.cos(math.radians(110 + 260 * i / 40)),
             cc[1] + (3.6 - 2.0 * i / 40) * math.sin(math.radians(110 + 260 * i / 40))) for i in range(41)]
    curl = LineString(spts).buffer(1.5)
    posts = unary_union([box(u - 2.5, 1.0, u + 2.5, DECK_V + 0.2) for u in POSTS])
    braces = unary_union([LineString([(u - 7.5, 2.0), (u, DECK_V - 1.0), (u + 7.5, 2.0)]).buffer(1.1) for u in POSTS])
    g = clean(close(unary_union([rail, neck, curl, posts, braces]), 1.0), 1.0)
    tabs = unary_union([box(u - 2.5, DECK_V - 0.5, u + 2.5, DECK_V + tW3) for u in POSTS])
    return unary_union([g, tabs])


def slat2d(i):
    wc = SLAT_C[i]
    g = rr(box(DECK_U[0], wc - SLAT_W, DECK_U[1] + (2.0 if i == 1 else 0.0), wc + SLAT_W), 2.5)
    if i != 1:
        s_ = 1 if wc > 0 else -1
        g = g.difference(unary_union([box(u - 2.5 - SC / 2, s_ * RUN_W - tA / 2 - SC / 2, u + 2.5 + SC / 2,
                                          s_ * RUN_W + tA / 2 + SC / 2) for u in POSTS]))
    return g


def sled_frame():
    ca, sa = math.cos(math.radians(SL_ALPHA)), math.sin(math.radians(SL_ALPHA))
    b = (SL_D[0], SL_D[1], 0.0)
    U = (b[0] * ca, b[1] * ca, sa)
    V = (-b[0] * sa, -b[1] * sa, ca)
    W = vcross(V, U)
    return U, V, W


def sled_point(F, u, v, w):
    U, V, W = sled_frame()
    return vadd(F, vadd(vmul(U, u), vadd(vmul(V, v), vmul(W, w))))


def _inside_body(p, clear=0.6):
    k = k_at(p[2])
    if not 0 <= k < N_SLICES:
        return False
    for _, cx, cy, r in circles(k):
        if math.hypot(p[0] - cx, p[1] - cy) < r + clear:
            return True
    return False


def sled_points(F):
    pts = []
    rn = runner2d()
    for s_ in (-1, 1):
        for (u, v) in list(rn.exterior.coords)[::2]:
            pts.append(sled_point(F, u, v, s_ * RUN_W))
    for i in range(3):
        for (u, w) in list(slat2d(i).exterior.coords)[::2]:
            for v in (DECK_V, DECK_V + tW3):
                pts.append(sled_point(F, u, v, w))
    return pts


def solve_sled():
    lo, hi = 20.0, 200.0
    for _ in range(40):
        d = (lo + hi) / 2
        F = (SX - d * SL_B[0], SY - d * SL_B[1], Z_SNOW - 2.5)
        if any(_inside_body(p) for p in sled_points(F)):
            lo = d
        else:
            hi = d
    return (SX - hi * SL_B[0], SY - hi * SL_B[1], Z_SNOW - 2.5)


def sled_name():
    nm = G.text(FAMILY, FONT_SCRIPT, SLED_CAP, 0.0, 0.0, "center", 0.3)
    b = nm.bounds
    h_av = 2 * SLAT_W - 2.4
    if b[3] - b[1] > h_av:                           # script descenders: fit the slat (never wider than the slat)
        k = h_av / (b[3] - b[1])
        nm = affinity.scale(nm, k, k, origin=(0, 0))
        b = nm.bounds
    w_av = DECK_U[1] - DECK_U[0] - 8.0
    if b[2] - b[0] > w_av:                           # long names: fit the slat length too
        k = w_av / (b[2] - b[0])
        nm = affinity.scale(nm, k, k, origin=(0, 0))
        b = nm.bounds
    dc = ((DECK_U[0] + DECK_U[1]) / 2, SLAT_C[1])
    return affinity.translate(nm, dc[0] - (b[0] + b[2]) / 2, dc[1] - (b[1] + b[3]) / 2)


def sled_name_cap():
    """Effective script cap height (mm) on the slat after both fits."""
    raw = G.text(FAMILY, FONT_SCRIPT, SLED_CAP, 0.0, 0.0, "center", 0.3).bounds
    fit = sled_name().bounds
    return SLED_CAP * min((fit[2] - fit[0]) / max(raw[2] - raw[0], 1e-6), 1.0)


def sled_parts():
    F = solve_sled()
    U, V, W = sled_frame()
    M_deck = cols(U, W, V)                          # local x=u, y=w, z=v
    M_run = cols(U, V, vmul(W, -1))                 # local x=u, y=v, z=-w
    parts = []
    name = sled_name()
    ctr = slat2d(1)
    parts.append(Part("sled_slat_centre", M3, ctr, engrave=name.intersection(ctr.buffer(-0.8)),
                      poses=[Pose(sled_point(F, 0.0, DECK_V, 0.0), m_euler(M_deck))],
                      note=f"Sled centre slat, maple 3.2: family name '{FAMILY}' in script, engraved; glued on the "
                           "two walnut battens."))
    parts.append(Part("sled_slat_side", M3, slat2d(0),
                     poses=[Pose(sled_point(F, 0.0, DECK_V, 0.0), m_euler(M_deck))],
                     note="Sled side slat, maple 3.2, 2.5 mm gap to the centre slat; slots take the runner post tabs."))
    parts.append(Part("sled_slat_side_b", M3, slat2d(2), poses=[Pose(sled_point(F, 0.0, DECK_V, 0.0), m_euler(M_deck))],
                      note="Sled side slat (other side), maple 3.2; slots take the runner post tabs."))
    parts.append(Part("sled_batten", W3, rr(box(-3.0, -(RUN_W - 1.8), 3.0, RUN_W - 1.8), 1.0),
                      poses=[Pose(sled_point(F, u, DECK_V - tW3, 0.0), m_euler(M_deck)) for u in BATTENS],
                      note="Sled batten, walnut 3.2 (two) under the slats, between the runners: ties the three slats."))
    rn = runner2d()
    parts.append(Part("sled_runner", GD, rn,
                      poses=[Pose(sled_point(F, 0.0, 0.0, s_ * RUN_W + tA / 2), m_euler(M_run)) for s_ in (-1, 1)],
                      note="Sled runner, gold-mirror acrylic (two): rail, swan neck curling over the deck nose, two "
                           "braced posts with tabs up through the side slats; the rail's foot sits in a slot of the "
                           "upper drift."))
    # pull cord between the two curls (bought cotton cord, BOM)
    a = sled_point(F, CURL_C[0], CURL_C[1], -RUN_W - tA / 2 - 1.0)
    comps = [Component("sled_cord", "cyl", (1.0, 2 * RUN_W + tA + 2.0), "velvet",
                       [Pose(a, m_euler(cols(V, U, W)))],
                       note="Red cotton cord 2 mm, threaded through the two runner curls and knotted (BOM).")]
    slots = []
    for s_ in (-1, 1):
        ps = [sled_point(F, u, v, s_ * RUN_W) for (u, v) in rn.exterior.coords]
        ps = [p for p in ps if p[2] <= Z_SNOW + 0.01]
        if ps:
            A = sled_point(F, 0.0, 0.0, s_ * RUN_W)
            ss = [(p[0] - A[0]) * SL_D[0] + (p[1] - A[1]) * SL_D[1] for p in ps]
            s0, s1 = min(ss) - 0.6, max(ss) + 0.6
            Wn = (-SL_D[1], SL_D[0])
            hw = tA / 2 + SC / 2 + 0.2
            slots.append(Polygon([(A[0] + a_ * SL_D[0] + b_ * Wn[0], A[1] + a_ * SL_D[1] + b_ * Wn[1]) for a_, b_ in
                                  ((s0, -hw), (s1, -hw), (s1, hw), (s0, hw))]))
    return parts, comps, dict(foot=F, slots=unary_union(slots) if slots else Polygon(), name=name)


# ================================================================== SCENERY: pines + frosted snowfall panel
PINES = [("pine_big", 80.0, 19.7, 112.5, 21.6), ("pine_small", -80.6, 20.6, 80.6, 16.5)]
PANEL_Y = 37.5
PANEL_X = (-64.7, 82.5)
N_FLAKES = 10                  # round-3: fewer, bolder flakes (2.9 mm arms) for contrast


def pine_profile(H, Wd, tiers=4):
    g = [box(-3.0, 0.0, 3.0, H * 0.16)]
    zb = H * 0.12
    for i in range(tiers):
        f = i / (tiers - 1)
        w = Wd * (1.0 - 0.55 * f)
        top = zb + H * 0.34 if i < tiers - 1 else H
        poly = Polygon([(-w, zb - 5.0), (-w * 0.70, zb + 0.5), (-w * 0.52, zb - 2.5), (-w * 0.26, zb + 1.2),
                        (0, zb - 0.8), (w * 0.26, zb + 1.2), (w * 0.52, zb - 2.5), (w * 0.70, zb + 0.5),
                        (w, zb - 5.0), (w * 0.30, zb + (top - zb) * 0.55), (0, top),
                        (-w * 0.30, zb + (top - zb) * 0.55)])
        g.append(poly)
        zb = zb + H * 0.215
    return rr(close(unary_union(g), 1.0), 0.6)


def scenery_parts():
    parts = []
    deck_slots = []
    for name, px, py, H, Wd in PINES:
        A = pine_profile(H, Wd)
        zj = H * 0.42
        Bh = H * 0.74
        B = pine_profile(H, Wd * 0.62).intersection(box(-100, 0, 100, Bh))
        B = rr(B.union(box(-4.3, zj - 3.0, 4.3, Bh)), 0.5)   # spine: >= 2.5 mm each side of the slot
        A_cut = A.difference(box(-tA / 2 - SC / 2, -1.0, tA / 2 + SC / 2, zj))
        B_cut = B.difference(box(-tA / 2 - SC / 2, zj, tA / 2 + SC / 2, Bh + 1.0))
        A_tabs = unary_union([box(s_ * 7.5 - 3.5, -tW6, s_ * 7.5 + 3.5, 0.5) for s_ in (-1, 1)])
        B_tab = box(-5.0, -tW6, 5.0, 0.5)
        capg = A.difference(affinity.translate(A, 0, -4.5)).difference(box(-tA / 2 - 1.0, -1, tA / 2 + 1.0, 1e3))
        capg = clean(capg.intersection(box(-1e3, H * 0.12, 1e3, 1e3)), 1.0, 6.0)
        zt = Z_DTOP
        parts.append(Part(f"{name}_a", GR, affinity.translate(unary_union([A_cut, A_tabs]), px, zt),
                          poses=[xz(py - tA / 2, tA)],
                          note="Pine, green acrylic profile A (faces the camera), slotted from the bottom; two tabs "
                               "into the maple deck."))
        parts.append(Part(f"{name}_b", GR, affinity.translate(unary_union([B_cut, B_tab]), py, zt),
                          poses=[Pose((px - tA / 2, 0.0, 0.0), (90.0, 0.0, 90.0))],
                          note="Pine, green acrylic profile B (side), slotted from the top; cross-slots onto A; tab "
                               "into the deck."))
        parts.append(Part(f"{name}_snow", SN, affinity.translate(capg, px, zt),
                          poses=[xz(py - tA / 2 - tA, tA), xz(py + tA / 2, tA)],
                          note="Snow caps on every tier, white cast acrylic, one on each face of profile A."))
        for t in G.polys(A_tabs):
            b_ = t.bounds
            deck_slots.append(box(px + b_[0] - SC / 2, py - tA / 2 - SC / 2, px + b_[2] + SC / 2, py + tA / 2 + SC / 2))
        deck_slots.append(box(px - tA / 2 - SC / 2, py - 5.0 - SC / 2, px + tA / 2 + SC / 2, py + 5.0 + SC / 2))
    x0, x1 = PANEL_X
    H0 = 112.5
    xc = (x0 + x1) / 2
    top = []
    n = 80
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        f = (x - xc) / ((x1 - x0) / 2)
        top.append((x, Z_DTOP + H0 + 19.7 * (1 - f * f) + 2.4 * math.sin(i * 0.55)))
    body = Polygon([(x0, Z_DTOP)] + top + [(x1, Z_DTOP)])
    puffs = unary_union([Point(x, Z_DTOP + H0 + 19.7 * (1 - ((x - xc) / ((x1 - x0) / 2)) ** 2) - 3.0).buffer(9.75, 48)
                         for x in [x0 + 11 + j * (x1 - x0 - 22) / 7 for j in range(8)]])
    panel = rr(close(unary_union([body, puffs]).intersection(box(x0, Z_DTOP, x1, 999)), 2.0), 3.0)
    rnd = random.Random(7)
    placed, flakes = [], []
    tries = 0
    while len(placed) < N_FLAKES and tries < 6000:
        tries += 1
        x = rnd.uniform(x0 + 12, x1 - 12)
        z = rnd.uniform(Z_DTOP + 30, Z_DTOP + H0 + 6)
        r = rnd.choice((7.0, 8.5, 9.5, 3.0))
        if any(math.hypot(x - a, z - b) < r + rb + 6.0 for a, b, rb in placed):
            continue
        if not Point(x, z).buffer(r + 5).within(panel):
            continue
        placed.append((x, z, r))
        if r < 3.0:
            flakes.append(Point(x, z).buffer(2.4, 24))
        else:
            a0 = rnd.uniform(0, 60)
            arms = []
            for j in range(6):
                a = math.radians(a0 + 60 * j)
                tip = (x + r * math.cos(a), z + r * math.sin(a))
                arms.append(LineString([(x, z), tip]).buffer(1.45))
                m = (x + 0.58 * r * math.cos(a), z + 0.58 * r * math.sin(a))
                for sgn in (1, -1):
                    b = a + sgn * math.radians(45)
                    arms.append(LineString([m, (m[0] + 0.34 * r * math.cos(b), m[1] + 0.34 * r * math.sin(b))])
                                .buffer(1.25))
            fl = unary_union(arms)
            flakes.append(unary_union([Polygon(q.exterior) for q in G.polys(fl)]))   # no islands
    holes = unary_union(flakes)
    tabs = unary_union([box(x - 8.0, Z_DTOP - tW6, x + 8.0, Z_DTOP + 1) for x in (x0 + 24, xc, x1 - 24)])
    parts.append(Part("snowfall_panel", FR, unary_union([panel.difference(holes), tabs]), poses=[xz(PANEL_Y, tA)],
                      note=f"Frosted acrylic snowfall panel (the acrylic element; frosted both sides, stock): a cloud-"
                           f"scalloped top and {N_FLAKES} bold snowflakes / flurries cut through; three tabs into the maple deck."))
    for t in G.polys(tabs):
        b_ = t.bounds
        deck_slots.append(box(b_[0] - SC / 2, PANEL_Y - SC / 2, b_[2] + SC / 2, PANEL_Y + tA + SC / 2))
    pine_fp = unary_union([box(px - Wd, py - Wd * 0.62, px + Wd, py + Wd * 0.62) for _, px, py, _, Wd in PINES])
    return parts, dict(deck_slots=unary_union(deck_slots), pine_fp=pine_fp)


# ================================================================== BASE
BAND_MAX_W = PL[1] - PL[0] - 2 * PL_R - 4.0 - 12.0     # text width available on the longest band (180 mm)


def band_text():
    """Band line at BAND_CAP, shrunk to fit BAND_MAX_W for long family names (see band_cap())."""
    return G.text(BAND_FMT.format(F=FAMILY.upper(), Y=YEAR), FONT_BAND, BAND_CAP, 0.0, 0.0, "center", 0.45,
                  max_w=BAND_MAX_W)


def band_cap():
    """Effective cap height (mm) of the band line after shrink-to-fit."""
    s_ = BAND_FMT.format(F=FAMILY.upper(), Y=YEAR)
    w = G.text(s_, FONT_BAND, BAND_CAP, 0.0, 0.0, "center", 0.45).bounds
    return BAND_CAP * min(1.0, BAND_MAX_W / max(w[2] - w[0], 1e-6))


def base_parts(deck_slots, pine_fp, sled_slots):
    parts = []
    x0, x1, y0, y1 = PL
    plinth = rr(box(x0, y0, x1, y1), PL_R)
    hole = d_hole()
    parts.append(Part("plinth_lower", W6, plinth, poses=[flat(0.0)],
                      note="Walnut plinth, lower layer (the shaft bottoms on it)."))
    parts.append(Part("plinth_upper", W6, plinth.difference(hole), poses=[flat(Z_W2)],
                      note="Walnut plinth, upper layer: D-hole for the shaft."))
    deck = rr(box(x0 + DK_IN, y0 + DK_IN, x1 - DK_IN, y1 - DK_IN), PL_R - DK_IN + 2.0)
    parts.append(Part("deck", M6, deck.difference(hole).difference(deck_slots), poses=[flat(Z_DECK)],
                      note="Maple 6.4 deck, inset 6 mm on the walnut (the step): D-hole and tab slots for the pines "
                           "and the snowfall panel."))
    d1 = unary_union([ell((SX - 3.0, -17.8), 95.6, 34.7, 0, 96), ell((-62.8, -27.2), 39.4, 25.3, 10, 64),
                      ell((65.6, -28.1), 34.7, 22.5, -8, 64), ell((50.0, -29.0), 30.0, 25.0, -30, 64)])
    d1 = largest(rr(d1.intersection(deck.buffer(-2.5)).difference(pine_fp.buffer(2.0)), 3.5))
    d2 = unary_union([ell((SX - 6.0, -10.3), 52.5, 27.2, 0, 96), ell((-45.0, -30.0), 25.3, 17.8, 15, 64),
                      ell((50.0, -29.0), 22.0, 20.0, -30, 64)])
    d2 = largest(rr(d2.intersection(d1.buffer(-5.0)), 3.5))
    parts.append(Part("drift_lower", SN, d1.difference(hole), poses=[flat(Z_D1)],
                      note="Snow drift, lower layer, white cast acrylic: soft drift edge on the maple deck."))
    parts.append(Part("drift_upper", SN, d2.difference(hole).difference(sled_slots), poses=[flat(Z_D2)],
                      note="Snow drift, upper layer (the snowman stands on it): D-hole and the sled's two foot slots."))
    txt = band_text()
    tb = txt.bounds
    bw = min(x1 - x0 - 2 * PL_R - 4.0, tb[2] - tb[0] + 20.0)
    band = rr(box(-bw / 2, 0.6, bw / 2, 2 * tW6 - 0.6), 0.8)
    txt = affinity.translate(txt, -(tb[0] + tb[2]) / 2, tW6 - (tb[1] + tb[3]) / 2)
    parts.append(Part("nameplate", BAND, band, engrave=txt, poses=[xz(y0 - 0.5, 0.5)],
                      note=f"Name band on the plinth's front edge: laser-markable anodised aluminium, brushed gold "
                           f"(marks black): '{BAND_FMT.format(F=FAMILY.upper(), Y=YEAR)}' ({BAND_CAP} mm caps)."))
    return parts, dict(band_text=txt, band=band)


# ================================================================== ASSEMBLY
def build():
    bparts, bcomps, binfo = body_parts()
    hat_loc = solve_hat()
    hparts, hcomps = hat_parts(hat_loc)
    aparts = arm_parts(binfo["shapes"], hat_loc)
    tparts = scarf_tail_parts()
    sparts, scomps, sinfo = sled_parts()
    scparts, scinfo = scenery_parts()
    base, info = base_parts(scinfo["deck_slots"], scinfo["pine_fp"], sinfo["slots"])
    parts = base + bparts + hparts + aparts + tparts + sparts + scparts
    return parts, bcomps + hcomps + scomps, dict(text=dict(nameplate=info["band_text"],
                                                           sled_slat_centre=sinfo["name"]),
                                                 sled_foot=sinfo["foot"], hat_loc=hat_loc, band=info["band"])


# ------------------------------------------------------------------ costing (runtime EXTRAS; costing.py untouched)
EXTRAS_COST = 13.5
EXTRAS = (EXTRAS_COST, "1/4 in D-profile shaft 150 mm (body spine, keyed), 1/8 in brass pin 32 mm (hat), "
                       "acrylic adhesive transfer film discs for the slices (no solvent: no crazing), acrylic-safe CA "
                       "+ wood glue + 5 min epoxy (shaft socket), red cotton cord 10 cm, 4 felt pads, "
                       "245 x 150 x 235 box + foam (ships assembled), card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def text_lines():
    """(string, cap mm) of every personalised text line, for the truck anchor's naive-box text billing (x3)."""
    return [(BAND_FMT.format(F=FAMILY.upper(), Y=YEAR), BAND_CAP), (FAMILY, SLED_CAP)]


def personalize(fields, outdir=None):
    """personalize.py hook (PERSONALIZATION.md): family name (sled centre slat, script; and the band, caps) and the
    year (band). Runs build() with the order's values and puts the module defaults back, so run_kits output is
    unchanged. Returns the two personalised parts (nameplate band, sled centre slat); writes no files itself.
    Checks: layout = both engravings sit inside their part (band: 0.5 mm, slat: 0.8 mm) and every character has a
    glyph in both fonts (the band's serif and the slat's script)."""
    global FAMILY, YEAR
    keep = (FAMILY, YEAR)
    fam = (fields.get("family") or "").strip() or keep[0]
    yr = (fields.get("year") or "").strip() or keep[1]
    FAMILY, YEAR = fam, yr
    try:
        parts, _, info = build()
        bcap, scap = band_cap(), sled_name_cap()
    finally:
        FAMILY, YEAR = keep
    out = [p for p in parts if p.name in ("nameplate", "sled_slat_centre")]
    if len(out) != 2:
        raise ValueError("personalised parts not built")
    d = {p.name: p for p in out}
    glyphs = all(ord(c) in G._font(fnt).getBestCmap() for fnt, txt in ((FONT_BAND, fam.upper() + yr),
                                                                          (FONT_SCRIPT, fam)) for c in txt if c != " ")
    ok = (glyphs and d["nameplate"].engrave is not None and d["sled_slat_centre"].engrave is not None
          and d["nameplate"].engrave.within(d["nameplate"].shape.buffer(-0.5))
          and not d["sled_slat_centre"].engrave.is_empty)
    return dict(parts=out, caps={"family": min(bcap, scap), "year": bcap}, checks={"layout": bool(ok)},
                info=dict(band_cap_mm=round(bcap, 2), slat_script_cap_mm=round(scap, 2)))


@product
def snowman_scene():
    parts, comps, info = build()
    n_pieces = sum(p.qty for p in parts)
    summary = ("Snowman Scene, about 218 x 124 mm base and 218 mm tall, shipped assembled. A sliced 3D snowman in "
               "white cast acrylic tips his walnut top hat (red band, holly) with a raised stick arm and green "
               "mitten; black pebble coals, an orange X-section carrot; his red-and-green striped scarf streams in the "
               "wind; a red cardinal perches on his other arm; the family's slatted maple sled with gold-mirror "
               "swan-neck runners leans against him. Two snow-capped green pines and a frosted snowfall panel stand "
               "behind; stepped walnut/maple base with white snow drifts and a brushed-gold anodised aluminium name "
               "band.")
    return Product(
        SLUG, "Snowman Scene", PRICE, "holiday", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["1 x 1/4 in (6.35 mm) D-profile shaft x 150 mm (body spine, hidden; keys the slices)",
                  "1 x brass pin 1/8 in x 32 mm (hat stack, hidden)",
                  "Acrylic adhesive transfer film discs (slices), acrylic-safe CA 3 g, wood glue 10 ml, 5-minute "
                  "epoxy 2 ml; red cotton cord 10 cm; 4 felt pads"],
        assembly=[
            "Base (15 min): glue plinth_upper on plinth_lower (wood glue, D-holes aligned), then the maple deck (6 mm "
            "step all round); epoxy the D-shaft into the D-hole (flat towards +x), square to the deck; clamp 10 min.",
            "Drifts (5 min): stick drift_lower then drift_upper on the deck over the shaft with transfer-film discs.",
            "Coals (8 min): laminate each of the 10 black caps on its plug (CA), plug centred; let cure.",
            "Body (35 min): thread body_01..48 on the shaft in number order (engraved order number on the hidden "
            "face; the D-flat keys every slice); one transfer-film disc between slices, no solvent. Slices 35-37 are "
            "the red / green / red scarf wrap. Seat the coal plugs, the carrot root and the arm tabs in their notches "
            "as their slices go on.",
            "Carrot (4 min): push carrot_blade into its socket, then glue the two carrot_half pieces square on its "
            "faces (CA) to make the X.",
            "Arms and cardinal (12 min): glue arm_left / arm_right tabs into the arm notches; glue the mitten pairs on "
            "the hands; laminate the two cardinal_body layers, add mask and beak on each face, glue the feet tab into "
            "the left-arm mortise.",
            "Scarf tails (6 min): laminate face / core / face for each tail (CA), plug the root tabs into the knot "
            "notch of the wrap slices.",
            "Hat (10 min): stack brim, two red band slices, four crown slices and top on the 1/8 in pin (CA); glue "
            "holly and berries on the band; set the hat on the head (brim edge in the right mitten's grip slot), glue "
            "both contacts.",
            "Sled (12 min): glue the two battens under the three slats (2.5 mm gaps); drop the runner post tabs up "
            "through the side slats (CA); thread the red cord through both curls and knot; seat the runner feet in "
            "the upper-drift slots and glue the deck where it touches the bottom ball.",
            "Scenery (10 min): cross-slot each pine (A from below, B from above), add the snow caps on both faces of "
            "A, tab into the deck; tab the frosted snowfall panel into the deck.",
            "Finish (8 min): glue the name band on the plinth front (thin bead of 5-minute epoxy), four "
            "felt pads under; dust, inspect, box with foam (ships assembled). Total about 125 min."],
        sample_text=f"{FAMILY} (sled) / {BAND_FMT.format(F=FAMILY.upper(), Y=YEAR)} (band)",
        personalization="Family name (up to 12 characters): sled centre slat (script) and the name band; year on "
                        "the band. See personalization.json (hook personalize()).",
        process_notes=f"{len(parts)} distinct parts, {n_pieces} pieces.")


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(p.qty for p in parts), "pieces", "sled foot",
          [round(c, 1) for c in info["sled_foot"]], "hat", [round(c, 1) for c in info["hat_loc"]])
    from export import min_web
    for p in parts:
        w = min_web(p.shape)
        flag = "  <-- THIN" if w < 2.0 else ""
        if flag or not p.name.startswith("body_"):
            print(f"  {p.name:22} {p.material:22} x{p.qty:<2} min web {w:4.1f} mm  "
                  f"{(p.shape.bounds[2] - p.shape.bounds[0]):6.1f} x {(p.shape.bounds[3] - p.shape.bounds[1]):6.1f}"
                  f"{flag}")
