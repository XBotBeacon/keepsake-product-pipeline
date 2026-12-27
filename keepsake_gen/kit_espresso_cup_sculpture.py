"""espresso-cup-sculpture (anchor-class rebuild, family 11 "Workplace and civic", REBUILD_PLAN section 11). FINISH.

A NEW kit. It replaces the flat cafe-sign; the old cafe-sign and coffee-bar-sign kits are not read or touched.
Round-1 file kept as kit_espresso_cup_sculpture_r1.py.bak (midcheck verdict: one more round; fixes 1-9 of
09_Ideabook/briefs/espresso_round2_fixes.md); round-2 file kept as kit_espresso_cup_sculpture_r2.py.bak (finish
must-dos of 09_Ideabook/briefs/espresso_finish_mustdos.md are applied here).

"An espresso cup with acrylic steam ribbons for cafes." A keepsake for a barista champion, a cafe opening or a cafe
anniversary.
  * HERO: an oversized espresso cup and saucer built as STACKED RINGS (horizontal laminations): solid maple body, a
    walnut foot, ONE walnut band (the crema bed, just under the rim), a 5.5 mm maple rim ring and a walnut crema
    3.2 mm below the rim with a 32 mm maple latte-art heart inlaid through it. The WORKSHOP glues the cup stack and
    sands it into one smooth demitasse curve (each ring sanded from the ring below's radius to its own: a flush
    profile, round-over at the rim and the foot only) and ships the cup as ONE sub-assembly with its walnut handle
    (2 x 6.4 mm) glued into the notches.
  * LIFT-OFF REVEAL (hook A2/24): the cup is not glued down. A 1/4 in dowel is glued in the saucer only; the cup's
    dowel hole is a 0.3 mm slip fit, so the cup lifts off. The dowel is off-centre (it keys the handle to the same
    spot every time) and under the cup foot a 40 mm solid-maple disc inlaid in the saucer carries the hidden date.
  * ELEMENT: three steam ribbons in satin opal cast acrylic (ONE stock colour), staggered heights (71 / 103 / 77 mm)
    and yaws, curls clear of each other from the hero angle; 14 mm tabs with 2 mm shoulder fillets gripped 12.8 mm deep (crema + crema bed + one ring).
  * STORY PROPS (the 40 mm class): a walnut + maple demitasse spoon on the saucer rim (teardrop bowl 29 x 17 mm with
    a raster-engraved dish, a 35 mm 1/8 in polished brass rod inlaid down its handle: the metal-look), and three
    two-layer walnut coffee beans with a scored crease on the pale maple step.
  * BASE (170 x 174): walnut plinth / maple step (FINISH: the walnut stage is dropped; the saucer foot reads as the
    third tier). The engraving lives on the maple step's front ledge: the name (11 mm caps) over the title line
    (9.5 mm caps), Fraunces Medium, dark; margins about 10 mm to the step edge and the sides, 16 mm+ to the saucer,
    the beans 16 mm clear of the text.

BRAND GUARDRAIL: no coffee-chain logos, cup shapes, sirens, trade dress or trademarks, ever. A business name typed by
the customer is their own business, but every business name goes to NEEDS_REVIEW (never rejected, never
auto-accepted) so a person can check it is not a chain or a mark: deny_hit() below.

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

SLUG = "espresso-cup-sculpture"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
_KROOT = os.path.normcase(os.path.abspath(ROOT))
for _d in (os.path.join(ROOT, "05_3D_Models", SLUG), os.path.join(ROOT, "06_Production_Files", SLUG)):
    assert os.path.normcase(os.path.abspath(_d)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
# Solid hardwood wherever an edge shows (ply would show pale core plies on every cut edge: gate line 2). Rates are the
# anchor peers' runtime ESTIMATES (ply + 40 %); costing.py / RATES are never edited.
for key, t, label, rate in [
        ("walnut_solid_6", 6.4, 'Solid black walnut 1/4" (6.4 mm), S2S, not ply', (14.0, 0.25, "walnut ply $10 + 40 %")),
        ("walnut_solid_3", 3.2, 'Solid black walnut 1/8" (3.2 mm), S2S, not ply', (11.0, 0.15, "walnut ply $8 + 40 %")),
        ("maple_solid_6", 6.4, 'Solid hard maple 1/4" (6.4 mm), S2S, not ply', (14.0, 0.25, "maple ply $10 + 40 %")),
        ("maple_solid_3", 3.2, 'Solid hard maple 1/8" (3.2 mm), S2S, not ply', (11.0, 0.15, "maple ply $8 + 40 %"))]:
    MATERIALS.setdefault(key, dict(t=t, label=label, render=key.split("_")[0], laser=True))
    costing.RATES.setdefault(key, ("Pololu", rate[0], rate[1], f"ESTIMATE, QUOTE PENDING (rule 42; solid hardwood: "
                                                               f"{rate[2]}; set at runtime)", "estimate"))
MATERIALS.setdefault("acrylic_opal_3", dict(
    t=3.0, label="Cast acrylic, satin opal white 3 mm (light-diffusing, through-coloured; one stock colour)",
    render="acrylic_frost", laser=True))
costing.RATES.setdefault("acrylic_opal_3", ("Pololu", 6.0, 0.15, "ESTIMATE, QUOTE PENDING (rule 42; COSTING.md "
                                                                 "coloured cast acrylic 3 mm; set at runtime)",
                                                       "estimate"))
QUOTE_PENDING = ["walnut_solid_6", "walnut_solid_3", "maple_solid_6", "maple_solid_3", "acrylic_opal_3"]
W6, W3, M6, M3, OP = "walnut_solid_6", "walnut_solid_3", "maple_solid_6", "maple_solid_3", "acrylic_opal_3"
T = {W6: 6.4, W3: 3.2, M6: 6.4, M3: 3.2, OP: 3.0}

# ------------------------------------------------------------------ personalization (defaults = sample order)
NAME = "Rosa Delgado"
LINE2 = "BARISTA CHAMPION"
HIDDEN = "2026"                          # the hidden reveal under the cup (maple disc); <= 4 glyphs at 9.5 mm caps
NAME_MAX, LINE_MAX, HIDDEN_MAX = 18, 16, 4   # longest text personalization allows (the cost is billed on these)
SIDE_MIN = 6.0                           # rule 16: text to the step's side edges >= 6 mm
NAME_CAP, LINE_CAP = 11.0, 9.5           # house rule 14: every engraved line >= 9.5 mm caps; the name leads
LINE_GAP = 7.0                           # name baseline to line-2 cap top (clears the name's descenders)
FONT = "fraunces_medium"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
TRACK = 0.0
PRICE = 233                              # espresso_cup_sculpture_cost.py: lowest whole $ with >= 52 % at batch 10

# BRAND GUARDRAIL: chain / trademark words and business words. ANY hit -> NEEDS_REVIEW (never REJECT).
CHAIN_PATTERNS = [r"\bSTARBUCKS?\b", r"\bDUNKIN", r"\bTIM HORTONS?\b", r"\bCOSTA\b", r"\bPEET'?S\b", r"\bCARIBOU\b",
                  r"\bNESPRESSO\b", r"\bNESCAFE\b", r"\bLAVAZZA\b", r"\bILLY\b", r"\bKEURIG\b", r"\bDUTCH BROS\b",
                  r"\bBLUE BOTTLE\b", r"\bINTELLIGENTSIA\b", r"\bSTUMPTOWN\b", r"\bPRET\b", r"\bMCCAFE\b",
                  r"\bGLORIA JEAN'?S\b", r"\bCOFFEE BEAN\b", r"\bTEA LEAF\b", r"\bBIGGBY\b", r"\bSCOOTER'?S\b",
                  r"\bPEETS\b", r"\bLA COLOMBE\b", r"\bCAFFE NERO\b", r"\bPANERA\b", r"\bKRISPY\b", r"\bSIREN\b",
                  r"\bMERMAID\b", r"\bTM\b", r"\bREG\b", r"\u2122", r"\u00ae", r"\u00a9"]
BUSINESS_PATTERNS = [r"\bCAFE\b", r"\bCAF\u00c9\b", r"\bCOFFEE\b", r"\bESPRESSO\b", r"\bROAST", r"\bBREW",
                     r"\bBEANS?\b", r"\bBAKERY\b", r"\bBAR\b", r"\bHOUSE\b", r"\bCO\b", r"\bCO\.", r"\bCOMPANY\b",
                     r"\bLLC\b", r"\bINC\b", r"\bLTD\b", r"&", r"\bAND\b", r"\bKITCHEN\b", r"\bSHOP\b", r"\bDINER\b",
                     r"\bTEA\b", r"\bLOUNGE\b", r"\bSTUDIO\b"]
GENERIC_LINE = re.compile(r"^\s*((EST\.?|ESTABLISHED|OPENED|SINCE)\s*(19|20)\d\d|(BARISTA|LATTE ART|CUP OF EXCELLENCE)?"
                          r"\s*(CHAMPION|WINNER|1ST PLACE|FIRST PLACE)?\s*[\u00b7\-\u2013\u2014,:|/.]?\s*((19|20)\d\d)?|"
                          r"(\d+|ONE|TEN|FIVE)\s+YEARS?\s*[\u00b7\-\u2013\u2014,:|/.]?\s*((19|20)\d\d)?)\s*$")


def deny_hit(text, field=None):
    """The reason a customer string must be reviewed, or None. Never a rejection: a hit means NEEDS_REVIEW.
    field: 'name' (cafe or person), 'line' (second line), 'kind' ('business' always flags)."""
    raw = (text or "").strip()
    if not raw:
        return None
    up = raw.upper()
    if field == "kind":
        return "business name (check it is the buyer's own and not a chain or mark)" if up.startswith("BUS") else None
    for p in CHAIN_PATTERNS:
        if re.search(p, up):
            return "chain / trademark word " + p.replace("\\b", "")
    if field == "line":
        return None if GENERIC_LINE.match(up) else "non-standard second line (check for a business or chain name)"
    if field == "hidden":
        return None if re.fullmatch(r"[0-9A-Z \u00b7.\-/']{1,4}", up) else "hidden line: up to 4 letters / digits"
    for p in BUSINESS_PATTERNS:
        if re.search(p, up):
            return "business word " + p.replace("\\b", "") + " (check it is not a chain or mark)"
    return None


# ------------------------------------------------------------------ helpers
def smooth(g, r=0.8):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def rrect(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r).buffer(r, quad_segs=16)


def C(x, y, r, res=96):
    return Point(x, y).buffer(r, res)


def min_web(shape, w=2.0):
    """Buildability (gate 3). Returns (narrowest web mm, closing openings, necks).
    web = the smallest distance between any two boundary rings of a piece (a ring's wall, hole to edge, hole to
    hole); openings = holes that close when dilated by w/2; necks = pieces that split when eroded by w/2."""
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
    its thickness t is centred on that plane (it extrudes along n = (sin yaw, -cos yaw), toward the viewer)."""
    a = math.radians(yaw)
    nx, ny = math.sin(a), -math.cos(a)
    return Pose((x - nx * t / 2, y - ny * t / 2, 0.0), (90.0, 0.0, yaw))


def ktext(s, cap, y):
    """One centred line of FONT text with the word space after a period tightened to 45 % (fixes the round-1
    'EST . 2026' gap: Fraunces' period advance + a full space read as a stray dot)."""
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


# ------------------------------------------------------------------ layout (z stack and plan)
PX = 85.0                                  # plinth half-width (170 wide); PY is solved in layout()
PL_ST, STG_ST, SF_ST = W3, W3, W3          # plinth, stage, saucer-foot stock
STEP_IN, STAGE_IN = 4.0, 4.0
Z_PL = 0.0
Z_MS = T[PL_ST]                            # maple step
Z_ST = Z_MS + T[M3]                        # maple step top
ZS = Z_ST                                  # FINISH: no walnut stage; the saucer foot and the beans sit on the step
TEXT_MARGIN = 10.0                         # text block to the maple step's front edge (rule 16: even)
BACK_GAP = 6.0                             # saucer edge to the step's back and left edges
BEAN_TO_TEXT = 15.0                        # rule 30: props >= 15 mm clear of the engraved text
TEXT_TO_SAUCER = 16.0                      # rule 30: >= 16 mm from the saucer to the base text

# saucer (stacked rings): foot (glued dowel), body (with the hidden disc inlaid on the foot), rim ring
SR, SR_FOOT, SR_WELL = 52.0, 34.0, 42.0    # saucer body (104 across), foot, rim ring inner radius
DISC_R = 20.0                              # hidden maple disc (40 mm) under the cup foot (r 21)
DOWEL_R = 3.175                            # 1/4 in hardwood dowel
DOWEL_FIX_R = 3.25                         # saucer hole (glued)
DOWEL_SLIP_R = DOWEL_R + 0.15              # cup hole: 0.3 mm slip fit (the cup lifts off)
DOWEL_DY = 12.5                            # dowel off-centre toward the back (keys the handle; clears the text)
DOWEL_LEN = 22.0
HID_BASE = -6.3                            # hidden line baseline, from the cup axis
CUP_FOOT_R = 21.0
CUP = [  # (stock, outer radius, inner radius or None, role); the last layer is the rim ring
    (W6, CUP_FOOT_R, None, "foot"),
    (M6, 27.0, None, "body"),
    (M6, 30.6, None, "body"),
    (M3, 32.8, None, "body"),              # round 1's lower walnut band, now maple (same count and thickness)
    (M6, 34.3, None, "body"),
    (M6, 35.3, None, "body"),
    (M6, 35.9, None, "body"),
    (W3, 36.3, None, "crema bed"),
    (M6, 36.5, 31.0, "rim"),               # rim wall 5.5 mm (short grain)
]
IR = len(CUP) - 1                          # rim layer index; IR - 1 is the crema bed (the one walnut band)
DOWEL_LAYERS = 3                           # cup layers 1-3 carry the slip hole (19.2 mm deep)
CREMA_CLR = 0.2
HEART_W, HEART_DY = 32.0, -7.5
HANDLE_YAW = -18.0                         # the handle points right and a little toward the viewer
HANDLE_T = 2 * T[W6]                       # 12.8 mm: two walnut laminations
HANDLE_U_IN = 24.0                         # tenon's inner edge (radius from the cup axis)
HANDLE_REACH, HANDLE_HOLE_R = 24.0, 7.6

# steam ribbons (opal): (dx, dy from the cup axis, yaw deg, height parameter, sway amplitude, curl, phase)
RIBBONS = [(-15.2, 10.0, -7.0, 82.0, 7.5, 1, 1.44),      # short (top 71 mm), left
           (-0.5, 16.4, -48.0, 118.0, 7.6, -1, 4.71),    # tallest (top 103 mm), centre-back
           (21.9, 10.6, -65.0, 86.0, 8.2, -1, 6.27)]     # right (top 77 mm): FINISH, lowered and curled
#                                                outward so its curl clears the tall curl by 8 mm on camera
# (searched: slot webs >= 3 mm, slots >= 3 mm from the handle notch and each other, 3-D sheet gaps >= 5 mm, yaws staggered >= 10 deg and facing the az -35 camera
#  within 45 deg, least overlap of the three silhouettes in the az -35 / el 20 view)
RIB_W0, RIB_W1 = 10.0, 5.5                 # ribbon width at the crema / near the top
TAB_W, TAB_FILLET = 14.0, 2.0
TAB_D = T[W3] + T[CUP[IR - 1][0]] + T[CUP[IR - 2][0]]   # crema + crema bed + one ring = 12.8 mm grip

# spoon (on the saucer rim) and beans (on the maple step)
SPOON_THETA, SPOON_D, SPOON_L = -62.0, 37.0, 72.0
BOWL_L, BOWL_W = 29.0, 17.0                # teardrop bowl 1.7 : 1, wide at the tip, narrowing into the neck
DISH_INSET = 1.0                           # engraved dish = bowl outline inset (raster, shallow)
NECK_X, NECK_W, HANDLE_W0, HANDLE_W1 = 29.5, 6.0, 8.0, 10.5
ROD_X_W0 = 33.0                            # the handle reaches HANDLE_W0 here
ROD_D, ROD_X0, ROD_X1 = 3.175, 33.0, 68.0  # 1/8 in polished brass rod, 35 mm, on the handle centreline
BEAN_A, BEAN_B, BEAN_INSET = 12.0, 8.5, 1.8
BEANS = [(58.0, -44.0, 12.0), (82.0, -36.0, -28.0), (68.0, -14.0, 75.0)]   # (dx, dy from the saucer, yaw)


def layout():
    """Solve the plan: plinth depth, saucer position and the text block, from the rules above."""
    # the text block's height comes from REFERENCE glyphs (ascender + descender), so a personalised name never moves
    # the base: lines sit on fixed baselines
    l2_base = -(LINE_GAP + LINE_CAP)
    rb = unary_union([ktext("Hdg", NAME_CAP, 0.0), ktext("H", LINE_CAP, l2_base)]).bounds
    hb = rb[3] - rb[1]
    py = (STEP_IN + TEXT_MARGIN + hb + TEXT_TO_SAUCER + 2 * SR + BACK_GAP + STEP_IN) / 2.0
    py = math.ceil(py)
    ym = -(py - STEP_IN)                       # maple step front edge
    ty0 = ym + TEXT_MARGIN                     # text block (reference) bottom
    sy = ty0 + hb + TEXT_TO_SAUCER + SR        # saucer centre y
    sx = -PX + STEP_IN + BACK_GAP + SR
    n = ktext(NAME, NAME_CAP, 0.0)
    l2 = ktext(LINE2, LINE_CAP, l2_base)
    txt = affinity.translate(unary_union([n, l2]), 0.0, ty0 - rb[1])
    desc_clear = round(n.bounds[1] - l2.bounds[3], 1) if not n.is_empty and not l2.is_empty else 99.0
    return dict(py=py, sx=sx, sy=sy, txt=txt, text_top=ty0 + hb, ym=ym, hb=hb, desc_clear=desc_clear)


def cup_z():
    zs, z = [], ZS + 2 * T[W3]                 # the cup stands on the saucer body and the disc (foot + body)
    for st, *_ in CUP:
        zs.append(z)
        z += T[st]
    return zs, z


# ------------------------------------------------------------------ steam ribbon
def ribbon_shape(h, amp, curl, phase):
    """Local (u along the ribbon plane, v = height above the crema top). A tapering S-sway rising and ending in an
    open curl (a hook of about 200 deg, never closing on itself), plus a 14 mm tab below v = 0 whose shoulders run
    into the ribbon with 2 mm fillets."""
    pts, ws = [], []
    N = 60
    hs = h * 0.80
    for k in range(N + 1):
        s = k / N
        v = s * hs
        u = amp * math.sin(2.4 * math.pi * s + phase) * (0.35 + 0.65 * s) - amp * math.sin(phase) * 0.35
        pts.append((u, v))
        ws.append(RIB_W0 + (RIB_W1 - RIB_W0) * s)
    (u0, v0), (u1, v1) = pts[-2], pts[-1]
    ang = math.atan2(v1 - v0, u1 - u0)
    rc = (h - hs) * 0.55
    cx = u1 + curl * rc * math.cos(ang + math.pi / 2)
    cy = v1 + curl * rc * math.sin(ang + math.pi / 2)
    a0 = math.atan2(v1 - cy, u1 - cx)
    for k in range(1, 31):
        a = a0 + curl * math.radians(200.0) * k / 30
        rr = rc * (1.0 - 0.25 * k / 30)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        ws.append(RIB_W1 - 0.8 * k / 30)
    segs = [LineString([pts[i], pts[i + 1]]).buffer((ws[i] + ws[i + 1]) / 4, quad_segs=8) for i in range(len(pts) - 1)]
    body = smooth(unary_union(segs), 0.6)
    tab = box(-TAB_W / 2, -TAB_D, TAB_W / 2, 0.0)
    root = unary_union([tab, body.intersection(box(-50, -1, 50, 12))])
    root = root.buffer(TAB_FILLET, quad_segs=8).buffer(-TAB_FILLET, quad_segs=8)       # 2 mm shoulder fillets
    root = root.intersection(box(-TAB_W / 2, -TAB_D, TAB_W / 2, 0.0)).union(
        root.intersection(box(-50, 0.0, 50, 12)))
    g = unary_union([body, root, tab])
    # the 2 mm fillet ends tangent to the tab's top at its outer corner (an acute tip the finished-outline audit
    # flags): round every convex corner by 1 mm (an opening), so no tip or feature under 2 mm remains
    g = g.buffer(-1.0, quad_segs=16).buffer(1.0, quad_segs=16)
    return g, (cx, cy, rc)


def ribbon_world(i):
    dx, dy, yaw, h, amp, curl, ph = RIBBONS[i]
    shp, _ = ribbon_shape(h, amp, curl, ph)
    a = math.radians(yaw)
    return (dx, dy), (math.cos(a), math.sin(a)), shp


def ribbon_gap3d(step=1.0):
    """Dense check (gate: nothing collides): the smallest centre-plane distance between any two ribbons' sampled
    surfaces above the crema, minus one sheet thickness (3 mm) = the real air gap between the sheets (mm)."""
    import numpy as np
    clouds = []
    for i in range(len(RIBBONS)):
        (px, py), (dx, dy), shp = ribbon_world(i)
        shp = shp.intersection(box(-200, 0.0, 200, 500))
        b = shp.bounds
        us = np.arange(b[0], b[2] + step, step)
        vs = np.arange(b[1], b[3] + step, step)
        pts = [(u, v) for u in us for v in vs if shp.contains(Point(u, v))]
        for q in G.polys(shp):
            pts += [(p.x, p.y) for p in (q.exterior.interpolate(t) for t in np.arange(0, q.exterior.length, step / 2))]
        a = np.array(pts)
        clouds.append(np.c_[px + a[:, 0] * dx, py + a[:, 0] * dy, a[:, 1]])
    out = {}
    for i in range(len(clouds)):
        for j in range(i + 1, len(clouds)):
            A, B = clouds[i], clouds[j]
            best = 1e9
            for k in range(0, len(A), 400):
                d = np.sqrt(((A[k:k + 400, None, :] - B[None, :, :]) ** 2).sum(-1)).min()
                best = min(best, d)
            out[(i, j)] = round(float(best) - 3.0, 1)
    return out


def ribbon_tops():
    return [round(ribbon_shape(*r[3:])[0].bounds[3], 1) for r in RIBBONS]


# ------------------------------------------------------------------ latte heart, spoon, bean
def heart(cx, cy, w):
    """Latte-art heart (lobes toward +y, so it reads upright from the front), w wide: two round lobes each hulled to a
    single tip. No stem tail (round 2)."""
    r = w * 0.27
    tip = Point(cx, cy - w * 0.60).buffer(0.8, 16)
    lobes = [Point(cx + sgn * w * 0.225, cy + w * 0.08).buffer(r, 64) for sgn in (-1, 1)]
    g = unary_union([unary_union([lb, tip]).convex_hull for lb in lobes])
    return smooth(g, 1.0)


def ellipse(cx, cy, a, b, res=64):
    return affinity.scale(Point(cx, cy).buffer(1.0, res), a, b, origin=(cx, cy))


def spoon_local():
    """Demitasse spoon in local coordinates (x from the bowl tip, 0, to the handle end, SPOON_L). Returns
    (silhouette = walnut under-layer, solid maple top layer with the brass channel, engraved dish on the top)."""
    rt = BOWL_W / 2
    tip = Point(rt, 0.0).buffer(rt, 64)                                   # wide round end at the tip
    neck = Point(BOWL_L - 2.0, 0.0).buffer(2.0, 32)
    bowl = unary_union([tip, neck]).convex_hull                           # teardrop, 25.5 x 15 (1.7 : 1)
    x1 = SPOON_L - HANDLE_W1 / 2
    handle = Polygon([(NECK_X - 2.0, -NECK_W / 2), (NECK_X, -NECK_W / 2), (ROD_X_W0, -HANDLE_W0 / 2),
                      (x1, -HANDLE_W1 / 2), (x1, HANDLE_W1 / 2), (ROD_X_W0, HANDLE_W0 / 2), (NECK_X, NECK_W / 2),
                      (NECK_X - 2.0, NECK_W / 2)])
    cap = Point(x1, 0.0).buffer(HANDLE_W1 / 2, 32)
    sil = unary_union([bowl, handle, cap])
    sil = sil.buffer(2.0, quad_segs=8).buffer(-2.0, quad_segs=8)            # 2 mm fillets at the neck
    slot = box(ROD_X0 - 0.1, -(ROD_D + SC) / 2, ROD_X1 + 0.1, (ROD_D + SC) / 2)   # tight: 3.325 for a 3.175 rod
    top = sil.difference(slot)
    dish = bowl.buffer(-DISH_INSET, quad_segs=16)
    return sil, top, dish


def bean_local():
    base = ellipse(0.0, 0.0, BEAN_A, BEAN_B)
    top = ellipse(0.0, 0.0, BEAN_A - BEAN_INSET, BEAN_B - BEAN_INSET)
    s = [(t, 1.3 * math.sin(math.pi * t / 7.0)) for t in [x * 0.5 - 7.0 for x in range(29)]]
    crease = LineString(s).buffer(1.0, cap_style="round").intersection(top.buffer(-1.2))   # 2.0 mm scored crease
    return base, top, crease


def place(g, x, y, yaw, ox=0.0):
    return affinity.translate(affinity.rotate(affinity.translate(g, -ox, 0.0), yaw, origin=(0, 0)), x, y)


# ------------------------------------------------------------------ build
def build():
    L = layout()
    sx, sy, py = L["sx"], L["sy"], L["py"]
    parts, comps, text_geoms, info = [], [], {}, {}
    foot = {}                                      # world plan footprints per part (for the collision check)
    zs, ztop = cup_z()
    dwx, dwy = sx, sy + DOWEL_DY
    # ---------------- cup
    a = math.radians(HANDLE_YAW)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = math.sin(a), -math.cos(a)
    zh0, zh1 = zs[2] + 1.0, zs[IR - 1]            # handle tenon spans layers 3 .. under the crema bed
    notches = {}
    for k, (st, r, rin, role) in enumerate(CUP):
        z0, z1 = zs[k], zs[k] + T[st]
        g = C(sx, sy, r)
        holes = []
        if rin is not None:
            holes.append(C(sx, sy, rin))
        if k < DOWEL_LAYERS:
            holes.append(C(dwx, dwy, DOWEL_SLIP_R, 48))
        if z1 > zh0 + 0.01 and z0 < zh1 - 0.01:
            q = Polygon([(-0.0, -(HANDLE_T + SC) / 2), (r + 3.0 - HANDLE_U_IN, -(HANDLE_T + SC) / 2),
                         (r + 3.0 - HANDLE_U_IN, (HANDLE_T + SC) / 2), (0.0, (HANDLE_T + SC) / 2)])
            q = affinity.translate(affinity.rotate(q, HANDLE_YAW, origin=(0, 0)), sx + ux * HANDLE_U_IN,
                                   sy + uy * HANDLE_U_IN)
            holes.append(q)
            notches[k] = round(r - HANDLE_U_IN, 1)
        if k in (IR - 1, IR - 2):
            ribs = []
            for (dx, dy, yaw, *_r) in RIBBONS:
                q = box(-(TAB_W + SC) / 2, -(T[OP] + SC) / 2, (TAB_W + SC) / 2, (T[OP] + SC) / 2)
                ribs.append(affinity.translate(affinity.rotate(q, yaw, origin=(0, 0)), sx + dx, sy + dy))
            holes += ribs
            info["rib_slots"] = ribs
        g = g.difference(unary_union(holes)) if holes else g
        nm = f"cup_{k + 1:02d}_{role.replace(' ', '_')}"
        parts.append(Part(nm, st, g, poses=[flat(z0)],
                          note=f"Cup layer {k + 1} ({'walnut' if st.startswith('walnut') else 'maple'} "
                               f"{T[st]} mm), r {r} mm" + (f", ring wall {r - rin:.1f} mm" if rin else "") +
                               (", tenon notch for the handle" if k in notches else "") +
                               (", steam tab slots" if k in (IR - 1, IR - 2) else "") +
                               (", 1/4 in dowel slip hole (0.3 mm clearance)" if k < DOWEL_LAYERS else "") +
                               ". Workshop: glued into the cup stack and sanded flush."))
        foot[nm] = (g, z0, z1)
    info["notch_depth"] = notches
    # crema + heart
    crema_r = CUP[IR][2] - CREMA_CLR
    zc = zs[IR]
    ht = heart(sx, sy + HEART_DY, HEART_W)
    crema = C(sx, sy, crema_r).difference(unary_union([ht] + info["rib_slots"]))
    parts.append(Part("crema", W3, crema, poses=[flat(zc)],
                      note="Walnut crema surface, 3.2 mm below the maple rim; the latte heart is cut through it and "
                           "the steam ribbons' tabs pass through it."))
    parts.append(Part("latte_heart", M3, ht.buffer(-0.05), poses=[flat(zc)],
                      note=f"Maple latte-art heart ({HEART_W:.0f} mm) inlaid through the crema (flush), glued to the "
                           f"crema bed."))
    foot["crema"] = (crema, zc, zc + T[W3])
    foot["latte_heart"] = (ht.buffer(-0.05), zc, zc + T[M3])
    info["crema_top"] = zc + T[W3]
    info["heart_bounds"] = [round(v - o, 1) for v, o in zip(ht.bounds, (sx, sy, sx, sy))]
    # handle
    rmax = max(r for st, r, rin, role in CUP[2:IR])
    vc = (zh0 + zh1) / 2
    hh = zh1 - zh0
    outer = Point(rmax - 2.0, vc).buffer(1.0, 96)
    outer = affinity.scale(outer, HANDLE_REACH + 2.0, hh / 2 + 2.0, origin=(rmax - 2.0, vc))
    outer = outer.intersection(box(rmax - 2.0, zh0, rmax + HANDLE_REACH + 3, zh1 + 3))
    tenon = box(HANDLE_U_IN, zh0, rmax + 1.0, zh1)
    hole_c = (rmax + 4.0 + HANDLE_HOLE_R, vc + 1.0)
    hole = affinity.scale(Point(*hole_c).buffer(1.0, 96), HANDLE_HOLE_R, hh / 2 - 7.5, origin=hole_c)
    hprof = smooth(unary_union([outer, tenon]), 1.5)
    hprof = hprof.intersection(box(HANDLE_U_IN, zh0, 400, zh1 + 10)).difference(hole)
    hpar = []
    for j, off in enumerate((-HANDLE_T / 2, 0.0)):
        hpar.append(Pose((sx + nx * off, sy + ny * off, 0.0), (90.0, 0.0, HANDLE_YAW)))
    parts.append(Part("cup_handle", W6, hprof, poses=hpar,
                      note="Walnut handle, two 6.4 mm laminations glued face to face (12.8 mm thick); its tenon sits "
                           f"in the notches of cup layers 3-{IR - 1}. Workshop-glued (cup sub-assembly)."))
    info["handle"] = dict(rmax=rmax, reach=HANDLE_REACH, hole_r=HANDLE_HOLE_R, zh=(round(zh0, 1), round(zh1, 1)),
                          z_top=round(zh1 + 3, 1), outer_r=round(rmax + HANDLE_REACH + 3, 1))
    # steam ribbons
    for i, (dx, dy, yaw, h, amp, curl, ph) in enumerate(RIBBONS):
        shp, _ = ribbon_shape(h, amp, curl, ph)
        top = shp.bounds[3]
        shp = affinity.translate(shp, 0.0, info["crema_top"])
        parts.append(Part(f"steam_{i + 1}", OP, shp, poses=[vplane(sx + dx, sy + dy, yaw, T[OP])],
                          note=f"Satin opal steam ribbon {i + 1}: rises {top:.0f} mm above the crema and curls; its "
                               f"{TAB_W:.0f} mm tab passes through the crema, the walnut crema bed and cup layer "
                               f"{IR - 1} ({TAB_D:.1f} mm grip) and bottoms on layer {IR - 2}."))
    info["ribbon_tops"] = ribbon_tops()
    info["ribbon_gap3d"] = ribbon_gap3d()
    # ---------------- saucer (stacked rings) + hidden disc + glued dowel
    zf = ZS
    hid = G.text(HIDDEN, FONT, LINE_CAP, sx, sy + HID_BASE, "center", TRACK)
    disc = C(sx, sy, DISC_R - SC / 2).difference(C(dwx, dwy, DOWEL_FIX_R, 48))
    sparts = [
        ("saucer_foot", SF_ST, C(sx, sy, SR_FOOT).difference(C(dwx, dwy, DOWEL_FIX_R, 48)), zf, None,
         "Walnut saucer foot (lifts the saucer: a shadow under its rim); the 1/4 in dowel is GLUED through it and "
         "the disc and bottoms on the maple step."),
        ("saucer_body", W3, C(sx, sy, SR).difference(C(sx, sy, DISC_R + SC / 2)), zf + T[W3], None,
         f"Walnut saucer body: a {2 * DISC_R:.0f} mm pocket for the hidden maple disc."),
        ("hidden_disc", M3, disc, zf + T[W3], hid,
         f"Solid maple disc {2 * DISC_R:.0f} mm inlaid flush in the saucer body (glued on the foot) under the cup "
         f"foot; engraved '{HIDDEN}' ({LINE_CAP} mm caps): seen only when the cup is lifted off."),
        ("saucer_rim", M3, C(sx, sy, SR).difference(C(sx, sy, SR_WELL)), zf + 2 * T[W3], None,
         f"Maple saucer rim ring (raised lip), wall {SR - SR_WELL:.0f} mm; the spoon rests on it."),
    ]
    for nm, st, g, z0, eng, note in sparts:
        parts.append(Part(nm, st, g, engrave=eng, poses=[flat(z0)], note=note))
        foot[nm] = (g, z0, z0 + T[st])
    text_geoms["hidden_disc"] = hid
    comps.append(Component("cup_dowel", "cyl", (DOWEL_R, DOWEL_LEN), "pine", [Pose((dwx, dwy, zf))],
                           note="1/4 in hardwood dowel 22 mm, glued in the saucer only; the cup lifts off it."))
    info["dowel"] = dict(xy=(round(dwx, 1), round(dwy, 1)), z=(round(zf, 1), round(zf + DOWEL_LEN, 1)),
                         into_cup=round(zf + DOWEL_LEN - zs[0], 1),
                         cup_hole_depth=round(sum(T[CUP[k][0]] for k in range(DOWEL_LAYERS)), 1),
                         slip_clearance_mm=round(2 * (DOWEL_SLIP_R - DOWEL_R), 2))
    hb_ = hid.bounds
    info["hidden_text"] = dict(w=round(hb_[2] - hb_[0], 1), h=round(hb_[3] - hb_[1], 1),
                               edge_margin=round(C(sx, sy, DISC_R - SC / 2).exterior.distance(hid), 2),
                               to_dowel=round(C(dwx, dwy, DOWEL_FIX_R).distance(hid), 2),
                               covered_by_foot=C(sx, sy, CUP_FOOT_R).contains(C(sx, sy, DISC_R + SC / 2)))
    # ---------------- spoon on the saucer rim
    z_rim_top = zf + 3 * T[W3]
    th = math.radians(SPOON_THETA)
    mx, my = sx + SPOON_D * math.cos(th), sy + SPOON_D * math.sin(th)
    syaw = SPOON_THETA - 90.0                         # bowl -> handle end
    dxs, dys = math.cos(math.radians(syaw)), math.sin(math.radians(syaw))
    ox, oy = mx - dxs * SPOON_L / 2, my - dys * SPOON_L / 2   # bowl tip
    sil, stop, dish = spoon_local()
    sil_w, stop_w, dish_w = place(sil, ox, oy, syaw), place(stop, ox, oy, syaw), place(dish, ox, oy, syaw)
    parts += [Part("spoon_under", W3, sil_w, poses=[flat(z_rim_top)],
                   note="Walnut demitasse-spoon under-layer (the full spoon outline); rests on the saucer rim at "
                        "both ends (glued)."),
              Part("spoon_top", M3, stop_w, engrave=dish_w, poses=[flat(z_rim_top + T[W3])],
                   note=f"Solid maple spoon top: a teardrop bowl ({BOWL_L} x {BOWL_W} mm) with a shallow raster-"
                        f"engraved dish ({dish.area / 645.16:.2f} sq in) and a 3.325 mm channel for the 35 mm brass "
                        f"rod down the handle's centreline.")]
    text_geoms["spoon_top"] = dish_w
    foot["spoon_under"] = (sil_w, z_rim_top, z_rim_top + T[W3])
    foot["spoon_top"] = (stop_w, z_rim_top + T[W3], z_rim_top + 2 * T[W3])
    rx0 = ROD_X0
    comps.append(Component("brass_spoon_rod", "cyl", (ROD_D / 2, ROD_X1 - ROD_X0), "brass",
                           [Pose((ox + dxs * rx0, oy + dys * rx0, z_rim_top + T[W3] + ROD_D / 2 - 0.0125),
                                 (0.0, 90.0, syaw))],
                           note="1/8 in polished brass rod, 35 mm, epoxied in the spoon handle's channel (flush): "
                                "an inlay stripe, the metal-look."))
    ring = C(sx, sy, SR).difference(C(sx, sy, SR_WELL))
    info["spoon"] = dict(len=SPOON_L, dish_sqin=round(dish.area / 645.16, 2), bowl=(BOWL_L, BOWL_W),
                         rod_mm=ROD_X1 - ROD_X0, rests_on_rim_mm2=round(sil_w.intersection(ring).area, 0),
                         ends_r=[round(math.hypot(px - sx, py_ - sy), 1) for px, py_ in
                                 ((ox, oy), (ox + dxs * SPOON_L, oy + dys * SPOON_L))],
                         inner_r=round(Point(sx, sy).distance(sil_w), 1), z=(round(z_rim_top, 1),
                                                                             round(z_rim_top + 2 * T[W3], 1)))
    # ---------------- coffee beans on the maple step
    bb, bt, bc = bean_local()
    bposes0 = [Pose((sx + dx, sy + dy, ZS), (0.0, 0.0, yaw)) for dx, dy, yaw in BEANS]
    bposes1 = [Pose((sx + dx, sy + dy, ZS + T[W3]), (0.0, 0.0, yaw)) for dx, dy, yaw in BEANS]
    parts += [Part("bean_base", W3, bb, poses=bposes0,
                   note=f"Walnut coffee bean, lower layer ({2 * BEAN_A:.0f} x {2 * BEAN_B:.0f} mm), x3, glued on the "
                        f"maple step."),
              Part("bean_top", W3, bt, engrave=bc, poses=bposes1,
                   note="Walnut coffee bean, upper layer (1.8 mm inset: a domed edge) with the scored S-crease "
                        "(2 mm engraved), x3.")]
    text_geoms["bean_top"] = bc
    bean_w = []
    for k, (dx, dy, yaw) in enumerate(BEANS):
        g0 = place(bb, sx + dx, sy + dy, yaw)
        foot[f"bean_{k + 1}_base"] = (g0, ZS, ZS + T[W3])
        foot[f"bean_{k + 1}_top"] = (place(bt, sx + dx, sy + dy, yaw), ZS + T[W3], ZS + 2 * T[W3])
        bean_w.append(g0)
    info["beans"] = dict(gaps=[round(bean_w[i].distance(bean_w[j]), 1) for i, j in ((0, 1), (0, 2), (1, 2))],
                         to_saucer_r=[round(Point(sx, sy).distance(g) - SR, 1) for g in bean_w],
                         cluster_mm=[round(v, 1) for v in (lambda b: (b[2] - b[0], b[3] - b[1]))(
                             unary_union(bean_w).bounds)])
    # ---------------- base
    plinth = rrect(-PX, -py, PX, py, 10.0)
    step = rrect(-PX + STEP_IN, -py + STEP_IN, PX - STEP_IN, py - STEP_IN, 8.0)
    txt = L["txt"]
    text_geoms["base_step"] = txt
    parts += [
        Part("base_plinth", PL_ST, plinth, poses=[flat(Z_PL)], note=f"Walnut plinth {2 * PX:.0f} x {2 * py:.0f}."),
        Part("base_step", M3, step, engrave=txt, poses=[flat(Z_MS)],
             note=f"Maple step, inset {STEP_IN:.0f} mm: '{NAME}' ({NAME_CAP} mm caps) / '{LINE2}' ({LINE_CAP} mm "
                  f"caps), Fraunces Medium, engraved dark on its front ledge."),
    ]
    foot["base_plinth"] = (plinth, Z_PL, Z_MS)
    foot["base_step"] = (step, Z_MS, Z_ST)
    step_in = step.buffer(-4.0)
    info["beans"]["inside_step_4mm"] = [step_in.contains(g) for g in bean_w]
    info["beans"]["to_text_mm"] = [round(g.distance(L["txt"]), 1) for g in bean_w]
    tb = txt.bounds
    info["text"] = text_geoms
    info["text_margins"] = dict(front=round(tb[1] - L["ym"], 1), left=round(tb[0] - (-PX + STEP_IN), 1),
                                right=round(PX - STEP_IN - tb[2], 1),
                                to_saucer=round(C(sx, sy, SR).distance(txt), 1),
                                name_desc_to_line2=L["desc_clear"])
    # ---------------- collision check (flat parts: plan overlap where z ranges overlap)
    clash = []
    names = list(foot)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            g1, a0, a1 = foot[names[i]]
            g2, b0, b1 = foot[names[j]]
            if min(a1, b1) - max(a0, b0) > 0.01:
                ar = g1.intersection(g2).area
                if ar > 0.5:
                    clash.append((names[i], names[j], round(ar, 1)))
    info["flat_clash"] = clash
    # the sanded cup (frustum per ring, r_{k-1} -> r_k) against the spoon
    info["steam_top"] = round(info["crema_top"] + max(info["ribbon_tops"]), 1)
    info["layout"] = dict(py=py, base=(2 * PX, 2 * py), saucer=(round(sx, 1), round(sy, 1)), cup_top=round(ztop, 1),
                          crema_top=round(info["crema_top"], 1), steam_top=info["steam_top"],
                          text_block_h=round(L["hb"], 1))
    return parts, comps, info


# ------------------------------------------------------------------ costing extras (runtime only)
EXTRAS_COST = 8.10
EXTRAS = (EXTRAS_COST, "1/8 in polished brass rod 35 mm (~$0.45), 1/4 in hardwood dowel 22 mm (~$0.05), wood glue "
                       "+ acrylic-safe CA + 5-min epoxy sachets (~$1.40), 4 felt pads (~$0.40), 220 x 220 x 210 box + "
                       "foam insert (~$5.20), card (~$0.30), misc (~$0.30) (ESTIMATE)")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def text_lines():
    return [(NAME, NAME_CAP), (LINE2, LINE_CAP)]


ASSEMBLY = [
    "WORKSHOP (ships as one sub-assembly): glue cup layers 1-9 on a 1/4 in jig pin through the slip holes and the "
    "handle notches lined up; clamp; sand the stack into one smooth curve (each ring from the ring below's radius to "
    "its own), round over the rim and the foot only; glue the handle laminations and the tenon into the notches; glue "
    "the maple heart into the crema and the crema into the rim; oil.",
    "Customer: peel the masking. Sort: base (2), saucer (4 + dowel), cup (one piece), steam (3), spoon (2 + brass "
    "rod), beans (6).",
    "Base: glue the maple step centred on the walnut plinth (4 mm reveal all round); clamp 20 min.",
    "Saucer: glue the body on the foot; glue the engraved maple disc into its pocket (on the foot); glue the rim "
    "ring. Glue the saucer foot on the maple step where the 1:1 placement card shows it, then glue the 1/4 in dowel "
    "down through the disc and the foot onto the step (it stands 15.6 mm proud).",
    "Cup: set the cup on the dowel (handle to the right): it seats on the disc. Do NOT glue it - it lifts off.",
    "Steam: a drop of CA in each crema slot; push each opal ribbon's tab home (short ribbon left, tall centre-back, "
    "middle right).",
    "Spoon: epoxy the brass rod in the maple layer's channel; glue the maple layer on the walnut; glue the spoon on "
    "the saucer rim, bowl toward the right.",
    "Beans: glue each upper layer on its lower; glue the three beans on the maple step right of the saucer, per "
    "the placement card.",
    "Felt pads under the plinth.",
]
WORKSHOP_MIN = 17      # pick, check, pack 6 + glue / sand / handle the cup sub-assembly 11
CUSTOMER_MIN = 30      # customer assembly (base clamp runs in parallel with the saucer and the spoon)
ASSEMBLY_MIN = WORKSHOP_MIN + CUSTOMER_MIN


@product
def espresso_cup_sculpture():
    parts, comps, info = build()
    n_pieces = sum(len(G.polys(p.shape)) * p.qty for p in parts)
    lay = info["layout"]
    summary = (f"Espresso cup sculpture: an oversized espresso cup and saucer built as stacked rings of solid maple "
               f"with a walnut foot and band, sanded into one smooth curve, with a walnut crema, an inlaid maple latte "
               f"heart and a thick walnut handle; three satin-opal acrylic steam ribbons curl above it. The cup lifts "
               f"off its dowel to reveal a hidden engraved date. A walnut-and-maple spoon with a brass inlay rests on "
               f"the saucer and three walnut coffee beans lie on the maple step of a walnut / maple base engraved with the "
               f"name. About {lay['base'][0]:.0f} x {lay['base'][1]:.0f} mm base, "
               f"{lay['steam_top']:.0f} mm tall.")
    return Product(
        SLUG, "Espresso Cup Sculpture", PRICE, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["1 x 1/8 in polished brass rod, 35 mm (spoon inlay stripe)",
                  "1 x 1/4 in hardwood dowel, 22 mm (glued in the saucer foot and disc; the cup lifts off it)",
                  "Wood glue 10 ml + acrylic-safe CA 3 g + 5-minute epoxy 2 g; 4 felt pads"],
        assembly=ASSEMBLY,
        sample_text=f"{NAME} / {LINE2} (maple step); hidden under the cup: {HIDDEN}",
        personalization=(f"Name: 11 mm caps, up to {NAME_MAX} characters, Fraunces Medium, never shrunk; a name that "
                         f"does not fit goes to NEEDS_REVIEW. Title line: 9.5 mm caps, up to {LINE_MAX} characters, "
                         f"default '{LINE2}'. Hidden date under the cup: 9.5 mm caps, up to {HIDDEN_MAX} characters. Every business name goes to NEEDS_REVIEW "
                         f"(chain / trademark check); never rejected, never auto-accepted. No logos ever."),
        process_notes=(f"{len(parts)} distinct parts, {n_pieces} pieces. Price is a costed estimate (ESTIMATE rates, "
                       f"QUOTE PENDING, rule 42); customer text is costed at the longest allowed ({NAME_MAX} / "
                       f"{LINE_MAX} / {HIDDEN_MAX} characters). Build the model with espresso_cup_sculpture_build.py "
                       f"(names the steam material acrylic_opal_3, the costed stock).\n\n"
                       f"## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
                       f"| Order text checked (personalize.py --csv: personalization.json + the kit's personalize() "
                       f"hook); every business name, chain word or TM/(R)/(C) -> NEEDS_REVIEW.csv; passing orders get "
                       f"their personalised base_step + hidden_disc files and a packing slip | Automated |\n"
                       f"| Cut + engrave every part (solid walnut / maple, satin opal acrylic) on one order | "
                       f"Fabricator (Pololu-type laser route) |\n"
                       f"| Cup sub-assembly: glue the 9 rings on a jig pin, sand to one curve, round over rim and foot, "
                       f"glue handle + crema + heart, oil; pick / check / pack ({WORKSHOP_MIN} min) | Workshop |\n"
                       f"| Brass rod (1/8 in cut to 35 mm), 1/4 in dowel (22 mm), glues, felt, box + foam, card with "
                       f"the 1:1 placement diagram | Hardware supplier -> workshop, in bulk |\n"
                       f"| Base, saucer + disc + dowel, steam, spoon, beans; the cup is set on its dowel, not glued "
                       f"({CUSTOMER_MIN} min) | Customer |\n\n"
                       f"Still needs Andrew's hands: supplier quotes for the solid-wood and opal stock (rule 42), a "
                       f"first-article check of the 0.3 mm cup slip fit and the 3.325 mm brass channel, the cup-sanding "
                       f"jig, the placement card artwork, and approving NEEDS_REVIEW rows."))


def personalize(fields, outdir=None):
    """personalize.py hook: rebuilds the engraved maple step (name + title line) and the hidden maple disc for one
    order. Checks: layout (fixed caps, never shrunk: both lines within the step with >= 6 mm side margins and the
    front margin >= 6 mm, the hidden text inside the disc and clear of the dowel by >= 2 mm, lengths within the
    maxima) and no_marks (deny_hit on name, line, hidden and kind). Any failure is NEEDS_REVIEW, never REJECT.
    Writes no files."""
    global NAME, LINE2, HIDDEN
    keep = (NAME, LINE2, HIDDEN)
    name = (fields.get("name") or "").strip() or keep[0]
    line = (fields.get("line") or "").strip() or keep[1]
    hidden = (fields.get("hidden") or "").strip() or keep[2]
    hits = {}
    for k, f, v in (("name", "name", name), ("line", "line", line), ("hidden", "hidden", hidden),
                    ("kind", "kind", fields.get("kind"))):
        h = deny_hit(v, f)
        if h:
            hits[k] = h
    NAME, LINE2, HIDDEN = name, line, hidden
    try:
        parts, _, info = build()
        mg, ht = info["text_margins"], info["hidden_text"]
        layout = (len(name) <= NAME_MAX and len(line) <= LINE_MAX and len(hidden) <= HIDDEN_MAX and
                  min(mg["left"], mg["right"]) >= SIDE_MIN - 0.01 and mg["front"] >= 6.0 - 0.01 and
                  mg["to_saucer"] >= TEXT_TO_SAUCER - 0.01 and mg["name_desc_to_line2"] >= 1.0 and
                  ht["edge_margin"] >= 2.0 and ht["to_dowel"] >= 2.0)
        out = [p for p in parts if p.name in ("base_step", "hidden_disc")]
    finally:
        NAME, LINE2, HIDDEN = keep
    status = "OK" if (layout and not hits) else "NEEDS_REVIEW"
    return dict(parts=out, status=status, caps={"name": NAME_CAP, "line": LINE_CAP, "hidden": LINE_CAP},
                checks={"layout": bool(layout), "no_marks": not hits},
                info=dict(deny_hits=hits, margins=mg, hidden=ht))


def selftest():
    """Personalization self-test (no files written): [(case, expected, got, ok, hits)]."""
    cases = [
        ("sample order", dict(name="Rosa Delgado", line="BARISTA CHAMPION", hidden="2026"), "OK"),
        ("person + year line", dict(name="Marcus Bell", line="EST. 2026", hidden="6.14"), "OK"),
        ("typed cafe name", dict(name="Juniper & Bean", line="EST. 2026"), "NEEDS_REVIEW"),
        ("typed chain name", dict(name="Starbucks Reserve", line="EST. 2026"), "NEEDS_REVIEW"),
        ("kind = business", dict(name="Ana Ruiz", line="EST. 2026", kind="business"), "NEEDS_REVIEW"),
        ("non-generic title line", dict(name="Ana Ruiz", line="Blue Door Cafe"), "NEEDS_REVIEW"),
        ("title line too long (never shrunk)", dict(name="Ana Ruiz", line="LATTE ART CHAMPION 2026"),
         "NEEDS_REVIEW"),
        ("name too long (never shrunk)", dict(name="Maximiliana Featherstonehaugh", line="BARISTA CHAMPION"),
         "NEEDS_REVIEW"),
        ("hidden too long", dict(name="Rosa Delgado", line="BARISTA CHAMPION", hidden="JUNE 14"), "NEEDS_REVIEW"),
        ("TM mark", dict(name="Rosa Delgado\u2122", line="BARISTA CHAMPION"), "NEEDS_REVIEW"),
    ]
    out = []
    for nm, f, exp in cases:
        r = personalize(f)
        out.append((nm, exp, r["status"], r["status"] == exp and r["status"] != "REJECT", r["info"]["deny_hits"]))
    return out


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        res = selftest()
        for r in res:
            print(("PASS " if r[3] else "FAIL ") + f"{r[0]:38} expected {r[1]:13} got {r[2]:13} {r[4]}")
        print("SELFTEST", "PASS" if all(r[3] for r in res) else "FAIL")
        sys.exit(0)
    parts, comps, info = build()
    print(len(parts), "parts", sum(p.qty for p in parts), "pieces")
    for p in parts:
        b = p.shape.bounds
        print(f"  {p.name:22} {p.material:16} x{p.qty} {b[2] - b[0]:6.1f} x {b[3] - b[1]:6.1f}  "
              f"rings {sum(1 + len(q.interiors) for q in G.polys(p.shape))}  web/openings/necks {min_web(p.shape)}  "
              f"pieces {len(G.polys(p.shape))}")
    fails = []
    for p in parts:
        w, op, nk = min_web(p.shape)
        if w < 2.0 or op or nk:
            fails.append((p.name, w, op, nk))
    sxy = info["layout"]["saucer"]
    crema_c = C(sxy[0], sxy[1], CUP[IR][2] - CREMA_CLR)
    edge = [round(crema_c.exterior.distance(q), 2) for q in info["rib_slots"]]
    if not all(crema_c.contains(q) for q in info["rib_slots"]) or min(edge) < 2.0:
        fails.append(("rib_slots_to_crema_edge", edge))
    for p in parts:      # every hole a part should have is a separate ring (a slot merged into a notch is a FAIL)
        if p.name in ("cup_07_body", "cup_08_crema_bed", "crema"):
            want = 1 + len(RIBBONS) + (1 if p.name == "crema" else 0)
            got = sum(1 + len(q.interiors) for q in G.polys(p.shape))
            if got != want:
                fails.append((p.name + " rings", got, "expected", want))
    print("GATE 2 mm (finished cut outline of every part: web >= 2, no closing openings, no necks):",
          "PASS" if not fails else f"FAIL {fails}", "| rib slot to crema edge", edge)
    for k in ("layout", "text_margins", "notch_depth", "handle", "heart_bounds", "ribbon_tops", "ribbon_gap3d",
              "dowel", "hidden_text", "spoon", "beans", "flat_clash"):
        print(k, info[k])
