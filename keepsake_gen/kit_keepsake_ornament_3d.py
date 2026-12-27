"""keepsake-ornament-3d (anchor-class rebuild, REBUILD_PLAN section 4): the 3D Keepsake Ornament. ROUND 2.

Six flat ornaments merge into ONE product: an open 3D bauble you can see into, with a tiny figure inside, an acrylic
snow ring, a brass hanger, an engraved year tag, and a small stepped stand (a separate add-on) so it is a piece all
year. The figure is swappable; this first build is BABY IN A MOON.

THE BAUBLE (two interlocking halves, cross-slotted): four maple-ply arches on one circle (R 45 / 40). The upper half
is two arches crossed at the top by a halving joint (a crossed knob cap with the hanger eye); the lower half is two
arches crossed at the bottom (a crossed knob finial with the tag's drop eye), turned 45 deg to the upper pair. Both
halves stand in one white cast-acrylic SNOW RING set 15 mm BELOW the equator: a true ring (a ~10 mm band with a
drifted inner lip at r 36) with two narrow 5 mm bridges carrying a small island no bigger than the moon's footprint,
so wide clear openings show in front of and behind the moon. Upper feet drop
into it from above, lower feet rise into it from below (eight closed slots, epoxied: maple to acrylic). Two closed
rings cannot be halved at both crossings, so each half has ONE crossing: buildable.

THE FIGURE (baby in a moon) stands on the island, centred in the bauble: a slim gold-mirror crescent moon (a front
crescent and a low cradle back 10 mm behind it, held by two hidden spacers), tilted 23 deg so one pointed horn rises high over the baby's
cap and the other stays low, both curving inward; and a sleeping baby in white cast acrylic (core with a white pompom
and brim, and a blanket layer), a maple nightcap layer, and a large inset maple face with engraved closed eyes.

THE STAND (separate add-on, also sold as a bundle): a solid-walnut base and a maple step with a soft snowdrift front
edge, engraved with the baby's name (13.5 mm caps, so the name leads), and a laminated maple shepherd's-crook post
with a gold-mirror star on its rolled tip: the bauble hangs from its arm on a brass S-hook, like the bass anchor's
lure on its gallows post. The year tag is white cast acrylic with a frosted (low-contrast) engraving.

WORLD: X right, Y back (viewer at -Y), Z up, mm. Desk at z = 0. Bauble axis at x = y = 0.
Every colour is through-coloured stock (maple ply, solid walnut, white cast acrylic, gold-mirror acrylic = clear cast
acrylic with a gold mirror coat, so its cut edges are clear/smoky) or a costed process (engraving); brass hardware is
bought. Nothing narrower than 2 mm. Built for this kit only; edits nothing shared.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import MultiPoint, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402  (READ ONLY: new stock rates and EXTRAS are added at runtime in this process only)
import geom as G  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "keepsake-ornament-3d"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY)
# solid walnut where a cut edge shows (walnut ply would show pale core plies on its edges): same runtime ESTIMATE
# rate the pumpkin-patch kit set (walnut ply $10/sqft + 40 %, cut as 6 mm hardwood)
MATERIALS.setdefault("walnut_solid_6", dict(t=6.4, label='Solid black walnut 1/4" (6.4 mm), S2S, not ply',
                                            render="walnut", laser=True))
costing.RATES.setdefault("walnut_solid_6", ("Pololu", 14.0, 0.25, "ESTIMATE (solid hardwood 1/4 in: walnut ply "
                                            "$10/sqft + 40 %; cut as 6 mm hardwood)", "estimate"))
MP, GD, WH, WS = "maple_3", "acrylic_gold_3", "acrylic_white_3", "walnut_solid_6"
tM, tA, tW = MATERIALS[MP]["t"], 3.0, 6.4           # 3.2 maple ply, 3.0 acrylic, 6.4 solid walnut

# ------------------------------------------------------------------ personalisation (defaults = sample order)
YEAR = "2027"
NAME = "Ava"
FONT = "fraunces_medium"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
CAP = 9.5                                            # year tag: ART_DIRECTOR_RULES 14, engraved caps >= 9.5 mm
CAP_NAME = 13.5                                      # the name leads (rule 16): 13.5 mm caps on the stand
PRICE = 58                                           # the bauble on its own (core product; keepsake_ornament_3d_cost.py)
PRICE_STAND = 52                                     # set from keepsake_ornament_3d_cost.py
PRICE_BUNDLE = 104                                   # bauble + stand in one order (vs $110 apart)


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
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(len(p1))))
    out.append(tuple(pts[-1]))
    return out


def sweep(ctrl, n=8):
    """Organic stroke: ctrl = [(x, y, r), ...] -> smooth spine with a smoothly varying radius."""
    pts = catmull(ctrl, n)
    hulls = []
    for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
        hulls.append(MultiPoint(list(Point(x0, y0).buffer(max(r0, 0.3), 16).exterior.coords) +
                                list(Point(x1, y1).buffer(max(r1, 0.3), 16).exterior.coords)).convex_hull)
    return unary_union(hulls)


def vpose(cx, cy, z0, phi, t, yc=0.0):
    """Upright plate: local x along yaw phi, local y = world Z, thickness centred on the plane through (cx, cy)
    shifted yc along the plate normal; the engraved (top) face looks toward the rotated -Y."""
    a = math.radians(phi)
    dx, dy = -math.sin(a) * (yc + t / 2), math.cos(a) * (yc + t / 2)
    return Pose((cx + dx, cy + dy, z0), (90.0, 0.0, phi))


def slot_box(u0, v0, u1, v1):
    return box(min(u0, u1), min(v0, v1), max(u0, u1), max(v0, v1))


# ------------------------------------------------------------------ the bauble
RO, RI = 45.0, 40.0              # arch band: outer / inner radius (5 mm maple band; halving leaves 2.5 mm a side)
H_DROP = 15.0                    # the snow ring's underside sits 15 mm below the bauble's centre (equator)
CAP_W, CAP_TOP = 9.0, 50.0       # crossed knob cap (top) / finial (bottom): 9 mm wide, out to r 50
EYE_R, EYE_H = 4.3, 1.3          # hanger eye on the upper B arch (outer r, hole r): web 3.0 mm
EYE_C = CAP_TOP + EYE_R - 0.3    # eye centre (overlaps the cap top)
DROP_END, DROP_W, DROP_H = 56.0, 7.0, 1.25   # tag drop under the lower B arch's finial: hole web 2.45 mm
FOOT_W = 3.0                     # arch feet: 3 mm wide tabs, through the 3 mm ring
FOOT_R = 40.5                    # feet 39.0 .. 42.0 out: inside the arch band where it meets the ring (37.1 .. 42.4)
                                 # and inside the snow band (36.7 .. 45.1) with >= 2 mm of acrylic round each slot
HS_M = (tM + SC) / 2             # half slot for a maple partner
HS_A = (tA + SC) / 2             # half slot for an acrylic partner
MID = (RI + CAP_TOP) / 2         # = 45: the halving line on the crossing column (top and bottom)
UP_YAW = (45.0, 135.0)           # upper arches A, B
LO_YAW = (90.0, 0.0)             # lower arches A, B (turned 45 deg to the upper pair; B faces the viewer so the
                                 # tag's jump ring, through B's drop eye, lets the tag face front)
SNOW_R, SNOW_AMP, SNOW_N = 46.5, 1.0, 12   # snow ring outer edge: r 46.5 +/- 1.0, 12 soft drifts (band ~10 mm)
RING_IN, RING_IN_AMP = 36.0, 0.7           # inner (drift-lip) edge of the annulus: r 36 +/- 0.7
ISLAND_A, ISLAND_B, BRIDGE_W = 16.0, 11.5, 5.0     # island = just the moon's footprint; two 5 mm bridges


def arch(upper, kind):
    """One arch in its own plane (u along the plane, z up from the bauble's centre).
    kind 'A' is notched from the cap/finial end, 'B' from the inner edge (B drops onto A at the top; at the bottom
    B rises onto A). B carries the hanger eye (top) or the tag drop (bottom). The upper arches stand on the ring's
    top face (z = -H_DROP + 3), the lower ones meet its underside (z = -H_DROP); feet go through the ring."""
    s = 1.0 if upper else -1.0
    ring = Point(0, 0).buffer(RO, 256).difference(Point(0, 0).buffer(RI, 256))
    zr_top, zr_bot = -H_DROP + tA, -H_DROP
    half = box(-RO - 1, zr_top, RO + 1, RO + 1) if upper else box(-RO - 1, -RO - 1, RO + 1, zr_bot)
    g = ring.intersection(half)
    knob = box(-CAP_W / 2, s * (RO - 1), CAP_W / 2, s * CAP_TOP).buffer(1.2, quad_segs=8).intersection(
        box(-20, min(s * (RO - 1), s * CAP_TOP) - 0.01, 20, max(s * (RO - 1), s * CAP_TOP) + 0.01))
    g = unary_union([g, knob])
    if kind == "B":
        if upper:
            eye = Point(0, EYE_C).buffer(EYE_R, 64)
            neck = box(-3.0, CAP_TOP - 1.0, 3.0, EYE_C)
            g = unary_union([g, eye, neck]).difference(Point(0, EYE_C).buffer(EYE_H, 48))
        else:
            drop = box(-DROP_W / 2, -DROP_END + DROP_W / 2, DROP_W / 2, -CAP_TOP + 1.0)
            drop = unary_union([drop, Point(0, -DROP_END + DROP_W / 2).buffer(DROP_W / 2, 48)])
            hz = -DROP_END + 2.45 + DROP_H
            g = unary_union([g, drop]).difference(Point(0, hz).buffer(DROP_H, 48))
    g = smooth(g, 0.5)
    if kind == "A":
        notch = slot_box(-HS_M, s * MID, HS_M, s * (CAP_TOP + 2))          # from the cap / finial end
    else:
        notch = slot_box(-HS_M, s * (RI - 2), HS_M, s * MID)               # from the inner edge
    g = g.difference(notch)
    feet = [box(u - FOOT_W / 2, zr_bot, u + FOOT_W / 2, zr_top) for u in (-FOOT_R, FOOT_R)]
    g = unary_union([g] + feet)
    return largest(g)


def wobble_ring(r0, amp, n1, n2, ph):
    pts = []
    for i in range(720):
        a = 2 * math.pi * i / 720
        r = r0 + amp * (0.55 * math.cos(n1 * a) + 0.45 * math.cos(n2 * a + ph))
        pts.append((r * math.cos(a), r * math.sin(a)))
    return Polygon(pts)


def island():
    pts = []
    for i in range(360):
        a = 2 * math.pi * i / 360
        k = 1 + 0.05 * math.cos(3 * a + 0.5) + 0.03 * math.cos(5 * a + 1.2)
        pts.append((ISLAND_A * k * math.cos(a), ISLAND_B * k * math.sin(a)))
    bridge = box(-RING_IN - 2, -BRIDGE_W / 2, RING_IN + 2, BRIDGE_W / 2)
    return unary_union([Polygon(pts), bridge])


def snow_ring():
    """A true ring: a ~10 mm annulus (soft drifted outer edge and drifted inner lip) with two narrow bridges (left and
    right) carrying a small drift island no bigger than the moon's footprint; wide clear openings in front of and
    behind the moon, so the lower half of the bauble is seen through it."""
    g = wobble_ring(SNOW_R, SNOW_AMP, SNOW_N, 7, 0.9)
    hole = wobble_ring(RING_IN, RING_IN_AMP, 11, 5, 0.3).difference(island())
    g = smooth(g.difference(hole), 1.2)
    slots = []
    for yaw in UP_YAW + LO_YAW:
        for u in (-FOOT_R, FOOT_R):
            sl = box(u - (FOOT_W + SC) / 2, -HS_M, u + (FOOT_W + SC) / 2, HS_M)
            slots.append(affinity.rotate(sl, yaw, origin=(0, 0)))
    for u in RIB_X:                                       # the spacers' tabs
        slots.append(box(u - HS_A, -(MOON_TAB_W + SC) / 2, u + HS_A, (MOON_TAB_W + SC) / 2))
    for u in MOON_TABS:                                   # the moon faces' tabs (two per face)
        for y in (MOON_YF, MOON_YB):
            slots.append(box(u - (MOON_TAB_W + SC) / 2, y - HS_A, u + (MOON_TAB_W + SC) / 2, y + HS_A))
    return g.difference(unary_union(slots))


# ------------------------------------------------------------------ the figure: baby in a moon
# The moon is a gold-mirror front crescent (the only plate with the crescent outline) and a low gold-mirror cradle
# back (the belly only, no horns) 10 mm behind it, held by two hidden spacer blocks (solvent-welded, tabbed into the
# island); the baby lies between them. The crescent is slim (9 mm body) and tilted; its horns taper to points.
MR1, MC1 = 20.9, 20.9            # outer circle: radius, centre height above the island (bottom at 0)
MR2, MC2 = 16.9, 25.9            # inner (cut) circle 5 mm up: the body is 9 mm at its widest (22 % of the 41.8 mm
                                 # diameter); the circles meet 17.6 mm above the centre: tall horns tapering to points
MOON_TILT = 23.0                 # the crescent is turned 23 deg (about the outer circle's centre): the right horn rises
                                 # high over the cap, the left one stays low; both curve inward
MOON_IN_F, MOON_IN_B = -5.0, 2.0   # inner faces of the two moon plates (the baby spans y -4.7 .. +1.5): 7 mm gap
MOON_YF = MOON_IN_F - tA / 2       # front crescent plate centre (y -6.5)
MOON_YB = MOON_IN_B + tA / 2       # back cradle plate centre (y +3.5): the plates are 10 mm apart, centre to centre
CRADLE_TOP = 13.0                  # the back plate is a low cradle: the crescent's belly below z 13 (below the baby)
MOON_TABS = (-6.0, 6.0)
MOON_TAB_W = 3.0
RIB_X = (-11.0, 11.0)            # the two spacers


def moon_outer_z(u):
    return MC1 - math.sqrt(max(0.0, MR1 ** 2 - u * u))


def inner_centre():
    t = math.radians(MOON_TILT)
    return (-(MC2 - MC1) * math.sin(t), MC1 + (MC2 - MC1) * math.cos(t))


def hollow_z(u):
    x2, z2 = inner_centre()
    return z2 - math.sqrt(max(0.0, MR2 ** 2 - (u - x2) ** 2))


def horn_tip(sgn):
    """The horn's last stretch as a tapering sweep down its midline, ending in a 2.2 mm round point at the true
    circle intersection (the opening below would otherwise cut the horns short)."""
    d = MC2 - MC1
    zt = MC1 + (MR1 ** 2 - MR2 ** 2 + d * d) / (2 * d)
    xt = math.sqrt(MR1 ** 2 - (zt - MC1) ** 2)
    pts = []
    for k in range(13):
        z = zt - 0.6 - k * 1.0
        xo = math.sqrt(max(0.0, MR1 ** 2 - (z - MC1) ** 2))
        xi = math.sqrt(max(0.0, MR2 ** 2 - (z - MC2) ** 2))
        pts.append((sgn * (xo + xi) / 2, z, max(1.1, (xo - xi) / 2 - 0.05)))
    pts[0] = (sgn * (xt - 0.5), zt - 0.3, 1.1)                    # ends on the true point, 2.2 mm round
    return sweep(pts[::-1], 8)


def crescent():
    g = Point(0, MC1).buffer(MR1, 256).difference(Point(0, MC2).buffer(MR2, 256))
    g = g.buffer(-1.05, quad_segs=8).buffer(1.05, quad_segs=8)
    g = unary_union([g, horn_tip(1), horn_tip(-1)])                # tall pointed horns, >= 2.2 mm at the point
    g = affinity.rotate(g, MOON_TILT, origin=(0, MC1))              # tilted: a true crescent, one horn high
    return largest(smooth(g, 0.3))


def moon_face():
    g = crescent()
    for u in MOON_TABS:
        g = unary_union([g, box(u - MOON_TAB_W / 2, -tA, u + MOON_TAB_W / 2, moon_outer_z(u) + 1.0)])
    return largest(g)


def cradle_back():
    """The back plate: only the crescent's belly below CRADLE_TOP (no horns), with the same two tabs."""
    g = moon_face().intersection(box(-30, -5, 30, CRADLE_TOP))
    return largest(smooth(g, 1.0))


def moon_rib(u):
    """Spacer (YZ plane) at x = u: a block that exactly fills the 7 mm gap between the front crescent and the back
    cradle under the baby (it is her floor), solvent-welded to both, hidden between them; a tab drops into the
    island."""
    zb, zh = moon_outer_z(u), min(hollow_z(u), CRADLE_TOP)
    g = box(MOON_IN_F, zb + 0.6, MOON_IN_B, zh - 0.3).buffer(-0.8).buffer(0.8, quad_segs=8)
    g = unary_union([g, box(-MOON_TAB_W / 2, -tA, MOON_TAB_W / 2, zb + 1.5)])
    return largest(g)


# baby (XZ plane, centred on the moon plane): curled in the hollow, a big head toward +x, face to the viewer
HEAD_U = 4.0
HEAD_R = 9.0
BELLY_CLIP = 16.0                # the baby is clipped to the hollow only below this height (her floor)


def head_centre():
    return (HEAD_U, hollow_z(HEAD_U) + HEAD_R + 0.3)


def pom_centre(hc):
    return (hc[0] - 14.6, hc[1] + 8.4)


def cap_shape(hc):
    """Stocking nightcap: snug over the crown, rising to a peak and flopping over to the left, tapering to the
    pompom (which hangs beside the head)."""
    crown = Point(hc).buffer(HEAD_R + 0.8, 96)
    tail = sweep([(hc[0] + 0.5, hc[1] + 7.5, 5.2), (hc[0] - 3.0, hc[1] + 12.3, 3.7), (hc[0] - 7.5, hc[1] + 14.0, 2.6),
                  (hc[0] - 11.5, hc[1] + 12.8, 1.9), (hc[0] - 13.8, hc[1] + 10.4, 1.5)], 8)
    body = unary_union([crown, Point(hc[0] - 3.0, hc[1] + 12.3).buffer(3.7, 48),
                        Point(hc[0] - 7.5, hc[1] + 14.0).buffer(2.6, 48)]).convex_hull   # no notch between crown and tail
    return unary_union([body, tail])


POM_R = 3.2


def baby_core():
    hz = hollow_z
    body = sweep([(-12.5, hz(-12.5) + 4.2 + 0.3, 4.2), (-7.0, hz(-7.0) + 5.4 + 0.3, 5.4),
                  (-1.0, hz(-1.0) + 5.8 + 0.3, 5.8)], 8)
    knees = Point(-9.0, hz(-9.0) + 7.4).buffer(4.0, 64)              # knees drawn up under the blanket
    hc = head_centre()
    head = Point(hc).buffer(HEAD_R, 96)
    # nightcap: the tail stands up off the crown and flops over, ending in a round pompom
    tail = cap_shape(hc)
    pom = Point(pom_centre(hc)).buffer(POM_R, 64)
    g = smooth(unary_union([body, knees, head, tail, pom]), 0.6)
    g = g.buffer(1.4, quad_segs=8).buffer(-1.4, quad_segs=8)       # close narrow notches between the shapes
    band = Point(0, MC1).buffer(MR1 + 0.1, 256).difference(Point(inner_centre()).buffer(MR2 - 0.3, 256))
    g = g.difference(band.intersection(box(-40, -5, 40, BELLY_CLIP)))
    g = largest(g)
    return Polygon(g.exterior), hc                                 # no inner cut-outs


FACE_OFF, FACE_RX, FACE_RY = (1.2, -1.2), 5.4, 5.0


def face_oval(hc):
    return G.ellipse(hc[0] + FACE_OFF[0], hc[1] + FACE_OFF[1], FACE_RX, FACE_RY, 96)


def baby_back(core):
    return largest(core.buffer(-1.0, quad_segs=8))


BRIM_RISE = 6.6                  # the maple cap starts 6.6 mm above the head centre: a ~2.5 mm white brim (the core)
                                 # shows between it and the face


def blanket_front(core, hc):
    """Front blanket layer: the body under a blanket whose hem tucks round under the chin (a soft concave edge)."""
    fc = (hc[0] + FACE_OFF[0], hc[1] + FACE_OFF[1])
    g = core.buffer(-1.0, quad_segs=8).difference(Point(hc).buffer(HEAD_R + 0.6, 96))
    g = g.difference(Point(fc).buffer(8.6, 96)).difference(Point(pom_centre(hc)).buffer(POM_R + 0.6, 64))
    g = g.difference(cap_shape(hc).buffer(0.6))
    return smooth(largest(g), 0.6)


def cap_front(core, hc):
    """Front nightcap layer (maple): the crown above a tilted brim line and the floppy tail; the white pompom and
    the white brim are the core showing (two stocks, so the cap reads as a cap)."""
    a = math.radians(6.0)                     # brim line rises gently toward the face side
    n = (-math.sin(a), math.cos(a))
    big = 60.0
    half = Polygon([(hc[0] - big * math.cos(a), hc[1] + BRIM_RISE - big * math.sin(a)),
                    (hc[0] + big * math.cos(a), hc[1] + BRIM_RISE + big * math.sin(a)),
                    (hc[0] + big * math.cos(a) + big * n[0], hc[1] + BRIM_RISE + big * math.sin(a) + big * n[1]),
                    (hc[0] - big * math.cos(a) + big * n[0], hc[1] + BRIM_RISE - big * math.sin(a) + big * n[1])])
    crown = cap_shape(hc).intersection(core).buffer(-0.5, quad_segs=8).intersection(half)
    crown = crown.difference(Point(pom_centre(hc)).buffer(POM_R + 0.5, 64))
    return smooth(largest(crown), 0.4)


def face_part(hc):
    from shapely.geometry import LineString
    f = face_oval(hc)
    cx, cy = hc[0] + FACE_OFF[0], hc[1] + FACE_OFF[1]
    lids = []
    for dx in (-2.1, 2.1):                       # closed sleeping eyes: two little downturned arcs
        a = [(cx + dx + 1.3 * math.cos(math.radians(t)), cy + 0.7 + 0.95 * math.sin(math.radians(t)))
             for t in range(200, 341, 10)]
        lids.append(LineString(a).buffer(0.34, quad_segs=6))
    mouth = LineString([(cx - 0.8 + 1.6 * i / 8, cy - 2.3 - 0.45 * math.sin(math.pi * i / 8)) for i in range(9)])
    eng = unary_union(lids + [mouth.buffer(0.26, quad_segs=6)])
    return f, eng.intersection(f.buffer(-0.6))


# ------------------------------------------------------------------ the year tag (white cast acrylic, frosted text)
TAG_W, TAG_H = 44.0, 18.0         # 9.5 mm year with >= 5 mm side and >= 4 mm top/bottom margins


def year_tag(year=None):
    body = box(-TAG_W / 2, -TAG_H, TAG_W / 2, 0).buffer(-2.5).buffer(2.5, quad_segs=8)
    neck = Polygon([(-5.0, 0), (5.0, 0), (2.6, 5.2), (-2.6, 5.2)]).buffer(1.2, quad_segs=8)
    g = unary_union([body, neck])
    hole_c = (0.0, 3.2)
    g = g.difference(Point(hole_c).buffer(1.25, 48))
    txt = G.text(year or YEAR, FONT, CAP, 0, 0, "center", 0.4)
    b = txt.bounds
    txt = affinity.translate(txt, -(b[0] + b[2]) / 2, -TAG_H / 2 - (b[1] + b[3]) / 2)
    assert txt.bounds[2] - txt.bounds[0] <= TAG_W - 10, "year too wide for the tag (5 mm margins)"
    return g, txt, hole_c


# ------------------------------------------------------------------ the stand (separate add-on)
BASE = (-50.0, 70.0, -32.0, 32.0)        # walnut base x0, x1, y0, y1
POST_X = (52.0, 60.0)                     # post stem (in the XZ plane, y = 0)
TENON = (53.0, 59.0)
Z_B1, Z_B2 = 0.0, tW                       # walnut base, maple step
Z_STEP_TOP = tW + tM
FINIAL_CLEAR = 23.0                        # tag drop height above the step: ring + 18 mm tag + 3 mm air
STAR_R = 7.0


def rrect(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r).buffer(r, quad_segs=16)


def drift_front(x0, x1, y_front, amp, period, back, r=6.0, phase=0.0):
    pts = [(x, y_front + amp * math.sin(2 * math.pi * (x - x0) / period + phase))
           for x in [x0 + (x1 - x0) * i / 160 for i in range(161)]]
    return Polygon(pts + [(x1, back), (x0, back)]).buffer(-r).buffer(r, quad_segs=16)


def star_centre(z_arm_top):
    return (-9.5, z_arm_top - 8.5)


def post_shape(z_arm_top):
    """Shepherd's-crook post (side profile in the XZ plane): stem, a quarter bend and an arm reaching over the
    bauble's axis, ending in a rolled tip (the star's seat); a keyhole over x = 0 for the S-hook. Tenon through the
    step and the base."""
    x0, x1 = POST_X
    arm_h = 8.0
    r_out = 16.0
    zc = z_arm_top - r_out
    stem = box(x0, Z_STEP_TOP - 0.01, x1, zc)
    cx = x1 - r_out
    bend = Point(cx, zc).buffer(r_out, 128).difference(Point(cx, zc).buffer(r_out - (x1 - x0), 128))
    bend = bend.intersection(box(cx, zc, x1 + 1, z_arm_top + 1))
    arm = box(-6.0, z_arm_top - arm_h, cx + 0.01, z_arm_top)
    tip = sweep([(-6.0, z_arm_top - arm_h / 2, arm_h / 2), (-10.0, z_arm_top - 7.5, 3.4),
                 (-9.0, z_arm_top - 12.0, 3.0), (-5.5, z_arm_top - 12.2, 2.7)], 8)
    g = unary_union([stem, bend, arm, tip])
    g = smooth(g, 1.0)
    ten = box(TENON[0], Z_B1, TENON[1], Z_STEP_TOP + 0.5)
    g = unary_union([g, ten])
    hz = z_arm_top - arm_h / 2
    g = g.difference(unary_union([Point(0, hz).buffer(1.3, 48),             # keyhole over the bauble axis: the
                                  box(-0.7, z_arm_top - arm_h - 1, 0.7, hz)]))  # S-hook's wire drops in from below
    return largest(g)


def name_text():
    return NAME


def personalized(year, name=""):
    """personalize.py builder: the year tag and the stand's name step for one order (empty name = blank step)."""
    parts, _, _ = build(True, year=year, name=name)
    return parts


STAND_PARTS = ("post_front", "post_back", "base_walnut", "step_maple", "crook_star")


# ------------------------------------------------------------------ build
BAUBLE_YAW = -20.0               # the bauble turned on its hanger to face the hero camera (az -20): arches at 45 deg to the view


def turn(q, yaw):
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    x, y, z = q.loc
    rx, ry, rz = q.rot
    return Pose((x * c - y * s_, x * s_ + y * c, z), (rx, ry, rz + yaw))


NAME_BOX = (-40.0, 36.0)          # x range the name may use on the step (>= 4 mm from the step's ends, clear of the post)
NAME_Y = 20.5                      # name centre above the base's front edge: >= 5 mm from the drift edge


def build(with_stand=True, year=None, name=None):
    parts, comps = [], []
    name = NAME if name is None else name
    z_tag_drop = Z_STEP_TOP + FINIAL_CLEAR if with_stand else 40.0
    z_c = z_tag_drop + DROP_END                   # the bauble's centre
    z_d = z_c - H_DROP                            # snow ring underside
    z_s = z_d + tA                                # snow ring top face (the island the figure stands on)
    info = dict(z_centre=z_c, z_snow=z_d, z_top=z_c + EYE_C + EYE_R)

    # ---- bauble arches: two crossed halves
    for upper, yaws in ((True, UP_YAW), (False, LO_YAW)):
        for kind, yaw in zip("AB", yaws):
            nm = f"arch_{'upper' if upper else 'lower'}_{kind}"
            role = ("crossed at the top (halving joint), the knob cap" if upper else
                    "crossed at the bottom (halving joint), the knob finial")
            extra = {("upper", "B"): "; the hanger eye (3 mm web) for the brass jump ring",
                     ("lower", "B"): "; the drop eye for the year tag's jump ring"}.get(
                ("upper" if upper else "lower", kind), "")
            parts.append(Part(nm, MP, arch(upper, kind), poses=[vpose(0, 0, z_c, yaw, tM)],
                              note=f"Maple ply arch (R 45 / 40), {'upper' if upper else 'lower'} half, {role}{extra}; "
                                   f"notched from the {'cap end' if kind == 'A' else 'inner edge'}. Two feet (3 mm "
                                   f"tabs at r {FOOT_R:.1f}) {'down' if upper else 'up'} through the snow ring, "
                                   f"epoxied (maple to acrylic)."))
    parts.append(Part("snow_ring", WH, snow_ring(), poses=[Pose((0, 0, z_d))],
                      note=f"White cast-acrylic snow ring 15 mm below the equator: a true ring (outer drift edge "
                           f"r {SNOW_R:.1f}, drifted inner lip r {RING_IN:.1f}, a ~10 mm band), two 5 mm bridges "
                           f"carrying a small island the size of the moon's footprint, clear openings front and back; eight closed slots for the arch feet (upper from above, lower "
                           f"from below), four for the moon faces' tabs, two for the spacers' tabs."))

    # ---- moon: two gold-mirror crescent faces and two hidden spacers
    mf = moon_face()
    parts.append(Part("moon_face_front", GD, mf, poses=[vpose(0, 0, z_s, 0.0, tA, yc=MOON_YF)],
                      note="Gold-mirror acrylic crescent, the moon's front face (mirror to the viewer): slim (9 mm "
                           "body), tilted 23 deg, one horn high over the cap and one low, both tapering to points; two tabs into the island; "
                           "solvent-welded to the two spacers."))
    parts.append(Part("moon_cradle_back", GD, affinity.scale(cradle_back(), -1.0, 1.0, origin=(0, 0)),
                      poses=[Pose(vpose(0, 0, z_s, 180.0, tA, yc=-MOON_YB).loc, (90.0, 0.0, 180.0))],
                      note="Gold-mirror low cradle back (mirror facing out the back): the crescent's belly only, no "
                           "horns, cut mirror-image so it lines up behind the front crescent; two tabs into the "
                           "island; solvent-welded to the spacers."))
    for i, u in enumerate(RIB_X):
        parts.append(Part(f"moon_spacer_{i + 1}", GD, moon_rib(u), poses=[vpose(u, 0, z_s, 90.0, tA)],
                          note="Gold-mirror spacer block between the front crescent and the cradle back (solvent-"
                               "welded to both, hidden): a 7 mm gap for the baby, and her floor; tab "
                               "into the island."))

    # ---- baby: white core + blanket, maple nightcap, inset maple face
    core, hc = baby_core()
    face, face_eng = face_part(hc)
    parts.append(Part("baby_core", WH, core, poses=[vpose(0, 0, z_s, 0.0, tA, yc=0.0)],
                      note="White cast-acrylic core: big head, nightcap with its tail and pompom, curled swaddled "
                           "body; rests on the moon's spacers (acrylic cement)."))
    parts.append(Part("baby_blanket", WH, blanket_front(core, hc), poses=[vpose(0, 0, z_s, 0.0, tA, yc=-tA)],
                      note="White blanket layer on the core's front: covers the curled body, its hem tucked round "
                           "under the chin."))
    parts.append(Part("baby_cap", MP, cap_front(core, hc), poses=[vpose(0, 0, z_s, 0.0, tM, yc=-(tA / 2 + tM / 2))],
                      note="Maple nightcap layer epoxied on the core's front: the crown and the floppy tail; the "
                           "white brim band and the round white pompom are the core showing round it."))
    parts.append(Part("baby_face", MP, face, engrave=face_eng,
                      poses=[vpose(0, 0, z_s, 0.0, tM, yc=-(tA / 2 + tM / 2))],
                      note="Maple face, one smooth oval between the cap's brim and the blanket's hem (epoxied on the "
                           "core): engraved closed sleeping eyes and a small mouth."))

    # ---- year tag on a brass jump ring under the finial
    tag, ttxt, hole = year_tag(year)
    hz_drop = z_c - DROP_END + 2.45 + DROP_H      # drop-eye hole centre
    ring_r = 3.0
    tag_top = hz_drop - ring_r - hole[1] + 0.6
    parts.append(Part("year_tag", WH, tag, engrave=ttxt, engrave_render="eng_frost",
                      poses=[vpose(0, 0, tag_top, 0.0, tA, yc=0.0)],
                      note=f"White cast-acrylic year tag {TAG_W:.0f} x {TAG_H:.0f} mm, '{year or YEAR}' engraved (frosted, low contrast so the "
                           f"name leads; {CAP} mm caps, Fraunces Medium); hangs from the finial's drop eye on a brass "
                           f"jump ring."))
    comps.append(Component("tag_jump_ring", "torus", (ring_r, 0.45), "brass",
                           [Pose((0, 0, hz_drop - ring_r + DROP_H - 0.1), (90.0, 0.0, 90.0))]))
    info["tag_text"] = ttxt

    # ---- hanger: brass jump ring through the eye
    eye_z = z_c + EYE_C
    comps.append(Component("hanger_jump_ring", "torus", (4.0, 0.5), "brass",
                           [Pose((0, 0, eye_z + 4.0 - EYE_H + 0.2), (90.0, 0.0, 45.0))]))
    info["eye_z"] = eye_z

    # the bauble hangs free on its jump ring: turn it on the hanger so the figure faces the hero camera and no arch
    # crosses the figure edge-on (the stand does not turn)
    for it in parts + comps:
        it.poses = [turn(q, BAUBLE_YAW) for q in it.poses]

    if with_stand:
        z_ring_top = eye_z + 8.0 - EYE_H + 0.2
        z_arm_top = z_ring_top + 6.0 + 8.0 / 2 + 1.3
        hook_bot = z_ring_top - 0.6
        hole_z = z_arm_top - 4.0
        comps.append(Component("brass_hook_wire", "cyl", (0.55, hole_z - hook_bot), "brass",
                               [Pose((0, 0, hook_bot))]))
        comps.append(Component("brass_hook_bar", "cyl", (0.55, 9.0), "brass",
                               [Pose((0, 4.5, hole_z), (90.0, 0.0, 0.0))]))
        post = post_shape(z_arm_top)
        for k, yc in enumerate((-tM / 2, tM / 2)):
            parts.append(Part(f"post_{'front' if k == 0 else 'back'}", MP, post, poses=[vpose(0, 0, 0.0, 0.0, tM, yc=yc)],
                              note="Maple ply shepherd's-crook post, one of two laminated layers (6.4 mm, wood glue): "
                                   "stem, bend and arm over the bauble, rolled tip; keyhole for the S-hook; tenon "
                                   "through the maple step and the walnut base."))
        sc_ = star_centre(z_arm_top)
        parts.append(Part("crook_star", GD, G.star(sc_[0], sc_[1], STAR_R, STAR_R * 0.5).buffer(0.5).buffer(-0.5),
                          poses=[vpose(0, 0, 0.0, 0.0, tA, yc=-(tM + tA / 2))],
                          note="Gold-mirror acrylic star (r 7) epoxied on the front of the crook's rolled tip."))
        x0, x1, y0, y1 = BASE
        base = rrect(x0, y0, x1, y1, 13.0)
        mort = box(TENON[0] - SC / 2, -tM - SC / 2, TENON[1] + SC / 2, tM + SC / 2)
        parts.append(Part("base_walnut", WS, base.difference(mort), poses=[Pose((0, 0, Z_B1))],
                          note=f"Solid walnut base {x1 - x0:.0f} x {y1 - y0:.0f} (rounded): through-mortise for the "
                               f"post tenon; four felt dots underneath."))
        step = drift_front(x0 + 6, x1 - 6, y0 + 6.0, 1.6, 38.0, y1 - 6, r=7.0)
        nt = None
        if name.strip():
            nt = G.text(name, FONT, CAP_NAME, 0, 0, "center", 0.4)
            nb = nt.bounds
            name_c = ((NAME_BOX[0] + NAME_BOX[1]) / 2, y0 + NAME_Y)
            nt = affinity.translate(nt, name_c[0] - (nb[0] + nb[2]) / 2, name_c[1] - CAP_NAME / 2 - G.text(
                "H", FONT, CAP_NAME, 0, 0, "center", 0.4).bounds[1])     # cap height centred on the line
            assert NAME_BOX[0] <= nt.bounds[0] and nt.bounds[2] <= NAME_BOX[1], "name too wide for the step"
        parts.append(Part("step_maple", MP, step.difference(mort), engrave=nt, poses=[Pose((0, 0, Z_B2))],
                          note=f"Maple ply step with a soft snowdrift front edge, inset 6 mm on the walnut: "
                               f"'{name}' engraved dark ({CAP_NAME} mm caps, leads the year); post mortise."))
        info["name_text"] = nt
        info["z_arm_top"] = z_arm_top
    return parts, comps, info


# ------------------------------------------------------------------ costing extras (ESTIMATE)
EXTRAS_BAUBLE = (1.60, "2 brass jump rings (8 mm hanger, 6 mm tag) ~$0.10, 30 cm red satin ribbon ~$0.15, acrylic "
                       "cement + 5-minute epoxy share ~$0.25, kraft ornament box with a foam nest + card ~$1.10 "
                       "(ESTIMATE)")
EXTRAS_STAND = (1.85, "brass S-hook ~$0.10, 4 felt dots ~$0.10, wood glue + epoxy share ~$0.15, flat kraft stand box "
                      "+ card ~$1.50 (ESTIMATE)")
EXTRAS_BUNDLE = (2.75, "2 brass jump rings, ribbon, S-hook, felt dots, acrylic cement + epoxy + wood glue ~$0.70, "
                       "one gift box with a foam nest for the bauble and a card insert for the stand ~$2.05 (ESTIMATE)")
costing.EXTRAS.setdefault(SLUG, EXTRAS_BAUBLE)


def piece_count(parts):
    return sum(len(G.polys(p.shape)) * p.qty for p in parts)


ASSEMBLY = [
    "Bauble, lower half: slide the lower B arch down onto the lower A arch at the bottom crossing (halving joint; "
    "B's notch from its inner edge over A's notch from the finial end), square them at 90 deg, wick in thin CA.",
    "Stand the snow ring on the lower half: the four lower feet come up through its 3 mm slots; epoxy them "
    "(maple to acrylic) and let it set (5 min epoxy).",
    "Moon: solvent-weld the two gold spacers to the back of the front crescent, then the cradle back on them "
    "(mirror faces out); push the four face tabs and two spacer tabs into the island's slots; acrylic cement.",
    "Baby: acrylic-cement the blanket layer onto the core in register; epoxy the maple cap layer above "
    "the white brim and the maple face between brim and hem; set her on the spacers in the moon (acrylic "
    "cement).",
    "Bauble, upper half: drop the upper B arch onto the upper A arch at the top crossing (halving joint), then "
    "lower the pair onto the ring - the four upper feet go down into the other four slots - and epoxy them.",
    "Open the 8 mm brass jump ring through the hanger eye and close it; thread the red ribbon through it (tree).",
    "Open the 6 mm jump ring through the finial's drop eye and the year tag's hole and close it.",
    "Stand (add-on): glue the two post layers together (wood glue, clamp 30 min), epoxy the gold star on the "
    "rolled tip, glue the maple step on the walnut base with the mortises aligned, glue the post tenon through both, "
    "stick four felt dots under the base.",
    "Hang the bauble: drop the brass S-hook's wire into the arm's keyhole and hook the hanger ring.",
]


@product
def keepsake_ornament_3d():
    parts, comps, info = build(True)
    bauble_n = piece_count([p for p in parts if p.name not in STAND_PARTS])
    summary = ("3D Keepsake Ornament, baby in a moon: an open maple bauble (two crossed halves, 90 mm across) with a "
               "white acrylic snow ring set below its equator; a sleeping baby in a nightcap, curled in a slim "
               "gold-mirror crescent moon, stands on the ring's small island; brass hanger and a frosted white year "
               "tag. Optional stand: a maple shepherd's-crook post with a gold star on a stepped walnut and maple "
               "base engraved with the baby's name.")
    return Product(
        SLUG, "3D Keepsake Ornament (Baby in a Moon)", PRICE, "holiday", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["2 x brass jump ring (8 mm hanger, 6 mm tag)", "1 x brass S-hook (stand)",
                  "30 cm red satin ribbon (for the tree)", "acrylic cement, 5-minute epoxy, wood glue, thin CA; "
                  "4 felt dots (stand)"],
        assembly=ASSEMBLY,
        sample_text=f"{YEAR} (tag); {NAME} (stand)",
        personalization=f"Year (tag, 4 digits, {CAP} mm caps) and first name (stand step, up to 7 characters at "
                        f"{CAP_NAME} mm caps).",
        process_notes=f"{len(parts)} distinct parts, {piece_count(parts)} pieces (bauble {bauble_n}, stand "
                      f"{piece_count(parts) - bauble_n}); plus 3 brass parts and a ribbon. Assembly: 9 steps "
                      f"(1-7 the bauble, about 14 min; 8-9 the stand, about 20 min). Prices (52 % rule, batch 10): "
                      f"bauble ${PRICE}, stand add-on ${PRICE_STAND}, bauble + stand bundle ${PRICE_BUNDLE}. Labour "
                      f"line (ASSUMPTION $20/h): bauble 14 min = $4.67, stand 20 min = $6.67, bundle 34 min = $11.33; "
                      f"see 05_3D_Models/{SLUG}/BUILD_NOTES.md. The bauble ships turned -20 deg on its hanger in the "
                      f"3D files only for the hero view (it hangs free).")


def thin_check(parts, probe=2.0):
    """Morphological opening with a ~2 mm probe: any lost sliver over 0.6 mm^2 is a feature under 2 mm."""
    out = {}
    for p in parts:
        op = p.shape.buffer(-probe / 2 + 0.005, join_style=2).buffer(probe / 2 - 0.005, join_style=2)
        lost = [q for q in G.polys(p.shape.difference(op)) if q.area > 0.6]
        out[p.name] = [round(q.area, 2) for q in lost]
    return out


if __name__ == "__main__":
    parts, comps, info = build(True)
    print(len(parts), "parts", piece_count(parts), "pieces", {k: round(v, 1) for k, v in info.items()
                                                             if isinstance(v, float)})
    tc = thin_check(parts)
    for p in parts:
        print(f"  {p.name:18} {p.material:16} x{p.qty} bbox "
              f"{p.shape.bounds[2] - p.shape.bounds[0]:5.1f} x {p.shape.bounds[3] - p.shape.bounds[1]:5.1f}  "
              f"polys {len(G.polys(p.shape))}  under-2mm {tc[p.name] or 'none'}")
