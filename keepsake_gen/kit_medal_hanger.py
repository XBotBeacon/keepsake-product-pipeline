"""Advanced flat-pack kit: "MILES & MEDALS" wall-mounted race medal hanger.

Concept: 09_Ideabook/concepts/round6/44-medal-hanger.png (round6/PROMPT.md concept 44).

Front view coordinates (x = 0 on the centre line, z up, mm). Layers from the wall forward:

  rails      walnut 3.2, 480 mm rear rails in two layers: top = keyhole rail (wall side) + spacer rail with
             the screw-head pockets; bottom = two stacked rails behind the hook row. They space the board off
             the wall, give the hooks 16 mm of wood and splice the seams.
  backer     birch 3, the light layer behind the walnut face, so the ribbon slots read light. It is
             inset 3 mm inside the face, so it never shows at the edges.
  face       walnut 6.4 (solid since the 2026-10-29 audit fix): the rail band with ribbon slots and the
             skyline (pines both ends, a mountain range, the walnut shadow layer behind the athletes).
             Light engraved locator lines show where the raised birch headline letters go.
             the customer glues them back onto their engraved locators on the backer.
  overlays   raised birch 3 headline letters; birch 3 athlete silhouette (SPORT = run | cycle | swim | tri) and front mountain range;
             gold mirror acrylic 3 mm sun. All glued flat on the face.
  hooks      HOOK_STYLE "brass": 1-1/4 in solid-brass cup hooks screwed into 2 mm pilot holes (default);
             "tab": laser-cut walnut hook tabs pushed through slots in face, backer and rail (no hooks
             to buy).

The board is WIDTH = (HOOKS - 1) * HOOK_PITCH + 2 * END_MARGIN wide (600 mm by default), wider than
the 305 x 508 mm sheet, so the face and the backer are cut in lapped sections like kit_hall_of_fame:
the face seams run through the word spaces of the headline, the backer seams are staggered from them,
and the rear rails (and the overlays) bridge every seam.

Make a variant (another headline / sport / hook count) without touching this file:
    python kit_medal_hanger.py --headline "MARATHON MOM" --sport tri --hooks 8 [--hook-style tab]
which writes 06_Production_Files/medal-hanger/variants/<name>/ (files, proof, README).

World axes: X right, -Y toward the viewer (front), Z up, mm. Wall plane at y = 0.
"""
import math
import os
import sys

from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Polygon
from shapely.ops import unary_union

import geom as G
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "medal-hanger"

# ------------------------------------------------------------------ parameters (customer options)
HEADLINE = "MILES & MEDALS"
SPORT = "run"                  # run | cycle | swim | tri
HOOKS = 6
HOOK_STYLE = "brass"           # brass | tab
FONT = "serif_bold"            # one of geom.FONTS (Georgia Bold); never a Windows/Office display font
FONT_CONDENSE = 0.88           # horizontal squeeze of the headline (keeps the letters tall)

# ------------------------------------------------------------------ key dimensions (mm)
HOOK_PITCH, END_MARGIN = 92.0, 60.0
SHEET_W, SHEET_L, SHEET_MARGIN = 305.0, 508.0, 8.0
MAX_LEN = SHEET_L - 2 * SHEET_MARGIN          # 492: longest part we allow
tW6, tW3, tM3, tG3 = T("walnut_6"), T("walnut_3"), T("birch_3"), T("acrylic_gold_3")

Z_TOP = 150.0                  # top edge of the board (skyline rises above it)
HOOK_Z = 32.0                  # hook / pilot-hole centre
SLOT_Z, SLOT_H = 52.0, 6.0     # ribbon slots between the hooks (show the birch)
TEXT_BASE, TEXT_CAP_MAX = 74.0, 46.0
INSET = 3.0                    # backer inset inside the face
PILOT_R = 1.1                  # 2.2 mm pilot hole for a 1-1/4 in cup hook
TAB_SLOT = (tW6 + 0.15, 16.15)  # hook-tab slot (w x h)

RAIL_LEN = 480.0
RAIL_TOP_Z = (104.0, 142.0)
RAIL_BOT_Z = (10.0, 60.0)
KH_Z = 114.0                   # keyhole circle centre
KEYHOLE_X = 200.0              # +/- x of the keyholes (on the top rail)

# depth stack (y_back of each layer; thickness goes toward -Y)
Y_RAIL = 0.0                   # wall-side rails (keyhole plate / bottom rail)
Y_SPACER = Y_RAIL - tW3        # -3.2  spacer rails (screw-head pockets)
Y_BACKER = Y_SPACER - tW3      # -6.4
Y_FACE = Y_BACKER - tM3        # -9.6
Y_OVER = Y_FACE - tW6          # -16.0 (front of the face)
Y_FRONT = Y_OVER - tM3         # -19.2


def board_width(hooks=None):
    hooks = hooks or HOOKS
    return (hooks - 1) * HOOK_PITCH + 2 * END_MARGIN


def hook_xs(hooks=None):
    hooks = hooks or HOOKS
    return [(i - (hooks - 1) / 2) * HOOK_PITCH for i in range(hooks)]


# ------------------------------------------------------------------ small shape helpers
def taper(p, q, r0, r1):
    """Tapered capsule from p (radius r0) to q (radius r1)."""
    return unary_union([G.circle(p[0], p[1], r0, 16), G.circle(q[0], q[1], r1, 16)]).convex_hull


def limb(pts, radii):
    return unary_union([taper(pts[i], pts[i + 1], radii[i], radii[i + 1]) for i in range(len(pts) - 1)])


def smooth(g, r=0.004):
    return g.buffer(r, quad_segs=6).buffer(-r, quad_segs=6)


def pieces(g, min_area=4.0):
    return [G.drop_small_holes(p, 3.0) for p in G.polys(g) if p.area >= min_area]


# ------------------------------------------------------------------ athlete silhouettes (unit = 1 figure height)
def runner(ponytail=False):
    """Runner in mid-stride facing right, ground at y = 0, about 1.0 tall."""
    head = G.circle(0.600, 0.915, 0.064, 24)
    neck = taper((0.585, 0.86), (0.565, 0.80), 0.030, 0.034)
    torso = unary_union([taper((0.565, 0.775), (0.485, 0.535), 0.074, 0.062),
                         taper((0.575, 0.745), (0.505, 0.62), 0.070, 0.060)])
    arm_f = limb([(0.570, 0.770), (0.665, 0.655), (0.745, 0.745)], [0.034, 0.026, 0.024])
    arm_b = limb([(0.540, 0.770), (0.430, 0.690), (0.385, 0.600)], [0.034, 0.026, 0.024])
    leg_f = limb([(0.500, 0.530), (0.645, 0.355), (0.610, 0.080)], [0.060, 0.038, 0.026])
    foot_f = taper((0.590, 0.030), (0.700, 0.022), 0.024, 0.018)
    heel_f = taper((0.610, 0.080), (0.595, 0.030), 0.026, 0.024)
    leg_b = limb([(0.470, 0.530), (0.395, 0.315), (0.230, 0.235)], [0.060, 0.038, 0.026])
    foot_b = taper((0.230, 0.235), (0.180, 0.150), 0.026, 0.018)
    g = [head, neck, torso, arm_f, arm_b, leg_f, foot_f, heel_f, leg_b, foot_b]
    if ponytail:
        g.append(limb([(0.560, 0.940), (0.500, 0.920), (0.455, 0.860)], [0.030, 0.024, 0.016]))
    return smooth(unary_union(g))


def runners_pair():
    man = runner()
    woman = affinity.translate(affinity.scale(runner(ponytail=True), 0.92, 0.92, origin=(0, 0)), -0.30, 0.0)
    return unary_union([man, woman])


def cyclist():
    """Road cyclist facing right on an open-wheel bike, ground (tyres) at y = 0, about 0.88 tall."""
    rear, front = (0.20, 0.20), (0.88, 0.20)
    g = []
    for c in (rear, front):
        g.append(G.circle(c[0], c[1], 0.200, 48).difference(G.circle(c[0], c[1], 0.162, 48)))
        g.append(G.circle(c[0], c[1], 0.032, 16))
        for a in (90, 210, 330):
            ax, ay = math.cos(math.radians(a)), math.sin(math.radians(a))
            g.append(LineString([c, (c[0] + 0.18 * ax, c[1] + 0.18 * ay)]).buffer(0.016))
    bb, seat, head_t, head_b = (0.48, 0.20), (0.42, 0.50), (0.76, 0.49), (0.785, 0.41)
    for a, b in [(rear, bb), (bb, seat), (seat, head_t), (head_t, head_b), (head_b, front), (bb, head_b),
                 (seat, rear)]:
        g.append(LineString([a, b]).buffer(0.019))
    g.append(LineString([(0.37, 0.535), (0.47, 0.535)]).buffer(0.017))                 # saddle
    g.append(limb([head_t, (0.83, 0.515), (0.85, 0.455)], [0.016, 0.016, 0.016]))      # drop bar
    g.append(taper((0.44, 0.585), (0.70, 0.715), 0.060, 0.064))                        # torso, aero
    g.append(G.ellipse(0.785, 0.775, 0.072, 0.056, 24, angle=-12))                     # helmet + head
    g.append(limb([(0.70, 0.715), (0.775, 0.615), (0.835, 0.525)], [0.032, 0.025, 0.022]))  # arm
    g.append(limb([(0.45, 0.575), (0.62, 0.455), (0.535, 0.265)], [0.055, 0.036, 0.024]))   # near leg
    g.append(limb([(0.44, 0.565), (0.555, 0.385), (0.43, 0.165)], [0.052, 0.034, 0.022]))   # far leg
    g.append(taper((0.535, 0.265), (0.585, 0.250), 0.022, 0.016))
    g.append(taper((0.43, 0.165), (0.48, 0.150), 0.022, 0.016))
    return smooth(unary_union(g), 0.003)


def swimmer(width=1.25):
    """Front-crawl swimmer facing right over a wave band, base at y = 0, about 0.62 tall."""
    n = 80
    top = [(width * i / n, 0.125 + 0.030 * math.sin(2 * math.pi * 3.2 * i / n + 0.6)) for i in range(n + 1)]
    wave = Polygon([(0, 0)] + top + [(width, 0)])
    body = [
        G.ellipse(1.02, 0.300, 0.072, 0.062, 24, angle=-10),                       # head (cap)
        taper((0.94, 0.280), (0.58, 0.240), 0.074, 0.060),                          # torso
        limb([(0.58, 0.245), (0.34, 0.255), (0.12, 0.300)], [0.058, 0.040, 0.026]),  # upper leg (kick)
        limb([(0.58, 0.235), (0.36, 0.205), (0.15, 0.195)], [0.056, 0.038, 0.024]),  # lower leg
        limb([(0.90, 0.315), (0.80, 0.520), (0.98, 0.585), (1.12, 0.470)], [0.036, 0.029, 0.026, 0.024]),
        taper((0.12, 0.300), (0.06, 0.330), 0.026, 0.018),                          # feet
    ]
    return smooth(unary_union([wave] + body), 0.003)


def tri_icons():
    """Swim, bike and run icons in a row (three separate pieces), common baseline at y = 0."""
    s = affinity.scale(swimmer(1.0), 0.62, 0.62, origin=(0, 0))
    b = affinity.translate(affinity.scale(cyclist(), 0.60, 0.60, origin=(0, 0)), 0.70, 0.0)
    r = affinity.translate(affinity.scale(runner(), 0.62, 0.62, origin=(0, 0)), 1.18, 0.0)
    return unary_union([s, b, r])


SPORTS = {
    # sport: (unit geometry builder, target height mm, max width mm)
    "run": (runners_pair, 124.0, 180.0),
    "cycle": (cyclist, 104.0, 175.0),
    "swim": (swimmer, 80.0, 175.0),
    "tri": (tri_icons, 70.0, 190.0),
}


def athlete(sport, x0, base_z):
    fn, h, max_w = SPORTS[sport]
    g = fn()
    minx, miny, maxx, maxy = g.bounds
    k = min(h / (maxy - miny), max_w / (maxx - minx))
    g = affinity.scale(g, k, k, origin=(0, 0))
    minx, miny, _, _ = g.bounds
    return affinity.translate(g, x0 - minx, base_z - miny)


# ------------------------------------------------------------------ skyline art
def pine(cx, base_z, h, w=None, tiers=5):
    """Pine tree with jagged tiers (one piece, trunk included)."""
    w = w or h * 0.42
    g = [G.rect(w * 0.14, h * 0.16, cx - w * 0.07, base_z - 2)]
    tier_h = h * 0.84 / tiers
    for i in range(tiers):
        z0 = base_z + h * 0.12 + i * tier_h * 0.80
        half = w / 2 * (1 - i / (tiers + 0.6))
        top = z0 + tier_h * 1.55
        g.append(Polygon([(cx - half, z0), (cx - half * 0.45, z0 + tier_h * 0.18), (cx, top),
                          (cx + half * 0.45, z0 + tier_h * 0.18), (cx + half, z0)]))
    g.append(Polygon([(cx - w * 0.05, base_z + h * 0.8), (cx, base_z + h), (cx + w * 0.05, base_z + h * 0.8)]))
    return unary_union(g).buffer(0.6, quad_segs=4).buffer(-0.6, quad_segs=4)


def tree_cluster(xe, side, base_z):
    """Cluster of pines at one end. xe = board end x, side = -1 (left) / +1 (right)."""
    specs = [(10.0, 78.0), (27.0, 112.0), (45.0, 92.0), (61.0, 70.0)]
    return unary_union([pine(xe - side * d, base_z, h) for d, h in specs])


def mountains_back(x0, x1, base_z):
    """Walnut back range (part of the face outline): jagged peaks from x0 to x1."""
    w = x1 - x0
    pk = [(0.00, 0), (0.07, 22), (0.12, 17), (0.20, 50), (0.25, 40), (0.33, 68), (0.40, 52), (0.47, 92),
          (0.53, 70), (0.58, 78), (0.66, 50), (0.73, 62), (0.82, 30), (0.90, 38), (1.00, 0)]
    pts = [(x0 + w * u, base_z + v) for u, v in pk]
    return Polygon([(x0, base_z - 1)] + pts + [(x1, base_z - 1)])


def mountains_front(x0, x1, base_z):
    """Birch front range (overlay): lower peaks, offset, so the walnut peaks show behind it."""
    w = x1 - x0
    pk = [(0.00, 0), (0.06, 12), (0.14, 34), (0.19, 26), (0.27, 50), (0.36, 32), (0.44, 70), (0.50, 52),
          (0.56, 58), (0.64, 36), (0.72, 44), (0.82, 18), (0.90, 22), (1.00, 0)]
    pts = [(x0 + w * u, base_z + v) for u, v in pk]
    poly = Polygon([(x0, base_z - 4)] + pts + [(x1, base_z - 4)])
    ridges = []        # engraved ridge lines from each tall peak, down the shadow side
    for (u, v), (_, v2) in zip(pk[1:-1], pk[2:]):
        if v >= 30 and v > v2:
            px, pz = x0 + w * u, base_z + v
            ridges.append(LineString([(px, pz - 2), (px + 5, pz - 14), (px + 3, pz - 24)]).buffer(0.55))
    return poly, unary_union(ridges)


# ------------------------------------------------------------------ section splitting
def find_seam(target, avoid, span=90.0):
    """Vertical seam x nearest to target whose line misses every shape in `avoid`."""
    for d in [0.0] + [s * k for k in range(1, int(span) + 1) for s in (1, -1)]:
        x = target + d
        if not LineString([(x, -50), (x, 400)]).intersects(avoid):
            return x
    raise RuntimeError(f"no clean seam near x = {target:.0f}")


def split_x(g, cuts):
    """Clip geometry into vertical strips at the given seam x positions."""
    edges = [-1e4] + sorted(cuts) + [1e4]
    return [g.intersection(G.rect(b - a, 2000, a, -1000)) for a, b in zip(edges, edges[1:])]


def fits_sheet(g):
    minx, miny, maxx, maxy = g.bounds
    a, b = sorted((maxx - minx, maxy - miny))
    return a <= SHEET_W - 2 * SHEET_MARGIN and b <= MAX_LEN


# ------------------------------------------------------------------ hook geometry
def tab_hook_profile():
    """Side profile of a laser-cut hook tab: local x = distance forward of the wall, y = z."""
    zc = HOOK_Z
    tenon = G.rect(-Y_OVER, 16.0, 0.0, zc - 8.0)
    arm = G.rrect(28.0, 9.0, 2.0, -Y_OVER - 2.0, zc - 8.0)
    lip = G.rrect(7.0, 19.0, 2.5, -Y_OVER + 19.0, zc - 8.0)
    return unary_union([tenon, arm, lip]).buffer(0)


# ------------------------------------------------------------------ the build
def build(headline=HEADLINE, sport=SPORT, hooks=HOOKS, hook_style=HOOK_STYLE, slug=SLUG):
    if sport not in SPORTS:
        raise ValueError(f"sport must be one of {sorted(SPORTS)}")
    W = board_width(hooks)
    X0 = -W / 2
    xs = hook_xs(hooks)

    # headline (raised birch letters)
    txt = G.text(headline.upper(), FONT, 40.0, 0, 0, "left", 1.6)
    txt = affinity.scale(txt, FONT_CONDENSE, 1.0, origin=(0, 0))
    tw = txt.bounds[2] - txt.bounds[0]
    k = min(TEXT_CAP_MAX / 40.0, (W - 80.0) / tw)
    txt = affinity.scale(txt, k, k, origin=(0, 0))
    minx, _, maxx, _ = txt.bounds
    txt = affinity.translate(txt, -(minx + maxx) / 2, TEXT_BASE)
    txt = G.drop_small_holes(txt, 12.0)            # counters smaller than that are filled in
    cap = 40.0 * k

    # skyline
    base = Z_TOP
    fig_x0 = X0 + 72.0
    fig = athlete(sport, fig_x0, base - 3.0)
    fig_shadow = fig.buffer(3.0, quad_segs=6)
    mx0 = fig.bounds[2] - 70.0
    mx1 = min(W / 2 - 60.0, mx0 + 450.0)
    m_back = mountains_back(mx0, mx1, base)
    m_front, ridges = mountains_front(mx0 + 14.0, mx1 - 6.0, base)
    sun_c, sun_r = (mx0 + (mx1 - mx0) * 0.665, base + 84.0), 30.0     # rising behind the 3rd peak
    sun_back = G.circle(*sun_c, sun_r + 2.5, 64)
    trees = unary_union([tree_cluster(X0, -1, base), tree_cluster(-X0, 1, base)]).intersection(
        G.rect(W, 400, X0, 0))

    body = G.rrect(W, Z_TOP, 4.0, X0, 0)
    notch = unary_union([G.rect(6.0, 8.0, x, 62.0) for x in (X0 - 1, -X0 - 5)])   # rail joint notches
    outline = unary_union([body, trees, m_back, sun_back, fig_shadow]).buffer(0).difference(notch)

    # rail band: hooks + ribbon slots
    slot_xs = [(a + b) / 2 for a, b in zip(xs, xs[1:])]
    slots = unary_union([G.rrect(HOOK_PITCH - 40.0, SLOT_H, SLOT_H / 2, x - (HOOK_PITCH - 40.0) / 2,
                                 SLOT_Z - SLOT_H / 2) for x in slot_xs])
    if hook_style == "tab":
        hook_holes = unary_union([G.rect(TAB_SLOT[0], TAB_SLOT[1], x - TAB_SLOT[0] / 2, HOOK_Z - TAB_SLOT[1] / 2)
                                  for x in xs])
    else:
        hook_holes = unary_union([G.circle(x, HOOK_Z, PILOT_R, 16) for x in xs])

    # face: solid walnut (AUDIT FIX 2026-10-29: the headline is now RAISED birch letters glued on the face,
    # as in the concept, instead of stencil cut-outs with bridges and loose counters)
    face_full = outline.difference(slots).difference(hook_holes)
    letters_out = unary_union([Polygon(p.exterior) for p in G.polys(txt)])
    face = face_full
    islands = Polygon()
    letter_loc = unary_union([p.buffer(-1.2).boundary.buffer(0.35) for p in G.polys(letters_out)
                              if not p.buffer(-1.2).is_empty])

    # backer (birch, hidden 3 mm inside the face): covers the header + rail band
    backer = G.rrect(W - 2 * INSET, Z_TOP - 2 * INSET, 2.0, X0 + INSET, INSET)
    backer = backer.intersection(outline.buffer(-INSET)).difference(hook_holes)
    kh_pockets = unary_union([G.rrect(13.0, 31.0, 6.5, s * KEYHOLE_X - 6.5, KH_Z - 7.0) for s in (-1, 1)])
    locators = Polygon()

    # rear rails (bridge every seam)
    keyholes = unary_union([G.circle(s * KEYHOLE_X, KH_Z, 5.0, 32).union(
        G.rrect(5.2, 18.6, 2.6, s * KEYHOLE_X - 2.6, KH_Z)) for s in (-1, 1)])
    rail_top = G.rect(RAIL_LEN, RAIL_TOP_Z[1] - RAIL_TOP_Z[0], -RAIL_LEN / 2, RAIL_TOP_Z[0]).difference(keyholes)
    rail_bot = G.rect(RAIL_LEN, RAIL_BOT_Z[1] - RAIL_BOT_Z[0], -RAIL_LEN / 2, RAIL_BOT_Z[0]).difference(hook_holes)
    spacer_top = G.rect(RAIL_LEN, RAIL_TOP_Z[1] - RAIL_TOP_Z[0], -RAIL_LEN / 2, RAIL_TOP_Z[0]).difference(kh_pockets)

    # overlays
    m_front = m_front.intersection(outline.buffer(-2.5)).difference(fig_shadow.buffer(0.01))
    m_front = max(G.polys(m_front.buffer(-1.3).buffer(1.3)), key=lambda p: p.area)   # no thin slivers
    ridges = ridges.intersection(m_front.buffer(-1.5))
    sun = G.circle(*sun_c, sun_r, 64).difference(m_back.buffer(2.0))
    sun = max(G.polys(sun), key=lambda p: p.area)

    # ---- sections: face seams through the word spaces, backer seams staggered from them
    n_face = 1
    while W / n_face > MAX_LEN:
        n_face += 1
    face_seams, back_seams = [], []
    if n_face > 1 or W > MAX_LEN:
        avoid_face = unary_union([letters_out.buffer(4.0), hook_holes.buffer(10.0), sun_back.buffer(4.0),
                                  fig_shadow.buffer(2.0).difference(body)])
        for i in range(1, n_face):
            face_seams.append(find_seam(X0 + W * i / n_face, avoid_face, 110.0))
        hard_back = unary_union([hook_holes.buffer(10.0)] + [G.rect(50.0, 400, s - 25.0, -50) for s in face_seams])
        for i, s in enumerate(face_seams):
            tgt = s + (60.0 if s < 0 else -60.0)
            lo = (back_seams[-1] if back_seams else X0 + INSET)
            hi = (face_seams[i + 1] + 60.0) if i + 1 < len(face_seams) else -X0 - INSET
            cands = [tgt + d for d in range(-160, 161)
                     if tgt + d - lo <= MAX_LEN and (i + 1 < len(face_seams) or hi - (tgt + d) <= MAX_LEN)
                     and not LineString([(tgt + d, -50), (tgt + d, 400)]).intersects(hard_back)]
            # best: a word space, so the maple seam never shows through a letter; else the least letter crossing
            back_seams.append(min(cands, key=lambda x: LineString([(x, 0), (x, 300)]).intersection(
                letters_out.buffer(3.0)).length + abs(x - tgt) * 0.01))
        if not all(-RAIL_LEN / 2 + 40 < s < RAIL_LEN / 2 - 40 for s in face_seams + back_seams):
            raise RuntimeError("a seam falls outside the rear rails; lengthen RAIL_LEN")

    up = lambda y_back: Pose((0.0, y_back, 0.0), (90, 0, 0))
    parts = []
    names = ["left", "middle", "right"] if len(face_seams) == 2 else ["left", "right"]
    face_secs = split_x(face, face_seams) if face_seams else [face]
    for i, g in enumerate(face_secs):
        nm = "face" if len(face_secs) == 1 else f"face_{names[i] if len(face_secs) <= 3 else i + 1}"
        # the loose counters go with the section that contains them
        edges = [-1e4] + sorted(face_seams) + [1e4]
        isl = unary_union([p for p in G.polys(islands) if edges[i] <= p.centroid.x < edges[i + 1]])
        main = unary_union([p for p in G.polys(g) if p.area > 500])
        loc = letter_loc.intersection(main.buffer(-0.5))
        parts.append(Part(nm, "walnut_6", unary_union([main, isl]) if not isl.is_empty else main,
                          engrave=None if loc.is_empty else loc, poses=[up(Y_FACE)],
                          note=("Walnut face" + ("" if len(face_secs) == 1 else f", section {i + 1} of {len(face_secs)}")
                                + ": ribbon slots, skyline; light engraved locator lines (hidden under the raised "
                                  "letters) show where each letter goes.")))
    back_secs = split_x(backer, back_seams) if back_seams else [backer]
    for i, g in enumerate(back_secs):
        nm = "backer" if len(back_secs) == 1 else f"backer_{names[i] if len(back_secs) <= 3 else i + 1}"
        eng = locators.intersection(g.buffer(-0.3))
        parts.append(Part(nm, "birch_3", g, engrave=None if eng.is_empty else eng, poses=[up(Y_BACKER)],
                          note="Birch backer (shows through the ribbon slots; carries the rails). Seams staggered "
                               "from the face."))
    parts += [
        Part("rail_top_keyhole", "walnut_3", rail_top, poses=[up(Y_RAIL)],
             note="Rear rail: 2 keyhole hangers (round end down), spaces the board off the wall, splices the seams."),
        Part("spacer_top", "walnut_3", spacer_top, poses=[up(Y_SPACER)],
             note="Spacer rail between the keyhole rail and the backer: its 2 pockets give the screw heads room."),
        Part("rail_bottom", "walnut_3", rail_bot, poses=[up(Y_RAIL), up(Y_SPACER)],
             note="Rear rail behind the hook row, 2 needed (stacked): gives the hooks 16 mm of wood, keeps the board plumb."),
    ]
    # raised birch headline letters (split into words so each part fits the sheet)
    words = headline.upper().split()
    lt = [p for p in G.polys(txt)]
    gaps = sorted(set(round(x, 1) for x in [p.bounds[0] for p in lt]))
    if fits_sheet(txt):
        groups = [txt]
    else:
        mid = 0.0
        groups = [unary_union([p for p in lt if p.centroid.x < mid]), unary_union([p for p in lt if p.centroid.x >= mid])]
    for i, g in enumerate(groups):
        parts.append(Part("headline_letters" + ("" if len(groups) == 1 else f"_{i + 1}"), "birch_3", g,
                          poses=[up(Y_OVER)],
                          note="Raised birch headline letters (each letter a separate piece; counters cut out). "
                               "Glue each on its engraved locator line on the walnut face."))
    del words, gaps
    for i, pc in enumerate(pieces(fig, 30.0)):
        parts.append(Part(f"athlete_{sport}" + ("" if len(pieces(fig, 30.0)) == 1 else f"_{i + 1}"), "birch_3",
                          pc, poses=[up(Y_OVER)],
                          note="Birch athlete silhouette, glued on its walnut shadow (even 3 mm walnut outline)."))
    parts.append(Part("mountains_front", "birch_3", m_front, engrave=ridges if not ridges.is_empty else None,
                      poses=[up(Y_OVER)], note="Birch front mountain range with engraved ridge lines."))
    parts.append(Part("sun", "acrylic_gold_3", sun, poses=[up(Y_OVER)],
                      note="Gold mirror acrylic sun, glued on its walnut disc behind the peaks (peel the film first)."))

    comps = []
    y_face_front = Y_OVER
    if hook_style == "tab":
        prof = tab_hook_profile()
        parts.append(Part("hook_tab", "walnut_6", prof,
                          poses=[Pose((x + tW6 / 2, 0.0, 0.0), (90, 0, -90)) for x in xs],
                          note="Laser-cut hook tab: tenon through face, backer and bottom rail, glued; lip holds ribbons."))
        hook_tip_y, hook_top_z = -(-Y_OVER + 22.0), HOOK_Z + 11.0
    else:
        comps += [
            Component("cup_hook_collar", "cyl", (5.5, 2.2), "brass",
                      [Pose((x, y_face_front, HOOK_Z), (90, 0, 0)) for x in xs]),
            Component("cup_hook_arm", "cyl", (2.2, 20.0), "brass",
                      [Pose((x, y_face_front - 2.2, HOOK_Z), (90, 0, 0)) for x in xs]),
            Component("cup_hook_tip", "cyl", (2.2, 11.0), "brass",
                      [Pose((x, y_face_front - 20.0, HOOK_Z), (0, 0, 0)) for x in xs]),
            Component("cup_hook_ball", "cyl", (2.8, 2.2), "brass",
                      [Pose((x, y_face_front - 20.0, HOOK_Z + 11.0), (0, 0, 0)) for x in xs]),
        ]
        hook_tip_y, hook_top_z = y_face_front - 15.0, HOOK_Z + 2.2
    comps += [
        Component("wall_screw_head", "cyl", (4.2, 2.8), "brushed_alu",
                  [Pose((s * KEYHOLE_X, Y_SPACER - 3.0, KH_Z + 16.0), (-90, 0, 0)) for s in (-1, 1)]),
    ]
    # display props (NOT in the kit): race medals on ribbons on the first 5 hooks, like the concept photo
    ribbons = ["navy", "burgundy_photo", "forest_photo", "ochre_photo", "navy_photo"]
    medals = ["brass", "brushed_alu", "brushed_gold", "brass", "brushed_alu"]
    rib_len = [96.0, 104.0, 100.0, 108.0, 112.0]
    for i, x in enumerate(xs[:5]):
        L = rib_len[i % 5]
        ry = hook_tip_y + 4.0
        comps.append(Component(f"prop_ribbon_{i + 1}", "box", (24.0, 1.0, L), ribbons[i % 5],
                               [Pose((x - 12.0, ry, hook_top_z - L))]))
        comps.append(Component(f"prop_medal_{i + 1}", "cyl", (31.0, 4.0), medals[i % 5],
                               [Pose((x, ry - 0.1, hook_top_z - L - 27.0), (90, 0, 0))]))
        comps.append(Component(f"prop_medal_rim_{i + 1}", "torus", (29.5, 1.6), medals[i % 5],
                               [Pose((x, ry - 4.1, hook_top_z - L - 27.0), (90, 0, 0))]))

    for p in parts:
        if not fits_sheet(p.shape):
            raise RuntimeError(f"{p.name} does not fit the {SHEET_W:.0f} x {SHEET_L:.0f} mm sheet")

    top = outline.bounds[3]
    n_pieces = sum(p.qty for p in parts) + len(G.polys(islands)) * 0      # islands come out of the face file
    n_islands = len(G.polys(islands))
    sport_txt = {"run": "two runners", "cycle": "a road cyclist", "swim": "a front-crawl swimmer",
                 "tri": "swim / bike / run icons"}[sport]
    depth = -Y_FRONT
    summary = (f"Wall-mounted medal hanger, {W:.0f} W x {top:.0f} H x {depth:.0f} mm deep plus hooks "
               f"({W / 25.4:.1f} x {top / 25.4:.1f} in). Walnut face with raised birch letters \"{headline.upper()}\" "
               f"({cap:.0f} mm capitals), a skyline of pines, a layered walnut/birch mountain "
               f"range, a gold mirror sun and a layered birch silhouette of {sport_txt}; {hooks} "
               + ("solid-brass cup hooks" if hook_style == "brass" else "laser-cut walnut hook tabs")
               + f" below, {HOOK_PITCH:.0f} mm apart, each holding 6-10 medals. Two keyhole hangers. Built in "
               f"{len(face_secs)} lapped face sections so every part fits a 305 x 508 mm sheet.")

    hardware = []
    if hook_style == "brass":
        hardware.append(f"{hooks} x 1-1/4 in (32 mm) solid-brass cup hooks, about 11 mm thread (any hardware catalog, "
                        "e.g. National Hardware / Hillman 1-1/4 in brass cup hook) + 1 spare")
    hardware += [
        "2 x #8 x 1-1/4 in pan-head wood screws + 2 drywall anchors, for the keyhole hangers",
        "Wood glue (Titebond II), about 25 ml",
        "Painter's tape (holds the face sections together while the backer goes on)",
    ]
    asm = [
        "Unpack the sheets and peel any masking tape from the birch and the gold sun. Lay the parts out: "
        + ("the walnut face" if len(face_secs) == 1 else f"{len(face_secs)} walnut face sections")
        + f", {len(back_secs)} birch backer piece(s), 4 thin walnut rails, the birch headline letters, athlete and "
        "mountains, and the gold sun.",
    ]
    if len(face_secs) > 1:
        asm.append("Lay the face sections FACE DOWN on a flat table, push the seams tight (they run through the "
                   "spaces between the words) and run painter's tape across each seam on this back side.")
    asm += [
        "Glue the birch backer onto the back of the face: thin glue lines, 8 mm clear of the slots so "
        "nothing squeezes into them. Keep its edge 3 mm in from the face edge all round; the "
        + ("pilot holes" if hook_style == "brass" else "hook slots")
        + " line up face to backer (push a toothpick through two of them to register it)."
        + (" The backer seam is offset from the face seam, so each seam is backed by solid wood." if back_seams else "")
        + " Weight it flat for 1 hour.",
        "Glue the rails across the back, centred left to right. Top: spacer_top on the backer, then rail_top_keyhole "
        "on it (round ends of the keyholes DOWN, centred over the two pockets). Bottom: the two rail_bottom strips "
        "stacked behind the hook row, their "
        + ("pilot holes" if hook_style == "brass" else "slots") + " lined up. They also splice the seams. "
        "Weight for 30 minutes.",
        "Turn the board face up. Glue each raised birch letter on its engraved locator line on the walnut face "
        "(thin glue, press for a minute; wipe any squeeze-out at once).",
        "Glue the overlays on the face: the birch athlete on its walnut shadow (even 3 mm walnut outline), the "
        "birch mountain range inside the walnut peaks (walnut shows above it), and the gold sun on its walnut disc, "
        "tucked behind the peaks.",
    ]
    if hook_style == "brass":
        asm.append(f"Screw a brass cup hook into each of the {hooks} pilot holes by hand until the collar meets the "
                   "walnut, crook pointing up. The thread bites through the face, backer and rail.")
    else:
        asm.append(f"Glue a hook tab into each of the {hooks} slots from the front, lip up and out, its back end flush "
                   "with the rail. Let it set for 1 hour before loading medals.")
    asm.append(f"Hang: drive the two screws (with anchors in drywall) {2 * KEYHOLE_X:.0f} mm apart and level, heads "
               "3 mm out from the wall. Hook the keyholes over them and slide the board down. Hang medals 6-10 per "
               "hook, heaviest at the centre.")

    fulfil = f"""
## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave: walnut 6.4 (face sections{", hook tabs" if hook_style == "tab" else ""}), walnut 3.2 (rails), birch 3 (backer, headline letters, athlete, mountains), gold mirror acrylic 3 mm (sun) | Ponoko (one order) | Send the `.svg` files. Every part fits 305 x 508 mm (largest face section about {max(p.shape.bounds[2] - p.shape.bounds[0] for p in parts):.0f} mm long). Engraving is top face only (letter locators on the face, ridge lines on the mountains). No stain or paint: the walnut / birch / gold contrast is the stock itself. |
| Pack the sheets, the letters in a bag, the hardware bag and a QR assembly card | Fabricator | Flat box about {max(p.shape.bounds[2] - p.shape.bounds[0] for p in parts) + 40:.0f} x 340 x 40 mm. |
| Hardware bag: {"cup hooks, " if hook_style == "brass" else ""}2 wall screws + anchors, glue | Hardware supplier (standard catalog items) | Fabricator stocks pre-packed bags, or a supplier drop-ships them. {"The tab-hook version needs no hooks at all." if hook_style == "brass" else "This version has no hooks to buy."} |
| Personalised headline / sport | Andrew -> fabricator | `python kit_medal_hanger.py --headline "..." --sport run|cycle|swim|tri --hooks N` writes a complete file set in `variants/`. Idea to remove it: an order-form field that runs the same command and emails the files to the fabricator. |
| Assembly (glue backer, rails, letters, overlays; screw in hooks; hang) | Customer | About 1 hour plus glue time. No oil, paint or stain step. |
| First article / test cut | Andrew (once) | Check how tight the face seam closes, and the cup-hook bite in 16 mm of ply. After that nothing needs Andrew's hands except the per-order headline. |
"""
    notes = (
        "AUDIT FIX 2026-10-29 (audit 2 #46): the headline is now RAISED birch 3 mm letters glued on a solid walnut "
        "face (as in the concept), instead of stencil cut-outs with bridges and loose counters; the face gets light "
        "engraved locator lines. The brass cup hooks are 1-1/4 in (were 1 in) so they read on the wall. Maple -> "
        "birch everywhere (backer, letters, athlete, mountains). Vendor split: everything goes to Ponoko in one "
        "order: walnut 6.4 / 3.2 (Pololu has no walnut), birch 3 (kept on the same order so the kit ships once) and "
        "the gold mirror sun (the one Ponoko acrylic colour). Pololu could cut the birch parts alone, but splitting "
        "would add a second shipment for no saving. No paint, stain or solvent work.\n\n"
        f"Price $89 is a guess at retail for a {W / 25.4:.0f} in layered walnut/birch medal hanger kit with brass hooks; "
        "it needs a costing pass in costing.py / cost_model.xlsx. Materials: walnut ply 6.4 mm (1-2 sheets for the "
        f"face sections), walnut ply 3.2 mm (1 sheet: 4 rails), birch ply 3 mm (1-2 sheets: backer, letters, athlete, "
        "mountains), gold mirror acrylic 3 mm (offcut, about 70 x 70 mm). Every part fits 305 x 508 mm.\n\n"
        "NOT JUST A TROPHY: this is an evergreen product, not a one-off award. Runners, cyclists, swimmers and "
        "triathletes collect medals all year and every race adds one, so it sells year round (race season, "
        "Christmas, Father's/Mother's Day, first-marathon gifts) to a very large market: race finishers, running "
        "clubs, school cross-country and swim teams, gyms and race organisers (bulk / finisher gifts). The headline "
        "and the sport silhouette are options, so one listing covers \"MILES & MEDALS\", \"26.2\", \"SWIM BIKE RUN\", "
        "a child's name, a club name.\n\n"
        "OPTIONS (module parameters / CLI flags): HEADLINE (any text, auto-sized to fit; about 16 characters max "
        "at full height), SPORT = run (two runners, as in the concept) | cycle | swim | tri (swim, bike and run "
        f"icons), HOOKS (default {HOOKS}; width = (HOOKS - 1) x {HOOK_PITCH:.0f} + {2 * END_MARGIN:.0f} mm), "
        "HOOK_STYLE = brass (cup hooks, default, matches the concept) | tab (laser-cut walnut hook tabs glued "
        "through slots: no hardware supplier needed for hooks).\n\n"
        f"SECTIONS: the board is {W:.0f} mm wide, more than 508 mm, so the walnut face is cut in "
        f"{len(face_secs)} sections whose seam(s) run through the word spaces of the headline (x = "
        + ", ".join(f"{s:.0f}" for s in face_seams) + " mm), the birch backer in "
        f"{len(back_secs)} pieces with staggered seams (x = " + (", ".join(f"{s:.0f}" for s in back_seams) or "none")
        + " mm), and the 480 mm rear rails and the overlays bridge every seam: a lapped (staggered) lamination "
        "like the hall-of-fame kit. The face seam shows as a hairline in the walnut; both edges come from one cut "
        "line, so it closes tight.\n\n"
        "FONT: the headline uses Georgia Bold (geom.FONTS 'serif_bold', already used across the catalog), "
        f"condensed to {FONT_CONDENSE:.0%} width; no Windows/Office display fonts.\n\n"
        "Concept differences: the concept's slotted rail and end posts are "
        "simplified to ribbon slots and two end notches. Medals and ribbons in the 3D model are display props, NOT "
        "part of the kit. The two runners are generic drawn figures (no traced photo). Test cut first: the cup-hook hold.\n\n"
        "3D MODEL: after blender_build.py, run the slug post-step `blender -b --factory-startup --python "
        "medal_hanger_blender.py -- --samples 64` (flat-shades the prop medals, brighter gold render for the sun, "
        "re-renders the preview and re-exports the Draco GLB).\n" + fulfil)

    return Product(
        slug, "Miles & Medals Medal Hanger", 89, "award", summary, parts,
        components=comps, camera="wall", stand="wall", priority=1,
        hardware=hardware, assembly=asm,
        sample_text=f"{headline.upper()}; silhouette: {sport}",
        personalization=("Headline (up to ~16 characters, e.g. MILES & MEDALS, 26.2, SWIM BIKE RUN, a name or club). "
                         "Silhouette: run / cycle / swim / tri. Number of hooks (6 standard, 8 extra wide)."),
        process_notes=notes,
    )


@product
def medal_hanger():
    return build()


# ------------------------------------------------------------------ variant CLI
def write_variant(headline, sport, hooks, hook_style):
    from export import export_product
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    tag = "".join(c if c.isalnum() else "-" for c in headline.lower()).strip("-")
    vslug = f"{SLUG}-{tag}-{sport}-{hooks}h" + ("-tab" if hook_style == "tab" else "")
    out = os.path.join(root, "06_Production_Files", SLUG, "variants")
    prod = build(headline, sport, hooks, hook_style, slug=vslug)
    rows, problems = export_product(prod, out, os.path.join(out, "_3d"))
    return vslug, rows, problems


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Write a medal-hanger variant (files in variants/)")
    ap.add_argument("--headline", default=HEADLINE)
    ap.add_argument("--sport", default=SPORT, choices=sorted(SPORTS))
    ap.add_argument("--hooks", type=int, default=HOOKS)
    ap.add_argument("--hook-style", default=HOOK_STYLE, choices=["brass", "tab"])
    a = ap.parse_args()
    vslug, rows, problems = write_variant(a.headline, a.sport, a.hooks, a.hook_style)
    print(("OK   " if not problems else "CHECK ") + vslug, len(rows), "part files",
          "" if not problems else " | ".join(problems))
