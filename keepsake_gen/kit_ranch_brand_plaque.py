"""Niche kit (2026-12, ranch / cattle family keepsakes): ranch brand plaque.

Concept: 09_Ideabook/image_queue/out/concept/ranch-brand-plaque/main.png: a landscape walnut board with a raised
birch cattle-brand symbol (a bold letter R over a separate bar, "R bar") in the upper centre and a birch band
across the bottom engraved "DOUBLE R RANCH" / "EST. 1962" in a bold sans. Concept size about 400 x 250 mm.

Parts (3 laser parts, 2 materials, 1 vendor: Ponoko, one order):
  board   walnut 3.2, 330 x 208 rectangle, R3 corners. No engraving (never changes per order).     (Ponoko)
  band    birch 3, 284 x 56 rounded strip; ranch name + est. line engraved (per order).            (Ponoko)
  brand   birch 3, the brand pieces (1-3 characters + bar / circle / rocker modifiers, per order).  (Ponoko)
Customer glues the band and the brand pieces onto the board (placement card); nothing assembled by us.

Brand builder: 1-3 characters A-Z / 0-9, bar under / over / both, circle or rocker, "lazy" (each character
rotated 90 deg, lying on its back). A brand uploaded as artwork is NOT auto-produced: build() raises, so
personalize.py sends the order to NEEDS_REVIEW.csv for manual vector tracing (see BUILD_NOTES).

World: board centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Part, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "ranch-brand-plaque"
NAME, EST = "DOUBLE R RANCH", "EST. 1962"
BRAND = dict(chars="R", bar="under", frame="none", lazy="no")

MW, MB = "walnut_3", "birch_3"
tw, tb = T(MW), T(MB)
FONT = "clean_bold"          # geom.FONTS: Outfit SemiBold (OFL, bundled); bold geometric sans like the concept

# ------------------------------------------------------------------ dimensions (mm)
W, H, BR = 330.0, 208.0, 3.0          # board (~0.83 x the ~400 x 250 concept; Step 0 budget)
BW, BH, BAND_R = 284.0, 56.0, 2.0     # band
BAND_Y = 16.0                         # band bottom above the board's bottom edge (centred left-right)
ZONE_Y0 = BAND_Y + BH + 13.0          # brand zone: above the band ...
ZONE_Y1 = H - 15.0                    # ... to 15 mm under the top edge
ZONE_W = 220.0

# ------------------------------------------------------------------ brand (built at C0, then scaled to fit)
C0 = 100.0                 # nominal character cap height
BOLD = 0.035               # x C: emboldening of the Outfit glyphs (concept R stem ~ 21% of the cap)
TRACK = 0.10               # x C: gap between characters
GAP = 0.09                 # x C: gap between characters and a bar / circle / rocker
BAR_T = 0.17               # x C: bar thickness
BAR_K = 1.40               # bar length = characters width x BAR_K
RING_T = 0.13              # x C: circle / rocker stroke
BRAND_MIN_CAP = 28.0       # below this the brand reads poorly -> NEEDS_REVIEW
BRAND_CUT_MAX = 1050.0     # mm of cut on the brand pieces (Step 0 budget); bigger brands are scaled down
MIN_GAP_ABS = 2.5          # mm between brand pieces after scaling

# ------------------------------------------------------------------ band text
NAME_CAP, EST_CAP = 17.0, 10.5
NAME_W, EST_W = 244.0, 110.0
NAME_MAX, EST_MAX = 26, 16
LINE_GAP = 7.0
MIN_CAP, MIN_STROKE = 6.0, 2.0
MIN_NAME_CAP = 8.0
BOLDS = (0.3, 0.4, 0.5, 0.6, 0.7)   # always >= 0.3 mm: closer to the concept's heavy sans

PRICE = 74
HW_COST = 0.65   # ESTIMATE: wood-glue sachet 0.30, 4 felt dots 0.20, self-adhesive sawtooth hanger 0.15
BOX = 2.20       # ESTIMATE: flat kraft mailer ~350 x 230 mm with stiffener + printed card / placement guide
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, 350 x 230 flat mailer + "
          "placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0
# Step 0: the most the parts may cost (batch 10) so every accepted order clears 50% at PRICE
FAB_MAX = 0.5 * PRICE - (PRICE * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) - (HW_COST + BOX)


# ------------------------------------------------------------------ outlines
def board_shape():
    return G.rrect(W, H, BR, res=8)


def band_shape():
    return G.rrect(BW, BH, BAND_R, res=8)


# ------------------------------------------------------------------ measuring
def min_stroke(geom, lo=0.4, hi=3.0):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses
    nothing but corner tips (< 0.6 mm^2 pieces). Same test as kit_family_recipe_plaque."""
    if geom is None or geom.is_empty:
        return 99.0

    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


def min_gap(pieces):
    """Smallest distance between separate brand pieces (mm)."""
    ps = G.polys(pieces)
    d = 99.0
    for i in range(len(ps)):
        for j in range(i + 1, len(ps)):
            d = min(d, ps[i].distance(ps[j]))
    return d


# ------------------------------------------------------------------ brand builder
def _norm(v, choices, name):
    v = (v or choices[0]).strip().lower()
    if v not in choices:
        raise ValueError(f"brand {name} must be one of {', '.join(choices)}")
    return v


def _char(ch, C):
    g = G.text(ch, FONT, C, x=0.0, y=0.0, align="left")
    g = g.buffer(BOLD * C, join_style="mitre", mitre_limit=3.0)
    return affinity.translate(g, -g.bounds[0], -g.bounds[1])


def _arc_band(cx, cy, r_mid, t, a0, a1, n=120):
    """Annular segment (stroke t) along a circle of radius r_mid from angle a0 to a1 (deg), round ends."""
    pts = [(cx + r_mid * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            cy + r_mid * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    from shapely.geometry import LineString
    return LineString(pts).buffer(t / 2, quad_segs=16)


def brand_geom(chars, bar="none", frame="none", lazy="no", C=C0):
    """Brand pieces at nominal cap C, centred on (0, 0). Returns a (Multi)Polygon of separate pieces."""
    chars = (chars or "").strip().upper().replace(" ", "")
    if not 1 <= len(chars) <= 3 or not all(c.isascii() and (c.isupper() or c.isdigit()) for c in chars):
        raise ValueError("brand needs 1-3 characters A-Z / 0-9")
    bar = _norm(bar, ["none", "under", "over", "both"], "bar")
    frame = _norm(frame, ["none", "circle", "rocker"], "frame")
    lazy = _norm(lazy, ["no", "yes"], "lazy")
    gs = [_char(c, C) for c in chars]
    if lazy == "yes":           # lying on its back: rotated 90 deg counter-clockwise
        gs = [affinity.rotate(g, 90, origin=(0, 0)) for g in gs]
        gs = [affinity.translate(g, -g.bounds[0], -g.bounds[1]) for g in gs]
    x, out = 0.0, []
    for g in gs:
        out.append(affinity.translate(g, x, 0.0))
        x += (g.bounds[2] - g.bounds[0]) + TRACK * C
    ch = unary_union(out)
    x0, y0, x1, y1 = ch.bounds
    ch = affinity.translate(ch, -(x0 + x1) / 2, -(y0 + y1) / 2)
    x0, y0, x1, y1 = ch.bounds
    cw = x1 - x0
    pieces = [ch]
    bl = max(cw * BAR_K, 0.95 * C)
    bt, gp = BAR_T * C, GAP * C
    lo, hi = y0, y1
    if bar in ("under", "both"):
        pieces.append(G.rect(bl, bt, -bl / 2, lo - gp - bt))
        lo -= gp + bt
    if bar in ("over", "both"):
        pieces.append(G.rect(bl, bt, -bl / 2, hi + gp))
        hi += gp + bt
    rt = RING_T * C
    if frame == "circle":
        grp = unary_union(pieces)
        gx0, gy0, gx1, gy1 = grp.bounds
        cx, cy = (gx0 + gx1) / 2, (gy0 + gy1) / 2
        # radius: farthest point of the group + gap (vertices of the group's convex hull)
        r_in = max(math.hypot(px - cx, py - cy) for px, py in grp.convex_hull.exterior.coords) + gp
        pieces.append(G.circle(cx, cy, r_in + rt, 160).difference(G.circle(cx, cy, r_in, 160)))
    elif frame == "rocker":
        grp = unary_union(pieces)
        gx0, gy0, gx1, gy1 = grp.bounds
        L = max(gx1 - gx0, 0.9 * C) * 1.25            # chord of the rocker
        s = 0.22 * L                                   # sagitta (depth of the curve)
        R = (L * L / 4 + s * s) / (2 * s)
        half = math.degrees(math.asin(L / 2 / R))
        cyr = gy0 - gp - rt / 2 - s + R                # circle centre: bottom of arc sits gp + rt/2 under the group
        arc = _arc_band(0.0, cyr, R, rt, -90 - half, -90 + half)
        # keep the arc's tips clear of the characters
        if arc.distance(grp) < gp * 0.8:
            arc = affinity.translate(arc, 0.0, -(gp * 0.8 - arc.distance(grp)) - 0.5)
        pieces.append(arc)
    g = unary_union(pieces).buffer(0)
    bx0, by0, bx1, by1 = g.bounds
    return affinity.translate(g, -(bx0 + bx1) / 2, -(by0 + by1) / 2)


def fit_brand(chars, bar="none", frame="none", lazy="no", source="builder", budget=None):
    """Brand scaled to fit the zone, the cut-length cap and (if given) a $ budget for the brand part at
    costing.py rates (sheet bbox + cut). Returns (geom in board coords, cap mm)."""
    if (source or "builder").strip().lower() != "builder":
        raise ValueError("brand supplied as artwork (upload): needs manual vector tracing -> NEEDS_REVIEW, "
                         "not auto-produced")
    g = brand_geom(chars, bar, frame, lazy, C0)
    bx0, by0, bx1, by1 = g.bounds
    zh = ZONE_Y1 - ZONE_Y0
    k = min(1.0, ZONE_W / (bx1 - bx0), zh / (by1 - by0))
    cut = g.boundary.length * k
    if cut > BRAND_CUT_MAX:
        k *= BRAND_CUT_MAX / cut
    if budget is not None:
        _, sqft, cut_rate = costing.RATES[MB][:3]
        qa = (bx1 - bx0) * (by1 - by0) / 645.16 / 144 * costing.WASTE * sqft      # $ at k = 1, scales k^2
        qb = g.boundary.length / 25.4 * cut_rate                                  # $ at k = 1, scales k
        kb = (-qb + math.sqrt(qb * qb + 4 * qa * max(budget, 0.0))) / (2 * qa)
        k = min(k, kb * 0.995)
    cap = C0 * k
    if cap < BRAND_MIN_CAP - 1e-6:
        raise ValueError(f"brand too complex for the plaque: characters would be {cap:.0f} mm "
                         f"(< {BRAND_MIN_CAP:.0f} mm) -> NEEDS_REVIEW")
    g = brand_geom(chars, bar, frame, lazy, cap)     # rebuilt at the final size (strokes scale exactly)
    bx0, by0, bx1, by1 = g.bounds
    g = affinity.translate(g, W / 2, (ZONE_Y0 + ZONE_Y1) / 2)
    gap = min_gap(g)
    if gap < MIN_GAP_ABS:
        raise ValueError(f"brand pieces only {gap:.1f} mm apart (< {MIN_GAP_ABS} mm) -> NEEDS_REVIEW")
    return g, cap


# ------------------------------------------------------------------ band text
def fit_cap(s, cap, max_w):
    w = G.text_width(s, FONT, cap)
    return cap * min(1.0, max_w / w) if w > 0 else cap


def _bold_line(s, cap, max_w, floor=MIN_CAP):
    c = fit_cap(s, cap, max_w)
    if c < floor - 1e-6:
        raise ValueError(f"line '{s}' too long: letters would be {c:.1f} mm (< {floor} mm)")
    g0 = G.text(s, FONT, c, x=0.0, y=0.0, align="center")
    for b in BOLDS:
        g = g0.buffer(b, join_style="mitre", mitre_limit=2.0) if b else g0
        g = G.drop_small_holes(g, 0.8)
        if min_stroke(g) >= MIN_STROKE + 0.03:
            return g, c
    raise ValueError(f"line '{s}': strokes stay under {MIN_STROKE} mm")


def band_text(name, est=""):
    name = (name or "").strip().upper()
    est = (est or "").strip().upper()
    if not name:
        raise ValueError("ranch name is empty")
    ng, nc = _bold_line(name, NAME_CAP, NAME_W, MIN_NAME_CAP)
    blocks, caps = [ng], [nc]
    if est:
        eg, ec = _bold_line(est, EST_CAP, EST_W)
        blocks.append(eg)
        caps.append(ec)
    hts = [b.bounds[3] - b.bounds[1] for b in blocks]
    total = sum(hts) + LINE_GAP * (len(blocks) - 1)
    top = BH / 2 + total / 2
    out = []
    for b, h in zip(blocks, hts):
        out.append(affinity.translate(b, BW / 2, top - b.bounds[3]))
        top -= h + LINE_GAP
    eng = unary_union(out).simplify(0.03, preserve_topology=True).buffer(0)
    if not band_shape().buffer(-6.0).contains(eng):
        raise ValueError("band text runs within 6 mm of the band edge")
    return eng, caps


# ------------------------------------------------------------------ assembly
LEAN = 10.0


def build(name=NAME, est=EST, chars=BRAND["chars"], bar=BRAND["bar"], frame=BRAND["frame"],
          lazy=BRAND["lazy"], source="builder"):
    eng, caps = band_text(name, est)
    fixed = [Part("board", MW, board_shape()), Part("band", MB, band_shape(), engrave=eng)]
    left = FAB_MAX - sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(fixed))
    brand, bcap = fit_brand(chars, bar, frame, lazy, source, budget=left)
    if brand.distance(G.rect(BW, BH, (W - BW) / 2, BAND_Y)) < 8.0:
        raise ValueError("brand too close to the band")
    if not board_shape().buffer(-10.0).contains(brand):
        raise ValueError("brand too close to the board edge")
    bx0, by0 = brand.bounds[:2]
    band_x = (W - BW) / 2
    parts = [
        Part("board", MW, board_shape(), poses=[upright(-W / 2, 0.0, 0.0)],
             note="Walnut 3.2 back board, cut only. Never changes per order."),
        Part("band", MB, band_shape(), engrave=eng, poses=[upright(-W / 2 + band_x, -tw, BAND_Y)],
             note="Birch 3 name band, ranch name + est. line engraved. Glue onto the board, centred, "
                  f"{BAND_Y:.0f} mm above the bottom edge."),
        Part("brand", MB, affinity.translate(brand, -bx0, -by0),
             poses=[upright(-W / 2 + bx0, -tw, by0)],
             note="Birch 3 brand pieces (characters + modifiers), cut only. Glue onto the board above the band "
                  "as shown on the placement card."),
    ]
    v = sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))
    if v > FAB_MAX + 1e-9:
        raise ValueError(f"parts cost ${v:.2f} > ${FAB_MAX:.2f} budget (50% margin): simplify the brand or "
                         f"shorten the text -> NEEDS_REVIEW")
    info = dict(brand_cap=bcap, brand_xy=(bx0, by0), brand_size=(brand.bounds[2] - bx0, brand.bounds[3] - by0))
    return parts, [], dict(name=caps[0], est=(caps[1] if len(caps) > 1 else None), **info)


# ------------------------------------------------------------------ cost (costing.py rates, Ponoko route + floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        mat = sqin / 144 * costing.WASTE * sqft
        cut_in = p.shape.boundary.length / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, mat=mat, cut_in=cut_in, cut=cut_in * cut_rate,
                         eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN, sqin=sqin))
    return rows


def unit_cost(parts, n, price, box_=BOX, hw=HW_COST):
    """Unit cost for an order of n kits, everything on one Ponoko order ($50 floor per order)."""
    v = sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))
    fab = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab + hw + box_ + fee, v


LONG = dict(name="WHISPERING PINES CATTLE CO", est="SINCE 1887")
BIG_BRAND = dict(chars="Q", bar="both", frame="circle", lazy="no")   # accepted worst case (brand scaled to budget)


@product
def ranch_brand_plaque():
    parts, comps, info = build()
    band = parts[1]
    ms = min_stroke(band.engrave)
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    prod = Product(
        SLUG, "Ranch Brand Plaque", PRICE, "home",
        f"Ranch brand plaque, {W:.0f} x {H:.0f} x {tw + tb:.1f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in): walnut "
        f"board with the ranch's cattle brand raised in birch (default: R over a bar) and a birch name band "
        f"engraved \"{NAME}\" / \"{EST}\". Brand builder: 1-3 characters with bar, circle, rocker or lazy "
        f"modifiers. Leans on a shelf or mantel or hangs on a wall.",
        parts, components=comps, camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (back corners)",
                  "Self-adhesive sawtooth hanger (back, top centre)",
                  "Printed placement card (generic, same for every order) with 16 mm and 13 mm gauge strips"],
        assembly=[
            "Lay the walnut board face up. Place the birch band centred left to right with its bottom edge "
            f"{BAND_Y:.0f} mm above the board's bottom edge (the card has a {BAND_Y:.0f} mm gauge strip).",
            "Lift the band, spread a thin layer of glue on its back 3 mm clear of the edges, press it in place "
            "and wipe off any squeeze-out with a damp cloth.",
            "Lay the brand pieces out above the band: the group centred left to right, the lowest piece 13 mm "
            "above the band (13 mm gauge strip), pieces in the order and spacing of your brand as cut. Glue "
            "them one at a time the same way.",
            "Put a book on top for 1 hour. Stick the felt dots on the back corners and the sawtooth hanger "
            "at the top centre of the back. Indoor use only.",
        ],
        sample_text=f"{NAME} / {EST} / brand R bar",
        personalization=f"Ranch name (up to {NAME_MAX} characters, shrinks to fit {NAME_W:.0f} mm), est. line "
                        f"(optional, up to {EST_MAX}), and the brand: 1-3 characters A-Z / 0-9 with optional "
                        "bar under / over / both, circle or rocker, and lazy (characters lying on their back). "
                        "A brand uploaded as artwork goes to manual review for tracing.",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(parts, 10, PRICE)
    c1, _ = unit_cost(parts, 1, PRICE)
    rows = cost_rows(parts)
    lp = build(name=LONG["name"], est=LONG["est"])[0]
    cl, vl = unit_cost(lp, 10, PRICE)
    bp = build(name=LONG["name"], est=LONG["est"], **BIG_BRAND)[0]
    cb, vb = unit_cost(bp, 10, PRICE)
    eng = sum(r["eng_sqin"] for r in rows)
    prod.process_notes = (
        f"Niche list: ranch / cattle families (build_priority_43, market $40-100 est.). Price ${PRICE}.\n\n"
        f"Walnut 3.2 board {W:.0f} x {H:.0f} mm, birch 3 band {BW:.0f} x {BH:.0f} mm (ranch name {info['name']:.1f} "
        f"mm caps, est. line {info['est']:.1f} mm, Outfit SemiBold, OFL), birch 3 brand pieces "
        f"({info['brand_cap']:.0f} mm characters). Narrowest engraved stroke {ms:.2f} mm. Billed engraving "
        f"{eng:.2f} sq in.\n\n## Cost (costing.py rates, Ponoko route + $50 floor)\n\n"
        f"Fab ${v:.2f}; unit cost batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; single unit "
        f"${c1:.2f}. Long name ({LONG['name']} / {LONG['est']}): fab ${vl:.2f}, batch 10 ${cl:.2f}, "
        f"{(PRICE - cl) / PRICE * 100:.1f}%. Long name + Q both bars + circle: fab ${vb:.2f}, "
        f"{(PRICE - cb) / PRICE * 100:.1f}%. EXTRAS = {EXTRAS}.\n")
    return prod
