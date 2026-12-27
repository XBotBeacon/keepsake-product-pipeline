"""cocktail-coupe-trophy (anchor-class rebuild, family 15 "Arts, music and clubs", REBUILD_PLAN section 15). MIDCHECK.

A NEW kit, "Cocktail Competition Trophy". It replaces the flat cocktail-competition-coupe-trophy (that kit's files are
not read or touched). REBUILD_PLAN s15: "a coupe with acrylic splash".

Emotion test (ART_DIRECTOR_RULES A4): the bartender's winning pour, frozen at the moment it leapt over the rim.

  * HERO: a vintage coupe glass built as a LAYERED RELIEF in clear cast acrylic (the bass anchor's idiom), with real
    3D crossing it. Back glass (clear 6 mm: bowl, knopped stem and the foot tab) / the cocktail (ruby 3 mm: the bowl
    fill and the splash) / front glass (clear 6 mm: the bowl, inset so both glass outlines read as one thick glass).
    The glass is honest clear acrylic with its own laser-polished edges; no tint, frost or helper light.
  * ELEMENT (ruby transparent cast acrylic, one stock colour): the cocktail leaps out of the bowl in a frozen surge
    that curls over the right rim (crest droplets, spray cut as holes), a drip runs down the outside of the glass,
    a spill lip runs down the FRONT face of the front glass, and a crown splash rises BEHIND the back glass:
    acrylic in front of, inside and behind the hero (rule A3).
  * GARNISH + HOOK: a gold-mirror sword pick laid ACROSS the rim (it sits in two notches, perpendicular-ish to the
    glass) with a ruby cherry on its front end: it lifts off (the removable garnish pick). A blood-orange wheel
    (solid maple peel with segment windows over a ruby flesh layer) is slit and perched on the left rim, turned to
    face the viewer.
  * METAL-LOOK: the gold-mirror pick (one metal detail).
  * BASE: walnut plinth / maple step / walnut coaster (round, under the clear foot) and a raised walnut nameplate:
    the bartender's name (10.5 mm caps) over "BEST COCKTAIL 2026" (9.5 mm caps), Fraunces Medium, engraved dark.
    The nameplate is walnut (dark), never the brightest element.

BRAND GUARDRAIL: no alcohol brand names, bottle shapes, labels or logos anywhere. Any spirits brand, competition brand,
bar / business word or TM / (R) / (C) in an order goes to NEEDS_REVIEW (never rejected, never auto-accepted).

WORLD: X right, Y back (viewer at -Y), Z up, mm. Desk at z = 0.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402  (READ ONLY: runtime rates below live in this process only)
import geom as G  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "cocktail-coupe-trophy"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
_KROOT = os.path.normcase(os.path.abspath(ROOT))
for _d in (os.path.join(ROOT, "05_3D_Models", SLUG), os.path.join(ROOT, "06_Production_Files", SLUG)):
    assert os.path.normcase(os.path.abspath(_d)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
# Solid hardwood wherever an edge shows (ply shows pale core plies on every cut edge: gate line 2). Rates are the anchor
# peers' runtime ESTIMATES (ply + 40 %); costing.py / RATES are never edited.
for key, t, label, rate in [
        ("walnut_solid_6", 6.4, 'Solid black walnut 1/4" (6.4 mm), S2S, not ply', (14.0, 0.25, "walnut ply $10 + 40 %")),
        ("maple_solid_3", 3.2, 'Solid hard maple 1/8" (3.2 mm), S2S, not ply', (11.0, 0.15, "maple ply $8 + 40 %"))]:
    MATERIALS.setdefault(key, dict(t=t, label=label, render=key.split("_")[0], laser=True))
    costing.RATES.setdefault(key, ("Pololu", rate[0], rate[1], f"ESTIMATE, QUOTE PENDING (rule 42; solid hardwood: "
                                                               f"{rate[2]}; set at runtime)", "estimate"))
# clear 6 mm cast acrylic: the shared acrylic_clear_6 entry renders as FROST in blender_build; this runtime alias is the
# same stock at the same (VERIFIED) rate, drawn CLEAR so the glass renders as the stock really looks.
MATERIALS.setdefault("acrylic_clearcast_6", dict(
    t=6.0, label='Cast acrylic, clear 6 mm (1/4"), laser-polished edges (same stock as acrylic_clear_6)',
    render="acrylic_clear", laser=True))
costing.RATES.setdefault("acrylic_clearcast_6", ("Pololu",) + tuple(costing.RATES["acrylic_clear_6"][1:3]) + (
    "as acrylic_clear_6 (VERIFIED $/sqft; cut rate ESTIMATE); runtime alias so the part renders clear",
    costing.RATES["acrylic_clear_6"][4]))
MATERIALS.setdefault("acrylic_ruby_3", dict(
    t=3.0, label="Cast acrylic, ruby red TRANSPARENT 3 mm (through-tinted stock colour; never engraved)",
    render="acrylic_ruby", laser=True))
costing.RATES.setdefault("acrylic_ruby_3", ("Pololu", 6.0, 0.15, "ESTIMATE, QUOTE PENDING (rule 42; COSTING.md "
                                                                 "coloured cast acrylic 3 mm; set at runtime)",
                                                       "estimate"))
QUOTE_PENDING = ["walnut_solid_6", "maple_solid_3", "acrylic_ruby_3", "acrylic_gold_3 (ESTIMATE in RATES)"]
W6, M3, CL, RB, GM = "walnut_solid_6", "maple_solid_3", "acrylic_clearcast_6", "acrylic_ruby_3", "acrylic_gold_3"
T = {W6: 6.4, M3: 3.2, CL: 6.0, RB: 3.0, GM: 3.0}

# ------------------------------------------------------------------ personalization (defaults = sample order)
NAME = "Marco Reyes"
LINE2 = "Best Cocktail 2026"             # mixed case: 121 mm (caps would be 148 mm)
NAME_REF = "Alexandra Bellow"           # a long 16-character reference name (sets the plate width)
NAME_MAX, LINE_MAX = 16, 18              # longest text personalization allows (the cost is billed on these)
NAME_CAP, LINE_CAP = 10.5, 9.5           # house rule 14: every engraved line >= 9.5 mm caps; the name leads
LINE_GAP = 6.0                           # name baseline to line-2 cap top (clears the name's descenders)
SIDE_MIN = 6.0
FONT = "fraunces_medium"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
TRACK = 0.0
PRICE = 178                              # cocktail_coupe_trophy_cost.py: lowest whole $ with >= 52 % at batch 10

# BRAND GUARDRAIL: spirits / liqueur / competition brands and business words. ANY hit -> NEEDS_REVIEW (never REJECT).
BRAND_PATTERNS = [r"\bBACARDI", r"\bSMIRNOFF", r"\bABSOLUT\b", r"\bGREY GOOSE", r"\bJACK DANIEL", r"\bJAMESON",
                  r"\bJOHNNIE WALKER", r"\bHENNESSY", r"\bPATR[OÓ]N\b", r"\bCUERVO", r"\bDON JULIO", r"\bTANQUERAY",
                  r"\bBOMBAY\b", r"\bHENDRICK", r"\bBEEFEATER", r"\bCAMPARI", r"\bAPEROL", r"\bMARTINI\s*(&|AND)\s*ROSSI",
                  r"\bCOINTREAU", r"\bGRAND MARNIER", r"\bBULLEIT", r"\bMAKER'?S MARK", r"\bWOODFORD", r"\bJIM BEAM",
                  r"\bCAPTAIN MORGAN", r"\bMALIBU\b", r"\bKAHL[UÚ]A", r"\bBAILEYS", r"\bTITO'?S\b", r"\bKETEL ONE",
                  r"\bBELVEDERE", r"\bC[IÎ]ROC\b", r"\bMO[EË]T\b", r"\bVEUVE", r"\bDOM P[EÉ]RIGNON", r"\bANGOSTURA",
                  r"\bLUXARDO", r"\bST[\.\- ]*GERMAIN", r"\bFIREBALL", r"\bCROWN ROYAL", r"\bGLENFIDDICH", r"\bMACALLAN",
                  r"\bDIAGEO", r"\bPERNOD", r"\bRICARD\b", r"\bJ[AÄ]GERMEISTER", r"\bDISARONNO", r"\bCHAMBORD",
                  r"\bHAVANA CLUB", r"\bMOUNT GAY", r"\bAPPLETON", r"\bSAILOR JERRY", r"\bSOUTHERN COMFORT",
                  r"\bBUFFALO TRACE", r"\bWILD TURKEY", r"\bFOUR ROSES", r"\bJ[OÓ]SE CUERVO", r"\bWORLD CLASS\b",
                  r"\bLEGACY\b", r"\bTM\b", r"\bREG\b", "\u2122", "\u00ae", "\u00a9"]
BUSINESS_PATTERNS = [r"\bBAR\b", r"\bLOUNGE\b", r"\bTAVERN\b", r"\bPUB\b", r"\bSALOON\b", r"\bCLUB\b", r"\bHOTEL\b",
                     r"\bDISTILL", r"\bBREW", r"\bWINERY\b", r"\bSPIRITS\b", r"\bCO\b", r"\bCO\.", r"\bCOMPANY\b",
                     r"\bLLC\b", r"\bINC\b", r"\bLTD\b", r"&", r"\bKITCHEN\b", r"\bRESTAURANT\b", r"\bGRILL\b"]
GENERIC_LINE = re.compile(r"^\s*(BEST\s+(COCKTAIL|SIGNATURE COCKTAIL|IN SHOW|NEW COCKTAIL|CLASSIC|PRESENTATION)|"
                          r"(COCKTAIL|MIXOLOGY|BARTENDER|SPEED ROUND|PEOPLE'?S CHOICE)\s+(CHAMPION|WINNER)|"
                          r"(1ST|2ND|3RD|FIRST|SECOND|THIRD)\s+PLACE|CHAMPION|WINNER|GRAND PRIZE)"
                          r"\s*[\u00b7\-\u2013\u2014,:|/.]?\s*((19|20)\d\d)?\s*$")


def deny_hit(text, field=None):
    """The reason a customer string must be reviewed, or None. Never a rejection: a hit means NEEDS_REVIEW."""
    raw = (text or "").strip()
    if not raw:
        return None
    up = raw.upper()
    for p in BRAND_PATTERNS:
        if re.search(p, up):
            return "spirits / competition brand or mark " + p.replace("\\b", "")
    if field == "line":
        return None if GENERIC_LINE.match(up) else "non-standard second line (check for a brand, bar or competition name)"
    for p in BUSINESS_PATTERNS:
        if re.search(p, up):
            return "bar / business word " + p.replace("\\b", "") + " (check it is not a brand or mark)"
    return None


# ------------------------------------------------------------------ helpers
def smooth(g, r=0.8):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def opening(g, r=1.0):
    """Round every convex corner by r (an opening): no tip or feature under 2r survives in the finished outline."""
    return g.buffer(-r, quad_segs=16).buffer(r, quad_segs=16)


def rrect(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r).buffer(r, quad_segs=16)


def C(x, y, r, res=96):
    return Point(x, y).buffer(r, res)


def min_web(shape, w=2.0):
    """Advisory kit gate (the sliver audit is the gate of record). Returns (narrowest web mm, closing openings, necks).
    web = the smallest distance between any two boundary rings; openings = holes that close when dilated by w/2;
    necks = pieces that split when eroded by w/2."""
    from shapely.geometry import LinearRing
    webs = [99.0]
    for q in G.polys(shape):
        rings = [LinearRing(q.exterior.coords)] + [LinearRing(i.coords) for i in q.interiors]
        for i in range(len(rings)):
            for j in range(i + 1, len(rings)):
                webs.append(rings[i].distance(rings[j]))
    e = shape.buffer(-w / 2 + 0.01, quad_segs=8)
    necks = len(G.polys(e)) - len(G.polys(shape))
    holes = sum(len(q.interiors) for q in G.polys(shape))
    d = shape.buffer(w / 2 - 0.01, quad_segs=8)
    slots = holes - sum(len(q.interiors) for q in G.polys(d))
    return round(min(webs), 2), slots, necks


def flat(z):
    return Pose((0.0, 0.0, z))


def vplane(x, y, yaw, t):
    """Upright part in the vertical plane through (x, y) whose local x runs along (cos yaw, sin yaw), local y = world z;
    its thickness t is centred on that plane (it extrudes along n = (sin yaw, -cos yaw))."""
    a = math.radians(yaw)
    nx, ny = math.sin(a), -math.cos(a)
    return Pose((x - nx * t / 2, y - ny * t / 2, 0.0), (90.0, 0.0, yaw))


def ktext(s, cap, y):
    """One centred line of FONT text; the word space after a period is tightened to 45 %."""
    sc = cap / G._cap_height(FONT)
    _, sp = G._glyph_geom(FONT, " ")
    words, pieces, pen = s.split(" "), [], 0.0
    for k, w in enumerate(words):
        if k:
            pen += sp * sc * (0.45 if words[k - 1].endswith(".") else 1.0)
        if w:
            pieces.append(G.text(w, FONT, cap, pen, y, "left", TRACK))
            pen += sum(G._glyph_geom(FONT, ch)[1] for ch in w) * sc + TRACK * len(w)
    return affinity.translate(unary_union(pieces), -pen / 2, 0.0)


def strand(pts, w0, w1, end_r=None):
    """A tapering stroke through pts (x, z), width w0 -> w1, optionally ending in a round droplet of radius end_r."""
    n = len(pts) - 1
    segs = []
    for i in range(n):
        wa = w0 + (w1 - w0) * i / n
        wb = w0 + (w1 - w0) * (i + 1) / n
        segs.append(LineString([pts[i], pts[i + 1]]).buffer((wa + wb) / 4, quad_segs=8))
    g = unary_union(segs)
    if end_r:
        g = g.union(Point(pts[-1]).buffer(end_r, 48))
    return g


def spline(ctrl, n=40):
    """Catmull-Rom through the control points (x, z): a smooth centreline."""
    P = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    out.append(tuple(ctrl[-1]))
    return out


# ------------------------------------------------------------------ layout (z stack, y planes)
Z_PL = 0.0                                 # walnut plinth 0 - 6.4
Z_ST = Z_PL + T[W6]                        # maple step 6.4 - 9.6
Z_CO = Z_ST + T[M3]                        # walnut coaster + nameplate 9.6 - 16.0
Z_FD = Z_CO + T[W6]                        # clear foot disc 16 - 22
Z_FT = Z_FD + T[CL]                        # clear foot dome 22 - 28
Z_SH = Z_FT + T[CL]                        # stem shoulder 28
Z_B, Z_R = 96.0, 138.0                     # bowl bottom, rim
R_RIM = 52.0                               # rim half-width (104 across)
BOWL_P = 1.9                               # bowl curve exponent (round bottom, ~57 deg at the rim)
Z_L = 130.0                                # cocktail surface (8 mm below the rim)
LIQ_IN = 4.0                               # clear glass wall seen around the cocktail (front view)
FRONT_IN = 1.5                             # front glass inset (both glass outlines read)
RIM_ETCH = 3.2                             # frosted sugar-rim band, etched on the front glass's top edge zone
# glass stack, y bands (front = -y)
Y_SPILL = (-10.5, -7.5)
Y_FRONT = (-7.5, -1.5)
Y_LIQ = (-1.5, 1.5)
Y_BACK = (1.5, 7.5)
Y_CROWN = (7.5, 10.5)
YC_BACK = sum(Y_BACK) / 2                  # the stem is on the back glass: the foot is centred under it
FOOT_R, DOME_R, COASTER_R = 36.0, 21.0, 44.0
TAB_HW = 9.0                               # glass tab half-width (through the dome and the foot disc)
# pick across the rim (gold mirror), removable
PICK_X = -14.0                             # where the pick crosses the glass centre plane (y = 0)
PICK_A = 22.0                              # deg: the pick's front end turns toward +x (reads long in the 3/4 view)
PICK_U0 = 34.0                             # pick length coordinate at the crossing
PICK_L = 70.0
PICK_H = 4.5                               # blade height (in its plane)
NOTCH_D = 3.5                              # notch depth in both glass rims (the pick's bottom edge rests here)
CHERRY_R, CHERRY_U = 8.0, PICK_U0 + 18.6
# blood-orange wheel perched on the left rim (slit over both glass layers)
WHEEL_X, WHEEL_PSI = -47.0, -22.0          # centre x on the rim; in-plane horizontal = (sin psi, cos psi)
WHEEL_R, FLESH_R = 25.0, 24.0
WHEEL_SEG = 10
# base
STEP_IN = 5.0
NP_GAP = 6.0                               # coaster to the nameplate
NP_PAD_X, NP_PAD_Y = 7.0, 5.0              # text to the nameplate edges
TEXT_TO_FOOT = 15.0                        # rule 30


def bowl_outer():
    """The coupe bowl outline (x, z): flat rim on top, a round-bottomed saucer curve below."""
    N = 90
    pts = [(-R_RIM, Z_R), (R_RIM, Z_R)]
    for k in range(N + 1):
        x = R_RIM - 2 * R_RIM * k / N
        pts.append((x, Z_B + (Z_R - Z_B) * (abs(x) / R_RIM) ** BOWL_P))
    return Polygon(pts).buffer(0)


def bowl_x(z):
    """Half-width of the outer bowl at height z."""
    return R_RIM * ((z - Z_B) / (Z_R - Z_B)) ** (1.0 / BOWL_P)


STEM = [(Z_SH, 12.0), (Z_SH + 3, 8.5), (Z_SH + 9, 6.2), (Z_SH + 16, 5.5), (79.0, 5.5), (84.0, 8.8), (89.0, 5.5),
        (93.0, 6.0), (Z_B + 4, 10.0)]


def stem_shape():
    zs = [z for z, _ in STEM]
    left = [(-w, z) for z, w in STEM]
    right = [(w, z) for z, w in reversed(STEM)]
    g = Polygon(left + right).buffer(0)
    return smooth(g, 1.2) if g.is_valid else g


def pick_frame():
    f = (math.sin(math.radians(PICK_A)), -math.cos(math.radians(PICK_A)))   # toward the pick's front (tip) end
    o = (PICK_X - f[0] * PICK_U0, 0.0 - f[1] * PICK_U0)                    # plan point of u = 0 (back end)
    return o, f


def pick_notch(y0, y1):
    """x-interval where the pick (3.0 mm + 0.3 clearance, centred on its plane) crosses the y band [y0, y1]."""
    o, f = pick_frame()
    n = (-f[1], f[0])
    hw = (T[GM] + 0.3) / 2
    band = Polygon([(o[0] + n[0] * s + f[0] * u, o[1] + n[1] * s + f[1] * u)
                    for s, u in ((-hw, -50), (hw, -50), (hw, 200), (-hw, 200))])
    x0, _, x1, _ = band.intersection(box(-300, y0, 300, y1)).bounds
    return x0, x1


def glass_shapes():
    bowl = bowl_outer()
    body = smooth(unary_union([bowl, stem_shape()]).buffer(3.0, quad_segs=12).buffer(-3.0, quad_segs=12), 0.5)
    body = body.intersection(box(-200, Z_SH, 200, Z_R))
    tab = box(-TAB_HW, Z_FD, TAB_HW, Z_SH + 0.5)
    back = unary_union([body, tab])
    front = affinity.translate(bowl.buffer(-FRONT_IN, quad_segs=12), 0.0, FRONT_IN).intersection(bowl)
    zn = Z_R - NOTCH_D
    nb = box(*[pick_notch(*Y_BACK)[0], zn, pick_notch(*Y_BACK)[1], Z_R + 5])
    nf = box(*[pick_notch(*Y_FRONT)[0], zn, pick_notch(*Y_FRONT)[1], Z_R + 5])
    back = opening(back.difference(nb), 1.0)
    front = opening(front.difference(nf), 1.0)
    return bowl, back, front, (nb, nf)


# ------------------------------------------------------------------ the cocktail (ruby)
SURF_L, SURF_R = (-48.0, 121.0), (40.0, 129.5)      # the cocktail's surface, sloshing up the right wall (about 5 deg)
SPRAY = [(44.5, 141.0, 1.4), (55.0, 149.0, 1.3), (37.5, 135.5, 1.2)]
SPRAY_B = [(24.0, 151.0, 1.3)]


def finger(ctrl, w0, w1, drop=None):
    """A tapering finger of liquid breaking off a crest; drop = radius of the teardrop pinching off its tip."""
    path = spline(ctrl, 16)
    return strand(path, w0, w1, end_r=drop)


def cocktail_shapes(bowl):
    (xl, zl), (xr, zr) = SURF_L, SURF_R
    k = (zr - zl) / (xr - xl)
    surf = Polygon([(-200, 0), (200, 0), (200, zl + k * (200 - xl)), (-200, zl + k * (-200 - xl))])
    fill = bowl.buffer(-LIQ_IN, quad_segs=12).intersection(surf)
    # the wave: lifts off the surface, climbs the right wall, curls OVER the rim and outward; its crest breaks into
    # three tapering fingers (two pinching off droplets) and the curl's tip ends in a hanging drop
    tongue = strand(spline([(14.0, 124.0), (32.0, 131.0), (45.0, 141.0), (55.0, 151.0), (65.0, 154.5),
                            (73.0, 150.5), (77.0, 143.5), (76.0, 138.0)], 24), 25.0, 6.5, end_r=3.5)
    fingers = [finger([(49.0, 150.0), (48.5, 158.0), (45.5, 164.5)], 6.0, 2.8, 2.7),
               finger([(60.0, 154.5), (63.0, 162.0), (67.5, 167.5)], 6.0, 2.8, 3.0),
               finger([(70.0, 153.0), (76.5, 157.5), (82.0, 158.0)], 5.0, 2.8, None)]
    surge = unary_union([tongue] + fingers)
    # over the rim: a drip hugging the outside of the right wall, down to a hanging drop
    zz = [Z_R + 1.0, 132.0, 126.0, 120.0, 115.0]
    drip = [(bowl_x(z) + 4.2, z) for z in zz]            # inner edge outside the wall: no air pocket < 2 mm
    surge = surge.union(strand(drip, 7.5, 4.4, end_r=3.8))
    g = unary_union([fill, surge])
    g = smooth(g, 0.9)
    holes = unary_union([C(x, z, r, 40) for x, z, r in SPRAY])
    g = opening(g.difference(holes), 1.0)
    return g, fill


def spill_shape(front):
    """Ruby pour on the FRONT face of the front glass: the cocktail comes over the right rim as one tongue and runs
    down the front of the bowl in two drips ending in drops."""
    top = Polygon([(29.0, Z_R + 1.0), (47.5, Z_R + 1.0), (47.0, Z_R - 4.5), (30.0, Z_R - 3.5)])
    d1 = strand(spline([(43.0, Z_R - 3.0), (41.5, 129.0), (38.5, 122.0), (35.5, 116.0)]), 8.0, 4.2, end_r=3.4)
    d2 = strand(spline([(33.0, Z_R - 3.0), (32.0, 130.5), (31.0, 126.0)]), 5.6, 3.8, end_r=2.7)
    g = smooth(unary_union([top, d1, d2]), 1.6)
    keep = front.buffer(-0.8).union(box(-200, Z_R - 3.0, 200, Z_R + 1.0))
    return opening(g.intersection(keep), 1.0)


def splash_back_shape(back):
    """Ruby back wave on the BACK face of the back glass: a band glued under the rim and a second, smaller wave
    rising behind the glass and leaning the other way (left), breaking into three fingers; one spray hole. Seen
    above the rim, left of the front wave in the 3/4 view (two depths of splash)."""
    band = box(2.0, Z_R - 9.0, 40.0, Z_R + 2.0)
    body = strand(spline([(36.0, Z_R + 0.0), (31.0, Z_R + 8.0), (24.0, Z_R + 14.5), (15.0, Z_R + 17.0),
                          (8.0, Z_R + 14.0)], 16), 17.0, 7.0, end_r=3.4)
    fingers = [finger([(27.0, Z_R + 15.0), (26.0, Z_R + 21.0), (23.0, Z_R + 25.5)], 5.0, 2.8, 2.6),
               finger([(17.5, Z_R + 18.5), (14.5, Z_R + 24.0), (10.0, Z_R + 27.0)], 5.2, 2.8, 2.8),
               finger([(9.0, Z_R + 16.0), (4.0, Z_R + 19.5), (-1.0, Z_R + 20.0)], 4.6, 2.8, None)]
    g = unary_union([band.intersection(back.buffer(-0.8).union(box(-200, Z_R, 200, 400))), body] + fingers)
    g = smooth(g, 1.0).difference(unary_union([C(x, z, r, 40) for x, z, r in SPRAY_B]))
    return opening(g, 1.0)


def etch_front(front):
    """Costed laser ETCHING (frosted) on the clear front glass: a frosted band along the top of the rim (a sugar rim,
    it also draws the rim line) and the vintage cut-crystal cue,
    and a 7-ray starburst at the bottom of the bowl. Etched clear acrylic is a frosted mark (a process, not a print);
    it is never text and never on coloured acrylic."""
    inner = front.buffer(-3.0)
    rim = box(-100, Z_R - RIM_ETCH, 100, Z_R + 1.0).intersection(front.buffer(-0.6))   # the frosted "sugar rim"
    hub = (0.0, Z_B + 4.6)
    rays = []
    for k, (ang, ln) in enumerate([(-62, 9.0), (-42, 12.0), (-21, 14.5), (0, 16.0), (21, 14.5), (42, 12.0),
                                   (62, 9.0)]):
        a = math.radians(ang)
        p0 = (hub[0] + 3.2 * math.sin(a), hub[1] + 3.2 * math.cos(a))
        p1 = (hub[0] + (3.2 + ln) * math.sin(a), hub[1] + (3.2 + ln) * math.cos(a))
        rays.append(LineString([p0, p1]).buffer(1.0, quad_segs=8))
    g = unary_union([rim] + rays).intersection(front.buffer(-1.5))
    return g


# ------------------------------------------------------------------ garnish
def pick_local():
    """Gold-mirror sword pick, local (u from the pommel end, v = z). Its blade's bottom edge is straight at the notch
    depth (it rests in both notches); pommel ring + cross-guard behind the glass, the blade's tip in front."""
    zn = Z_R - NOTCH_D
    vc = zn + PICK_H / 2
    pommel = C(6.5, vc, 6.5, 64).difference(C(6.5, vc, 2.6, 48))
    grip = box(12.0, vc - 2.0, 16.0, vc + 2.0)
    guard = rrect(16.0, vc - 7.5, 19.0, vc + 7.5, 1.2)
    blade = Polygon([(18.5, zn), (PICK_L - 4.0, zn), (PICK_L - 0.5, vc), (PICK_L - 4.0, zn + PICK_H - 1.0),
                     (18.5, zn + PICK_H)])
    g = unary_union([pommel, grip, guard, blade])
    return opening(g, 1.0)


def cherry_local():
    """Ruby cherry half (one each side of the blade): a circle with a small dimple at the stem."""
    zn = Z_R - NOTCH_D
    vc = zn + PICK_H / 2
    g = C(CHERRY_U, vc, CHERRY_R, 72).difference(C(CHERRY_U, vc + CHERRY_R + 1.2, 2.6, 32))
    return opening(g, 1.0)


def wheel_shapes():
    """Blood-orange wheel (local: s along the wheel's in-plane horizontal, v = z): maple peel with segment windows
    over a ruby flesh disc; both slit from the bottom to the centre so the wheel straddles both glass layers and rests
    on the rim. The slit clears the slab including the wheel's own thickness at its angle (+0.3 mm each side)."""
    a = math.radians(WHEEL_PSI)
    hy = math.cos(a)                                     # the wheel's horizontal has y-component cos(psi)
    ny = abs(math.sin(a))                                # its normal's y-component
    s_half = (Y_BACK[1] + ny * (T[M3] + T[RB]) / 2) / hy + 0.3
    slit = box(-s_half, Z_R - 40.0, s_half, Z_R)
    cx, cz = 0.0, Z_R
    peel = C(cx, cz, WHEEL_R, 120)
    wins = []
    for k in range(WHEEL_SEG):
        th = 2 * math.pi * (k + 0.5) / WHEEL_SEG
        half = math.pi / WHEEL_SEG
        pts = []
        r_out = WHEEL_R - 4.0                                       # 4 mm rind band
        for r in [5.5 + i * (r_out - 5.5) / 30 for i in range(31)]:
            d = math.asin(min(0.99, 1.25 / r))                       # 2.5 mm spokes
            pts.append((r, th - half + d))
        pts += [(r, th + half - math.asin(min(0.99, 1.25 / r))) for r in [r_out - i * (r_out - 5.5) / 30
                                                                          for i in range(31)]]
        poly = Polygon([(cx + r * math.cos(t), cz + r * math.sin(t)) for r, t in pts]).buffer(0)
        wins.append(poly)
    wins = unary_union(wins).difference(slit.buffer(2.6, join_style=2))
    wins = opening(wins, 1.2)
    wins = unary_union([w for w in G.polys(wins) if w.area > 8.0])
    peel = opening(peel.difference(slit).difference(wins), 1.0)
    flesh = opening(C(cx, cz, FLESH_R, 120).difference(slit), 1.0)
    return peel, flesh, slit, s_half


# ------------------------------------------------------------------ base layout
def base_layout():
    l2_base = -(LINE_GAP + LINE_CAP)
    rb = unary_union([ktext("Hdg", NAME_CAP, 0.0), ktext("H", LINE_CAP, l2_base)]).bounds
    hb = rb[3] - rb[1]
    wd = lambda s, c: (lambda b: b[2] - b[0])(ktext(s, c, 0.0).bounds)  # noqa: E731
    ref_w = max(wd("Best Cocktail 2026", LINE_CAP), wd(NAME_REF, NAME_CAP))   # fixed: a name never moves the base
    np_w = math.ceil(ref_w + 2 * NP_PAD_X)
    np_h = math.ceil(hb + 2 * NP_PAD_Y)
    co_front = YC_BACK - COASTER_R
    np_y1 = co_front - NP_GAP
    np_y0 = np_y1 - np_h
    step_x = max(np_w / 2 + 6.0, 78.0)
    step = (-step_x, np_y0 - 6.0, step_x, YC_BACK + COASTER_R + 7.0)
    plinth = (step[0] - STEP_IN, step[1] - STEP_IN, step[2] + STEP_IN, step[3] + STEP_IN)
    n = ktext(NAME, NAME_CAP, 0.0)
    l2 = ktext(LINE2, LINE_CAP, l2_base)
    ty0 = np_y0 + NP_PAD_Y
    txt = affinity.translate(unary_union([n, l2]), 0.0, ty0 - rb[1])
    desc_clear = round(n.bounds[1] - l2.bounds[3], 1) if not n.is_empty and not l2.is_empty else 99.0
    return dict(np=(-np_w / 2, np_y0, np_w / 2, np_y1), step=step, plinth=plinth, txt=txt, hb=hb,
                desc_clear=desc_clear)


# ------------------------------------------------------------------ build
def build():
    parts, info = [], {}
    bowl, back, front, notches = glass_shapes()
    cocktail, fill = cocktail_shapes(bowl)
    spill = spill_shape(front)
    crown = splash_back_shape(back)
    etch = etch_front(front)
    yc = lambda b: (b[0] + b[1]) / 2  # noqa: E731
    parts += [
        Part("glass_back", CL, back, poses=[vplane(0.0, yc(Y_BACK), 0.0, T[CL])],
             note="Clear cast acrylic 6 mm, back glass: the coupe bowl, the knopped stem and the foot tab (through the "
                  "dome and the foot disc). A 3.5 mm notch in the rim takes the pick."),
        Part("cocktail", RB, cocktail, poses=[vplane(0.0, yc(Y_LIQ), 0.0, T[RB])],
             note="Ruby transparent cast acrylic 3 mm: the cocktail in the bowl (sandwiched between the two glasses, "
                  f"surface {Z_R - Z_L:.0f} mm below the rim) and the frozen splash that leaps over the right rim, "
                  "with crest droplets, spray holes and a drip down the outside of the glass."),
        Part("glass_front", CL, front, engrave=etch, poses=[vplane(0.0, yc(Y_FRONT), 0.0, T[CL])],
             note=f"Clear cast acrylic 6 mm, front glass: the bowl, inset {FRONT_IN} mm (both glass outlines read); "
                  "rim notch for the pick; laser-ETCHED (frosted) rim line and cut-crystal starburst on its front face."),
        Part("spill_front", RB, spill, poses=[vplane(0.0, yc(Y_SPILL), 0.0, T[RB])],
             note="Ruby spill glued on the front face of the front glass: a lip pouring over the right rim and two "
                  "rivulets ending in drops."),
        Part("splash_back", RB, crown, poses=[vplane(0.0, yc(Y_CROWN), 0.0, T[RB])],
             note="Ruby back wave glued on the back face of the back glass: it rises behind the glass and curls the "
                  "other way, its crest scalloped, two spray holes."),
    ]
    info["bowl"] = dict(rim_w=2 * R_RIM, depth=Z_R - Z_B, rim_z=Z_R, surface_z=(SURF_L, SURF_R),
                        etch_sqin=round(etch.area / 645.16, 2), splash_top=round(cocktail.bounds[3], 1),
                        back_top=round(crown.bounds[3], 1))
    # ---------------- foot
    slot = box(-TAB_HW - SC / 2, YC_BACK - (T[CL] + SC) / 2, TAB_HW + SC / 2, YC_BACK + (T[CL] + SC) / 2)
    foot = C(0.0, YC_BACK, FOOT_R).difference(slot)
    dome = C(0.0, YC_BACK, DOME_R).difference(slot)
    parts += [Part("foot_disc", CL, foot, poses=[flat(Z_FD)],
                   note=f"Clear cast acrylic 6 mm, the glass foot ({2 * FOOT_R:.0f} mm); slot for the glass tab."),
              Part("foot_dome", CL, dome, poses=[flat(Z_FT)],
                   note=f"Clear cast acrylic 6 mm, the raised centre of the foot ({2 * DOME_R:.0f} mm); slot for the "
                        f"glass tab; the stem's shoulder sits on it.")]
    # ---------------- garnish pick + cherry (removable)
    o, f = pick_frame()
    yaw_p = math.degrees(math.atan2(f[1], f[0]))
    pk = pick_local()
    ch = cherry_local()
    nrm = (math.sin(math.radians(yaw_p)), -math.cos(math.radians(yaw_p)))
    parts.append(Part("garnish_pick", GM, pk, poses=[vplane(o[0], o[1], yaw_p, T[GM])],
                      note=f"Gold mirror acrylic 3 mm sword pick ({PICK_L:.0f} mm), laid across the rim in the two "
                           f"glass notches; lifts off (the removable garnish). Pommel and guard behind the glass."))
    off = (T[GM] + T[RB]) / 2
    parts.append(Part("cherry", RB, ch, poses=[vplane(o[0] + nrm[0] * s * off, o[1] + nrm[1] * s * off, yaw_p, T[RB])
                                               for s in (-1, 1)],
                      note="Ruby cherry, two halves glued one on each face of the pick's blade (9 mm thick)."))
    info["pick"] = dict(yaw=round(yaw_p, 1), notch_back=[round(v, 2) for v in pick_notch(*Y_BACK)],
                        notch_front=[round(v, 2) for v in pick_notch(*Y_FRONT)], origin=[round(v, 1) for v in o])
    # ---------------- blood-orange wheel on the left rim
    peel, flesh, slit, s_half = wheel_shapes()
    a = math.radians(WHEEL_PSI)
    h = (math.sin(a), math.cos(a))
    yaw_w = math.degrees(math.atan2(h[1], h[0]))
    wn = (math.sin(math.radians(yaw_w)), -math.cos(math.radians(yaw_w)))
    # the peel faces the camera (front-left): put it on the side of the wheel's normal that points to -x / -y
    sgn = -1.0 if (wn[0] * -0.5 + wn[1] * -0.87) < 0 else 1.0
    cpeel = (WHEEL_X + wn[0] * sgn * T[M3] / 2, 0.0 + wn[1] * sgn * T[M3] / 2)
    cflesh = (WHEEL_X - wn[0] * sgn * T[RB] / 2, 0.0 - wn[1] * sgn * T[RB] / 2)
    # wheel local x = s (centred on the wheel), so the pose origin is the wheel centre's plan point
    parts += [Part("wheel_peel", M3, peel, poses=[vplane(cpeel[0], cpeel[1], yaw_w, T[M3])],
                   note=f"Solid maple blood-orange wheel peel ({2 * WHEEL_R:.0f} mm, {WHEEL_SEG} segment windows), "
                        f"slit {2 * s_half:.1f} mm to the centre; perched on the left rim."),
              Part("wheel_flesh", RB, flesh, poses=[vplane(cflesh[0], cflesh[1], yaw_w, T[RB])],
                   note="Ruby flesh disc behind the peel (seen through the windows), slit the same; glued to the peel.")]
    info["wheel"] = dict(slit_w=round(2 * s_half, 2), yaw=round(yaw_w, 1), facing=round(abs(wn[0] * -0.5 + wn[1] * -0.866), 2))
    # ---------------- base
    L = base_layout()
    cx = lambda r: rrect(*r, 12.0)  # noqa: E731
    plinth = rrect(*L["plinth"], 12.0)
    step = rrect(*L["step"], 8.0)
    coaster = C(0.0, YC_BACK, COASTER_R, 128)
    nplate = rrect(*L["np"], 4.0)
    parts += [Part("base_plinth", W6, plinth, poses=[flat(Z_PL)],
                   note=f"Solid walnut plinth {L['plinth'][2] - L['plinth'][0]:.0f} x "
                        f"{L['plinth'][3] - L['plinth'][1]:.0f}."),
              Part("base_step", M3, step, poses=[flat(Z_ST)], note=f"Solid maple step, inset {STEP_IN:.0f} mm."),
              Part("coaster", W6, coaster, poses=[flat(Z_CO)],
                   note=f"Solid walnut coaster ({2 * COASTER_R:.0f} mm) under the clear foot: the bar-top tier."),
              Part("nameplate", W6, nplate, engrave=L["txt"], poses=[flat(Z_CO)],
                   note=f"Solid walnut nameplate on the maple step: '{NAME}' ({NAME_CAP} mm caps) / '{LINE2}' "
                        f"({LINE_CAP} mm caps), Fraunces Medium, engraved dark.")]
    del cx
    info["text"] = {"nameplate": L["txt"]}
    tb = L["txt"].bounds
    npb = L["np"]
    info["text_margins"] = dict(left=round(tb[0] - npb[0], 1), right=round(npb[2] - tb[2], 1),
                                front=round(tb[1] - npb[1], 1), back=round(npb[3] - tb[3], 1),
                                to_foot=round(C(0.0, YC_BACK, FOOT_R).distance(L["txt"]), 1),
                                name_desc_to_line2=L["desc_clear"])
    info["layout"] = dict(plinth=[round(v, 1) for v in L["plinth"]], step=[round(v, 1) for v in L["step"]],
                          nameplate=[round(v, 1) for v in npb])
    return parts, [], info


# ------------------------------------------------------------------ collision check (3-D, sampled)
def _local_to_world(pose):
    import numpy as np
    rx, ry, rz = [math.radians(v) for v in pose.rot]
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    return Rz @ Ry @ Rx, np.array(pose.loc, dtype=float)


def clash_report(parts, step=0.8, tol=0.25):
    """Sample each piece's interior (inset by tol) on a grid, map to every other piece's local frame, and count
    points inside it (inset by tol). Returns [(a, b, n_points)] for pairs with any overlap."""
    import numpy as np
    import shapely
    pieces = []
    for p in parts:
        for k, ps in enumerate(p.poses):
            R, t = _local_to_world(ps)
            pieces.append((f"{p.name}#{k}", p.shape, p.t, R, t))
    out = []
    for i, (na, sa, ta, Ra, tA) in enumerate(pieces):
        inner = sa.buffer(-tol)
        if inner.is_empty:
            continue
        b = inner.bounds
        xs, ys = np.meshgrid(np.arange(b[0], b[2], step), np.arange(b[1], b[3], step))
        xs, ys = xs.ravel(), ys.ravel()
        m = shapely.contains_xy(inner, xs, ys)
        xs, ys = xs[m], ys[m]
        if not len(xs):
            continue
        for zz in (tol, ta / 2, ta - tol):
            P = np.c_[xs, ys, np.full(len(xs), zz)]
            W = P @ Ra.T + tA
            for j, (nb, sb, tb, Rb, tB) in enumerate(pieces):
                if j <= i:
                    continue
                Lb = (W - tB) @ Rb                       # inverse rotation
                sel = (Lb[:, 2] > tol) & (Lb[:, 2] < tb - tol)
                if not sel.any():
                    continue
                innerb = sb.buffer(-tol)
                hit = shapely.contains_xy(innerb, Lb[sel, 0], Lb[sel, 1]).sum()
                if hit:
                    out.append((na, nb, int(hit)))
    agg = {}
    for a, b, n in out:
        agg[(a, b)] = agg.get((a, b), 0) + n
    return sorted(((a, b, n) for (a, b), n in agg.items()), key=lambda r: -r[2])


# ------------------------------------------------------------------ costing extras (runtime only)
EXTRAS_COST = 7.70
EXTRAS = (EXTRAS_COST, "acrylic cement (Weld-On type) + wood glue + acrylic-safe CA sachets (~$1.60), 4 felt pads "
                       "(~$0.40), 220 x 200 x 240 box + foam insert (~$5.10), card (~$0.30), misc (~$0.30) (ESTIMATE)")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

ASSEMBLY = [
    "Peel the masking (acrylic: both faces). Sort: base (4), foot (2), glass (back, cocktail, front), splash (spill, "
    "back wave), garnish (pick, 2 cherry halves, wheel peel + flesh).",
    "Base: glue the maple step centred on the walnut plinth (5 mm reveal); glue the walnut coaster and the engraved "
    "walnut nameplate on the step where the 1:1 placement card shows them; clamp 20 min.",
    "Glass: lay the back glass flat; cement the ruby cocktail on it, its bowl edge 4 mm inside the glass edge (the "
    "placement card); cement the front glass on top, rims flush and the rim notches lined up; cement the ruby back wave on "
    "the back face (band under the rim) and the ruby spill on the front face (lip at the right rim). Let it set 30 min.",
    "Foot: slide the dome and then the foot disc onto the glass tab (dome on top); cement; stand the glass on the "
    "coaster (tab bottom on the coaster) and glue the foot disc to the coaster, the stem upright and the glass square "
    "to the nameplate.",
    "Garnish: cement the two cherry halves on the pick's blade, one each side, flush; lay the pick across the rim in "
    "the two notches (pommel at the back, cherry in front). It lifts off.",
    "Wheel: glue the maple peel on the ruby flesh, slits lined up; slide the wheel over the left rim (the peel facing "
    "front-left); a drop of CA if it should stay.",
    "Felt pads under the plinth.",
]
WORKSHOP_MIN = 6       # pick, check, pack (ASSUMPTION)
CUSTOMER_MIN = 35      # customer assembly (ASSUMPTION; base clamp runs in parallel with the glass)
ASSEMBLY_MIN = WORKSHOP_MIN + CUSTOMER_MIN


@product
def cocktail_coupe_trophy():
    parts, comps, info = build()
    n_pieces = sum(len(G.polys(p.shape)) * p.qty for p in parts)
    pl = info["layout"]["plinth"]
    summary = (f"Cocktail competition trophy: a vintage coupe glass in clear cast acrylic with a ruby cocktail "
               f"leaping over its rim, frozen mid-splash (a crown behind the glass, a spill down its front). A gold "
               f"mirror pick with a ruby cherry lies across the rim (it lifts off) and a maple-and-ruby blood-orange "
               f"wheel sits on the rim. Clear foot on a walnut coaster, maple step and walnut plinth, with a walnut "
               f"nameplate engraved with the bartender's name and title. About {pl[2] - pl[0]:.0f} x "
               f"{pl[3] - pl[1]:.0f} mm base.")
    return Product(
        SLUG, "Cocktail Competition Trophy", PRICE, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["Acrylic cement (Weld-On type) 10 ml + wood glue 10 ml + acrylic-safe CA 3 g; 4 felt pads"],
        assembly=ASSEMBLY,
        sample_text=f"{NAME} / {LINE2} (walnut nameplate)",
        personalization=(f"Name: {NAME_CAP} mm caps, up to {NAME_MAX} characters, Fraunces Medium, never shrunk. "
                         f"Title line: {LINE_CAP} mm caps, up to {LINE_MAX} characters, default '{LINE2}'. Any "
                         f"spirits / competition brand, bar or business word, or TM/(R)/(C) goes to NEEDS_REVIEW "
                         f"(never rejected). No logos ever."),
        process_notes=(f"{len(parts)} distinct parts, {n_pieces} pieces. Price is a costed estimate (ESTIMATE rates, "
                       f"QUOTE PENDING, rule 42); customer text is costed at the longest allowed."))


def personalize(fields, outdir=None):
    """personalize.py hook: rebuilds the engraved walnut nameplate for one order. Checks: layout (fixed caps, never
    shrunk: both lines inside the plate with >= 6 mm side margins, lengths within the maxima) and no_marks (deny_hit).
    Any failure is NEEDS_REVIEW, never REJECT. Writes no files."""
    global NAME, LINE2
    keep = (NAME, LINE2)
    name = (fields.get("name") or "").strip() or keep[0]
    line = (fields.get("line") or "").strip() or keep[1]
    hits = {}
    for k, v in (("name", name), ("line", line)):
        h = deny_hit(v, k)
        if h:
            hits[k] = h
    NAME, LINE2 = name, line
    try:
        parts, _, info = build()
        mg = info["text_margins"]
        layout = (len(name) <= NAME_MAX and len(line) <= LINE_MAX and min(mg["left"], mg["right"]) >= SIDE_MIN - 0.01
                  and mg["front"] >= 3.0 and mg["back"] >= 3.0 and mg["name_desc_to_line2"] >= 1.0)
        out = [p for p in parts if p.name == "nameplate"]
    finally:
        NAME, LINE2 = keep
    status = "OK" if (layout and not hits) else "NEEDS_REVIEW"
    return dict(parts=out, status=status, caps={"name": NAME_CAP, "line": LINE_CAP},
                checks={"layout": bool(layout), "no_marks": not hits}, info=dict(deny_hits=hits, margins=mg))


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(p.qty for p in parts), "pieces")
    fails = []
    for p in parts:
        b = p.shape.bounds
        w, op, nk = min_web(p.shape)
        print(f"  {p.name:14} {p.material:20} x{p.qty} {b[2] - b[0]:6.1f} x {b[3] - b[1]:6.1f}  "
              f"rings {sum(1 + len(q.interiors) for q in G.polys(p.shape))}  pieces {len(G.polys(p.shape))}  "
              f"web/openings/necks {(w, op, nk)}")
        if w < 2.0 or op or nk or len(G.polys(p.shape)) != 1:
            fails.append((p.name, w, op, nk, len(G.polys(p.shape))))
    print("ADVISORY GATE 2 mm (kit's own; sliver_audit.py is the gate of record):", "PASS" if not fails else f"FAIL {fails}")
    print("CLASH", clash_report(parts))
    for k in ("bowl", "pick", "wheel", "text_margins", "layout"):
        print(k, info[k])
