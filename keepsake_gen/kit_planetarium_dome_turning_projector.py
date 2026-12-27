"""PREMIUM kit (MODEL_QUEUE row 125, 2026-12-24): planetarium dome with a turning star projector.

Concept: 09_Ideabook/image_queue/out/concept/planetarium-dome-turning-projector/_rejected_1798014153_main.png (the
edit base of cn-planetarium-dome-turning-projector-main, held "hold_blender": the AI main kept curved dome panes).
A planetarium cut open in section: walnut dome ribs over a starry sky, stepped birch seating round a pit, a walnut
pedestal carrying a two-globe star projector that turns on a brass pin, and the nameplate
THE ABERNATHY DOME / REOPENED 2027 on the base front.

Buildable fix (the kit wins over the picture): the curved panes become ONE flat transparent bronze 3 mm acrylic
sky panel standing just behind the seating, its outline the largest that stays inside the front arch's silhouette
from every hero view (panel_fit()), edge-lit by a warm-white USB LED strip under its bottom edge; stars,
constellations, a Milky Way band and a horizon line are engraved on its back face so they glow. Everything else is
flat-cut: a low walnut dome (front arch springing from the base edges + 5 meridian quarter ribs landing on the top
seating tier) under a walnut crown, 3 raised 12 mm birch seating tiers with two stair cut-throughs, a 4-layer
walnut / birch striped base stepping down to the front with an organic front-left sweep, a stacked plinth, a
tapered flat walnut column + bar, two 45 mm lattice globes, and the nameplate lying back in the stepped front.

Mechanism (ART_DIRECTOR_RULES B12): the bar tilts +-22 deg on a brass Chicago screw (5 mm post) through the FACES
of the 6.4 mm walnut bar hub (5.3 mm hole, 0.3 mm running clearance) and the 6.4 mm walnut column (5.2 mm hole).
A 3 mm brass stop pin pressed in the column runs in an arc slot in the hub (the stop). Nothing moves behind the
acrylic. Globe clearances to the column and to the dome / seating / sky are checked in __main__.

World: dome centre (front arch plane) at the origin, x right, y back (front = -y), z up, table at z = 0.
"""
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import polylabel, unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
from award_plaque_common import min_gap, min_stroke, min_web  # noqa: E402,F401  (read-only reuse)
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "planetarium-dome-turning-projector"
LINE1, LINE2 = "THE ABERNATHY DOME", "REOPENED 2027"       # concept text, exactly
LONG = dict(line1="MILLER OBSERVATORY", line2="FIRST LIGHT 2027")   # a long line that still fits at 9.5 mm
PRICE = 329       # set at Step 0 from the cost to a 50% margin (PREMIUM band $150-350); see BUILD_NOTES.md

# ------------------------------------------------------------------ materials (added here, not in model.py)
SKY = "acrylic_bronze_3"           # transparent bronze (smoked) cast acrylic 3 mm: a warm night sky that still edge-lights
model.MATERIALS.setdefault(SKY, dict(t=3.0, label='Cast acrylic, transparent bronze 3 mm', render="acrylic_clear",
                                     laser=True))
costing.RATES.setdefault(SKY, ("Pololu", 6.0, 0.15, "ESTIMATE (tinted transparent cast acrylic; clear 3 mm is $5/sqft "
                                                   "VERIFIED, tint priced +20%)", "https://www.pololu.com/docs/0J24/2"))

W6, W3, B6, B3, B12 = "walnut_6", "walnut_3", "birch_6", "birch_3", "birch_12"
QR = W3                            # quarter-rib stock (the front arch is walnut_6)
TIER = B12                         # seating tiers: one 12 mm birch layer per tier (a real riser)
T = lambda m: model.MATERIALS[m]["t"]  # noqa: E731
C = SLOT_CLEARANCE

# ------------------------------------------------------------------ dimensions (mm)
# Base: a 4-layer walnut / birch / walnut / birch laminate, stepped down to the front, with an organic sweep at the
# front left. Each layer has its own front line: bottom + birch reveal reach the tongue (the nameplate bed), the
# walnut step layer stops at STEP_Y, the birch deck at DECK_Y.
BX0, BX1, BY1 = -122.0, 122.0, 64.0
FRONT_Y, STEP_Y, DECK_Y = -77.0, -50.0, -38.5         # front lines: tongue, walnut step, birch deck (right part)
SWEEP = ((-84.0, -16.0), (-90.0, -14.0), (-96.0, -12.0))   # per layer: x where the front-left sweep starts, y at x=BX0
Z1 = T(W3)                         # base_bottom top   3.2
Z2 = Z1 + T(B3)                    # base_reveal top   6.2
Z3 = Z2 + T(W3)                    # base_step top     9.4
DECK = Z3 + T(B3)                  # deck top         12.4
RX, RY, H = 118.0, 51.5, 137.0     # dome: plan half-ellipse (front arch half width, depth), rib apex above the deck
RIB_W, ARCH_W = 11.0, 14.0         # quarter-rib / front-arch face widths
TAB_D = DECK - Z2                  # rib / panel tabs pass through the deck + walnut step layer (6.2)
CROWN_R, CROWN_FRONT = 28.0, -5.6  # crown plate radius, its straight front edge (y)
CM = W3                            # crown stock
TAB_R0, TAB_R1 = 16.0, 20.5        # rib top tabs (radial span) into the crown
Z_CROWN = H * math.sqrt(1 - (CROWN_R / RX) ** 2)     # crown underside above the deck
QUARTER_PHI = (22.0, 45.0, 90.0, 135.0, 158.0)                   # meridian quarter ribs (plan angle from +x toward the back)
PANEL_Y = 52.5                     # sky panel front face (y), just behind the seating and the back rib; back 55.5
# Sky panel half width at each height above the deck: the largest outline that stays inside the front arch's
# silhouette from every hero view (az +-18..26, el 10..15; panel_fit() recomputes it), so no glass shows outside
# the dome and the far rib hides the near edge.
PANEL_PROFILE = [(0, 101), (8, 100), (16, 98), (24, 96), (32, 94), (40, 91), (48, 88), (56, 84), (64, 80), (72, 74),
                 (80, 68), (88, 62), (96, 54), (104, 44), (108, 38), (112, 32), (116, 25), (120, 16), (124, 4),
                 (125, 0)]
PANEL_RX = 100.0
HORIZON = 38.5                     # glowing horizon line on the sky panel (above the deck), just over the top tier
LED_LEN, LED_W = 196.0, 9.0        # LED channel in the birch reveal layer
LED_Z = Z1 + 1.6                   # panel bottom edge rests on the LED strip
TIERS = [(58.0, 30.0), (77.0, 36.0), (96.0, 42.0)]   # seating tier inner half-ellipses (rx, ry); pit = TIERS[0]
TIER_OUT = (116.0, 50.0)          # outer edge: wraps to the arch feet; the quarter ribs land on the top tier
TIER_Y0 = T(W6) / 2 + 0.2         # tiers start just behind the front arch
STAIR_PHI, STAIR_HW = (33.0, 147.0), 7.0            # two stair cut-throughs (plan angle, half width)
PIT_Y = 4.0                        # projector plinth centre (y)
PLINTH = ((W6, 24.0), (B3, 21.0), (W3, 17.0))       # stacked plinth discs (walnut / birch / walnut)
PLINTH_T = sum(T(m) for m, _ in PLINTH)
COL_Y0 = PIT_Y - T(W6) / 2         # column front face (y)
WASHER = 1.0
BAR_BACK = COL_Y0 - WASHER         # bar back face (y)
BAR_MID = BAR_BACK - T(W6) / 2     # bar centre plane (y)
PIVOT_H = 62.0                     # pivot above the deck
ZP = DECK + PIVOT_H                # pivot (world z) 74.4
COL_TOP_HW, COL_TAPER = 8.0, 0.21  # column half width at the pivot, widening downward per mm (tapered flat column)
HUB_R, BAR_HH, ARM = 15.0, 4.0, 44.0   # bar hub radius, half height, pivot -> globe centre
STOP_R, STOP_DEG = 10.0, 22.0      # stop pin radius below the pivot, +- tilt
GLOBE_R, RING_IN = 22.5, 18.0      # globe sphere radius (45 mm globes), half-ring inner radius
B_OFF, C_OFF = 8.0, 9.0            # lattice disc offsets (x'' for B discs, z'' for C discs)
TILT_SHOW = -12.0                  # tilt of the dumbbell in the hero render / GLB (deg; concept: left globe low)
FASCIA_X0, FASCIA_X1, FASCIA_H = -76.0, 119.0, 36.0
PLATE_INSET, PLATE_H = 3.0, 30.0
SLOPE = 16.0                       # nameplate lies back at 16 deg (a lectern in the stepped front)
NF, NP = B3, W3                    # nameplate frame birch (a pale line like the base stripes), plate walnut (low-key)
FONT = "display_medium9"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
CAP1, CAP2, LINE_GAP, TRACK = 9.5, 9.5, 4.5, 0.04   # caps (mm), gap between lines, tracking (x cap)
MIN_CAP, MIN_STEM, MIN_HAIR, MIN_GAP_MM = 9.5, 1.7, 0.5, 0.7
CROTCH_R = 0.35

HW_COST, BOX_COST = 4.40, 3.60
EXTRAS = (round(HW_COST + BOX_COST, 2),
          "brass Chicago screw 5 x 15 mm + 2 nylon washers, 3 x 14 mm brass stop pin, warm-white 5 V USB LED strip "
          "196 mm with inline switch, wood-glue sachet, 4 felt dots, 260 x 180 x 70 kraft kit box + inserts + "
          "placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)



# ------------------------------------------------------------------ helpers
def ell(cx, cy, rx, ry, res=160):
    return Polygon([(cx + rx * math.cos(2 * math.pi * i / res), cy + ry * math.sin(2 * math.pi * i / res))
                    for i in range(res)])


def rrect_corners(x0, y0, x1, y1, r):
    """Rectangle with per-corner radii r = (bl, br, tr, tl)."""
    g = box(x0, y0, x1, y1)
    for (cx, cy, sx, sy), rr in zip(((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)), r):
        if rr <= 0:
            continue
        sq = box(min(cx, cx + sx * rr), min(cy, cy + sy * rr), max(cx, cx + sx * rr), max(cy, cy + sy * rr))
        g = g.difference(sq).union(Point(cx + sx * rr, cy + sy * rr).buffer(rr, 32).intersection(sq))
    return g.buffer(0)


def opened(g, w=2.0):
    """Morphological opening: drop any sliver thinner than w (keeps 2 mm webs)."""
    return g.buffer(-w / 2, join_style=2).buffer(w / 2, join_style=2).intersection(g).buffer(0)


def biggest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def rot_rect(r0, r1, half_t, phi):
    """Plan footprint of a radial strip r0..r1 (thickness 2*half_t) at plan angle phi (deg)."""
    return affinity.rotate(box(r0, -half_t, r1, half_t), phi, origin=(0, 0))


def rho(phi):
    p = math.radians(phi)
    return 1.0 / math.sqrt((math.cos(p) / RX) ** 2 + (math.sin(p) / RY) ** 2)


def euler_xyz(ex, ey, ez):
    """Blender XYZ euler (deg) of the rotation whose columns are the world images of local x, y, z."""
    R = [[ex[0], ey[0], ez[0]], [ex[1], ey[1], ez[1]], [ex[2], ey[2], ez[2]]]
    b = math.asin(max(-1.0, min(1.0, -R[2][0])))
    if abs(math.cos(b)) > 1e-6:
        a = math.atan2(R[2][1], R[2][2])
        g = math.atan2(R[1][0], R[0][0])
    else:
        a, g = math.atan2(-R[1][2], R[1][1]), 0.0
    return tuple(round(math.degrees(v), 6) for v in (a, b, g))


def pose_frame(origin, ex, ey, ez):
    return Pose(tuple(origin), euler_xyz(ex, ey, ez))


def upright(x, y_back, z):
    return Pose((x, y_back, z), (90, 0, 0))


def flat(x, y, z):
    return Pose((x, y, z), (0, 0, 0))


# ------------------------------------------------------------------ base
def bez(p0, p1, p2, p3, n=40):
    return [tuple(((1 - t) ** 3) * a + 3 * ((1 - t) ** 2) * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d
                  for a, b, c, d in zip(p0, p1, p2, p3)) for t in [i / n for i in range(n + 1)]]


def layer_outline(yf, xs, yl):
    """Base layer outline: straight front at y = yf from x = xs to the right; left of xs the front sweeps back in a
    smooth S to (BX0, yl). Back corners r18, right-front corner r10."""
    sweep = bez((BX0, yl), (BX0 + 6.0, yl + 0.55 * (yf - yl)), (xs - 0.45 * (xs - BX0), yf), (xs, yf))
    poly = Polygon([(BX1, BY1), (BX0, BY1)] + sweep + [(BX1, yf)]).buffer(0)
    poly = poly.intersection(rrect_corners(BX0, yf - 1, BX1, BY1, (0.0, 10.0, 18.0, 18.0)))
    return poly.buffer(-5.0, join_style=1).buffer(5.0, join_style=1)


def outlines():
    return (layer_outline(FRONT_Y, *SWEEP[0]), layer_outline(STEP_Y, *SWEEP[1]), layer_outline(DECK_Y, *SWEEP[2]))


def plate_frame():
    """Nameplate frame pose data: it lies back at SLOPE, its back-bottom edge on the base bottom (in a groove through
    the birch reveal), its back face resting on the walnut step layer's front top corner (STEP_Y, Z3)."""
    a = math.radians(SLOPE)
    u = (0.0, math.cos(a), math.sin(a))               # up the slope
    n = (0.0, -math.sin(a), math.cos(a))              # out of the front face
    y_b = STEP_Y - (Z3 - Z1) / math.tan(a)
    return a, u, n, (FASCIA_X0, y_b, Z1)


def plate_groove():
    a, u, n, o = plate_frame()
    y_b = o[1]
    return box(FASCIA_X0 - C, y_b - T(NF) * math.sin(a) - C, FASCIA_X1 + C, y_b + (Z2 - Z1) / math.tan(a) + C)


def rib_list():
    """(name, phi, rho) for the quarter ribs; the arch is separate."""
    return [(f"rib_{int(p):03d}", p, rho(p)) for p in QUARTER_PHI]


def deck_slots():
    """Through both the walnut step layer and the birch deck (the tabs are TAB_D = 6.2 deep)."""
    s = []
    ht = T(W6) / 2 + C
    for sgn in (1, -1):    # arch feet (the arch's mid plane is y = 0)
        x0, x1 = RX - ARCH_W + 1.5 - C, RX - 1.5 + C
        s.append(box(x0, -ht, x1, ht) if sgn > 0 else box(-x1, -ht, -x0, ht))
    s.append(panel_slot())   # (the quarter ribs land on the top seating tier)
    s.append(box(-12.0 - C, COL_Y0 - C, 12.0 + C, COL_Y0 + T(W6) + C))                  # column tab
    return unary_union(s)


def base_parts():
    f1, f3, f4 = outlines()
    yc = PANEL_Y + T(SKY) / 2
    led = box(-LED_LEN / 2, yc - LED_W / 2, LED_LEN / 2, yc + LED_W / 2)
    cable = box(56.0, yc, 60.5, BY1 + 5)
    l1 = biggest(opened(f1, 2.2))
    l2 = biggest(opened(f1.difference(plate_groove()).difference(led).difference(cable), 2.2))
    l3 = biggest(opened(f3.difference(deck_slots()), 2.2))
    l4 = biggest(opened(f4.difference(deck_slots()), 2.2))
    return [
        Part("base_bottom", W3, l1, poses=[flat(0, 0, 0)],
             note="Walnut 3.2 base bottom (full outline: the front tongue carries the nameplate). Floor of the LED "
                  "channel and of the nameplate groove."),
        Part("base_reveal", B3, l2, poses=[flat(0, 0, Z1)],
             note=f"Birch 3 reveal layer (first pale stripe), flush with the bottom: {LED_LEN:.0f} x {LED_W:.0f} mm "
                  f"LED channel under the sky panel + cable notch to the back edge; the nameplate groove at the "
                  f"front."),
        Part("base_step", W3, l3, poses=[flat(0, 0, Z2)],
             note="Walnut 3.2 step layer: its front line steps back from the tongue (the nameplate leans on its "
                  "front top edge); through-slots for the rib feet, the sky panel and the column tab."),
        Part("deck", B3, l4, poses=[flat(0, 0, Z3)],
             note="Birch 3 deck (second pale stripe, the pit floor): steps back again from the walnut layer, same "
                  "through-slots."),
    ]


# ------------------------------------------------------------------ ribs + crown
TIER_H = T(TIER)


def ell_r(rx, ry, phi):
    p = math.radians(phi)
    return 1.0 / math.sqrt((math.cos(p) / rx) ** 2 + (math.sin(p) / ry) ** 2)


def seat_section(phi):
    """The seating solid cut by the vertical plane at plan angle phi, in rib coordinates (radial r, height z)."""
    ro = ell_r(*TIER_OUT, phi)
    return unary_union([box(ell_r(*TIERS[k], phi), -1.0, ro, TIER_H * (k + 1)) for k in range(len(TIERS))])


def tab_r(phi):
    """Radial span of a rib's top tab into the crown: the ribs nearest the arch tab in further out (crown webs)."""
    return (TAB_R0, TAB_R1) if 30.0 <= phi <= 150.0 else (TAB_R1 + 1.0, TAB_R1 + 4.5)


def rib_tab(phi, r_out):
    """Foot tab of a quarter rib into the top tier: radial span (r0, r1)."""
    z = TIER_H * len(TIERS)
    r_in = (r_out - RIB_W) * math.sqrt(1 - (z / (H - RIB_W)) ** 2)
    r_o = r_out * math.sqrt(1 - (z / H) ** 2)
    m = 2.5 + 1.8 * abs(math.cos(math.radians(phi)))   # the tier's inner curve turns fastest off the axis
    return max(r_in, ell_r(*TIERS[-1], phi)) + m, min(r_o, ell_r(*TIER_OUT, phi)) - m


def rib_profile(r_out, full=False, phi=None):
    """Rib in its own plane: local x = radial distance (negative for the arch's left half), y = height above the
    deck. The arch (full) stands on the deck; quarter ribs land on the seating (bottom edge stepped to the tiers,
    one tab into the top tier) and stop at TAB_R0 from the axis."""
    n = 120
    w = ARCH_W if full else RIB_W
    outer = [(r_out * math.cos(t), H * math.sin(t)) for t in [i * math.pi / 2 / n for i in range(n + 1)]]
    ri, hi = r_out - w, H - w
    inner = [(ri * math.cos(t), hi * math.sin(t)) for t in [i * math.pi / 2 / n for i in range(n + 1)]]
    if full:
        outer_poly = Polygon(list(reversed(outer)) + [(-x, y) for x, y in outer[1:]])
        inner_poly = Polygon(list(reversed(inner)) + [(-x, y) for x, y in inner[1:]])
        cap = box(-CROWN_R + 1, 0, CROWN_R - 1, Z_CROWN)
        body = outer_poly.union(cap).difference(inner_poly).intersection(box(-r_out - 1, 0, r_out + 1, Z_CROWN))
        tabs = [box(TAB_R0, Z_CROWN - 0.5, TAB_R1, Z_CROWN + T(CM)), box(-TAB_R1, Z_CROWN - 0.5, -TAB_R0,
                                                                          Z_CROWN + T(CM))]
        feet = [box(ri + 1.5, -TAB_D, r_out - 1.5, 0.5), box(-r_out + 1.5, -TAB_D, -ri - 1.5, 0.5)]
        g = unary_union([body] + tabs + feet).buffer(0)
    else:
        outer_poly = Polygon([(0, 0)] + outer + [(0, H)])
        inner_poly = Polygon([(0, 0)] + inner + [(0, hi)])
        t0, t1 = tab_r(phi)
        cap = box(0, 0, CROWN_R - 1, Z_CROWN)
        body = outer_poly.union(cap).difference(inner_poly).intersection(box(t0, 0, r_out + 1, Z_CROWN))
        body = body.difference(seat_section(phi)).intersection(box(0, TIER_H * len(TIERS), 400, 400))
        tabs = [box(t0, Z_CROWN - 0.5, t1, Z_CROWN + T(CM))]
        r0, r1 = rib_tab(phi, r_out)
        zt = TIER_H * len(TIERS)
        g = biggest(opened(body, 2.2))
        g = unary_union([g] + tabs + [box(r0, zt - 6.0, r1, zt + 0.5)]).buffer(0)
    return biggest(opened(g, 2.2))


def rib_pose(phi, t):
    p = math.radians(phi)
    return Pose((-(t / 2) * math.sin(p), (t / 2) * math.cos(p), DECK), (90.0, 0.0, phi))


def crown_shape():
    d = Point(0, 0).buffer(CROWN_R, 96).intersection(box(-CROWN_R, CROWN_FRONT, CROWN_R, CROWN_R))
    ht = T(W6) / 2 + C
    slots = [box(TAB_R0 - C, -ht, TAB_R1 + C, ht), box(-TAB_R1 - C, -ht, -TAB_R0 + C, ht)]
    slots += [rot_rect(tab_r(phi)[0] - C, tab_r(phi)[1] + C, T(QR) / 2 + C, phi) for phi in QUARTER_PHI]
    return d.difference(unary_union(slots)).buffer(0)


def dome_parts():
    ps = [Part("rib_arch", W6, rib_profile(RX, full=True), poses=[rib_pose(0.0, T(W6))],
               note=f"Walnut 6.4 front rib arch (the section edge), {2 * RX:.0f} wide x {H:.0f} mm above the deck, "
                    f"{ARCH_W:.0f} mm face; 2 foot tabs through the deck, 2 top tabs into the crown.")]
    for name, phi, r in rib_list():
        ps.append(Part(name, QR, rib_profile(r, phi=phi), poses=[rib_pose(phi, T(QR))],
                       note=f"Walnut {T(QR):.1f} meridian quarter rib at {phi:.0f} deg (plan): springs from the top "
                            f"seating tier (stepped foot + tab into the tier), top tab into the crown."))
    ps.append(Part("crown", CM, crown_shape(), poses=[flat(0, 0, DECK + Z_CROWN)],
                   note="Walnut 3.2 crown plate: the 5 rib top tabs push up through its slots (flush on top)."))
    return ps


# ------------------------------------------------------------------ sky panel (stars engraved on the BACK face)
# (x, height above the deck) in mm
DIPPER = [(-74, 52), (-63, 60), (-52, 63), (-41, 59), (-39, 47), (-25, 44), (-22, 56), (-41, 59)]
CASSIOPEIA = [(-20, 104), (-10, 96), (0, 103), (10, 94), (20, 101)]
ORION = [(42, 78), (48, 70), (52, 58), (57, 56), (62, 54), (67, 68), (62, 54), (64, 44), (57, 56), (52, 58), (46, 44)]
CYGNUS = [[(-44, 90), (-38, 79), (-32, 68)], [(-50, 74), (-38, 79), (-26, 84)]]
SPARKLES = [(-12, 82, 7.0), (14, 110, 5.0), (-62, 74, 5.5), (80, 48, 5.0), (6, 62, 5.0), (30, 88, 4.5)]
LIFT = DECK - LED_Z                # panel local y = height above the deck + LIFT


def panel_w(h):
    """Panel half width at height h above the deck (PANEL_PROFILE, linear between rows, 1 mm safety)."""
    pr = PANEL_PROFILE
    if h <= pr[0][0]:
        return pr[0][1] - 1.0
    for (h0, w0), (h1, w1) in zip(pr, pr[1:]):
        if h0 <= h <= h1:
            return w0 + (w1 - w0) * (h - h0) / (h1 - h0) - 1.0
    return 0.0


def panel_outline():
    pts = [(panel_w(h), h) for h in [i * 0.5 for i in range(0, 2 * PANEL_PROFILE[-1][0] + 1)]]
    pts = [p for p in pts if p[0] > 0]
    top = pts[-1][1] + 0.5
    return Polygon([(-pts[0][0], -LIFT)] + [(-w, h) for w, h in pts] + [(0, top)] +
                   [(w, h) for w, h in reversed(pts)] + [(pts[0][0], -LIFT)]).buffer(0)


def panel_fit(views=None, dist=700.0, centre=(0.0, -5.0, 75.0)):
    """Recompute PANEL_PROFILE: for each height, the largest half width whose panel points (front and back face)
    project inside the front arch's outer silhouette from every hero view (pinhole camera ~ the studio framing)."""
    views = views or [(a, e) for a in (-26, -22, -18, 18, 22, 26) for e in (10, 13, 15)]

    def cam(az, el):
        d = (math.sin(math.radians(az)) * math.cos(math.radians(el)),
             -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)))
        pos = [centre[i] + d[i] * dist for i in range(3)]
        f = [-v for v in d]
        n = math.hypot(f[1], f[0])
        r = (f[1] / n, -f[0] / n, 0.0)
        u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])

        def P(p):
            v = [p[i] - pos[i] for i in range(3)]
            z = sum(v[i] * f[i] for i in range(3))
            return (sum(v[i] * r[i] for i in range(3)) / z, sum(v[i] * u[i] for i in range(3)) / z)
        return P

    def arch(P, y):
        return Polygon([P((RX * math.cos(t), y, DECK + H * math.sin(t))) for t in [i * math.pi / 200
                                                                                   for i in range(201)]])
    cams = [cam(a, e) for a, e in views]
    sil = [arch(P, -T(W6) / 2).union(arch(P, T(W6) / 2)) for P in cams]
    prof = []
    for h in range(0, int(H), 4):
        w = 0
        for x in range(0, int(RX)):
            if all(A.contains(Point(P((sx * x, y, DECK + h)))) for P, A in zip(cams, sil) for sx in (1, -1)
                   for y in (PANEL_Y, PANEL_Y + T(SKY))):
                w = x
            else:
                break
        prof.append((h, w))
    return prof


def sparkle(cx, cy, r):
    return G.star(cx, cy, r, r * 0.2, n=4, rot=90).union(Point(cx, cy).buffer(r * 0.24, 16))


def sky_art():
    """Stars in 3 sizes over the whole window, 4 constellations (1.6 mm lines), 6 four-point sparkles, a dense
    Milky Way band and a glowing horizon line just above the top seating tier. Coordinates: x, height above the
    deck."""
    rnd = random.Random(1224)
    win = panel_outline().buffer(-3.5).intersection(box(-200, HORIZON + 3.0, 200, 200))
    lines, dots = [], []
    for cons in (DIPPER, CASSIOPEIA, ORION) + tuple(CYGNUS):
        lines.append(LineString(cons).buffer(0.55, cap_style=1, join_style=1))
        for x, y in cons:
            dots.append(Point(x, y).buffer(rnd.choice((1.3, 1.6, 2.0)), 24))
    spark = [sparkle(*s) for s in SPARKLES]
    taken = unary_union(lines + dots + spark).buffer(3.0)
    mw = []                                   # Milky Way: a dense diagonal band, lower left -> upper right
    for i in range(20000):
        if len(mw) >= 420:
            break
        t = rnd.random()
        x = -40 + 100 * t
        y = 46 + 60 * t + 5 * math.sin(t * 4.0)
        off = rnd.gauss(0, 3.2 + 2.6 * math.sin(math.pi * t))
        px, py = x - off * 0.52, y + off * 0.85
        r = rnd.choice((0.4, 0.4, 0.5, 0.5, 0.6, 0.75))
        c = Point(px, py).buffer(r, 10)
        if win.contains(c) and c.distance(taken) > 0.6 and all(c.distance(q) > 1.0 for q in mw):
            mw.append(c)
    field = []
    for i in range(8000):
        if len(field) >= 200:
            break
        x, y = rnd.uniform(-98, 98), rnd.uniform(HORIZON + 3, 122)
        r = rnd.choice((0.55, 0.55, 0.55, 0.8, 0.8, 1.15))
        c = Point(x, y).buffer(r, 16)
        if win.contains(c) and c.distance(taken) > 1.5 and all(c.distance(q) > 3.4 for q in field + mw):
            field.append(c)
    hw = panel_w(HORIZON) - 3.0
    horizon = [box(-hw, HORIZON - 1.0, hw, HORIZON + 1.0)]
    horizon += [Point(x + 1.7 * (k % 2), HORIZON + 3.0 + 2.2 * k).buffer(0.5 - 0.1 * k, 10) for k in range(2) for x in [-hw + 2 + 3.4 * i for i in range(int((2 * hw - 6) / 3.4) + 1)]]   # haze
    art = unary_union([a.intersection(win) for a in lines + dots + spark] + mw + field + horizon)
    return art.buffer(0)


def panel_slot():
    w = panel_w(0) + 0.4
    return box(-w, PANEL_Y - 0.1, w, PANEL_Y + T(SKY) + 0.1)    # 3.2 mm, snug


def panel_part():
    art = affinity.translate(sky_art(), 0, LIFT)
    shape = affinity.translate(panel_outline(), 0, LIFT)
    return Part("sky_panel", SKY, shape, engrave=art, engrave_face="bottom",
                poses=[upright(0, PANEL_Y + T(SKY), LED_Z)],
                note="Clear cast acrylic 3 mm sky panel standing just behind the seating, its outline the largest "
                     "that stays inside the front arch from every hero view. Stars, constellations, Milky Way and a "
                     "horizon line ENGRAVED ON THE BACK FACE (file mirrored) so they glow warm from the LED strip its "
                     "bottom edge rests on. Keep the protective film on the front face until assembly.")


# ------------------------------------------------------------------ seating (3 x 12 mm birch tiers + stair blocks)
def tier_mid(k):
    a = TIERS[k]
    b = TIERS[k + 1] if k + 1 < len(TIERS) else TIER_OUT
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def stair_channel(phi):
    return rot_rect(0.0, 140.0, STAIR_HW, phi)


def tier_parts():
    ps = []
    for k, (rx, ry) in enumerate(TIERS):
        ztop = TIER_H * (k + 1)
        xo = RX * math.sqrt(1 - (ztop / H) ** 2) - 1.0          # never outside the arch silhouette
        out = ell(0, 0, *TIER_OUT, 240).intersection(box(-xo, TIER_Y0, xo, 200))
        inner = ell(0, 0, rx, ry, 240).union(unary_union([stair_channel(p).intersection(ell(0, 0, *tier_mid(k), 240))
                                                          for p in STAIR_PHI]))
        g = out.difference(inner)
        if k == len(TIERS) - 1:
            for name, phi, r in rib_list():
                r0, r1 = rib_tab(phi, r)
                g = g.difference(rot_rect(r0 - C, r1 + C, T(QR) / 2 + C, phi))
        g = biggest(opened(g.buffer(0), 2.2))
        ps.append(Part(f"seat_tier_{k + 1}", TIER, g, poses=[flat(0, 0, DECK + k * TIER_H)],
                       note=f"Birch 12 seating tier {k + 1} (a 12 mm riser; inner half-ellipse {2 * rx:.0f} x "
                            f"{ry:.0f} mm, two stair cut-throughs); ends wrap to the front arch's feet. Glue stacked"
                            + (", the quarter-rib tabs drop into its slots." if k == len(TIERS) - 1 else ".")))
        blk = stair_channel(STAIR_PHI[0]).intersection(ell(0, 0, *tier_mid(k), 240)).difference(
            ell(0, 0, rx, ry, 240)).intersection(box(-200, TIER_Y0, 200, 200))
        blk = biggest(opened(blk.buffer(0), 2.0))
        zb = DECK + k * TIER_H
        ps.append(Part(f"stair_{k + 1}", B6, blk,
                       poses=[flat(0, 0, zb), Pose((0, 0, zb + T(B6)), (0, 180, 0))],
                       note=f"Birch 6 stair block (x2, the left one turned over): the half step inside tier "
                            f"{k + 1}'s stair cut-through."))
    return ps


# ------------------------------------------------------------------ projector
def col_hw(z_below):
    return COL_TOP_HW + COL_TAPER * z_below


def column_shape():
    zp = PIVOT_H - PLINTH_T                    # pivot above the plinth top
    body = Polygon([(-col_hw(zp), 0), (col_hw(zp), 0), (COL_TOP_HW, zp), (-COL_TOP_HW, zp)])
    g = body.union(Point(0, zp).buffer(COL_TOP_HW, 48)).union(box(-12.0, -PLINTH_T - TAB_D, 12.0, 0.5))
    g = g.difference(Point(0, zp).buffer(2.6, 32)).difference(Point(0, zp - STOP_R).buffer(1.45, 24))
    return g.buffer(0), zp


def bar_shape():
    g = Point(0, 0).buffer(HUB_R, 64).union(box(-ARM - 8.0, -BAR_HH, ARM + 8.0, BAR_HH))
    a0, a1 = math.radians(-90 - STOP_DEG), math.radians(-90 + STOP_DEG)
    arc = LineString([(STOP_R * math.cos(a0 + (a1 - a0) * i / 40), STOP_R * math.sin(a0 + (a1 - a0) * i / 40))
                      for i in range(41)]).buffer(1.7, cap_style=1)
    return g.difference(Point(0, 0).buffer(2.65, 32)).difference(arc).buffer(0)


def half_ring(top=True, side=1):
    a = Point(0, 0).buffer(GLOBE_R, 96).difference(Point(0, 0).buffer(RING_IN, 96))
    a = a.intersection(box(-30, 0, 30, 30) if top else box(-30, -30, 30, 0))
    bar = box(-30, -BAR_HH - 0.1, 8.0 + 0.2, BAR_HH + 0.1) if side > 0 else box(-8.2, -BAR_HH - 0.1, 30, BAR_HH + 0.1)
    return biggest(opened(a.difference(bar), 2.0))


def disc_b():
    """Lattice disc across the bar (plane y-z''): local x = y (back +), local y = z''."""
    r = math.sqrt(GLOBE_R ** 2 - B_OFF ** 2)
    g = Point(0, 0).buffer(r, 64)
    g = g.difference(box(-T(W6) / 2 - C, -BAR_HH - C, T(W6) / 2 + C, BAR_HH + C))      # bar passes through
    for v in (C_OFF, -C_OFF):
        g = g.difference(box(0, v - T(B3) / 2 - C / 2, r + 2, v + T(B3) / 2 + C / 2))     # half-lap from the back
    zr = math.sqrt(RING_IN ** 2 - B_OFF ** 2) - 0.3
    g = g.difference(box(-T(B3) / 2 - C / 2, zr, T(B3) / 2 + C / 2, r + 2))
    g = g.difference(box(-T(B3) / 2 - C / 2, -r - 2, T(B3) / 2 + C / 2, -zr))
    return biggest(opened(g, 2.0))


def disc_c():
    """Lattice disc along the bar (plane x''-y): local x = x'', local y = y (back +)."""
    r = math.sqrt(GLOBE_R ** 2 - C_OFF ** 2)
    g = Point(0, 0).buffer(r, 64)
    for u in (B_OFF, -B_OFF):
        g = g.difference(box(u - T(B3) / 2 - C / 2, -r - 2, u + T(B3) / 2 + C / 2, 0))   # half-lap from the front
    xr = math.sqrt(RING_IN ** 2 - C_OFF ** 2) - 0.3
    g = g.difference(box(xr, -T(B3) / 2 - C / 2, r + 2, T(B3) / 2 + C / 2))
    g = g.difference(box(-r - 2, -T(B3) / 2 - C / 2, -xr, T(B3) / 2 + C / 2))
    return biggest(opened(g, 2.0))


def bar_frame(theta):
    t = math.radians(theta)
    ex = (math.cos(t), 0.0, math.sin(t))
    ez = (-math.sin(t), 0.0, math.cos(t))
    return ex, ez


def add(p, v, k=1.0):
    return tuple(a + k * b for a, b in zip(p, v))


def projector_parts(theta=TILT_SHOW):
    ex, ez = bar_frame(theta)
    ny = (0.0, -1.0, 0.0)
    Y = (0.0, 1.0, 0.0)
    col, zp_local = column_shape()
    zpl = DECK + PLINTH_T
    ps = []
    z = DECK
    for i, (m, r) in enumerate(PLINTH):
        nm = ("plinth_lower", "plinth_mid", "plinth_upper")[i]
        ps.append(Part(nm, m, Point(0, PIT_Y).buffer(r, 96).difference(
            box(-12 - C, COL_Y0 - C, 12 + C, COL_Y0 + T(W6) + C)), poses=[flat(0, 0, z)],
            note=f"{'Walnut' if m.startswith('walnut') else 'Birch'} {T(m):.1f} plinth disc r{r:.0f} "
                 f"({nm.split('_')[1]}); the stack reads walnut / birch / walnut."))
        z += T(m)
    ps.append(Part("column", W6, col, poses=[upright(0, COL_Y0 + T(W6), zpl)],
                   note=f"Walnut 6.4 tapered flat column ({2 * col_hw(PIVOT_H - PLINTH_T):.0f} mm at the foot, "
                        f"{2 * COL_TOP_HW:.0f} mm at the pivot); 5.2 mm pivot hole (Chicago screw post, snug) and a "
                        f"2.9 mm hole {STOP_R:.0f} mm below it for the pressed-in 3 mm brass stop pin; tab through the "
                        f"plinth, deck and step layer."))
    P = (0.0, BAR_BACK, ZP)
    ps.append(Part("bar", W6, bar_shape(), poses=[pose_frame(P, ex, ez, ny)],
                   note=f"Walnut 6.4 projector bar: hub r{HUB_R:.0f} with a 5.3 mm running hole for the brass "
                        f"Chicago screw and an arc slot for the stop pin (+-{STOP_DEG:.0f} deg tilt), arms "
                        f"{2 * ARM:.0f} mm between globe centres."))
    rb, rc = [], []
    hr_top, hr_bot = [], []
    for side in (1, -1):
        gc = add((0.0, BAR_MID, ZP), ex, side * ARM)
        for off in (B_OFF, -B_OFF):
            o = add(add(gc, ex, off - T(B3) / 2), (0, 0, 0))
            rb.append(pose_frame(o, Y, ez, ex))
        for off in (C_OFF, -C_OFF):
            o = add(gc, ez, off - T(B3) / 2)
            rc.append(pose_frame(o, ex, Y, ez))
        o = add(gc, (0.0, 1.0, 0.0), T(B3) / 2)
        (hr_top if side > 0 else hr_top).append((side, pose_frame(o, ex, ez, ny)))
    ps.append(Part("globe_disc_b", B3, disc_b(), poses=rb,
                   note="Birch 3 globe lattice disc ACROSS the bar (4 per kit): bar passes through its centre hole; "
                        "half-lap slots from the back edge for the long discs, notches top + bottom for the "
                        "half-rings."))
    ps.append(Part("globe_disc_c", B3, disc_c(), poses=rc,
                   note="Birch 3 globe lattice disc ALONG the bar (4 per kit): half-lap slots from the front edge, "
                        "end notches for the half-rings."))
    for side, pose in hr_top:
        nm = "R" if side > 0 else "L"
        ps.append(Part(f"globe_ring_top_{nm}", B3, half_ring(True, side), poses=[pose],
                       note="Birch 3 globe half-ring (top): drops into the disc notches, ends glued on the bar."))
        ps.append(Part(f"globe_ring_bot_{nm}", B3, half_ring(False, side), poses=[pose],
                       note="Birch 3 globe half-ring (bottom)."))
    return ps


def globe_offsets(side):
    """For pose math in the half rings: the ring shapes are drawn around the globe centre, so their pose origin
    must be the globe centre (handled in projector_parts by drawing them about (0,0))."""
    return side * ARM


def projector_components(theta=TILT_SHOW):
    ex, ez = bar_frame(theta)
    zs = ZP - STOP_R
    return [
        Component("chicago_screw_head", "cyl", (5.0, 1.8), "brass",
                  [Pose((0, BAR_BACK - T(W6), ZP), (90, 0, 0))], note="brass Chicago screw cap (front)"),
        Component("chicago_screw_back", "cyl", (5.0, 1.8), "brass",
                  [Pose((0, COL_Y0 + T(W6) + 1.8, ZP), (90, 0, 0))], note="brass Chicago screw post cap (back)"),
        Component("nylon_washer", "cyl", (5.0, WASHER), "paper", [Pose((0, COL_Y0, ZP), (90, 0, 0))]),
        Component("stop_pin", "cyl", (1.5, T(W6) * 2 + WASHER), "brass",
                  [Pose((0, COL_Y0 + T(W6), zs), (90, 0, 0))], note="3 mm brass stop pin"),
        Component("led_strip", "box", (LED_LEN, 8.0, 1.6), "paper",
                  [Pose((-LED_LEN / 2, PANEL_Y + T(SKY) / 2 - 4.0, Z1), (0, 0, 0))],
                  note="warm-white USB LED strip under the sky panel"),
    ]


# ------------------------------------------------------------------ nameplate (walnut frame + birch plate)
def _run(s, cap):
    g = G.text(s, FONT, cap, 0.0, 0.0, "left", TRACK * cap)
    return g.buffer(CROTCH_R, join_style=1).buffer(-CROTCH_R, join_style=1)


def line_width(s, cap):
    return G.text_width(s, FONT, cap) + TRACK * cap * max(len(s) - 1, 0)


def notched(w, h, r):
    g = box(0, 0, w, h)
    for cx, cy in ((0, 0), (w, 0), (w, h), (0, h)):
        g = g.difference(Point(cx, cy).buffer(r, 32))
    return g.buffer(0)


def min_stem(g):
    ps = [p for p in G.polys(g) if p.area > 0]
    if not ps:
        return 99.0
    tall = max(p.bounds[3] - p.bounds[1] for p in ps)
    ws = [2 * polylabel(p, tolerance=0.02).distance(p.exterior) for p in ps if p.bounds[3] - p.bounds[1] >= 0.5 * tall]
    return min(ws) if ws else 99.0


DENY = ["UNIVERSITY", "COLLEGE", "STATE", "INSTITUTE", "ACADEMY", "U OF", "SCHOOL", "MUSEUM", "SCIENCE CENTER",
        "SCIENCE CENTRE", "SOCIETY", "FOUNDATION", "NASA", "SMITHSONIAN", "HAYDEN", "ROSE CENTER", "GRIFFITH",
        "ADLER", "ZEISS", "SPITZ", "MORRISON", "FISKE", "CHABOT", "FLEISCHMANN", "MCDONNELL", "BURKE BAKER",
        "BUHL", "FELS", "FRANKLIN", "EXPLORATORIUM", "IMAX", "DISNEY", "STAR WARS", "STAR TREK", "INC", "LLC",
        "LTD", "CO", "COMPANY", "SPONSORED", "PRESENTED BY", "CITY OF", "COUNTY", "DISTRICT"]
VENUE = r"(?:DOME|PLANETARIUM|OBSERVATORY|STAR THEATER|STAR THEATRE|SKY THEATER|SKY THEATRE|STARDOME)"
LINE1_RE = r"(?:THE )?[A-Z][A-Z'\-&. ]{0,22} " + VENUE
LINE2_RE = r"[A-Z0-9][A-Z0-9 &'.\-]{0,15} (?:19|20)[0-9]{2}"


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().upper().replace("\u2019", "'"))


def check_text(line1, line2):
    l1, l2 = norm(line1), norm(line2)
    if not re.fullmatch(LINE1_RE, l1):
        raise ValueError(f"line1 {l1!r}: a name + DOME / PLANETARIUM / OBSERVATORY / STAR THEATER")
    if not re.fullmatch(LINE2_RE, l2):
        raise ValueError(f"line2 {l2!r}: a generic event line ending in a year (REOPENED 2027)")
    for s in (l1, l2):
        padded = f" {re.sub(r'[^A-Z0-9 ]', ' ', s)} "
        for d in DENY:
            if f" {d} " in padded:
                raise ValueError(f"{s!r} contains {d!r} (institution / brand / trademark): review")
    return l1, l2


def nameplate_parts(line1=LINE1, line2=LINE2):
    l1, l2 = check_text(line1, line2)
    fw = FASCIA_X1 - FASCIA_X0
    pw = fw - 2 * PLATE_INSET
    wmax = pw - 2 * 7.0
    caps = {}
    for nm, s, cap in (("line1", l1, CAP1), ("line2", l2, CAP2)):
        c = cap
        while line_width(s, c) > wmax and c > MIN_CAP - 1e-9:
            c = round(c - 0.25, 2)
        if line_width(s, c) > wmax:
            raise ValueError(f"{nm} {s!r} does not fit {wmax:.0f} mm at {MIN_CAP} mm serif caps")
        caps[nm] = c
    block = caps["line1"] + LINE_GAP + caps["line2"]
    y2 = (PLATE_H - block) / 2
    y1 = y2 + caps["line2"] + LINE_GAP
    g1 = affinity.translate(_run(l1, caps["line1"]), 0, 0)
    g2 = _run(l2, caps["line2"])
    g1 = affinity.translate(g1, pw / 2 - (g1.bounds[0] + g1.bounds[2]) / 2, y1)
    g2 = affinity.translate(g2, pw / 2 - (g2.bounds[0] + g2.bounds[2]) / 2, y2)
    eng = unary_union([g1, g2])
    st, hl, gp = min_stem(eng), min_stroke(eng), min_gap(eng)
    if st < MIN_STEM or hl < MIN_HAIR or gp < MIN_GAP_MM:
        raise ValueError(f"engraving floor: stem {st:.2f} hairline {hl:.2f} gap {gp:.2f}")
    fascia = notched(fw, FASCIA_H, 4.0)
    plate = notched(pw, PLATE_H, 4.0)
    _, u, nrm, o = plate_frame()
    ex = (1.0, 0.0, 0.0)
    po = add(add(add(o, ex, PLATE_INSET), u, (FASCIA_H - PLATE_H) / 2), nrm, T(NF))
    ps = [Part("name_frame", NF, fascia, poses=[pose_frame(o, ex, u, nrm)],
               note=f"Birch 3 nameplate frame: lies back at {SLOPE:.0f} deg in the stepped base front, its bottom "
                    f"edge in the groove through the birch reveal, its back on the walnut step layer's front edge "
                    f"(glue both lines)."),
          Part("name_plate", NP, plate, engrave=eng, poses=[pose_frame(po, ex, u, nrm)],
               note=f"Walnut 3.2 nameplate, engraved per order (Fraunces Medium serif caps {caps['line1']} / "
                    f"{caps['line2']} mm), glued centred on the birch frame ({PLATE_INSET:.0f} mm birch border). "
                    f"Walnut keeps it quieter than the lit sky (rule 16).")]
    return ps, dict(caps=caps, stem=st, hair=hl, gap=gp)


# ------------------------------------------------------------------ assembly of everything
def build(line1=LINE1, line2=LINE2, theta=TILT_SHOW):
    nps, info = nameplate_parts(line1, line2)
    parts = base_parts() + dome_parts() + [panel_part()] + tier_parts() + projector_parts(theta) + nps
    comps = projector_components(theta)
    return parts, comps, info


# ------------------------------------------------------------------ checks
def _apply(pose, x, y, z):
    a, b, g = [math.radians(v) for v in pose.rot]
    ca, sa, cb, sb, cg, sg = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(g), math.sin(g)
    # Rx
    y, z = y * ca - z * sa, y * sa + z * ca
    # Ry
    x, z = x * cb + z * sb, -x * sb + z * cb
    # Rz
    x, y = x * cg - y * sg, x * sg + y * cg
    return x + pose.loc[0], y + pose.loc[1], z + pose.loc[2]


def _samples(p, pose, step=1.2):
    pts = []
    g = p.shape
    minx, miny, maxx, maxy = g.bounds
    from shapely.prepared import prep
    pg = prep(g)
    x = minx
    while x <= maxx:
        y = miny
        while y <= maxy:
            if pg.contains(Point(x, y)):
                for z in (0.0, p.t / 2, p.t):
                    pts.append(_apply(pose, x, y, z))
            y += step
        x += step
    for ring in [q.exterior for q in G.polys(g)]:
        for i in range(0, int(ring.length / 0.8)):
            c = ring.interpolate(i * 0.8)
            for z in (0.0, p.t):
                pts.append(_apply(pose, c.x, c.y, z))
    return pts


def projector_clearance(theta):
    """Smallest 3D gap (mm, approx) between any moving globe/bar part and the column, at tilt theta."""
    parts = projector_parts(theta)
    col = next(p for p in parts if p.name == "column")
    cshape, _ = column_shape()
    cpose = col.poses[0]
    y0, y1 = COL_Y0, COL_Y0 + T(W6)
    zpl = cpose.loc[2]
    worst = 99.0
    for p in parts:
        if not p.name.startswith("globe_"):
            continue
        for pose in p.poses:
            for (x, y, z) in _samples(p, pose, 1.5):
                dy = max(y0 - y, y - y1, 0.0)
                d2 = cshape.distance(Point(x, z - zpl))
                worst = min(worst, math.hypot(dy, d2) if dy > 0 else d2)
    return worst


def globe_centres(theta):
    ex, ez = bar_frame(theta)
    return [add((0.0, BAR_MID, ZP), ex, sd * ARM) for sd in (1, -1)]


_DOME_PTS = None


def dome_clearance(theta):
    """Smallest 3D gap (mm, approx) between the 45 mm globes (as spheres) and the fixed dome, crown, seating and
    sky panel parts, at tilt theta."""
    global _DOME_PTS
    if _DOME_PTS is None:
        fixed = dome_parts() + tier_parts() + [panel_part()]
        _DOME_PTS = [q for p in fixed for pose in p.poses for q in _samples(p, pose, 2.0)]
    worst = 99.0
    for c in globe_centres(theta):
        for q in _DOME_PTS:
            d = math.dist(c, q) - GLOBE_R
            if d < worst:
                worst = d
    return worst


def cost(parts, price=PRICE):
    rows = []
    for p in parts:
        minx, miny, maxx, maxy = p.shape.bounds
        cut_in = p.shape.boundary.length / 25.4
        rows.append(dict(slug=SLUG, part=p.name, material=p.material, label="", route=costing.RATES[p.material][0],
                         qty=p.qty, w_in=(maxx - minx) / 25.4, h_in=(maxy - miny) / 25.4, cut="yes", cut_in=cut_in,
                         pierces=0, engrave_sqin=costing.engrave_sqin(p.engrave), photo_sqft=0.0, photo_kind=""))
    tot = 0.0
    for r in rows:
        c, d = costing.part_cost(r)
        r["cost"] = c
        r.update(d)
        tot += c
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    u10 = tot + EXTRAS[0] + fee     # batch 10: the Pololu minimums ($25 + $15 per extra material) / 10 are < fab
    return rows, tot, u10


def stability(parts):
    dens = {"birch": 680.0, "walnut": 640.0, "acrylic": 1190.0}
    tot = mz = my = 0.0
    for p in parts:
        kind = "acrylic" if p.material.startswith("acrylic") else p.material.split("_")[0]
        for pose in p.poses:
            m = p.shape.area * p.t * dens[kind] * 1e-9
            c = p.shape.centroid
            x, y, z = _apply(pose, c.x, c.y, p.t / 2)
            tot, mz, my = tot + m, mz + m * z, my + m * y
    return dict(mass_g=round(tot * 1000), cog_z=round(mz / tot, 1), cog_y=round(my / tot, 1))


@product
def planetarium_dome_turning_projector():
    parts, comps, info = build()
    rows, fab, u10 = cost(parts)
    st = stability(parts)
    caps = info["caps"]
    tall = max(DECK + Z_CROWN + T(CM), DECK + H)          # the sky panel apex is the top
    W, D = BX1 - BX0, BY1 - FRONT_Y
    n_pieces = sum(p.qty for p in parts)
    cut_in = sum(r["cut_in"] * r["qty"] for r in rows)
    eng_sqin = sum(r["engrave_sqin"] * r["qty"] for r in rows)
    clear = min(projector_clearance(t) for t in (-STOP_DEG, -15.0, 0.0, 15.0, STOP_DEG))
    prod = Product(
        SLUG, "Planetarium Dome with Turning Projector", PRICE, "award",
        f"Planetarium dome keepsake, {W:.0f} x {D:.0f} x {tall:.0f} mm tall ({W / 25.4:.1f} x {D / 25.4:.1f} x "
        f"{tall / 25.4:.1f} in): a planetarium cut open in section - a low walnut dome of {len(QUARTER_PHI) + 1} ribs "
        f"springing from the base edges, a warm bronze acrylic star sky behind it (engraved constellations, Milky Way "
        f"and a horizon line glow from a USB LED strip), three raised birch seating tiers with stair cut-throughs "
        f"wrapping to the arch feet, and a walnut two-globe star projector (45 mm lattice globes) that tilts on a "
        f"brass pin. A walnut / birch striped laminate base steps down to the front, where the nameplate "
        f"\"{LINE1}\" / \"{LINE2}\" lies back in a lectern slope.",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["1 brass Chicago screw (binding post) 5 mm post x 15 mm + 2 nylon washers 10 mm OD",
                  "1 brass rod stop pin, 3 mm x 14 mm",
                  f"1 warm-white (2700-3000 K) 5 V USB LED strip, 8 mm wide, cut to {LED_LEN:.0f} mm, adhesive back, "
                  "1.5 m USB lead with inline switch (any USB charger; not included)",
                  "Wood glue sachet (~5 ml), 4 felt dots",
                  "Printed placement card (generic): rib angles, tier order, stair blocks, globe assembly"],
        assembly=[
            "Peel the film off the BACK face of the bronze sky panel only (the engraved face); leave the front film "
            "on until the end. The wood parts come off the laser finished.",
            "Base (4 layers, all flush at the back and sides): glue the birch reveal on the walnut bottom; stick the "
            "LED strip into the channel at the back, lights up, lead out through the notch. Glue the walnut step "
            "layer, then the birch deck (each steps back at the front). Weight with books for 1 hour.",
            "Seating: glue tier 1, 2 and 3 on the deck in order (smallest opening at the bottom), their front ends "
            "against the line of the arch-foot slots. Glue a stair block into the front half of each stair "
            "cut-through (the left blocks turned over).",
            "Projector: glue the three plinth discs (walnut, birch, walnut) over the column slot, then glue the "
            "column's tab down through them into the base, square to the front. Press the brass stop pin into the "
            "small hole below the pivot hole so it sticks out 7.5 mm at the front.",
            "Globes (x2): slide two cross discs onto each end of the bar (holes over the bar, slots to the back); push "
            "two long discs in from behind so the half-lap slots lock; drop the top half-ring into the top notches "
            "and the bottom half-ring into the bottom notches. Glue every joint with a small dot.",
            "Fit the bar on the column: Chicago screw post through the column from the back, nylon washer, then the "
            "bar's hub (stop pin in the arc slot), second washer, screw cap. Tighten until the bar holds any tilt "
            "between the stops.",
            "Sky: slide the panel down into the slot behind the seating (engraved face to the back) so its bottom "
            "edge sits on the LED strip.",
            "Dome: push the arch's two feet into the base slots; set the quarter ribs' tabs into the top tier's "
            "slots (angles on the card); press the walnut crown down over all the top tabs. Glue the feet and tabs.",
            "Nameplate: glue the walnut plate centred on the birch frame, then set the frame's bottom edge into the "
            "groove at the front and lean it back onto the walnut step (glue both lines). Peel the front film. Felt "
            "dots under the corners. Indoor use only; switch the LED on at the inline switch.",
        ],
        sample_text=f"{LINE1} / {LINE2}",
        personalization=f"Two nameplate lines, Fraunces Medium serif capitals {CAP1} mm (never smaller): line 1 a "
                        f"name + DOME / PLANETARIUM / OBSERVATORY / STAR THEATER (default {LINE1}), line 2 a generic "
                        f"event line ending in a year (default {LINE2}). Institution, school, museum and famous "
                        f"planetarium names go to review.",
    )
    by_mat = {}
    for r in rows:
        by_mat[r["material"]] = by_mat.get(r["material"], 0.0) + r["cost"]
    dclear = min(dome_clearance(t) for t in (-STOP_DEG, 0.0, STOP_DEG))
    prod.process_notes = (
        f"PREMIUM tier (MODEL_QUEUE row 125). Price ${PRICE}, set from the build cost to a 50%+ margin inside the "
        f"$150-350 band; an estimate on costing.py rates (quote pending). Reworked 2026-12-24 after the art-director "
        f"send-back (3/3): low wide dome, sky that fills the arch, stepped striped base, raised seating, 45 mm globes, "
        f"nameplate set into a sloped front.\n\n"
        f"Concept change (kit wins): the AI image drew curved dome panes; the kit uses ONE flat transparent bronze 3 mm "
        f"acrylic sky panel standing just behind the seating, edge-lit by a USB LED strip under its bottom edge, stars "
        f"engraved on its back face. Its outline is the largest that stays inside the front arch's silhouette from "
        f"every hero view (az +-18..26, el 10..15), so no glass shows outside the dome. Dome = the walnut front arch + "
        f"{len(QUARTER_PHI)} walnut meridian quarter ribs at {', '.join(f'{p:.0f}' for p in QUARTER_PHI)} deg that "
        f"spring from the top seating tier (stepped feet, tabs into the tier) and meet a walnut crown. Seating = "
        f"three 12 mm birch tiers (SendCutSend birch_12 row) + 6 small birch stair blocks forming half steps in the "
        f"two stair cut-throughs. Globes = lattice spheres of 4 cross-slotted birch discs + 2 half-rings each. The "
        f"tinted acrylic is a runtime material in this module (acrylic_bronze_3: Pololu clear rate +20%, ESTIMATE).\n\n"
        f"{len(parts)} part files, {n_pieces} pieces. Cut length {cut_in:.0f} in; billed engraving {eng_sqin:.1f} sq "
        f"in. Nameplate caps {caps['line1']} / {caps['line2']} mm, stem {info['stem']:.2f}, hairline "
        f"{info['hair']:.2f}, gap {info['gap']:.2f} mm. Over the +-{STOP_DEG:.0f} deg travel: globes to column "
        f"{clear:.1f} mm, globes to dome / seating / sky {dclear:.1f} mm.\n\n"
        f"Vendor split: walnut parts (base bottom + step, arch, ribs, crown, plinth, column, bar, nameplate) on ONE "
        f"Ponoko order (solid walnut is Ponoko-only; the nameplate is engraved there per order); the 12 mm birch "
        f"tiers on ONE SendCutSend order; the other birch parts and the bronze acrylic sky panel on ONE Pololu order "
        f"(engraving at Pololu). costing.py prices walnut on its Pololu rate row; order floors (Ponoko $50, "
        f"SendCutSend $29) are not binding at batch 10 (walnut ${by_mat.get(W6, 0) + by_mat.get(W3, 0):.0f}/unit, "
        f"birch_12 ${by_mat.get(B12, 0):.0f}/unit).\n\n"
        f"Stability: {st['mass_g']} g, centre of mass {st['cog_z']} mm up, {st['cog_y']} mm behind the arch plane "
        f"over a {D:.0f} mm deep base.\n\n"
        f"## Cost (costing.py rates, batch 10)\n\n"
        f"Fab ${fab:.2f} + EXTRAS ${EXTRAS[0]:.2f} + card fee = ${u10:.2f}/unit -> margin "
        f"**{(PRICE - u10) / PRICE * 100:.1f}%** at ${PRICE}. EXTRAS = {EXTRAS}.\n\n"
        f"## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
        f"| Order text checked, personalised nameplate DXF/SVG + packing slip (personalize.py --csv; institution / "
        f"museum / famous planetarium names go to NEEDS_REVIEW.csv) | Automated |\n"
        f"| Cut the walnut parts, engrave the nameplate, pack flat | Ponoko (fabricator) |\n"
        f"| Cut the 12 mm birch tiers | SendCutSend (fabricator) |\n"
        f"| Cut + engrave the other birch parts and the sky panel; pack the kit with the Ponoko and SendCutSend "
        f"parts, hardware and card | Pololu (fabricator, kit packer) |\n"
        f"| Chicago screw, washers, stop pin, LED strip, glue, felt dots, boxes, cards | Drop-shipped to Pololu |\n"
        f"| Glue the base, tiers, globes, ribs and nameplate; fit the bar; plug in the LED | Customer |\n\n"
        f"Still needs Andrew's hands: uploading the three orders (Ponoko and SendCutSend ship to Pololu) and "
        f"approving NEEDS_REVIEW rows.\n")
    return prod


if __name__ == "__main__":
    parts, comps, info = build()
    rows, fab, u10 = cost(parts)
    for r in sorted(rows, key=lambda r: -r["cost"]):
        print(f"{r['part']:20} {r['material']:20} x{r['qty']} {r['w_in']:5.1f}x{r['h_in']:5.1f} in  cut "
              f"{r['cut_in']:6.1f} in  eng {r['engrave_sqin']:5.2f}  ${r['cost']:6.2f}")
    print(f"fab ${fab:.2f}  unit b10 ${u10:.2f}  margin {(PRICE - u10) / PRICE * 100:.1f}% at ${PRICE}")
    for p in (199, 229, 249, 269, 279, 289, 299, 319, 349):
        _, _, u = cost(parts, p)
        print(p, round((p - u) / p * 100, 1))
    print("cut in", round(sum(r["cut_in"] * r["qty"] for r in rows)), "eng sqin",
          round(sum(r["engrave_sqin"] * r["qty"] for r in rows), 1), "pieces", sum(p.qty for p in parts))
    print("webs", {p.name: round(min_web(p.shape), 2) for p in parts})
    print("text", info)
    for t in (-STOP_DEG, -12, 0, 12, STOP_DEG):
        print("tilt", t, "column gap", round(projector_clearance(t), 2), "dome gap", round(dome_clearance(t), 1))
    print(stability(parts))
