"""Profit kit (round 11, #115): walnut ring dish, monogram "E" in a fine-line floral wreath.

Concept: 09_Ideabook/concepts/round11/115-jewelry-dish-tray.png (round11/PROMPT.md concept 115).

NO laser-cut parts. The dish is a BOUGHT turned solid walnut ring dish (5 in across, flat floor);
the fabricator engraves the floor (its top face) only: a serif monogram letter inside a fine-line
wreath of leafy stems and small five-petal flowers (our own geometry, no font glyphs for the art).

Parameters: LETTER (one character; 2-3 characters are shrunk to fit) and FLOWERS (wreath flowers per side).
World: dish on a table, centred on the origin, bottom at z = 0, mm.
"""
import math

from shapely.geometry import Point
from shapely.ops import unary_union

import geom as G
import model
import r10_art as A
from model import Component, Part, Pose, Product
from products import product

SLUG = "ring-dish"
LETTER = "E"
FLOWERS = 3                         # flowers on each side of the wreath
FONT = "serif"

D_OUT = 127.0                       # 5 in turned dish
FLOOR_T = 6.0                       # floor thickness (3D)
RIM_R, RIM_TUBE = 56.5, 7.0         # rounded rim (torus) of the turned dish
FLOOR_D = 100.0                     # floor disc (the rim overlaps its edge; ~92 mm shows)
WREATH_R = 31.0
LW = 0.4
BLANK_COST = 8.00    # ESTIMATE: turned solid walnut ring/trinket dish 5 in, flat floor, wholesale
HW_COST = 0.40       # ESTIMATE: tissue + care card
model.MATERIALS.setdefault("walnut_ring_dish_blank", dict(
    t=FLOOR_T, label="Turned solid walnut ring dish 5 in (127 mm) across, flat floor ~3.5 in, rounded rim "
                     "(bought blank; floor engraved only)", render="walnut", laser=False))


def five_petal(cx, cy, r, rot, w=LW):
    out = [A.outline(Point(cx, cy).buffer(r * 0.22, quad_segs=12), w)]
    for i in range(5):
        pet = Point(r * 0.6, 0).buffer(r * 0.36, quad_segs=12)
        out.append(A.place(A.outline(pet, w), cx, cy, rot + 72 * i))
    return unary_union(out)


def wreath(cx, cy, r=WREATH_R, flowers=FLOWERS, w=LW):
    """Two leafy stems curving up from the bottom (meeting under the letter, open at the top), with small
    five-petal flowers along them."""
    stems, blooms, holes = [], [], []
    for side, a0, span in ((1, -98.0, 168.0), (-1, -82.0, -168.0)):
        angs = [a0 + span * i / 14 for i in range(15)]
        pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in angs]
        stems.append(A.branch(pts, 13, 7.0, w=w, start=0.06))
        for k in range(flowers):
            a = math.radians(a0 + span * (k + 0.7) / (flowers + 0.5))
            rr = r + (2.5 if k % 2 == 0 else -2.0)
            fx, fy = cx + rr * math.cos(a), cy + rr * math.sin(a)
            holes.append(Point(fx, fy).buffer(4.8))
            blooms.append(five_petal(fx, fy, 4.2, 20 * k + (0 if side == 1 else 36), w))
    return unary_union([unary_union(stems).difference(unary_union(holes))] + blooms)


def engrave(letter=LETTER, flowers=FLOWERS):
    c = FLOOR_D / 2
    art = wreath(c, c, WREATH_R, flowers)
    cap = 22.0 if len(letter) == 1 else 15.0
    mono = G.text(letter, FONT, cap, c, c - cap / 2, "center", 0.0, max_w=2 * WREATH_R - 18)
    return unary_union([art.difference(mono.buffer(1.5)), mono])


NOTES = """SOURCING FIX 2026-10-30 (audit 115, verdict KEEP (sourcing); design unchanged). **Laser-cut design or bought blank? Keep the bought blank,** as the audit recommends: the product IS a turned solid-walnut dish with a curved rim; a flat-pack version would be glued ply rings that look like plywood, and the customer would have to glue it. Pololu engraves flat sheets only, so it is not the route. **Route:** dish blank from a wholesale turned-wood supplier (5 in walnut or acacia ring dish with a flat floor >= 3.5 in; supplier still to confirm, $8 ESTIMATE), case-shipped to **Abbott Trophies (953 E Sahara, Las Vegas)**, which engraves customer-supplied and stock blanks and already appears in the cost model's vendor list as the bought-blank engraver (confirm it will take a recessed floor: a round nest jig on the bed centres each piece and the operator refocuses to the floor).

**Vendor split.** No Pololu or Ponoko parts. Blank supplier -> Abbott Trophies (engrave the floor, wrap, ship). Price unchanged ($39).

Profit-designed round 11 kit. Price $39 is a guess (engraved walnut ring dishes retail ~$25-45).

No laser cutting at all: the dish is a bought turned walnut blank and only its floor is engraved, a monogram in a fine-line wreath (0.4 mm lines; the concept's wreath is denser). The floor sits ~15 mm below the rim: the engraver must refocus on the floor (most CO2 lasers can), and the rim must clear the lens.

Cost (ESTIMATE, COSTING.md method and rates, batch of 10): dish $8.00 (ESTIMATE) + engraving + tissue/card $0.40 + box $4 + card fee = total $17.67 per kit, **54.7% margin at $39** (qty 1: $25.83, 34%).

Supplier to find: a wholesale turned walnut (or acacia/walnut) ring dish ~5 in with a flat floor at least 3.5 in across. Measure the floor and set FLOOR_D / WREATH_R if it differs.

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Dishes | Blank supplier (wholesale), shipped to the engraver in cases | |
| Engrave the floor, wrap, ship | Abbott Trophies (object engraver, takes customer-supplied blanks) | A simple round nest jig on the bed centres every dish |
| Per-order letter into the SVG | Andrew | 26 letters: pre-export all 26 SVGs once (`LETTER`), so an order is just "E x 1" with no step for Andrew |
"""


@product
def ring_dish(letter=LETTER, flowers=FLOWERS):
    if not 1 <= len(letter) <= 3:
        raise ValueError("LETTER needs 1-3 characters")
    r_floor = FLOOR_D / 2
    floor = Part("dish_floor", "walnut_ring_dish_blank", G.circle(r_floor, r_floor, r_floor, 120),
                 engrave=engrave(letter, flowers), cut=False, poses=[Pose((-r_floor, -r_floor, 0.0))],
                 note="BOUGHT turned walnut ring dish: engrave the flat floor only (green circle = the floor, for "
                      "centring). Refocus on the floor, ~15 mm below the rim.")
    comps = [
        # turned body: a solid foot under the floor and a rounded rim (torus) standing on it
        Component("dish_body", "cyl", (D_OUT / 2 - 2.0, FLOOR_T - 1.5), "walnut", [Pose((0.0, 0.0, 0.0))]),
        Component("dish_rim", "torus", (RIM_R, RIM_TUBE), "walnut", [Pose((0.0, 0.0, FLOOR_T + 5.0))]),
        # a ring for scale, as in the concept
        Component("gold_ring", "torus", (9.0, 1.1), "brass", [Pose((22.0, 20.0, FLOOR_T + 1.1))]),
        Component("ring_stone", "cyl", (2.2, 3.0), "acrylic_clear", [Pose((22.0, 30.5, FLOOR_T + 0.4))]),
    ]
    summary = (f"Ring dish, {D_OUT:.0f} mm across x {FLOOR_T + 5.0 + RIM_TUBE:.0f} mm tall (5 in): a bought turned "
               f"walnut dish with the floor engraved with the monogram \"{letter}\" in a fine-line floral wreath.")
    prod = Product(
        SLUG, "Monogram Walnut Ring Dish", 39, "gift", summary, [floor], components=comps,
        camera="top_3q", priority=1,
        hardware=["1 x turned solid walnut ring dish 5 in (bought blank), floor engraved"],
        assembly=["Nothing to assemble: unwrap the dish. Wipe with a dry or slightly damp cloth; keep it away from "
                  "standing water. A little furniture wax now and then keeps the walnut rich."],
        sample_text=letter,
        personalization="LETTER: one monogram letter (2-3 initials are shrunk to fit). FLOWERS: 2-4 per side.",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"walnut_ring_dish_blank": BLANK_COST}
    prod._max_mm = D_OUT
    return prod
