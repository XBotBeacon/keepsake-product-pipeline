"""Round 13 Christmas kit #139: "COOKIES FOR SANTA" tray - a bought round wooden serving tray, engraved.

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 139 (no concept picture yet; built from the text).

NO laser-cut parts. The tray is a BOUGHT 10 in round wooden serving tray with a raised rim; the fabricator
(or a trophy shop) engraves its floor: a small sleigh (own geometry, bold filled shapes) above
"COOKIES / FOR / SANTA" in three short lines, kept in the half nearest the buyer so cookies and milk sit behind it.
Engraving is billed per text block's box ($1/sq in), so the words are compact (12 mm caps).

World: tray centred on the origin, standing on the table at z = 0, mm.
"""
import math

from shapely.geometry import Point
from shapely.ops import unary_union

import geom as G
import r10_art as A
import r13_xmas_a as X
from model import Component, Part, Pose, Product
from products import product

SLUG = "santa-cookie-tray"
MAT = "round_tray_10_blank"
D_OUT = 254.0               # 10 in tray
FLOOR_D = 216.0             # flat floor inside the rim
FOOT_T = 4.0                # tray bottom under the floor (3D)
RIM_R, RIM_TUBE = 117.0, 9.0
CAP = 12.0
FONT = "serif_bold"
BLANK_COST = 9.00           # ESTIMATE: wholesale 10 in round beech/acacia serving tray with rim (case price)
HW_COST = 0.30              # ESTIMATE: tissue + care card
PRICE = 45.0


def sleigh(cx, cy, w=54.0):
    """Side-view sleigh, facing left: curled runner, scooped body with a high curled back. Bold filled."""
    k = w / 54.0
    body = X.poly(A.chaikin([(-20, 4), (20, 4), (25, 10), (27, 22), (22, 24), (18, 18), (8, 13), (-14, 13),
                             (-22, 16), (-25, 12)], 2, closed=True))
    runner = X.stroke(A.chaikin([(26, -4), (-20, -4), (-26, -2), (-29, 3), (-27, 8), (-23, 7)], 3), 2.6)
    struts = unary_union([X.stroke([(x, -4), (x, 5)], 2.6) for x in (-12, 0, 12)])
    curl = Point(-22, 9).buffer(2.4).difference(Point(-22, 9).buffer(0.1))
    g = unary_union([body, runner, struts, curl])
    from shapely import affinity
    g = affinity.scale(g, k, k, origin=(0, 0))
    return X.centre_on(g, cx, cy)


def engraving():
    c = FLOOR_D / 2
    words = [("COOKIES", c - 48.0, CAP), ("FOR", c - 65.0, CAP * 0.7), ("SANTA", c - 87.0, CAP)]
    g = [X.bold_text(s, FONT, cp, c, y, "center", 1.0) for s, y, cp in words]
    g.append(sleigh(c, c - 20.0, 42.0))
    return unary_union(g)


HEAD = f"""SOURCING FIX 2026-10-30 (audit 139, verdict KEEP (sourcing); design unchanged). **Laser-cut design or bought blank? Keep the bought blank,** as the audit recommends: a food-serving rimmed tray as flat-pack would be a glued ply floor and rim (customer gluing, ply edges, not food-friendly) and would cost more than the ~$9 tray. Pololu engraves flat sheets only, so it is not the route. **Route:** 10 in round beech/acacia serving tray with a flat floor >= 8 in from a wholesale housewares/tray supplier (to confirm, $9 ESTIMATE), case-shipped to **Abbott Trophies (953 E Sahara, Las Vegas)**, which engraves customer-supplied and stock blanks and already appears in the cost model's vendor list as the bought-blank engraver (confirm it will take a recessed floor: a round nest jig on the bed centres each piece and the operator refocuses to the floor).

**Vendor split.** No Pololu or Ponoko parts. Tray supplier -> Abbott Trophies (engrave the floor, wrap, box, ship). Price unchanged ($45).

Round 13 profit kit. Concept text: "a bought round wooden serving tray engraved "COOKIES FOR SANTA" with a small sleigh, holding cookies and a glass of milk by a fireplace". No concept picture yet; built from the text.

Design: no laser cutting. A bought 10 in round wooden tray (beech or acacia, flat floor ~8.5 in inside a raised rim); only the floor is engraved. The art sits in the front half of the floor (the back half is where the cookies and milk go): a 42 mm sleigh (own geometry, solid shapes and 2.6 mm strokes) over COOKIES / FOR / SANTA in Georgia Bold ({CAP:.0f} mm caps, FOR at {CAP * 0.7:.0f} mm, stems >= 2 mm). Total billed engraving ~{{eng}} sq in.

Supplier to find: a wholesale 10 in round wooden tray with a FLAT floor (no centre dip) of at least 8 in. Measure it and set FLOOR_D. The engraver refocuses on the floor (the rim stands ~15 mm proud). Food contact: engraving is on the surface; tell the buyer to put cookies on a napkin or wipe the tray; finish is the tray maker's food-safe oil.

Personalisation option (not in the concept): a family name under SANTA adds ~1 sq in ($1)."""

TOUCH = [
    ("Trays", "Blank supplier (wholesale case), shipped to the engraver", ""),
    ("Engrave the floor, wrap in tissue, box, ship", "Abbott Trophies (object engraver, takes customer-supplied blanks)",
     "A round nest jig on the bed centres every tray; stock SKU (no personalisation)"),
    ("Nothing to assemble", "Customer", ""),
    ("First article", "Andrew (once)", "Confirm the floor is flat and the focus/power on the chosen tray wood"),
]


@product
def santa_cookie_tray():
    r = FLOOR_D / 2
    floor = Part("tray_floor", MAT, G.circle(r, r, r, 144), engrave=engraving(), cut=False,
                 poses=[Pose((-r, -r, FOOT_T))],
                 note="BOUGHT 10 in round wooden tray: engrave the flat floor only (green circle = floor, for "
                      "centring). Refocus on the floor, ~15 mm below the rim.")
    z = FOOT_T + 6.0
    comps = [
        Component("tray_bottom", "cyl", (D_OUT / 2 - 3.0, FOOT_T + 1.0), "maple", [Pose((0.0, 0.0, 0.0))]),
        Component("tray_rim", "torus", (RIM_R, RIM_TUBE), "maple", [Pose((0.0, 0.0, FOOT_T + 6.0))]),
        Component("cookie", "cyl", (26.0, 8.0), "leather",
                  [Pose((-48.0, 44.0, z)), Pose((-12.0, 62.0, z)), Pose((-32.0, 50.0, z + 8.0))]),
        Component("milk_glass", "cyl", (28.0, 100.0), "glass", [Pose((46.0, 52.0, z))]),
        Component("milk", "cyl", (26.0, 82.0), "cream", [Pose((46.0, 52.0, z + 1.5))]),
    ]
    summary = (f"Santa cookie tray, {D_OUT:.0f} mm (10 in) round: a bought wooden serving tray with the floor engraved "
               "with a small sleigh and \"COOKIES FOR SANTA\". Nothing to assemble.")
    prod = Product(
        SLUG, "Cookies for Santa Tray", PRICE, "christmas", summary, [floor], components=comps,
        camera="top_3q", priority=1,
        hardware=["1 x round wooden serving tray 10 in with raised rim, flat floor (bought blank), floor engraved"],
        assembly=["Nothing to assemble. Unwrap the tray and set it out on Christmas Eve with cookies and milk.",
                  "Care: wipe with a damp cloth and dry; do not soak or put it in the dishwasher. A little "
                  "food-safe board oil once a year keeps it looking new."],
        sample_text="COOKIES FOR SANTA", personalization="None (stock item). Option: a family name under SANTA.",
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {MAT: BLANK_COST}
    import costing
    eng = costing.engrave_sqin(floor.engrave)
    return X.finish(prod, PRICE, HEAD.replace("{eng}", f"{eng:.1f}"), TOUCH,
                    market="engraved wooden Santa cookie trays/plates sell for about $25-50 on Etsy",
                    hw_note="(tissue + care card) ")
