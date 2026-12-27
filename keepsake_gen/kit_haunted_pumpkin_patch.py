"""haunted-pumpkin-patch (anchor-class rebuild, replaces boo-sign): a frosted ghost rising out of an opened, glowing
jack-o'-lantern on a tiered pumpkin patch. Round 2 (pumpkin_r2_fixes.md), at 85 % of round 1's scale.

Design brief: 09_Ideabook/briefs/christmas_scenes_BRIEFS.md section 5; process: anchor_build_brief_1224.md.
Built new 12-25; it copies techniques (not files) from the truck and game-ball kits and edits nothing shared.

THE PUMPKINS have real round volume: each is a ring of radial half-fins (the ribs, one meridian profile each) in
through-coloured orange cast acrylic, held top and bottom by tabs in slotted orange discs (egg-crate construction),
CA-glued in the workshop and shipped assembled. One big open jack-o'-lantern (16 ribs), one medium (12), two small (8).

THE GHOST (round 3) is built like the pumpkins: twelve radial profile ribs of satin opal white (LED-diffusing)
cast acrylic round a vertical axis - a tall domed head, a bell-shaped sheet with a ragged hem, and the two side ribs
carrying arms flung up. The ribs stand on a hem disc (tabs) and lock round a crown disc inside the head (halving
joints). The face is cut into the head itself: a teardrop eye void through each of the two
cheek ribs either side of the face (30 deg off centre), each backed inside by a small black acrylic plate so it
reads as a dark eye; no mouth. The hem disc is scalloped so it hides under the ribs. Two broad smoke ribbons hang from the hem disc, swaying down and tapering
to nothing just above the jack-o'-lantern's mouth; they hide the rod. The ghost floats: its only support is the
3/16 in brass rod up its axis, epoxied in a 19.2 mm socket through the patch and both plinth layers beside
the tealight; the rod's tip
stops under a stop disc low in the sheet.

THE GLOW is one costed LED flicker tealight (LED only, never a real candle) inside the big pumpkin; it lights the
ribs from inside and the smoke ribbons and hem from below.

BASE: two solid-walnut plinth layers (12.8 mm front face with the brass name band), a maple patch layer with a
furrowed front edge and a walnut terrace: three steps, every pumpkin sunk 3.4 mm into its layer.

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
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "haunted-pumpkin-patch"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
MODEL_DIR = os.path.join(ROOT, "05_3D_Models", SLUG)
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
_COL = ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm; set at runtime)", "ponoko")
for key, label, render in [
        ("acrylic_orange_3", "Cast acrylic, orange 3 mm, opaque (through-coloured stock colour)", "orange_photo"),
        ("acrylic_green_3", "Cast acrylic, green 3 mm, opaque (through-coloured stock colour)", "paint_green_photo"),
        ("acrylic_black_3", "Cast acrylic, black 3 mm (through-coloured)", "black_metal"),
        ("acrylic_opal_3", "Cast acrylic, satin opal white 3 mm (LED-diffusing, ~50 % light transmission, satin both sides; through-coloured)", "acrylic_frost")]:
    MATERIALS.setdefault(key, dict(t=3.0, label=label, render=render, laser=True))
    costing.RATES.setdefault(key, _COL)
# solid walnut where an edge shows (walnut ply would show its pale core plies on every cut edge)
MATERIALS.setdefault("walnut_solid_6", dict(t=6.4, label='Solid black walnut 1/4" (6.4 mm), S2S, not ply',
                                            render="walnut", laser=True))
costing.RATES.setdefault("walnut_solid_6", ("Pololu", 14.0, 0.25, "ESTIMATE (solid hardwood 1/4 in: walnut ply "
                                            "$10/sqft + 40 %; cut as 6 mm hardwood)", "estimate"))

OR, GR, BK, FR = "acrylic_orange_3", "acrylic_green_3", "acrylic_black_3", "acrylic_opal_3"
WS, M6, BR = "walnut_solid_6", "maple_6", "brass_plate"
tA, tW = 3.0, 6.4

# ------------------------------------------------------------------ text (personalization: family name + year)
FAMILY = "RUIZ"
YEAR = "2027"
FONT_BAND = "fraunces_medium"
G.FONTS.setdefault(FONT_BAND, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
FONT_SIGN = "clean_bold"
BAND_CAP, SIGN_CAP = 6.0, 6.0
PRICE = 374          # Step 0: lowest whole $ at >= 52 % margin, batch 10 (haunted_pumpkin_patch_cost.py)


def band_text():
    return f"THE {FAMILY} FAMILY  \u00b7  {YEAR}"


def sign_text():
    return f"{FAMILY} / PATCH"


# ------------------------------------------------------------------ geometry helpers
def smooth(g, r=1.0):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def catmull(pts, n=8):
    """Catmull-Rom through the control points (ends repeated)."""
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
    """Organic stroke: ctrl = [(x, y, r), ...]; a smooth spine with a smoothly varying radius."""
    pts = catmull(ctrl, n)
    hulls = []
    for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
        hulls.append(MultiPoint(list(Point(x0, y0).buffer(max(r0, 0.3), 16).exterior.coords) +
                                list(Point(x1, y1).buffer(max(r1, 0.3), 16).exterior.coords)).convex_hull)
    return unary_union(hulls)


def ell(cx, cy, rx, ry, ang=0.0):
    return G.ellipse(cx, cy, rx, ry, 64, ang)


def hash01(*a):
    v = math.sin(sum((i + 1) * 12.9898 * x for i, x in enumerate(a)) + 78.233) * 43758.5453
    return v - math.floor(v)


# ------------------------------------------------------------------ poses
def vpose_t(cx, cy, z0, phi, t, yc=0.0):
    """Upright plate (local x along the plane, local y up, engraved face toward the rotated -Y), its mid-plane
    through (cx, cy) shifted yc along the rotated +Y; yaw phi (deg). Blender XYZ (90, 0, phi)."""
    a = math.radians(phi)
    dx, dy = -math.sin(a) * (yc + t / 2), math.cos(a) * (yc + t / 2)
    return Pose((cx + dx, cy + dy, z0), (90.0, 0.0, phi))


def vpose(cx, cy, z0, phi, yc=0.0):
    return vpose_t(cx, cy, z0, phi, tA, yc)


def group(poses, origin, yaw):
    """Place poses built in a local frame (origin 0, yaw 0) into the world."""
    a = math.radians(yaw)
    c, s = math.cos(a), math.sin(a)
    out = []
    for q in poses:
        x, y, z = q.loc
        out.append(Pose((origin[0] + c * x - s * y, origin[1] + s * x + c * y, origin[2] + z),
                        (q.rot[0], q.rot[1], q.rot[2] + yaw)))
    return out


# ------------------------------------------------------------------ the pumpkins (radial half-fin egg-crate)
class Pumpkin:
    def __init__(self, name, R, Hs, n, r_in, r_seat, tab_r0, tab_len, phase, open_top=False, r_open=0.0,
                 p=2.3, flat=0.55, dimple=2.0, ring_note=""):
        self.name, self.R, self.Hs, self.n, self.r_in, self.r_seat = name, R, Hs, n, r_in, r_seat
        self.tab_r0, self.tab_len, self.phase, self.open_top, self.r_open = tab_r0, tab_len, phase, open_top, r_open
        self.p, self.dimple = p, dimple
        self.zc = tA + Hs * (1 - flat ** p) ** (1 / p)       # the ribs stand on the bottom disc (z = 3)
        self.top = self.zc + Hs
        self.z_t = self.ztop(r_seat) - tA - dimple            # seat of the top disc / rim ring
        self.r_bot = max(tab_r0 + tab_len + 2.5, flat * R)    # bottom disc radius (about the contact patch)
        self.r_hole = self.r_at(tW) + 1.0                    # hole in the layer it sinks through
        self.r_bot_hole = 23.8 if open_top else 0.0           # the big pumpkin's disc is a ring round the tealight + rod

    def ztop(self, r):
        return self.zc + self.Hs * max(0.0, 1 - (r / self.R) ** self.p) ** (1 / self.p)

    def r_at(self, z):
        """Rib radius at height z above the disc bottom."""
        u = abs(z - self.zc) / self.Hs
        return self.R * max(0.0, 1 - u ** self.p) ** (1 / self.p) if u < 1 else 0.0

    def fin(self, k):
        R = self.R * (1 + 0.035 * (hash01(k, self.R) - 0.5))
        pts = []
        for i in range(181):
            t = -math.pi / 2 + math.pi * i / 180
            c, s = math.cos(t), math.sin(t)
            r = R * abs(c) ** (2 / self.p)
            z = self.zc + self.Hs * math.copysign(abs(s) ** (2 / self.p), s)
            pts.append((r, z))
        prof = Polygon([(0, self.zc - self.Hs)] + pts + [(0, self.zc + self.Hs)])
        g = prof.intersection(box(self.r_in, tA, R + 2, self.top + 2))
        g = g.difference(box(self.r_in - 1, self.z_t, self.r_seat, self.top + 5))
        a0, a1 = self.tab_r0, self.tab_r0 + self.tab_len
        g = unary_union([g, box(a0, 0.0, a1, tA + 0.01), box(a0, self.z_t - 0.01, a1, self.z_t + tA)])
        return smooth(largest(g), 0.6)

    def angles(self):
        return [self.phase + 360.0 * k / self.n for k in range(self.n)]

    def disc_slots(self):
        a0, a1 = self.tab_r0 - SC / 2, self.tab_r0 + self.tab_len + SC / 2
        out = []
        for ang in self.angles():
            s = box(a0, -(tA + SC) / 2, a1, (tA + SC) / 2)
            out.append(affinity.rotate(s, ang, origin=(0, 0)))
        return unary_union(out)

    def parts(self, centre, z0, yaw, stem=True, extra_ring_slots=None):
        cx, cy = centre
        out = []
        fin_poses = []
        shapes = {}
        for k, ang in enumerate(self.angles()):
            # every rib is its own outline family (four slightly different outlines, irregular like a real pumpkin)
            shapes.setdefault(k % 4, (self.fin(k % 4), []))[1].append(vpose_t(0, 0, z0, ang, tA))
        for key, (shp, poses) in shapes.items():
            out.append(Part(f"{self.name}_rib{key + 1}", OR, shp, poses=group(poses, (cx, cy, 0), yaw),
                            note=f"Orange rib (one meridian of the pumpkin), tab top and bottom; {len(poses)} of "
                                 f"the {self.n} ribs use this outline (the four outlines differ a little)."))
        slots = self.disc_slots()
        bot = Point(0, 0).buffer(self.r_bot, 96).difference(slots)
        if self.r_bot_hole:
            bot = bot.difference(Point(0, 0).buffer(self.r_bot_hole, 96))
        out.append(Part(f"{self.name}_disc_bottom", OR, bot, poses=group([Pose((0, 0, z0))], (cx, cy, 0), yaw),
                        note="Orange bottom disc: the ribs' lower tabs drop into its radial slots." +
                             (" Open centre: the LED tealight and the ghost's brass rod stand inside it." if self.r_bot_hole else "")))
        top_r = self.r_seat
        top = lobed(top_r, self.n, 0.06, self.phase + 180.0 / self.n).difference(slots)
        if self.open_top:
            top = Point(0, 0).buffer(top_r, 128).difference(slots)     # the cut rim: a clean circle
            top = top.difference(Point(0, 0).buffer(self.r_open, 96))
            note = ("Orange rim ring (the cut rim of the opened jack-o'-lantern, 50 mm mouth): the rib tabs. The ghost's "
                    "brass rod and its smoke rise through the mouth without touching it.")
        else:
            top = top.difference(box(-STEM_T / 2 - SC / 2, -STEM_W / 2 - SC / 2, STEM_T / 2 + SC / 2,
                                     STEM_W / 2 + SC / 2))
            note = "Orange top disc, set 2 mm down in the ribs (the dimple): the rib tabs and the stem's mortise."
        out.append(Part(f"{self.name}_disc_top", OR, top, poses=group([Pose((0, 0, z0 + self.z_t))], (cx, cy, 0), yaw),
                        note=note))
        if stem and not self.open_top:
            out.append(Part(f"{self.name}_stem", WS, stem_shape(self.Hs),
                            poses=group([vpose_t(0, 0, z0 + self.z_t, 25.0 + self.phase, tW)], (cx, cy, 0), yaw),
                            note="Solid walnut stem, a curved stalk; its tab is glued in the top disc's mortise."))
        return out


STEM_T, STEM_W = 6.4, 8.0


def lobed(r, n, depth, phase):
    pts = []
    for i in range(360):
        a = 2 * math.pi * i / 360
        rr = r * (1 - depth * (0.5 - 0.5 * math.cos(n * (a - math.radians(phase)))))
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    return Polygon(pts)


def stem_shape(Hs):
    h = 0.42 * Hs + 6.0
    spine = [(0, 0, STEM_W / 2), (0.5, h * 0.35, 3.6), (2.5, h * 0.7, 3.2), (6.0, h * 0.92, 3.0), (9.5, h, 2.6)]
    g = sweep(spine, 6)
    g = unary_union([g, box(-STEM_W / 2, -tA, STEM_W / 2, 0.5)]).intersection(box(-20, -tA, 30, 60))
    return smooth(g, 0.5)


# ------------------------------------------------------------------ the ghost: a radial opal-rib egg-crate on a brass rod
# Ghost frame: origin on the ghost's axis (= the rod) at the hem disc's underside, -Y = the face, Z up.
ROD = 4.7625                    # 3/16 in brass rod (stiff over its ~180 mm free length)
ROD_HOLE = 4.9
ROD_LOCAL = (0.0, 0.0)          # the rod runs up the ghost's axis
N_RIB = 12
RIB_TH = [30.0 * k for k in range(N_RIB)]             # rib angle from the face direction; 90 / 270 = the arm ribs
R_IN = 8.0                      # rib inner edge (12 ribs x 3 mm still clear each other at r 8)
ZH, RH, HZ = 58.0, 18.0, 23.0   # head: ellipsoid centre z, radius, half-height
Z_CROWN = 52.0                  # crown disc (halving joint, inside the head)
Z_STOP = 16.0                   # stop disc low in the sheet (halving joint): the rod's blind stop
CROWN_R, CROWN_MID = 15.0, 10.5
HEM_R = 17.0                    # hem disc radius (hidden under the ribs)
HEM_TAB = (11.0, 14.5)          # ribs' bottom tabs, radial span
EYE = dict(bulb=(13.6, 58.5, 2.3), tip=(14.3, 65.5, 0.8))   # eye void in the +/-30 deg ribs (r, z, radius)
BACKER_R0 = 12.6                # the black eye backers stay outside r 12.6 (clear of the neighbouring rib)
RIBBON_Y = (-6.5, 6.5)          # smoke ribbons: planes parallel to the face, in front of / behind the rod
RIBBON_TAB = 2.6                # half-width of the ribbon's tab (and of the front ribbon's veil up to the stop disc)
FRONT_WEDGE = 22.0              # discs are cut back inside r 7.5 within +/-22 deg of the face (the open front gap)


def body_r(z):
    """Ghost silhouette radius at height z (ghost frame): a bell-shaped sheet under a tall domed head."""
    if z >= ZH:
        u = (z - ZH) / HZ
        return RH * math.sqrt(max(0.0, 1 - u * u))
    return RH + (ZH - z) * 0.10 + 3.5 * math.exp(-(z - tA) / 7.0)


def rib_outline(k):
    th = RIB_TH[k]
    side = abs(((th + 180.0) % 360.0) - 180.0)            # 0 = front, 180 = back
    fold = 1.0 + 0.09 * (hash01(k, 2.0) - 0.5) * 2.0       # the sheet's folds: every rib a little different
    tail = 2.0 + 9.0 * hash01(k, 5.0)                       # ragged hem: each rib's outer corner hangs lower
    zs = [tA + i * 0.5 for i in range(int((ZH + HZ - tA) / 0.5) + 1)]
    out = []
    for z in zs:
        f = fold if z < ZH - 6 else fold + (1 - fold) * min(1.0, (z - ZH + 6) / 10.0)
        if 20.0 < side < 40.0 and z > ZH - 12:              # the eye ribs keep the full head round the eyes
            f = 1.0
        r = body_r(z) * f
        if r < R_IN + 0.6:
            break
        out.append((r, z))
    r_hem = out[0][0]
    pts = [(R_IN, tA), (HEM_R + 2.5, tA), (r_hem + 1.0, tA - tail), (r_hem, tA + 1.0)] + out[1:]
    pts += [(R_IN, out[-1][1])]
    g = Polygon(pts).buffer(0)
    if 80.0 < side < 100.0:                                 # the arm ribs: arms flung up and out
        arm = sweep([(13.0, 38.0, 7.5), (22.0, 50.0, 6.5), (29.5, 62.0, 5.6), (33.5, 72.0, 4.8), (35.0, 78.0, 3.6)], 8)
        g = unary_union([g, arm])
    g = smooth(largest(g), 1.2)
    g = g.intersection(box(R_IN, -20, 80, 200))
    # crown halving notch (open toward the axis) and the hem disc's bottom tabs
    for zc in (Z_CROWN, Z_STOP):
        g = g.difference(box(R_IN - 1, zc - SC / 2, CROWN_MID + SC / 2, zc + tA + SC / 2))
    if side > 1.0:                                          # the 0 deg rib has no hem tab: the front stays clear
        g = unary_union([g, box(HEM_TAB[0], 0.0, HEM_TAB[1], tA + 0.01)])
    g = largest(g)
    if 20.0 < side < 40.0:                                  # the eyes: through the two cheek ribs either side of the face
        g = g.difference(eye_void())
    return g


def eye_void():
    (r0, z0, a0), (r1, z1, a1) = EYE["bulb"], EYE["tip"]
    return sweep([(r0, z0, a0), ((r0 + r1) / 2 - 0.1, (z0 + z1) / 2, (a0 + a1) / 2 + 0.2), (r1, z1, a1)], 8)


def backer_outline():
    return smooth(eye_void().buffer(1.8).intersection(box(BACKER_R0, 0, 40, 100)), 0.5)


def ribbon_outline(i):
    """A smoke ribbon: broad under the hem, swaying down and tapering to nothing (no curl)."""
    L = SMOKE_L[i]
    if i == 0:   # the front ribbon runs on down into the jack-o'-lantern's mouth, covering the rod to the tealight
        spine = [(0.0, 2.0, 17.0), (-3.5, -0.2 * L, 13.0), (3.0, -0.42 * L, 9.0), (-1.5, -0.62 * L, 5.5),
                 (0.5, -0.82 * L, 3.6), (0.0, -L + 2.4, 2.4)]
    else:
        spine = [(1.0, 2.0, 15.0), (4.0, -13.0, 11.0), (-3.0, -30.0, 7.0), (2.0, -44.0, 3.8), (-0.5, -L + 1.0, 1.0)]
    g = sweep(spine, 8).intersection(box(-60, -L - 5, 60, 0.0))
    g = smooth(g, 0.8)
    top = Z_STOP - 0.6 if i == 0 else tA      # the front ribbon's veil rises through the hem slot and hides the rod
    return unary_union([g, box(-RIBBON_TAB, -0.5, RIBBON_TAB, top)])


SMOKE_L = [80.0, 58.0]   # the front length is set in build() to reach the tealight


def front_cut(g):
    """Cut a disc back inside r 7.5 across the open front gap (within FRONT_WEDGE of the face)."""
    a = math.radians(FRONT_WEDGE)
    wedge = Polygon([(0, 0), (-40 * math.sin(a), -40 * math.cos(a)), (0, -40), (40 * math.sin(a), -40 * math.cos(a))])
    return g.difference(wedge.difference(Point(0, 0).buffer(R_IN - 0.5, 64)))


def ghost_parts():
    """Parts in the ghost frame, the rod's top (ghost frame z), and stats."""
    out = []
    for k, th in enumerate(RIB_TH):
        side = abs(((th + 180.0) % 360.0) - 180.0)
        kind = "arm rib" if 80 < side < 100 else ("eye rib (a teardrop eye void through it)" if 20 < side < 40 else "rib")
        out.append(Part(f"ghost_rib_{k + 1:02d}", FR, rib_outline(k), poses=[vpose_t(0, 0, 0, th - 90.0, tA)],
                        note=f"Opal ghost {kind}, one meridian of the sheet at {th:.0f} deg from the face: bottom tab "
                             f"into the hem disc, crown notch onto the crown disc; ragged hem corner."))
    # hem disc: rib tab slots, ribbon tab slots, rod hole
    slots = []
    for th in RIB_TH[1:]:
        s = box(HEM_TAB[0] - SC / 2, -(tA + SC) / 2, HEM_TAB[1] + SC / 2, (tA + SC) / 2)
        slots.append(affinity.rotate(s, th - 90.0, origin=(0, 0)))
    for y in RIBBON_Y:
        slots.append(box(-RIBBON_TAB - SC / 2, y - (tA + SC) / 2, RIBBON_TAB + SC / 2, y + (tA + SC) / 2))
    lobes = [affinity.rotate(box(8.0, -3.6, HEM_TAB[1] + 2.2, 3.6), th - 90.0, origin=(0, 0)) for th in RIB_TH[1:]]
    rslots = [box(-RIBBON_TAB, y - tA / 2, RIBBON_TAB, y + tA / 2).buffer(2.1, join_style=2) for y in RIBBON_Y]
    core = front_cut(Point(0, 0).buffer(10.6, 96))
    hem = smooth(unary_union([core] + lobes + rslots), 1.0)      # scalloped: hides under the ribs
    hem = hem.difference(unary_union(slots)).difference(Point(0, 0).buffer(ROD_HOLE / 2, 32))
    out.append(Part("ghost_hem_disc", FR, hem, poses=[Pose((0, 0, 0))],
                    note="Opal hem disc under the sheet: the twelve ribs' bottom tabs, the two smoke ribbons' tabs and "
                         "the brass rod's hole."))
    cslots = [affinity.rotate(box(CROWN_MID - SC / 2, -(tA + SC) / 2, CROWN_R + 1, (tA + SC) / 2), th - 90.0,
                              origin=(0, 0)) for th in RIB_TH]
    crown = Point(0, 0).buffer(CROWN_R, 96).difference(unary_union(cslots))
    crown = unary_union([front_cut(crown), box(-1.5, -CROWN_MID, 1.5, 0)])   # a tongue inside the 0 deg rib's notch
    out.append(Part("ghost_crown_disc", FR, largest(crown), poses=[Pose((0, 0, Z_CROWN))],
                    note="Opal crown disc inside the head (halving joints with the ribs, slid in radially): locks the "
                         "rib ring at the top."))
    out.append(Part("ghost_stop_disc", FR, largest(crown), poses=[Pose((0, 0, Z_STOP))],
                    note="Opal stop disc low in the sheet (same halving joints): the rod's blind stop - the ghost rests "
                         "on the rod's tip, guided 16 mm lower by the hem disc's hole, so no brass shows in the body."))
    for k, th in enumerate(RIB_TH):
        side = abs(((th + 180.0) % 360.0) - 180.0)
        if 20.0 < side < 40.0:
            sgn = 1.0 if 0 < (th % 360.0) < 180.0 else -1.0      # glued on the rib face away from the viewer
            out.append(Part(f"ghost_eye_backer_{'R' if sgn > 0 else 'L'}", BK, backer_outline(),
                            poses=[vpose_t(0, 0, 0, th - 90.0, tA, yc=sgn * tA)],
                            note="Black acrylic eye backer CA-glued inside the head on the eye rib's inner face: "
                                 "the teardrop void reads as a dark eye."))
    for i, y in enumerate(RIBBON_Y):
        out.append(Part(f"ghost_smoke_{i + 1}", FR, ribbon_outline(i), poses=[vpose_t(0, 0, 0, 0.0, tA, yc=y)],
                        note="Opal smoke ribbon hanging from the hem disc, swaying down and tapering to nothing just "
                             "above the jack-o'-lantern's mouth; hides the rod from the front."))
    rod_top = Z_STOP - 0.5
    return out, rod_top, dict(ribs=N_RIB, opal_pieces=len(out))


# ------------------------------------------------------------------ green: palmate leaves (leaning back) and vine curls
LEAF_LEAN = 35.0


def leaf_shape(s=1.0):
    petals = []
    for ang, L in [(90, 19), (50, 16), (130, 16), (14, 12), (166, 12)]:
        a = math.radians(ang)
        tip = (L * s * math.cos(a), 3 * s + L * s * math.sin(a))
        nrm = (-math.sin(a), math.cos(a))
        w = 5.2 * s
        mid = (0.55 * tip[0], 3 * s + 0.55 * (tip[1] - 3 * s))
        petals.append(Polygon([(0, 3 * s), (mid[0] + nrm[0] * w, mid[1] + nrm[1] * w), tip,
                               (mid[0] - nrm[0] * w, mid[1] - nrm[1] * w)]))
    g = smooth(unary_union(petals + [Point(0, 5 * s).buffer(7 * s, 32)]), 0.9 * s)
    inner = g.buffer(-3.0)
    veins = unary_union([affinity.rotate(box(-0.6, 5 * s, 0.6, 30 * s), a - 90, origin=(0, 4 * s))
                         for a in (90, 50, 130)])
    g = g.difference(veins.intersection(inner))
    stalk = box(-2.0, -2.0, 2.0, 4 * s)
    tab = box(-3.0, -2.0 - 8.0, 3.0, -2.0)
    return unary_union([g, stalk, tab])


def curl_shape(s=1.0, flip=False):
    spine = [(0, 0, 2.6), (2, 10 * s, 2.4), (-3, 22 * s, 2.2), (4, 32 * s, 2.0), (12 * s, 34 * s, 1.8),
             (14 * s, 26 * s, 1.6), (8 * s, 23 * s, 1.5), (7 * s, 28 * s, 1.5)]
    g = sweep(spine, 8)
    g = unary_union([g, box(-3.0, -tW, 3.0, 0.5)]).buffer(0.0)
    if flip:
        g = affinity.scale(g, -1, 1, origin=(0, 0))
    return g


def leaf_pose(x, y, z, yaw):
    a = math.radians(yaw)
    rx = math.radians(90.0 - LEAF_LEAN)
    n = (0.0, -math.sin(rx), math.cos(rx))                      # the plate's thickness direction (local +z)
    nx, ny = n[0] * math.cos(a) - n[1] * math.sin(a), n[0] * math.sin(a) + n[1] * math.cos(a)
    return Pose((x - 1.5 * nx, y - 1.5 * ny, z + 2.0 * math.cos(math.radians(LEAF_LEAN)) - 1.5 * n[2]),
                (90.0 - LEAF_LEAN, 0.0, yaw))


def bat_shape():
    body = ell(0, 0, 6, 9)
    head = Point(0, 10).buffer(4.5, 32)
    ears = unary_union([Polygon([(-4, 11), (-2.5, 18), (-0.8, 13)]), Polygon([(4, 11), (2.5, 18), (0.8, 13)])])
    wing = Polygon([(3, 4), (12, 9), (22, 12), (30, 9), (28, 3), (24, -1), (19, 1), (15, -4), (10, -1), (4, -4)])
    wings = unary_union([wing, affinity.scale(wing, -1, 1, origin=(0, 0))])
    return smooth(unary_union([body, head, ears, wings]), 0.6)


BAT_PIN, BAT_PIN_HOLE = 2.381, 2.5     # 3/32 in brass rod


def bat_layers(s):
    g = affinity.scale(bat_shape(), s, s, origin=(0, 0))
    a = g.difference(box(-BAT_PIN_HOLE / 2, -30, BAT_PIN_HOLE / 2, 4.0))   # channel 13 mm up into the body
    return a, g


# ------------------------------------------------------------------ the base (85 % of round 1)
PX, PY = 111.0, 72.0
Z_P1, Z_P2, Z_MAPLE, Z_TMID = 0.0, 6.4, 12.8, 19.2


def rrect(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r).buffer(r, quad_segs=16)


def wavy_front(x0, x1, y_front, amp, period, back, r=8.0, phase=0.0):
    pts = [(x, y_front + amp * math.sin(2 * math.pi * (x - x0) / period + phase)) for x in
           [x0 + (x1 - x0) * i / 120 for i in range(121)]]
    g = Polygon(pts + [(x1, back), (x0, back)])
    return g.buffer(-r).buffer(r, quad_segs=16)


BIG_C = (-12.0, 18.0)
GHOST_YAW = -22.0               # the face turned to the 3/4 camera
ROD_R = 21.6                    # rod axis from the big pumpkin's axis: between the tealight (r 19) and the ribs (r 24)
PUMPKINS = [  # name, centre, level, R, Hs, n, r_in, r_seat, tab_r0, tab_len, phase, flat
    ("pk_big", BIG_C, "tmid", 47.6, 31.5, 16, 24.0, 34.0, 27.5, 4.0, 11.25, 0.70),
    ("pk_mid", (-80.0, -36.0), "maple", 30.6, 20.4, 12, 9.0, 16.5, 10.0, 4.0, 7.0, 0.55),
    ("pk_small_c", (36.0, -40.0), "maple", 21.25, 14.5, 8, 6.5, 14.0, 8.0, 3.5, 22.5, 0.55),
    ("pk_small_l", (-30.0, -52.0), "maple", 18.7, 12.75, 8, 6.5, 13.5, 8.0, 3.0, 10.0, 0.55),
]
LEVEL_Z = {"tmid": Z_TMID, "maple": Z_MAPLE}     # the disc rests on top of the layer under the holed one
LZ = {"maple": Z_MAPLE + tW, "tmid": Z_TMID + tW}
LEAVES = [  # x, y, yaw, scale, level
    (68.0, -52.0, -30.0, 0.9, "maple"), (86.0, 10.0, -20.0, 1.0, "tmid"), (-74.0, 28.0, -10.0, 1.0, "tmid"),
    (4.0, -56.0, -25.0, 0.8, "maple"), (-96.0, -2.0, -40.0, 0.85, "maple")]
CURLS = [  # x, y, yaw, scale, flip, level
    (-8.0, -64.0, -20.0, 0.9, False, "maple"), (60.0, -62.0, -20.0, 0.85, True, "maple"),
    (-56.0, -62.0, 10.0, 0.75, False, "maple"), (40.0, 46.0, -20.0, 0.9, True, "tmid"),
    (-92.0, 40.0, -30.0, 0.85, False, "tmid")]
BATS = [(66.0, 54.0, 168.0, -14.0, 1.0), (92.0, 40.0, 132.0, 18.0, 0.8)]  # rod x, y, bat centre z, yaw, scale
SIGN = (80.0, -46.0, -8.0)


def build():
    parts, comps = [], []
    text_geoms = {}
    pk_objs = []
    holes = {"maple": [], "tmid": []}
    for nm, c, lvl, R, Hs, n, r_in, r_seat, t0, tl, ph, fl in PUMPKINS:
        big = nm == "pk_big"
        pk = Pumpkin(nm, R, Hs, n, r_in, r_seat, t0, tl, ph, open_top=big, r_open=25.0 if big else 0.0, flat=fl)
        z0 = LEVEL_Z[lvl]
        parts += pk.parts(c, z0, 0.0)
        holes[lvl].append(Point(c).buffer(pk.r_hole, 96))
        pk_objs.append((nm, pk, c, z0, lvl))
        if big:
            big_pk, big_z0 = pk, z0

    # ---- the ghost, floating on its rod
    rim_top = big_z0 + big_pk.z_t + tA
    z_g = rim_top + SMOKE_L[1] + 4.0                 # the back ribbon's tip stops 4 mm above the rim: it floats
    TEA_TOP = Z_MAPLE + tW + 16.0
    SMOKE_L[0] = z_g - (TEA_TOP + 3.0)               # the front ribbon reaches down to just above the tealight
    gparts, rod_top, ginfo = ghost_parts()
    a = math.radians(GHOST_YAW)
    rot = lambda v: (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a))
    rod_xy = tuple(BIG_C[i] + rot((0.0, ROD_R))[i] for i in range(2))
    gc = tuple(rod_xy[i] - rot(ROD_LOCAL)[i] for i in range(2))
    for p in gparts:
        p.poses = group(p.poses, (gc[0], gc[1], z_g), GHOST_YAW)
    parts += gparts
    rod_len = z_g + rod_top - Z_P1
    comps.append(Component("ghost_rod", "cyl", (ROD / 2, rod_len), "brass", [Pose((rod_xy[0], rod_xy[1], Z_P1))]))

    # ---- base layers
    def clear_of(shape, lvl, z_bot):
        for nm, pk, c, z0, plvl in pk_objs:
            if plvl == lvl or z0 >= z_bot + tW:
                continue
            r = max(pk.r_at(z_bot - z0), pk.r_at(z_bot + tW - z0)) + 2.0
            shape = shape.difference(Point(c).buffer(r, 96))
        return largest(shape)

    plinth = rrect(-PX, -PY, PX, PY, 12.0)
    maple = wavy_front(-PX + 6, PX - 6, -PY + 7.5, 1.9, 44.0, PY - 6, r=8.0)
    tmid = wavy_front(-PX + 12, PX - 12, -22.0, 5.0, 82.0, PY - 12, r=9.0, phase=0.6)
    tmid = clear_of(tmid, "tmid", Z_TMID)

    def tab_slot(x, y, yaw, w, t, dy=0.0):
        s = box(-w / 2 - SC / 2, -t / 2 - SC / 2 + dy, w / 2 + SC / 2, t / 2 + SC / 2 + dy)
        return affinity.translate(affinity.rotate(s, yaw, origin=(0, 0)), x, y)

    slots = {"maple": [], "tmid": []}
    for x, y, yaw, s, lvl in LEAVES:                 # a leaning tab needs a 9.5 mm slot (35 deg through 6.4 mm)
        slots[lvl].append(tab_slot(x, y, yaw, 6.0, 9.2, dy=-2.6))
    for x, y, yaw, s, fl, lvl in CURLS:
        slots[lvl].append(tab_slot(x, y, yaw, 6.0, tA))
    sx, sy, syaw = SIGN
    slots["maple"].append(tab_slot(sx, sy, syaw, 8.0, tW))
    bat_holes = [Point(x, y).buffer(BAT_PIN_HOLE / 2, 24) for x, y, *_ in BATS]
    rod_hole = Point(rod_xy).buffer(ROD_HOLE / 2, 24)
    maple = maple.difference(unary_union(holes["maple"] + slots["maple"] + bat_holes + [rod_hole]))
    tmid = tmid.difference(unary_union(holes["tmid"] + slots["tmid"] + bat_holes))
    plinth_up = plinth.difference(rod_hole)
    plinth_lo = plinth.difference(rod_hole)

    bt = band_text()
    BAND_W, BAND_H = 190.0, 10.0
    txt = G.text(bt, FONT_BAND, BAND_CAP, 0.0, 0.0, "center", 0.4)
    tb = txt.bounds
    assert tb[2] - tb[0] < BAND_W - 8, f"band text {tb[2] - tb[0]:.1f} mm too long"
    txt = affinity.translate(txt, 0, BAND_H / 2 - (tb[1] + tb[3]) / 2)
    band = box(-BAND_W / 2, 0, BAND_W / 2, BAND_H)
    text_geoms["name_band"] = txt
    parts += [
        Part("plinth_lower", WS, plinth_lo, poses=[Pose((0, 0, Z_P1))],
             note="Solid walnut plinth, lower layer (rounded rectangle 222 x 144): the floor of the bat sockets; the "
                  "bottom third of the ghost rod's 19.2 mm socket (a felt dot caps it underneath)."),
        Part("plinth_upper", WS, plinth_up, poses=[Pose((0, 0, Z_P2))],
             note="Solid walnut plinth, upper layer, flush: a 12.8 mm front face for the band; the ghost rod's "
                  "socket hole (with the patch layer and the lower plinth: a 19.2 mm socket)."),
        Part("patch_maple", M6, maple, poses=[Pose((0, 0, Z_MAPLE))],
             note="Maple patch layer, inset 6 mm, softly furrowed front edge: holes for three pumpkin discs, the rod "
                  "socket and the bat sockets; slots for leaves, vine curls and the signpost."),
        Part("terrace_mid", WS, tmid, poses=[Pose((0, 0, Z_TMID))],
             note="Solid walnut terrace with a rolling front edge, cut back round the pumpkins below: the big "
                  "pumpkin's hole (its disc, the tealight and the rod stand on the maple) and the bat sockets "
                  "(with the maple: 12.8 mm blind)."),
        Part("name_band", BR, band, engrave=txt, cut=False,
             poses=[Pose((0, -PY, (tW * 2 - BAND_H) / 2), (90.0, 0.0, 0.0))],
             note=f"Brass band {BAND_W:.0f} x {BAND_H:.0f} x 0.8 mm (bought engraving-brass blank, sheared), marked "
                  f"dark by fibre laser: '{bt}' ({BAND_CAP} mm caps). Thin CA on the plinth's flat front face."),
    ]

    leaf_groups = {}
    for x, y, yaw, s, lvl in LEAVES:
        leaf_groups.setdefault(s, []).append(leaf_pose(x, y, LZ[lvl], yaw))
    for i, (s, poses) in enumerate(sorted(leaf_groups.items())):
        parts.append(Part(f"leaf_{i + 1}", GR, leaf_shape(s), poses=poses,
                          note="Green palmate pumpkin leaf (five pointed lobes, cut veins), leaning back 35 deg low "
                               "over the soil; its tab leans in a 9.5 mm slot (glued)."))
    curl_groups = {}
    for x, y, yaw, s, fl, lvl in CURLS:
        curl_groups.setdefault((s, fl), []).append(vpose(x, y, LZ[lvl], yaw))
    for i, ((s, fl), poses) in enumerate(sorted(curl_groups.items())):
        parts.append(Part(f"vine_curl_{i + 1}", GR, curl_shape(s, fl), poses=poses,
                          note="Green vine tendril curling up out of the patch (3 mm stroke at its thinnest)."))

    st = sign_text()
    l1 = G.text(FAMILY, FONT_SIGN, SIGN_CAP, 0.0, 0.0, "center", 0.4)
    l2 = G.text("PATCH", FONT_SIGN, SIGN_CAP, 0.0, 0.0, "center", 0.4)
    b1, b2 = l1.bounds, l2.bounds
    BW, BH = max(44.0, b1[2] - b1[0] + 10.0, b2[2] - b2[0] + 10.0), 24.0
    board = box(-BW / 2, 0, BW / 2, BH).buffer(-2.0).buffer(2.0)
    l1 = affinity.translate(l1, 0, 16.5 - (b1[1] + b1[3]) / 2)
    l2 = affinity.translate(l2, 0, 7.5 - (b2[1] + b2[3]) / 2)
    stxt = unary_union([l1, l2])
    text_geoms["sign_board"] = stxt
    post = unary_union([box(-3.5, -tW, 3.5, 54.0), Polygon([(-3.5, 54), (0, 57.5), (3.5, 54)])])
    parts.append(Part("sign_post", WS, post, poses=[vpose_t(sx, sy, Z_MAPLE + tW, syaw, tW)],
                      note="Solid walnut signpost (tab through the patch layer onto the plinth)."))
    a2 = math.radians(syaw)
    bq = vpose_t(sx + math.sin(a2) * tW, sy - math.cos(a2) * tW, Z_MAPLE + tW + 27.0, syaw, tW)
    parts.append(Part("sign_board", M6, board, engrave=stxt, poses=[Pose(bq.loc, (90.0, -4.0, syaw))],
                      note=f"Maple sign board glued crooked (4 deg) on the post's front: '{st}' (two lines) engraved dark "
                           f"({SIGN_CAP} mm caps)."))

    for i, (x, y, zc, yaw, s) in enumerate(BATS):
        la, lb = bat_layers(s)
        parts.append(Part(f"bat_{i + 1}_front", BK, la, poses=[vpose(x, y, zc, yaw, 0.0)],
                          note="Black bat, front layer: a 13 mm channel up into the body takes the 3/32 in brass pin."))
        parts.append(Part(f"bat_{i + 1}_back", BK, lb, poses=[vpose(x, y, zc, yaw, tA)],
                          note="Black bat, back layer, laminated on the front one (CA), closing the pin channel."))
        comps.append(Component(f"bat_pin_{i + 1}", "cyl", (BAT_PIN / 2, zc + 4.0 * s - Z_MAPLE - 0.5), "brass",
                               [Pose((x, y, Z_MAPLE))]))
    comps.append(Component("led_tealight", "cyl", (19.0, 16.0), "cream", [Pose((BIG_C[0], BIG_C[1], Z_MAPLE + tW))]))
    comps.append(Component("led_flame", "cyl", (3.2, 9.0), "cream", [Pose((BIG_C[0], BIG_C[1], Z_MAPLE + tW + 16.0))]))
    return parts, comps, dict(text=text_geoms, ghost=ginfo, rod=dict(xy=rod_xy, len=rod_len, z_g=z_g),
                              big_top=big_z0 + big_pk.top)


ASSEMBLY = [
    "Workshop (before shipping; CA = thin acrylic-safe cyanoacrylate): Pumpkins (4): drop each rib's bottom tab into its bottom disc, set the top disc / rim ring on the top tabs, "
    "wick thin CA into every joint; glue each walnut stem into its mortise. They ship assembled.",
    "Workshop: Ghost eyes: glue the two black eye backers onto the two eye ribs (30 deg either side of the face) with thin CA "
    "BEFORE the ribs go into the egg-crate - the backer goes on the rib face that will be inside the head.",
    "Workshop: Ghost egg-crate: slide the eleven tabbed ribs into the hem disc; slide the crown disc and the stop disc in "
    "radially through the ribs' halving notches; add the 0 deg rib last (its notches take the discs' front tongues); "
    "wick CA into every joint.",
    "Workshop: Smoke: push the front ribbon's veil up through its hem slot until the ribbon's top meets the hem disc, and "
    "the back ribbon's tab into its slot; CA both.",
    "Workshop: Bats: CA each bat's back layer onto its front layer, closing the pin channel; CA a 3/32 in brass pin into "
    "each channel.",
    "Workshop: Brass band: mark the text dark by fibre laser (Cermark-type marking compound on bright brass, or ablate a "
    "black-lacquered brass blank), shear to 190 x 10 mm.",
    "Customer (about 100 min in all for steps 7-15): Glue the lower and upper walnut plinth layers face to face with wood glue, rod holes aligned (a 4.9 mm drill "
    "bit through both holes keeps them true); clamp 20 min.",
    "Customer: Glue the maple patch layer on top (rod hole and bat holes aligned), then the walnut terrace; clamp 20 min.",
    "Customer: Epoxy the 3/16 in brass rod into its 19.2 mm socket through the three layers; stand it plumb and let it set "
    "(5-minute epoxy); stick the felt dot over the socket underneath and the four felt pads at the corners.",
    "Customer: Set the tealight (LED only, never a real candle) in the big pumpkin's open disc, then lower the big pumpkin "
    "over the rod into the terrace hole; drop the three other pumpkins into their holes (a drop of CA each).",
    "Customer: Leaves (5) and vine curls (5): push each tab into its slot, leaves leaning back; a drop of CA each.",
    "Customer: Signpost: tab through the patch onto the plinth; glue the maple sign board on its front, crooked.",
    "Customer: Bats: push each bat's pin into its 12.8 mm blind socket (maple + terrace).",
    "Customer: Ghost: lower it onto the rod, front ribbon first through the jack-o'-lantern's mouth, until it rests on the "
    "rod's tip (under the stop disc). It lifts off for packing; the box has a slotted foam collar for the rod.",
    "Customer: Brass band: thin CA along the plinth's flat front face; press for 30 s.",
]

# ------------------------------------------------------------------ costing
EXTRAS_COST = 11.0
EXTRAS = (EXTRAS_COST, "1 LED flicker tealight with CR2032 (~$1.20 bulk), 1 brass rod 3/16 in x ~150 mm (ghost, "
                       "~$2.50), 2 brass rods 3/32 in (bats), wood glue + acrylic-safe CA + 2-part epoxy (rod), 4 "
                       "felt pads + 1 felt dot (rod socket cap), 260 x 180 x 260 box + foam incl. a slotted foam "
                       "collar round the ghost rod, card (ESTIMATE)")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def naive_text_sqin():
    lines = [(band_text(), BAND_CAP), (sign_text(), SIGN_CAP)]
    return sum(len(s) * 0.62 * c * 1.35 * c for s, c in lines) / 645.16


@product
def haunted_pumpkin_patch():
    parts, comps, info = build()
    n_pieces = sum(len(G.polys(p.shape)) * p.qty for p in parts)
    summary = ("Haunted Pumpkin Patch: about 226 x 145 mm and 212 mm tall. A smooth white ghost built from twelve "
               "radial opal acrylic ribs - domed head, dark teardrop eyes cut into the head, arms flung up, a ragged sheet whose two "
               "smoke ribbons taper down into the jack-o'-lantern - floats on a brass rod above an opened pumpkin lit "
               "from inside by an LED tealight. Four ribbed pumpkins in real round volume (orange acrylic ribs), walnut "
               "stems, green leaves and vine curls, two "
               "black bats on brass pins and a 'RUIZ PATCH' signpost, on a three-step solid walnut and maple patch "
               "with a brass name band.")
    return Product(
        SLUG, "Haunted Pumpkin Patch", PRICE, "holiday", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["1 x LED flicker tealight (38 mm, CR2032, switch underneath) - LED only, never a real candle",
                  "1 x brass rod 3/16 in (ghost, %.0f mm), epoxied in its 19.2 mm socket" % info["rod"]["len"],
                  "2 x brass rod 3/32 in (bat pins)",
                  "Wood glue 10 ml + acrylic-safe CA 3 g + 2-part epoxy; 4 felt pads + 1 felt dot",
                  "Box: slotted foam collar round the ghost rod"],
        assembly=ASSEMBLY,
        sample_text=f"{band_text()} (band); {sign_text()} (sign)",
        personalization="Family name (signpost and band, up to 10 characters) and year (band). See "
                        "personalization.json.",
        process_notes=f"{len(parts)} distinct parts, {n_pieces} pieces.")


SIGN_MAX_W = 64.0        # board x 48-112 at the post (x 80): no wider than the plinth corner


def personalize(fields, outdir=None):
    """Rebuilds the brass band (family + year) and the maple sign board (family) for one order. Text stays at 6 mm caps
    (never shrunk): text that doesn't fit fails 'layout' and the order goes to NEEDS_REVIEW. Writes no files."""
    global FAMILY, YEAR
    keep = (FAMILY, YEAR)
    FAMILY = (fields.get("family") or "").strip().upper()
    YEAR = (fields.get("year") or "").strip()
    try:
        parts, comps, info = build()
    except AssertionError:                     # the band text is too long for the band: layout fails, NEEDS_REVIEW
        FAMILY, YEAR = keep
        return dict(parts=[], caps={"family": SIGN_CAP, "year": BAND_CAP}, checks={"layout": False},
                    info=dict(reason="band text too long"))
    finally:
        FAMILY, YEAR = keep
    band = [p for p in parts if p.name == "name_band"][0]
    sign = [p for p in parts if p.name == "sign_board"][0]
    sb = sign.shape.bounds
    checks = {"layout": bool(band.engrave.within(band.shape.buffer(-0.5)) and sign.engrave.within(sign.shape.buffer(-1.5))
                             and sb[2] - sb[0] <= SIGN_MAX_W)}
    return dict(parts=[band, sign], caps={"family": SIGN_CAP, "year": BAND_CAP}, checks=checks,
                info=dict(band_text_mm=round(band.engrave.bounds[2] - band.engrave.bounds[0], 1),
                          sign_board_mm=round(sb[2] - sb[0], 1)))


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(len(G.polys(p.shape)) * p.qty for p in parts), "pieces", info["ghost"], info["rod"],
          "big top", round(info["big_top"], 1))
