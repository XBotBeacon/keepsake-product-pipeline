"""key-to-city-sculpture (anchor-class rebuild, family 11 "Workplace and civic", REBUILD_PLAN section 11). Round 2.

A NEW kit. The old flat key-to-city-display-plaque is not read or touched.

"An oversized multi-layer key in a cradle before a city skyline."
  * HERO: a 208 mm ceremonial key built in layers, presented on two saddles, tilted up 20 deg (bit high):
      - bow: a generic ornamental trefoil (round body, three lobes, two cusps, a ring knob) with key tracery cut
        right through: a trefoil opening in each lobe and a centre ring (three arc openings round a hub);
      - three layers: gold-mirror face, walnut core, gold-mirror back (the back is cut MIRRORED: its acrylic side
        faces out); raised gold spine, a raised gold hub boss;
      - two raised gold collars that bracket the saddles: the bit collar is the working stop (the key slides
        downhill until it bears on the right saddle), the bow collar limits it uphill;
      - bit: stepped (the bit profile in all three layers plus a raised inset step); ball tip.
  * STORY PROP: a bought brass split ring through the bow's knob carries an amber cast-acrylic ribbon, cut from the sun's stock (loop, knot layer,
    two swallowtail tails).
  * CRADLE: two straight tapered saddles (maple / walnut, 6.4 mm; 14 mm fork walls; seat floors stepped to the tilt)
    on a shaped walnut sled.
  * ELEMENT: a GENERIC skyline in two planes - near walnut (kept below the key's lower edge; cut-through windows only
    right of the bow) and far smoke-tinted acrylic - and an amber sunburst rising behind. No real landmarks, seals,
    crests or logos.
  * BASE: stepped walnut / maple / walnut. A walnut lectern nameplate (58 deg, on two walnut gusset ribs) carries the name
    (12.5 mm caps, Fraunces SemiBold, mixed case) and "Key to the City · 2026" (9.5 mm caps), engraved dark.

CIVIC GUARDRAIL: no real city seals, coats of arms, flags, municipal logos or crests, ever. Only a bare "Key to the
City" (optionally with a year) is exempt; any place name goes to NEEDS_REVIEW (never rejected, never auto-accepted):
deny_hit() and selftest() below.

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
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "key-to-city-sculpture"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
_KROOT = os.path.normcase(os.path.abspath(ROOT))
for _d in (os.path.join(ROOT, "05_3D_Models", SLUG), os.path.join(ROOT, "06_Production_Files", SLUG)):
    assert os.path.normcase(os.path.abspath(_d)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
# own keys, so another kit's render colour cannot leak in; rates set in this process only, never in costing.py
_COL = "ESTIMATE (COSTING.md coloured cast acrylic 3 mm, as the truck anchor; set at runtime)"
for key, label, render in [
        ("acrylic_smoke_3", "Cast acrylic, grey/smoke tinted transparent 3 mm (Ponoko stock colour)", "acrylic_clear"),
        ("acrylic_amber_3", "Cast acrylic, amber transparent 3 mm (Ponoko stock colour, through-tinted)",
         "acrylic_clear")]:
    MATERIALS.setdefault(key, dict(t=3.0, label=label, render=render, laser=True))
    costing.RATES.setdefault(key, ("Ponoko", 6.0, 0.15, _COL, "ponoko"))
W3, W6, M3, GM = "walnut_3", "walnut_6", "maple_3", "acrylic_gold_3"
SM, AM = "acrylic_smoke_3", "acrylic_amber_3"   # 3 colours max (gold mirror, smoke, amber); ruby would be a 4th
tW3, tW6, tM3, tA = 3.2, 6.4, 3.2, 3.0

# ------------------------------------------------------------------ personalization (defaults = sample order)
NAME = "Elena Ramirez"
LINE2 = "Key to the City \u00b7 2026"
NAME_CAP, LINE_CAP = 12.5, 9.5           # house rule 14: every engraved line >= 9.5 mm caps; the name leads
FONT = "display"                          # Fraunces SemiBold (round 2b: bolder strokes for dark-on-walnut legibility)
assert os.path.isfile(G.FONTS[FONT]), G.FONTS[FONT]
TRACK = 0.0
PRICE = 272                               # key_to_city_sculpture_cost.py: lowest whole $ with >= 52 % at batch 10

# CIVIC GUARDRAIL: a city / municipality / place name (or an official-body phrase) in any customer field FLAGS the order.
CITY_PATTERNS = [r"\bCITY OF\b", r"\bTOWN OF\b", r"\bVILLAGE OF\b", r"\bCOUNTY OF\b", r"\bBOROUGH OF\b",
                 r"\bTOWNSHIP\b", r"\bMUNICIPAL", r"\bCOUNTY\b", r"\bPARISH\b", r"\bCITY COUNCIL\b",
                 r"\bMAYOR OF\b", r"\bSTATE OF\b", r"\bCOMMONWEALTH\b", r"\bSEAL\b", r"\bCREST\b", r"\bCOAT OF ARMS\b",
                 r"\bFLAG\b", r"\bOFFICIAL\b", r"\bCITY HALL\b", r"\bCITY\b", r"\bTOWN\b", r"\bVILLAGE\b"]
US_STATES = ["ALABAMA", "ALASKA", "ARIZONA", "ARKANSAS", "CALIFORNIA", "COLORADO", "CONNECTICUT", "DELAWARE",
             "FLORIDA", "GEORGIA", "HAWAII", "IDAHO", "ILLINOIS", "INDIANA", "IOWA", "KANSAS", "KENTUCKY",
             "LOUISIANA", "MAINE", "MARYLAND", "MASSACHUSETTS", "MICHIGAN", "MINNESOTA", "MISSISSIPPI", "MISSOURI",
             "MONTANA", "NEBRASKA", "NEVADA", "NEW HAMPSHIRE", "NEW JERSEY", "NEW MEXICO", "NEW YORK",
             "NORTH CAROLINA", "NORTH DAKOTA", "OHIO", "OKLAHOMA", "OREGON", "PENNSYLVANIA", "RHODE ISLAND",
             "SOUTH CAROLINA", "SOUTH DAKOTA", "TENNESSEE", "TEXAS", "UTAH", "VERMONT", "VIRGINIA", "WASHINGTON",
             "WEST VIRGINIA", "WISCONSIN", "WYOMING", "DISTRICT OF COLUMBIA", "PUERTO RICO"]
# the ONLY exempt line: a bare "Key to the City", optionally with a year (any separator); anything else after it flags
BARE_LINE = re.compile(r"^\s*KEY TO THE CITY(\s*[\u00b7\-\u2013\u2014,:|/.]?\s*(19|20)\d\d)?\s*$")
YEAR_ONLY = re.compile(r"^\s*(19|20)\d\d\s*$")


def deny_hit(text, field=None):
    """The reason a customer string must be reviewed, or None. Never a rejection: a hit means NEEDS_REVIEW.
    field: 'name' (the recipient), 'line' (the second line), 'city' (any non-empty value is a hit).
    ALWAYS call it with field= : the bare-line exemption ('Key to the City' + optional year) applies only to
    field='line', and a 'city' value is a hit whatever it says - without field= neither rule can be applied."""
    raw = (text or "").strip()
    if not raw:
        return None
    up = raw.upper()
    if field == "city":
        return "city field"
    if field == "line":
        if BARE_LINE.match(up) or YEAR_ONLY.match(up):
            return None
        if "KEY TO THE CITY" in up:
            return "text after 'Key to the City' (a place name?)"
    t = re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ,]+", " ", up)).strip()
    for st in US_STATES:
        if re.search(r"\b" + st + r"\b", t):
            return f"state name {st}"
    if re.search(r",\s*[A-Z]{2}\b", t):
        return "', XX' place / state form"
    for p in CITY_PATTERNS:
        if re.search(p, t):
            return p.replace("\\b", "")
    if field == "line":
        return "non-standard second line (check for a place name)"
    return None


# ------------------------------------------------------------------ helpers
def smooth(g, r=0.8):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def rrect(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r).buffer(r, quad_segs=16)


def C(x, y, r, res=64):
    return Point(x, y).buffer(r, res)


def xz_pose(y0, t):
    """Upright X-Z part occupying y in [y0, y0 + t]; its top (engrave) face toward the viewer (-Y)."""
    return Pose((0.0, y0 + t, 0.0), (90.0, 0.0, 0.0))


YZ_BACK = (90.0, 0.0, 90.0)   # local x -> world y, local y -> z, thickness -> +x


def min_web(shape, w=2.0):
    """Buildability (gate 3). Returns (narrowest web mm, narrowest opening mm, necks).
    web = the smallest distance between any two boundary rings of a piece (hole to outer edge, hole to hole);
    opening = holes that close when dilated by w/2; necks = pieces that split when eroded by w/2 (a bridge or tab
    narrower than w)."""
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


# ------------------------------------------------------------------ base (z) and depth plan (y)
PX, PY = 108.0, 66.0                      # plinth half-sizes (216 x 132)
Z_PL, Z_ST, Z_TOP = 0.0, tW6, tW6 + tM3   # plinth | maple stripe | top step
ZT = Z_TOP + tW3                          # top of the base (12.8)
TAB = tM3 + tW3                           # tab depth: through the top step and the maple stripe, onto the plinth
STRIPE_IN, TOP_IN = 3.0, 7.0
YK = -12.0                                # key centre plane
Y_NEAR, Y_FAR, Y_SUN = 14.0, 28.0, 42.0   # back-plane front faces (about 11 mm shadow gaps); key 21 mm proud
Y_NAME = -55.0                            # nameplate: lower (rear-bottom) edge, 4 mm in from the top step front
PLATE_SLOPE = 58.0                        # deg from horizontal (lectern; round 2b tried 72 deg maple: brighter, not
                                          # darker - the front bounce lights a steep plate more)
PLATE_MAT = "walnut_3"                    # round 2b: walnut, deep dark engraving (rule 15 wood palette; rule 16)
RIB_DEPTH = 26.0                          # gusset rib footprint depth (y) on the base

# ------------------------------------------------------------------ the key (key frame: u along the key, v across)
TILT = 20.0
X0, Z0 = -51.0, 91.0                      # bow centre in the world (x, z); final: +5 mm so the bow clears the plate
BOW_R, LOBE_R, LOBE_AT = 26.0, 12.0, 26.0
LOOP_C, LOOP_R, RING_HOLE = (-42.5, 0.0), 6.8, 3.0
SHANK = (24.0, 160.0, 6.0)                # u0, u1, half-height
TIP = (160.0, 6.5)
BIT = [(128, -5), (128, -30), (135, -30), (135, -23), (141, -23), (141, -30), (148, -30), (148, -19), (155, -19),
       (155, -5)]
SADDLE_U_RIGHT = 92.0                     # right saddle (u); the left one is set by the bow collar (stop, 0.5 mm)
COLLAR_BOW = (24.0, 34.0, 10.0)           # u0, u1, half-height
COLLAR_BIT_W, COLLAR_BIT_H = 6.0, 8.5     # placed 1.0 mm past the right saddle at the tilt (the working stop)
STOP_CLR_BOW, STOP_CLR_BIT = 0.5, 1.0
SPINE_H = 2.6


def kw(g):
    """key frame -> world X-Z"""
    return affinity.translate(affinity.rotate(g, TILT, origin=(0, 0)), X0, Z0)


def kpt(u, v):
    a = math.radians(TILT)
    return (X0 + u * math.cos(a) - v * math.sin(a), Z0 + u * math.sin(a) + v * math.cos(a))


def lobes():
    return [(LOBE_AT * math.cos(math.radians(a)), LOBE_AT * math.sin(math.radians(a))) for a in (90, 180, 270)]


def key_outline():
    """Generic ornamental trefoil bow (body + three lobes + a ring knob), round shank, stepped bit, ball tip."""
    bow = unary_union([C(0, 0, BOW_R)] + [C(x, y, LOBE_R) for x, y in lobes()])
    cusps = unary_union([Polygon([(BOW_R * 0.80 * math.cos(math.radians(a - 14)), BOW_R * 0.80 * math.sin(math.radians(a - 14))),
                                  ((BOW_R + 9.0) * math.cos(math.radians(a)), (BOW_R + 9.0) * math.sin(math.radians(a))),
                                  (BOW_R * 0.80 * math.cos(math.radians(a + 14)), BOW_R * 0.80 * math.sin(math.radians(a + 14)))])
                         for a in (135, 225)])
    loop = C(*LOOP_C, LOOP_R)
    shank = box(SHANK[0] - 8.0, -SHANK[2], SHANK[1], SHANK[2])
    bit = Polygon(BIT)
    tip = C(TIP[0], 0, TIP[1])
    g = smooth(unary_union([bow, cusps, loop, shank, bit, tip]), 1.2)
    return g.difference(C(LOOP_C[0] - 0.5, 0, RING_HOLE))


def trefoil(cx, cy, r=2.7, d=2.5, rot=90.0):
    return unary_union([C(cx + d * math.cos(math.radians(rot + 120 * k)), cy + d * math.sin(math.radians(rot + 120 * k)),
                          r) for k in range(3)])


HUB_R, RING_R_IN, RING_R_OUT, SPOKE_W = 6.0, 6.0, 11.5, 3.2


def bow_piercings():
    """Generic key tracery echoing the trefoil: a trefoil opening in each lobe, and a centre ring (three arc
    openings round a solid hub, held by three spokes pointing at the lobes)."""
    ring = C(0, 0, RING_R_OUT).difference(C(0, 0, RING_R_IN))
    spokes = unary_union([LineString([(0, 0), (20 * math.cos(math.radians(a)), 20 * math.sin(math.radians(a)))])
                         .buffer(SPOKE_W / 2, cap_style="flat") for a in (90, 180, 270)])
    arcs = ring.difference(spokes)
    arcs = unary_union([q.buffer(-0.6, quad_segs=6).buffer(0.6, quad_segs=6) for q in G.polys(arcs)])
    lobs = [trefoil(x, y, rot=math.degrees(math.atan2(y, x))) for x, y in lobes()]
    return unary_union([arcs] + lobs)


# ------------------------------------------------------------------ the skyline (world X-Z), generic towers only
def tower(x0, x1, top, kind, zb):
    w = x1 - x0
    xc = (x0 + x1) / 2
    if kind == "flat":
        return box(x0, zb, x1, top)
    if kind == "step":
        return unary_union([box(x0, zb, x1, top - 12), box(x0 + w * 0.18, zb, x1 - w * 0.18, top)])
    if kind == "step2":
        return unary_union([box(x0, zb, x1, top - 18), box(x0 + w * 0.15, zb, x1 - w * 0.15, top - 8),
                            box(x0 + w * 0.32, zb, x1 - w * 0.32, top)])
    if kind == "spire":
        return unary_union([box(x0, zb, x1, top - 22), box(xc - w * 0.26, zb, xc + w * 0.26, top - 12),
                            Polygon([(xc - 2.0, top - 12.5), (xc + 2.0, top - 12.5), (xc + 1.5, top),
                                     (xc - 1.5, top)])])
    if kind == "slant":
        return Polygon([(x0, zb), (x1, zb), (x1, top - 10), (x0, top)])
    if kind == "slant_r":
        return Polygon([(x0, zb), (x1, zb), (x1, top), (x0, top - 10)])
    if kind == "dome":
        r = w / 2
        return unary_union([box(x0, zb, x1, top - r), C(xc, top - r, r)])
    raise ValueError(kind)


NEAR = [(-104, -86, 62, "flat"), (-86, -64, 70, "step"), (-64, -48, 66, "slant"), (-48, -26, 74, "step2"),
        (-26, -8, 80, "flat"), (-8, 10, 92, "dome"), (10, 40, 104, "flat"), (40, 58, 112, "flat"),
        (58, 76, 122, "spire"), (76, 96, 112, "slant_r"), (96, 104, 96, "flat")]
FAR = [(-96, -74, 118, "flat"), (-74, -52, 138, "step"), (-52, -30, 126, "flat"), (-30, -8, 150, "spire"),
       (-8, 12, 128, "flat"), (12, 34, 136, "step2"), (34, 54, 122, "slant"), (54, 76, 146, "step"),
       (76, 96, 124, "flat")]
WINDOW_X_MIN = 0.0                        # windows only right of the bow
KEY_GAP = 14.0                            # near towers stay this far below the key's lower edge
SUN = (25.0, 90.0, 42.0)                 # centre x, z (horizon) and disc radius


def key_floor(env, x0, x1):
    """Lowest point of the key's silhouette over [x0, x1] (or None where the key is not above)."""
    sl = env.intersection(box(x0, -1e3, x1, 1e3))
    return None if sl.is_empty else sl.bounds[1]


def clip_to_key(spec, env):
    out = []
    for x0, x1, top, kind in spec:
        kf = key_floor(env, x0 - 4.0, x1 + 4.0)
        if kf is not None:
            top = min(top, kf - KEY_GAP)
        out.append((x0, x1, top, kind))
    return out


def skyline(spec, zb, tabs_x):
    g = unary_union([tower(x0, x1, top, kind, zb) for x0, x1, top, kind in spec])
    g = smooth(g, 0.6)
    tabs = unary_union([box(x - 6.0, zb - tW6, x + 6.0, zb + 1.0) for x in tabs_x])
    return unary_union([g, tabs])


def windows(spec, zb):
    out = []
    for x0, x1, top, kind in spec:
        if x0 < WINDOW_X_MIN or x1 - x0 < 15:
            continue
        w = x1 - x0
        n = max(1, int((w - 6.0 + 3.0) // 6.0))
        span = n * 3.0 + (n - 1) * 3.0
        xs = [(x0 + x1) / 2 - span / 2 + k * 6.0 for k in range(n)]
        top_body = top - (12 if kind.startswith("step") else 22 if kind == "spire" else 4)
        zr = top_body - 8.0
        rows = 0
        while zr - 5.0 > zb + 30.0 and rows < 4:
            for x in xs:
                out.append(box(x, zr - 5.0, x + 3.0, zr))
            zr -= 9.0
            rows += 1
    return unary_union(out)


def sun_shape():
    xs, zh, r = SUN
    rays = []
    for k in range(9):
        a = math.radians(180.0 * k / 8)
        da0, da1 = math.radians(4.2), math.radians(1.8)
        r0, r1 = r - 2.0, r + 20.0 + (5.0 if k % 2 == 0 else 0.0)
        rays.append(Polygon([(xs + r0 * math.cos(a - da0), zh + r0 * math.sin(a - da0)),
                             (xs + r1 * math.cos(a - da1), zh + r1 * math.sin(a - da1)),
                             (xs + r1 * math.cos(a + da1), zh + r1 * math.sin(a + da1)),
                             (xs + r0 * math.cos(a + da0), zh + r0 * math.sin(a + da0))]))
    g = unary_union([C(xs, zh, r)] + rays).intersection(box(xs - 100, zh - 2.0, xs + 100, zh + 100))
    leg = box(xs - 6.0, ZT - TAB, xs + 6.0, zh)     # one leg, hidden behind the near plane's tallest tower
    return smooth(unary_union([g, leg]), 0.5), [xs]


# ------------------------------------------------------------------ build
def name_block():
    n = G.text(NAME, FONT, NAME_CAP, 0.0, 0.0, "center", TRACK)
    l2 = G.text(LINE2, FONT, LINE_CAP, 0.0, -(NAME_CAP * 0.0 + 6.5 + LINE_CAP), "center", TRACK)
    return n, l2


PLATE_W, PLATE_H = 142.0, 46.0          # finish: trimmed to the default text + 6 mm margins (walnut)
PLATE_MARGIN = 6.0                        # rule 16: even margins >= 6 mm; no auto-shrink (a long name is reviewed)
PLATE_X = 0.0


def build():
    parts, comps, text_geoms = [], [], {}
    # ---------------- key
    outline = key_outline()
    holes = bow_piercings()
    key = outline.difference(holes)
    kw_key = kw(key)
    y_core0 = YK - tW3 / 2
    parts.append(Part("key_core", W3, kw_key, poses=[xz_pose(y_core0, tW3)],
                      note="Walnut core of the key: the dark walls of every piercing and the dark seam between the "
                           "two gold faces."))
    parts.append(Part("key_face", GM, kw_key, poses=[xz_pose(y_core0 - tA, tA)],
                      note="Gold-mirror front face of the key (bow tracery pierced through); acrylic side out."))
    parts.append(Part("key_back", GM, affinity.scale(kw_key, -1.0, 1.0, origin=(0, 0)),
                      poses=[Pose((0.0, y_core0 + tW3, 0.0), (90.0, 0.0, 180.0))],
                      note="Gold-mirror back face. CUT MIRRORED (this file is the mirror image of key_face): its "
                           "acrylic side faces out at the back, the mirror coating against the walnut core."))
    y_det = y_core0 - 2 * tA
    lam_t = [MATERIALS[m]["t"] for m in SAD_T]
    T = sum(lam_t)
    cb_shape = rrect(COLLAR_BOW[0], -COLLAR_BOW[2], COLLAR_BOW[1], COLLAR_BOW[2], 2.5)
    x_left = kw(cb_shape).bounds[2] + STOP_CLR_BOW            # left saddle's left face: the bow collar's stop
    xr_c, _ = kpt(SADDLE_U_RIGHT, -SHANK[2])
    x_right = xr_c - T / 2
    u0 = SADDLE_U_RIGHT
    for _ in range(60):                                       # bit collar: 1.0 mm past the right saddle, at the tilt
        cbit = rrect(u0, -COLLAR_BIT_H, u0 + COLLAR_BIT_W, COLLAR_BIT_H, 2.5)
        gap = kw(cbit).bounds[0] - (x_right + T)
        if abs(gap - STOP_CLR_BIT) < 0.01:
            break
        u0 += (STOP_CLR_BIT - gap) / math.cos(math.radians(TILT))
    # spine between the saddles: shrink until it clears both by >= 2 mm at the tilt
    su0, su1 = COLLAR_BOW[1] + 6.0, SADDLE_U_RIGHT
    while True:
        sp = Polygon([(su0, 0), (su0 + 6, SPINE_H), (su1 - 6, SPINE_H), (su1, 0), (su1 - 6, -SPINE_H),
                      (su0 + 6, -SPINE_H)])
        b_ = kw(sp).bounds
        if b_[0] < x_left + T + 2.0:
            su0 += 0.5
            continue
        if b_[2] > x_right - 2.0:
            su1 -= 0.5
            continue
        break
    boss = C(0, 0, HUB_R - 1.0)
    bitstep = rrect(BIT[0][0] + 2.5, -19.5, BIT[-1][0] - 2.5, -7.5, 1.5)
    dets = [("key_spine", sp, "Raised gold spine (lozenge rib) along the shank, between the saddles."),
            ("key_collar_bow", cb_shape, "Raised gold collar where the bow meets the shank: 0.5 mm left of the left "
                                         "saddle (limits the key uphill)."),
            ("key_collar_bit", cbit, "Raised gold collar 1.0 mm right of the right saddle: the working stop (the key "
                                     "slides 1 mm downhill and bears on the saddle)."),
            ("key_boss", boss, "Raised gold boss on the bow's hub."),
            ("key_bit_step", bitstep, "Raised gold step on the bit (the stepped bit).")]
    for nm, g, note in dets:
        parts.append(Part(nm, GM, kw(g), poses=[xz_pose(y_det, tA)], note=note))
    saddle_parts, sled_slots, top_slots, sad_info = saddles([x_left, x_right])
    # clearance check at the tilt: every front detail vs every saddle lamination (they share the fork-wall y band)
    clear = {}
    for nm, g, _ in dets:
        wg = kw(g)
        clear[nm] = round(min(wg.distance(box(xl, ZT, xl + T, 400.0)) for xl in (x_left, x_right)), 2)
    # balance: area-weighted centroid of the key's layers (gold 1.19 g/cc x 3 mm x 2, walnut ply 0.6 x 3.2)
    m_key = kw_key.area * (2 * 3.0 * 1.19 + 3.2 * 0.6)
    m_det = sum(kw(g).area * 3.0 * 1.19 for _, g, _ in dets)
    com_x = (kw_key.centroid.x * m_key + sum(kw(g).centroid.x * kw(g).area * 3.0 * 1.19 for _, g, _ in dets)) / (
        m_key + m_det)
    balance = dict(com_x=round(com_x, 1), left_saddle=(round(x_left, 1), round(x_left + T, 1)),
                   right_saddle=(round(x_right, 1), round(x_right + T, 1)), mass_g=round((m_key + m_det) / 1000, 1),
                   com_u=round((com_x - X0) / math.cos(math.radians(TILT)), 1),
                   saddle_u=(round((x_left + T / 2 - X0) / math.cos(math.radians(TILT)), 1), SADDLE_U_RIGHT))
    # ---------------- ring + ribbon (story prop): real brass split ring through the loop hole
    hx, hz = kpt(LOOP_C[0] - 0.5, 0.0)
    RING_R, WIRE = 11.0, 0.8                  # 22 mm OD split ring, 1.6 mm wire
    ring_c = (hx, YK, hz + RING_HOLE - WIRE - (RING_R - WIRE))   # the wire bears on the top of the loop hole
    # the ring is hardware (BOM line), drawn by the render scripts as a torus at info["ring"] (blender_build has
    # no torus component kind)
    zr = ring_c[2] - (RING_R - WIRE) - (2.6 - WIRE)   # ribbon hole (r 2.6) hangs with its top on the wire
    rib_y0 = YK - tA / 2
    rib = ribbon_shape(hx, zr)
    parts.append(Part("ribbon", AM, rib, poses=[xz_pose(rib_y0, tA)],
                      note="Amber cast-acrylic ribbon (the sun's stock: 3-colour limit) hanging from the ring: a loop and two "
                           "swallowtail tails."))
    knot = rrect(hx - 6.0, zr - 14.0, hx + 6.0, zr - 7.5, 3.0)
    parts.append(Part("ribbon_knot", AM, knot, poses=[xz_pose(rib_y0 - tA, tA)],
                      note="Amber knot layer over the ribbon's neck."))
    # anti-tip check (finish must-do 1): the ring, ribbon and anything pressed on them act at the loop hole (hx),
    # outboard of the left seat; the key pivots on the left seat and lifts out of the right fork.
    ring_g = 2 * math.pi * (RING_R - WIRE) * math.pi * WIRE ** 2 * 8.5 / 1000      # double-coil brass split ring
    hang_g = ring_g + (rib.area + knot.area) * tA * 1.19 / 1000
    piv = x_left + T / 2
    m_g = (m_key + m_det) / 1000
    resist = m_g * (com_x - piv)                                                   # g.mm holding the bit end down
    tip = hang_g * (piv - hx)
    arm = (x_right + T / 2) - piv
    balance.update(hang_g=round(hang_g, 1), resist_gmm=round(resist), hang_gmm=round(tip),
                   bare_margin_g_on_ring=round((resist - tip) / (piv - hx), 1),
                   keeper_pull_g_at_30g=round(max(0.0, (30.0 + hang_g) * (piv - hx) - resist) / arm, 1))
    # ---------------- cradle: two laminated saddles on a walnut sled
    parts += saddle_parts
    sled = sled_shape(x_left, x_right + T).difference(sled_slots)
    parts.append(Part("cradle_sled", W3, sled, poses=[Pose((0, 0, ZT))],
                      note="Shaped walnut sled: the cradle's foot, the saddles' tabs pass through it into the base."))
    # ---------------- skyline planes + sun
    zb = ZT
    near_spec = clip_to_key(NEAR, kw(outline))
    near = skyline(near_spec, zb, [-70.0, 70.0]).difference(windows(near_spec, zb))
    far = skyline(FAR, zb, [-62.0, 62.0])
    sun, sun_tabs = sun_shape()
    parts.append(Part("sky_near", W3, near, poses=[xz_pose(Y_NEAR, tW3)],
                      note="Near skyline in walnut: generic towers, cut-through windows (the smoke plane and the amber sun show through)."))
    parts.append(Part("sky_far", SM, far, poses=[xz_pose(Y_FAR, tA)],
                      note="Far skyline, smoke-tinted acrylic: silhouette only, no engraving."))
    parts.append(Part("sun", AM, sun, poses=[xz_pose(Y_SUN, tA)],
                      note="Amber sunburst rising behind the city: disc and 9 rays; one leg (hidden behind the near "
                           "plane's tallest tower) into the base."))
    sky_slots = []
    for y0, t, xs in [(Y_NEAR, tW3, [-70.0, 70.0]), (Y_FAR, tA, [-62.0, 62.0]), (Y_SUN, tA, sun_tabs)]:
        sky_slots += [box(x - 6.0 - SC / 2, y0 - SC / 2, x + 6.0 + SC / 2, y0 + t + SC / 2) for x in xs]
    # ---------------- nameplate: a lectern plate at PLATE_SLOPE on two walnut ribs (low: it never hides the key)
    n, l2 = name_block()
    blk = unary_union([n, l2])
    b = blk.bounds
    txt = affinity.translate(blk, PLATE_X - (b[0] + b[2]) / 2, PLATE_H / 2 - (b[1] + b[3]) / 2)
    tb = txt.bounds
    margins = dict(left=round(tb[0] - (PLATE_X - PLATE_W / 2), 2), right=round(PLATE_X + PLATE_W / 2 - tb[2], 2),
                   bottom=round(tb[1], 2), top=round(PLATE_H - tb[3], 2))
    plate = rrect(PLATE_X - PLATE_W / 2, 0.0, PLATE_X + PLATE_W / 2, PLATE_H, 2.0)
    text_geoms["name_plate"] = txt
    parts.append(Part("name_plate", PLATE_MAT, plate, engrave=txt,
                      poses=[Pose((0.0, Y_NAME, ZT), (PLATE_SLOPE, 0.0, 0.0))],
                      note=f"Walnut nameplate {PLATE_W:.0f} x {PLATE_H:.0f}, laid back at {PLATE_SLOPE:.0f} deg on two "
                           f"walnut gusset ribs: '{NAME}' ({NAME_CAP} mm caps) / '{LINE2}' ({LINE_CAP} mm caps), "
                           f"Fraunces SemiBold (bolder strokes for legibility), engraved dark: one raster pass at full "
                           f"char so the letters burn dark against the walnut. Walnut, not maple (rule 16: the plate stays darker than "
                           f"the gold key)."))
    sl = math.radians(PLATE_SLOPE)
    D = PLATE_H * math.cos(sl)
    DG = max(D + 6.0, RIB_DEPTH)                      # gusset: the rib runs back past the plate's top edge
    rib = Polygon([(Y_NAME + 3.0, ZT + 3.0 * math.tan(sl)), (Y_NAME + D - 3.0, ZT + (D - 3.0) * math.tan(sl)),
                   (Y_NAME + DG, ZT), (Y_NAME + 3.0, ZT)])
    rib = smooth(unary_union([rib, box(Y_NAME + 6.0, ZT - TAB, Y_NAME + DG - 6.0, ZT + 0.5)]), 0.5)
    rib_x = [PLATE_X - PLATE_W / 2 + 14.0, PLATE_X + PLATE_W / 2 - 14.0 - tW3]
    parts.append(Part("name_rib", W3, rib, poses=[Pose((x, 0.0, 0.0), YZ_BACK) for x in rib_x],
                      note=f"Two walnut ribs under the nameplate ({PLATE_SLOPE:.0f} deg), tabs into the base."))
    name_slots = [box(x - SC / 2, Y_NAME + 6.0 - SC / 2, x + tW3 + SC / 2, Y_NAME + DG - 6.0 + SC / 2)
                  for x in rib_x]
    # ---------------- base
    plinth = rrect(-PX, -PY, PX, PY, 9.0)
    stripe = rrect(-PX + STRIPE_IN, -PY + STRIPE_IN, PX - STRIPE_IN, PY - STRIPE_IN, 7.0)
    top = rrect(-PX + TOP_IN, -PY + TOP_IN, PX - TOP_IN, PY - TOP_IN, 5.0)
    slots = unary_union(sky_slots + name_slots + top_slots)
    top = top.difference(slots)
    stripe = stripe.difference(slots)
    parts += [
        Part("base_plinth", W6, plinth, poses=[Pose((0, 0, Z_PL))], note="Walnut plinth (216 x 132)."),
        Part("base_stripe", M3, stripe, poses=[Pose((0, 0, Z_ST))],
             note="Maple stripe, stepped in 3 mm; the tab slots continue through it (the plinth floors them)."),
        Part("base_top", W3, top, poses=[Pose((0, 0, Z_TOP))],
             note="Walnut top step, stepped in 7 mm: slots for the skyline, sun, nameplate and saddle tabs."),
    ]
    return parts, comps, dict(text=text_geoms, ring=ring_c, hole=(hx, hz), clear=clear, balance=balance,
                              margins=margins, saddles=sad_info, near=near_spec)


RIB_HOLE = 2.6


def ribbon_shape(hx, zr):
    """Ribbon hanging from the ring: a loop round the ring wire (3.5 mm bridge above the hole), a neck and two
    swallowtail tails, ending at least 4 mm above the base."""
    loop = C(hx, zr, RIB_HOLE + 3.5).difference(C(hx, zr, RIB_HOLE))
    neck = Polygon([(hx - 5.0, zr - 5.0), (hx + 5.0, zr - 5.0), (hx + 4.0, zr - 13.0), (hx - 4.0, zr - 13.0)])
    L = min(30.0, zr - 12.0 - (ZT + 4.0))
    tl = Polygon([(hx - 4.0, zr - 12.0), (hx + 1.0, zr - 12.0), (hx - 6.0, zr - 12.0 - L), (hx - 9.0, zr - 12.0 - L + 5.0),
                  (hx - 13.0, zr - 12.0 - L + 1.0)])
    tr = Polygon([(hx - 1.0, zr - 12.0), (hx + 4.0, zr - 12.0), (hx + 14.0, zr - 12.0 - L + 3.0),
                  (hx + 10.0, zr - 12.0 - L + 7.0), (hx + 7.0, zr - 12.0 - L + 1.0)])
    return smooth(unary_union([loop, neck, tl, tr]), 0.4)


SAD_T = [M3, W3]              # saddle lamination (x): maple (camera side) / walnut = 6.4 mm


FORK_H, FORK_WALL = 14.0, 4.0


def saddles(x_lefts):
    """Two saddles (Y-Z profiles, laminated in x, maple on the camera side). Seat: each lamination's notch floor sits
    on the key's lower edge at that lamination's low (left) face, so the seat steps with the 20 deg tilt."""
    out, sled_slots, top_slots, info = [], [], [], []
    a = math.radians(TILT)
    t_key = 2 * tA + tW3                        # 9.2 mm key thickness (y)
    nw = t_key + 0.4                            # notch width (0.2 mm each side)
    lam_t = [MATERIALS[m]["t"] for m in SAD_T]
    T = sum(lam_t)
    for k, x0 in enumerate(x_lefts):
        u = (x0 + T / 2 - X0 - SHANK[2] * math.sin(a)) / math.cos(a)
        xc, zc = kpt(u, -SHANK[2])
        for j, (m, t) in enumerate(zip(SAD_T, lam_t)):
            xl = x0 + sum(lam_t[:j])
            zseat = zc + (xl - xc) * math.tan(a)        # key's lower edge at this lamination's left face
            prof = saddle_profile(zseat, nw)
            nm = f"saddle_{'lr'[k]}_{j + 1}"
            out.append(Part(nm, m, prof, poses=[Pose((xl, 0.0, 0.0), YZ_BACK)],
                            note=f"{'Left' if k == 0 else 'Right'} saddle lamination {j + 1} "
                                 f"({'walnut' if m == W3 else 'maple'}); seat floor {zseat:.1f} mm; straight "
                                 f"tapered post, {FORK_H:.0f} mm fork walls."))
            info.append((nm, round(zseat, 1)))
        sled_slots.append(box(x0 - SC / 2, YK - 9.0 - SC / 2, x0 + T + SC / 2, YK + 9.0 + SC / 2))
        top_slots.append(box(x0 - SC / 2, YK - 9.0 - SC / 2, x0 + T + SC / 2, YK + 9.0 + SC / 2))
    return out, unary_union(sled_slots), top_slots, info


def saddle_profile(zseat, nw):
    """Y-Z profile (local x = world y, local y = z): a straight tapered post (24 mm foot to 17.6 mm at the fork),
    a U fork with 4 mm walls, 14 mm tall above the seat, rounded tops."""
    y = YK
    zf = ZT + tW3                               # sled top
    hw_top = nw / 2 + FORK_WALL
    ztop = zseat + FORK_H
    body = Polygon([(y - 12.0, zf), (y + 12.0, zf), (y + hw_top, ztop), (y - hw_top, ztop)])
    body = body.buffer(-1.5, join_style="mitre").buffer(1.5, quad_segs=8)
    notch = box(y - nw / 2, zseat, y + nw / 2, ztop + 5.0)
    tab = box(y - 9.0, ZT - TAB, y + 9.0, zf + 1.0)
    return unary_union([body.difference(notch), tab])


def sled_shape(xa, xb):
    cx, L = (xa + xb) / 2, (xb - xa) + 30.0
    return rrect(cx - L / 2, YK - 12.5, cx + L / 2, YK + 12.5, 10.5)


# ------------------------------------------------------------------ costing extras (runtime only)
EXTRAS_COST = 9.6
EXTRAS = (EXTRAS_COST, "brass split ring 22 mm (~$0.35), museum-wax dot (anti-tip keeper, ~$0.10), wood glue + "
                       "acrylic-safe CA sachets, hardwax oil share, "
                       "4 felt pads, 280 x 190 x 230 box + foam insert (key nest), card (ESTIMATE)")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def text_lines():
    return [(NAME, NAME_CAP, "name_plate"), (LINE2, LINE_CAP, "name_plate")]


ASSEMBLY = [
    "Peel all masking (keep the gold faces' film on until step 8). Sort: key, cradle, skyline, base, nameplate.",
    "Base: glue the maple stripe on the walnut plinth, then the walnut top step, slots lined up over the stripe's "
    "slots (a tab gauge through two slots keeps them true); clamp 20 min.",
    "Key: glue the walnut core between the gold face and the gold back (the back is the mirrored part: acrylic side "
    "out). CA dots; line the edges up on the pierced bow. Then on the face: spine, bow collar, bit collar, hub boss "
    "and bit step, CA, each set by the 1:1 proof sheet (print it at 100 % as a placement guide).",
    "Saddles: glue each pair (maple lamination toward the front-left, walnut behind it in +x; the stepped seat floors "
    "line up). Push both through the sled's slots and into the base slots (glue).",
    "Skyline: sun (one leg into the back slot), far smoke plane, near walnut plane, each into its two slots (a drop "
    "of glue per tab).",
    "Nameplate: glue the two walnut ribs into their slots; lay the walnut plate on them (58 deg), glue.",
    "Ring: open the brass split ring and thread it through the key's knob hole and the ribbon's hole.",
    "Press the museum-wax dot (pea-sized, about 5 mm) into the floor of the RIGHT saddle's fork. Lay the key in "
    "the two saddle forks and press the shank down into the wax; it slides about 1 mm downhill until the BIT "
    "collar (the downhill stop) rests on the right saddle - the bow collar only limits it uphill. The wax keeps "
    "the key seated if the ring or ribbon is pulled (anti-tip keeper; removable, leaves no mark). Peel the gold "
    "films. Felt pads under the plinth.",
]
ASSEMBLY_MIN = 40      # customer assembly estimate (8 steps; one 20 min clamp, run in parallel with the key)
NAME_MAX_W = PLATE_W - 2 * PLATE_MARGIN


@product
def key_to_city_sculpture():
    parts, comps, info = build()
    n_pieces = sum(len(G.polys(p.shape)) * p.qty for p in parts)
    summary = ("Key to the City sculpture: a 208 mm ceremonial key in gold mirror and walnut - a trefoil bow with key "
               "tracery cut through, a raised spine and two collars on the shank, a stepped bit - presented on two "
               "maple-and-walnut saddles, tilted up 20 deg, with an amber ribbon hanging from a brass ring; behind it a "
               "generic two-plane skyline (walnut with cut-through windows, smoke acrylic) and an amber sunburst; "
               "stepped walnut / maple base with an engraved walnut lectern nameplate.")
    return Product(
        SLUG, "Key to the City Sculpture", PRICE, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["1 x brass split ring 22 mm (1.6 mm wire)",
                  "1 x museum-wax dot (removable putty, ~1 g): anti-tip keeper in the right saddle fork",
                  "Wood glue 10 ml + acrylic-safe CA 3 g; 4 felt pads"],
        assembly=ASSEMBLY,
        sample_text=f"{NAME} / {LINE2} (nameplate)",
        personalization=f"Recipient's name: 12.5 mm caps, Fraunces SemiBold, up to {NAME_MAX_W:.0f} mm wide (about 16 "
                        f"characters mixed case); never shrunk - a longer name goes to NEEDS_REVIEW. Second line: "
                        f"9.5 mm caps, default 'Key to the City \u00b7 2026'; only a bare 'Key to the City' (plus an "
                        f"optional year) passes, anything naming a place goes to NEEDS_REVIEW. No seals, crests, "
                        f"flags or logos ever. key_back is cut mirrored.",
        process_notes=f"{len(parts)} distinct parts, {n_pieces} pieces. key_back: CUT MIRRORED (acrylic side out).")


def personalize(fields, outdir=None):
    """personalize.py hook: rebuilds the nameplate for one order. Checks: layout (both lines fit the plate with
    >= 6 mm margins at their fixed caps; never shrunk) and no_place_names (deny_hit on every field; a hit FLAGS the
    order, NEEDS_REVIEW, never REJECT). Writes no files."""
    global NAME, LINE2
    keep = (NAME, LINE2)
    name = (fields.get("name") or "").strip() or keep[0]
    line = (fields.get("line") or "").strip() or keep[1]
    hits = {}
    for k, f in (("name", "name"), ("line", "line"), ("city", "city")):
        h = deny_hit(fields.get(k), f)
        if h:
            hits[k] = h
    NAME, LINE2 = name, line
    try:
        parts, _, info = build()
        mg = info["margins"]
        layout = min(mg.values()) >= PLATE_MARGIN - 0.01
        plate = [p for p in parts if p.name == "name_plate"]
    finally:
        NAME, LINE2 = keep
    status = "OK" if (layout and not hits) else "NEEDS_REVIEW"
    return dict(parts=plate, status=status, caps={"name": NAME_CAP, "line": LINE_CAP},
                checks={"layout": bool(layout), "no_place_names": not hits}, info=dict(deny_hits=hits, margins=mg))


def selftest():
    """Personalization self-test (no files written): [(case, expected, got, ok, hits)]."""
    cases = [
        ("sample order", dict(name="Elena Ramirez", line="Key to the City \u00b7 2026"), "OK"),
        ("bare line, no year", dict(name="Marcus Bell", line="Key to the City"), "OK"),
        ("CITY OF SPRINGFIELD in the name", dict(name="CITY OF SPRINGFIELD", line="Key to the City"), "NEEDS_REVIEW"),
        ("Key to the City of Springfield", dict(name="Elena Ramirez", line="Key to the City of Springfield"),
         "NEEDS_REVIEW"),
        ("KEY TO THE CITY \u00b7 SPRINGFIELD", dict(name="Elena Ramirez", line="KEY TO THE CITY \u00b7 SPRINGFIELD"),
         "NEEDS_REVIEW"),
        ("Springfield, Ohio as the line", dict(name="Elena Ramirez", line="Springfield, Ohio"), "NEEDS_REVIEW"),
        ("Springfield, Ohio in the name", dict(name="Springfield, Ohio", line="Key to the City"), "NEEDS_REVIEW"),
        ("city field", dict(name="Elena Ramirez", line="Key to the City", city="Springfield"), "NEEDS_REVIEW"),
        ("name too long (never shrunk)", dict(name="Maximiliana Featherstonehaugh", line="Key to the City"),
         "NEEDS_REVIEW"),
    ]
    out = []
    for nm, f, exp in cases:
        r = personalize(f)
        out.append((nm, exp, r["status"], r["status"] == exp and r["status"] != "REJECT", r["info"]["deny_hits"]))
    return out


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(p.qty for p in parts), "pieces")
    for p in parts:
        b = p.shape.bounds
        print(f"  {p.name:18} {p.material:16} x{p.qty} {b[2] - b[0]:6.1f} x {b[3] - b[1]:6.1f}  "
              f"rings {sum(1 + len(q.interiors) for q in G.polys(p.shape))}  web/slots/necks {min_web(p.shape)}  "
              f"pieces {len(G.polys(p.shape))}")
    print("plate margins", info["margins"])
    print("clearance at tilt (detail -> nearest saddle, mm)", info["clear"])
    print("balance", info["balance"])
    print("saddle seats", info["saddles"])
    print("near towers", [(a, b, round(t, 1)) for a, b, t, _ in info["near"]])
    print("ring", info["ring"], "hole", info["hole"])
    for row in selftest():
        print("selftest", row)
    import json
    md = os.path.join(ROOT, "05_3D_Models", SLUG)
    assert os.path.normcase(os.path.abspath(md)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {md}"
    if os.path.isdir(md):
        with open(os.path.join(md, f"{SLUG}.ring.json"), "w", encoding="utf-8") as f:
            json.dump({"ring": list(info["ring"]), "hole": list(info["hole"])}, f)
