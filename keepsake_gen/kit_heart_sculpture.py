"""heart-sculpture (anchor-class rebuild, family 11 "Workplace and civic", REBUILD_PLAN section 11). MIDCHECK build.

A NEW kit. It replaces the flat cath-lab-trace-block (a birch desk sign with a gold ECG line); that kit's files are
not read or touched.

"An anatomical layered heart with acrylic arteries and a gold ECG ribbon." A keepsake for cath-lab, cardiology and
nursing teams (a team anniversary, a retirement, a unit milestone).
  * HERO: a stylised but anatomically legible heart (front view, apex down and to the viewer's right), standing free
    on a stepped two-wood base. It is a laminated relief 4 levels deep (22.4 mm): a solid walnut back silhouette (a
    2 mm walnut keyline shows round every edge), then the great vessels and chambers in solid maple and walnut, then
    stepped maple domes for the ventricles and the pulmonary trunk. Back to front (rule 52):
      L0 walnut back (all) -> L1 aorta arch / ventricles / pulmonary filler (maple), right atrium + SVC / left
      auricle (walnut) -> L2 ventricle domes, pulmonary trunk, second aorta lamination (maple), right auricle
      (walnut) -> L3 dome insets and the pulmonary trunk's top lamination (maple).
  * ACRYLIC ARTERIES (translucent ruby, one stock colour): the coronary arteries (LAD with two diagonals; RCA with an
    acute marginal) lie in grooves cut between the maple domes, and the three arch branches (brachiocephalic, left
    carotid, left subclavian) rise out of the top of the arch.
  * GOLD ECG RIBBON (gold mirror, the metal-look): an ECG trace drawn round a circle behind the heart, PQRST complexes
    pointing outward. HOOK: it is not glued - its two feet drop into slots in the base and it lifts out.
  * BASE: walnut plinth / maple step / walnut stage, with a walnut nameplate on the maple step's front ledge (name
    11 mm caps over the line 9.5 mm caps, Fraunces Medium, dark engraving).

GUARDRAIL: no hospital, agency or society seals or logos, ever; no medical claims. Any hospital / health-system /
society word, and any non-standard second line, goes to NEEDS_REVIEW (never rejected, never auto-accepted).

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

SLUG = "heart-sculpture"
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
_KROOT = os.path.normcase(os.path.abspath(ROOT))
for _d in (os.path.join(ROOT, "05_3D_Models", SLUG), os.path.join(ROOT, "06_Production_Files", SLUG)):
    assert os.path.normcase(os.path.abspath(_d)).startswith(_KROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ materials (house prefixes; RUNTIME ONLY, ESTIMATE)
# Solid hardwood wherever an edge shows (ply would show pale core plies on every cut edge: gate line 2). Rates are the
# anchor peers' runtime ESTIMATES (ply + 40 %); costing.py / RATES are never edited. Light wood = solid maple (ESTIMATE).
for key, t, label, rate in [
        ("walnut_solid_6", 6.4, 'Solid black walnut 1/4" (6.4 mm), S2S, not ply', (14.0, 0.25, "walnut ply $10 + 40 %")),
        ("walnut_solid_3", 3.2, 'Solid black walnut 1/8" (3.2 mm), S2S, not ply', (11.0, 0.15, "walnut ply $8 + 40 %")),
        ("maple_solid_6", 6.4, 'Solid hard maple 1/4" (6.4 mm), S2S, not ply', (14.0, 0.25, "maple ply $10 + 40 %")),
        ("maple_solid_3", 3.2, 'Solid hard maple 1/8" (3.2 mm), S2S, not ply', (11.0, 0.15, "maple ply $8 + 40 %"))]:
    MATERIALS.setdefault(key, dict(t=t, label=label, render=key.split("_")[0], laser=True))
    costing.RATES.setdefault(key, ("Pololu", rate[0], rate[1], f"ESTIMATE, QUOTE PENDING (rule 42; solid hardwood: "
                                                               f"{rate[2]}; set at runtime)", "estimate"))
MATERIALS.setdefault("acrylic_ruby_3", dict(
    t=3.0, label="Cast acrylic, translucent red (ruby) 3 mm, through-tinted (Ponoko stock colour)",
    render="acrylic_clear", laser=True))
costing.RATES.setdefault("acrylic_ruby_3", ("Ponoko", 6.0, 0.15, "ESTIMATE, QUOTE PENDING (rule 42; COSTING.md "
                                                                 "coloured cast acrylic 3 mm, as the key-to-city "
                                                                 "peer; set at runtime)", "ponoko"))
QUOTE_PENDING = ["walnut_solid_6", "walnut_solid_3", "maple_solid_6", "maple_solid_3", "acrylic_ruby_3",
                 "acrylic_gold_3 (house ESTIMATE)"]
W6, W3, M6, M3, RB, GM = "walnut_solid_6", "walnut_solid_3", "maple_solid_6", "maple_solid_3", "acrylic_ruby_3", \
    "acrylic_gold_3"
T = {W6: 6.4, W3: 3.2, M6: 6.4, M3: 3.2, RB: 3.0, GM: 3.0}
# acrylic colours: ruby + gold mirror = 2 (house max 3)

# ------------------------------------------------------------------ personalization (defaults = sample order)
NAME = "Priya Shah, RN"
LINE2 = "CATH LAB \u00b7 10 YEARS"
NAME_MAX, LINE_MAX = 18, 20              # longest text personalization allows (the cost is billed on these)
NAME_CAP, LINE_CAP = 12.0, 9.5           # fix 6: name 12 mm caps; every engraved line >= 9.5 mm caps (rule 14)
LINE_GAP = 6.0                           # name baseline to line-2 cap top
FONT = "fraunces_medium"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))
PRICE = 278                              # heart_sculpture_cost.py: lowest whole $ with >= 52 % at batch 10

INSTITUTION_PATTERNS = [r"\bHOSPITALS?\b", r"\bMEDICAL\b", r"\bMED\.?\s*CT?R\b", r"\bHEALTH", r"\bCLINIC",
                        r"\bUNIVERSITY\b", r"\bCOLLEGE\b", r"\bINSTITUTE\b", r"\bFOUNDATION\b", r"\bSOCIETY\b",
                        r"\bASSOCIATION\b", r"\bACADEMY\b", r"\bCENTER\b", r"\bCENTRE\b", r"\bINFIRMARY\b",
                        r"\bREGIONAL\b", r"\bMEMORIAL\b", r"\bSAINT\b", r"\bST\.?\s", r"\bMAYO\b", r"\bKAISER\b",
                        r"\bAHA\b", r"\bACC\b", r"\bSCAI\b", r"\bHRS\b", r"\bVA\b", r"\bNHS\b", r"\bU OF\b",
                        r"\bINC\b", r"\bLLC\b", r"\u2122", r"\u00ae", r"\u00a9", r"\bTM\b"]
CLAIM_PATTERNS = [r"\bCURES?\b", r"\bHEALS?\b", r"\bSAVES? LIVES\b", r"\bBEST\b", r"\b#\s*1\b", r"\bNO\.?\s*1\b",
                  r"\bTOP\b", r"\bCERTIFIED\b", r"\bACCREDITED\b"]
GENERIC_LINE = re.compile(r"^\s*(CATH LAB|CARDIOLOGY|CARDIAC (CATH|CARE|NURSING|UNIT)|HEART TEAM|CVICU|CCU|EP LAB|"
                          r"NURSING|TELEMETRY|ECHO LAB|CARDIAC REHAB|THANK YOU|WITH THANKS)?\s*[\u00b7\-\u2013\u2014,:|/.]?"
                          r"\s*((\d+|ONE|FIVE|TEN|TWENTY)\s+YEARS?|(19|20)\d\d(\s*[\-\u2013]\s*(19|20)\d\d)?|"
                          r"SINCE\s+(19|20)\d\d|EST\.?\s*(19|20)\d\d|RETIRED\s+(19|20)\d\d)?\s*$")


def deny_hit(text, field=None):
    """The reason a customer string must be reviewed, or None. Never a rejection: a hit means NEEDS_REVIEW."""
    raw = (text or "").strip()
    if not raw:
        return None
    up = raw.upper()
    for p in INSTITUTION_PATTERNS:
        if re.search(p, up):
            return "hospital / institution / society word " + p.replace("\\b", "") + " (no seals or names unchecked)"
    for p in CLAIM_PATTERNS:
        if re.search(p, up):
            return "possible claim word " + p.replace("\\b", "")
    if field == "line" and not GENERIC_LINE.match(up):
        return "non-standard second line (check for a hospital name or a claim)"
    return None


# ------------------------------------------------------------------ helpers
def smooth(g, r=0.8):
    return g.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)


def rrect(x0, y0, x1, y1, r):
    return box(x0, y0, x1, y1).buffer(-r).buffer(r, quad_segs=16)


def flat(z):
    return Pose((0.0, 0.0, z))


def catmull(pts, closed=True, n=12):
    """Closed (or open) Catmull-Rom spline through pts -> list of points."""
    P = list(pts)
    out = []
    m = len(P)
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0 = P[(i - 1) % m] if closed else P[max(i - 1, 0)]
        p1, p2 = P[i], P[(i + 1) % m]
        p3 = P[(i + 2) % m] if closed else P[min(i + 2, m - 1)]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    if not closed:
        out.append(P[-1])
    return out


def blob(pts):
    return Polygon(catmull(pts)).buffer(0)


def tube(pts, w, cap="round"):
    """A vessel: open spline centreline buffered to width w."""
    return LineString(catmull(pts, closed=False)).buffer(w / 2, quad_segs=16, cap_style=cap, join_style="round")


def ktext(s, cap, y):
    """One centred line of FONT text; the word space after a period / middle dot is tightened (no stray-dot gaps)."""
    sc = cap / G._cap_height(FONT)
    _, sp = G._glyph_geom(FONT, " ")
    words, pieces, pen = s.split(" "), [], 0.0
    for k, w in enumerate(words):
        if k:
            pen += sp * sc * (0.6 if words[k - 1] in ("\u00b7",) or w == "\u00b7" else 1.0)
        if w:
            pieces.append(G.text(w, FONT, cap, pen, y, "left", 0.0))
            pen += sum(G._glyph_geom(FONT, ch)[1] for ch in w) * sc
    return affinity.translate(unary_union(pieces), -pen / 2, 0.0)


def open1(g, r=1.05):
    """Finished-outline fix (gate line 3): round every convex corner and drop any tip or bar under 2 mm (an opening
    with r > 1 mm), so seam cuts leave no acute slivers. Pieces under 20 mm2 are dropped."""
    g = g.buffer(-r, quad_segs=16).buffer(r, quad_segs=16)
    return unary_union([q for q in G.polys(g) if q.area > 20.0])


def min_web(shape, w=2.0):
    """ADVISORY only (the gate of record is 09_Ideabook/briefs/sliver_audit/sliver_audit.py on the DXFs)."""
    e = shape.buffer(-w / 2 + 0.01, quad_segs=8)
    necks = len(G.polys(e)) - len(G.polys(shape))
    return necks


# ------------------------------------------------------------------ anatomy (local u right, v up; unscaled design units)
S = 0.80                                   # design units -> mm
LIFT = 30.0                                # the heart floats this far (design units) above the stage on two vessels
KEY = 2.0                                  # walnut keyline round the back silhouette (mm)
SEAM = 1.4                                 # shadow seam between neighbouring pieces on one level (mm)

# design units, heart frame BEFORE the lift (v = -LIFT is the stage top)
VENT = [(-44, 76), (-50, 56), (-47, 36), (-37, 20), (-18, 9), (6, 3), (30, -1), (41, -5), (47, -9), (52, -3), (57, 9), (60, 24),
        (61, 48), (56, 72), (46, 90), (34, 100), (18, 104), (0, 100), (-18, 93), (-34, 85)]
RA = [(-40, 40), (-58, 30), (-74, 39), (-83, 60), (-82, 85), (-73, 102), (-60, 111), (-46, 112), (-38, 104),
      (-36, 90), (-40, 70)]
# round 2 (fix 3): the right auricle is a rounded, scalloped ear lapping the aorta root (no beak)
RAUR = [(-45, 100), (-48, 110), (-43, 119), (-34, 124), (-26, 121), (-21, 124), (-15, 119), (-17, 111), (-24, 106),
        (-33, 103), (-40, 98)]
SVC = [(-58, 100), (-57, 118), (-56, 134)]            # round 2: shorter, its top cut obliquely
SVC_CUT_DEG = 24.0
IVC = [(-55, 46), (-58, 24), (-57, 2), (-52, -16), (-49, -40)]   # round 2: its own piece, curved and tapered
W_IVC0, W_IVC1 = 15.0, 11.0
DESC = [(16, 30), (16, 0), (16, -40)]      # descending aorta: BACK LEVEL ONLY (reads as passing behind)
AORTA = [(-12, 92), (-15, 118), (-11, 140), (0, 156), (16, 162), (32, 156), (42, 140), (46, 120), (46, 98)]
PA = [(4, 94), (8, 110), (16, 124), (30, 132), (46, 134), (60, 128)]
PA_R = [(10, 126), (-10, 131), (-34, 129)]  # right pulmonary artery, behind the ascending aorta
LAA = [(40, 98), (48, 112), (60, 118), (69, 110), (67, 97), (56, 91)]
# arch branches (fix 5): (root in design units, direction deg, length mm, root width mm, tip width mm, end-cut deg)
BRANCHES = [((-6, 150), 107.0, 28.0, 10.0, 6.8, 28.0), ((8, 157), 93.0, 27.0, 9.2, 6.2, -22.0),
            ((22, 155), 74.0, 25.0, 9.6, 6.4, -30.0)]
LAD = [(21, 103), (27, 80), (32, 56), (37, 30), (41, 6), (44, -9)]
DIAG = [[(28, 79), (38, 72), (52, 66)], [(34, 50), (44, 42), (57, 36)]]
RCA = [(-24, 94), (-36, 84), (-44, 66), (-47, 46), (-40, 26), (-26, 13)]
MARG = [(-46, 52), (-34, 38), (-16, 26)]
W_AORTA, W_SVC, W_DESC, W_PA, W_PAR = 24.0, 16.0, 19.0, 22.0, 15.0   # vessel widths (design units)
W_LAD, W_DIAG, W_RCA = 4.6, 3.8, 4.6        # artery widths (mm, final)
GROOVE = 1.6                                 # groove clearance each side of an artery (mm)
STRIA_W = 2.0                                # engraved myocardial striations: 2.0 mm strokes (house engraving floor)


def scp(pts):
    return [(S * u, S * (v + LIFT)) for u, v in pts]


def sline(pts, w_mm, cap="round"):
    return LineString(catmull(scp(pts), closed=False)).buffer(w_mm / 2, quad_segs=16, cap_style=cap,
                                                              join_style="round")


def taper_line(pts, w0, w1):
    """Open spline centreline (final mm) buffered with a width running linearly from w0 to w1."""
    c = catmull(pts, closed=False, n=10)
    tot = LineString(c).length
    acc, segs = 0.0, []
    for i in range(len(c) - 1):
        a, b = c[i], c[i + 1]
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        w = w0 + (w1 - w0) * (acc + ln / 2) / tot
        segs.append(LineString([a, b]).buffer(w / 2, quad_segs=12))
        acc += ln
    return unary_union(segs)


def branch(root, ang, length, w0, w1, cut):
    """A tapered arch branch (final mm): straight, root width w0 -> tip w1, its end cut obliquely by `cut` deg."""
    a = math.radians(ang)
    d = (math.cos(a), math.sin(a))
    n = (-d[1], d[0])
    x0, y0 = root
    x1, y1 = x0 + d[0] * length, y0 + d[1] * length
    k = math.tan(math.radians(cut)) * w1 / 2
    return Polygon([(x0 + n[0] * w0 / 2, y0 + n[1] * w0 / 2), (x1 + n[0] * w1 / 2 + d[0] * k, y1 + n[1] * w1 / 2 + d[1] * k),
                    (x1 - n[0] * w1 / 2 - d[0] * k, y1 - n[1] * w1 / 2 - d[1] * k),
                    (x0 - n[0] * w0 / 2, y0 - n[1] * w0 / 2)])


def anatomy():
    """Final-mm local shapes (u right, v up from the stage top)."""
    A = {}
    for k, pts in (("vent", VENT), ("ra", RA), ("raur", RAUR), ("laa", LAA)):
        A[k] = Polygon(catmull(scp(pts))).buffer(0)
    A["raur"] = A["raur"].buffer(-3.0, quad_segs=16).buffer(3.0, quad_segs=16)   # round 3: no beak
    for k, pts, w in (("desc", DESC, W_DESC), ("aorta", AORTA, W_AORTA), ("pa", PA, W_PA), ("pa_r", PA_R, W_PAR)):
        A[k] = sline(pts, S * w)
    svc = sline(SVC, S * W_SVC, cap="flat")
    tu, tv = scp(SVC)[-1]
    t = math.tan(math.radians(SVC_CUT_DEG))
    A["svc"] = svc.intersection(Polygon([(tu - 40, tv - 40 * t - 0), (tu + 40, tv + 40 * t), (tu + 40, -100),
                                         (tu - 40, -100)]))
    A["ivc"] = taper_line(scp(IVC), S * W_IVC0, S * W_IVC1)
    A["branches"] = unary_union([branch(scp([r])[0], ang, ln, w0, w1, c) for r, ang, ln, w0, w1, c in BRANCHES])
    A["lad"] = unary_union([sline(LAD, W_LAD), sline(MARG, W_DIAG), sline(RCA, W_RCA)])   # level-2 coronaries
    A["diag"] = unary_union([sline(d, W_DIAG) for d in DIAG])                              # on the LV's level 2
    lad_ext = scp([(21 - 3, 103 + 40)] + LAD + [(46, -50)])
    A["lv_side"] = Polygon(lad_ext + [(300, -300), (300, 300)]).buffer(0)                   # right of the LAD
    seat = box(-500, 0.0, 500, 500)
    for k in list(A):
        if k != "lv_side":
            A[k] = A[k].intersection(seat)
    return A


def striations(region, seed):
    """Engraved myocardial fibres: arcs about a centre up and right of the heart, so they run obliquely down toward
    the apex and visibly curve; three lengths (about 9 / 15 / 23 mm) with irregular spacing, kept 2.5 mm inside the
    region. 2.0 mm strokes with round ends."""
    import random
    rnd = random.Random(seed)
    cx, cy = 95.0, 178.0
    inner = region.buffer(-2.5 - STRIA_W / 2)
    out = []
    b = region.bounds
    rs = [math.hypot(x - cx, y - cy) for x in (b[0], b[2]) for y in (b[1], b[3])]
    r, r1 = min(rs), max(rs)
    k = 0
    while r < r1:
        L = (9.0, 15.0, 23.0)[k % 3] * (0.9 + 0.2 * rnd.random())
        for c in range(-4, 5):
            a_c = math.radians(-125.0 + c * 7.5 + 4.0 * (rnd.random() - 0.5) + 6.0 * (k % 2))
            a0, a1 = a_c - L / (2 * r), a_c + L / (2 * r)
            arc = LineString([(cx + r * math.cos(a0 + (a1 - a0) * j / 16), cy + r * math.sin(a0 + (a1 - a0) * j / 16))
                              for j in range(17)])
            seg = arc.intersection(inner)
            for sg in getattr(seg, "geoms", [seg]):
                if sg.length > 6.0 and not any(o.distance(sg) < 3.5 for o in out):
                    out.append(sg.buffer(STRIA_W / 2, quad_segs=8))
            k += 1
            L = (9.0, 15.0, 23.0)[k % 3] * (0.9 + 0.2 * rnd.random())
        r += 6.5 + 3.0 * rnd.random()
    return unary_union(out) if out else None


def heart_levels():
    """The laminated relief: {part name: (stock, level z0 from the back face, local shape, engraving)}."""
    A = anatomy()
    allu = unary_union([A[k] for k in ("vent", "ra", "raur", "svc", "ivc", "desc", "aorta", "pa", "pa_r", "laa")])
    back = smooth(allu.buffer(KEY, quad_segs=12), 1.0).intersection(box(-500, 0.0, 500, 500))
    L = {}
    d0, d1, d2, d3 = 0.0, T[W6], T[W6] + T[M6], T[W6] + 2 * T[M6]
    L["h0_back"] = (W6, d0, back, None)
    # level 1. L4: the ventricles and the pulmonary filler are ONE maple part (their seam hides under the level-2
    # pulmonary trunk); the descending aorta has no level-1 piece (fix 3: back level only)
    vent1 = A["vent"]
    aorta1 = A["aorta"].difference(unary_union([vent1, A["laa"]]).buffer(SEAM))
    pa_fill = unary_union([A["pa"].difference(A["aorta"].buffer(SEAM)),
                           A["pa_r"].difference(unary_union([A["aorta"], A["svc"]]).buffer(SEAM))])
    maple1 = unary_union([vent1, pa_fill.difference(vent1), A["pa"].intersection(vent1.buffer(SEAM + 0.5))])
    ra1 = unary_union([A["ra"], A["svc"]]).difference(unary_union([vent1, A["aorta"]]).buffer(SEAM))
    ivc1 = A["ivc"].difference(unary_union([vent1, A["ra"]]).buffer(SEAM))
    laa1 = A["laa"].difference(unary_union([vent1, A["pa"]]).buffer(SEAM))
    L["h1_ventricles_pulm"] = (M6, d1, maple1, None)
    L["h1_aorta"] = (M6, d1, aorta1, None)
    L["h1_atrium_svc"] = (W6, d1, ra1, None)
    L["h1_ivc"] = (W6, d1, ivc1, None)
    L["h1_left_auricle"] = (W6, d1, laa1, None)
    # level 2: pulmonary trunk, ventricle domes (RV / LV split by the LAD groove), aorta lamination, auricle, atrium
    pa2 = A["pa"]
    grooves2 = A["lad"].buffer(GROOVE, quad_segs=8)
    domes = vent1.buffer(-2.5, quad_segs=12).difference(unary_union([grooves2, pa2.buffer(SEAM)]))
    domes = [q for q in G.polys(domes) if q.area > 120.0]
    rv2 = unary_union([q for q in domes if not A["lv_side"].contains(q.representative_point())])
    lv2 = unary_union([q for q in domes if A["lv_side"].contains(q.representative_point())])
    aorta2 = A["aorta"].buffer(-3.0, quad_segs=12).difference(unary_union([pa2, vent1]).buffer(SEAM))
    aorta2 = unary_union([q for q in G.polys(aorta2) if q.area > 120.0])
    raur2 = A["raur"].difference(unary_union([pa2, vent1]).buffer(SEAM))
    ra2 = A["ra"].difference(unary_union([vent1, A["aorta"]]).buffer(SEAM)).buffer(-4.0, quad_segs=12)
    ra2 = ra2.difference(unary_union([A["lad"].buffer(GROOVE), raur2.buffer(SEAM)]))
    L["h2_pulmonary_trunk"] = (M6, d2, pa2, None)
    L["h2_rv_dome"] = (M6, d2, rv2, None)
    L["h2_lv_dome"] = (M6, d2, lv2, None)
    L["h2_aorta_lam"] = (M3, d2, aorta2, None)
    L["h2_right_auricle"] = (W3, d2, raur2, None)
    L["h2_atrium_dome"] = (W3, d2, unary_union([q for q in G.polys(ra2) if q.area > 150.0]), None)
    # level 3 (fix 4): RV inset 3.2 mm; the LV is one level TALLER (6.4 mm, grooved for its diagonals, which lie on the
    # LV's level 2); engraved striations on both tops
    rv3 = unary_union([q for q in G.polys(rv2.buffer(-5.0, quad_segs=12)) if q.area > 150.0])
    lv3 = lv2.buffer(-2.0, quad_segs=12).difference(A["diag"].buffer(GROOVE, quad_segs=8))
    lv3 = unary_union([q for q in G.polys(lv3) if q.area > 80.0])
    L["h3_rv_inset"] = (M3, d3, rv3, striations(rv3, 3))
    L["h3_lv_cap"] = (M6, d3, lv3, striations(lv3, 7))
    L["h3_pulmonary_lam"] = (M3, d3, pa2.buffer(-3.5, quad_segs=12), None)
    # ruby: coronaries (LAD, RCA, marginal) on level 2 in their grooves; diagonals on the LV's level 2 (in the LV cap's
    # grooves, butting the LAD groove); arch branches behind the back layer
    # round 3: no ruby below the heart (the LAD "drip"): the coronaries are clipped 2 mm inside the chambers' outline
    L["ruby_coronary_main"] = (RB, d2, A["lad"].intersection(unary_union([vent1, A["ra"]]).buffer(-2.0, quad_segs=12)),
                               None)
    L["ruby_diagonals"] = (RB, d3, A["diag"].intersection(lv2), None)
    root = A["aorta"].buffer(-4.0)
    br = unary_union([A["branches"], A["branches"].buffer(3.0).intersection(root)])
    L["ruby_arch_branches"] = (RB, -T[RB], br, None)
    return L, A, back


# ------------------------------------------------------------------ ECG ribbon (gold mirror): a trace round a circle
ECG_R = 92.0                               # baseline radius (mm) (L3)
ECG_W, ECG_W_LOW = 4.6, 6.0                # trace width; widened over the lower quarter (fix 1)
ECG_C = (-5.0, 112.0)                      # circle centre in heart-local mm (u, v above the stage top)
CHORD = 112.0                              # round 3: a flat top chord carries the three complexes (spikes vertical)
CPLX_LEN, CPLX_GAP = 32.0, 8.0             # compressed complexes, flat baseline between; read P-QRS-T left to right
BAR_HALF = 38.0                            # the one foot bar: 76 mm long, in one long slot
BAR_TOP = 5.0                              # the bar's visible height above the stage
NECK_HALF = 12.0                           # a 24 mm neck joins the bar to the ring's bottom


def pqrst(x):
    """Vertical offset (mm, up +) along one complex, x = mm from its LEFT end (32 mm long)."""
    if x < 7:
        return 6.0 * math.sin(math.pi * x / 7)                     # P ~6 mm
    if x < 9.5:
        return 0.0                                                 # PR
    if x < 10.5:
        return -2.5 * (x - 9.5)                                    # Q
    if x < 12.5:
        return -2.5 + 30.5 * (x - 10.5) / 2.0                      # R +28 (narrow QRS)
    if x < 14.5:
        return 28.0 - 36.0 * (x - 12.5) / 2.0                      # S -8
    if x < 16.0:
        return -8.0 + 8.0 * (x - 14.5) / 1.5
    if x < 19.0:
        return 0.0                                                 # ST
    if x < CPLX_LEN:
        t = (x - 19.0) / (CPLX_LEN - 19.0)
        return 10.0 * math.sin(math.pi * t ** 1.45)                # T ~10 mm: slow rise, quicker fall
    return 0.0


def ecg_shape():
    """Local (u, v) of the ECG ribbon; v = 0 at the stage top. A 92 mm circle whose top is a flat chord (CHORD long)
    carrying three P-QRS-T complexes read left to right with vertical spikes; the ring closes at the bottom onto ONE
    foot bar (2 x BAR_HALF long) whose tab drops into one long slot. The trace widens over the lower quarter."""
    cu, cv = ECG_C
    phi = math.degrees(math.asin(CHORD / 2 / ECG_R))              # chord half-angle from the top
    hc = cv + ECG_R * math.cos(math.radians(phi))                  # chord height
    ul = cu - CHORD / 2
    span = 3 * CPLX_LEN + 2 * CPLX_GAP
    x0 = (CHORD - span) / 2
    pts, ws = [], []

    def w_at(deg):
        low = max(0.0, math.cos(math.radians(deg - 270.0)))
        f = min(1.0, max(0.0, (low - 0.62) / 0.12))
        return ECG_W + (ECG_W_LOW - ECG_W) * f
    n = 900
    for k in range(n + 1):                                         # arc: bottom -> right chord end (CCW)
        deg = -90.0 + (180.0 - phi) * k / n
        th = math.radians(deg)
        pts.append((cu + ECG_R * math.cos(th), cv + ECG_R * math.sin(th)))
        ws.append(w_at(deg % 360.0))
    m = 560
    for k in range(1, m):                                          # chord: right -> left
        x = CHORD * (1 - k / m)
        off = 0.0
        for j in range(3):
            xs = x - x0 - j * (CPLX_LEN + CPLX_GAP)
            if 0 <= xs < CPLX_LEN:
                off = pqrst(xs)
        pts.append((ul + x, hc + off))
        ws.append(ECG_W)
    for k in range(n + 1):                                         # arc: left chord end -> bottom (CCW)
        deg = 90.0 + phi + (180.0 - phi) * k / n
        th = math.radians(deg)
        pts.append((cu + ECG_R * math.cos(th), cv + ECG_R * math.sin(th)))
        ws.append(w_at(deg % 360.0))
    segs = [LineString([pts[i], pts[i + 1]]).buffer((ws[i] + ws[i + 1]) / 4, quad_segs=6) for i in range(len(pts) - 1)]
    g = unary_union(segs)
    bar = box(cu - BAR_HALF, -SLOT_DEPTH, cu + BAR_HALF, BAR_TOP)
    neck = box(cu - NECK_HALF, 0.0, cu + NECK_HALF, cv - ECG_R + 1.0)
    stand = unary_union([bar, neck]).buffer(4.0, quad_segs=12).buffer(-4.0, quad_segs=12)   # 4 mm fillets
    g = unary_union([g, stand]).intersection(box(-500, -SLOT_DEPTH, 500, 500))
    g = g.difference(box(-500, -SLOT_DEPTH - 1, cu - BAR_HALF, 0.0)).difference(box(cu + BAR_HALF, -SLOT_DEPTH - 1,
                                                                                       500, 0.0))
    return g


# ------------------------------------------------------------------ layout (z stack and plan)
Z_PL = 0.0
Z_MS = T[W6]                               # maple step on the plinth
Z_SG = Z_MS + T[M3]                        # walnut stage / nameplate on the maple step
STAGE_ST = W3                              # L1: the stage is 3.2 mm walnut
Z_TOP = Z_SG + T[STAGE_ST]                 # stage top = the heart's seat
SLOT_DEPTH = T[STAGE_ST] + T[M3]           # tabs pass the stage and the step, bottom on the plinth
Y_HEART_BACK = 8.0                         # the heart's back face (world y)
Y_ECG = Y_HEART_BACK + 13.0                # ECG ribbon front face (a 10 mm air gap behind the ruby branches)
TAB_W = 10.0
PX, PY0, PY1 = 100.0, -82.0, 38.0          # L2: plinth 200 x 120
STEP_IN = 5.0
STAGE = (-88.0, -26.0, 88.0, 31.0)         # walnut stage (x0, y0, x1, y1), rounded
NP_FRONT = 8.0                             # nameplate front edge to the PLINTH front edge (fix 8)
NP_Y = (PY0 + NP_FRONT, PY0 + NP_FRONT + 44.0)
NP_X = 84.0                                # nameplate half-width
# pin puck (fix 2, the hook): the buyer's own nursing / unit pin pushes through a felt face and a 3.5 mm hole in a
# maple disc; a walnut ring under it makes a hollow puck that sits LOOSE in a pocket in the stage, over a hole in the
# maple step, so the clutch fits underneath. Lift the puck to fit or swap the pin.
PIN_C = (66.0, -4.0)
PIN_R, PIN_RING_IN, PIN_HOLE_R, STEP_HOLE_R = 18.0, 11.0, 1.75, 11.0


def text_block():
    l2_base = -(LINE_GAP + LINE_CAP)
    rb = unary_union([ktext("Hdg", NAME_CAP, 0.0), ktext("H", LINE_CAP, l2_base)]).bounds
    n = ktext(NAME, NAME_CAP, 0.0)
    l2 = ktext(LINE2, LINE_CAP, l2_base)
    hb = rb[3] - rb[1]
    yc = (NP_Y[0] + NP_Y[1]) / 2
    txt = affinity.translate(unary_union([n, l2]), 0.0, yc - (rb[1] + rb[3]) / 2)
    return txt, hb


def build():
    parts, comps, info = [], [], {}
    L, A, back = heart_levels()
    # ---------------- heart (one laminated sub-assembly; the back layer carries the tabs)
    def foot_u(shape):
        q = shape.intersection(box(-500, 0.0, 500, 3.0))
        return [round(p.centroid.x, 1) for p in G.polys(q) if p.area > 5]
    tabs_u = sorted(foot_u(unary_union([A["ivc"], A["desc"]])))
    tabs = unary_union([box(u - TAB_W / 2, -SLOT_DEPTH, u + TAB_W / 2, 0.5) for u in tabs_u])
    for nm, (st, d, shp, eng) in L.items():
        g = shp
        if nm == "h0_back":
            g = unary_union([shp, tabs])
        g = open1(g)
        if g.is_empty:
            continue
        if eng is not None:
            eng = eng.intersection(g.buffer(-2.5))
        yb = Y_HEART_BACK - d                                    # back face of this level (world y)
        parts.append(Part(nm, st, g, engrave=eng, poses=[Pose((0.0, yb, Z_TOP), (90.0, 0.0, 0.0))],
                          note=(f"Heart relief level {nm[1]} ({MATERIALS[st]['label']}); grain {GRAIN.get(nm, 'vertical')}; "
                                f"workshop-glued into the heart sub-assembly."
                                + (" Engraved striations (2.0 mm strokes)." if eng is not None else ""))
                          if not nm.startswith("ruby") else
                          f"Ruby acrylic {nm[5:].replace('_', ' ')}; workshop-glued (CA) into the heart."))
    info["heart_tabs_u"] = tabs_u
    info["heart_wh"] = [round(v, 1) for v in (back.bounds[2] - back.bounds[0], back.bounds[3] - back.bounds[1])]
    info["branch_top"] = round(L["ruby_arch_branches"][2].bounds[3], 1)
    # ---------------- ECG ribbon (gold mirror): one foot bar in one long slot; NOT glued (lifts out)
    eg = open1(ecg_shape())
    parts.append(Part("ecg_ribbon", GM, eg, poses=[Pose((0.0, Y_ECG + T[GM], Z_TOP), (90.0, 0.0, 0.0))],
                      note="Gold mirror ECG ribbon: three P-QRS-T complexes (read left to right) on a 92 mm circle "
                           f"behind the heart; the ring closes onto one {2 * BAR_HALF:.0f} mm foot bar whose tab drops "
                           "into one long slot. Not glued: it lifts out."))
    info["ecg_bounds"] = [round(v, 1) for v in eg.bounds]
    br_front = A["branches"]
    info["ring_to_branches_front_view_mm"] = round(br_front.distance(eg.intersection(box(-500, 60, 500, 500))), 1)
    info["ring_to_heart_front_view_mm"] = round(back.distance(eg.intersection(box(-500, 40, 500, 500))), 1)
    info["ring_lean_mm_at_top"] = round(eg.bounds[3] * (SC / SLOT_DEPTH), 1)   # slot play / slot depth x height
    info["ring_to_branches_air_gap_y_mm"] = round(Y_ECG - (Y_HEART_BACK + T[RB]), 1)
    # ---------------- base
    plinth = rrect(-PX, PY0, PX, PY1, 10.0)
    step = rrect(-PX + STEP_IN, PY0 + STEP_IN, PX - STEP_IN, PY1 - STEP_IN, 8.0)
    stage = rrect(*STAGE, 9.0)
    yb_back = Y_HEART_BACK
    hslots = [box(u - (TAB_W + SC) / 2, yb_back - T[W6] - SC / 2, u + (TAB_W + SC) / 2, yb_back + SC / 2)
              for u in tabs_u]
    eslot = box(ECG_C[0] - BAR_HALF - SC / 2, Y_ECG - SC / 2, ECG_C[0] + BAR_HALF + SC / 2, Y_ECG + T[GM] + SC / 2)
    slots = unary_union(hslots + [eslot])
    px, py = PIN_C
    pocket = Point(px, py).buffer(PIN_R + SC, 96)
    step_hole = Point(px, py).buffer(STEP_HOLE_R, 96)
    txt, hb = text_block()
    nplate = rrect(-NP_X, NP_Y[0], NP_X, NP_Y[1], 5.0)
    parts += [
        Part("base_plinth", W6, plinth, poses=[flat(Z_PL)],
             note=f"Walnut plinth {2 * PX:.0f} x {PY1 - PY0:.0f}; grain along the width (a 5 in+ wide 1/4 in S2S board)."),
        Part("base_step", M3, step.difference(unary_union([slots, step_hole])), poses=[flat(Z_MS)],
             note=f"Maple step, inset {STEP_IN:.0f} mm; through-slots for the heart tabs and the ECG bar; a "
                  f"{2 * STEP_HOLE_R:.0f} mm hole under the pin puck (clutch room). Grain along the width."),
        Part("base_stage", STAGE_ST, stage.difference(unary_union([slots, pocket])), poses=[flat(Z_SG)],
             note="Walnut stage 3.2 mm (the heart's seat): slots for the heart tabs and the ECG bar; the pin-puck "
                  "pocket. Grain along the width."),
        Part("nameplate", W3, nplate, engrave=txt, poses=[flat(Z_SG)],
             note=f"Walnut nameplate, front edge {NP_FRONT:.0f} mm from the plinth edge: '{NAME}' ({NAME_CAP} mm caps) / "
                  f"'{LINE2}' ({LINE_CAP} mm caps), Fraunces Medium, engraved dark. Grain along the length."),
        Part("pin_ring", W3, Point(px, py).buffer(PIN_R, 96).difference(Point(px, py).buffer(PIN_RING_IN, 96)),
             poses=[flat(Z_MS + T[M3])],
             note="Walnut ring under the pin disc (glued to it): makes the puck hollow for the pin's clutch."),
        Part("pin_disc", M3, Point(px, py).buffer(PIN_R, 96).difference(Point(px, py).buffer(PIN_HOLE_R, 32)),
             poses=[flat(Z_MS + T[M3] + T[W3])],
             note="Maple pin disc, felt-faced (bought 36 mm adhesive felt), 3.5 mm centre hole for the pin post. The "
                  "puck sits loose in the stage pocket: lift it to fit the buyer's own pin."),
    ]
    z_felt = Z_MS + T[M3] + T[W3] + T[M3]
    comps += [Component("felt_pin_face", "cyl", (PIN_R - 0.5, 1.0), "rubber", [Pose((px, py, z_felt))],
                        note="Adhesive felt disc 35 mm, charcoal (bought, through-dyed; EXTRAS).")]
    # the buyer's own pin is NOT a kit item: heart_sculpture_studio.py models a generic oval enamel pin as a display
    # prop (rule 8: no placeholder primitive in the kit or the GLB)
    tb = txt.bounds
    info["text"] = {"nameplate": txt}
    info["text_margins"] = dict(left=round(tb[0] + NP_X, 1), right=round(NP_X - tb[2], 1),
                                front=round(tb[1] - NP_Y[0], 1), back=round(NP_Y[1] - tb[3], 1),
                                to_stage=round(STAGE[1] - NP_Y[1], 1))
    st_in = stage.buffer(-2.0)
    info["slots_in_stage"] = all(st_in.contains(s) for s in hslots + [eslot, pocket])
    info["pocket_web_mm"] = round(stage.exterior.distance(pocket), 1)
    info["layout"] = dict(base=(2 * PX, PY1 - PY0), z_top=Z_TOP,
                          top=round(Z_TOP + max(info["branch_top"], eg.bounds[3]), 1),
                          heart=info["heart_wh"], ecg=info["ecg_bounds"])
    return parts, comps, info


GRAIN = {"h0_back": "vertical", "h1_aorta": "vertical (the maple arch crown is short grain: glued to the walnut back "
         "over its full face)", "h2_aorta_lam": "vertical (short grain at the crown; glued full-face)",
         "h2_pulmonary_trunk": "along the trunk", "h3_pulmonary_lam": "along the trunk"}


# ------------------------------------------------------------------ costing extras (runtime only)
EXTRAS_COST = 8.70
EXTRAS = (EXTRAS_COST, "wood glue + acrylic-safe CA sachets (~$1.20), 4 felt pads (~$0.40), 35 mm charcoal adhesive "
                       "felt disc for the pin puck (~$0.30), 240 x 160 x 230 box + foam insert (~$6.10), card (~$0.30), "
                       "misc (~$0.40) (ESTIMATE)")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

ASSEMBLY = [
    "WORKSHOP - heart (ships as one glued sub-assembly): glue the heart levels on the walnut back in order (level 1, "
    "level 2, level 3) with the 1:1 placement card; CA the ruby coronaries into their grooves, the ruby diagonals onto "
    "the LV's level 2 and the ruby arch branches onto the back of the arch; ease the front edges; oil.",
    "WORKSHOP - base (ships glued): glue the maple step centred on the walnut plinth (5 mm reveal), the walnut stage on "
    "the step with its slots over the step's slots, and the nameplate on the step's front ledge, centred, its front "
    "edge 8 mm from the plinth's front edge; clamp 20 min (clamp time, not hands-on). Glue the walnut pin ring under the "
    "maple pin disc and press the felt disc on its face. Felt pads under the plinth.",
    "Customer: a drop of wood glue in each heart slot; push the heart's two tabs home (they bottom on the plinth).",
    "Customer: drop the ECG ribbon's foot bar into the long rear slot. Do NOT glue it - it lifts out.",
    "Customer: lift the pin puck out of its pocket, push your own pin through the felt and the centre hole, fit its "
    "clutch underneath, and set the puck back in its pocket.",
]
WORKSHOP_MIN = 35      # hands-on: heart glue-up 24 (13 wood + 4 ruby pieces, placement card) + base / nameplate / puck
#                        glue-up 5 + pick, check, pack 6. Clamp / cure time (20 min) is not hands-on and is not billed.
CUSTOMER_MIN = 6       # heart into its slots 3, ECG bar 1, pin 2
ASSEMBLY_MIN = WORKSHOP_MIN + CUSTOMER_MIN


@product
def heart_sculpture():
    parts, comps, info = build()
    n_pieces = sum(len(G.polys(p.shape)) * p.qty for p in parts)
    lay = info["layout"]
    summary = (f"Heart sculpture: a stylised anatomical heart laminated 4 levels deep from solid walnut and maple - "
               f"aorta arch, pulmonary trunk, atria and stepped ventricles - with translucent ruby acrylic coronary "
               f"arteries in its grooves and ruby arch branches; a gold-mirror ECG trace circles behind it and lifts "
               f"out. A felt-faced maple puck on the stage holds the buyer's own nursing or unit pin (the pin is the buyer's own, NOT included). Stepped walnut / maple base with a walnut nameplate. About {lay['base'][0]:.0f} x "
               f"{lay['base'][1]:.0f} mm base, {lay['top']:.0f} mm tall.")
    return Product(
        SLUG, "Heart Sculpture", PRICE, "award", summary, parts, components=comps,
        camera="front_3q", priority=1,
        hardware=["Wood glue 10 ml + acrylic-safe CA 3 g; 4 felt pads; 1 x 35 mm charcoal adhesive felt disc (pin puck)",
                  "Display only, NOT included: the buyer's own nursing / unit pin"],
        assembly=ASSEMBLY,
        sample_text=f"{NAME} / {LINE2} (walnut nameplate)",
        personalization=(f"Name: 12 mm caps, up to {NAME_MAX} characters; line: 9.5 mm caps, up to {LINE_MAX} "
                         f"characters; Fraunces Medium, never shrunk. Hospital / health-system / society words and "
                         f"non-standard lines go to NEEDS_REVIEW (never rejected). No seals or logos, no claims."),
        process_notes=(f"{len(parts)} distinct parts, {n_pieces} pieces. FINISH build: price from "
                       f"heart_sculpture_cost.py (ESTIMATE rates, QUOTE PENDING, rule 42)."))


SIDE_MIN = 6.0                           # rule 16: text to the nameplate's side edges >= 6 mm


def personalize(fields, outdir=None):
    """personalize.py hook: rebuilds the engraved walnut nameplate (name + line) for one order. Checks: layout (fixed
    caps, never shrunk: both lines within the plate with >= 6 mm side margins and >= 4 mm front / back margins,
    lengths within the maxima) and no_marks (deny_hit on name and line: hospital / institution / society words, claim
    words, TM/(R)/(C), non-standard second line). Any failure is NEEDS_REVIEW, never REJECT. Writes no files."""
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
                  and min(mg["front"], mg["back"]) >= 4.0 - 0.01)
        out = [p for p in parts if p.name == "nameplate"]
    finally:
        NAME, LINE2 = keep
    status = "OK" if (layout and not hits) else "NEEDS_REVIEW"
    return dict(parts=out, status=status, caps={"name": NAME_CAP, "line": LINE_CAP},
                checks={"layout": bool(layout), "no_marks": not hits}, info=dict(deny_hits=hits, margins=mg))


def selftest():
    """Personalization self-test (no files written): [(case, expected, got, ok, hits)]."""
    cases = [
        ("sample order", dict(name="Priya Shah, RN", line="CATH LAB \u00b7 10 YEARS"), "OK"),
        ("team + year", dict(name="The Heart Team", line="SINCE 2016"), "OK"),
        ("retirement", dict(name="Dr. Marcus Bell", line="RETIRED 2026"), "OK"),
        ("hospital name typed", dict(name="Mercy Hospital", line="CATH LAB"), "NEEDS_REVIEW"),
        ("medical center line", dict(name="Ana Ruiz, RN", line="ST. LUKE'S MEDICAL"), "NEEDS_REVIEW"),
        ("society word", dict(name="Heart Society", line="10 YEARS"), "NEEDS_REVIEW"),
        ("claim word", dict(name="Ana Ruiz, RN", line="BEST CATH LAB"), "NEEDS_REVIEW"),
        ("non-generic line", dict(name="Ana Ruiz, RN", line="Blue Team Rocks"), "NEEDS_REVIEW"),
        ("name too long (never shrunk)", dict(name="Maximiliana Featherstonehaugh", line="CATH LAB"), "NEEDS_REVIEW"),
        ("TM mark", dict(name="Ana Ruiz\u2122", line="CATH LAB"), "NEEDS_REVIEW"),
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
            print(("PASS " if r[3] else "FAIL ") + f"{r[0]:32} expected {r[1]:13} got {r[2]:13} {r[4]}")
        print("SELFTEST", "PASS" if all(r[3] for r in res) else "FAIL")
        sys.exit(0)
    parts, comps, info = build()
    print(len(parts), "parts", sum(len(G.polys(p.shape)) * p.qty for p in parts), "pieces")
    for p in parts:
        b = p.shape.bounds
        print(f"  {p.name:22} {p.material:15} {b[2] - b[0]:6.1f} x {b[3] - b[1]:6.1f}  pieces {len(G.polys(p.shape))}"
              f"  necks(advisory) {min_web(p.shape)}")
    for k in ("layout", "text_margins", "slots_in_stage", "pocket_web_mm", "heart_tabs_u", "branch_top",
              "ring_to_branches_front_view_mm", "ring_to_heart_front_view_mm", "ring_lean_mm_at_top",
              "ring_to_branches_air_gap_y_mm"):
        print(k, info[k])
