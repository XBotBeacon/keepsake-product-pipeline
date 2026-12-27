"""lighthouse-tower-sculpture (anchor-class rebuild, REBUILD_PLAN family 11 "Workplace and civic", effort S).

A NEW kit. The 4/5 lantern kit kit_lighthouse_relighting_fresnel_lantern_b.py was READ and its lantern idea (posts
round a lens stack on a brass rod, a stepped cap, a gallery rail) re-drawn here at tower scale; nothing is imported
from it and none of its files or outputs are touched.

"The lighthouse lantern (4/5) on a striped tower over acrylic waves."  (round 3)
  * HERO: a free-standing round lighthouse tower of 17 stacked SOLID-hardwood discs (6.4 mm), tapering r 22 -> 15.5,
    in six UNEQUAL bands (4/3/3/2/3/2 discs, maple / walnut, colour from the wood itself, no paint), the top walnut
    disc a corbel flare under the gallery. A recessed walnut door and two recessed walnut windows sit in notches in
    the maple bands. Disc edges are sanded in the workshop (no laser char on the tower face).
  * LANTERN (it turns): a fixed walnut gallery deck with six tabbed gold-mirror balusters and a brass-look rail ring;
    above it a walnut rotor ring turns on a brass tube (0.3 mm clearance, 6.4 mm walnut at both bearings) carrying
    six outward-facing gold-mirror mullions round an amber cast-acrylic lens stack, the amber beam, a walnut cornice
    and a stepped gold-mirror cap; the brass ball finial on the fixed rod holds it down. Turn the beam by hand.
  * ELEMENT: an amber beam (one tapering fan, 16 mm neck to 40 mm, two closed inner slits reading as rays) over three
    full-width transparent-blue cast-acrylic wave rows (front, mid, back) with low open curls and one low crown splash;
    the mid row dips to a 7 mm band in front of a walnut rock island of two stepped craggy layers, trimmed to the
    ledges that show (round 3).
  * BASE: stepped walnut plinth + maple top; a small leaning walnut nameplate (112 x 30) carries the name at 11 mm
    caps and a second line at 9.5 mm caps, engraved dark (Fraunces Medium). No engraving on coloured acrylic.

GUARDRAIL: no real lighthouse's silhouette or daymark, no agency seals or logos (coast guard, parks, lighthouse
services), no trademarks. A real lighthouse / agency / organisation name typed by the customer FLAGS the order
(NEEDS_REVIEW): deny_hit() below. It is never rejected and never auto-accepted.

WORLD: X right, Y back (viewer at -Y), Z up, mm. Desk at z = 0.
"""
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon, box  # noqa: E402
from shapely.ops import polylabel, unary_union  # noqa: E402

import costing  # noqa: E402  (READ ONLY: runtime rates below live in this process only)
import geom as G  # noqa: E402
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402
from award_plaque_common import min_gap, min_stroke  # noqa: E402

SLUG = "lighthouse-tower-sculpture"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
_KROOT = os.path.normcase(os.path.abspath(ROOT))
for _d in (os.path.join(ROOT, "05_3D_Models", SLUG), os.path.join(ROOT, "06_Production_Files", SLUG)):
    assert os.path.normcase(os.path.abspath(_d)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"
CL = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
_COL = ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm, as the anchor peers; set at runtime)",
        "ponoko")
for key, label in [
        ("acrylic_blue_transparent_3", "Cast acrylic, transparent blue 3 mm (Ponoko stock transparent blue; "
                                       "confirm the shade at order)"),
        ("acrylic_amber_3", "Cast acrylic, amber transparent 3 mm (Ponoko stock colour, through-tinted)")]:
    MATERIALS.setdefault(key, dict(t=3.0, label=label, render="acrylic_clear", laser=True))
    costing.RATES.setdefault(key, _COL)
# solid hardwood wherever an edge shows (ply would show pale core plies on every cut edge: gate line 2)
for key, t, label, rate in [
        ("walnut_solid_6", 6.4, 'Solid black walnut 1/4" (6.4 mm), S2S, not ply', (14.0, 0.25, "walnut ply $10 + 40 %")),
        ("maple_solid_6", 6.4, 'Solid hard maple 1/4" (6.4 mm), S2S, not ply', (14.0, 0.25, "maple ply $10 + 40 %"))]:
    MATERIALS.setdefault(key, dict(t=t, label=label, render=key.split("_")[0], laser=True))
    costing.RATES.setdefault(key, ("Pololu", rate[0], rate[1], f"ESTIMATE (solid hardwood: {rate[2]}; set at runtime)",
                                   "estimate"))
W6, M6, CB, AM, GM = "walnut_solid_6", "maple_solid_6", "acrylic_blue_transparent_3", "acrylic_amber_3", "acrylic_gold_3"
T6, TA = 6.4, 3.0

# ------------------------------------------------------------------ personalization (defaults = generic sample order)
NAME = "NORA HALE"
LINE2 = "RELIT \u00b7 2026"
NAME_CAP, LINE_CAP = 11.0, 9.5            # rule 14: every line >= 9.5 mm caps; the name leads (round-2: 11 mm)
FONT = "fraunces_medium"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
TRACK = 0.1
MIN_SCALE = 0.85                          # horizontal condensing floor for long names
CROTCH_R = 0.35
MIN_STEM, MIN_HAIR, MIN_GAP = 1.7, 0.5, 0.7
PRICE = 239                               # lighthouse_tower_sculpture_cost.py: lowest whole $ with >= 52 % at batch 10

# GUARDRAIL: real lighthouse / agency / organisation names FLAG the order (NEEDS_REVIEW), never reject.
FLAG_PATTERNS = [r"\bLIGHTHOUSE\b", r"\bLIGHT ?STATION\b", r"\bLIGHTSHIP\b", r"\b[A-Z]+ (HEAD|POINT|ISLAND|ROCK|"
                 r"REEF|HARBOR|HARBOUR|BAY|CAPE|SHOAL|LEDGE|BAR) LIGHT\b", r"\bCAPE [A-Z]+\b", r"\b[A-Z]+ LIGHT\b",
                 r"\bCOAST ?GUARD\b", r"\bUSCG\b", r"\bNOAA\b", r"\bNATIONAL PARK", r"\bNPS\b", r"\bSTATE PARK",
                 r"\bPARKS? (SERVICE|DEPARTMENT|DEPT|BOARD|AUTHORITY|CANADA)\b", r"\bTRINITY HOUSE\b", r"\bLIGHTHOUSE (BOARD|SERVICE|SOCIETY)\b", r"\bNAVY\b",
                 r"\bDEPARTMENT\b", r"\bDEPT\b", r"\bAUTHORITY\b", r"\bSOCIETY\b", r"\bASSOCIATION\b", r"\bFOUNDATION\b",
                 r"\bPRESERVATION\b", r"\bHISTORICAL\b", r"\bMUSEUM\b", r"\bINC\b", r"\bLLC\b", r"\bLTD\b", r"\bCORP",
                 r"\bCOMPANY\b", r"\bCLUB\b", r"\bUNIVERSITY\b", r"\bCOLLEGE\b", r"\bACADEMY\b", r"\bSEAL\b",
                 r"\bCREST\b", r"\bOFFICIAL\b"]
FLAG_CHARS = "\u00ae\u2122\u00a9"          # (R) (TM) (C) marks always flag


def deny_hit(text, field=None):
    """The pattern a customer string hits (-> NEEDS_REVIEW), or None."""
    raw = text or ""
    if any(c in raw for c in FLAG_CHARS):
        return "trademark mark"
    t = re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ]+", " ", raw.upper())).strip()
    if not t:
        return None
    for p in FLAG_PATTERNS:
        if re.search(p, t):
            return p.replace("\\b", "")
    return None


# ------------------------------------------------------------------ helpers
def smooth(g, r=0.8):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def largest(g):
    ps = G.polys(g)
    return max(ps, key=lambda p: p.area) if ps else g


def disc(r, hole_r=None, res=96):
    g = Point(0, 0).buffer(r, quad_segs=max(8, res // 4))
    if hole_r:
        g = g.difference(Point(0, 0).buffer(hole_r, quad_segs=12))
    return g


def rot(g, deg):
    return affinity.rotate(g, deg, origin=(0, 0))


def vpose(psi_deg, x, y, z):
    """Vertical part: local x runs along direction psi (deg from +X), local y is world Z,
    thickness runs along (sin psi, -cos psi)."""
    return Pose((x, y, z), (90.0, 0.0, psi_deg))


def radial_pose(phi_deg, t, z, cx, cy):
    a = math.radians(phi_deg)
    return vpose(phi_deg, cx - t / 2 * math.sin(a), cy + t / 2 * math.cos(a), z)


def radial_slot(phi_deg, r0, r1, t):
    m = box(r0 - CL / 2, -(t + CL) / 2, r1 + CL / 2, (t + CL) / 2)
    return rot(m, phi_deg)


def min_web(shape, w=2.0):
    """Buildability (gate 3): (necks, slots). necks = pieces that split or vanish when eroded by w/2 (a web narrower
    than w); slots = holes that close when dilated by w/2 (an opening narrower than w)."""
    e = shape.buffer(-w / 2, quad_segs=8)                # exact w/2: no slack (house rule, round 3)
    necks = len(G.polys(e)) - len(G.polys(shape))
    holes = sum(len(q.interiors) for q in G.polys(shape))
    d = shape.buffer(w / 2, quad_segs=8)
    slots = holes - sum(len(q.interiors) for q in G.polys(d))
    return necks, slots


def opening_test(shape, w=2.0, corner_r=0.2):
    """2 mm OPENING test on a finished cut outline (round 3 house rule). Material: opening = erode w/2 then dilate w/2;
    every removed piece whose inscribed radius exceeds corner_r is a web / spike narrower than w. Gaps: closing =
    dilate w/2 then erode w/2; every added piece whose inscribed radius exceeds corner_r is a slot / notch / gap
    narrower than w. corner_r 0.2 mm only separates the sliver a plain 90 deg corner loses or gains (0.17 mm); any
    corner sharper than about 80 deg is reported. Returns (thin_material [(r_ins, x, y)], narrow_gaps [...])."""
    def pieces(g):
        out = []
        for q in G.polys(g):
            if q.area < 1e-4:
                continue
            c = polylabel(q, tolerance=0.01)
            r = min([q.exterior.distance(c)] + [LinearRing_(h).distance(c) for h in q.interiors])
            if r > corner_r:
                out.append((round(2 * r, 2), round(c.x, 1), round(c.y, 1)))
        return out
    opened = shape.buffer(-w / 2, quad_segs=16).buffer(w / 2, quad_segs=16)
    closed = shape.buffer(w / 2, quad_segs=16).buffer(-w / 2, quad_segs=16)
    return pieces(shape.difference(opened)), pieces(closed.difference(shape))


def LinearRing_(h):
    from shapely.geometry import LinearRing
    return LinearRing(h.coords)


# ------------------------------------------------------------------ layout (z) and plan (x, y)
ROD_R = 3.3 / 2                           # 3 mm brass rod, slip holes
TUBE_OD = 6.0                             # brass axle tube 6 OD x 3.2 bore, glued in the deck (fixed)
TUBE_RUN = (TUBE_OD + 0.3) / 2            # rotor / cornice / lens bore: 0.3 mm running clearance on the tube
TUBE_FIX = (TUBE_OD + 0.1) / 2            # deck bore: glued fit
WASHER = 0.5                              # brass M6 thrust washer (deck / rotor) and M3 washer (cap / finial)
PL_W, PL_D, PL_R = 152.0, 128.0, 12.0     # walnut plinth
TOP_W, TOP_D, TOP_R = 140.0, 86.0, 8.0    # maple top step, set back: the walnut plinth runs 36 mm in front of it
TOP_Y0 = -28.0                            # front edge of the maple step (its back edge is 6 mm in from the plinth's)
Z_PL, Z_TOP, Z_BASE = 0.0, T6, 2 * T6     # plinth | maple top | top surface 12.8
TX, TY = -24.0, 26.0                      # tower axis
N_ROCK = 2                                # round 3: two layers, trimmed to the visible ledges
Z_ROCK_TOP = Z_BASE + N_ROCK * T6         # 32.0
N_DISC = 17
N_TAPER = N_DISC - 1                      # discs 0..15 taper; disc 16 is the corbel flare
R_FOOT, R_NECK = 22.0, 15.5               # taper over discs 0..15
FLARE = (19.6,)                           # corbel disc 16 (in the walnut crown band; the deck overhangs it)
# UNEQUAL bands (4/3/3/2/3/2 discs, maple at the foot, walnut crown): no equal-band daymark can be echoed
BAND_DISCS = [(M6, 4), (W6, 3), (M6, 3), (W6, 2), (M6, 3), (W6, 2)]
BAND_OF = [m for m, n in BAND_DISCS for _ in range(n)]
assert len(BAND_OF) == N_DISC
Z_DECK = Z_ROCK_TOP + N_DISC * T6         # 140.8 (fixed gallery deck)
DECK_R = 25.0
Z_ROTOR = Z_DECK + T6 + WASHER            # 147.7: walnut rotor ring on a thrust washer, turns on the tube
ROTOR_R = 19.0                            # round 3: 2.9 mm web outside the mullion slots (was 1.4 at 17.5)
BEAM_ANG = -14.0                          # beam direction (deg from +X) in the home position
POST_ANG = [BEAM_ANG + 30.0 + 60.0 * k for k in range(6)]
POST_RI, POST_W, POST_TAB = 13.0, 5.0, 3.0    # mullions face OUT (mirror face outward): 5 wide, 3 thick, 3 mm tabs
BAL_ANG = list(POST_ANG)                  # stanchions in line with the mullions
BAL_RI, BAL_W, BAL_H = 21.8, 4.0, 7.0     # balusters face out too, 4 wide, tabbed into deck slots
RAIL_RO, RAIL_RI = 25.4, 21.2
ROOM_H = 32.0
Z_ROOM = Z_ROTOR + T6                     # 154.1
Z_CORN = Z_ROOM + ROOM_H                  # 186.1
CORN_R = 19.0
CAP_R = [15.0, 11.0, 7.0]                 # stepped gold cap
Z_CAP = Z_CORN + T6                       # 192.5
Z_FINIAL = Z_CAP + len(CAP_R) * TA + WASHER   # 202.0
FINIAL_D = 8.0
LENS_R = [9.6, 8.0, 9.6, 8.0, 9.6]        # ribbed amber lens stack
Z_LENS = Z_ROOM + (ROOM_H - len(LENS_R) * TA) / 2
BEAM_R0 = TUBE_OD / 2 + 0.6               # beam root clears the brass tube
BEAM_TAB = (5.5, 10.5)                    # round 3: 2.35 mm web from the 6.3 bore (was 1.85)
BEAM_NECK = (12.0, 28.0)                  # neck height (z above the room floor) where the rays leave: 16 mm
BEAM_TIP = (2.0, 42.0)                    # fan edges at the tip (z above the room floor): 40 mm
BEAM_SLIT = (3.0, 2.5)                    # inner slit width at its start / end
BEAM_STEPS = (0.0, 3.0, 1.5)              # tip set-back per third, bottom to top (shallow steps)
BEAM_L = 76.0                             # ray length beyond the lantern wall
ROD_BOT, ROD_TOP = Z_TOP, Z_FINIAL + 4.0
TUBE_BOT, TUBE_TOP = Z_DECK - T6, Z_CORN + T6     # tube: from the flare disc (glued) through the deck to the cornice top
DOOR_ANG, DOOR_W, DOOR_DEPTH = -104.0, 10.0, 8.5
WIN = [(8, -76.0), (12, -128.0)]          # (lower disc of a 2-disc window, angle): discs 8-9 and 12-13 (maple bands)
WIN_W, WIN_DEPTH = 6.0, 7.5

# nameplate (lectern) - rule 16: smaller and lower than the hero
PLATE_W, PLATE_H = 112.0, 30.0
# the nameplate stands on the walnut front shelf and leans its top edge on the maple step's front corner (no ribs):
PLATE_SLOPE = math.degrees(math.asin(T6 / PLATE_H))       # 12.3 deg
TEXT_MAX = PLATE_W - 10.0
ROCK_FRONT_Y = 0.0


def disc_r(i):
    if i >= N_TAPER:
        return FLARE[i - N_TAPER]
    return R_FOOT - (R_FOOT - R_NECK) * i / (N_TAPER - 1)


def disc_mat(i):
    return BAND_OF[i]


def z_disc(i):
    return Z_ROCK_TOP + i * T6


# ------------------------------------------------------------------ lettering
def _run(s, cap):
    g = G.text(s, FONT, cap, 0.0, 0.0, "left", tracking=TRACK)
    return g.buffer(CROTCH_R, join_style=1).buffer(-CROTCH_R, join_style=1)


def text_lines():
    return [(NAME, NAME_CAP), (LINE2, LINE_CAP)]


def min_stem(g):
    ps = [p for p in G.polys(g) if p.area > 0]
    if not ps:
        return 99.0
    tall = max(p.bounds[3] - p.bounds[1] for p in ps)
    ws = [2 * polylabel(p, tolerance=0.02).distance(p.exterior) for p in ps
          if p.bounds[3] - p.bounds[1] >= 0.5 * tall]
    return min(ws) if ws else 99.0


def name_block(name=None, line2=None):
    """Plate-local engraving (plate 0..PLATE_W x 0..PLATE_H, y up the slope). Each line its own block, centred."""
    name = NAME if name is None else name
    line2 = LINE2 if line2 is None else line2
    gap = 4.0
    block = NAME_CAP + gap + LINE_CAP
    y_top = PLATE_H / 2 + block / 2
    out, scales = [], []
    for s, cap, base in ((name, NAME_CAP, y_top - NAME_CAP), (line2, LINE_CAP, y_top - block)):
        if not s.strip():
            continue
        g = _run(s, cap)
        w = g.bounds[2] - g.bounds[0]
        k = min(1.0, TEXT_MAX / w)
        if k < MIN_SCALE - 1e-6:
            raise ValueError(f"'{s}' too long for the nameplate at {cap} mm caps (needs x{k:.2f}, floor {MIN_SCALE})")
        g = affinity.scale(g, k, 1.0, origin=(0, 0))
        minx, _, maxx, _ = g.bounds
        out.append(affinity.translate(g, PLATE_W / 2 - (minx + maxx) / 2, base))
        scales.append(round(k, 3))
    eng = unary_union(out)
    st, hr, gp = min_stem(eng), min_stroke(eng), min_gap(eng)
    if st < MIN_STEM - 1e-6 or hr < MIN_HAIR - 1e-6 or gp < MIN_GAP - 1e-6:
        raise ValueError(f"engraving under the serif floor: stem {st:.2f} / hairline {hr:.2f} / gap {gp:.2f} mm")
    return eng, scales, (st, hr, gp)


# ------------------------------------------------------------------ rocks
def craggy(cx, cy, rx, ry, seed, n=14, jit=0.22):
    """Angular rock outline: jittered polygon with sharp facets (the ~1 mm round-over is a sanding step)."""
    rnd = random.Random(seed)
    pts = []
    a0 = rnd.uniform(0, 2 * math.pi)
    for k in range(n):
        a = a0 + 2 * math.pi * (k + rnd.uniform(-0.3, 0.3)) / n
        f = 1.0 + (rnd.uniform(-jit, -jit * 0.3) if k % 2 else rnd.uniform(-jit * 0.2, jit * 0.4))
        pts.append((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a)))
    return Polygon(pts).buffer(0)


ROCK_BASE = (-2.0, 1.0, 48.0, 26.0, 11, 13, 0.20)  # layer 1: centre dx, dy, half-width, half-depth, seed, facets, jitter
LEDGE = (3.0, 5.0)                        # each layer steps in 3 mm, 5 mm at every other facet corner
ROCK_BACK = 4.0                           # rock ledges kept only up to 4 mm behind the tower axis (+ the round foot)


def rock_layers():
    clear = unary_union([box(x0 - 1.5, y - 1.5, x1 + 1.5, y + TA + 1.5) for y, x0, x1, *_ in WAVES.values()])
    lim = G.rrect(TOP_W - 8, TOP_D - 8, TOP_R, -TOP_W / 2 + 4, TOP_Y0 + 4).intersection(
        box(-200, ROCK_FRONT_Y, 200, 200)).difference(clear)
    dx, dy, rx, ry, seed, n, jit = ROCK_BASE
    foot = lambda i: Point(TX, TY).buffer(R_FOOT + 1.5 + LEDGE[0] * (N_ROCK - 1 - i), quad_segs=24)
    opn = lambda q: largest(q.buffer(-2.5, join_style=2).buffer(2.5, join_style=2))   # no neck under 5 mm
    keep = box(-200, -200, 200, TY + ROCK_BACK)            # the ledges behind the tower are never seen: cut away
    g = opn(largest(unary_union([craggy(TX + dx, TY + dy, rx, ry, seed, n, jit).intersection(keep),
                                 foot(0)]).intersection(lim)))
    out = [g]
    rnd = random.Random(seed + 1)
    for i in range(1, N_ROCK):
        below = out[-1]
        nxt = below.buffer(-LEDGE[0], join_style=2)
        cs = list(nxt.exterior.coords)[:-1]
        k0 = rnd.randrange(2)
        bites = [Point(*cs[k]).buffer(LEDGE[1] - LEDGE[0] + 0.6, quad_segs=1) for k in range(k0, len(cs), 2)]
        nxt = unary_union([nxt.difference(unary_union(bites)), foot(i)])     # angular facet bites; the foot ring
        nxt = opn(largest(nxt.intersection(lim))).intersection(below.buffer(-LEDGE[0] + 0.01, join_style=2).union(foot(i)))
        nxt = largest(nxt)
        assert nxt.difference(below.buffer(0.01)).area < 0.5, "rock layer overhangs the one below"
        out.append(nxt)
    out = [largest(g.buffer(1.0, quad_segs=16).buffer(-1.0, quad_segs=16)) for g in out]   # no notch under 2 mm
    return [g.difference(Point(TX, TY).buffer(ROD_R, quad_segs=12)) for g in out]


# ------------------------------------------------------------------ waves
def curl(cx, base, r, hand=1, w=3.2, slit=2.6):
    """A LOW curl (bass recipe): a round crest r sitting on the band (crest top ~1.35 r above it), a back swell running
    2.4 r behind, an eye (r - 3.2) and a slit opening the eye forward just above the band: an open C-curl. Every web
    >= 3 mm, the slit 2.6 mm."""
    cy = base + 0.35 * r
    body = unary_union([Point(cx, cy).buffer(r, quad_segs=24),
                        Polygon([(cx - 2.4 * r, base - 3), (cx - 1.3 * r, base + 0.35 * r), (cx - 0.4 * r, cy + r * 0.97),
                                 (cx, cy + r), (cx, base - 3)])])
    eye = Point(cx, cy).buffer(r - w, quad_segs=16)
    a = math.radians(8.0)
    sl = Polygon([(cx, cy - slit / 2), (cx + 2 * r * math.cos(a), cy - slit / 2 + 2 * r * math.sin(a)),
                  (cx + 2 * r * math.cos(a), cy + slit / 2 + 2 * r * math.sin(a)), (cx, cy + slit / 2)])
    cut = unary_union([eye, sl])
    if hand < 0:
        body = affinity.scale(body, -1, 1, origin=(cx, 0))
        cut = affinity.scale(cut, -1, 1, origin=(cx, 0))
    return body, cut


def crown(x, base, H):
    """One low crown splash where the sea meets the rock: a mound with three rounded lobes, spray cut as holes."""
    g = unary_union([affinity.scale(Point(x, base).buffer(1.0, quad_segs=24), 9.5, H),
                     Point(x - 5.5, base + H - 1.5).buffer(3.0, quad_segs=10),
                     Point(x, base + H + 1.5).buffer(3.2, quad_segs=10),
                     Point(x + 5.5, base + H - 1.0).buffer(3.0, quad_segs=10)])
    holes = unary_union([Point(x - 3.2, base + 0.45 * H).buffer(1.4, quad_segs=10),
                         Point(x + 2.8, base + 0.62 * H).buffer(1.3, quad_segs=10)])
    return g.buffer(1.0, quad_segs=8).buffer(-1.0, quad_segs=8), holes


def wave_shape(x0, x1, band, crests, tabs=(), splash=(), dip=None):
    """Full-width continuous wave row in plate-local coords (x along the row, y up from the base top): a body band,
    4-6 low C-curls on it (cx, r, hand), optional low crown splash (x, H). Rounded ends (rule 39)."""
    trough = box(x0, -4.0, x1, band).buffer(-3.5, join_style=2).buffer(3.5, quad_segs=12).intersection(
        box(x0, 0.0, x1, band))
    if dip:                                             # a low trough in front of the rocks (xa, xb, low band)
        xa, xb, low = dip
        trough = trough.difference(box(xa, low, xb, band + 1.0))
        trough = trough.buffer(-2.0, join_style=1).buffer(5.0, join_style=1).buffer(-3.0, join_style=1).intersection(
            box(x0, 0.0, x1, band))
        for cx, r, hand in crests:
            ext = (cx - 2.4 * r, cx + r) if hand > 0 else (cx - r, cx + 2.4 * r)
            assert ext[1] < xa - 2 or ext[0] > xb + 2, f"curl {cx} sits in the dip"
    bodies, cuts = [trough], []
    for cx, r, hand in crests:
        assert 6.0 <= r <= 7.5, r
        assert x0 + 1.0 <= cx - (2.4 * r if hand > 0 else r) and cx + (2.4 * r if hand < 0 else r) <= x1 - 1.0, cx
        b, c = curl(cx, band, r, hand)
        bodies.append(b)
        cuts.append(c)
    for x, H in splash:
        b, c = crown(x, band, H)
        bodies.append(b)
        cuts.append(c)
    g = unary_union(bodies)
    g = unary_union([Polygon(q.exterior) for q in G.polys(g)])
    g = g.buffer(1.0, quad_segs=16).buffer(-1.0, quad_segs=16)       # no gap / crotch under 2 mm in the body
    g = smooth(g, 0.5).difference(unary_union(cuts))
    g = unary_union([g] + [box(a - 6.0, -T6, a + 6.0, 0.01) for a in tabs])
    return largest(g.buffer(0.3, quad_segs=6).buffer(-0.3, quad_segs=6))


Y_FRONT, Y_MID, Y_BACK = -12.0, -4.5, 52.0          # wave rows (front faces): two in front of the island, one behind
DOOR_X = TX + R_FOOT * math.cos(math.radians(DOOR_ANG))
WAVES = {
    # name: (y front face, x0, x1, band, crests (cx, r, hand), dip (xa, xb, low) or None, tab x, crown splash (x, H))
    # full width, continuous, overlapping in depth; curls left of the tower run toward it, right of it back to it;
    # the front row stays under the door (crest tops < the rock top, z 32); the mid row leaves the door clear
    "wave_front": (Y_FRONT, -67.0, 67.0, 8.0,
                   [(-59.0, 6.0, -1), (-4.0, 6.0, 1), (20.0, 6.5, -1), (48.0, 6.0, -1)],
                   None, (-40.0, 40.0), []),
    # mid row: dips to a 7 mm band in front of the rocks (round 3) so the craggy walnut ledges show above it; its
    # crests sit between the front row's (less blue-on-blue overlap)
    "wave_mid": (Y_MID, -67.0, 67.0, 14.0,
                 [(-57.5, 6.0, -1), (35.0, 7.0, -1), (57.0, 6.0, 1)],
                 (-40.0, 6.0, 7.0), (-50.0, 50.0), [(10.0, 9.0)]),
    "wave_back": (Y_BACK, -67.0, 67.0, 22.0,
                  [(-49.0, 7.0, 1), (4.0, 7.0, -1), (28.0, 7.0, -1), (50.0, 6.5, -1)],
                  None, (-50.0, 50.0), []),
}
assert all(abs(c[0] - DOOR_X) > 12.0 for c in WAVES["wave_mid"][4])
assert all(c[0] - (2.4 * c[1] if c[2] > 0 else c[1]) > DOOR_X + 7 or c[0] + (c[1] if c[2] > 0 else 2.4 * c[1]) < DOOR_X - 7
           for c in WAVES["wave_front"][4]), "a front curl crosses the door"


# ------------------------------------------------------------------ tower
def tower_disc(i):
    r = disc_r(i)
    g = disc(r, ROD_R)
    cuts = []
    if i <= 2:                                      # door notch, discs 0-2 (maple band); one back face
        cuts.append(rot(box(R_FOOT - DOOR_DEPTH, -DOOR_W / 2, r + 2, DOOR_W / 2), DOOR_ANG))
    for d0, ang in WIN:
        if i in (d0, d0 + 1):
            cuts.append(rot(box(disc_r(d0) - WIN_DEPTH, -WIN_W / 2, r + 2, WIN_W / 2), ang))
    if cuts:
        g = g.difference(unary_union(cuts))
    return g


def recess_panel_pose(ang, r_in, z, w, local=False):
    """A W6 panel standing in a notch: its face plane perpendicular to the radius at r_in (inner face)."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)                   # radial outward
    tx, ty = -uy, ux                                    # tangential
    # vpose(psi): local x along psi, thickness along (sin psi, -cos psi). Want thickness along +radial:
    psi = ang + 90.0                                    # (sin psi, -cos psi) = (cos a, sin a)
    off = 0.0 if local else w / 2                       # local=True: the panel shape is drawn centred on x = 0
    x0 = TX + r_in * ux - off * tx
    y0 = TY + r_in * uy - off * ty
    # local x along psi = tangential direction (cos psi, sin psi) = (-sin a, cos a) = (tx, ty)
    # thickness runs from the pose plane along +radial: pose plane at r_in + T6 (outer face) so the panel fills
    # r_in .. r_in + T6 ... vpose thickness runs along (sin psi, -cos psi) = +radial from the pose location
    return vpose(psi, x0, y0, z)


# ------------------------------------------------------------------ beam
def beam_shape():
    """Beam in its radial plane (x = r from the axis, y = z above the room floor): the root (inside the lantern,
    cross-lapped with the lens, tabbed into rotor and cornice), then ONE solid tapering fan from a 16 mm neck at the
    lantern wall to ~40 mm at ~76 mm out, with two closed tapering inner slits (3 -> 2.5 mm, from 20 mm out to 10 mm
    short of the tip) that read as rays, and a tip softened by three shallow steps. 3 mm fillets at the neck."""
    rw = POST_RI
    r0, r1 = rw + 6.0, rw + BEAM_L                      # fan from the neck block to the tip
    (n0, n1), (t0, t1) = BEAM_NECK, BEAM_TIP
    root = box(BEAM_R0, 0.0, rw, ROOM_H)
    fan = Polygon([(rw - 0.5, n0), (r0, n0), (r1, t0), (r1, t1), (r0, n1), (rw - 0.5, n1)])
    g = unary_union([root, fan]).buffer(3.0, quad_segs=8).buffer(-3.0, quad_segs=8)    # 3 mm fillets
    g = g.intersection(box(-1, -50, r1, 100))
    third = (t1 - t0) / 3
    for k, back in enumerate(BEAM_STEPS):              # shallow steps at the tip, one per third of the fan
        g = g.difference(box(r1 - back, t0 + k * third, r1 + 1, t0 + (k + 1) * third + (1 if k < 2 else 50)))
    rs, re = r0 + 20.0, r1 - max(BEAM_STEPS) - 10.0
    slits = []
    for k in (1, 2):
        za = lambda r: (n0 + (n1 - n0) * k / 3) + ((t0 + (t1 - t0) * k / 3) - (n0 + (n1 - n0) * k / 3)) * (r - r0) / (r1 - r0)
        wa, wb = BEAM_SLIT
        slits.append(unary_union([Polygon([(rs, za(rs) - wa / 2), (re, za(re) - wb / 2), (re, za(re) + wb / 2),
                                           (rs, za(rs) + wa / 2)]),
                                  Point(rs, za(rs)).buffer(wa / 2, quad_segs=8), Point(re, za(re)).buffer(wb / 2, quad_segs=8)]))
    g = g.difference(unary_union(slits))
    g = unary_union([g, box(BEAM_TAB[0], -T6, BEAM_TAB[1], 0.01), box(BEAM_TAB[0], ROOM_H - 0.01, BEAM_TAB[1], ROOM_H + T6)])
    return smooth(g, 0.4)


def rail_clearance():
    """Measured: lowest point of the beam over the fixed rail ring's radii, minus the rail's top (mm)."""
    b = beam_shape().intersection(box(RAIL_RI - 0.5, -0.5, RAIL_RO + 0.5, 100))
    rail_top = (Z_DECK + T6 + BAL_H + TA) - Z_ROOM
    return round(b.bounds[1] - rail_top, 2)


# ------------------------------------------------------------------ build
def build(name=None, line2=None):
    parts = []
    info = {"text": {}}
    # --- base
    plinth = G.rrect(PL_W, PL_D, PL_R, -PL_W / 2, -PL_D / 2)
    parts.append(Part("base_plinth", W6, plinth, poses=[Pose((0, 0, Z_PL))],
                      note="Walnut plinth (step 1). Glue the maple top centred on it"))
    top = G.rrect(TOP_W, TOP_D, TOP_R, -TOP_W / 2, TOP_Y0)
    cuts = [Point(TX, TY).buffer(ROD_R, quad_segs=12)]
    for nm, (y, x0, x1, band, crests, spray, tabs, splash) in WAVES.items():
        for a in tabs:
            cuts.append(box(a - 6.0 - CL / 2, y, a + 6.0 + CL / 2, y + TA + CL))
    th = math.radians(PLATE_SLOPE)
    y_loc = TOP_Y0 - PLATE_H * math.cos(th)                 # back-bottom edge of the plate, on the walnut shelf
    y_front = y_loc - T6 * math.sin(th)                     # front-most point (front-bottom corner)
    assert y_front > -PL_D / 2 + 2.0, y_front
    assert Y_FRONT - TOP_Y0 >= 15.0                         # rule 30: 15 mm clear between the text and the waves
    top = top.difference(unary_union(cuts))
    parts.append(Part("base_top", M6, top, poses=[Pose((0, 0, Z_TOP))],
                      note="Maple top (step 2, set back): slots take the wave tabs; rod hole under the tower"))
    # --- rocks (three craggy walnut layers)
    for i, g in enumerate(rock_layers()):
        parts.append(Part(f"rock_{i + 1}", W6, g, poses=[Pose((0, 0, Z_BASE + i * T6))],
                          note="Rock island layer (edges rounded over ~1 mm in the workshop): glue in order over the rod"))
    # --- waves (light transparent blue, three full-width rows)
    for nm, (y, x0, x1, band, crests, dip, tabs, splash) in WAVES.items():
        sh = wave_shape(x0, x1, band, crests, tabs, splash, dip)
        parts.append(Part(nm, CB, sh, poses=[vpose(0.0, 0.0, y + TA, Z_BASE)],
                          note="Blue wave row (full width): tabs into the maple top slots (acrylic-safe CA)"))
    # --- tower discs
    for i in range(N_DISC):
        parts.append(Part(f"tower_{i + 1:02d}", disc_mat(i), tower_disc(i), poses=[Pose((TX, TY, z_disc(i)))],
                          note="Tower disc: stack in number order over the rod; door / window notches line up"))
    # door + windows: walnut panels in the maple-band notches, recessed 2.1 / 1.1 mm
    r0 = disc_r(0)
    door_in = r0 - DOOR_DEPTH
    parts.append(Part("door", W6, G.rect(DOOR_W - 0.4, 3 * T6 - 0.4), poses=[
        recess_panel_pose(DOOR_ANG, door_in, z_disc(0) + 0.2, DOOR_W - 0.4)],
        note="Walnut door: glue to the back of the door notch (discs 1-3)"))
    for k, (d0, ang) in enumerate(WIN):
        rin = disc_r(d0) - WIN_DEPTH
        parts.append(Part(f"window_{k + 1}", W6, G.rect(WIN_W - 0.4, 2 * T6 - 0.4), poses=[
            recess_panel_pose(ang, rin, z_disc(d0) + 0.2, WIN_W - 0.4)],
            note="Walnut window: glue to the back of its notch"))
    # --- lantern. FIXED: gallery deck (glued on the flare), balusters + rail, brass tube glued in the deck.
    # TURNING (hook): walnut rotor ring on a thrust washer, six mullions, amber lens + beam, cornice, gold cap; it
    # turns on the tube (0.3 mm clearance; bearings = rotor 6.4 mm and cornice 6.4 mm walnut); the brass finial
    # pressed on the fixed rod holds it down over a washer.
    def out_slot(ang, ri, w, t):                        # a tab slot for an outward-facing panel at radius ri
        m = box(ri - CL / 2, -(w + CL) / 2, ri + t + CL / 2, (w + CL) / 2)
        return rot(m, ang)

    deck = disc(DECK_R, TUBE_FIX).difference(unary_union([out_slot(a, BAL_RI, 3.0, TA) for a in BAL_ANG]))
    parts.append(Part("gallery_deck", W6, deck, poses=[Pose((TX, TY, Z_DECK))],
                      note="Walnut gallery deck (fixed): glue on the flare; the tube is glued in its bore; baluster "
                           "tabs drop into its six slots"))
    bal = unary_union([G.rect(BAL_W, BAL_H, -BAL_W / 2, 0.0), box(-1.5, -T6, 1.5, 0.01)])
    parts.append(Part("baluster", GM, bal, poses=[recess_panel_pose(a, BAL_RI, Z_DECK + T6, BAL_W, local=True)
                                                  for a in BAL_ANG],
                      note="Six gold-mirror balusters, mirror face out: tab into the deck slots"))
    parts.append(Part("rail_ring", GM, disc(RAIL_RO).difference(disc(RAIL_RI)),
                      poses=[Pose((TX, TY, Z_DECK + T6 + BAL_H))], note="Brass-look rail: glue on the baluster tops"))
    rotor = disc(ROTOR_R, TUBE_RUN).difference(unary_union(
        [out_slot(p, POST_RI, POST_TAB, TA) for p in POST_ANG] + [radial_slot(BEAM_ANG, *BEAM_TAB, TA)]))
    parts.append(Part("lantern_rotor", W6, rotor, poses=[Pose((TX, TY, Z_ROTOR))],
                      note="Walnut rotor ring: turns on the brass tube (6.3 bore, 0.3 mm clearance) on a thrust washer; "
                           "mullion and beam tabs drop in"))
    post = unary_union([G.rect(POST_W, ROOM_H, -POST_W / 2, 0.0),
                        box(-POST_TAB / 2, -T6, POST_TAB / 2, 0.01),
                        box(-POST_TAB / 2, ROOM_H - 0.01, POST_TAB / 2, ROOM_H + T6)])
    parts.append(Part("lantern_post", GM, post, poses=[recess_panel_pose(p, POST_RI, Z_ROOM, POST_W, local=True)
                                                       for p in POST_ANG],
                      note="Six gold-mirror mullions, mirror face OUT, 5 mm wide: 3 mm tabs into rotor and cornice"))
    for k, r in enumerate(LENS_R):
        lens = disc(r, TUBE_RUN).difference(radial_slot(BEAM_ANG, 0.0, r + 2.0, TA))
        parts.append(Part(f"lens_{k + 1}", AM, lens, poses=[Pose((TX, TY, Z_LENS + k * TA))],
                          note="Amber lens disc (ribbed stack): slot onto the beam root, over the tube; glue to the beam"))
    parts.append(Part("light_beam", AM, beam_shape(), poses=[radial_pose(BEAM_ANG, TA, Z_ROOM, TX, TY)],
                      note="Amber beam: one tapering fan from a 16 mm neck to 40 mm, two closed inner slits; root tabs into the "
                           "rotor and cornice, cross-lapped with the lens; it turns with the lantern"))
    corn = disc(CORN_R, TUBE_RUN).difference(unary_union(
        [out_slot(p, POST_RI, POST_TAB, TA) for p in POST_ANG] + [radial_slot(BEAM_ANG, *BEAM_TAB, TA)]))
    parts.append(Part("cornice", W6, corn, poses=[Pose((TX, TY, Z_CORN))],
                      note="Walnut cornice: post and beam tabs; upper bearing on the tube"))
    for k, r in enumerate(CAP_R):
        parts.append(Part(f"cap_{k + 1}", GM, disc(r, ROD_R), poses=[Pose((TX, TY, Z_CAP + k * TA))],
                          note="Stepped brass-look cap layer (turns with the lantern)"))
    # --- nameplate: maple, on the walnut front shelf, its top edge leaning on the maple step's front corner
    eng, scales, floors = name_block(name, line2)
    info["text"]["nameplate"] = eng
    info["text_scales"], info["text_floor"] = scales, floors
    parts.append(Part("nameplate", W6, G.rect(PLATE_W, PLATE_H), engrave=eng, engrave_render="eng_dark",
                      poses=[Pose((-PLATE_W / 2, y_loc, Z_TOP), (PLATE_SLOPE, 0.0, 0.0))],
                      note=f"Walnut nameplate (rule 16: measured below the maple bands) on the walnut shelf, leaning {PLATE_SLOPE:.1f} deg onto the maple step: "
                           f"name {NAME_CAP} mm caps, line 2 {LINE_CAP} mm caps, engraved dark"))
    for p in parts:      # finished cut outline: every convex corner / tip rounded to r >= 1 mm (a real outline
        g = p.shape      # change, written to the DXF; concave slot corners are untouched so tabs still seat)
        p.shape = largest(g.buffer(-1.0, quad_segs=16).buffer(1.0, quad_segs=16)) if len(G.polys(g)) == 1 else g
    return parts, components(), info


def components():
    return [Component("brass_rod_3x", "cyl", (1.5, ROD_TOP - ROD_BOT), "brass", [Pose((TX, TY, ROD_BOT))]),
            Component("brass_tube_6od", "cyl", (TUBE_OD / 2, TUBE_TOP - TUBE_BOT), "brass", [Pose((TX, TY, TUBE_BOT))]),
            Component("brass_washer_m6", "cyl", (6.0, WASHER), "brass", [Pose((TX, TY, Z_DECK + T6))]),
            Component("brass_washer_m3", "cyl", (3.5, WASHER), "brass", [Pose((TX, TY, Z_FINIAL - WASHER))]),
            Component("brass_ball_finial", "cyl", (FINIAL_D / 2, FINIAL_D), "brass", [Pose((TX, TY, Z_FINIAL))])]


EXTRAS_COST = 8.5
EXTRAS = (EXTRAS_COST, "brass rod 3 x 210 mm (~$1.10), brass tube 6 OD x 3.2 bore x 52 mm (~$0.90), brass washers M6 + M3 "
                       "(~$0.20), 8 mm brass ball finial 3 mm bore (~$0.70), wood glue + acrylic-safe CA sachets "
                       "(~$1.00), 4 felt pads (~$0.30), kit box 260 x 180 x 80 + foam (~$3.60), assembly card (~$0.50) "
                       "(ESTIMATE)")
costing.EXTRAS[SLUG] = EXTRAS

ASSEMBLY = [
    "Base: glue the maple top centred on the walnut plinth. Push the brass rod into the hole under the tower position "
    "until it stands on the walnut.",
    "Rocks: slide rock layers 1 and 2 (larger first) down the rod and glue each on the one below.",
    "Tower: slide discs 1-17 down the rod in number order, gluing each; turn each until its door or window notch "
    "lines up with the one below. Glue the walnut door into the door notch and the two windows into theirs.",
    "Waves: push the three blue wave rows into their slots (front, middle, back) with a drop of acrylic-safe CA.",
    "Gallery: slide the brass tube down the rod into disc 17 and glue it. Glue the gallery deck on disc 17 round the "
    "tube. Push the six gold balusters (mirror side out) into the deck slots and glue the rail ring on their tops.",
    "Lantern: drop the M6 washer over the tube, then the walnut rotor ring (do NOT glue: it turns). Stand the beam's "
    "lower tab in the rotor's beam slot, slide the five amber lens discs over the tube onto the beam root and glue "
    "them to the beam only. Push the six gold mullions (mirror side out) into the rotor slots; glue.",
    "Lower the cornice over the tube onto the mullion and beam tabs; glue to them only. Glue the three gold cap discs "
    "(largest first) on the cornice, add the M3 washer and press the brass ball finial onto the rod. Turn the "
    "lantern by its cap: it should turn freely.",
    "Nameplate: glue the walnut nameplate's bottom edge on the walnut front shelf and lean its top edge on the maple "
    f"step's front corner (it sits at {PLATE_SLOPE:.1f} deg); glue along both contact lines. Stick the four felt "
    "pads under the plinth.",
]
ASSEMBLY_MIN = 50          # customer assembly (8 steps, ~50 pieces, glue set times excluded)
EDGE_SAND_MIN = 10         # gate 2: sand the 17 disc edges (spindle / flap wheel, ~0.4 min each) + ~1 mm round-over on
                           # the 2 rock layers (~1 min each) + slack (kept at 10) - no laser char on the tower face (ASSUMPTION)
WORKSHOP_MIN = 6 + EDGE_SAND_MIN   # kitting / count check / box + edge sanding (the kit ships flat)


@product
def lighthouse_tower_sculpture():
    parts, comps, info = build()
    return Product(
        SLUG, "Lighthouse Tower Sculpture", PRICE, "gift",
        "A free-standing striped lighthouse tower in solid walnut and maple, 152 x 128 base, about 203 mm tall: "
        "seventeen stacked tapering discs in uneven maple and walnut bands with a recessed door and windows, a "
        "walnut gallery with a brass-look rail, and a lantern room that turns: gold-mirror mullions round an amber "
        "lens throwing a slit-fan amber beam, under a stepped brass-look cap; over blue acrylic waves curling round "
        "a walnut rock island; a small leaning walnut nameplate.",
        parts, components=comps, priority=1, camera="front_3q", stand="table",
        hardware=["1 x brass round rod 3 mm x 210 mm",
                  "1 x brass tube 6 mm OD (3.2 bore), cut to length (lantern axle)",
                  "1 x brass washer M6 + 1 x brass washer M3",
                  "1 x brass ball finial / bead 8 mm, 3 mm blind bore",
                  "Wood glue + acrylic-safe CA sachets, 4 felt pads"],
        assembly=ASSEMBLY,
        sample_text=f"{NAME} / {LINE2}",
        personalization="Nameplate line 1 = name (11 mm caps), line 2 = date, 'RELIT · year' or a coordinate "
                        "(9.5 mm caps). Real lighthouse / agency / organisation names go to NEEDS_REVIEW.",
        process_notes="Step-0 price from lighthouse_tower_sculpture_cost.py (52 % at batch 10). Vendor split: "
                      "solid walnut / maple 6.4 and gold mirror on the Pololu route (hardwood special order, ESTIMATE); "
                      "transparent blue and amber cast acrylic 3 mm from Ponoko stock (ESTIMATE). No paint, no stain, no print.",
    )


if __name__ == "__main__":
    parts, comps, info = build()
    print(len(parts), "parts", sum(len(p.poses) for p in parts), "pieces; text scales", info["text_scales"],
          "floors", tuple(round(v, 2) for v in info["text_floor"]))
    for p in parts:
        n, s = min_web(p.shape)
        if n or s:
            print("WEB", p.name, n, s)
    bad = 0
    for p in parts:
        thin, gaps = opening_test(p.shape)
        if thin or gaps:
            bad += 1
            print("OPENING", p.name, "thin material (width, x, y):", thin[:6], "narrow gaps:", gaps[:6])
    print(f"OPENING TEST (2 mm, finished outlines): {len(parts) - bad}/{len(parts)} parts clean")
    for t in ["NORA HALE", "ELLEN PARK", "BRYCE PARKS", "STATE PARKS DEPARTMENT", "National Park Service", "RELIT \u00b7 2026", "HERON POINT LIGHT", "Portland Head Light", "US Coast Guard",
              "Cape Hatteras", "44\u00b037'N 63\u00b034'W", "Lighthouse Keepers Association", "Acme\u00ae"]:
        print(f"  {t!r:36} -> {deny_hit(t)}")
