"""on-air-mic-sculpture (anchor-class rebuild, family 15 "Arts, music and clubs", REBUILD_PLAN section 15).

The "Radio Tower and Mic" product (merges callsign-desk-sign, field-day-perpetual-plaque and on-air-gamertag-sign).
A NEW kit: those old kits are not read or touched. For ham-radio operators, podcasters, streamers and broadcasters.

  * HERO: a big generic retro studio microphone on a desk stand whose capsule REALLY TILTS (about -3 to +25 deg,
    friction-held; the sample is set at 12 deg, face up toward the viewer). Capsule: a pill (stadium) 66 x 110 mm built
    as 7 STACKED LAMINATIONS OF ONE OUTLINE along its face normal (no stair-steps): walnut back 2 x 3.2, solid-maple
    centre 3.2 (a pale pinstripe round the capsule; it carries the axle channels and the tilt-stop groove), walnut
    core 2 x 6.4, solid-maple front grille 3.2 (horizontal slots over the walnut core, so the slots read dark; GRAIN
    HORIZONTAL, along the slots) and a gold-mirror trim ring with a centre band. Depth 28.6 mm.
    Yoke: a U of walnut 3.2 / amber acrylic 3.0 / walnut 3.2 (9.4 mm). The 1/8 in brass axles are glued into the
    capsule only and turn in the walnut layers' 3.33 mm holes (the amber keys' holes are opened to 3.6 mm, so the
    acrylic never bears); a 3/32 in brass stop pin in each arm rides in a groove in the capsule's side (stops at about
    -3 and +25 deg). Knurled knobs = 1/2 in brass-tube sleeves epoxied to scalloped walnut caps; each cap is a
    PUSH-ON friction fit on the axle end (not glued) and presses a 1 mm felt washer against the arm: the felt
    preload gives the friction and can be reset by pushing the knob further on. Stand: 1/2 in brass-tube post in a
    3-disc stepped walnut / maple foot and a 3-disc hub.
  * ELEMENT: three SEPARATE concentric sound-wave arcs each side ((( mic ))), amber cast acrylic (ONE stock
    colour), 4.5 mm wide, round caps, spans +/-30 / 36 / 42 deg. Held by ONE tapered root web (8.5 -> 3.8 mm, yoke
    arm to arc 3's centreline, its root under a walnut gusset out to r 58) and two thin tapered ties above the axle
    (3.8 / 2.6 waist, staggered +18 / +28 deg); R3 blends. Arc 3's outer edge is an unbroken curve.
  * STORY PROP: a solid-walnut 6.4 mm "ON AIR" sign plate leaning back 7 deg on the base, with five RAISED 3 mm amber
    cast-acrylic letters glued on its face (Outfit Bold 13.5 mm caps, corners R1; a real R with a leg, a real N; no
    stencil bridges; simply coloured, never emissive, never engraved).
  * BASE: two tiers, walnut plinth / shaped maple top tier (the stand foot steps it further). Engraving on the walnut plinth's front ledge (dark on
    walnut, rule 16): name or callsign 12.5 mm caps (slashed zero) over a second line 9.5 mm caps, Fraunces Medium.

GUARDRAIL: no station, network, platform, club or league logos, no trademarks, no real microphone brand shapes or
badges. Callsigns, network names and club names typed by the customer go to NEEDS_REVIEW (never rejected, never
auto-accepted): deny_hit() below. Sample callsign N0CALL is the hobby's standard placeholder (not a licensee).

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

SLUG = "on-air-mic-sculpture"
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
MATERIALS.setdefault("acrylic_amber_3", dict(
    t=3.0, label="Cast acrylic, amber transparent 3 mm (through-tinted stock colour; never engraved)",
    render="acrylic_clear", laser=True))
costing.RATES.setdefault("acrylic_amber_3", ("Ponoko", 6.0, 0.15, "ESTIMATE, quote pending (COSTING.md coloured cast "
                                                                   "acrylic 3 mm; set at runtime)", "estimate"))
W6, W3, M6, M3, AM, GM = "walnut_solid_6", "walnut_solid_3", "maple_solid_6", "maple_solid_3", "acrylic_amber_3", \
    "acrylic_gold_3"
T = {W6: 6.4, W3: 3.2, M6: 6.4, M3: 3.2, AM: 3.0, GM: 3.0}

# ------------------------------------------------------------------ personalization (defaults = sample order)
NAME = "N0CALL"                          # the hobby's standard placeholder callsign (not a licensee)
LINE2 = "SINCE 2014"
NAME_CAP, LINE_CAP = 12.5, 9.5           # rule 14: every line >= 9.5 mm caps; the name leads
LINE_GAP = 7.0
FONT = "fraunces_medium"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
PRICE = 233                              # on_air_mic_sculpture_cost.py (lowest whole $ with >= 52 % at batch 10)

# GUARDRAIL: callsign / network / club / platform words. ANY hit -> NEEDS_REVIEW (never REJECT, never auto-accept).
CALLSIGN = re.compile(r"\b[A-Z]{1,2}\d{1,2}[A-Z]{1,4}\b|\b\d[A-Z]\d[A-Z]{1,3}\b")   # ITU-style callsign shapes
NETWORK_PATTERNS = [r"\bARRL\b", r"\bRSGB\b", r"\bQCWA\b", r"\bNPR\b", r"\bBBC\b", r"\bCBC\b", r"\bPBS\b",
                    r"\bSIRIUS", r"\bIHEART", r"\bSPOTIFY\b", r"\bTWITCH\b", r"\bYOUTUBE\b", r"\bKICK\b",
                    r"\bAPPLE\b", r"\bPODCASTS?\b", r"\bRADIO\b", r"\bFM\b", r"\bAM\b", r"\bTV\b", r"\bNETWORK\b",
                    r"\bCLUB\b", r"\bLEAGUE\b", r"\bSOCIETY\b", r"\bASSOCIATION\b", r"\bASSN\b", r"\bARC\b",
                    r"\bARES\b", r"\bRACES\b", r"\bSTATION\b", r"\bBROADCAST", r"\bMEDIA\b", r"\bSHOW\b",
                    r"\bGAMING\b", r"\bESPORTS?\b", r"\bTM\b", r"\bREG\b", r"\u2122", r"\u00ae", r"\u00a9", r"&",
                    r"\bLLC\b", r"\bINC\b", r"\bCO\b"]
GENERIC_LINE = re.compile(r"^\s*((ON AIR|ON THE AIR|LICENSED|BROADCASTING|STREAMING|PODCASTING)\s+)?"
                          r"(SINCE|EST\.?|ESTABLISHED)?\s*(19|20)\d\d\s*$|^\s*FIELD DAY\s+(19|20)\d\d\s*$|"
                          r"^\s*(\d+|TEN|FIVE|TWENTY)\s+YEARS?\s+ON AIR\s*$")


def deny_hit(text, field=None):
    """The reason a customer string must be reviewed, or None. Never a rejection: a hit means NEEDS_REVIEW.
    field: 'name' (person, callsign or show), 'line' (second line)."""
    raw = (text or "").strip()
    if not raw:
        return None
    up = raw.upper()
    if CALLSIGN.search(up):
        return "callsign (check it is the buyer's own licence)"
    for p in NETWORK_PATTERNS:
        if re.search(p, up):
            return "network / platform / club word " + p.replace("\\b", "") + " (check it is not a mark or logo name)"
    if field == "line":
        return None if GENERIC_LINE.match(up) else "non-standard second line (check for a network or club name)"
    return None


# ------------------------------------------------------------------ helpers
def smooth(g, r=0.8):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def rrect(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r).buffer(r, quad_segs=16)


def C(x, y, r, res=96):
    return Point(x, y).buffer(r, res)


def stadium(w, h, x=0.0, y=0.0):
    r = w / 2.0
    return LineString([(x, y - (h / 2 - r)), (x, y + (h / 2 - r))]).buffer(r, quad_segs=32)


def min_web(shape, w=2.0):
    """Buildability (gate 3). Returns (narrowest web mm, closing openings, necks); webs measured ring to ring
    directly (ring walls, slot to slot, slot to edge), so rings are not missed."""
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


def opening_test(shape, w=2.0):
    """House 2 mm OPENING test on a finished cut outline: material removed by an opening of diameter w (erode w/2,
    dilate w/2). Returns [(area mm2, thickness mm, centroid)] for every lost component, unfiltered. Thickness = 2 x the
    largest erosion (0.05 mm steps) that leaves it non-empty. A 90 deg convex corner always loses a ~0.2 mm2 tip of
    thickness ~0.3; anything else is a sub-2 mm feature."""
    op = shape.buffer(-w / 2, quad_segs=16).buffer(w / 2, quad_segs=16)
    out = []
    for q in G.polys(shape.difference(op)):
        t = 0.0
        for k in range(1, 60):
            if q.buffer(-0.05 * k).is_empty:
                break
            t = 0.05 * k
        out.append((round(q.area, 3), round(2 * t, 2), tuple(round(v, 1) for v in q.centroid.coords[0])))
    return out


def flat(z, x=0.0, y=0.0):
    return Pose((x, y, z))


def xz(x, y_back, z):
    """Upright part in the X-Z plane: local x -> world x, local y -> world z; it occupies y in [y_back - t, y_back]."""
    return Pose((x, y_back, z), (90.0, 0.0, 0.0))


def yz(x0, y, z):
    """Disc on the X axis: local z -> +X (occupies x in [x0, x0 + t])."""
    return Pose((x0, y, z), (0.0, 90.0, 0.0))


# ------------------------------------------------------------------ design constants
TILT = 12.0                                  # the capsule face looks up 12 deg (top leans back), toward the viewer
CW, CH = 66.0, 110.0                         # capsule pill
BEZ_W, BAND_H = 4.5, 7.0                     # gold trim ring width, centre band height
SLOT_H, SLOT_BR, SLOT_MARGIN = 4.5, 3.0, 3.0  # grille slot height, bridge (>= 2.5), end margin inside the ring
AXLE_D, AXLE_IN = 3.175, 22.0                # 1/8 in brass tube; channel depth into the capsule from each side
# capsule laminations from the pivot plane outward: (name, stock, s0) s along the face normal
CAPSULE = [("cap_back_out", W3, -8.0), ("cap_back_in", W3, -4.8), ("cap_centre", M3, -1.6), ("cap_core_1", W6, 1.6),
           ("cap_core_2", W6, 8.0), ("cap_grille", M3, 14.4), ("cap_trim_ring", GM, 17.6)]
# tilt stop: a 3/32 in brass pin fixed in each yoke arm (amber-layer channel) at STOP_R below the axle rides in an
# edge groove cut in cap_back_in + cap_centre; the faces of cap_core_1 (s = 1.6) and cap_back_out (s = -4.8) stop it
STOP_R, STOP_PIN_D, STOP_GROOVE_DEPTH = 8.5, 2.38, 3.0
TILT_RANGE = (-2.8, 25.1)                    # computed from the faces in stop_angles(); asserted in build()
PIN_HOLE_V = (32.0, -32.0)                   # 1/8 in brass alignment pins through the walnut / maple capsule layers
FELT_T = 1.0                                 # 1 mm felt friction washer under each knob
S_BACK, S_FRONT = -8.0, 20.6
ARM_GAP, ARM_W = 1.5, 11.0
AI = CW / 2 + ARM_GAP                        # yoke arm inner x
AO = AI + ARM_W                              # yoke arm outer x
YOKE_T = 3.2 + 3.0 + 3.2
U_CLR = 4.0                                  # capsule to yoke U clearance
STEM_W, PED = 14.0, 3.0
# knob (on the axle, outboard of each arm)
SLEEVE_OD, SLEEVE_L = 12.7, 7.0              # 1/2 in brass tube
KNOB_CAP_R, KNOB_SCALLOPS, SCALLOP_R = 8.2, 10, 1.25
# waves
ARCS = (66.0, 78.0, 90.0)
ARC_W, ROOT_W = 4.5, 8.5
ARC_SPANS = (30.0, 36.0, 42.0)               # round 3: three SEPARATE arcs, each +/- this (deg), round caps
ARC_ANG = 24.0                               # the root web / gusset angle (below the axle; clears the knob)
WEB_END = 2                                  # ONE tapered root web: yoke arm -> arc 3's centreline (under the gusset)
TIE_END_W, TIE_WAIST = 3.8, 2.6              # thin tapered ties (3.8 at each arc, 2.6 waist), R3 blends
TIES = ((0, 1, 18.0), (1, 2, 28.0))          # (inner arc, outer arc, angle): two thin upper ties, staggered
GUSSET_R, GUSSET_W = 58.0, 14.5
# stand
TUBE_OD = 12.7                               # 1/2 in brass tube post
FOOT = [(35.0, W6, False), (30.0, M3, True), (22.0, W6, True)]   # r, stock, tube hole
POST_EXP = 34.0
HUB_R = 15.0
# sign box
SIGN_W, SIGN_H = 74.0, 40.0
SIGN_ST = W6                                 # round 3: one solid-walnut sign plate; raised amber letters on it
SIGN_LEAN = 7.0                              # deg back (the raised amber letters catch the overhead light)
LET_CAP = 13.5                               # Outfit Bold caps: thinnest stroke ~2.3 mm (2 mm audit run on it)
LET_FONT = "outfit_bold"
G.FONTS.setdefault(LET_FONT, os.path.join(G.LOCAL_FONT_DIR, "Outfit-Bold.ttf"))
KEY_HOLE_D = 3.6                             # amber key holes opened up: the walnut carries the bearing
KNOB_HOLE_D = 3.0                            # knob cap DXF hole: laser kerf opens it to ~3.15 = push-on friction fit
AXLE_RECESS = 1.5                            # axle end sits 1.5 mm inside the knob's outer face (reset travel)
# base
PL_ST = W3
STEP_IN, TEXT_MARGIN, TEXT_TO_STEP = 4.0, 7.0, 7.0


# ------------------------------------------------------------------ capsule
def capsule_outline():
    return stadium(CW, CH)


def trim_ring():
    o = capsule_outline()
    inner = o.buffer(-BEZ_W, quad_segs=32)
    band = box(-CW / 2, -BAND_H / 2, CW / 2, BAND_H / 2)
    return o.difference(inner).union(band.intersection(o))


def grille():
    """Maple grille: horizontal round-ended slots in two fields (above / below the centre band), all inside the trim
    ring's opening with SLOT_MARGIN; bridges SLOT_BR."""
    o = capsule_outline()
    open_ = o.buffer(-BEZ_W - SLOT_MARGIN, quad_segs=32)
    slots = []
    v_top = CH / 2 - BEZ_W - SLOT_MARGIN
    v0 = BAND_H / 2 + SLOT_MARGIN
    pitch = SLOT_H + SLOT_BR
    n = int((v_top - v0 + SLOT_BR) // pitch)
    span = n * pitch - SLOT_BR
    start = v0 + (v_top - v0 - span) / 2
    for sgn in (1, -1):
        for k in range(n):
            vc = sgn * (start + k * pitch + SLOT_H / 2)
            row = open_.intersection(box(-CW, vc - SLOT_H / 2, CW, vc + SLOT_H / 2))
            if row.is_empty:
                continue
            b = row.bounds
            if b[2] - b[0] < 3 * SLOT_H:
                continue
            slots.append(LineString([(b[0] + SLOT_H / 2, vc), (b[2] - SLOT_H / 2, vc)]).buffer(SLOT_H / 2,
                                                                                                  quad_segs=8))
    return o.difference(unary_union(slots)), len(slots)


def stop_groove():
    """Edge notches (both sides) for the tilt-stop pin: the pin's path over the tilt range, + clearance."""
    vs = [-STOP_R * math.cos(math.radians(a)) for a in (TILT_RANGE[0], 0.0, TILT_RANGE[1])]
    r = STOP_PIN_D / 2 + 0.3
    v0, v1 = min(vs) - r, max(vs) + r
    return unary_union([box(CW / 2 - STOP_GROOVE_DEPTH, v0, CW / 2 + 1, v1),
                        box(-CW / 2 - 1, v0, -CW / 2 + STOP_GROOVE_DEPTH, v1)])


def stop_angles():
    """Tilt limits from the stop faces: the pin's centre is at s = -STOP_R sin(theta) in capsule coordinates; it stops
    when its surface meets cap_core_1 (s = 1.6) or cap_back_out (s = -4.8)."""
    r = STOP_PIN_D / 2
    lo = -math.degrees(math.asin((1.6 - r) / STOP_R))
    hi = math.degrees(math.asin((4.8 - r) / STOP_R))
    return round(lo, 1), round(hi, 1)


def pin_holes():
    return unary_union([C(0, v, AXLE_D / 2 + 0.1, 32) for v in PIN_HOLE_V])


def capsule_centre():
    """Maple centre lamination: the two 1/8 in axle channels (in from each side, at the pivot line), the stop-pin
    groove and the alignment-pin holes."""
    o = capsule_outline()
    w = AXLE_D + 0.15
    ch = [box(CW / 2 - AXLE_IN, -w / 2, CW / 2 + 1, w / 2), box(-CW / 2 - 1, -w / 2, -CW / 2 + AXLE_IN, w / 2)]
    return o.difference(unary_union(ch + [stop_groove(), pin_holes()]))


def capsule_silhouette(tilt=None):
    """Projection of the tilted capsule onto the X-Z plane (local u, z relative to the pivot)."""
    tilt = TILT if tilt is None else tilt
    k = math.cos(math.radians(tilt))
    st = affinity.scale(capsule_outline(), 1.0, k, origin=(0, 0))
    sn = math.sin(math.radians(tilt))
    a = affinity.translate(st, 0, S_BACK * sn)
    b = affinity.translate(st, 0, S_FRONT * sn)
    return unary_union([a, b]).convex_hull


def sweep_silhouette():
    """Union of the capsule's projections over the whole tilt range (the yoke must clear it at every angle)."""
    a0, a1 = TILT_RANGE
    return unary_union([capsule_silhouette(a0 + (a1 - a0) * i / 24) for i in range(25)])


# ------------------------------------------------------------------ yoke + waves
def yoke_shape():
    sil = sweep_silhouette()
    inner = unary_union([sil.buffer(U_CLR, quad_segs=16).intersection(box(-AI, -500, AI, 500)),
                         box(-AI, -20, AI, 200)])
    outer = inner.buffer(ARM_W, quad_segs=16).intersection(box(-500, -500, 500, 0))
    outer = unary_union([outer, C(-(AI + ARM_W / 2), 0, ARM_W / 2), C(AI + ARM_W / 2, 0, ARM_W / 2)])
    u = outer.difference(inner)
    vb = u.bounds[1]
    stem = box(-STEM_W / 2, vb - PED - T[W6], STEM_W / 2, vb + 6.0)
    u = smooth(unary_union([u, stem]), 1.2)
    holes = unary_union([C(-(AI + ARM_W / 2), 0, AXLE_D / 2 + 0.1, 48), C(AI + ARM_W / 2, 0, AXLE_D / 2 + 0.1, 48)])
    return u.difference(holes), vb, vb - PED - T[W6]


def _arc(R, a0, a1, n=80):
    return [(R * math.cos(math.radians(a0 + (a1 - a0) * i / n)), R * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def _taper(r0, r1, a, widths):
    """Radial tapered strip at angle a from radius r0 to r1; widths = [(t in 0..1, width)] along it."""
    ar = math.radians(a)
    u, nrm = (math.cos(ar), math.sin(ar)), (-math.sin(ar), math.cos(ar))
    left, right = [], []
    for t, w in widths:
        r = r0 + (r1 - r0) * t
        left.append((r * u[0] + nrm[0] * w / 2, r * u[1] + nrm[1] * w / 2))
        right.append((r * u[0] - nrm[0] * w / 2, r * u[1] - nrm[1] * w / 2))
    return Polygon(left + right[::-1])


def _tie(R1, R2, a):
    """Thin tapered tie between two arcs' centrelines: 4.5 mm where it meets each arc, 3.0 mm waist."""
    return _taper(R1, R2, a, [(0.0, TIE_END_W), (0.5, TIE_WAIST), (1.0, TIE_END_W)])


def root_line():
    a = math.radians(-ARC_ANG)
    r0 = (AI + ARM_W / 2) / math.cos(a)
    return LineString([(r0 * math.cos(a), r0 * math.sin(a)), (ARCS[0] * math.cos(a), ARCS[0] * math.sin(a))])


def fan(side=1):
    """Right-hand fan (mirrored for the left), round 3: three SEPARATE concentric arcs (+/-30, 36, 42 deg), each
    with round caps; arc 3's outer edge and arc 1's inner edge (apart from the root) are unbroken curves. They are
    held only by (a) ONE tapered root web (8.5 -> 3.8 mm) from the yoke arm out to arc 3's centreline (so arc 3's
    outer edge is unbroken), its root under the walnut gusset, and (b) two thin tapered ties (3.8 / 2.6 waist / 3.8)
    above the axle at staggered angles (1-2 at +18, 2-3 at +28 deg) that end on the arcs' centrelines. R3 blends at every inside corner (closing); the 7.5 mm gaps between arcs stay open."""
    g = [LineString(_arc(R, -sp, sp)).buffer(ARC_W / 2, quad_segs=16) for R, sp in zip(ARCS, ARC_SPANS)]
    for i, j, a in TIES:
        g.append(_tie(ARCS[i], ARCS[j], a))
    a = -ARC_ANG
    r0 = (AI + ARM_W / 2) / math.cos(math.radians(a))
    g.append(_taper(r0, ARCS[WEB_END], a, [(0.0, ROOT_W), (1.0, TIE_END_W)]))
    f = unary_union(g).buffer(3.0, quad_segs=16).buffer(-3.0, quad_segs=16)     # R3 blends at every inside corner
    return f if side > 0 else affinity.scale(f, -1, 1, origin=(0, 0))


def gusset(side=1):
    """Walnut gusset over the wave root (added to both walnut yoke layers), out to GUSSET_R, flat end."""
    a = math.radians(-ARC_ANG)
    r0 = AI + 2.0
    g = LineString([(r0 * math.cos(a), r0 * math.sin(a)), (GUSSET_R * math.cos(a), GUSSET_R * math.sin(a))]).buffer(
        GUSSET_W / 2, cap_style=2)
    return g if side > 0 else affinity.scale(g, -1, 1, origin=(0, 0))


def stop_channel():
    """Channel in the amber lamination (both arms) for the 3/32 in stop pin, at STOP_R below the axle, full arm width
    (the pin slides in from outside once the capsule is in)."""
    w = STOP_PIN_D + 0.12
    return unary_union([box(AI - 1, -STOP_R - w / 2, AO + 1, -STOP_R + w / 2),
                        box(-AO - 1, -STOP_R - w / 2, -AI + 1, -STOP_R + w / 2)])


def knob_cap():
    g = C(0, 0, KNOB_CAP_R, 96)
    sc = [C(KNOB_CAP_R * math.cos(2 * math.pi * i / KNOB_SCALLOPS), KNOB_CAP_R * math.sin(2 * math.pi * i /
                                                                                        KNOB_SCALLOPS), SCALLOP_R, 32)
          for i in range(KNOB_SCALLOPS)]
    return smooth(g.difference(unary_union(sc)), 0.3)


# ------------------------------------------------------------------ ON AIR raised letters (round 3)
def on_air(h=LET_CAP):
    """ON AIR as five separate raised amber letters (Outfit Bold caps h; a real R with a leg, a real N), centred.
    No stencil bridges: each letter is one piece, its counters are plain holes."""
    g = G.text("ON AIR", LET_FONT, h, 0.0, 0.0, "center")
    # R1 corner radius on every convex corner (blunts the font's acute feet on the A and the R leg, which the 2 mm
    # opening test flagged at 0.5-0.9 mm2): a real change to the cut outline, strokes (>= 2.2 mm) are unchanged
    n0 = len(G.polys(g))
    g = g.buffer(-1.0, quad_segs=16).buffer(1.0, quad_segs=16)
    assert len(G.polys(g)) == n0 == 5 and sum(len(q.interiors) for q in G.polys(g)) == 3
    b = g.bounds
    return affinity.translate(g, -(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)


# ------------------------------------------------------------------ layout
def slashed_zeros(g, s):
    """Engraved slash through the counter of every '0' (so N0CALL never reads NOCALL). Glyph polygons are matched to
    the non-space characters left to right; on any mismatch the text is returned unchanged."""
    ps = sorted(G.polys(g), key=lambda q: q.bounds[0])
    chars = [c for c in s if not c.isspace()]
    if len(ps) != len(chars):
        return g
    add = []
    for c, q in zip(chars, ps):
        if c != "0" or not q.interiors:
            continue
        hole = Polygon(q.interiors[0])
        b = hole.bounds
        sl = LineString([(b[0] - 1.0, b[1] - 1.5), (b[2] + 1.0, b[3] + 1.5)]).buffer(0.9, cap_style=2)
        add.append(sl.intersection(Polygon(q.exterior)))
    return unary_union([g] + add) if add else g


def text_block(name=None, line2=None):
    name = NAME if name is None else name
    line2 = LINE2 if line2 is None else line2
    n = slashed_zeros(G.text(name, FONT, NAME_CAP, 0.0, 0.0, "center"), name)
    if not line2.strip():
        return n
    l2 = G.text(line2, FONT, LINE_CAP, 0.0, -(LINE_GAP + LINE_CAP), "center")
    return unary_union([n, l2])


def layout():
    blk = text_block()
    b = blk.bounds
    hb = b[3] - b[1]
    # y from the plinth front (0) backward
    t0 = TEXT_MARGIN
    step_f = t0 + hb + TEXT_TO_STEP
    stage_f = step_f + 4.0
    my = stage_f + 5.0 + FOOT[0][0]
    sign_f = stage_f + 5.0
    back = max(my + FOOT[0][0], my + 26.0) + 5.0 + 4.0 + STEP_IN
    py = math.ceil(back / 2.0)
    shift = -py                                   # plinth centred on y = 0
    # x: waves on the left of the mic, sign box on the right of the foot
    wave_r = ARCS[-1] + ARC_W / 2
    mx_rel = wave_r + 6.0                          # from the plinth's left edge
    sx_l = mx_rel + FOOT[0][0] + 5.0              # sign box left edge (from the plinth's left edge)
    width = max(sx_l + SIGN_W + 7.0, mx_rel + wave_r + 6.0)
    px = math.ceil(width / 2.0)
    mx = -px + mx_rel
    sx = -px + sx_l + SIGN_W / 2
    txt = affinity.translate(blk, -(b[0] + b[2]) / 2, (shift + t0) - b[1])
    return dict(px=px, py=py, mx=mx, my=my + shift, sx=sx, sign_f=sign_f + shift, step_f=step_f + shift,
                stage_f=stage_f + shift, txt=txt, text_top=shift + t0 + hb)


# ------------------------------------------------------------------ build
def build():
    L = layout()
    px, py, mx, my = L["px"], L["py"], L["mx"], L["my"]
    parts, comps, info = [], [], {}
    Z_MS = T[PL_ST]
    Z_ST = Z_MS + T[M3]
    ZS = Z_ST                                       # top of the maple step (no third tier: Step-0 trim)
    # ---------------- stand: stepped foot, brass post, hub
    z = ZS
    for k, (r, st, hole) in enumerate(FOOT):
        g = C(mx, my, r)
        if hole:
            g = g.difference(C(mx, my, TUBE_OD / 2 + 0.1, 64))
        parts.append(Part(f"foot_{k + 1}", st, g, poses=[flat(z)],
                          note=f"Stand foot disc {k + 1} ({'maple' if st.startswith('maple') else 'walnut'}), r {r:.0f}"
                               + (", 1/2 in post hole" if hole else ", solid: the post seats on it") + "."))
        z += T[st]
    z_post0 = ZS + T[FOOT[0][1]]
    z_foot_top = z
    z_hb = z_foot_top + POST_EXP
    mort = box(mx - (STEM_W + SC) / 2, my - (YOKE_T + SC) / 2, mx + (STEM_W + SC) / 2, my + (YOKE_T + SC) / 2)
    hub = [("hub_1", W6, C(mx, my, HUB_R).difference(C(mx, my, TUBE_OD / 2 + 0.1, 64)), "post socket"),
           ("hub_2", M3, C(mx, my, HUB_R), "solid stop between the post and the yoke tab"),
           ("hub_3", W6, C(mx, my, HUB_R).difference(mort), "mortise for the yoke's stem tab")]
    zh = z_hb
    for nm, st, g, why in hub:
        parts.append(Part(nm, st, g, poses=[flat(zh)], note=f"Stand hub disc ({why})."))
        zh += T[st]
    z_ht = zh
    post_len = (z_hb + T[W6]) - z_post0
    comps.append(Component("brass_post_tube", "cyl", (TUBE_OD / 2, post_len), "brass",
                           [Pose((mx, my, z_post0), (0.0, 0.0, 0.0))],
                           note=f"1/2 in polished brass tube, {post_len:.0f} mm: the stand post (metal-look)."))
    # ---------------- yoke (walnut / amber / walnut) and waves
    ys, v_bot, v_tab = yoke_shape()
    zc = z_ht - T[W6] - v_tab                      # the tab's bottom sits on hub_2 (top of hub_2 = z_ht - 6.4)
    info["pivot"] = (round(mx, 1), round(my, 1), round(zc, 1))
    h = YOKE_T / 2
    holes = unary_union([C(-(AI + ARM_W / 2), 0, AXLE_D / 2 + 0.1, 48), C(AI + ARM_W / 2, 0, AXLE_D / 2 + 0.1, 48)])
    yw = unary_union([ys, gusset(1), gusset(-1)]).buffer(3.0, quad_segs=16).buffer(-3.0, quad_segs=16)
    yw = yw.difference(holes)
    parts.append(Part("yoke_front", W3, yw, poses=[xz(mx, my - 1.5, zc)],
                      note="Walnut yoke, front lamination (U + stem tab + gussets over the wave roots); 3.33 mm pivot "
                           "holes: the axles TURN here."))
    amber = unary_union([ys, fan(1), fan(-1)])
    holes_am = unary_union([C(-(AI + ARM_W / 2), 0, KEY_HOLE_D / 2, 48), C(AI + ARM_W / 2, 0, KEY_HOLE_D / 2, 48)])
    amber = amber.difference(unary_union([holes_am, stop_channel()]))
    # the full-width stop-pin channel cuts each arm's amber above it free: two small "keys" (pivot hole) glued in
    # the walnut sandwich; listed as their own part so the DXF and the piece count are honest
    aps = sorted(G.polys(amber), key=lambda q: -q.area)
    amber, keys = aps[0], unary_union(aps[1:])
    assert len(aps) == 3, len(aps)
    parts.append(Part("yoke_amber_keys", AM, keys, poses=[xz(mx, my + 1.5, zc)],
                      note=f"Amber arm-top keys (2 pieces) above the stop-pin channels; pivot holes opened to "
                           f"{KEY_HOLE_D} mm so the axle never bears on acrylic (the walnut carries it); glued "
                           f"between the walnut yoke layers."))
    parts.append(Part("yoke_waves_amber", AM, amber, poses=[xz(mx, my + 1.5, zc)],
                      note="Amber cast acrylic: the yoke's middle lamination; three concentric sound-wave arcs each "
                           "side grow out of it (held between the walnut laminations). Never engraved."))
    parts.append(Part("yoke_back", W3, yw, poses=[xz(mx, my + h, zc)],
                      note="Walnut yoke, back lamination (with gussets)."))
    info["stop_angles"] = stop_angles()
    assert abs(info["stop_angles"][0] - TILT_RANGE[0]) < 0.3 and abs(info["stop_angles"][1] - TILT_RANGE[1]) < 0.3, \
        info["stop_angles"]
    assert TILT_RANGE[0] <= TILT <= TILT_RANGE[1]
    info["yoke"] = dict(v_bot=round(v_bot, 1), v_tab=round(v_tab, 1))
    # ---------------- capsule
    th = math.radians(TILT)
    n = (0.0, -math.cos(th), math.sin(th))
    rot = (90.0 - TILT, 0.0, 0.0)
    gr, nslots = grille()
    o = capsule_outline()
    shapes = {"cap_centre": capsule_centre(), "cap_grille": gr, "cap_trim_ring": trim_ring(),
              "cap_back_out": o,
              "cap_back_in": o.difference(unary_union([pin_holes(), stop_groove()])),
              "cap_core_1": o.difference(pin_holes())}         # pins (12.8 mm) align back-in, centre, core 1
    notes = {"cap_back_out": "Walnut capsule back (outer); its inner face is the +25 deg tilt stop.",
             "cap_back_in": "Walnut capsule back (inner), with the stop-pin groove notches.",
             "cap_centre": "Solid-maple centre lamination (pale pinstripe round the capsule) with the two axle "
                           "channels.",
             "cap_core_1": "Walnut capsule core; its back face is the -3 deg tilt stop.",
             "cap_core_2": "Walnut capsule core (behind the grille: the slots read dark).",
             "cap_grille": f"Solid-maple front grille, {nslots} horizontal slots ({SLOT_H} mm, bridges {SLOT_BR} mm) "
                           f"in two fields over the walnut core. GRAIN HORIZONTAL (along the slots).",
             "cap_trim_ring": "Gold-mirror acrylic trim ring with centre band (acrylic side out, coating glued "
                              "down onto the grille)."}
    for nm, st, s0 in CAPSULE:
        g = shapes.get(nm, capsule_outline())
        loc = (mx + n[0] * s0, my + n[1] * s0, zc + n[2] * s0)
        parts.append(Part(nm, st, g, poses=[Pose(loc, rot)], note=notes[nm]))
    info["slots"] = nslots
    # axles: 1/8 in brass tube, from the knob cap into the capsule channel
    xk0 = AO + FELT_T                               # knob sleeve start (a felt washer between it and the arm)
    ax_len = (xk0 + SLEEVE_L + T[W6] - AXLE_RECESS) - (CW / 2 - AXLE_IN + 0.5)
    for sgn in (1, -1):
        x_in = CW / 2 - AXLE_IN + 0.5
        x0 = mx + (x_in if sgn > 0 else -(x_in + ax_len))
        comps.append(Component(f"brass_axle_{'r' if sgn > 0 else 'l'}", "cyl", (AXLE_D / 2, ax_len), "brass",
                               [yz(x0, my, zc)], note=f"1/8 in brass tube {ax_len:.0f} mm: pivot axle, glued into "
                                                      f"the capsule only; turns in the yoke; the knob pushes on."))
        xp0 = mx + (AI - ARM_GAP - 2.5 if sgn > 0 else -(AO))
        comps.append(Component(f"brass_stop_pin_{'r' if sgn > 0 else 'l'}", "cyl", (STOP_PIN_D / 2, ARM_W + ARM_GAP +
                                                                                     2.5), "brass",
                               [Pose((xp0, my, zc - STOP_R), (0.0, 90.0, 0.0))],
                               note="3/32 in brass rod 15 mm: tilt-stop pin (amber-layer channel -> capsule groove)."))
        xs0 = mx + (xk0 if sgn > 0 else -(xk0 + SLEEVE_L))
        comps.append(Component(f"brass_knob_sleeve_{'r' if sgn > 0 else 'l'}", "cyl", (SLEEVE_OD / 2, SLEEVE_L),
                               "brass", [yz(xs0, my, zc)], note="1/2 in brass tube sleeve 7 mm: the knob body."))
    xc0 = xk0 + SLEEVE_L
    parts.append(Part("knob_cap", W6, knob_cap().difference(C(0, 0, KNOB_HOLE_D / 2, 32)),
                      poses=[yz(mx + xc0, my, zc), yz(mx - xc0 - T[W6], my, zc)],
                      note=f"Walnut knurled knob cap, r {KNOB_CAP_R} mm, {KNOB_SCALLOPS} scallops; brass sleeve epoxied to "
                           f"its inner face. NOT glued to the axle: a {KNOB_HOLE_D} mm DXF hole (kerf opens it to "
                           f"~3.15 mm) is a push-on friction fit on the 3.175 mm axle, so the felt preload can be "
                           f"reset; the axle end sits {AXLE_RECESS} mm inside the outer face."))
    info["knob_out"] = round(xc0 + T[W6], 1)
    # ---------------- ON AIR sign box
    sx, sf = L["sx"], L["sign_f"]
    plate = rrect(-SIGN_W / 2, -6.0, SIGN_W / 2, SIGN_H, 4.0)
    lets = affinity.translate(on_air(), 0, SIGN_H / 2)
    la = math.radians(SIGN_LEAN)
    ns_ = (0.0, -math.cos(la), math.sin(la))     # face normal (leaning back)
    srot = (90.0 - SIGN_LEAN, 0.0, 0.0)
    s0 = -T[SIGN_ST]                             # the plate spans s in [-6.4, 0]; s = 0 is its face
    vb = -s0 * math.tan(la)                      # bottom cut flat on the base (the back edge touches)
    g = plate.intersection(box(-SIGN_W, vb, SIGN_W, SIGN_H + 1))
    parts.append(Part("sign_plate", SIGN_ST, g, poses=[Pose((sx, sf + ns_[1] * s0, ZS + ns_[2] * s0), srot)],
                      note=f"Solid-walnut ON AIR sign plate {SIGN_W:.0f} x {SIGN_H:.0f}, leaning back {SIGN_LEAN:.0f} "
                           f"deg (bottom cut flat to the base)."))
    parts.append(Part("sign_letters", AM, lets, poses=[Pose((sx, sf, ZS), srot)],
                      note=f"ON AIR: five raised amber cast-acrylic letters ({LET_CAP} mm caps, Outfit Bold), glued "
                           f"onto the walnut plate face with the paper placement card. Never engraved."))
    info["sign_depth"] = round(T[SIGN_ST] * math.cos(la) + 3.0, 1)
    info["letters"] = lets
    # ---------------- base
    plinth = rrect(-px, -py, px, py, 10.0)
    stage = unary_union([C(mx, my, FOOT[0][0] + 5.0),
                         box(sx - SIGN_W / 2 - 5, sf - 5, sx + SIGN_W / 2 + 5, sf + info["sign_depth"] + 5)])
    stage = smooth(stage.convex_hull, 4.0).intersection(rrect(-px + 2 * STEP_IN, L["step_f"] + STEP_IN,
                                                              px - 2 * STEP_IN, py - 2 * STEP_IN, 6.0))
    step = stage.buffer(STEP_IN, quad_segs=16)          # maple top tier: the stand and the sign stand on it
    txt = L["txt"]
    parts += [
        Part("base_plinth", PL_ST, plinth, engrave=txt, poses=[flat(0.0)],
             note=f"Walnut plinth {2 * px:.0f} x {2 * py:.0f}: '{NAME}' ({NAME_CAP} mm caps) / '{LINE2}' "
                  f"({LINE_CAP} mm caps), Fraunces Medium, engraved dark on its front ledge."),
        Part("base_step", M3, step, poses=[flat(Z_MS)],
             note="Shaped maple top tier behind the text, under the stand and the sign."),
    ]
    tb = txt.bounds
    info["text"] = {"base_plinth": txt}
    info["text_margins"] = dict(front=round(tb[1] + py, 1), sides=round(tb[0] + px, 1),
                                to_step=round(L["step_f"] - tb[3], 1), to_foot=round(my - FOOT[0][0] - tb[3], 1))
    wr = ARCS[-1] + ARC_W / 2
    info["layout"] = dict(px=px, py=py, mic=(round(mx, 1), round(my, 1)), sign=(round(sx, 1), round(sf, 1)),
                          pivot_z=round(zc, 1), waves_x=(round(mx - wr, 1), round(mx + wr, 1)),
                          cap_top=round(zc + (CH / 2) * math.cos(th) + S_FRONT * math.sin(th), 1),
                          waves_top=round(zc + wr * math.sin(math.radians(ARC_SPANS[-1])), 1),
                          waves_bottom=round(zc - wr * math.sin(math.radians(ARC_SPANS[-1])), 1),
                          stage_top=ZS, foot_top=round(z_foot_top, 1), hub=(round(z_hb, 1), round(z_ht, 1)))
    # clearances
    sil = sweep_silhouette()
    yb_only = ys.difference(unary_union([C(-(AI + ARM_W / 2), 0, ARM_W, 48), C(AI + ARM_W / 2, 0, ARM_W, 48)]))
    info["clear_capsule_yoke"] = round(sil.distance(yb_only), 2)
    info["clear_capsule_arm"] = round(sil.distance(ys), 2)
    kp = Point(info["knob_out"], KNOB_CAP_R)
    info["clear_knob_wave"] = round((ARCS[0] - ARC_W / 2) - math.hypot(kp.x, kp.y), 2)
    info["clear_capsule_U"] = round(sil.distance(ys.intersection(box(-500, -500, 500, -40))), 2)
    info["clear_gusset_wave"] = round(gusset(1).distance(LineString(_arc(ARCS[0], -ARC_SPANS[0] + 2, ARC_SPANS[0]))
                                                         .buffer(ARC_W / 2)), 2)
    info["clear_gusset_knob"] = round(unary_union([gusset(1)]).distance(box(AO, -KNOB_CAP_R, AO + 20, KNOB_CAP_R)), 2)
    info["root_min_width"] = ROOT_W
    return parts, comps, info


# ------------------------------------------------------------------ costing extras (runtime only)
EXTRAS_COST = 10.75
EXTRAS = (EXTRAS_COST, "BRASS (hobby-metal supplier, bought by the 10-pack, separate from the cutting order): 1/2 in "
                       "tube 12 in (post 57 mm + 2 knob sleeves; ~$2.00), 1/8 in tube 12 in (2 axles + 2 alignment "
                       "pins 12 mm; ~$0.70), 3/32 in rod (2 stop pins 15 mm; ~$0.20), brass shipping share (~$0.50); "
                       "2 felt washers 1/2 in + 1 spare felt shim washer (~$0.30); knob-fit QA coupon share (one walnut "
                       "coupon per cutting batch, ~$0.05/unit); wood glue + acrylic-safe CA + 5-min epoxy sachets (~$1.40), "
                       "4 felt pads (~$0.40), 280 x 200 x 120 box + foam insert (~$4.30), card + tilt guide + letter placement card (~$0.40), "
                       "misc (~$0.50) (ESTIMATE, quote pending)")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def text_lines():
    return [(NAME, NAME_CAP), (LINE2, LINE_CAP)]


# ------------------------------------------------------------------ per-order personalisation (personalize.py hook)
NAME_MAX, LINE2_MAX = 16, 22


def personalize(fields, outdir):
    """personalize.py hook. Re-engraves the walnut plinth with the order's name / callsign (12.5 mm caps, never shrunk,
    slashed zeros) and second line (9.5 mm caps) in the SAME text box as the sample (the plinth and every other part
    are the standard files). GUARDRAIL: any callsign-shaped string, network / platform / club / station word or a
    non-generic second line raises -> personalize.py files the order under NEEDS_REVIEW with the reason (never
    rejected, never auto-accepted)."""
    name = (fields.get("name") or "").strip().upper()
    line2 = (fields.get("line2") or "").strip().upper()
    for v, fld in ((name, "name"), (line2, "line")):
        why = deny_hit(v, fld)
        if why:
            raise ValueError(f"NEEDS_REVIEW (guardrail): {fld} {v!r}: {why}")
    L = layout()
    std = L["txt"].bounds
    blk = text_block(name, line2)
    b = blk.bounds
    txt = affinity.translate(blk, -(b[0] + b[2]) / 2, std[3] - b[3])       # same top line as the sample text
    px, py = L["px"], L["py"]
    tb = txt.bounds
    parts, _, info = build()
    step = next(q for q in parts if q.name == "base_step").shape
    plinth = next(q for q in parts if q.name == "base_plinth")
    layout_ok = (tb[0] >= -px + TEXT_MARGIN - 1e-6 and tb[2] <= px - TEXT_MARGIN + 1e-6
                 and tb[1] >= -py + 5.0 and txt.distance(step) >= 4.0)
    part = Part("base_plinth", PL_ST, plinth.shape, engrave=txt, poses=plinth.poses, note=plinth.note)
    return {"parts": [part], "files": [], "checks": {"layout": bool(layout_ok), "guardrail": True},
            "caps": {"name": NAME_CAP, "line2": LINE_CAP if line2 else None},
            "info": {"text_bounds": [round(v, 1) for v in tb], "to_step": round(txt.distance(step), 1)}}


def fit_coupon():
    """Knob-fit QA coupon (fabrication only, NOT a product part, never shipped): walnut 6.4 mm, 36 x 14, three holes
    drawn at 2.90 / 3.00 / 3.10 mm left to right (the chamfered corner marks the 2.90 end). Cut once per batch with
    the knob caps; the 3.00 hole is the production size."""
    g = rrect(-18, -7, 18, 7, 2.0).difference(Polygon([(-19, 8), (-13, 8), (-19, 2)]))
    for x, d in ((-10.0, 2.90), (0.0, 3.00), (10.0, 3.10)):
        g = g.difference(C(x, 0, d / 2, 32))
    return g


ASSEMBLY = [
    "Peel the masking. Sort: base (2), stand (3 foot discs, 3 hub discs, brass post), yoke (walnut, amber waves, "
    "walnut + 2 amber keys), capsule (7 laminations + 2 alignment pins), knobs (2 caps, 2 brass sleeves, 2 felt washers), "
    "2 brass axles, 2 brass stop pins, sign plate + 5 amber letters + paper placement card.",
    "Base: glue the shaped maple tier on the walnut plinth behind the engraved text; clamp 20 min.",
    "Stand: glue foot discs 1-3 (largest first), epoxy the brass post into the hole down onto disc 1; glue hub 1 over "
    "the post top, then hub 2 (solid) and hub 3 (mortise).",
    "Yoke: glue the amber wave lamination and the 2 amber keys between the two walnut yokes (gussets over the wave roots), pivot holes "
    "lined up with a spare axle as a pin; keep glue out of the pivot holes and the stop-pin channels.",
    "Capsule: push the 2 alignment pins into back-in, centre and core 1 and stack all 7 in order (back out, back in, maple "
    "centre, core 1, core 2, grille - grain horizontal - and the gold trim ring acrylic side out); clamp 20 min.",
    "Push the yoke's stem tab into the hub mortise (glue). Set the capsule between the arms; slide each brass stop pin "
    "in through the arm's outer edge into the capsule's side groove (a drop of CA at the outer end only).",
    "Knobs: epoxy each brass sleeve to the inner face of its scalloped walnut cap.",
    "Axles: push each axle through the arm into the capsule channel (CA in the CAPSULE only; it turns in the yoke), "
    "thread a felt washer on, then PUSH the knob onto the axle end (no glue) until the felt is squeezed to about "
    "two-thirds of its thickness: the capsule now holds any angle from about -3 to +25 deg. If it ever droops, push "
    "the knobs a little further on (up to 1.5 mm of travel).",
    "Sign: lay the paper card on the walnut plate (flat-cut bottom to its baseline), glue the five amber letters "
    "through the card's windows with acrylic-safe CA, lift the card; glue the plate on the maple tier, leaning back. "
    "Felt pads under the plinth.",
]
WORKSHOP_MIN = 7       # fabricator: pick, check, pack (cut parts ship flat) + 1 min knob-fit check per order
CUSTOMER_MIN = 62      # customer assembly (9 steps; two 20 min clamps run in parallel; +4 min placing 5 letters)


@product
def on_air_mic_sculpture():
    parts, comps, info = build()
    n_pieces = sum(len(G.polys(p.shape)) * len(p.poses) for p in parts)
    lay = info["layout"]
    summary = (f"On Air microphone sculpture: a big retro studio microphone on a brass-post desk stand, its pill "
               f"capsule laminated in solid walnut with a maple pinstripe, a slotted maple grille and a gold-mirror "
               f"trim ring, tilted up in a walnut yoke with brass-tube knurled knobs; three amber acrylic sound-wave "
               f"arcs radiate each side; a walnut ON AIR sign box leans on the base; stepped walnut / maple "
               f"base engraved with the name or callsign. About {2 * lay['px']:.0f} x {2 * lay['py']:.0f} mm base, "
               f"{lay['cap_top']:.0f} mm tall.")
    return Product(
        SLUG, "On Air Mic Sculpture", PRICE, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["1 x 1/2 in polished brass tube (stand post + 2 knob sleeves)",
                  "1/8 in brass tube: 2 axles + 2 capsule alignment pins", "2 x 3/32 in brass rod tilt-stop pins",
                  "2 x 1/2 in felt friction washers (push-on knobs: preload resettable)",
                  "Wood glue 10 ml + acrylic-safe CA 3 g + 5-minute epoxy 2 g; 4 felt pads"],
        assembly=ASSEMBLY,
        sample_text=f"{NAME} / {LINE2} (walnut plinth ledge)",
        personalization=("Name, callsign or show: 12.5 mm caps, Fraunces Medium, never shrunk; too long -> "
                         "NEEDS_REVIEW. Second line 9.5 mm caps, default 'SINCE 2014'. Callsigns, network, "
                         "platform and club names go to NEEDS_REVIEW (never rejected, never auto-accepted). No logos."),
        process_notes=PROCESS_NOTES.format(nparts=len(parts), npieces=n_pieces, price=PRICE))


PROCESS_NOTES = """{nparts} distinct parts, {npieces} pieces. **QUOTE PENDING (rule 42):** ${price} is a costed estimate on ESTIMATE
rates (solid walnut / maple and amber acrylic set at runtime, quote pending); the card carries the same flag.

**Fonts (bundled, no download):** Fraunces Medium (opsz 9) for the plinth engraving; **Outfit Bold** for the raised ON
AIR letters. Both SIL Open Font License 1.1 (`08_Tools/keepsake_gen/fonts/OFL-Fraunces.txt`, `OFL-Outfit.txt`).

**Fulfilment**
1. Orders: `python 08_Tools/keepsake_gen/personalize.py --csv orders.csv` (fields `name`, `line2`). Only the walnut
   plinth (`base_plinth`) is re-engraved; every other file is the standard one. Callsigns, network / platform /
   club / station words and non-generic second lines go to `NEEDS_REVIEW.csv` (guardrail): a person checks the
   callsign is the buyer's own licence and that no mark or logo name is used, then re-runs the order.
2. Cutting: ONE Ponoko order per batch (solid walnut 3.2 + 6.4, solid maple 3.2, amber cast acrylic 3, gold mirror
   acrylic 3). Maple grille: grain HORIZONTAL (along the slots). Brass tube / rod from the hobby-metal supplier.
3. **Knob-fit QA (every batch):** cut `on-air-mic-sculpture__QA_knob_fit_coupon.dxf` (walnut 6.4) with the batch. Push
   a 1/8 in brass axle offcut into its 3.00 mm hole: it must need a firm thumb push and hold the coupon hanging
   from it. Then spot-check one knob cap per order the same way at packing (1 min).
   - If the 3.00 hole is LOOSE (the axle slides, the coupon drops): ship the spare felt shim washer as a second
     washer under each knob (more preload), and add a card note: one drop of thin CA on the knob cap's inner face
     round the hole, wiped, cured 10 min, before pushing on.
   - If even the 2.90 hole is loose, or the 3.10 hole is too tight to push by hand: kerf is out of range; hold
     the batch and re-quote.
4. Felt preload: knobs pushed on until the 1 mm felt is about two-thirds thick. Felt creeps: the card tells the
   customer to push the knobs a little further on if the capsule droops (1.5 mm of travel); the brass stop pins
   keep it inside -3 / +25 deg.
5. Pack: the sign letters and the paper placement card in one bag; brass, felt and pins in another.
"""


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(len(p.poses) for p in parts), "pieces")
    for p in parts:
        b = p.shape.bounds
        print(f"  {p.name:18} {p.material:16} x{len(p.poses)} {b[2] - b[0]:6.1f} x {b[3] - b[1]:6.1f}  "
              f"web/openings/necks {min_web(p.shape)}  pieces {len(G.polys(p.shape))}")
    for k in ("layout", "text_margins", "pivot", "yoke", "slots", "knob_out", "sign_depth", "clear_capsule_yoke",
              "clear_capsule_arm", "clear_knob_wave", "clear_capsule_U", "stop_angles", "clear_gusset_wave",
              "clear_gusset_knob"):
        print(k, info[k])
    import json
    out = os.path.join(ROOT, "05_3D_Models", SLUG, f"{SLUG}.pivot.json")
    assert os.path.normcase(os.path.abspath(out)).startswith(_KROOT + os.sep)
    if os.path.isdir(os.path.dirname(out)):
        json.dump({"pivot_mm": info["pivot"], "tilt": TILT, "tilt_range": TILT_RANGE,
                   "moving_prefixes": ["cap_", "knob_", "brass_axle", "brass_knob_sleeve"]},
                  open(out, "w", encoding="utf-8"))
    print("OPENING TEST (2 mm, finished outlines; every lost component listed):")
    for p in parts:
        L = opening_test(p.shape)
        feats = [x for x in L if not (x[0] <= 0.25 and x[1] <= 0.35)]
        print(f"  {p.name:18} lost components {len(L):3}  (90-deg corner tips {len(L) - len(feats)}), "
              f"FEATURES {feats if feats else 'none'}")
    print("letters web", min_web(info["letters"]), "letter pieces", len(G.polys(info["letters"])))
    import r12_corp as RC
    qdir = os.path.join(ROOT, "06_Production_Files", SLUG)
    assert os.path.normcase(os.path.abspath(qdir)).startswith(_KROOT + os.sep)
    if os.path.isdir(qdir):
        cp = Part("QA_knob_fit_coupon", W6, fit_coupon(), poses=[flat(0.0)],
                  note="Knob-fit QA coupon (fabrication only, never shipped).")
        RC.write_part_files(cp, qdir, f"{SLUG}__QA_knob_fit_coupon",
                            f"{SLUG} - QA knob-fit coupon (2.90 / 3.00 / 3.10 mm holes) - fabrication only")
        print("QA coupon written; web", min_web(cp.shape), "opening", [x for x in opening_test(cp.shape)
                                                                       if not (x[0] <= 0.25 and x[1] <= 0.35)])
