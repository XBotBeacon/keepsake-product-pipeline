"""Retail kit (round 14, #180): wine cork holder, a bought deep shadow box with a walnut top slot panel
engraved "WINE NOT".

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 180: a bought shadow box with a walnut top slot panel
engraved "WINE NOT", half full of corks.

One laser part + one bought box:
  top_panel  walnut 3.2, 200 x 70 mm cap plate, lies centred on the top of the shadow box (3 mm overhang front
             and back) and is held by two VHB strips. A 64 x 30 mm cork slot is cut through its middle, over the box's own
             drop slot. "WINE" is engraved left of the slot and "NOT" right of it (bold sans, 12 mm caps), so
             the top reads WINE [slot] NOT.
  shadow box bought: 8 x 10 in (inside) deep wine-cork shadow box with a glass front and a top drop slot,
             about 11 x 13 x 2.5 in outside (280 x 330 x 64 mm). Shipped as supplied, not modified.
Corks go in through the slot and fill the box behind the glass. Stands on a shelf or bar cart, or hangs.

World: box front (glass side) toward -Y at y = 0, box centred on x = 0, standing on z = 0, mm.
"""
from shapely.ops import unary_union

import geom as G
import r12_corp as R
import r13_home as H
import r14_office as O
from builders import T
from model import Component, Pose, Part, Product
from products import product

SLUG = "wine-cork-holder"
TEXT = ("WINE", "NOT")
MAT = "walnut_3"
t = T(MAT)

BW, BH, BD, RAIL = 280.0, 330.0, 64.0, 22.0       # bought box outside W x H x D, frame rail width
OVER = 4.0                                          # panel overhang each side / front / back
PW, PD = 200.0, BD + 2 * 3.0                       # cap plate centred on the box top
SLOT_W, SLOT_D = 64.0, 30.0                         # cork slot (corks are ~24 x 44 mm; they drop lengthwise)
CAP = 12.0
BOX_COST = 15.00     # ESTIMATE: 8x10 in deep cork shadow box with drop slot, small wholesale lots ($12-18)
VHB = 0.30           # ESTIMATE: 2 VHB strips
PRICE = 59
PACK = 4.0           # kit box / mailer + printed card (COSTING.md: $4 under 450 mm)


def panel():
    slot = G.rrect(SLOT_W, SLOT_D, 6.0, PW / 2 - SLOT_W / 2, PD / 2 - SLOT_D / 2)
    shape = G.rrect(PW, PD, 4.0).difference(slot)
    yb = PD / 2 - CAP / 2                             # baseline: text centred on the panel's depth
    side = (PW - SLOT_W) / 2                          # land each side of the slot
    l, _ = H.bold_text(TEXT[0], O.FONT_HEAD, CAP, side / 2, yb, max_w=side - 16)
    r, _ = H.bold_text(TEXT[1], O.FONT_HEAD, CAP, PW - side / 2, yb, max_w=side - 16)
    return shape, unary_union([l, r])


@product
def wine_cork_holder():
    shape, eng = panel()
    top = Part("top_panel", MAT, shape, engrave=eng, poses=[Pose((-PW / 2, -3.0, BH))],
               note="Walnut 3.2 top slot panel: cut outline + cork slot; WINE / NOT engraved on the top face either "
                    "side of the slot.")
    box = O.shadow_box("shadow_box", BW, BH, BD, RAIL, -BW / 2, 0.0, mat="black_metal", slot=(SLOT_W - 4, SLOT_D - 4))
    # corks: about half full, two layers deep behind the glass
    x0, x1 = -BW / 2 + RAIL + 1, BW / 2 - RAIL - 1
    fill = (BH - 2 * RAIL) * 0.5
    c1, n1 = O.corks("cork_front", x0, x1, 10.0, 33.0, RAIL, fill, seed=3)
    c2, n2 = O.corks("cork_back", x0, x1, 34.0, BD - 4.0, RAIL, fill, seed=11)
    vhb = Component("vhb_strip", "box", (60.0, 18.0, 0.8), "paper",
                    [Pose((x, BD / 2 - 9.0, BH - 0.8)) for x in (-PW / 2 + 8, PW / 2 - 68)])
    prod = Product(
        SLUG, "Wine Cork Holder (WINE NOT)", PRICE, "home",
        f"Wine cork holder, {BW:.0f} x {BD:.0f} x {BH + t:.0f} mm ({BW / 25.4:.1f} x {BD / 25.4:.1f} x "
        f"{(BH + t) / 25.4:.1f} in): a bought deep shadow box with a glass front, topped by a walnut panel with a "
        "cork slot, engraved \"WINE NOT\" either side of the slot.",
        [top], components=box + c1 + c2 + [vhb], camera="top_3q", stand="table", priority=1,
        hardware=["1 x deep wine-cork shadow box, 8 x 10 in inside, glass front, top drop slot, about 11 x 13 x 2.5 in "
                  "outside (bought, drop-shipped)",
                  "2 x VHB double-sided tape strips 60 x 18 mm"],
        assembly=[
            "Unpack the shadow box and wipe its top clean and dry.",
            "Stick the two VHB strips under the walnut panel, one each side of the slot.",
            "Peel the liners. Hold the panel with WINE on the left, line its slot up over the box's drop slot, "
            "set it down centred (it overhangs about 3 mm front and back) and press firmly for 30 seconds.",
            "Drop corks in through the slot. To empty it, open the box's back as the box maker describes.",
        ],
        sample_text="WINE [slot] NOT",
        personalization="Stock text WINE / NOT. The two words are parameters (each up to ~8 characters, e.g. "
                        "EST / 2026 or a couple's names), but no per-order batch is set up.",
    )
    prod._hw_cost = BOX_COST + VHB
    notes, m10, _ = H.profit_notes(prod, PRICE, "wine-cork shadow boxes sell for about $35-70 on Etsy, $45-65 "
                                   "with a wood or engraved top", box=PACK, hw_note="(shadow box + VHB) ")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod


NOTES_HEAD = """Profit-first build: the box is BOUGHT (glass, frame, back and drop slot come ready-made); only the walnut top panel is lasered. Engraving is two short words (two small billed boxes, ~2 sq in).

Layout: the concept's "top slot panel engraved WINE NOT" is set as WINE left of the slot and NOT right of it, read from the front when the box stands on a shelf or bar cart (the render's view). If it hangs at eye level, the top panel is out of sight; for a hanging version the same words could move to a front header plate (not in this version).

Decision / test for Andrew: buy one sample box first and measure its top (width, depth) and drop-slot position. PW, PD and the slot in `kit_wine_cork_holder.py` are set for a 280 x 64 mm top with a centred slot; change BW / BD / SLOT_* to the real box before the first cut. The panel's 64 x 30 mm slot matches a typical 2.5 x 1.25 in drop slot; if the real slot is longer, make SLOT_W match it (adds a little cut length).

Box price ($15) is an ESTIMATE for small wholesale lots; it is the biggest cost line.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave the walnut top panel | Fabricator (e.g. Pololu) | No finish needed |
| Shadow box | Hardware supplier (craft wholesaler) | Ideally drop-shipped to the fabricator, who packs panel + VHB strips + card with the box. If the supplier cannot do that, Andrew receives boxes and packs: idea to remove it - ask the fabricator to stock 20 boxes, or sell the panel as an add-on with a supplier-shipped box |
| VHB strips | Hardware supplier | Stock item |
| Stick the panel on, add corks | Customer | |
"""
