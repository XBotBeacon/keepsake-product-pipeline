"""Profit kit (round 13, #147): Rosh Hashanah honey dish - a bought round walnut dish engraved
"SHANA TOVA" with a small pomegranate, with a glass honey jar and dipper.

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 147 (no concept picture yet): a bought round walnut
honey dish engraved "SHANA TOVA" with a small pomegranate, holding a honey jar and apple slices.

NO laser-cut parts. The dish is a BOUGHT turned solid walnut round dish 8 in across with a flat floor;
the engraver marks the floor (its top face) only, toward the front: a filled pomegranate (our own
geometry, 24 mm) over "SHANA TOVA" in 8 mm bold serif capitals. The honey jar stands at the back.
Parameters: LINE (the greeting) and the pomegranate on/off.
World: dish on a table, centred on the origin, bottom at z = 0, front toward -Y, mm.
"""
from shapely.ops import unary_union

import geom as G
import r13_xmas_b as X
from model import Component, Part, Pose, Product
from products import product

SLUG = "rosh-hashanah-dish"
LINE = "SHANA TOVA"
FONT = "serif_bold"
D_OUT = 203.0                       # 8 in turned dish
FLOOR_T = 6.0
FLOOR_D = 165.0                     # flat floor
RIM_R, RIM_TUBE = 89.0, 11.0
CAP = 8.0
TXT_Y, POM_Y = -44.0, -16.0         # world y of the text baseline and the pomegranate centre
PRICE = 47.0
BLANK_COST = 11.00   # ESTIMATE: turned solid walnut round dish/tray 8 in, flat floor, wholesale case price
HW_COST = 2.20       # ESTIMATE: 4 oz round glass honey jar with gold lid + wooden honey dipper
PACK = 4.50          # ESTIMATE: kit box with a jar insert + card


def engrave(line=LINE, pom=True):
    c = FLOOR_D / 2
    txt = G.text(line, FONT, CAP, c, c + TXT_Y, "center", 0.8, max_w=FLOOR_D - 50)
    out = [txt]
    if pom:
        out.append(X.pomegranate(c, c + POM_Y, 24.0))
    return unary_union(out)


NOTES = """SOURCING FIX 2026-10-30 (audit 147, verdict KEEP (sourcing); design unchanged, so the small pomegranate the audit mentions is left as is). **Laser-cut design or bought blank? Keep the bought blank,** as the audit recommends: a turned walnut dish is the product; a flat-pack ply dish would need customer gluing and would not hold a honey jar as nicely. Pololu engraves flat sheets only, so it is not the route. **Route:** 8 in turned solid-walnut round dish with a flat floor >= 6.5 in from a wholesale turned-wood supplier (to confirm, $11 ESTIMATE), case-shipped to **Abbott Trophies (953 E Sahara, Las Vegas)**, which engraves customer-supplied and stock blanks and already appears in the cost model's vendor list as the bought-blank engraver (confirm it will take a recessed floor: a round nest jig on the bed centres each piece and the operator refocuses to the floor). Glass honey jars and dippers drop-ship from a packaging supplier to the engraver.

**Vendor split.** No Pololu or Ponoko parts. Dish supplier + jar supplier -> Abbott Trophies (engrave the floor, pack dish, jar, dipper and card, ship). Price unchanged ($47).

Profit-designed round 13 kit. No laser cutting at all: the dish is a bought turned walnut blank and only its flat floor is engraved, toward the front so the honey jar can stand at the back without hiding it. Round 13 rule: two small engraving blocks only (the 24 mm pomegranate and the one-line greeting, about 3.3 sq in billed). The pomegranate is filled solid with three un-engraved seeds and a highlight (all 1.8 mm or wider), so it reads as a shape rather than hairlines.

The floor sits ~20 mm below the rim: the engraver must refocus on the floor (most CO2 lasers can) and the rim must clear the lens; a round nest jig on the bed centres every dish.

Food contact: the engraved floor is under the jar, not under the honey; the care card says to keep honey in the jar and wipe the dish with a damp cloth. No finish by us (dishes come oiled from the supplier).

Supplier to find: turned solid walnut round dish 8 in with a flat floor at least 6-1/2 in across, about $11 in case quantity (ESTIMATE). Measure the floor and set FLOOR_D / TXT_Y if it differs.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Walnut dishes | Blank supplier (wholesale), shipped to the engraver in cases | |
| Engrave the floor, pack dish + jar + dipper + card | Abbott Trophies (object engraver, takes customer-supplied blanks) | Jars and dippers drop-shipped to the engraver |
| Jars, dippers | Hardware supplier | Stock items |
| Per-order changes | none for the standard dish | A name line under the greeting would need a per-order SVG (Andrew, or an order form) |
| Fill with honey and apples | Customer | We never ship food |
"""


@product
def rosh_hashanah_dish(line=LINE, pom=True):
    r = FLOOR_D / 2
    floor = Part("dish_floor", "walnut_honey_dish_8_blank", G.circle(r, r, r, 120), engrave=engrave(line, pom),
                 cut=False, poses=[Pose((-r, -r, 0.0))],
                 note="BOUGHT turned walnut dish 8 in: engrave the flat floor only (green circle = the floor, for "
                      "centring; the pomegranate and text sit toward the FRONT). Refocus on the floor.")
    jx, jy = -28.0, 32.0
    comps = [
        Component("dish_body", "cyl", (D_OUT / 2 - 2.0, FLOOR_T - 1.5), "walnut", [Pose((0.0, 0.0, 0.0))]),
        Component("dish_rim", "torus", (RIM_R, RIM_TUBE), "walnut", [Pose((0.0, 0.0, FLOOR_T + 7.0))]),
        # honey jar with lid and dipper, an apple (render props; jar + dipper ship in the kit)
        Component("jar_glass", "cyl", (30.0, 68.0), "glass", [Pose((jx, jy, FLOOR_T))]),
        Component("jar_honey", "cyl", (28.0, 52.0), "ochre_photo", [Pose((jx, jy, FLOOR_T + 1.5))]),
        Component("jar_lid", "cyl", (31.5, 12.0), "brass", [Pose((jx, jy, FLOOR_T + 68.0))]),
        # dipper lying on the table beside the dish
        Component("dipper_stick", "cyl", (3.0, 80.0), "maple", [Pose((122.0, -70.0, 9.0), (0, 90, 100))]),
        Component("dipper_head", "cyl", (9.0, 24.0), "maple", [Pose((122.0, -70.0, 9.0), (0, 90, 100))]),
    ]
    # a red apple (torus with a fat tube reads as an apple with its dimple) and its stem
    comps.append(Component("apple", "torus", (15.0, 21.0), "burgundy_photo", [Pose((46.0, 30.0, FLOOR_T + 21.0))]))
    comps.append(Component("apple_stem", "cyl", (1.6, 14.0), "hardboard", [Pose((46.0, 30.0, FLOOR_T + 30.0), (12, 0, 0))]))
    summary = (f"Honey dish, {D_OUT:.0f} mm across x {FLOOR_T + 7.0 + RIM_TUBE:.0f} mm tall (8 in): a bought turned "
               f"walnut dish with the floor engraved \"{line}\" and a small pomegranate; glass honey jar and dipper.")
    prod = Product(
        SLUG, "Rosh Hashanah Honey Dish", PRICE, "holiday", summary, [floor], components=comps,
        camera="top_3q", priority=1,
        hardware=["1 x turned solid walnut round dish 8 in (bought blank), floor engraved",
                  "1 x 4 oz round glass honey jar with gold metal lid",
                  "1 x wooden honey dipper, 4 in",
                  "1 x care card"],
        assembly=["Nothing to assemble: unwrap the dish, fill the jar with honey and stand it at the back of "
                  "the dish, behind the pomegranate.",
                  "Add apple slices around the jar. Wipe the dish with a damp cloth afterwards and dry it; a little "
                  "food-safe oil now and then keeps the walnut rich."],
        sample_text=line,
        personalization="LINE (the greeting, up to ~14 characters; e.g. SHANA TOVA or a family name). The "
                        "pomegranate can be turned off.",
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"walnut_honey_dish_8_blank": BLANK_COST}
    prod._max_mm = D_OUT
    notes, m10, _ = X.retail_notes(prod, PRICE, PACK,
                                   market="Market: engraved wooden Rosh Hashanah honey dishes and apple-and-honey "
                                          "sets sell for about $30-60 on Etsy.")
    prod.process_notes = NOTES + "\n" + notes + "\n" + TOUCH
    return prod
