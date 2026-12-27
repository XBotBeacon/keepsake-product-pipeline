"""Niche kit (2026-12, police K9 handlers / retired K9s): K9 retirement plaque.

Concept: 09_Ideabook/image_queue/out/concept/k9-retirement-plaque/main.png: a walnut police-style shield board
(centre peak, two concave scallops to the shoulder points, side points, convex flanks to a pointed tip) with a
raised birch silhouette of a German shepherd sitting alert (ears up, mouth open with the tongue out, fur tufts on
the neck and chest, a bushy tail on the ground), and three lines of bold engraved text below:
"K9 RANGER" / "END OF WATCH 2014 - 2026" / "GOOD BOY". No badge, seal, star or department insignia.

Distinct from pet-silhouette-wall-art (square walnut panel, standing dog engraved flat, one name) and from
academy-class-plaque / fire-shield (birch / acrylic shields carrying text or emblems): here the walnut board IS
the shield and the hero is a raised cut birch dog.

Parts (2 laser parts, 2 materials, 1 vendor: Ponoko):
  board  walnut 3.2, 245 x 313 mm shield. The three text lines are engraved into it.  (Ponoko)
  dog    birch 3, ~132 x 150 mm sitting shepherd, hand-traced from the concept (no Codex). The haunch line is a
         2.2 mm cut-through slot, so the walnut shows through as a dark line.
Customer glues the dog onto the board; nothing is assembled by us.

World: board centred on x = 0, back face at y = 0, front toward -Y, tip of the shield at z = 0, mm.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "k9-retirement-plaque"
LINES = ["K9 RANGER", "END OF WATCH 2014 - 2026", "GOOD BOY"]
VARIANT = ["K9 RANGER", "RETIRED 2014 - 2026", "THANK YOU FOR YOUR SERVICE"]   # retirement wording

MB, MD = "walnut_3", "birch_3"
tb, td = T(MB), T(MD)
FONT = "clean_bold"     # geom.FONTS key: Outfit SemiBold (OFL), a round bold grotesque like the concept

# ------------------------------------------------------------------ dimensions (mm)
BW, BH = 250.0, 320.0           # design frame traced from the concept (board across the side points x tip-to-peak)
S = 0.98                        # build scale: 245 x 314 mm board (still "about 250 x 320"), keeps the margin >= 50%
# text lines: (design cap mm, line centre y, max text width). Concept caps are ~20 / 12.5 / 18 mm; reduced to keep
# the billed engraving boxes inside the Step 0 budget (BUILD_NOTES).
CAPS = (15.0, 7.5, 12.0)
CENTRES = tuple(c * S for c in (122.0, 95.0, 66.0))
MAX_W = tuple(w * S for w in (140.0, 190.0, 160.0))   # caps the billed engraving box of long names
MIN_CAP = 6.0                   # brief: text >= 6 mm caps
MIN_STROKE = 2.0
BOLDS = (0.30, 0.40, 0.50, 0.60, 0.70, 0.80)   # outward offset tried in turn until strokes are >= 2 mm

# dog placement (concept: nose at x ~ +41, tail tip at x ~ -97, ears ~14 mm under the peak, paws at y ~ 145)
DOG_BASE = 146.0 * S
DOG_S = 0.96                    # dog trimmed 4% so the redrawn legs + a larger name line stay inside budget
SLOT_W = 2.2                    # cut-through detail slots (walnut shows through as a dark 2.2 mm line)

PRICE = 65
HW_COST = 0.65         # ESTIMATE: wood-glue sachet 0.30, 4 felt dots 0.20, self-adhesive sawtooth hanger 0.15
BOX = 2.30             # ESTIMATE: flat kraft mailer ~340 x 280 mm with card stiffener + printed card
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, 340 x 280 flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

PONOKO_MIN = 50.0      # Ponoko per-order floor (task rule 2026-12-15)
PONOKO = ("walnut", "birch")   # Ponoko-only: Pololu closed to new laser projects through the end of 2026


# ------------------------------------------------------------------ curve helpers
def _catmull(pts, n=12):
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


def _arc3(a, m, b, n=28):
    """Circular arc from a through m to b."""
    ax, ay = a
    bx, by = b
    mx, my = m
    d = 2 * (ax * (by - my) + bx * (my - ay) + mx * (ay - by))
    ux = ((ax * ax + ay * ay) * (by - my) + (bx * bx + by * by) * (my - ay) + (mx * mx + my * my) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (mx - bx) + (bx * bx + by * by) * (ax - mx) + (mx * mx + my * my) * (bx - ax)) / d
    r = math.hypot(ax - ux, ay - uy)
    a0, a1, am = (math.atan2(q[1] - uy, q[0] - ux) for q in (a, b, m))

    def norm(x):
        while x < a0:
            x += 2 * math.pi
        return x
    a1n, amn = norm(a1), norm(am)
    if amn > a1n:
        a1n -= 2 * math.pi
    return [(ux + r * math.cos(a0 + (a1n - a0) * i / n), uy + r * math.sin(a0 + (a1n - a0) * i / n)) for i in range(n + 1)]


# ------------------------------------------------------------------ shield board
def shield_shape():
    """Police-style shield, centred on x = 0, tip at y = 0, peak at y = BH. Right half traced from the concept
    (board 250 mm across the side points), mirrored."""
    h = BW / 2
    peak = (0.0, BH)
    shoulder = (93.0, BH - 9.0)
    scallop = _arc3(peak, (47.0, BH - 17.0), shoulder)
    side = (h, BH - 49.0)
    flank = _catmull([side, (h - 0.6, 225.0), (h - 3.5, 170.0), (h - 11.0, 111.0), (h - 32.0, 50.0),
                      (h - 72.0, 15.0), (0.0, 0.0)])
    right = scallop + flank
    left = [(-x, y) for x, y in reversed(right)][1:-1]
    poly = Polygon(right + left).buffer(0)
    poly = poly.buffer(-2.0, join_style=1).buffer(2.0, join_style=1)     # soften the points (no needle tips)
    poly = poly.buffer(3.0, join_style=1).buffer(-3.0, join_style=1)     # and the inside corners
    return affinity.scale(poly.simplify(0.03), S, S, origin=(0, 0))


# ------------------------------------------------------------------ sitting shepherd (hand-traced, no Codex)
# Outline in concept-crop pixels (crop (440, 30)-(960, 560) of main.png), clockwise from the nose tip.
_DOG_PX = [
    (490, 105), (492, 113), (491, 122), (486, 128), (470, 132), (448, 134), (426, 139),      # blocky nose, upper jaw
    (440, 146), (455, 148), (463, 153), (465, 162), (460, 170), (453, 168), (450, 161),      # short tongue lobe
    (446, 160), (436, 164), (418, 170),                                                      # lower jaw, throat
    (421, 185), (427, 205), (430, 220), (424, 226), (432, 236), (434, 258), (432, 282),      # neck front, 1st notch
    (426, 290), (431, 298), (427, 318), (418, 335), (411, 348),                              # 2nd notch, chest
    (411, 370), (414, 420), (418, 460), (424, 478),                                          # near front leg
    (440, 483), (458, 487), (468, 495), (469, 505), (462, 510), (400, 510), (394, 500),      # near paw
    (388, 510), (366, 508), (359, 500),                                                      # far paw
    (358, 470), (359, 420), (357, 388), (351, 380),                                          # far leg rear, belly
    (344, 386), (342, 430), (343, 470), (347, 488), (348, 500), (343, 505),                  # hind leg front, toes
    (260, 505), (205, 503),                                                                  # hind foot
    (180, 500), (150, 503), (115, 499), (80, 503), (45, 501), (25, 499),                    # tail underside
    (30, 490), (45, 476), (60, 462), (75, 451), (100, 442), (122, 437), (150, 438),          # tail top
    (158, 425), (159, 400), (165, 368), (182, 338), (200, 318),                              # haunch
    (220, 300), (245, 270), (270, 240), (290, 212), (302, 194), (314, 178), (320, 163),      # back, neck
    (330, 140), (336, 118), (339, 97),
    (335, 82), (340, 58), (350, 22), (366, 40), (378, 63),                                   # far ear
    (384, 45), (392, 29), (400, 47), (406, 72),                                              # near ear
    (418, 80), (428, 88), (434, 92), (450, 95), (470, 98), (486, 101),                       # forehead, stop, muzzle
]
# cut-through detail slot (centre line, crop px): the haunch / thigh line. The concept's front-leg line is left
# out to stay inside the cost budget (BUILD_NOTES Step 0).
_SLOTS_PX = [
    [(214, 360), (246, 350), (275, 354), (295, 374), (302, 405), (300, 440), (296, 462)],
]
_PX_X, _PX_Y = 3.34, 3.07       # concept px per mm (board 835 px across the side points, 982 px tip to peak)


def _px(p):
    return ((440 + p[0] - 793) / _PX_X, BH - (30 + p[1] - 8) / _PX_Y)


def dog_shape():
    """Birch dog in board coords (mm): outline with fur tufts (opened at r = 1.1 mm so every tip and web is
    >= 2.2 mm), minus the 2.2 mm haunch slot."""
    pts = [_px(p) for p in _DOG_PX]
    sm = _catmull(pts, n=4)
    d = Polygon(sm).buffer(0)
    d = d.buffer(-1.1, join_style=1).buffer(1.1, join_style=1)
    d = d.buffer(1.0, join_style=1).buffer(-1.0, join_style=1)
    d = max(G.polys(d), key=lambda q: q.area)
    sl = []
    for s in _SLOTS_PX:
        ln = LineString(_catmull([_px(p) for p in s], n=6))
        sl.append(ln.buffer(SLOT_W / 2, cap_style=1))
    d = d.difference(unary_union(sl))
    d = max(G.polys(d), key=lambda q: q.area)
    d = affinity.scale(d, S * DOG_S, S * DOG_S, origin=(0, 0))
    dy = DOG_BASE - d.bounds[1]
    return affinity.translate(d, 0.0, dy).simplify(0.05)


# ------------------------------------------------------------------ text
def min_stroke(geom, lo=0.5, hi=1.8):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses
    nothing but corner tips (< 0.6 mm^2 pieces). Same test as kit_academy_class_plaque."""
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
    """Shrink-to-fit cap height (same rule as personalize.effective_cap with fit = shrink)."""
    w = G.text_width(s, FONT, cap)
    return cap * min(1.0, max_w / w) if w > 0 else cap


def _line(s, cap, cy, max_w):
    """One bold line centred on x = 0, caps centred on cy. Emboldened just enough for >= 2 mm strokes."""
    c = fit_cap(s, cap, max_w)
    if c < MIN_CAP - 1e-6:
        raise ValueError(f"line '{s}' too long: letters would be {c:.1f} mm (< {MIN_CAP} mm)")
    g0 = G.text(s, FONT, c, x=0.0, y=cy - c / 2, align="center")
    for b in BOLDS:
        g = g0.buffer(b, join_style=1)
        if min_stroke(g) >= MIN_STROKE + 0.03:
            return g, c, b
    raise ValueError(f"line '{s}': strokes stay under {MIN_STROKE} mm")


def text_geom(lines=LINES):
    out, caps = [], []
    for s, cap, cy, mw in zip(lines, CAPS, CENTRES, MAX_W):
        g, c, _ = _line(s.upper(), cap, cy, mw)
        out.append(g)
        caps.append(c)
    return unary_union(out), caps


# ------------------------------------------------------------------ assembly
LEAN = 10.0


def build(lines=LINES):
    board = shield_shape()
    eng, caps = text_geom(lines)
    dog = dog_shape()
    if not board.buffer(-8.0).contains(eng):
        raise ValueError("engraving runs within 8 mm of the board edge")
    if dog.buffer(3.0).intersects(eng):
        raise ValueError("engraving runs under the dog")
    if not board.buffer(-4.0).contains(dog):
        raise ValueError("dog overhangs the board")
    bx = board.bounds[0]
    dx0, dy0 = dog.bounds[0], dog.bounds[1]
    parts = [
        Part("board", MB, affinity.translate(board, -bx, 0.0), engrave=affinity.translate(eng, -bx, 0.0),
             poses=[upright(bx, 0.0, 0.0)],
             note="Walnut 3.2 shield board, text engraved (top face). Peel the masking after engraving."),
        Part("dog", MD, affinity.translate(dog, -dx0, -dy0), poses=[upright(dx0, -tb, dy0)],
             note="Birch 3 sitting shepherd; the 2.2 mm slot is the haunch line (walnut shows through). Glue to the board."),
    ]
    comps = [
        Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                  [Pose((-20.0, 0.0, BH * S - 40.0))], note="included: self-adhesive sawtooth hanger"),
    ]
    return parts, comps, caps


# ------------------------------------------------------------------ cost (costing.py method, Ponoko route + floor)
def _route(mat):
    return "Ponoko" if mat.startswith(PONOKO) else costing.RATES[mat][0]


def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        mat = (maxx - minx) / 25.4 * (maxy - miny) / 25.4 / 144 * costing.WASTE * sqft
        cut_in = (p.shape.boundary.length + sum(ln.length for ln in p.open_cuts)) / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, route=_route(p.material), mat=mat, cut_in=cut_in,
                         cut=cut_in * cut_rate, eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN,
                         sqin=(maxx - minx) * (maxy - miny) / 645.16))
    return rows


def unit_cost(parts, n, price, box_=BOX, hw=HW_COST):
    """Unit cost for an order of n kits: Ponoko floor $50 per order."""
    by = {}
    for r in cost_rows(parts):
        by[r["route"]] = by.get(r["route"], 0.0) + r["mat"] + r["cut"] + r["eng"]
    mins = {"Pololu": costing.ROUTE_MIN["Pololu"], "Ponoko": PONOKO_MIN}
    fab = sum(max(v * n, mins.get(rt, 0.0)) for rt, v in by.items()) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab + hw + box_ + fee, by


NOTES = """Niche list: police K9 handlers and retired police K9s (handlers, departments, K9 associations; retirements year-round, K9 Veterans Day 13 March, Police Week, Christmas). Comparables: Etsy retired-K9 acrylic plaque ~$22 on sale, Zazzle K9 retirement plaque ~$34, K9 memorial slate ~$59, photo K9 memorial plaques $233-325. Niche typical price $30-75: median used **$52.50** (midpoint of the band; ceiling +25% = $65.63). Price ${price} (+{over:.0f}%), an estimate.

**Design.** Walnut 3.2 shield board {bw:.0f} x {bh:.0f} mm (centre peak, concave scallops, side points, pointed tip), a raised birch 3 sitting German shepherd ({dw:.0f} x {dh:.0f} mm, hand-traced from the concept: ears up, open mouth with tongue, neck ruff tufts, bushy tail on the ground). The haunch line is a 2.2 mm cut-through slot that shows the walnut as a dark line. No badge, seal, star or department insignia. Text engraved in the walnut: Outfit SemiBold (geom.FONTS "clean_bold", OFL), caps {caps} mm, emboldened until every stroke is >= 2 mm. Measured narrowest engraved stroke: **{ms:.2f} mm** (`min_stroke()`, morphological opening test).

**Vendor split.** Ponoko only, one order and one shipment: walnut board and birch dog (Pololu is closed to new laser projects through the end of 2026). Birch and engraving are costed at costing.py's Pololu-route rates as a stand-in for Ponoko's (Ponoko's own birch / engraving prices are not verified); walnut at costing.py's walnut_3 ESTIMATE rate. Ponoko parts cost ${pon:.2f} a unit, far above the $5 a unit at which the $50 floor binds at batch 10 (a single unit carries the whole $50).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> three text lines -> `personalize.py --csv` writes the personalised walnut board file + packing slip | Store automation (`personalize.py`) | Only the board changes per order; the dog never changes. Long lines are shrunk to fit; under 6 mm letters or a stroke under 2 mm goes to NEEDS_REVIEW.csv |
| Cut + engrave the walnut board; cut the birch dog | Fabricator: Ponoko (one order) | Off the laser finished; no stain, no paint. Pololu closed to new laser work through 2026 |
| Glue sachet, felt dots, sawtooth hanger, mailer + card | Hardware supplier, drop-shipped to the packer (or Ponoko packs) | Stock catalogue items |
| Glue the dog to the board; stick on the hanger or felt dots | Customer (~5 min + 1 h glue) | Placement guide: paws 143 mm above the tip, nose 39 mm right of centre |
| Remaining Andrew touch | None in the routine flow (one vendor, drop-shipped hardware) | Hardware must reach the packer: have Ponoko pack it, or ship hardware separately to the customer |
"""


@product
def k9_retirement_plaque():
    parts, comps, caps = build()
    board = parts[0]
    ms = min_stroke(board.engrave)
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    dog = parts[1].shape
    x0, y0, x1, y1 = board.shape.bounds
    bw, bh = x1 - x0, y1 - y0
    prod = Product(
        SLUG, "K9 Retirement Plaque", PRICE, "service",
        f"Police K9 retirement / end-of-watch plaque, {bw:.0f} x {bh:.0f} x {tb + td:.1f} mm "
        f"({bw / 25.4:.1f} x {bh / 25.4:.1f} in): walnut shield board with a raised birch German shepherd "
        f"sitting alert, engraved \"{LINES[0]}\" / \"{LINES[1]}\" / \"{LINES[2]}\". No badges or insignia. "
        f"Leans on a shelf or hangs on the wall.",
        parts, components=comps, camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (back corners, wall-safe)",
                  "Self-adhesive sawtooth hanger (wall display)"],
        assembly=[
            "Lay the walnut shield face up. Dry-fit the birch dog: paws about 143 mm above the bottom tip, "
            "nose about 39 mm right of the centre line, tail running out to the left, ears just under the top peak.",
            "Mark the paw line lightly with a pencil, lift the dog, and spread a thin layer of glue on its back, "
            "keeping 3 mm clear of the edges and the haunch slot.",
            "Press the dog in place, wipe off any squeeze-out with a damp cloth, lay a book on top and leave for "
            "1 hour.",
            "Wall: stick the sawtooth hanger centred on the back, about 40 mm below the top peak. Shelf: stick the "
            "felt dots on the back near the bottom and lean it against the wall.",
        ],
        sample_text=" / ".join(LINES),
        personalization="Three lines: dog's name (K9 RANGER), service line (END OF WATCH 2014 - 2026, or "
                        "RETIRED 2014 - 2026), tribute (GOOD BOY, or THANK YOU FOR YOUR SERVICE). Lines shrink "
                        "to fit the shield; no department patches, seals, badges or agency names.",
    )
    prod._hw_cost = HW_COST
    c10, by = unit_cost(parts, 10, PRICE)
    c1, _ = unit_cost(parts, 1, PRICE)
    vparts, _, vcaps = build(VARIANT)
    v10, _ = unit_cost(vparts, 10, PRICE)
    prod.process_notes = (
        NOTES.format(price=PRICE, over=(PRICE / 52.5 - 1) * 100, bw=bw, bh=bh,
                     dw=dog.bounds[2] - dog.bounds[0], dh=dog.bounds[3] - dog.bounds[1],
                     caps="/".join(f"{c:.1f}" for c in caps), ms=ms, pon=by.get("Ponoko", 0.0))
        + f"\n## Cost (costing.py rates, Ponoko route + $50 floor)\n\nUnit cost batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE}; single unit ${c1:.2f}. Retirement wording "
          f"({' / '.join(VARIANT)}; caps {'/'.join(f'{c:.1f}' for c in vcaps)} mm): batch 10 ${v10:.2f}, "
          f"margin {(PRICE - v10) / PRICE * 100:.1f}%. EXTRAS = {EXTRAS}.\n\n" + TOUCH)
    return prod
