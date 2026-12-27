"""Round 16 kit (#211): "Retire their number." A desk-size gym rafter banner on a walnut gallows stand.

Concept (09_Ideabook/concepts/round16/PROMPT.md #211, written, no image): a rafter-style championship banner,
about 7 x 10 in, in the team colour (navy) 3 mm acrylic with a notched swallow-tail bottom and a contrasting
stripe border, a big layered number "12", "COACH DAVIS" over "1998 — 2026" and "HENDERSON HAWKS" across the
top band, hanging from a walnut crossbar on a slim walnut gallows stand.

Banner stack, back -> front (all 3 mm Ponoko colour acrylic, stuck together with clear adhesive dots):
  backer      ACCENT (white): the banner outline grown 4.5 mm = the contrasting stripe border all round,
              swallow-tail included.
  body        BODY (blue/"navy"): the banner with the swallow-tail notch and 2 hanging tabs on top.
  team        ACCENT: "HENDERSON HAWKS" sitting on a full-width rule = the top band. ONE piece.
  name        ACCENT: "COACH DAVIS" sitting on a rule, "1998 — 2026" hanging under it. ONE piece.
  trim        TRIM (gold mirror): the number grown 4 mm (one piece per digit, counters kept as holes).
  number      ACCENT: the big block number (own drawn athletic block digits, one piece per digit; the
              counters of 0 4 6 8 9 are holes, so they are never lost: the trim / body show through them).
Stand (walnut 6.4, Ponoko): ONE gallows frame (foot bar + post + crossbar arm + knee fillet), a post_back strip
in 3.2 mm walnut glued behind the post (9.6 mm post), 2 runners cross-lapped into the foot bar. The banner hangs from the
crossbar on 2 brass split rings.

World: X right, -Y = front, Z up, mm. Upright parts are drawn in world (x, z) and posed upright(0, y_back, 0).

Orders (the custom part is the product):
    python kit_retired_number_banner.py --number 12 --name "COACH DAVIS" --years "1998 — 2026" \
        --team "HENDERSON HAWKS" --body blue --accent white --trim gold [--order-id A1001]
    python kit_retired_number_banner.py --csv orders.csv [--name-batch nov-week1]
        columns: number, name, years, team [, body, accent, trim, order_id]
    python kit_retired_number_banner.py --digits      (validates all ten digits + writes the digit proof sheet)
    python kit_retired_number_banner.py --cost

Blender:
    blender -b --factory-startup --python blender_build.py -- --no-render retired-number-banner
    blender -b --factory-startup --python fixkit_post.py -- --samples 64 retired-number-banner
    blender -b --factory-startup --python retired_number_banner_blender.py -- --samples 64   (desk preview)
"""
import os
import sys

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import costing
import fixkit_post
import geom as G
import model
from builders import upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "retired-number-banner"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

# Ponoko 3 mm stock colours: name -> (material key, label, render key, Blender linear tint, roughness, coat)
# (same keys/labels as kit_senior_athlete_silhouette so the two kits share materials)
COLOURS = {
    "blue":   ("acrylic_blue_3", "Cast acrylic, blue 3 mm (Ponoko stock colour)", "navy",
               (0.006, 0.016, 0.085), 0.10, 0.5),
    "black":  ("acrylic_black_3", "Cast acrylic, black gloss 3 mm (Ponoko stock colour)", "black_metal",
               (0.006, 0.006, 0.007), 0.08, 0.6),
    "red":    ("acrylic_red_3", "Cast acrylic, red 3 mm (Ponoko stock colour)", "burgundy_photo",
               (0.36, 0.004, 0.008), 0.18, 0.35),
    "green":  ("acrylic_green_3", "Cast acrylic, green 3 mm (Ponoko stock colour)", "forest_photo",
               (0.01, 0.16, 0.04), 0.08, 0.6),
    "purple": ("acrylic_purple_3", "Cast acrylic, purple 3 mm (Ponoko stock colour)", "navy",
               (0.10, 0.02, 0.30), 0.08, 0.6),
    "orange": ("acrylic_orange_3", "Cast acrylic, orange 3 mm (Ponoko stock colour)", "ochre_photo",
               (0.80, 0.17, 0.01), 0.08, 0.6),
    "yellow": ("acrylic_yellow_3", "Cast acrylic, yellow 3 mm (Ponoko stock colour)", "ochre_photo",
               (0.85, 0.55, 0.01), 0.08, 0.6),
    "white":  ("acrylic_white_3", "Cast acrylic, white 3 mm", "cream", (0.80, 0.80, 0.78), 0.12, 0.4),
    "gold":   ("acrylic_gold_3", "Mirror acrylic, gold 3 mm (Ponoko stock colour)", "gold_mirror", None, 0.08, 0.0),
}
ALIASES = {"navy": "blue", "royal": "blue", "gold_mirror": "gold", "maroon": "red", "crimson": "red"}
for _n, (_k, _lab, _r, *_x) in COLOURS.items():
    model.MATERIALS.setdefault(_k, dict(t=3.0, label=_lab, render=_r, laser=True))

# ---------------------------------------------------------------- customer data (exact concept text)
NUMBER = "12"
NAME = "COACH DAVIS"
YEARS = "1998 — 2026"
TEAM = "HENDERSON HAWKS"
BODY_COL, ACCENT_COL, TRIM_COL = "blue", "white", "gold"

# ---------------------------------------------------------------- sizes (mm)
C = SLOT_CLEARANCE
TW = model.MATERIALS["walnut_6"]["t"]        # 6.4
TA = 3.0
GLUE = 0.3                                   # adhesive-dot gap between acrylic layers
BW, BH = 178.0, 254.0                        # banner body 7 x 10 in (tail tips to top edge)
NOTCH = 38.0                                 # swallow-tail notch depth at the centre
RIM = 4.5                                    # stripe border (backer showing round the body)
TAB_X, TAB_W, TAB_H, HOLE_D = 62.0, 17.0, 14.0, 4.2
RULE_L, RULE_T = 160.0, 3.4                  # lettering rules
BOLD = 0.4                                   # stroke growth on the lettering (bars >= 2.4 mm)
TEAM_CAP, NAME_CAP, YEARS_CAP = 12.0, 14.0, 12.0
NUM_H, NUM_W, NUM_W1, NUM_S, NUM_GAP = 100.0, 62.0, 38.0, 18.0, 12.0
TRIM = 4.0                                   # gold trim growth round each digit
NUM_ZONE = (100.0, 214.0)                    # body-local y range for the trimmed number
NUM_MAX_W = 150.0

# stand
Z_BANNER = 40.0                              # tail tips above the table
Z_TOP_BODY = Z_BANNER + BH                   # 294
RING_R, RING_WIRE = 9.0, 0.9                 # 20 mm brass split ring (centreline radius, wire radius)
HOLE_UP = TAB_H / 2                          # tab hole centre above the body top
Z_TAB_HOLE = Z_TOP_BODY + HOLE_UP
Z_ARM = round(Z_TAB_HOLE + (HOLE_D / 2 - RING_WIRE) + 2 * RING_R - 8.0, 1)   # arm underside
ARM_H = 16.0
Z_ARM_HOLE = Z_ARM + ARM_H / 2
POST_W = 22.0
POST_X1 = -BW / 2 - RIM - 12.0               # post right edge
POST_X0 = POST_X1 - POST_W
ARM_X1 = BW / 2 + 16.0                       # crossbar end
POST_TOP = Z_ARM + ARM_H + 12.0
FOOT_H = 18.0
FOOT_X0, FOOT_X1 = POST_X0 - 20.0, ARM_X1 + 6.0
RUN_L = 112.0
RUN_XS = (FOOT_X0 + 12.0, FOOT_X1 - 12.0)
FILLET = 24.0
# Y planes: body centred on y = 0 (the crossbar too, so the rings pass straight through both)
Y_BODY = TA / 2                              # body back face
Y_BACKER = Y_BODY + GLUE + TA                # backer back face
Y_FRONT = -TA / 2 - GLUE                     # back face of the front layers (lettering, trim)
Y_NUM = Y_FRONT - TA - GLUE                  # back face of the number
Y_FRAME = TW / 2                             # frame back face (frame centred on y = 0)
Y_RUN = 1.6                                  # runner centre (under the banner + post stack)

EXPECTED_COUNTERS = {"0": 1, "1": 0, "2": 0, "3": 0, "4": 1, "5": 0, "6": 1, "7": 0, "8": 2, "9": 1}


def colour(name):
    name = ALIASES.get(name.lower().strip(), name.lower().strip())
    if name not in COLOURS:
        raise ValueError(f"colour '{name}' is not a Ponoko 3 mm stock colour: {', '.join(COLOURS)}")
    return name, COLOURS[name]


# ---------------------------------------------------------------- athletic block digits (own geometry)
def _stroke(path, s):
    return LineString(path).buffer(s / 2, cap_style="square", join_style="mitre", mitre_limit=10)


def block_digit(d, h=NUM_H, s=NUM_S):
    """One athletic block digit, lower-left at (0, 0), height h; outer corners chamfered, counters as holes."""
    k = h / NUM_H
    w = {"1": NUM_W1, "4": NUM_W + 6.0}.get(d, NUM_W) * k
    s = s * k
    a = s / 2
    x0, x1, y0, y1, ym = a, w - a, a, h - a, h / 2
    P = {
        "0": [[(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0 - a)]],
        "1": [[(x1, y0 - a), (x1, y1)], [(a * 0.8, y1 - 0.24 * h), (x1, y1)]],
        "2": [[(x0, y1 - 0.16 * h), (x0, y1), (x1, y1), (x1, ym + 0.08 * h), (x0, y0 + 0.02 * h), (x0, y0),
               (x1 + a, y0)]],
        "3": [[(x0 - a, y1), (x1, y1), (x1, y0), (x0 - a, y0)], [(x0 + 0.18 * w, ym), (x1, ym)]],
        "4": [[(x1, y0 - a), (x1, y1), (x0, h * 0.28 + a * 0.6)], [(x0, h * 0.28), (x1, h * 0.28)]],
        "5": [[(x1 + a, y1), (x0, y1), (x0, ym + 0.05 * h), (x1, ym + 0.05 * h), (x1, y0), (x0 - a, y0)]],
        "6": [[(x1 + a, y1), (x0, y1), (x0, y0), (x1, y0), (x1, ym + 0.02 * h), (x0, ym + 0.02 * h)]],
        "7": [[(x0 - a, y1), (x1, y1), (x1, y1 - 0.08 * h), (x0 + 0.22 * w, y0 - a)]],
        "8": [[(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0 - a)], [(x0, ym + 0.02 * h), (x1, ym + 0.02 * h)]],
        "9": [[(x1, ym - 0.02 * h), (x0, ym - 0.02 * h), (x0, y1), (x1, y1), (x1, y0), (x0 - a, y0)]],
    }
    g = unary_union([_stroke(p, s) for p in P[d]]).intersection(box(0, 0, w, h))
    c = 0.14 * s                                         # chamfer the outer corners (athletic block look)
    g = g.buffer(-c, join_style="mitre").buffer(c, join_style="bevel")
    g = g.buffer(c * 0.5, join_style="mitre").buffer(-c * 0.5, join_style="round")   # ease the counter corners
    g = g.buffer(0)
    if g.geom_type != "Polygon":
        g = max(g.geoms, key=lambda q: q.area)
    return g, w


def trim_for(h):
    """Trim width scales with the digit (4 mm at full size, never under 3 mm)."""
    return max(3.0, TRIM * min(1.0, h / NUM_H))


def number_shapes(number, zone_w=NUM_MAX_W, zone_h=NUM_ZONE[1] - NUM_ZONE[0]):
    """White digits + gold trim (both lists of Polygons, one per digit) centred on (0, 0)."""
    def layout(h):
        out, x = [], 0.0
        for i, d in enumerate(number):
            g, w = block_digit(d, h)
            out.append(affinity.translate(g, x, 0))
            x += w + NUM_GAP * h / NUM_H
        return out, x - NUM_GAP * h / NUM_H
    h = min(NUM_H, zone_h - 2 * TRIM - 6.0)
    digs, w = layout(h)
    if w + 2 * TRIM > zone_w:
        h *= (zone_w - 2 * TRIM) / w
        digs, w = layout(h)
    digs = [affinity.translate(g, -w / 2, -h / 2) for g in digs]
    trims = [g.buffer(trim_for(h), join_style="mitre") for g in digs]
    return digs, trims, h


def check_digit(d, h=NUM_H):
    """Return a list of problems for one digit at height h (white piece and gold trim)."""
    from export import min_web
    probs = []
    g, _ = block_digit(d, h)
    t = g.buffer(trim_for(h), join_style="mitre")
    for nm, q, min_hole in (("digit", g, 40.0), ("trim", t, 12.0)):
        if q.geom_type != "Polygon":
            probs.append(f"{d} {nm}: not one connected piece ({q.geom_type})")
            continue
        holes = [Polygon(r).area for r in q.interiors]
        if len(holes) != EXPECTED_COUNTERS[d]:
            probs.append(f"{d} {nm}: {len(holes)} counters, expected {EXPECTED_COUNTERS[d]}")
        if holes and min(holes) < min_hole:
            probs.append(f"{d} {nm}: counter only {min(holes):.0f} mm2")
        w = min_web(q)
        if w < 2.0:
            probs.append(f"{d} {nm}: thin web {w:.1f} mm")
    return probs


def validate_digits(heights=(NUM_H, NUM_H * 0.62)):
    """All ten digits at full size and at the smallest size a 3-digit number shrinks to."""
    probs = []
    for h in heights:
        for d in "0123456789":
            probs += [f"h={h:.0f}: {p}" for p in check_digit(d, h)]
    return probs


# ---------------------------------------------------------------- banner outlines (body-local: x centred, y up)
def body_outline():
    pts = [(-BW / 2, 0.0), (0.0, NOTCH), (BW / 2, 0.0), (BW / 2, BH), (-BW / 2, BH)]
    return Polygon(pts)


def body_shape():
    tabs = []
    for sx in (-1, 1):
        t = unary_union([G.rect(TAB_W, TAB_H - TAB_W / 2 + 2.0, sx * TAB_X - TAB_W / 2, BH - 2.0),
                         G.circle(sx * TAB_X, BH + TAB_H - TAB_W / 2, TAB_W / 2, 48)])
        tabs.append(t.difference(G.circle(sx * TAB_X, BH + HOLE_UP, HOLE_D / 2, 32)))
    return unary_union([body_outline()] + tabs).buffer(0)


def backer_shape():
    return body_outline().buffer(RIM, join_style="mitre", mitre_limit=3.0)


def _bold(g, b=BOLD):
    return g.buffer(b, quad_segs=6)


def team_piece(team, y_base):
    """Team name sitting on a full-width rule (rule top = baseline + 0.6, so every letter fuses into it)."""
    txt = _bold(G.text(team, "clean_bold", TEAM_CAP, 0, y_base, "center", tracking=0.6, max_w=RULE_L - 10), 0.3)
    rule = G.rect(RULE_L, RULE_T, -RULE_L / 2, y_base + 0.6 - RULE_T)
    return G.drop_small_holes(unary_union([txt, rule]).buffer(0), 1.5), txt   # slivers only (counters >= 4 mm2)


def name_piece(name, years, y_rule):
    """Name sitting on the rule (rule = y_rule .. y_rule + RULE_T), years hanging from its underside."""
    y_base = y_rule + RULE_T - 0.6
    nm = _bold(G.text(name, "clean_bold", NAME_CAP, 0, y_base, "center", tracking=1.8, max_w=RULE_L - 10))
    rule = G.rect(RULE_L, RULE_T, -RULE_L / 2, y_rule)
    yr, yr_dash = years_line(years, y_rule + 0.6)
    return G.drop_small_holes(unary_union([nm, rule, yr]).buffer(0), 1.5), unary_union([nm, yr])


def years_line(years, y_top):
    """'1998 — 2026' hanging from y_top: the digit groups touch the rule, the dash is drawn as a bar that
    reaches into the digits on both sides so the whole line is one piece."""
    parts = [p.strip() for p in years.replace("–", "—").replace(" - ", "—").split("—")]
    font, cap = "clean_bold", YEARS_CAP
    groups = [_bold(G.text(p, font, cap, 0, 0, "left", tracking=1.2)) for p in parts if p]
    top = max(g.bounds[3] for g in groups)
    dash_len, bar_h = 12.0, 2.6
    widths = [g.bounds[2] - g.bounds[0] for g in groups]
    total = sum(widths) + (dash_len + 4.0) * (len(groups) - 1)
    x, out = -total / 2, []
    for i, g in enumerate(groups):
        g = affinity.translate(g, x - g.bounds[0], y_top - top)
        out.append(g)
        x += widths[i] + dash_len + 4.0
    geo = unary_union(out)
    if len(out) > 1:
        yc = y_top - cap * 0.52
        band = box(-1e3, yc - bar_h / 2, 1e3, yc + bar_h / 2)
        bars = []
        for a, b in zip(out, out[1:]):
            la, lb = a.intersection(band), b.intersection(band)
            xa = la.bounds[2] - 0.9 if not la.is_empty else a.bounds[2] - 0.9
            xb = lb.bounds[0] + 0.9 if not lb.is_empty else b.bounds[0] + 0.9
            bars.append(G.rect(xb - xa, bar_h, xa, yc - bar_h / 2))
        geo = unary_union([geo] + bars)
    return geo.buffer(0), None


def counters_kept(piece, letters):
    """Every counter of the lettering must still be an open hole in the cut piece."""
    lost = 0
    for p in G.polys(letters):
        for r in p.interiors:
            hole = Polygon(r)
            if hole.area < 1.0:
                continue
            probe = hole.buffer(-0.25)
            if probe.is_empty or not piece.intersection(probe).is_empty:
                lost += 1
    return lost


# ---------------------------------------------------------------- stand
def frame_shape():
    """Gallows frame in world (x, z): foot bar, post, crossbar arm, knee fillet, rounded post cap + arm end."""
    foot = G.rrect(FOOT_X1 - FOOT_X0, FOOT_H, 4.0, FOOT_X0, 0.0)
    post = G.rect(POST_W, POST_TOP - POST_W / 2 - 1.0, POST_X0, 1.0)
    cap = G.circle(POST_X0 + POST_W / 2, POST_TOP - POST_W / 2, POST_W / 2, 48)
    arm = unary_union([G.rect(ARM_X1 - ARM_H / 2 - POST_X1 + 1.0, ARM_H, POST_X1 - 1.0, Z_ARM),
                       G.circle(ARM_X1 - ARM_H / 2, Z_ARM + ARM_H / 2, ARM_H / 2, 48)])
    knee = G.rect(FILLET, FILLET, POST_X1 - 0.5, Z_ARM - FILLET + 0.5).difference(
        G.circle(POST_X1 + FILLET, Z_ARM - FILLET, FILLET, 96))
    heel = G.rect(14.0, 14.0, POST_X1 - 0.5, FOOT_H - 0.5).difference(G.circle(POST_X1 + 14.0, FOOT_H + 14.0, 14.0, 64))
    heel2 = G.rect(14.0, 14.0, POST_X0 - 13.5, FOOT_H - 0.5).difference(G.circle(POST_X0 - 14.0, FOOT_H + 14.0, 14.0, 64))
    g = unary_union([foot, post, cap, arm, knee, heel, heel2]).buffer(0)
    holes = unary_union([G.circle(sx * TAB_X, Z_ARM_HOLE, HOLE_D / 2, 32) for sx in (-1, 1)])
    slots = unary_union([G.rect(TW + C, FOOT_H / 2 + 0.5, x - (TW + C) / 2, -0.5) for x in RUN_XS])
    return g.difference(holes).difference(slots).buffer(0)


def post_back_shape():
    return unary_union([G.rect(POST_W, POST_TOP - POST_W / 2 - 1.0, POST_X0, 0.0),
                        G.circle(POST_X0 + POST_W / 2, POST_TOP - POST_W / 2, POST_W / 2, 48)]).buffer(0)


def runner_shape():
    """Runner in (world y, z); slot from the top takes the frame foot bar."""
    r = G.rrect(RUN_L, FOOT_H, 4.0, Y_RUN - RUN_L / 2, 0.0)
    slot = G.rect(TW + C, FOOT_H / 2 + 0.5, -TW / 2 - C / 2, FOOT_H / 2)
    return r.difference(slot).buffer(0)


# ---------------------------------------------------------------- costing (costing.py rates)
RATE_ALIAS = {k: "acrylic_white_3" for _, (k, *_r) in COLOURS.items() if k not in costing.RATES}
HW_COST, BOX_COST = 1.60, 4.00
PRICE = 139


def cost(parts, price=PRICE, n=10):
    """Same method as kit_senior_athlete_silhouette: bounding-box material x waste, cut length, $1/sq in
    engraving; route minimum spread over a batch of n; hardware, box and card fee per unit."""
    tot, mats, per = 0.0, set(), {}
    for p in parts:
        _, sqft, cut_rate = costing.RATES[RATE_ALIAS.get(p.material, p.material)][:3]
        c = 0.0
        for q in G.polys(p.shape):
            x0, y0, x1, y1 = q.bounds
            c += (x1 - x0) / 25.4 * (y1 - y0) / 25.4 / 144 * costing.WASTE * sqft
        c += p.shape.boundary.length / 25.4 * cut_rate
        c += costing.engrave_sqin(p.engrave) * costing.ENGRAVE_PER_SQIN
        per[p.name] = p.qty * c
        tot += p.qty * c
        mats.add(p.material)
    mn = costing.ROUTE_MIN["Pololu"] + costing.ROUTE_MIN_EXTRA_MAT["Pololu"] * (len(mats) - 1)
    fab = max(tot * n, mn) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    unit = fab + HW_COST + BOX_COST + fee
    return unit, (price - unit) / price, tot, per


def price_for(parts, margin=0.5):
    p = 30.0
    while cost(parts, p)[1] < margin and p < 500:
        p += 1.0
    return p


# ---------------------------------------------------------------- product
def banner_parts(number, name, years, team, body, accent, trim):
    """All acrylic parts in world coordinates + a dict of checks."""
    (bn, bc), (an, ac), (tn, tc) = colour(body), colour(accent), colour(trim) if trim else (None, (None,) * 6)
    cols = {bc[0], ac[0]} | ({tc[0]} if tn else set())
    if bc[0] == ac[0] or (tn and tc[0] in (bc[0], ac[0])):
        raise ValueError("body, accent and trim must be three different colours (Ponoko: 3 colours at most)")
    num = "".join(ch for ch in str(number) if not ch.isspace())
    if not (1 <= len(num) <= 3 and num.isdigit()):
        raise ValueError(f"number '{number}' must be 1-3 digits")

    W = lambda g: affinity.translate(g, 0, Z_BANNER)     # body-local -> world (x, z)
    y_team = BH - 11.0 - TEAM_CAP                         # team baseline
    team_g, team_txt = team_piece(team.upper(), y_team)
    name_g, name_txt = name_piece(name.upper(), years, 70.0)
    digs, trims, nh = number_shapes(num)
    zc = (NUM_ZONE[0] + NUM_ZONE[1]) / 2 + 2.0
    digs = [affinity.translate(g, 0, zc) for g in digs]
    trims = [affinity.translate(g, 0, zc) for g in trims]

    checks = []
    for nm, g, txt in (("team", team_g, team_txt), ("name", name_g, name_txt)):
        if g.geom_type != "Polygon":
            checks.append(f"{nm} lettering is {len(G.polys(g))} pieces, not one")
        lost = counters_kept(g, txt)
        if lost:
            checks.append(f"{nm} lettering: {lost} counters filled")
        if not g.within(body_outline().buffer(-3.0)):
            checks.append(f"{nm} lettering runs off the banner")
    for d in sorted(set(num)):
        checks += check_digit(d, nh)
    if not unary_union(trims).within(body_outline().buffer(-3.0)):
        checks.append("number runs off the banner")
    if unary_union(trims).intersects(unary_union([team_g, name_g]).buffer(4.0)):
        checks.append("number crowds the lettering")
    if checks:
        raise ValueError("; ".join(checks))

    parts = [
        Part("banner_backer", ac[0], W(backer_shape()), poses=[upright(0, Y_BACKER, 0)],
             note=f"{an.capitalize()} backer: the banner outline grown {RIM} mm = the stripe border all round "
                  "(swallow-tail included). Body stuck centred on its front."),
        Part("banner_body", bc[0], W(body_shape()), poses=[upright(0, Y_BODY, 0)],
             note=f"{bn.capitalize()} banner body ({BW:.0f} x {BH:.0f} mm, {NOTCH:.0f} mm swallow-tail notch) with "
                  "2 hanging tabs; everything else is stuck on it."),
        Part("team_band", ac[0], W(team_g), poses=[upright(0, Y_FRONT, 0)],
             note=f"{an.capitalize()} \"{team.upper()}\" on its rule (the top band), ONE piece; rule ends "
                  f"{(BW - RULE_L) / 2:.0f} mm in from each edge."),
        Part("name_years", ac[0], W(name_g), poses=[upright(0, Y_FRONT, 0)],
             note=f"{an.capitalize()} \"{name.upper()}\" on its rule with \"{years}\" hanging under it, ONE piece."),
        Part("number", ac[0], W(unary_union(digs)), poses=[upright(0, Y_NUM, 0)],
             note=f"{an.capitalize()} number \"{num}\" ({nh:.0f} mm block digits), one piece per digit; the "
                  "counters are holes (nothing to place)."),
    ]
    if tn:
        parts.insert(4, Part("number_trim", tc[0], W(unary_union(trims)), poses=[upright(0, Y_FRONT, 0)],
                             note=f"{tn.capitalize()} trim: each digit grown {TRIM:.0f} mm, one piece per digit, "
                                  "counters kept as holes. Stuck on the body; the white digit sits centred on it."))
    used = [c for c in (bc, ac, tc) if c[0] is not None]
    return parts, used, num, nh


def stand_pieces():
    """The gallows outline split into 3 front-layer pieces (butt joints on the post): foot bar, post (with the
    knee fillet and the 2 heel fillets) and crossbar arm (with the round post cap). All 3 lap onto post_back."""
    f = frame_shape()
    cut = lambda z0, z1: f.intersection(box(-1e3, z0, 1e3, z1)).buffer(0)
    return cut(-1.0, FOOT_H), cut(FOOT_H, Z_ARM), cut(Z_ARM, 1e3)


def stand_parts():
    foot, post, arm = stand_pieces()
    return [
        Part("stand_foot", "walnut_6", foot, poses=[upright(0, Y_FRAME, 0)],
             note="Walnut foot bar; 2 slots underneath for the runners; its post end glues onto post_back."),
        Part("stand_post", "walnut_6", post, poses=[upright(0, Y_FRAME, 0)],
             note="Walnut post front with the knee fillet (under the crossbar) and 2 heel fillets; glues onto "
                  "post_back between the foot bar and the crossbar."),
        Part("stand_crossbar", "walnut_6", arm, poses=[upright(0, Y_FRAME, 0)],
             note="Walnut crossbar arm with the round post cap and 2 ring holes; its cap end glues onto post_back."),
        Part("post_back", "walnut_3", post_back_shape(), poses=[upright(0, Y_FRAME + model.MATERIALS["walnut_3"]["t"], 0)],
             note="Walnut 3.2 post back: the 3 front pieces glue onto it (9.6 mm post, lapped joints)."),
        Part("runner", "walnut_6", runner_shape(),
             poses=[Pose((x - TW / 2, 0.0, 0.0), (90, 0, 90)) for x in RUN_XS],
             note="2 walnut runners; their top slot cross-laps onto the foot bar's bottom slot."),
    ]


def build(number=NUMBER, name=NAME, years=YEARS, team=TEAM, body=BODY_COL, accent=ACCENT_COL, trim=TRIM_COL,
          post=True):
    bparts, used, num, nh = banner_parts(number, name, years, team, body, accent, trim)
    parts = bparts + stand_parts()
    if post:
        fixkit_post.reset(SLUG)
        fixkit_post.tints(SLUG, {k: (list(t), r, c) for k, _l, _r, t, r, c in used if t is not None})
    comps = [Component("brass_split_ring", "torus", (RING_R, RING_WIRE), "brass",
                       [Pose((sx * TAB_X, 0.0, Z_ARM_HOLE - RING_R), (0, 90, 0)) for sx in (-1, 1)])]
    unit, margin, fab, per = cost(parts, PRICE)
    p50 = price_for(parts)
    W_all, D_all, H_all = FOOT_X1 - FOOT_X0, RUN_L, POST_TOP
    cn = {k: n for n, (k, *_r) in COLOURS.items()}
    bname, aname = cn[used[0][0]], cn[used[1][0]]
    tname = cn[used[2][0]] if len(used) > 2 else None
    summary = (f"Desk rafter banner, {W_all:.0f} W x {D_all:.0f} D x {H_all:.0f} H mm ({W_all / 25.4:.1f} x "
               f"{D_all / 25.4:.1f} x {H_all / 25.4:.1f} in). A {BW / 25.4:.0f} x {BH / 25.4:.0f} in gym-rafter banner "
               f"in 3 mm {bname} acrylic with a swallow-tail bottom and a {aname} stripe border, a big layered "
               f"{aname} number \"{num}\"" + (f" trimmed in {tname} mirror" if tname == "gold" else
                                             (f" trimmed in {tname}" if tname else "")) +
               f", \"{name.upper()}\" over \"{years}\" and \"{team.upper()}\" across the top band, hanging on "
               "2 brass rings from the crossbar of a slim walnut gallows stand.")
    hardware = [
        "2 x brass split rings 20 mm (key-ring type, 1.8 mm wire) - banner tabs to the crossbar",
        "1 sheet of 20 x clear permanent adhesive dots 12 mm (e.g. Glue Dots High Tack, 0.3 mm) - the acrylic layers",
        "Wood glue (Titebond II), 5 ml sachet - the 3 front stand pieces onto post_back",
        "4 x self-adhesive felt pads 10 mm (under the runners)",
    ]
    assembly = [
        "Peel the paper / film off every acrylic part, front and back. Handle them by the edges.",
        "Stand: lay the walnut post_back flat. Glue the foot bar, the post (fillets out) and the crossbar (round "
        "cap on top) onto it, edge to edge, so the post_back is covered from the table to the cap, all bottoms "
        "flush and the crossbar square to the post. Weigh flat 30 minutes. Push the 2 runners' slots up onto the 2 slots under the "
        "foot bar (cross-lap) until all bottoms are flush. Stick 2 felt pads under each runner.",
        f"Banner: lay the {aname} backer flat. Put 6 adhesive dots on the back of the {bname} body (corners, middle, "
        f"one in each tail) and set it on the backer so an even {RIM:.1f} mm {aname} border shows all round and the "
        "2 tabs stick up above it. Press firmly.",
        f"Stick the \"{team.upper()}\" band near the top and the \"{name.upper()}\" piece above the swallow-tail "
        "(2-3 dots each, on the rule and the bigger letters), each centred so the navy margin at both rule ends is "
        "equal.",
        ("Stick each gold trim digit (2 dots) on the body, centred between the two lettering pieces, then stick the "
         "matching white digit (2 dots) on top so an even gold edge shows all round it - including inside the "
         "counters of 0, 4, 6, 8 and 9." if tname else
         "Stick each number digit (2-3 dots) centred between the two lettering pieces."),
        "Open each brass split ring with a thumbnail, thread it through a crossbar hole, then through the banner "
        "tab below, and wind it round until the end is tucked in. The banner hangs level, clear of the post.",
    ]
    fulfil = (
        "\n\n## How an order is made\n\n"
        "**What the customer sends** (order form fields): the number (1-3 digits), the name line (e.g. COACH "
        "DAVIS, up to ~16 characters), the years line (e.g. 1998 — 2026 or CLASS OF 2027), the team / club line "
        "(up to ~20 characters) and the team colours from the Ponoko stock list: body (blue = navy, black, red, "
        "green, purple, orange, yellow), accent (white, or gold), trim (gold mirror, or none).\n\n"
        "**The command** (from 08_Tools/keepsake_gen):\n\n"
        "    python kit_retired_number_banner.py --number 12 --name \"COACH DAVIS\" --years \"1998 — 2026\" "
        "--team \"HENDERSON HAWKS\" --body blue --accent white --trim gold --order-id A1001\n"
        "    python kit_retired_number_banner.py --csv orders.csv      (columns number, name, years, team "
        "[, body, accent, trim, order_id])\n\n"
        "Each order gets a folder in 06_Production_Files/retired-number-banner/batch/<batch>/<order>/ with one "
        "DXF + SVG per personalised acrylic part (backer, body, team_band, name_years, number_trim, number), a "
        "proof PNG and a batch_manifest.csv (OK / ERROR per row: unknown colour, 4+ digits, two parts the same "
        "colour, lettering that would not stay one piece). The build refuses any order where a counter would be "
        "lost or a lettering piece would split.\n\n"
        "**What goes to the fabricator:** Ponoko gets the order's 6 acrylic files (3 colours) plus the fixed "
        "walnut stand files (stand_foot, stand_post, stand_crossbar, post_back, runner x2 - the same every order, from this folder). "
        "The hardware bag (2 split rings, adhesive dots, glue sachet, felt pads) is pre-packed.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who |\n|---|---|\n"
        "| Cut the walnut stand (6 parts) and the 6 acrylic parts in 3 colours; pack flat with the hardware bag "
        "| Ponoko (one order, 4 materials) |\n"
        "| Split rings, adhesive dots, glue sachet, felt pads (pre-counted bag) | Hardware supplier, drop-shipped "
        "to Ponoko or the packer |\n"
        "| Per order: run the command above, look at the proof PNG, upload the files | Andrew (about 3 minutes) |\n"
        "| Glue the post strip, stick the 6 acrylic layers, hang the banner (about 20 minutes + 30 min glue) "
        "| Customer |\n\n"
        "Still needs Andrew's hands: the per-order command and proof check. Remove it with an order form that "
        "writes the CSV row, runs the generator and emails the proof to the customer to approve.")
    return Product(
        SLUG, "Retired Number Desk Banner", PRICE, "award", summary, parts, components=comps,
        camera="front_3q", priority=1, hardware=hardware, assembly=assembly,
        sample_text=f"{num} / {name.upper()} / {years} / {team.upper()}",
        personalization=(
            "Number (1-3 digits; 3 digits shrink to fit), name line (~16 characters), years line (~14 characters; "
            "a dash between two groups is drawn as a bar joining them), team line (~20 characters); colours from "
            "Ponoko 3 mm stock: body " + ", ".join(k for k in COLOURS if k not in ("white", "gold")) +
            " (navy = Ponoko blue), accent white or gold, trim gold or none (3 colours at most). Uploads: none. "
            "CSV batch: python kit_retired_number_banner.py --csv orders.csv (columns number, name, years, team "
            "[, body, accent, trim, order_id])."),
        process_notes=(
            "Built 2026-11-03 from the written concept (round 16 #211; no concept image, no Codex). "
            "BANNER: 6 layers of 3 mm Ponoko acrylic stuck with clear adhesive dots (no solvent welding): an "
            f"accent backer grown {RIM} mm (the contrasting stripe border, swallow-tail included), the {BW:.0f} x "
            f"{BH:.0f} mm body with a {NOTCH:.0f} mm swallow-tail notch and 2 hanging tabs, then on its front the "
            "team band and the name/years piece (accent), the gold trim and the accent number. "
            "NUMBER: own athletic block digits (geometry in this module, not a font), stroke 18% of the height, "
            "chamfered corners. Counters are kept by LAYERING: every digit is one solid piece with its counters "
            "as holes, stuck on the trim/body, so nothing can drop out. validate_digits() checks all ten digits "
            "(one piece, counter count 0:1 4:1 6:1 8:2 9:1, counter area, web >= 2 mm) for the white digit and "
            "the gold trim at full size and at the 3-digit size; build() re-checks the ordered digits and "
            "refuses the order if any check fails (`--digits` writes the proof sheet). "
            "LETTERING: Outfit SemiBold (geom.FONTS clean_bold, open licence) grown 0.4 mm so every bar is >= 2.4 mm. "
            "Each line is ONE cut piece: the team letters sit fused on a rule; the name sits on a rule and the "
            "years hang from its underside, the dash being a bar that reaches into the digits on both sides. "
            "Letter counters stay open (checked per order). "
            "STAND: walnut 6.4 gallows: the front layer is 3 pieces (foot bar; post with a 24 mm knee fillet and 2 "
            "heel fillets; crossbar arm with the round post cap) butted end to end and lapped onto one post_back "
            "strip in 3.2 mm walnut (a 9.6 mm post; split so the walnut nests as bars instead of one 270 x 346 mm L), plus 2 "
            "runners cross-lapped under the foot bar. The banner hangs on 2 x 20 mm brass split rings "
            "through the crossbar and the tabs; the body and the crossbar share a centre plane so the rings hang "
            "straight. "
            "VENDOR SPLIT: everything is Ponoko in one order - walnut 6.4 (Pololu has no walnut) and the 3 acrylic "
            "colours blue, white and gold mirror (Pololu cuts only clear). No UV print, so no $50 setup. "
            f"PRICE ${PRICE} (a guess at the Etsy market: custom retired-number / senior-night banners and coach "
            "retirement gifts in layered acrylic on hardwood run about $89-149). COST (costing.py rates, batch "
            f"10, Ponoko colour acrylic at the 3 mm acrylic rate, walnut at the walnut_6 estimate, ${HW_COST:.2f} "
            f"hardware, ${BOX_COST:.2f} mailer box, card fee): fabrication ${fab:.2f}, unit ${unit:.2f}, margin "
            f"{margin * 100:.1f}% at ${PRICE}; 50% needs ${p50:.0f}. Biggest costs: "
            + ", ".join(f"{k} ${v:.2f}" for k, v in sorted(per.items(), key=lambda kv: -kv[1])[:4]) + ". "
            "HONEST NOTES: Ponoko's stock blue is a deep royal blue, not a true navy - order a swatch; the render "
            "tints it dark. The white letters are cut acrylic, so they read like the felt letters of a real "
            "rafter banner. NEEDS A TEST CUT: the runner cross-lap fit, the 2.4 mm lettering bars in white "
            "acrylic, and how level the banner hangs on the rings." + fulfil),
    )


@product
def retired_number_banner():
    return build()


# ---------------------------------------------------------------- orders
def write_order(prod, out_dir, label):
    import r12_corp as R
    from export import proof_sheet
    os.makedirs(out_dir, exist_ok=True)
    acr = [p for p in prod.parts if not p.material.startswith("walnut")]
    for p in acr:
        R.write_part_files(p, out_dir, p.name, f"{SLUG} - {p.name} - {label} - {model.MATERIALS[p.material]['label']}")
    proof_sheet(Product(prod.slug, f"{prod.name} - {label}", prod.price, prod.category, "", acr),
                os.path.join(out_dir, "proof.png"))
    return [p.name for p in acr]


def run_rows(rows, batch):
    import csv
    import r12_corp as R
    out = os.path.join(ROOT, "06_Production_Files", SLUG, "batch", batch)
    os.makedirs(out, exist_ok=True)
    man = []
    for i, r in enumerate(rows, 1):
        rec = {"row": i, "number": r.get("number", ""), "name": r.get("name", ""), "years": r.get("years", ""),
               "team": r.get("team", ""), "colours": "", "folder": "", "status": ""}
        try:
            num, nm = r["number"].strip(), r["name"].strip()
            yrs, tm = r.get("years", "").strip(), r.get("team", "").strip()
            if not (num and nm and yrs and tm):
                raise ValueError("number, name, years and team are required")
            body, acc = r.get("body") or BODY_COL, r.get("accent") or ACCENT_COL
            trim = r.get("trim", TRIM_COL) if "trim" in r else TRIM_COL
            trim = None if (trim or "").lower() in ("", "none", "-") else trim
            prod = build(num, nm, yrs, tm, body, acc, trim, post=False)
            oid = R.tag(r.get("order_id", "")) or f"{i:03d}"
            d = os.path.join(out, f"{oid}_{num}_{R.tag(nm)[:24]}")
            write_order(prod, d, f"{num} {nm.upper()}")
            rec.update(colours=f"{body}/{acc}/{trim or 'none'}", folder=os.path.basename(d), status="OK")
        except Exception as e:   # noqa: BLE001 - report the row, keep going
            rec["status"] = f"ERROR: {e}"
        man.append(rec)
        print(f"{rec['status'][:60]:60} {rec['folder'] or '-'}")
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(man[0].keys()))
        w.writeheader()
        w.writerows(man)
    print("->", out)
    return man


def digit_sheet(path=None):
    """Proof sheet: all ten digits, white over gold trim over navy, full size and 3-digit size."""
    from PIL import Image, ImageDraw
    path = path or os.path.join(ROOT, "06_Production_Files", SLUG, "digit_check.png")
    S = 2.2
    im = Image.new("RGB", (int(10 * 92 * S) + 40, int(2 * 128 * S) + 60), (16, 28, 64))
    dr = ImageDraw.Draw(im)
    for row, h in enumerate((NUM_H, NUM_H * 0.62)):
        x = 20.0
        for d in "0123456789":
            g, w = block_digit(d, h)
            t = g.buffer(trim_for(h), join_style="mitre")
            oy = 30 + row * 128 * S + (110 - h) * S

            def f(c, ox=x):
                return [(ox + (px + TRIM) * S, oy + (h + TRIM - py) * S) for px, py in c]
            for geo, col in ((t, (214, 170, 72)), (g, (245, 245, 240))):
                for p in G.polys(geo):
                    dr.polygon(f(p.exterior.coords), fill=col)
                    for r in p.interiors:
                        dr.polygon(f(r.coords), fill=(214, 170, 72))
            for r in t.interiors:          # navy body shows through the trim's counters
                dr.polygon(f(r.coords), fill=(16, 28, 64))
            ok = not check_digit(d, h)
            dr.text((x, oy - 16), f"{d} {'OK' if ok else 'FAIL'}", fill=(255, 255, 255))
            x += 92 * S
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
    return path


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Retired-number desk banner: personalised cut files per order")
    ap.add_argument("--number")
    ap.add_argument("--name")
    ap.add_argument("--years")
    ap.add_argument("--team")
    ap.add_argument("--body", default=BODY_COL)
    ap.add_argument("--accent", default=ACCENT_COL)
    ap.add_argument("--trim", default=TRIM_COL, help="gold, another stock colour, or none")
    ap.add_argument("--order-id", default="")
    ap.add_argument("--csv", help="columns number, name, years, team [, body, accent, trim, order_id]")
    ap.add_argument("--name-batch", default=None, help="batch folder name")
    ap.add_argument("--digits", action="store_true", help="validate all ten digits and write the proof sheet")
    ap.add_argument("--cost", action="store_true")
    a = ap.parse_args()
    if a.digits:
        probs = validate_digits()
        print("\n".join(probs) if probs else "all ten digits OK (one piece, counters kept, webs >= 2 mm), "
              "white and trim, full and 3-digit size")
        print("->", digit_sheet())
        sys.exit(1 if probs else 0)
    elif a.cost:
        for n in ("12", "8", "100", "88"):
            p = build(number=n, post=False)
            u, m, fab, per = cost(p.parts)
            print(f"{n:4} fab ${fab:6.2f} unit ${u:6.2f} margin {m * 100:5.1f}% at ${PRICE}; 50% needs "
                  f"${price_for(p.parts):.0f}")
        for k, v in sorted(per.items(), key=lambda kv: -kv[1]):
            print(f"     {k:14} ${v:6.2f}")
    elif a.csv:
        import r12_corp as R
        man = run_rows(R.read_csv(a.csv), a.name_batch or R.tag(os.path.splitext(os.path.basename(a.csv))[0]))
        sys.exit(0 if all(m["status"] == "OK" for m in man) else 1)
    elif a.number:
        row = {"number": a.number, "name": a.name or "", "years": a.years or "", "team": a.team or "",
               "body": a.body, "accent": a.accent, "trim": a.trim, "order_id": a.order_id}
        man = run_rows([row], "single")
        sys.exit(0 if man[0]["status"] == "OK" else 1)
    else:
        ap.print_help()
