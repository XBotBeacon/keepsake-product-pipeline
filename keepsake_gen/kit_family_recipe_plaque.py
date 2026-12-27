"""Niche kit (2026-12, Mother's Day 2027: mom and grandma's kitchen recipe keepsakes): family recipe plaque.

Concept: 09_Ideabook/image_queue/out/concept/family-recipe-plaque/main.png: a birch plaque shaped like a
paddle cutting board (handle with a hang hole on the left), with a walnut handle layer, engraved with a short
recipe in a bold handwritten-style script and a small engraved outline heart under the title:
"Grandma's Apple Pie" / "2 cups flour" / "1 cup sugar" / "6 apples".

Distinct from recipe-board (a BOUGHT solid maple paddle cutting board, portrait, handle up, engraved with a
long recipe in the customer's own handwriting scan, $112): this is a laser-cut, two-tone wall/shelf plaque
(birch + walnut handle layer), landscape with a side handle, a short bold typed recipe (title + 3-6 lines)
and a heart. It is a display piece, not a cutting board.

Parts (2 laser parts, 2 materials, 1 vendor: Ponoko):
  board    birch 3, full cutting-board silhouette (body + handle + hang hole); recipe engraved.   (Ponoko)
  handle   walnut 3.2, overlay on the handle end: handle + flare + a strip down the body's left
           edge, ending on a gentle convex curve (the two-tone look of the concept).             (Ponoko)
Customer glues the walnut handle layer onto the birch board (holes line up); nothing assembled by us.

World: board centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "family-recipe-plaque"
TITLE = "Grandma's Apple Pie"
LINES = ["2 cups flour", "1 cup sugar", "6 apples"]

MB, MW = "birch_3", "walnut_3"
tb, tw = T(MB), T(MW)
FONT = "script_neon"   # geom.FONTS key: Yellowtail (Apache 2.0, bundled), bold brush script; emboldened below

# ------------------------------------------------------------------ dimensions (mm)
W, H = 290.0, 212.0          # overall (concept "about 300 x 220"; ~0.965 scale to fit the Step 0 budget)
BL = 70.0                    # body starts this far from the left edge (handle length beyond the body)
BR = 22.0                    # body corner radius
HW_ = 74.0                   # handle width
HOLE_R, HOLE_X = 11.0, 30.0  # hang hole radius, centre from the left edge
FILLET = 26.0                # concave fillet where the handle flares into the body
WAL_X0, WAL_B = 2.0, 8.0     # walnut edge: BL + X0 at mid-height, + B more at top / bottom (birch face bulges
                             # into the handle flare; a ~5 mm walnut strip shows along the body's left edge)
WAL_OPEN = 1.5               # opening radius on the walnut piece: no tip or web under ~3 mm
DESLANT = 10.0               # deg: Yellowtail leans ~10 deg; sheared upright like the concept's upright script

# ------------------------------------------------------------------ text
TITLE_CAP = 14.0             # design cap (shrinks to fit TITLE_W)
LINE_CAP = {3: 13.0, 4: 12.0, 5: 10.5, 6: 9.5}   # design cap by number of recipe lines
TITLE_W, LINE_W = 170.0, 150.0
TITLE_MAX, LINE_MAX = 24, 20  # characters (personalization.json mirrors these)
HEART_W, HEART_STROKE = 24.0, 3.0
GAP_T_H, GAP_H_L = 6.0, 7.0   # title -> heart, heart -> first line (ink to ink)
LINE_GAP = 4.6                # ink gap between recipe lines (> 4 mm so each line bills as its own box)
MARGIN = 14.0                 # top / bottom ink margin
MIN_CAP, MIN_STROKE = 6.0, 2.0
MIN_LINE_CAP = 8.0            # kit's own legibility floor for the emboldened script (brief minimum is 6 mm)
BOLDS = (0.35, 0.45, 0.55, 0.65, 0.75, 0.85)
ENGRAVE_BUDGET = 14.3         # sq in of billed engraving boxes per order (Step 0 at $64). Longer recipes are
                              # stepped down to fit it; if letters would drop under MIN_LINE_CAP -> NEEDS_REVIEW

PRICE = 64
HW_COST = 0.50   # ESTIMATE: wood-glue sachet 0.30, 4 felt dots 0.20 (the hang hole needs no hanger)
BOX = 2.00       # ESTIMATE: flat kraft mailer ~320 x 240 mm with card stiffener + printed card
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, 320 x 240 flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0


# ------------------------------------------------------------------ outline
def _handle_rect():
    cy = H / 2
    stem = G.rect(BL + BR + 10.0 - HW_ / 2, HW_, HW_ / 2, cy - HW_ / 2)
    tip = G.circle(HW_ / 2, cy, HW_ / 2, 96)
    return unary_union([stem, tip])


def board_shape():
    body = G.rrect(W - BL, H, BR, BL, 0.0, res=16)
    shape = unary_union([body, _handle_rect()])
    shape = shape.buffer(FILLET, quad_segs=16).buffer(-FILLET, quad_segs=16)   # concave fillets only
    shape = shape.intersection(G.rect(W, H)).buffer(0)
    return shape.difference(hole())


def hole():
    return G.circle(HOLE_X, H / 2, HOLE_R, 64)


def walnut_region():
    """Everything left of a gentle convex-left curve: x = BL + X0 + B * ((y - H/2) / (H/2))^2."""
    pts = []
    n = 60
    for i in range(n + 1):
        y = -1.0 + (H + 2.0) * i / n
        u = (y - H / 2) / (H / 2)
        pts.append((BL + WAL_X0 + WAL_B * u * u, y))
    return Polygon([(-1.0, -1.0)] + pts + [(-1.0, H + 1.0)])


def walnut_shape():
    g = board_shape().intersection(walnut_region()).buffer(0)
    g = g.buffer(-WAL_OPEN, join_style=1).buffer(WAL_OPEN, join_style=1)
    g = max(G.polys(g), key=lambda p: p.area)
    return g.intersection(board_shape()).buffer(0)


def face_x0():
    return BL + max(WAL_X0 + WAL_B, 0.0)   # birch face clear of the walnut strip (body's left edge)


# ------------------------------------------------------------------ text
def min_stroke(geom, lo=0.4, hi=2.6):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses
    nothing but corner tips (< 0.6 mm^2 pieces). Same test as kit_k9 / kit_wrestler (wider search range)."""
    if geom is None or geom.is_empty:
        return 99.0

    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


def fit_cap(s, cap, max_w):
    w = G.text_width(s, FONT, cap)
    return cap * min(1.0, max_w / w) if w > 0 else cap


def _bold_line(s, cap, max_w):
    """One line at baseline y = 0, centred on x = 0, emboldened just enough for >= 2 mm strokes."""
    c = fit_cap(s, cap, max_w)
    if c < MIN_CAP - 1e-6:
        raise ValueError(f"line '{s}' too long: letters would be {c:.1f} mm (< {MIN_CAP} mm)")
    g0 = G.text(s, FONT, c, x=0.0, y=0.0, align="center")
    if DESLANT:
        g0 = affinity.skew(g0, xs=-DESLANT, origin=(0.0, 0.0))
    for b in BOLDS:
        g = G.drop_small_holes(g0.buffer(b, join_style=1), 0.8)
        if min_stroke(g) >= MIN_STROKE + 0.03:
            return g, c
    raise ValueError(f"line '{s}': strokes stay under {MIN_STROKE} mm")


def heart_outline(cx, cy):
    h = G.heart(cx, cy, HEART_W)
    return h.difference(h.buffer(-HEART_STROKE, join_style=1))


def text_geom(title, lines, k=1.0):
    lines = [ln.strip() for ln in lines if ln and ln.strip()]
    if not 3 <= len(lines) <= 6:
        raise ValueError(f"recipe needs 3-6 lines, got {len(lines)}")
    title = title.strip()
    if not title:
        raise ValueError("title is empty")
    lc = LINE_CAP[len(lines)] * k
    tg, tcap = _bold_line(title, TITLE_CAP * min(1.0, k ** 0.5), TITLE_W)
    lgs = [_bold_line(s, lc, LINE_W) for s in lines]
    hg = heart_outline(0.0, 0.0)
    blocks = [tg, hg] + [g for g, _ in lgs]
    gaps = [GAP_T_H, GAP_H_L] + [LINE_GAP] * (len(lgs) - 1)
    hts = [b.bounds[3] - b.bounds[1] for b in blocks]
    total = sum(hts) + sum(gaps)
    avail = H - 2 * MARGIN
    if total > avail:
        raise ValueError(f"recipe too tall: {total:.0f} mm > {avail:.0f} mm")
    cx = (face_x0() + W) / 2
    top = H / 2 + total / 2
    out = []
    for i, b in enumerate(blocks):
        y_top = b.bounds[3]
        out.append(affinity.translate(b, cx, top - y_top))
        top -= hts[i] + (gaps[i] if i < len(gaps) else 0.0)
    # 0.03 mm simplify: identical to the eye, far fewer outline points (smaller files and GLB)
    eng = unary_union(out).simplify(0.03, preserve_topology=True).buffer(0)
    return eng, [tcap] + [c for _, c in lgs]


# ------------------------------------------------------------------ assembly
LEAN = 10.0


def build(title=TITLE, lines=LINES):
    board = board_shape()
    wal = walnut_shape()
    k = 1.0
    for _ in range(6):
        eng, caps = text_geom(title or "", list(lines or []), k)
        eng_sqin = costing.engrave_sqin(eng)
        if min(caps) < MIN_LINE_CAP - 1e-6:
            raise ValueError(f"recipe too long: letters would be {min(caps):.2f} mm (< {MIN_LINE_CAP} mm); "
                             f"shorten the lines")
        if eng_sqin <= ENGRAVE_BUDGET:
            break
        k *= (ENGRAVE_BUDGET / eng_sqin) ** 0.5 * 0.985
    face = board.difference(wal.buffer(8.0))
    if not face.buffer(-1.0).contains(eng):
        raise ValueError("engraving runs within 9 mm of the walnut layer or the board edge")
    if not board.buffer(-MARGIN + 4.0).contains(eng):
        raise ValueError("engraving too close to the board edge")
    if eng_sqin > ENGRAVE_BUDGET:
        raise ValueError(f"engraving bills {eng_sqin:.1f} sq in > {ENGRAVE_BUDGET} sq in budget: shorten the lines")
    x0, y0 = wal.bounds[0], wal.bounds[1]
    parts = [
        Part("board", MB, board, engrave=eng, poses=[upright(-W / 2, 0.0, 0.0)],
             note="Birch 3 cutting-board silhouette, recipe engraved (top face). Peel the masking after engraving."),
        Part("handle", MW, affinity.translate(wal, -x0, -y0), poses=[upright(-W / 2 + x0, -tb, y0)],
             note="Walnut 3.2 handle layer. Glue onto the board's handle end, holes lined up."),
    ]
    comps = []   # felt dots sit on the back and are not visible; no other hardware
    return parts, comps, caps


# ------------------------------------------------------------------ cost (costing.py rates, Ponoko route + floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        mat = sqin / 144 * costing.WASTE * sqft
        cut_in = (p.shape.boundary.length + sum(ln.length for ln in p.open_cuts)) / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, route="Ponoko", mat=mat, cut_in=cut_in,
                         cut=cut_in * cut_rate, eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN,
                         sqin=sqin))
    return rows


def unit_cost(parts, n, price, box_=BOX, hw=HW_COST):
    """Unit cost for an order of n kits, everything on one Ponoko order ($50 floor per order)."""
    v = sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))
    fab = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab + hw + box_ + fee, v


NOTES = """Niche list: mom and grandma's kitchen (recipe keepsakes), Mother's Day 9 May 2027. Niche typical price $30-90: median used **$60** (build_priority_43; ceiling +25% = $75). Price ${price} (+{over:.0f}% over the median), an estimate.

**Design.** Birch 3 cutting-board silhouette {w:.0f} x {h:.0f} mm (handle with a {hd:.0f} mm hang hole on the left, R{br:.0f} body corners, R{fi:.0f} flare fillets) with a walnut 3.2 handle layer glued over the handle end, ending on a gentle convex curve down the body's left edge (the concept's two-tone look). Recipe engraved in the birch: Yellowtail (geom.FONTS "script_neon", Apache 2.0) emboldened until every stroke is >= 2 mm, title {tc:.1f} mm caps, lines {lc:.1f} mm caps, and a {hw:.0f} mm outline heart (3 mm stroke) under the title. Measured narrowest engraved stroke: **{ms:.2f} mm** (`min_stroke()`, morphological opening test). Billed engraving {eng:.2f} sq in.

**Vendor split.** Ponoko only, one order and one shipment: the birch board and the walnut handle layer (Pololu is closed to new laser projects through the end of 2026). Birch and engraving are costed at costing.py's Pololu-route rates as a stand-in for Ponoko's (Ponoko's own birch / engraving prices are not verified); walnut at costing.py's walnut_3 ESTIMATE rate. Ponoko parts cost ${pon:.2f} a unit, far above the $5 a unit at which the $50 floor binds at batch 10 (a single unit carries the whole $50).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> title + 3-6 recipe lines -> `personalize.py --csv` writes the personalised birch board file + packing slip | Store automation (`personalize.py`) | Only the board changes per order; the walnut handle layer never changes. Long lines shrink to fit; letters under 6 mm, strokes under 2 mm, a recipe too tall for the board or engraving over the 14.3 sq in budget go to NEEDS_REVIEW.csv |
| Cut + engrave the birch board; cut the walnut handle layer | Fabricator: Ponoko (one order) | Off the laser finished; no stain, no paint. Pololu closed to new laser work through 2026 |
| Glue sachet, felt dots, mailer + card | Hardware supplier, drop-shipped to the packer (or Ponoko packs) | Stock catalogue items |
| Glue the walnut handle layer onto the board; stick on the felt dots | Customer (~5 min + 1 h glue) | Assembly steps below |
| Remaining Andrew touch | None in the routine flow (one vendor, drop-shipped hardware) | Hardware must reach the packer: have Ponoko pack it, or ship hardware separately to the customer |
"""


@product
def family_recipe_plaque():
    parts, comps, caps = build()
    board = parts[0]
    ms = min_stroke(board.engrave)
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    prod = Product(
        SLUG, "Family Recipe Cutting Board Plaque", PRICE, "kitchen",
        f"Family recipe plaque shaped like a paddle cutting board, {W:.0f} x {H:.0f} x {tb + tw:.1f} mm "
        f"({W / 25.4:.1f} x {H / 25.4:.1f} in): birch board with a walnut handle layer and hang hole, engraved "
        f"in a bold handwritten-style script with \"{TITLE}\", a small heart and \"{' / '.join(LINES)}\". "
        f"Title plus 3-6 recipe lines. Leans on a kitchen shelf or hangs from the handle hole.",
        parts, components=comps, camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (back corners, wall- and counter-safe)"],
        assembly=[
            "Lay the birch board face up, handle to the left. Place the walnut handle layer on the handle end so "
            "the two hang holes and the outer edges line up exactly.",
            "Lift the walnut piece and spread a thin layer of glue on its back, keeping 3 mm clear of the edges "
            "and of the hole.",
            "Press it in place with the edges flush, wipe off any squeeze-out with a damp cloth, lay a book on "
            "top and leave for 1 hour.",
            "Stick the felt dots on the back corners. Lean it on a kitchen shelf or counter, or hang it from the "
            "handle hole on a nail or hook. Decorative only: do not cut food on it or wash it.",
        ],
        sample_text=f"{TITLE} / " + " / ".join(LINES),
        personalization=f"Recipe title (up to {TITLE_MAX} characters, shrinks to fit {TITLE_W:.0f} mm) and 3-6 "
                        f"short recipe lines (up to {LINE_MAX} characters each, shrink to fit {LINE_W:.0f} mm). "
                        "Five or six lines step the letters down so the recipe fits. Longer recipes go to review.",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(parts, 10, PRICE)
    c1, _ = unit_cost(parts, 1, PRICE)
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    v6 = build(lines=["2 cups flour", "1 cup sugar", "6 apples", "1 tsp spice", "1 egg",
                      "Bake 50 min"])[0]
    c6, _ = unit_cost(v6, 10, PRICE)
    prod.process_notes = (
        NOTES.format(price=PRICE, over=(PRICE / 60 - 1) * 100, w=W, h=H, hd=2 * HOLE_R, br=BR, fi=FILLET,
                     tc=caps[0], lc=caps[1], hw=HEART_W, ms=ms, eng=eng, pon=v)
        + f"\n## Cost (costing.py rates, Ponoko route + $50 floor)\n\nUnit cost batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE}; single unit ${c1:.2f}. Six-line recipe: batch 10 "
          f"${c6:.2f}, margin {(PRICE - c6) / PRICE * 100:.1f}%. EXTRAS = {EXTRAS}.\n\n" + TOUCH)
    return prod
