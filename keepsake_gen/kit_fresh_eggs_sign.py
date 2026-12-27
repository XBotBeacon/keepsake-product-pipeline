"""Profit kit (round 13, #152): one-piece black-acrylic hen-shaped sign engraved "FRESH EGGS", for a chicken coop.

2026-10-29 AUDIT FIX (AUDIT_5 #151): 3.2 mm walnut ply delaminates on an outdoor coop even when the customer seals
it. The hen is now cut from gloss black cast acrylic 3 mm (Ponoko stock colour): weatherproof, no finish step, and
the engraved words come out frosted light grey on black. Price $42 -> $35 as the audit asks. Backup:
_replaced/kit_fresh_eggs_sign_pre_fix.py.

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 152 (no concept picture yet; built from the text).

ONE laser part: black cast acrylic 3 mm cut as a sitting-hen silhouette (comb, beak, wattle, four pointed tail feathers)
with a cut-through eye and two screw holes; "FRESH" / "EGGS" engraved in bold sans across the body.
Two stainless screws with rubber washers hold it flat on the coop.

Parameters: WORDS (two short lines).
World: sign on the coop wall plane y = 0, front toward -Y, bottom at z = 0, mm.
"""
import math

from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import r10_art as A
import r13_home as H
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "fresh-eggs-sign"
WORDS = ("FRESH", "EGGS")
MAT = "acrylic_black_3"   # was walnut_3 (outdoor delamination); r13_home defines it (Pololu 3 mm acrylic rate)
HT = 190.0                 # overall height (outline drawn in units of HT)
CAP = 17.0
SCREW_D = 4.5
PRICE = 36                 # was $42; audit: ~$35 (36 keeps 50% at costing.py rates)
HW_COST = 0.55             # ESTIMATE: 2 stainless #8 x 1 in pan-head screws + 2 EPDM washers + card

# hen facing left, units of HT (x right, y up)
BODY = [(0.13, 0.80), (0.14, 0.87), (0.19, 0.91), (0.26, 0.91), (0.31, 0.87), (0.32, 0.79), (0.33, 0.71),
        (0.38, 0.64), (0.50, 0.60), (0.62, 0.60), (0.72, 0.60), (0.82, 0.58), (0.90, 0.50),
        (0.92, 0.40), (0.88, 0.29), (0.80, 0.19), (0.67, 0.12), (0.52, 0.10),
        (0.36, 0.14), (0.24, 0.25), (0.17, 0.39), (0.15, 0.53), (0.15, 0.64), (0.12, 0.71)]
COMB = [(0.15, 0.87), (0.155, 0.94), (0.19, 0.975), (0.215, 0.935), (0.24, 0.985), (0.27, 0.935), (0.30, 0.965),
        (0.315, 0.90), (0.30, 0.86), (0.20, 0.86)]
BEAK = [(0.135, 0.815), (0.055, 0.775), (0.13, 0.745)]
WATTLE = [(0.13, 0.75), (0.105, 0.72), (0.10, 0.665), (0.125, 0.645), (0.15, 0.68), (0.155, 0.73)]
TAIL = [((0.74, 0.62), (0.80, 1.00), 0.30),          # tail feathers: base, tip, width ratio (pointed lenses)
        ((0.76, 0.58), (0.92, 0.98), 0.30),
        ((0.78, 0.52), (1.00, 0.86), 0.28),
        ((0.80, 0.46), (1.02, 0.70), 0.26)]
EYE = (0.235, 0.80, 0.017)
SCREWS = [(0.47, 0.52), (0.62, 0.155)]


def outline():
    u = lambda pts: [(x * HT, y * HT) for x, y in pts]
    body = Polygon(H.catmull_rom(u(BODY), 12)).buffer(0)
    comb = Polygon(H.catmull_rom(u(COMB), 8)).buffer(0)
    wattle = Polygon(H.catmull_rom(u(WATTLE), 8)).buffer(0)
    beak = Polygon(u(BEAK)).buffer(1.5).buffer(-1.5)
    tail = []
    for (bx, by), (tx, ty), wr in TAIL:
        L = math.hypot(tx - bx, ty - by) * HT
        f = A.lens(L, wr)
        tail.append(affinity.translate(affinity.rotate(f, math.degrees(math.atan2(ty - by, tx - bx)), origin=(0, 0)),
                                       bx * HT, by * HT))
    rump = Polygon(u([(0.66, 0.58), (0.78, 0.70), (0.88, 0.62), (0.86, 0.46)]))     # blends the tail into the back
    s = unary_union([body, comb, wattle, beak, rump] + tail).buffer(3.0).buffer(-3.0)
    ex, ey, er = EYE
    holes = [G.circle(ex * HT, ey * HT, er * HT, 32)] + [G.circle(x * HT, y * HT, SCREW_D / 2, 24) for x, y in SCREWS]
    minx, miny = s.bounds[:2]
    return affinity.translate(s.difference(unary_union(holes)), -minx, -miny), (-minx, -miny)


def engrave(words=WORDS, d=(0.0, 0.0)):
    cx, cy = 0.52 * HT + d[0], 0.36 * HT + d[1]
    g1, _ = H.bold_text(words[0], "sans_bold", CAP, cx, cy + 4.0, max_w=0.52 * HT, tracking=1.0)
    g2, _ = H.bold_text(words[1], "sans_bold", CAP, cx, cy - CAP - 4.0, max_w=0.50 * HT, tracking=1.0)
    return unary_union([g1, g2])


NOTES_HEAD = """Profit-designed round 13 kit: ONE flat part. The hen is a cut silhouette (outline, eye and screw holes cut);
only the two words are engraved, as two compact bold blocks.

**AUDIT FIX 2026-10-29 (AUDIT_5 #151): exterior material.** The walnut-ply hen (customer-sealed) would cup and
delaminate on a coop. It is now **gloss black cast acrylic 3 mm**: UV-stable and waterproof, with nothing to seal,
paint or re-coat, and the engraving frosts to a light grey that reads well on black. Same file, same hen. Price
$42 -> **$36** (audit: ~$35; market ~$20-45). The hen is 5% smaller (190 mm tall, was 200) so the cost fits the
lower price without dropping below 50%.

**Vendor split:** the one part goes to **Ponoko** (black is a Ponoko stock acrylic colour; Pololu in practice has
only clear acrylic). Screws and washers drop-ship from a hardware supplier. One vendor per order.

**Placement:** any coop wall, sheltered or not. Fixed with two stainless screws and rubber washers it stays flat;
do not hang it on a cord in the wind.

**Differences from the concept / decisions:** none in wording. The concept gives no size: 7.6 x 7.1 in. A first
version (9 x 9 in standing hen with legs on a ground bar, 21 mm letters) came to 33% margin at $39; dropping the legs
(sitting hen), 200 mm height and 17 mm letters bring it to 50%+ at $42. Cut-out letters were costed too: no cheaper
than engraving here (more cut length), so the words stay engraved. The size and price notes above are for
the original walnut version.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave the hen (black cast acrylic 3 mm), pack with the screw bag | Fabricator (Ponoko) | One part, one material, no finishing by anyone |
| Screws + rubber washers | Hardware supplier, drop-shipped to the fabricator | |
| Peel the film, screw to the coop | Customer | Andrew touches nothing: the wording is fixed (no personalisation) |
"""


@product
def fresh_eggs_sign(words=WORDS):
    t = T(MAT)
    shape, d = outline()
    W, Ht = shape.bounds[2], shape.bounds[3]
    eng = engrave(words, d)
    assert eng.within(shape.buffer(-4.0)), "text runs off the hen"
    sign = Part("hen_sign", MAT, shape, engrave=eng, poses=[upright(-W / 2, 0.0, 0.0)],
                note="The whole product: black cast-acrylic hen silhouette (keep the film on until hung) with a cut eye and 2 screw holes; FRESH / EGGS "
                     "engraved on the top (front) face.")
    screws = [Component("screw_head", "cyl", (4.2, 2.0), "brushed_alu",
                        [Pose((x * HT + d[0] - W / 2, -t, y * HT + d[1]), (90, 0, 0)) for x, y in SCREWS])]
    summary = (f"Fresh-eggs sign, {W:.0f} x {Ht:.0f} x {t:.1f} mm ({W / 25.4:.1f} x {Ht / 25.4:.1f} in): one black "
               f"cast-acrylic hen silhouette engraved \"{' '.join(words)}\" (frosted letters), screwed flat to a coop. "
               f"Weatherproof as it comes: nothing to seal or paint.")
    prod = Product(
        SLUG, "Fresh Eggs Hen Sign", PRICE, "sign", summary, [sign], components=screws,
        camera="wall", stand="wall", priority=1,
        hardware=["2 x stainless steel #8 x 1 in pan-head wood screws", "2 x EPDM rubber washers 4.5 mm",
                  ],
        assembly=[
            "Peel the protective film off both faces of the hen.",
            "Hold the hen level on the coop wall (under the roof overhang if you can) and mark the two screw holes.",
            "Put a rubber washer on each screw and drive the screws through the holes until snug: do not over-tighten "
            "or the acrylic can crack round the hole.",
        ],
        sample_text=" / ".join(words),
        personalization="None by default (fixed wording). WORDS can be changed to two short lines (e.g. FARM / FRESH "
                        "or a farm name up to ~8 characters per line).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = max(W, Ht)
    notes, _, _ = H.profit_notes(prod, PRICE, "wooden fresh-eggs and chicken-coop signs on Etsy sell for about $20-45; "
                                 "cut-shape hardwood signs at $35-45", hw_note="(2 screws, washers, card) ")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod
