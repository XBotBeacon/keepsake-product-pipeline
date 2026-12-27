"""Niche kit (2026-12, police academy graduation): academy class plaque.

Concept: 09_Ideabook/image_queue/out/concept/academy-class-plaque/main.png: a portrait walnut backer with rounded
corners, a raised birch GENERIC shield (three-peak scalloped top, side points, ogee tip; no patch, badge design,
seal or agency name), four lines of bold condensed engraved text and one thin blue stripe that runs edge to edge
across the shield between the badge line and the class line.

Distinct from fire-shield / fire-shield-lite (red acrylic fire shield, crossed axes, rank banner, big number):
this is a plain police-style birch shield on walnut, text-led, with one inset blue acrylic stripe and no emblem.

Parts (3 laser materials, 4 parts, no joints, 1 acrylic colour = blue):
  backer        walnut 3.2, 200 x 250 mm, R10 corners. Plain.             (Ponoko)
  shield_upper  birch 3: the shield above the stripe, engraved name + badge lines.   (Pololu)
  stripe        blue cast acrylic 3, 6 mm band clipped to the shield outline.        (Ponoko)
  shield_lower  birch 3: the shield below the stripe, engraved class + date lines.   (Pololu)
The three shield pieces butt together on the walnut, so the blue stripe sits flush and reaches both edges, as in
the concept. Customer glues them; nothing is assembled by us.

World: backer centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import fixkit_post  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "academy-class-plaque"
LINES = ["OFFICER SAM PATEL", "BADGE 4127", "ACADEMY CLASS 27-01", "3.12.2027"]

model.MATERIALS.setdefault("acrylic_blue_3", dict(
    t=3.0, label="Cast acrylic, blue 3 mm (Ponoko stock colour)", render="navy", laser=True))
# costing.py has no coloured-acrylic rate: COSTING.md maps coloured cast acrylic 3 mm to $6/sq ft, $0.15/in
BLUE_RATE = ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm)",
             "https://www.ponoko.com/laser-cutting/acrylic")
costing.RATES.setdefault("acrylic_blue_3", BLUE_RATE)

MB, MS, MA = "walnut_3", "birch_3", "acrylic_blue_3"
tb, ts, ta = T(MB), T(MS), T(MA)
FONT = "sans"          # geom.FONTS key (Bahnschrift, a DIN-style grotesque): condensed + emboldened below

# ------------------------------------------------------------------ dimensions (mm)
BW, BH, BR = 200.0, 250.0, 10.0       # walnut backer
SW, SH = 166.0, 211.0                 # shield bounding box (concept: shield ~83% of the backer width)
SX0, SY0 = (BW - SW) / 2, 19.0        # shield lower-left on the backer (tip 19 mm above the bottom edge)
STRIPE_Y, STRIPE_H = 108.6, 6.0       # stripe band, shield coords (concept: ~53% up, ~6 mm)
# text: (cap mm, line centre y in shield coords). Concept caps are ~13-15 mm; they are reduced to keep the
# engraving boxes inside the cost budget (see BUILD_NOTES Step 0)
CAPS = (9.5, 10.0, 9.0, 10.0)
CENTRES = (160.8, 133.4, 80.1, 53.4)
K = 0.78               # glyph x-scale (condensed, like the concept's DIN-condensed lettering)
K_MIN = 0.70           # tightest condensing allowed (below it stems drop under 2 mm): the order goes to review
GAP = 0.9              # extra space between glyph advance boxes (mm, before emboldening)
BOLD = 0.55            # outward offset on the letters (round joins: soft engraved look)
MARGIN = 7.0           # birch kept clear between the text and the shield edge
MAX_TEXT_W = 140.0     # text column cap: longer lines are condensed, so engraving cost stays in budget
MIN_STROKE = 2.0

PRICE = 65
BULK_PRICE = 58        # per unit, 20+ plaques in one class order (shared class line, names / badges vary)
HW_COST = 0.65         # ESTIMATE: wood-glue sachet 0.30, 4 felt dots 0.20, self-adhesive sawtooth hanger 0.15
BOX = 2.00             # ESTIMATE: flat kraft mailer 270 x 220 + printed card
BULK_BOX = 0.95        # ESTIMATE: kraft sleeve + card per plaque, share of one master carton
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

PONOKO_MIN = 50.0      # Ponoko per-order floor (task rule 2026-12-15)
PONOKO = ("walnut", "acrylic_blue")


# ------------------------------------------------------------------ shield outline
def _catmull(pts, n=14):
    """Centripetal-ish Catmull-Rom through pts (end points repeated)."""
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                                    + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    out.append(pts[-1])
    return out


def _arc3(a, m, b, n=24):
    """Circular arc from a through m to b."""
    import math
    ax, ay = a
    bx, by = b
    cx_, cy_ = m
    d = 2 * (ax * (by - cy_) + bx * (cy_ - ay) + cx_ * (ay - by))
    ux = ((ax * ax + ay * ay) * (by - cy_) + (bx * bx + by * by) * (cy_ - ay) + (cx_ * cx_ + cy_ * cy_) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx_ - bx) + (bx * bx + by * by) * (ax - cx_) + (cx_ * cx_ + cy_ * cy_) * (bx - ax)) / d
    r = math.hypot(ax - ux, ay - uy)
    a0, a1, am = (math.atan2(p[1] - uy, p[0] - ux) for p in (a, b, m))

    def norm(x):
        while x < a0:
            x += 2 * math.pi
        return x
    a1n, amn = norm(a1), norm(am)
    if amn > a1n:                       # go the other way round
        a1n -= 2 * math.pi
    return [(ux + r * math.cos(a0 + (a1n - a0) * i / n), uy + r * math.sin(a0 + (a1n - a0) * i / n)) for i in range(n + 1)]


def shield_shape():
    """Generic shield, shield coords (x 0..SW, y 0..SH, tip at the bottom centre). Right half traced from the
    concept, mirrored: centre peak, concave scallop, side peak, straight shoulder to the side point, gently
    tucked side, convex flank and an ogee run into the pointed tip."""
    h = SW / 2
    top = (0.0, SH)
    side_peak = (53.0, SH - 5.0)
    scallop = _arc3(top, (27.0, SH - 13.0), side_peak)
    corner = (h, SH - 38.0)
    flank = _catmull([corner, (h - 3.0, SH - 60.0), (h - 3.6, 108.0), (h - 9.0, 52.0), (48.0, 26.0),
                      (22.0, 11.0), (0.0, 0.0)])
    right = scallop + [corner] + flank[1:]
    left = [(-x, y) for x, y in reversed(right)][1:-1]
    poly = Polygon(right + left).buffer(0)
    poly = poly.buffer(-1.2, join_style=1).buffer(1.2, join_style=1)      # soften the points (no needle tips)
    poly = poly.buffer(1.5, join_style=1).buffer(-1.5, join_style=1)      # and the inside corners
    return affinity.translate(poly.simplify(0.02), h, 0.0)


def _band(y0, y1):
    return box(-1.0, y0, SW + 1.0, y1)


def pieces():
    sh = shield_shape()
    lower = sh.intersection(_band(-1.0, STRIPE_Y))
    stripe = sh.intersection(_band(STRIPE_Y, STRIPE_Y + STRIPE_H))
    upper = sh.intersection(_band(STRIPE_Y + STRIPE_H, SH + 1.0))
    return sh, upper, stripe, lower


def _half_width(sh, y0, y1):
    """Usable text width of the shield between heights y0..y1 (the narrowest chord), minus MARGIN a side."""
    w = 1e9
    for i in range(9):
        y = y0 + (y1 - y0) * i / 8
        seg = sh.intersection(box(-1, y - 0.01, SW + 1, y + 0.01))
        w = min(w, seg.bounds[2] - seg.bounds[0])
    return min(w - 2 * MARGIN, MAX_TEXT_W)


# ------------------------------------------------------------------ text
def _line(s, cap, max_w):
    """Bold condensed line centred on x = SW/2 with baseline 0. Returns (geom, x-scale)."""
    sc = cap / G._cap_height(FONT)
    gl = [(G._glyph_geom(FONT, ch)) for ch in s]
    nat = sum(a for _, a in gl) * sc
    span = (len(s) - 1) * GAP + 2 * BOLD
    k = min(K, (max_w - span) / nat)
    if k < K_MIN:
        raise ValueError(f"line '{s}' too long: would need x-scale {k:.2f} < {K_MIN}")
    x, out = 0.0, []
    for g, a in gl:
        if not g.is_empty:
            out.append(affinity.translate(affinity.scale(g, sc * k, sc, origin=(0, 0)), x, 0.0))
        x += a * sc * k + GAP
    g = unary_union(out).buffer(BOLD, join_style=1)
    cx = (g.bounds[0] + g.bounds[2]) / 2
    return affinity.translate(g, SW / 2 - cx, 0.0), k


def text_geoms(lines=LINES):
    """Engraving per line in shield coords + the x-scale used per line."""
    sh = shield_shape()
    out, ks = [], []
    for s, cap, c in zip(lines, CAPS, CENTRES):
        base = c - cap / 2
        g, k = _line(s.upper(), cap, _half_width(sh, base - BOLD, base + cap + BOLD))
        out.append(affinity.translate(g, 0.0, base))
        ks.append(k)
    return out, ks


def min_stroke(geom, lo=0.5, hi=1.6):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses
    nothing but corner tips (< 0.6 mm^2 pieces). Same test as kit_first_salute_coin_plaque."""
    if geom is None or geom.is_empty:
        return 99.0

    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


# ------------------------------------------------------------------ assembly
LEAN = 9.0        # leans back against the wall on a shelf, like the concept


def _local(g, y0):
    """Shield coords -> part-local coords of a piece whose lowest edge is at y0."""
    return affinity.translate(g, 0.0, -y0)


def build(lines=LINES):
    sh, upper, stripe, lower = pieces()
    tx, ks = text_geoms(lines)
    eng_up = unary_union(tx[:2])
    eng_lo = unary_union(tx[2:])
    if not upper.buffer(-1.0).contains(eng_up) or not lower.buffer(-1.0).contains(eng_lo):
        raise ValueError("engraving runs into the shield edge or the stripe")
    xl = -BW / 2
    yu = STRIPE_Y + STRIPE_H
    parts = [
        Part("backer", MB, G.rrect(BW, BH, BR), poses=[upright(xl, 0.0, 0.0)],
             note="Walnut 3.2 backer, plain, rounded corners."),
        Part("shield_upper", MS, _local(upper, yu), engrave=_local(eng_up, yu),
             poses=[upright(xl + SX0, -tb, SY0 + yu)],
             note="Birch 3, top of the shield: name and badge lines engraved. Glue to the backer."),
        Part("stripe", MA, _local(stripe, STRIPE_Y), poses=[upright(xl + SX0, -tb, SY0 + STRIPE_Y)],
             note="Blue cast acrylic 3, 6 mm stripe, ends follow the shield outline. Peel the film first."),
        Part("shield_lower", MS, lower, engrave=eng_lo, poses=[upright(xl + SX0, -tb, SY0)],
             note="Birch 3, bottom of the shield: class and date lines engraved. Glue to the backer."),
    ]
    comps = [
        Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                  [Pose((-20.0, 0.0, BH - 24.0))], note="included: self-adhesive sawtooth hanger"),
    ]
    return parts, comps, min(ks)


# ------------------------------------------------------------------ cost (costing.py method, Ponoko route + floor)
def _route(mat):
    return "Ponoko" if mat.startswith(PONOKO) else costing.RATES[mat][0]


def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        mat = (maxx - minx) / 25.4 * (maxy - miny) / 25.4 / 144 * costing.WASTE * sqft
        cut_in = (p.shape.boundary.length + sum(l.length for l in p.open_cuts)) / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, route=_route(p.material), mat=mat, cut_in=cut_in,
                         cut=cut_in * cut_rate, eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN,
                         sqin=(maxx - minx) * (maxy - miny) / 645.16))
    return rows


def unit_cost(parts, n, price, box_=BOX, hw=HW_COST):
    """Unit cost for an order of n kits: Pololu min $25, Ponoko floor $50 per order."""
    by = {}
    for r in cost_rows(parts):
        by[r["route"]] = by.get(r["route"], 0.0) + r["mat"] + r["cut"] + r["eng"]
    mins = {"Pololu": costing.ROUTE_MIN["Pololu"], "Ponoko": PONOKO_MIN}
    fab = sum(max(v * n, mins.get(rt, 0.0)) for rt, v in by.items()) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab + hw + box_ + fee, by


NOTES = """Niche list: police academy graduation (about 827k US police jobs; classes graduate every few months, spring and December clusters). Buyers: parents and spouses, plus recruit-class bulk orders. Competition: crystal plaques $95-160, pens $12-22; few walnut layered pieces built around class and badge number. Median retail used: $55; price ${price} (+{over:.0f}%), an estimate.

**Design.** A walnut 3.2 backer ({bw:.0f} x {bh:.0f} mm, R{br:.0f}) carries a generic birch 3 shield ({sw:.0f} x {sh:.0f} mm): three-peak scalloped top, side points, ogee tip. No patch, badge design, seal, star, agency name or "thin blue line" flag graphic. The shield is cut into an upper and a lower piece with a 6 mm blue cast-acrylic stripe between them, so the stripe sits flush and runs edge to edge as in the concept. Text is Bahnschrift (geom.FONTS "sans", DIN-style) condensed to x {k:.2f} and emboldened {bold} mm with round joins; caps {caps} mm. Measured narrowest engraved stroke: **{ms:.2f} mm** (`min_stroke()`, morphological opening test).

**Vendor split.** Walnut backer and blue acrylic stripe: Ponoko (Pololu has no walnut or coloured acrylic). Birch shield pieces with all the engraving: Pololu (verified birch + engraving rates). Ponoko's $50 order floor is spread over a 10-unit order; Ponoko parts cost ${pon:.2f} a unit, above the $5 a unit at which the floor would bind, so it adds nothing at batch 10 (a single unit carries the whole $50). The whole kit can go to Ponoko as one order if Andrew prefers one shipment.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> four text lines -> `personalize.py --csv` writes the two birch shield files + packing slip | Store automation (`personalize.py`) | Only the two birch pieces change per order; backer and stripe never change. Long names are condensed, and anything below the stroke / fit checks goes to NEEDS_REVIEW.csv |
| Cut walnut backer + blue acrylic stripe | Fabricator: Ponoko | Standard files, off the laser finished |
| Cut + engrave the birch upper and lower shield pieces | Fabricator: Pololu | Per-order files |
| Glue sachet, felt dots, sawtooth hanger, mailer + card | Hardware supplier, drop-shipped to the packer | Stock catalogue items |
| Glue the lower piece, the stripe and the upper piece to the walnut; stick on the hanger or felt dots | Customer (~10 min + 1 h glue) | |
| Remaining Andrew touch | Merging the Ponoko and Pololu parcels | Remove by sending the whole kit to Ponoko (one vendor), or by Pololu packing the Ponoko parts |
"""


@product
def academy_class_plaque():
    fixkit_post.reset(SLUG)
    fixkit_post.tints(SLUG, {MA: ((0.012, 0.045, 0.52), 0.12, 0.6)})   # royal blue gloss acrylic
    parts, comps, k = build()
    prod = Product(
        SLUG, "Academy Class Graduation Plaque", PRICE, "service",
        f"Police academy graduation plaque, {BW:.0f} x {BH:.0f} x {tb + ts:.1f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): walnut backer, raised generic birch shield with an inset blue acrylic stripe, "
        f"engraved \"{LINES[0]}\" / \"{LINES[1]}\" / \"{LINES[2]}\" / \"{LINES[3]}\". Leans on a shelf or "
        f"hangs on the wall.",
        parts, components=comps, camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (back corners, wall-safe)",
                  "Self-adhesive sawtooth hanger (wall display)"],
        assembly=[
            "Peel the protective film off both faces of the blue stripe.",
            "Lay the walnut backer face up. Dry-fit the three shield pieces on it: lower piece, blue stripe, upper "
            "piece, edges butted so the outline is continuous. Centre the shield: about 17 mm of walnut each side "
            "at the side points and the tip 19 mm above the bottom edge.",
            "Glue one piece at a time with a thin layer (keep 3 mm clear of the edges): lower piece first, then the "
            "stripe pressed against it, then the upper piece pressed against the stripe.",
            "Lay a book on top and leave for 1 hour.",
            "Wall: stick the sawtooth hanger centred on the back, 20 mm below the top edge. Shelf: stick the felt "
            "dots on the back corners and lean it against the wall.",
        ],
        sample_text=" / ".join(LINES),
        personalization="Four lines: title + name (OFFICER SAM PATEL), badge (BADGE 4127), class "
                        "(ACADEMY CLASS 27-01), date (3.12.2027). Lines are condensed to fit the shield; no "
                        "department patches, seals, badge art or agency names.",
    )
    prod._hw_cost = HW_COST
    prod._text_fit = k
    tx, _ = text_geoms()
    ms = min(min_stroke(unary_union(tx[:2])), min_stroke(unary_union(tx[2:])))
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    c10, by = unit_cost(parts, 10, PRICE)
    c1, _ = unit_cost(parts, 1, PRICE)
    cb, _ = unit_cost(parts, 20, BULK_PRICE, box_=BULK_BOX)
    prod.process_notes = (
        NOTES.format(price=PRICE, over=(PRICE / 55 - 1) * 100, bw=BW, bh=BH, br=BR, sw=SW, sh=SH, k=k,
                     bold=BOLD, caps="/".join(f"{c:g}" for c in CAPS), ms=ms, pon=by.get("Ponoko", 0.0))
        + f"\n## Cost (costing.py rates, Ponoko route + $50 floor)\n\nUnit cost batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE}; single unit ${c1:.2f}. Class bulk (20+): "
          f"${BULK_PRICE} a plaque, unit cost ${cb:.2f}, margin {(BULK_PRICE - cb) / BULK_PRICE * 100:.1f}%. "
          f"EXTRAS = {EXTRAS}.\n\n" + TOUCH)
    return prod
