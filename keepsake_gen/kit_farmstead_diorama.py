"""farmstead-diorama "Our Farm" (anchor-class rebuild, REBUILD_PLAN.md section 13 Home, farm and ranch; process
anchor_build_brief_1224.md). Replaces fresh-eggs-sign, century-farm-heritage-plaque and yield-contest-plaque (those
kits are untouched; ranch-brand-plaque is untouched and waits on Andrew). Built new 12-26; copies techniques (not
files) from our-place-diorama, haunted-pumpkin-patch and the bass kit, and edits nothing shared.

THE MOMENT: at the front of the farmyard a mother hen sits in her nest box on a rounded hay mound, one chick tucked
under her wing on her back (only its head peeks out), one peeking out in front of her breast with its head cocked, and
she bows her head (37 deg) so her beak points down at the third chick, which has stepped out onto the yard beside the
nest and tips its head right back to look up at her. Behind her the white fence and three green corn rows step back
across the field; behind those the galvanized silo with walnut hoops and the red barn with its white-trimmed doors. The
family name and EST. year are on the maple nameplate. "Where we started, and who we raised there."

HERO (the bass recipe: through-coloured stock, layered, engraved detail on wood only); she faces right (mirrored):
  * hen_body   solid walnut 6.4: the whole silhouette (breast, bowed neck and head, beak, low short tail fan);
               breast scallops, tail feather lines and fine chick / spacer locating outlines engraved.
  * hen_pale   ONE solid maple 3.2 overlay (round 3): head, beak, neck cape, the back (sharing her own outer edge,
               a 1.4 mm walnut rim) and the 0.85 wing, whose five scalloped primaries break out past her outline
               toward the tail; an open notch lets the tucked chick's head peek over the wing's top edge. Lifted on
               two hidden 3.2 mm walnut spacers (wing, head) over the chicks. Walnut shows only as breast, tail and
               outline (one figure in two tones, as the bass's belly).
  * hen_comb_wattle  red cast acrylic 3: a hen's small three-lobed comb and a wattle (2 pieces, not engraved).
  * chicks     yellow cast acrylic 3 (not engraved; eyes are 3 mm cut holes over dark walnut), three poses and
               finished sizes: tucked 0.9, peeking 1.0, looking up mid-step 1.2 (on a hidden walnut backer).
  * nest box   solid maple crate (front, back, two ends; board seams engraved) with a maple hay mound (blunt tufts).
SCENE: slotted red-acrylic gambrel barn (walls, 54 mm long, turned 36 deg) with 4 solid-walnut roof planes, maple trim,
a maple cupola; a galvanized silo (bought 1-1/4 in aluminium tube, bead-blasted matte) with 3 walnut hoop bands, a
3-disc walnut dome and a hidden walnut plug; a maple post-and-rail fence and three opaque green cast-acrylic corn rows
(separate stalk silhouettes) turned 28 deg toward the camera; the maple nameplate on the plinth front (engraved dark,
'NAME \u00b7 EST. YEAR', 9.5 mm caps, name <= 12 characters).
BASE: stepped: solid walnut 6.4 plinth, solid walnut 3.2 step inset 4 mm, solid maple yard deck inset 8 mm (grass
tufts engraved). FARM_NOSTEP=1 builds the price fallback: no step, deep tabs through-slot the plinth under the felt.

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

import costing  # noqa: E402
import geom as G  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "farmstead-diorama"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
_COL = ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm; set at runtime)", "ponoko")
for _k, _lab, _rnd in [
        ("acrylic_red_3", "Cast acrylic, red 3 mm, opaque (Ponoko stock colour, through-coloured)", "red_photo"),
        ("acrylic_yellow_3", "Cast acrylic, yellow 3 mm, opaque (Ponoko stock colour, through-coloured)",
         "yellow_photo"),
        ("acrylic_green_3", "Cast acrylic, green 3 mm, opaque (Ponoko stock colour, through-coloured)",
         "paint_green_photo")]:
    MATERIALS.setdefault(_k, dict(t=3.0, label=_lab, render=_rnd, laser=True))
    costing.RATES.setdefault(_k, _COL)
# solid hardwood wherever an edge shows (ply would show pale core plies on every cut edge: gate line 2)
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
# the silo: bought aluminium tube cut to length (not laser-cut): a BLANK, set at runtime
MATERIALS.setdefault("alu_tube_silo", dict(t=115.0, label="Aluminium tube 1-1/4 in OD x 1/16 in wall (6063), cut "
                                           "115 mm, deburred, satin-brushed and clear-lacquered (bought)",
                                           render="brushed_alu", laser=False))
costing.BLANKS.setdefault("alu_tube_silo", (4.00, "ESTIMATE (1-1/4 in x 0.065 in 6063 tube ~$10/ft -> 115 mm "
                                            "~$4.00 incl. saw, deburr, scotch-brite, lacquer)", "metal supplier"))

WS6, WS3, MS3 = "walnut_solid_6", "walnut_solid_3", "maple_solid_3"
RED, YEL, GRN, TUBE = "acrylic_red_3", "acrylic_yellow_3", "acrylic_green_3", "alu_tube_silo"
tW, t3, tA = 6.4, 3.2, 3.0

# ------------------------------------------------------------------ text (personalization)
FARM_NAME = "HARTWELL"
EST_YEAR = "1924"
FONT_PLATE = "fraunces_medium"
G.FONTS.setdefault(FONT_PLATE, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
PLATE_CAP = 9.5                # rule 14 (hard gate): every engraved line >= 9.5 mm caps; never shrunk
PLATE_W, PLATE_H = 180.0, 18.0 # maple nameplate on the plinth front (one line)
PLATE_TEXT_MAX = PLATE_W - 10.0
NAME_MAX = 12                  # farm / family name limit (characters); the text never shrinks
PRICE = 267          # farmstead_diorama_cost.py (midcheck round 3): lowest whole $ with >= 52 % at batch 10;
#                      fallback without the walnut step (FARM_NOSTEP=1): $253
NOSTEP = os.environ.get("FARM_NOSTEP", "") == "1"   # price fallback: no walnut step, tabs through-slot the plinth


def plate_text():
    assert len(FARM_NAME) <= NAME_MAX, f"farm name '{FARM_NAME}' over {NAME_MAX} characters"
    return f"{FARM_NAME} \u00b7 EST. {EST_YEAR}"


def plate_lines():
    return [(plate_text(), PLATE_CAP)]


# ------------------------------------------------------------------ geometry helpers (copied from our-place)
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


def catmull_closed(pts, n=6):
    P = list(pts)
    m = len(P)
    out = []
    for i in range(m):
        p0, p1, p2, p3 = P[i - 1], P[i], P[(i + 1) % m], P[(i + 2) % m]
        for k in range(n):
            t = k / n
            t2, t3_ = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3_) for j in range(2)))
    return Polygon(out).buffer(0)


def limb(ctrl, n=8):
    """A tapered limb: hull-chained circles along a smooth spine [(x, y, half-width)]."""
    pts = catmull(ctrl, n)
    hulls = []
    for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
        hulls.append(MultiPoint(list(Point(x0, y0).buffer(r0, 16).exterior.coords) +
                                list(Point(x1, y1).buffer(r1, 16).exterior.coords)).convex_hull)
    return unary_union(hulls)


def score(pts, w=0.4, n=6):
    return LineString(catmull(pts, n) if len(pts) > 2 else pts).buffer(w / 2, quad_segs=4)


def arc(c, r, a0, a1, w=0.4, n=16):
    return score([(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
                   c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)], w, 2)


def hash01(*a):
    v = math.sin(sum((i + 1) * 12.9898 * x for i, x in enumerate(a)) + 78.233) * 43758.5453
    return v - math.floor(v)


def rrect(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r).buffer(r, quad_segs=16)


def dirv(a_deg, L=1.0):
    return (L * math.cos(math.radians(a_deg)), L * math.sin(math.radians(a_deg)))


def vpose_t(cx, cy, z0, phi, t, yc=0.0):
    """Upright plate (local x along the plane, local y up, engraved face toward the rotated -Y), its mid-plane
    through (cx, cy) shifted yc along the rotated +Y; yaw phi (deg). Blender XYZ (90, 0, phi)."""
    a = math.radians(phi)
    dx, dy = -math.sin(a) * (yc + t / 2), math.cos(a) * (yc + t / 2)
    return Pose((cx + dx, cy + dy, z0), (90.0, 0.0, phi))


def plate_world(cx, cy, phi, u, d):
    a = math.radians(phi)
    return cx + u * math.cos(a) - d * math.sin(a), cy + u * math.sin(a) + d * math.cos(a)


def _unit(v):
    m = math.sqrt(sum(c * c for c in v))
    return tuple(c / m for c in v)


def frame_pose(origin, xl, yl):
    """Pose whose local x / y axes point along world xl / yl (local z = xl x yl), local origin at `origin`."""
    u = _unit(xl)
    w = _unit(yl)
    n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
    cy_ = math.asin(-max(-1.0, min(1.0, u[2])))
    cx_ = math.atan2(w[2], n[2])
    cz_ = math.atan2(u[1], u[0])
    return Pose(tuple(origin), (math.degrees(cx_), math.degrees(cy_), math.degrees(cz_)))


def tab_slot(x, y, yaw, w, t):
    s = box(-w / 2 - SC / 2, -t / 2 - SC / 2, w / 2 + SC / 2, t / 2 + SC / 2)
    return affinity.translate(affinity.rotate(s, yaw, origin=(0, 0)), x, y)


def taper(x, x0, x1, L=22.0):
    def ss(t):
        t = max(0.0, min(1.0, t))
        return t * t * (3 - 2 * t)
    return ss((x - x0) / L) * ss((x1 - x) / L)


# ------------------------------------------------------------------ base
PX, PY = 105.0, 70.0          # walnut plinth 210 x 140
UX, UY = PX - 4.0, PY - 4.0   # walnut step, inset 4
DX, DY = PX - 8.0, PY - 8.0   # maple yard deck, inset 8
Z_UP = tW                     # 6.4
Z_DECK = tW + (0.0 if NOSTEP else t3)   # 9.6 (fallback without the step: 6.4)
Z_TOP = Z_DECK + t3           # 12.8: the yard (fallback 9.6)
TAB_D = (t3 + tW) if NOSTEP else 2 * t3  # load-bearing tabs (barn gables, hen): through the deck and the walnut step,
#                              stop on the plinth (blind socket); fallback: through the deck and through the plinth,
#                              flush underneath, under the felt
TAB_S = t3                    # light parts: through the deck only, stop on the walnut step

# ------------------------------------------------------------------ the barn (barn frame: u across the gable, v back)
BARN_C = (-50.0, 14.0)
BARN_YAW = 36.0               # gable turned toward the front-right: gable and left side both read from the 3/4 view
BW2, BL = 31.0, 54.0          # half width, length (shortened in round 2 so the hen group is the largest mass)
EAVE, KNEE_U, KNEE_Z, RIDGE = 38.0, 23.0, 58.0, 72.0
OVH = 4.0                     # roof overhang past the gables
PROFILE = [(-BW2, 0.0), (BW2, 0.0), (BW2, EAVE), (KNEE_U, KNEE_Z), (0.0, RIDGE), (-KNEE_U, KNEE_Z), (-BW2, EAVE)]


def bw(u, v, z=0.0):
    """Barn frame -> world (mm)."""
    a = math.radians(BARN_YAW)
    return (BARN_C[0] + u * math.cos(a) - v * math.sin(a), BARN_C[1] + u * math.sin(a) + v * math.cos(a), Z_TOP + z)


def bdir(du, dv, dz):
    a = math.radians(BARN_YAW)
    return (du * math.cos(a) - dv * math.sin(a), du * math.sin(a) + dv * math.cos(a), dz)


def x_brace_frame(x0, z0, x1, z1, border=2.4, brace=2.4, leaves=1, stile=3.0):
    """A board frame with an X brace in each leaf: outer rectangle minus the 4 triangles of each leaf."""
    outer = box(x0, z0, x1, z1)
    holes = []
    lw = (x1 - x0 - 2 * border - (leaves - 1) * stile) / leaves
    for k in range(leaves):
        lx0 = x0 + border + k * (lw + stile)
        inner = box(lx0, z0 + border, lx0 + lw, z1 - border)
        xs = unary_union([LineString([(lx0, z0 + border), (lx0 + lw, z1 - border)]).buffer(brace / 2, cap_style=2),
                          LineString([(lx0, z1 - border), (lx0 + lw, z0 + border)]).buffer(brace / 2, cap_style=2)])
        for p in G.polys(inner.difference(xs)):
            if p.area > 4.0:
                holes.append(p.buffer(-0.01).buffer(0.01))
    return outer.difference(unary_union(holes))


def window_frame(cx, z0, w=13.0, h=15.0, b=2.2, m=2.2):
    outer = box(cx - w / 2, z0, cx + w / 2, z0 + h)
    inner = box(cx - w / 2 + b, z0 + b, cx + w / 2 - b, z0 + h - b)
    mull = unary_union([box(cx - m / 2, z0, cx + m / 2, z0 + h), box(cx - w / 2, z0 + h / 2 - m / 2, cx + w / 2,
                                                                         z0 + h / 2 + m / 2)])
    return outer.difference(inner.difference(mull))


WIN_X = (-15.5, 0.0, 15.5)   # left-side windows (local x along the side wall, + toward the front)
WIN_Z = 17.0


def barn_parts():
    """[(name, material, shape, engrave, pose, tabs [(world_x, world_y, yaw, w, t)], note)]."""
    out = []
    prof = Polygon(PROFILE)
    tabs_g = [(-18.0, 10.0), (18.0, 10.0)]

    def gable_tabs(d0, t):
        return [(*plate_world(BARN_C[0], BARN_C[1], BARN_YAW, u, d0 + t / 2), BARN_YAW, w, t) for u, w in tabs_g]

    def with_tabs(shape, tabs, t):
        return unary_union([shape] + [box(u - w / 2, -TAB_D, u + w / 2, 0.5) for u, w in tabs])

    # gables (front face at v = -BL/2; back gable at the far end)
    d_front = -BL / 2
    out.append(("barn_gable_front", RED, with_tabs(prof, tabs_g, tA), None,
                vpose_t(*BARN_C, Z_TOP, BARN_YAW, tA, d_front + tA / 2), gable_tabs(d_front, tA),
                "Front gable wall, red cast acrylic (not engraved): the gambrel profile; maple trim, doors and loft "
                "door glue on its face. Two tabs into the yard."))
    d_back = BL / 2 - tA
    out.append(("barn_gable_back", RED, with_tabs(prof, tabs_g, tA), None,
                vpose_t(*BARN_C, Z_TOP, BARN_YAW, tA, d_back + tA / 2), gable_tabs(d_back, tA),
                "Back gable wall, red cast acrylic: the same gambrel profile. Two tabs into the yard."))
    # side walls between the gables
    Ls = BL - 2 * tA
    side = box(-Ls / 2, 0.0, Ls / 2, EAVE)
    stabs = [(-Ls / 2 + 12.0, 10.0), (Ls / 2 - 12.0, 10.0)]
    holes = unary_union([box(x - 5.3, WIN_Z + 1.2, x + 5.3, WIN_Z + 13.8) for x in WIN_X])
    yl = BARN_YAW - 90.0      # left wall faces left; local x = toward the barn front
    dl = -BW2
    out.append(("barn_side_left", RED, side.difference(holes), None,
                vpose_t(*BARN_C, Z_TOP, yl, tA, dl + tA / 2), [],
                "Left side wall, red cast acrylic: three window openings (the dark barn inside shows through the "
                "maple window frames). Cemented between the gables, standing on the yard (no tabs)."))
    yr = BARN_YAW + 90.0
    out.append(("barn_side_right", RED, side, None,
                vpose_t(*BARN_C, Z_TOP, yr, tA, dl + tA / 2), [],
                "Right side wall, red cast acrylic, plain (it faces the silo, away from the camera). Cemented between the gables (no tabs)."))
    # roof: 4 solid-walnut planes, inner face on the gambrel slope lines, overhanging the gables
    Lr = BL + 2 * OVH
    for side_s in (1, -1):
        for nm, p0, p1, ext0, ext1 in (("lower", (BW2, EAVE), (KNEE_U, KNEE_Z), 3.0, 0.6),
                                       ("upper", (KNEE_U, KNEE_Z), (0.0, RIDGE), 0.4, 1.9)):
            a0 = (side_s * p0[0], p0[1])
            a1 = (side_s * p1[0], p1[1])
            L = math.dist(a0, a1)
            s = ((a1[0] - a0[0]) / L, (a1[1] - a0[1]) / L)
            o = (a0[0] - s[0] * ext0, a0[1] - s[1] * ext0)
            w = L + ext0 + ext1
            xl = bdir(0, side_s, 0)
            yl_ = bdir(s[0], 0, s[1])
            v0 = -side_s * Lr / 2
            org = bw(o[0], v0, o[1])
            shp = box(0, 0, Lr, w)
            eng = None                  # plain walnut planes (seam lines cost $4 and barely read on walnut)
            out.append((f"roof_{nm}_{'r' if side_s > 0 else 'l'}", WS3, shp, eng, frame_pose(org, xl, yl_), [],
                        f"Roof plane ({nm}, {'right' if side_s > 0 else 'left'}), solid walnut 3.2: inner face on the "
                        "gambrel slope edges of both gables and the side-wall top, overhanging the gables 4 mm. Glued."))
    # front-gable maple trim: outline band + corner boards (red barn, white trim)
    band = prof.difference(Polygon(PROFILE).buffer(-3.0, join_style=2)).difference(box(-40, -5, 40, 2.0))
    df = d_front - t3
    out.append(("trim_gable", MS3, smooth(band, 0.3), None, vpose_t(*BARN_C, Z_TOP, BARN_YAW, t3, df + t3 / 2), [],
                "Front-gable trim, solid maple: the white outline of the gambrel and the two corner boards, glued on "
                "the red gable face."))
    doors = x_brace_frame(-15.0, 0.0, 15.0, 30.0, leaves=2)
    out.append(("trim_doors", MS3, doors, None, vpose_t(*BARN_C, Z_TOP, BARN_YAW, t3, df + t3 / 2), [],
                "Double barn doors, solid maple frame with an X brace in each leaf: the red gable shows through the "
                "eight triangles. Glued on the gable face."))
    loft = x_brace_frame(-7.5, 42.0, 7.5, 55.0, border=2.2, brace=2.2)
    out.append(("trim_loft", MS3, loft, None, vpose_t(*BARN_C, Z_TOP, BARN_YAW, t3, df + t3 / 2), [],
                "Hay-loft door, solid maple frame with an X brace. Glued on the gable face."))
    wins = unary_union([window_frame(x, WIN_Z) for x in WIN_X])
    out.append(("trim_windows", MS3, wins, None, vpose_t(*BARN_C, Z_TOP, yl, t3, dl - t3 + t3 / 2), [],
                "Three window frames (4 panes each), solid maple, glued over the window openings in the left wall."))
    # cupola: maple cross-slot pair astride the ridge
    zr = RIDGE + t3 / math.cos(math.atan2(RIDGE - KNEE_Z, KNEE_U))      # outer ridge apex
    sl = (RIDGE - KNEE_Z) / KNEE_U
    cw, ch = 7.0, 13.0
    body_a = Polygon([(-cw, zr - sl * cw), (0, zr), (cw, zr - sl * cw), (cw, zr + ch), (cw + 2.5, zr + ch),
                      (0, zr + ch + 9.0), (-cw - 2.5, zr + ch), (-cw, zr + ch)])
    body_b = Polygon([(-cw, zr), (cw, zr), (cw, zr + ch), (cw + 2.5, zr + ch), (0, zr + ch + 9.0),
                      (-cw - 2.5, zr + ch), (-cw, zr + ch)])
    louv = unary_union([LineString([(-cw + 2.2, zr + 3.0 + 2.2 * k), (cw - 2.2, zr + 3.0 + 2.2 * k)]).buffer(0.25)
                        for k in range(4)])
    s = t3 + SC
    mid = zr + ch / 2
    cup_a = body_a.difference(box(-s / 2, mid, s / 2, zr + 40))
    cup_b = body_b.difference(box(-s / 2, zr - 5, s / 2, mid))
    out.append(("cupola_a", MS3, cup_a, louv.intersection(cup_a.buffer(-1.0)).difference(box(-s, 0, s, 200)),
                vpose_t(*BARN_C, Z_TOP, BARN_YAW, t3, 0.0), [],
                "Cupola, plate A (across the ridge, slot from the top): saddle-notched to the upper roof pitch; "
                "louvres engraved. Solid maple."))
    out.append(("cupola_b", MS3, cup_b, louv.intersection(cup_b.buffer(-1.0)).difference(box(-s, 0, s, 200)),
                vpose_t(*BARN_C, Z_TOP, BARN_YAW - 90.0, t3, 0.0), [],
                "Cupola, plate B (along the ridge, slot from the bottom): slides down over A; louvres engraved."))
    return out


# ------------------------------------------------------------------ silo
SILO_R, SILO_WALL, SILO_H = 15.875, 1.65, 115.0     # 1-1/4 in OD tube


def silo_xy():
    x, y, _ = bw(BW2 + SILO_R + 6.0, -7.0)          # beside the barn's right wall (clear of the eave), at its middle
    return x, y


SILO_HOOPS = (30.0, 60.0, 90.0)                     # walnut hoop bands (height of the band bottom above the yard)
SILO_DOME = (17.5, 12.5, 7.0)                       # 3-disc stepped dome
SILO_PLUG_R = SILO_R - SILO_WALL - 0.15             # walnut plug, a push fit inside the tube top

# ------------------------------------------------------------------ the hero: hen on her nest box with three chicks
HEN_REF = (12.0, -34.0)       # nest-box front face centre (world xy): front centre, the hero's place
HEN_YAW = -14.0               # the group's plane turned toward the camera
HEN_S = 1.25                  # hen design scale (the hen group is the largest mass in the scene)
HEN_MIRROR = True             # she faces right, toward the yard chick at the front-right
D_BODY = 16.0                 # depth (behind the nest front face) of the hen body's front face
BOX_W2, BOX_H, BOX_D = 30.0, 22.0, 26.0
TAIL = [(72.0, 16.0), (60.0, 19.0), (48.0, 19.0), (37.0, 15.0)]   # hen tail: low short fan (a hen, not a rooster)
TAIL0 = (13.0, 41.0)
NOD, NOD_PIV = 37.0, (-16.0, 47.0)                  # head bow (deg) about the base of the neck
BEAK_DN = 6.0                 # extra downward tilt of the beak: it points at the yard chick
WING_K = 0.85                 # the pale wing covers her middle; lower edge behind the hay, shoulder under the cape
WING_T = (1.0, -3.5)
PRIM0 = (15.0, 33.5)          # root of the primaries (design frame, she faces -x before the mirror)
PRIMS = [(8.0, 16.5), (-4.0, 16.5), (-16.0, 16.0), (-28.0, 15.0), (-40.0, 13.5)]   # (angle, length): 5 primaries
BACK = [(-24.0, 46.0), (-12.0, 64.0), (10.5, 64.0), (13.0, 44.0), (8.0, 37.0), (-12.0, 37.0)]  # pale back band


def hxf(g):
    """Hen design frame -> group frame: scale about the deck point under her, then mirror (she faces right)."""
    g = affinity.scale(g, HEN_S, HEN_S, origin=(0, 0))
    return affinity.scale(g, -1, 1, origin=(0, 0)) if HEN_MIRROR else g


def hen_design():
    body_e = affinity.scale(Point(2.0, 33.0).buffer(1.0, 48), 27.0, 16.5)
    breast = Point(-16.0, 31.0).buffer(13.0, 48)
    def nod(p):                                         # she bows her head toward the yard chick
        a = math.radians(NOD)
        dx, dy = p[0] - NOD_PIV[0], p[1] - NOD_PIV[1]
        return (NOD_PIV[0] + dx * math.cos(a) - dy * math.sin(a), NOD_PIV[1] + dx * math.sin(a) + dy * math.cos(a))
    n1, n2 = nod((-19.0, 52.0)), nod((-23.0, 58.0))
    neck = limb([(-14.0, 42.0, 8.5), (n1[0], n1[1], 6.8), (n2[0], n2[1], 6.0)])
    hc, hr = nod((-25.0, 62.0)), 6.8
    head = Point(*hc).buffer(hr, 48)
    a_b = 196.0 + NOD + 0.5 * BEAK_DN                   # beak base on the head circle
    b0 = (hc[0] + hr * math.cos(math.radians(a_b)), hc[1] + hr * math.sin(math.radians(a_b)))
    bd = dirv(-146.0 + NOD + BEAK_DN)
    pp = (-bd[1], bd[0])
    tip = (b0[0] + 7.0 * bd[0], b0[1] + 7.0 * bd[1])
    beak = Polygon([(b0[0] + 2.5 * pp[0], b0[1] + 2.5 * pp[1]), tip, (b0[0] - 2.5 * pp[0], b0[1] - 2.5 * pp[1]),
                    (b0[0] - 1.5 * bd[0], b0[1] - 1.5 * bd[1])]).buffer(0.7).buffer(-0.7)
    tails = []
    for k, (ang, L) in enumerate(TAIL):
        s0 = TAIL0
        m = (s0[0] + 0.55 * L * math.cos(math.radians(ang + 5)), s0[1] + 0.55 * L * math.sin(math.radians(ang + 5)))
        t_ = (s0[0] + L * math.cos(math.radians(ang - 3)), s0[1] + L * math.sin(math.radians(ang - 3)))
        tails.append(limb([(s0[0], s0[1], 4.8), (m[0], m[1], 4.0), (t_[0], t_[1], 2.3)]))
    legs = [box(-12.0, 0.0, -3.0, 20.0), box(8.0, 0.0, 17.0, 20.0)]
    body = smooth(unary_union([body_e, breast, neck, head, beak] + tails + legs), 0.6)
    body = body.intersection(box(-200, 0.0, 200, 200))
    # hackle: head, beak, neck and the cape of tapering locks
    locks = []
    for k in range(8):
        u = k / 7.0
        ax, ay = -29.0 + 21.0 * u, 45.5 + 4.0 * u
        tx, ty = ax + 3.0 + 1.2 * u, 38.5 + 2.5 * hash01(k, 3.0) + 2.5 * u
        locks.append(limb([(ax, ay + 2.0, 2.9), (ax + 1.6, (ay + ty) / 2, 2.3), (tx, ty, 1.15)]))
    cape = Polygon([(-30.5, 44.0), (-24.0, 48.5), (-15.0, 51.5), (-7.5, 50.5), (-9.0, 45.5), (-28.0, 41.0)])
    cape = unary_union([cape, MultiPoint([(-30.5, 44.0), nod((-28.0, 52.0)), nod((-20.0, 57.0)), (-15.0, 51.5)]).convex_hull])
    hackle = unary_union([head, beak, neck.difference(box(-200, -10, 200, 44.0)), cape] + locks)
    hackle = largest(smooth(hackle, 0.4).intersection(body.buffer(-0.5)))
    eye_c = (hc[0] - 1.3, hc[1] + 1.4)
    eng_h = [arc(eye_c, 1.75, 0, 360, 0.55, 24), Point(*eye_c).buffer(0.85, 16),
             score([(b0[0] - 0.6 * bd[0], b0[1] - 0.6 * bd[1]), (b0[0] + 4.2 * bd[0], b0[1] + 4.2 * bd[1])], 0.35)]
    for k in range(8):
        u = k / 7.0
        ax, ay = -29.0 + 21.0 * u, 45.5 + 4.0 * u
        tx, ty = ax + 3.0 + 1.2 * u, 38.5 + 2.5 * hash01(k, 3.0) + 2.5 * u
        eng_h.append(score([(ax + 0.4, ay + 1.0), (ax + 1.6, (ay + ty) / 2), (tx - 0.2, ty + 2.2)], 0.36))
    for k in range(4):                                   # neck strands
        eng_h.append(score([nod((-27.5 + 3.0 * k, 55.5 - 0.6 * k)), nod((-26.0 + 3.2 * k, 51.0 - 0.8 * k)),
                            (-25.0 + 3.4 * k, 47.5 - k)], 0.34))
    eng_h = unary_union(eng_h).intersection(hackle.buffer(-0.45))
    # comb and wattle (red acrylic, in front of the head)
    # a hen's comb: small, three low lobes, riding forward on the bowed head
    rot = 0.8 * (NOD - 16.0)
    sector = Polygon([hc] + [(hc[0] + 30 * math.cos(math.radians(a + rot)), hc[1] + 30 * math.sin(math.radians(a + rot)))
                             for a in (72, 98, 124, 140)])
    comb = unary_union([Point(hc[0] + (hr + 1.0) * math.cos(math.radians(a + rot)),
                              hc[1] + (hr + 1.0) * math.sin(math.radians(a + rot))).buffer(r, 24)
                        for a, r in ((78, 1.45), (102, 1.75), (127, 1.45))]
                       + [Point(*hc).buffer(hr + 1.0).intersection(sector).difference(Point(*hc).buffer(hr - 2.0))])
    comb = smooth(comb, 0.4)

    def rv(dx, dy, deg=NOD - 16.0 + 0.5 * BEAK_DN):
        a = math.radians(deg)
        return (b0[0] + dx * math.cos(a) - dy * math.sin(a), b0[1] + dx * math.sin(a) + dy * math.cos(a))
    wattle = smooth(unary_union([Point(*rv(1.9, -4.4)).buffer(1.7, 24),
                                 Point(*rv(2.4, -2.5)).buffer(1.6, 24)]), 0.3)
    comb_w = unary_union([comb, wattle])
    # wing (lifted on a hidden spacer): main shape + scalloped feather tips + primaries
    wing_main = catmull_closed([(-14.0, 40.5), (-5.0, 45.5), (7.0, 46.5), (17.0, 44.0), (26.0, 37.5), (31.0, 30.0),
                                (24.0, 25.0), (10.0, 21.0), (-4.0, 20.5), (-12.0, 24.0), (-16.0, 32.0)], 6)
    tips = [Point(-11.5 + 6.6 * k, 22.2 + 0.25 * k * k * 0.2 - 0.6 * (k % 2)).buffer(3.3, 20) for k in range(6)]
    wing = smooth(unary_union([wing_main] + tips), 0.5)
    wing = affinity.translate(affinity.scale(wing, WING_K, WING_K, origin=(6.0, 36.0)), *WING_T)
    # five primaries fanning back from the wing, scalloped round tips breaking past her outline toward the tail
    prims, eng_p = [], []
    for ang, L in PRIMS:
        d_ = dirv(ang)
        m_ = (PRIM0[0] + 0.55 * L * d_[0], PRIM0[1] + 0.55 * L * d_[1] + 0.6)
        t_ = (PRIM0[0] + L * d_[0], PRIM0[1] + L * d_[1])
        prims.append(limb([(PRIM0[0], PRIM0[1], 3.0), (m_[0], m_[1], 2.3), (t_[0], t_[1], 1.75)]))
        eng_p.append(score([(PRIM0[0] + 6.0 * d_[0], PRIM0[1] + 6.0 * d_[1]), m_,
                            (t_[0] - 2.2 * d_[0], t_[1] - 2.2 * d_[1])], 0.4))
    prims = unary_union(prims)
    # ONE pale maple overlay: head, neck cape, the back (sharing her own outer edge, a 1.4 mm walnut rim) and the wing,
    # with the primaries breaking out past the outline. Walnut shows as breast, tail and outline only.
    back = Polygon(BACK).intersection(body)
    inner = body.buffer(-1.4)
    pale = unary_union([hackle, unary_union([back, wing, cape.buffer(1.0)]).intersection(inner),
                        prims.difference(inner), prims.intersection(inner)])
    # chick A peeks over the wing's top edge: open notch round its head (the walnut body shows behind it)
    ca = CHICKS["a"]
    cA = affinity.translate(chick_shape(ca["s"], False, ca["pose"]), ca["x"], ca["y"])
    pale = pale.difference(cA.buffer(0.7).difference(wing))
    pale = largest(smooth(pale, 0.5))
    eng_w = []
    for row, (y0, n, r) in enumerate([(41.0, 5, 2.6), (35.5, 6, 2.8), (29.5, 6, 3.0)]):
        for k in range(n):
            x = -10.0 + row * 1.5 + k * (24.0 / n) + 1.2 * (row % 2)
            eng_w.append(arc((x, y0), r, 200, 340, 0.4, 10))
    eng_w = affinity.translate(affinity.scale(unary_union(eng_w), WING_K, WING_K, origin=(6.0, 36.0)), *WING_T)
    eng_w = unary_union([eng_w.intersection(wing.buffer(-0.6)), unary_union(eng_p),
                         wing.boundary.buffer(0.22)])          # the wing's own edge, engraved where it crosses the back
    eng_w = eng_w.intersection(pale.buffer(-1.0))
    eng_h = eng_h.intersection(pale.buffer(-0.45))
    # breast scallops and tail feather lines on the body (walnut)
    eng_b = []
    for row in range(4):
        for k in range(4 - (row // 2)):
            eng_b.append(arc((-26.0 + 3.6 * k + 1.8 * (row % 2), 37.0 - 4.2 * row), 2.2, 200, 340, 0.4, 8))
    for k, (ang, L) in enumerate(TAIL):
        s0 = TAIL0
        m = (s0[0] + 0.55 * L * math.cos(math.radians(ang + 5)), s0[1] + 0.55 * L * math.sin(math.radians(ang + 5)))
        t_ = (s0[0] + (L - 4) * math.cos(math.radians(ang - 3)), s0[1] + (L - 4) * math.sin(math.radians(ang - 3)))
        eng_b.append(score([(s0[0] + 6 * math.cos(math.radians(ang)), s0[1] + 6 * math.sin(math.radians(ang))), m, t_],
                           0.4))
    eng_b = unary_union(eng_b).intersection(body.buffer(-0.6)).difference(pale.buffer(0.4))
    pad_wing = wing.intersection(pale).buffer(-3.0)
    pad_head = limb([(n1[0], n1[1], 3.5), (hc[0], hc[1], 4.5)]).intersection(pale.buffer(-2.0))
    out = dict(body=body, pale=pale, eng_pale=unary_union([eng_h, eng_w]), comb_w=comb_w, eng_b=eng_b,
               pad_wing=pad_wing, pad_head=pad_head)
    out = {k: hxf(v) for k, v in out.items()}
    sg = -1.0 if HEN_MIRROR else 1.0
    out["tabs"] = [(sg * HEN_S * u, HEN_S * w) for u, w in ((-7.5, 9.0), (12.5, 9.0))]
    return out


CHICK_POSES = dict(          # head turn about the neck (deg, + = beak down), head raise (mm), feet
    tuck=dict(rot=-6.0, lift=3.2, feet="none"),      # tucked under the wing: body hidden, the head peeks up
    peek=dict(rot=20.0, lift=0.0, feet="stand"),     # peeking out, head cocked
    lookup=dict(rot=-48.0, lift=0.8, feet="step"),   # mid-step, head tipped right back to look up at her
)


def chick_shape(s=1.0, mirror=False, pose="peek"):
    """A fluffy chick facing -x: round body, head (turned per pose), beak, a tail tuft and two feet (>= 2.5 mm wide
    after scaling); the eye is a cut hole (>= 2 mm)."""
    P = CHICK_POSES[pose]
    body = affinity.scale(Point(0, 0).buffer(1.0, 32), 8.6, 6.8)
    body = affinity.translate(body, 0, 8.6)
    piv = (-3.5, 12.5 + P["lift"])
    head = Point(-6.0, 16.4 + P["lift"]).buffer(5.2, 32)
    neck = Point(-3.8, 13.0 + 0.6 * P["lift"]).buffer(4.6, 32)
    beak = Polygon([(-10.6, 18.0 + P["lift"]), (-14.4, 16.4 + P["lift"]),
                    (-10.6, 15.0 + P["lift"])]).buffer(0.5).buffer(-0.5)
    eye = Point(-7.0, 17.6 + P["lift"]).buffer(1.5, 20)       # >= 2.2 mm hole at every size
    hd = unary_union([head, beak])
    hd = affinity.rotate(hd, P["rot"], origin=piv)
    eye = affinity.rotate(eye, P["rot"], origin=piv)
    tail = Polygon([(6.5, 10.4), (11.5, 13.8), (8.2, 6.8)])
    fw = max(2.9, 2.6 / s)
    feet = []
    if P["feet"] == "stand":
        feet = [box(-3.2 - fw / 2, 0.0, -3.2 + fw / 2, 3.6), box(3.0 - fw / 2, 0.0, 3.0 + fw / 2, 3.6)]
    elif P["feet"] == "step":
        feet = [box(-3.6 - fw / 2, 0.0, -3.6 + fw / 2, 3.6),
                affinity.rotate(box(3.6 - fw / 2, 1.4, 3.6 + fw / 2, 5.0), 28.0, origin=(3.6, 5.0))]
    g = smooth(unary_union([body, neck, hd, tail] + feet), 0.5)
    g = g.difference(eye)
    if mirror:
        g = affinity.scale(g, -1, 1, origin=(0, 0))
    return affinity.scale(g, s, s, origin=(0, 0))


def nest_parts():
    """Nest box (maple crate), straw fringe; frame: local x along the nest front, y up, depth d behind the front."""
    W2 = BOX_W2
    front = box(-W2, 0.0, W2, BOX_H)
    seams = unary_union([LineString([(-W2 + 1.5, z), (W2 - 1.5, z)]).buffer(0.22) for z in (7.0, 14.0)]
                        + [Point(x, z).buffer(0.55, 12) for x in (-W2 + 3.2, W2 - 3.2) for z in (3.5, 11.0, 17.5)])
    straw = []
    x = -W2 + 3.0
    k = 0
    while x < W2 - 3.0:                                  # a rounded lumpy hay mound, highest in the middle
        r = (2.8, 3.4, 4.0)[int(3 * hash01(k, 1.7)) % 3]
        crown = 2.6 * (1.0 - (x / W2) ** 2)
        straw.append(Point(x, BOX_H - 1.5 + crown + 0.8 * hash01(k, 3.3)).buffer(r, 24))
        x += 3.0 + 2.2 * hash01(k, 7.7)
        k += 1
    for j, (sx_, L, ang) in enumerate([(-23.0, 4.5, 118), (-11.0, 4.0, 74), (1.0, 4.5, 104), (12.0, 4.0, 66),
                                        (23.0, 4.5, 112)]):
        a_ = math.radians(ang)                           # blunt tufts (tip >= 2.6 mm wide), no spikes
        y0 = BOX_H + 1.0 + 2.6 * (1.0 - (sx_ / W2) ** 2)
        straw.append(limb([(sx_, y0, 2.0), (sx_ + 0.5 * L * math.cos(a_), y0 + 0.5 * L * math.sin(a_), 1.6),
                           (sx_ + L * math.cos(a_), y0 + L * math.sin(a_), 1.3)]))
    fringe = smooth(unary_union([box(-W2 + 1.0, BOX_H - 9.0, W2 - 1.0, BOX_H - 1.0)] + straw), 0.6)
    fringe = largest(fringe.intersection(box(-W2 + 0.5, -10, W2 - 0.5, 100)))
    eng_s = unary_union([score([(-W2 + 3 + 4.9 * k + 0.7, BOX_H - 7.0), (-W2 + 3 + 4.9 * k + 1.6, BOX_H - 3.5),
                                (-W2 + 3 + 4.9 * k + 1.0, BOX_H + 0.5)], 0.34) for k in range(11)])
    eng_s = eng_s.intersection(fringe.buffer(-0.5))
    end = box(0.0, 0.0, BOX_D - 2 * t3, BOX_H - 2.0)
    return front, seams, fringe, eng_s, end


CHICKS = dict(          # hen design coordinates (before hxf; x HEN_S = finished sizes 0.9 / 1.0, chick C 1.2)
    a=dict(x=12.0, y=28.5, s=0.72, pose="tuck"),     # tucked under the wing on her back: only the head shows
    b=dict(x=-17.0, y=17.0, s=0.80, pose="peek"),    # peeking out under the wing in front of her breast, head cocked
)
CHICK_C = dict(u=44.0, d=-10.0, yaw_off=-6.0, s=1.2, pose="lookup")  # on the yard under her beak, looking up at her


def hero_parts():
    h = hen_design()
    out = []
    ref, yaw = HEN_REF, HEN_YAW

    def pose(d0, t):
        return vpose_t(ref[0], ref[1], Z_TOP, yaw, t, d0 + t / 2)

    def wtab(u, d0, t, w):
        return (*plate_world(ref[0], ref[1], yaw, u, d0 + t / 2), yaw, w, t)

    out.append(("hen_comb_wattle", RED, h["comb_w"], None, pose(D_BODY - 2 * t3 - tA, tA), [],
                "Hen, layer 3: red cast acrylic comb and wattle (2 pieces, not engraved), glued on the maple head."))
    # chicks a and b sit in the 3 mm gap between the body and the lifted wing
    chick_ab = unary_union([hxf(affinity.translate(chick_shape(c["s"], False, c["pose"]), c["x"], c["y"]))
                            for c in CHICKS.values()])
    out.append(("chicks_ab", YEL, chick_ab, None, pose(D_BODY - tA, tA), [],
                "Two chicks, yellow cast acrylic (not engraved; the eyes are cut holes over the dark walnut): one on "
                "her back tucked under the top of the wing, one peeking out under the wing in front of her breast. "
                "Glued (acrylic-safe CA) on the body, under the wing."))
    spacer = h["pad_wing"].intersection(h["body"].buffer(-1.5)).difference(chick_ab.buffer(1.5))
    spacer = largest(smooth(spacer, 0.8))
    head_pad = largest(smooth(h["pad_head"].difference(chick_ab.buffer(1.5)), 0.5))
    assert spacer.intersection(chick_ab).area < 0.01 and head_pad.intersection(chick_ab).area < 0.01
    out.append(("hen_head_spacer", WS3, head_pad, None, pose(D_BODY - t3, t3), [],
                "Hidden head spacer, solid walnut 3.2: a small pad under the overlay's neck and head. Glued between "
                "body and overlay (not visible)."))
    out.append(("hen_wing_spacer", WS3, spacer, None, pose(D_BODY - t3, t3), [],
                "Hidden wing spacer, solid walnut 3.2: lifts the maple overlay's back and wing 3.2 mm off the body so "
                "the two chicks tuck under it. Glued between body and overlay (not visible)."))
    # locating marks (fine engraved outlines, hidden once glued): where the two chicks and the wing spacer go
    marks = unary_union([p_.exterior.buffer(0.15) for p_ in G.polys(chick_ab.buffer(-1.2))]
                        + [p_.exterior.buffer(0.15) for p_ in G.polys(unary_union([spacer, head_pad]).buffer(-1.2))]).intersection(h["body"].buffer(-0.8))
    body = unary_union([h["body"]] + [box(u - w / 2, -TAB_D, u + w / 2, 0.5) for u, w in h["tabs"]])
    out.insert(0, ("hen_body", WS6, body, unary_union([h["eng_b"], marks]), pose(D_BODY, tW),
                   [wtab(u, D_BODY, tW, w) for u, w in h["tabs"]],
                   "Hen, layer 1: solid walnut 6.4, the whole silhouette (breast, neck, head and beak, the low fanned "
                   "tail) with two leg tabs hidden inside the nest box, through the yard. Breast scallops and tail "
                   "feather lines engraved; fine locating outlines for the two chicks and the wing spacer (hidden "
                   "once glued)."))
    out.append(("hen_pale", MS3, h["pale"], h["eng_pale"], pose(D_BODY - 2 * t3, t3), [],
                "Hen, layer 2: ONE pale overlay, solid maple 3.2: head, beak, neck cape, the back (sharing her outer "
                "edge) and the wing, whose five scalloped primaries break out past her outline toward the tail; "
                "lifted over the chicks on the hidden spacers. Eye, beak line, cape locks, wing edge, coverts and "
                "primaries engraved. Walnut shows as her breast, tail and outline."))
    # nest box
    front, seams, fringe, eng_s, end = nest_parts()
    ntabs = [(-17.0, 8.0), (17.0, 8.0)]
    fr = unary_union([front] + [box(u - w / 2, -TAB_S, u + w / 2, 0.5) for u, w in ntabs])
    out.append(("nest_front", MS3, fr, seams, pose(0.0, t3), [wtab(u, 0.0, t3, w) for u, w in ntabs],
                "Nest box front, solid maple 3.2: board seams and nail heads engraved. Two tabs into the yard."))
    out.append(("nest_straw", MS3, fringe, eng_s, pose(t3, t3), [],
                "Straw fringe, solid maple 3.2: glued behind the nest front, its straw tips standing up round the "
                "hen; straw strands engraved."))
    nb = unary_union([box(-BOX_W2, 0.0, BOX_W2, BOX_H - 2.0)] + [box(u - w / 2, -TAB_S, u + w / 2, 0.5)
                                                                  for u, w in ntabs])
    out.append(("nest_back", MS3, nb, None, pose(BOX_D - t3, t3), [wtab(u, BOX_D - t3, t3, w) for u, w in ntabs],
                "Nest box back, solid maple 3.2, plain, 2 mm lower than the front. Two tabs into the yard."))
    end_t = end
    for sgn, nm in ((-1, "l"), (1, "r")):
        # end panels: perpendicular to the front, between front and back, flush with the box ends
        ux = sgn * (BOX_W2 - t3 / 2)
        cx, cy = plate_world(ref[0], ref[1], yaw, ux, t3)
        ye = yaw + 90.0
        d0e = -t3 / 2
        out.append((f"nest_end_{nm}", MS3, end_t, None, vpose_t(cx, cy, Z_TOP, ye, t3, d0e + t3 / 2), [],
                    "Nest box end, solid maple 3.2, glued between front and back, standing on the yard."))
    # chick C on the yard, mirrored (looking back up at her), on a hidden walnut backer that carries its tab
    c = CHICK_C
    cc = chick_shape(c["s"], not HEN_MIRROR, c["pose"])
    ycc = yaw + c["yaw_off"]
    cx, cy = plate_world(ref[0], ref[1], yaw, c["u"], c["d"])
    out.append(("chick_c", YEL, cc, None, vpose_t(cx, cy, Z_TOP, ycc, tA, tA / 2), [],
                "Chick on the yard (yellow cast acrylic, mirrored: it looks back up at the hen); the eye is a cut hole "
                "over its walnut backer. Glued on the backer."))
    back = Polygon(largest(cc.buffer(-1.0)).exterior)
    back = unary_union([back, box(-4.0, -TAB_S, 4.0, 5.0)])
    tw = plate_world(cx, cy, ycc, 0.0, tA + t3 / 2)
    out.append(("chick_c_backer", WS3, back, None, vpose_t(cx, cy, Z_TOP, ycc, t3, tA + t3 / 2),
                [(tw[0], tw[1], ycc, 8.0, t3)],
                "Hidden backer, solid walnut 3.2, behind the yard chick: carries its tab into the yard and shows dark "
                "through its eye."))
    return out, h


# ------------------------------------------------------------------ fence, field rows, nameplate, lane
FENCE = dict(x0=74.6, y0=-21.5, x1=52.0, y1=20.9, h=21.0, n_posts=5)   # the field's near side, parallel to the rows
ROW_YAW = 118.0               # rows turned ~28 deg off front-to-back, toward the camera (broadside enough to read)
ROWS = [  # (centre xy, length, stalk height front -> back): three corn rows, the nearest lowest
    ((72.5, 2.5), 44.0, 29.0, 35.0),
    ((78.5, 10.0), 42.0, 40.0, 46.0),
    ((86.0, 16.0), 36.0, 46.0, 52.0),
]


def fence_part():
    f = FENCE
    L = math.dist((f["x0"], f["y0"]), (f["x1"], f["y1"]))
    yaw = math.degrees(math.atan2(f["y1"] - f["y0"], f["x1"] - f["x0"]))
    posts = []
    for k in range(f["n_posts"]):
        x = 3.0 + k * (L - 6.0) / (f["n_posts"] - 1)
        posts.append(Polygon([(x - 2.2, 0), (x + 2.2, 0), (x + 2.2, f["h"] - 2.2), (x, f["h"]), (x - 2.2, f["h"] - 2.2)]))
    rails = [box(1.0, 6.5, L - 1.0, 9.7), box(1.0, 13.5, L - 1.0, 16.7)]
    shp = unary_union(posts + rails)
    tabs = [(3.0, 4.4), (L - 3.0, 4.4)]
    shp = unary_union([shp] + [box(u - w / 2, -TAB_S, u + w / 2, 0.5) for u, w in tabs])
    return shp, yaw, tabs


def corn_row(L, h0, h1, seed):
    """A row of separate corn-stalk silhouettes (stem, two arching leaves, a forked tassel) on a 4 mm ground strip;
    open gaps between the stalks. Every stem, leaf tip and tassel tip >= 2.2 mm wide."""
    n = int(L // 11.0)
    pitch = L / n
    g = [box(-L / 2, 0.0, L / 2, 4.0)]
    for k in range(n):
        x = -L / 2 + pitch * (k + 0.5) + 1.0 * (hash01(k, seed) - 0.5)
        h = h0 + (h1 - h0) * k / max(1, n - 1) + 2.5 * (hash01(k, seed, 2.0) - 0.5)
        lean = 1.2 * (hash01(k, seed, 3.0) - 0.5)
        g.append(limb([(x, 0.0, 1.6), (x + lean, 0.6 * h, 1.35), (x + 0.5 * lean, h, 1.15)]))
        g.append(limb([(x + 0.5 * lean, h - 1.5, 1.15), (x + 0.5 * lean + 1.6, h + 3.6, 1.1)], 4))   # tassel
        g.append(limb([(x + 0.5 * lean, h - 1.5, 1.15), (x + 0.5 * lean - 1.9, h + 3.0, 1.1)], 4))
        yl, yh = 0.30 * h + 4.0, 0.58 * h + 2.0
        g.append(limb([(x + 1.0, yl, 1.6), (x + 3.8, yl + 3.6, 1.4), (x + 6.6, yl + 2.0, 1.1)]))       # low leaf, right
        g.append(limb([(x - 1.0, yh, 1.6), (x - 3.8, yh + 3.4, 1.4), (x - 6.6, yh + 1.2, 1.1)]))       # high leaf, left
    shp = smooth(unary_union(g), 0.4).intersection(box(-L / 2, 0.0, L / 2, 100.0))
    tabs = [(-L / 2 + 8.0, 8.0), (L / 2 - 8.0, 8.0)]
    shp = unary_union([largest(shp)] + [box(u - w / 2, -TAB_S, u + w / 2, 0.5) for u, w in tabs])
    return shp, tabs


def plate_geom():
    """One line, caps: '<NAME> · EST. <YEAR>' at 9.5 mm caps (never shrunk)."""
    txt = G.text(plate_text(), FONT_PLATE, PLATE_CAP, 0.0, 0.0, "center", 0.0)
    tb = txt.bounds
    assert tb[2] - tb[0] <= PLATE_TEXT_MAX, f"plate text {tb[2] - tb[0]:.1f} mm too long"
    txt = affinity.translate(txt, 0, PLATE_H / 2 - (tb[1] + tb[3]) / 2)
    return rrect(-PLATE_W / 2, 0, PLATE_W / 2, PLATE_H, 1.5), txt


TUFTS = [(-80, -52), (-66, -40), (-88, -30), (-30, -54), (-14, -46), (-44, -42), (-24, -36), (-6, -56),
         (22, -58), (40, -60), (-92, -50), (-74, -58)]


def grass_engrave():
    """Grass tufts (three short strokes each, three sizes) scattered over the open yard."""
    out = []
    for k, (x, y) in enumerate(TUFTS):
        s = (1.6, 2.2, 2.8)[k % 3]
        for a in (-28.0, 0.0, 26.0):
            a_ = math.radians(90.0 + a + 10.0 * (hash01(k, a) - 0.5))
            out.append(LineString([(x + 0.5 * math.sin(math.radians(a)), y),
                                   (x + s * math.cos(a_), y + s * math.sin(a_))]).buffer(0.22))
    return unary_union(out)


# ------------------------------------------------------------------ build
def build():
    parts = []
    slots, shallow = [], []         # deep sockets (deck + walnut step) and deck-only slots
    deep = {"barn_gable_front", "barn_gable_back", "hen_body"}
    text_geoms = {}
    # barn
    for nm, mat, shp, eng, pose, tabs, note in barn_parts():
        parts.append(Part(nm, mat, largest(shp) if nm not in ("trim_windows",) else shp,
                          engrave=eng if eng is not None and not eng.is_empty else None, poses=[pose], note=note))
        for x, y, yw, w, t in tabs:
            (slots if nm in deep else shallow).append(tab_slot(x, y, yw, w, t))
    # silo
    sx, sy = silo_xy()
    z_tube = Z_DECK                  # stands on the walnut step (fallback without the step: on the plinth)
    tube_h = SILO_H
    ann = Point(0, 0).buffer(SILO_R, 96).difference(Point(0, 0).buffer(SILO_R - SILO_WALL, 96))
    parts.append(Part("silo_tube", TUBE, ann, cut=False, thickness=tube_h, poses=[Pose((sx, sy, z_tube))],
                      note="The silo: bought aluminium tube 1-1/4 in (31.75 mm) OD, cut to length, bead-blasted "
                           "matte and clear-lacquered (galvanized look). Stands through a round hole in the yard "
                           + ("on the plinth" if NOSTEP else "on the walnut step") + " (a drop of epoxy)."))
    z_cap = z_tube + tube_h
    parts.append(Part("silo_plug", WS3, Point(0, 0).buffer(SILO_PLUG_R, 96), poses=[Pose((sx, sy, z_cap - t3))],
                      note=f"Silo plug, solid walnut disc r {SILO_PLUG_R:.2f} mm: a push fit inside the tube top, "
                           "the glue face for the dome (hidden)."))
    for k, z in enumerate(SILO_HOOPS):
        hoop = Point(0, 0).buffer(SILO_R + 2.6, 96).difference(Point(0, 0).buffer(SILO_R + 0.15, 96))
        parts.append(Part(f"silo_hoop_{k + 1}", WS3, hoop, poses=[Pose((sx, sy, Z_TOP + z))],
                          note=f"Silo hoop band {k + 1} of 3, solid walnut ring 2.6 mm wide: slid down the tube to "
                               f"{z:.0f} mm above the yard (spacer stick) and glued (CA)."))
    for k, r in enumerate(SILO_DOME):
        parts.append(Part(f"silo_cap_{k + 1}", WS3, Point(0, 0).buffer(r, 64), poses=[Pose((sx, sy, z_cap + k * t3))],
                          note=f"Silo dome disc {k + 1} of 3 (solid walnut, r {r} mm): the stepped dome roof."))
    # hero
    hparts, hinfo = hero_parts()
    for nm, mat, shp, eng, pose, tabs, note in hparts:
        parts.append(Part(nm, mat, shp, engrave=eng if eng is not None and not eng.is_empty else None, poses=[pose],
                          note=note))
        for x, y, yw, w, t in tabs:
            (slots if nm in deep else shallow).append(tab_slot(x, y, yw, w, t))
    # fence
    fshp, fyaw, ftabs = fence_part()
    f = FENCE
    parts.append(Part("fence", MS3, fshp, poses=[vpose_t(f["x0"], f["y0"], Z_TOP, fyaw, t3, 0.0)],
                      note="White board fence, solid maple 3.2: five posts and two rails running back along the near side "
                           "of the field, between the yard and the crop rows. Two post tabs into the yard deck (glued)."))
    for u, w in ftabs:
        shallow.append(tab_slot(*plate_world(f["x0"], f["y0"], fyaw, u, 0.0), fyaw, w, t3))
    # field rows: three corn rows
    for k, ((cx, cy), L, h0, h1) in enumerate(ROWS):
        shp, tabs = corn_row(L, h0, h1, 1.3 * k + 0.7)
        yw = ROW_YAW
        parts.append(Part(f"field_row_{k + 1}", GRN, shp, poses=[vpose_t(cx, cy, Z_TOP, yw, tA, 0.0)],
                          note=f"Corn row {k + 1} of 3, opaque green cast acrylic (not engraved): separate corn "
                               "stalks (stem, two arching leaves, a forked tassel) on a low ground strip, open gaps "
                               "between them; the rows step back across the field, rising toward the back. Two tabs."))
        for u, w in tabs:
            shallow.append(tab_slot(*plate_world(cx, cy, yw, u, 0.0), yw, w, tA))
    # nameplate (on the plinth front face, like the bass anchor's)
    plate, txt = plate_geom()
    parts.append(Part("nameplate", MS3, plate, engrave=txt, poses=[vpose_t(0.0, -PY, 0.0, 0.0, t3, -t3 / 2)],
                      note=f"Nameplate, solid maple 3.2, {PLATE_W:.0f} x {PLATE_H:.0f}: '{plate_text()}' "
                           f"({PLATE_CAP} mm caps, Fraunces Medium), engraved dark. Glued on the walnut plinth's front "
                           "face, bottom flush with the plinth bottom; its top stands 5 mm above the yard."))
    text_geoms["nameplate"] = txt
    # base
    plinth = rrect(-PX, -PY, PX, PY, 12.0)
    step = rrect(-UX, -UY, UX, UY, 10.0)
    deck = rrect(-DX, -DY, DX, DY, 8.0)
    silo_hole = Point(sx, sy).buffer(SILO_R + 0.25, 96)
    sl = unary_union(slots + shallow)
    deck = deck.difference(sl).difference(silo_hole)
    step = step.difference(unary_union(slots))
    if NOSTEP:
        plinth = plinth.difference(unary_union(slots))
    lane = grass_engrave().intersection(deck.buffer(-1.5)).difference(sl.buffer(1.5))
    text_geoms["grass"] = lane
    parts += [
        Part("plinth", WS6, plinth, poses=[Pose((0, 0, 0))],
             note="Solid walnut plinth 210 x 140 (6.4 mm): the floor of every tab socket. Felt pads underneath."),
    ] + ([] if NOSTEP else [
        Part("plinth_step", WS3, step, poses=[Pose((0, 0, Z_UP))],
             note="Solid walnut step (3.2 mm), inset 4 mm: the tab sockets go through it; the silo stands on it."),
    ]) + [
        Part("yard_deck", MS3, deck, engrave=lane, poses=[Pose((0, 0, Z_DECK))],
             note="Solid maple yard deck (3.2 mm), inset 8 mm (the second step): grass tufts engraved; tab slots for "
                  "the barn, nest, hen, chick, fence, crop rows; the silo hole."),
    ]
    return parts, [], dict(text=text_geoms, hen=hinfo)


# ------------------------------------------------------------------ assembly / costing
ASSEMBLY = [
    "Workshop: Hen: glue the two yellow chicks on the walnut body inside their engraved locating outlines "
    "(acrylic-safe CA), and the two hidden walnut spacers (wing, head) inside theirs. Glue the one-piece maple overlay "
    "(head, cape, back and wing) on the spacers over the chicks, its back edge even with her outline (wood glue; "
    "10 min under a light weight), then the red comb and wattle on the maple head.",
    "Workshop: Yard chick: glue the yellow chick on its walnut backer, edges even (acrylic-safe CA).",
    "Workshop: Barn: cement the two red side walls between the red gables (acrylic cement, square on the plinth "
    "jig); glue the maple gable trim, double doors and loft door on the front gable and the window frames over the "
    "left-wall openings (acrylic-safe CA). Glue the four walnut roof planes on (lower planes first), then the cupola "
    "pair (B down over A) astride the ridge.",
    "Workshop: Silo: push the walnut plug into the tube top (a drop of epoxy), then glue the three dome discs on it, "
    "largest first, centred. Slide the three walnut hoops down the tube to 30, 60 and 90 mm above the bottom of the "
    "visible tube (a spacer stick) and wick a drop of CA under each.",
    "Customer (about 30 min in all for steps 5-10): Glue the walnut step on the plinth, edges even all round "
    "(4 mm reveal), then the maple yard deck on the step (8 mm reveal), slots over sockets; clamp 20 min.",
    "Customer: Corn rows, back to front, into their tab slots (a drop of CA in each), then the fence in front of them.",
    "Customer: Barn: push the four gable tabs into the yard slots (a drop of glue in each). Silo: drop it through the "
    "round hole onto the walnut step (a drop of CA).",
    "Customer: Nest box: front and back into their slots, then the two ends between them (wood glue on the corners); "
    "glue the hay mound behind the front, its tufts up.",
    "Customer: Hen: push her two leg tabs down through the nest into the yard (a drop of CA in each). The yard chick "
    "into its slot beside the nest, under her beak, facing her.",
    "Customer: Nameplate: glue the maple nameplate on the walnut plinth's front face, bottom flush, centred (wood "
    "glue; tape 20 min).",
]

EXTRAS_COST = 7.5
EXTRAS = (EXTRAS_COST, "Wood glue + acrylic-safe CA + acrylic cement (~$1.30), 4 felt pads (~$0.40), "
                       "260 x 190 x 180 box + die-cut foam with pockets for the hen, barn and silo (~$5.50), "
                       "care card (~$0.30) (ESTIMATE)")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


@product
def farmstead_diorama():
    parts, comps, info = build()
    n_pieces = sum(len(G.polys(p.shape)) * p.qty for p in parts)
    summary = ("Our Farm: about 210 x 140 mm and 135 mm tall. A layered walnut-and-maple mother hen sits in her "
               "nest box, one chick tucked under her wing, one peeking out in front of her, and bows her head to a "
               "third chick on the yard that looks up at her. Beside her a white fence and three green corn rows run "
               "back across the field; behind her a galvanized silo with walnut hoops and a red gambrel barn with "
               "white-trimmed doors and a walnut roof. Stepped solid walnut and maple base with a maple nameplate "
               "(name, EST. year).")
    return Product(
        SLUG, "Farmstead Diorama", PRICE, "home", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["1 x aluminium tube 1-1/4 in OD x 1/16 in wall, cut 115 mm, bead-blasted (the silo; bought, costed as a blank)",
                  "Wood glue + acrylic-safe CA + acrylic cement; 4 felt pads",
                  "Box with die-cut foam pockets for the hen, barn and silo"],
        assembly=ASSEMBLY,
        sample_text=plate_text(),
        personalization="Farm or family name and the year it was established (the maple nameplate). See "
                        "personalization.json.",
        process_notes=f"{len(parts)} distinct parts, {n_pieces} pieces.")


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(len(G.polys(p.shape)) * p.qty for p in parts), "pieces")
    for p in parts:
        print(f"  {p.name:18} {p.material:16} pieces {len(G.polys(p.shape))}  bbox "
              f"{p.shape.bounds[2] - p.shape.bounds[0]:6.1f} x {p.shape.bounds[3] - p.shape.bounds[1]:6.1f}")
