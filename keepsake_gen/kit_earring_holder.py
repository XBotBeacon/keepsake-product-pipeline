"""Profit kit (round 11, #116): birch earring display panel, engraved "EMMA'S".

FIX 2026-10-30 (AUDIT_4 #116): maple 3.2 -> Baltic birch 3 mm (Pololu stock), single vendor.
Previous version: _replaced/kit_earring_holder_pre_fix.py.

Concept: 09_Ideabook/concepts/round11/116-earring-holder.png (round11/PROMPT.md concept 116).

Three flat birch 3 mm parts, one sheet type, no glue:
  panel  170 x 215 mm, rounded top corners, a grid of 1.5 mm earring holes (9 x 10 = 90), NAME engraved
         on the top (front) face, and two narrow slots up from the bottom edge.
  foot   2 x slim feet 80 x 20 mm, each with one slot down from the top; they cross-lap with the panel
         slots, so the panel stands on two front-to-back feet.
Profit choices: one sheet type, small holes (short cut length), two slim cross-lap feet instead of the
concept's thick slotted base block (a 6.4 mm slotted base adds ~$7 of cutting and a second sheet type).

World: panel centred on x = 0 in the plane y = 0, standing on the table (z = 0), front face toward -Y, mm.
"""
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "earring-holder"
NAME = "EMMA'S"
FONT = "serif"

MAT = "birch_3"                       # FIX: Pololu has no maple
t = T(MAT)
W, H, R_TOP = 170.0, 215.0, 16.0
COLS, ROWS = 9, 10
PITCH_X, PITCH_Y = 16.0, 15.0
HOLE_D = 1.5
HOLES_TOP = 172.0                     # y of the top row of holes
NAME_CAP, NAME_Y = 15.0, 185.0
FOOT_L, FOOT_H = 80.0, 20.0
LAP = FOOT_H / 2                      # cross-lap depth in each part
FOOT_X = 32.0                         # foot centre lines, in from each side of the panel
HW_COST = 0.30                        # ESTIMATE: 4 felt dots + bag


def panel_shape():
    body = G.rrect(W, H, R_TOP).union(G.rect(W, R_TOP + 1, 0, 0))    # rounded top corners only
    holes = []
    x0 = W / 2 - (COLS - 1) * PITCH_X / 2
    for r in range(ROWS):
        for c in range(COLS):
            holes.append(G.circle(x0 + c * PITCH_X, HOLES_TOP - r * PITCH_Y, HOLE_D / 2, 12))
    sw = t + SLOT_CLEARANCE
    slots = [G.rect(sw, LAP, x - sw / 2, -0.01) for x in (FOOT_X, W - FOOT_X)]
    return body.difference(unary_union(holes + slots))


def foot_shape():
    body = G.rrect(FOOT_L, FOOT_H, 4.0).union(G.rect(FOOT_L, 5, 0, 0))   # rounded top corners
    sw = t + SLOT_CLEARANCE
    return body.difference(G.rect(sw, LAP + 0.01, FOOT_L / 2 - sw / 2, FOOT_H - LAP))


def engrave(name=NAME):
    return G.text(name, FONT, NAME_CAP, W / 2, NAME_Y, "center", 1.2, max_w=W - 30)


NOTES = """Profit-designed round 11 kit. Price $49 is a guess (personalised wooden earring display stands retail ~$25-55).

SIMPLIFIED FROM THE CONCEPT: the concept stands the panel in a thick slotted base block. Here two slim birch feet cross-lap with the panel (no glue, one sheet type); a 6.4 mm slotted base bar would add ~$7 of cutting and a second sheet type and drop the kit under 50%. 90 holes (9 x 10) instead of the concept's ~110.

FIX 2026-10-30 (AUDIT_4 #116, action "switch to birch 3.2, single vendor"): every part is now Baltic birch ply 3 mm (Pololu stock, $3/sq ft) instead of maple 3.2 (not stocked; $8/sq ft special order). Same shapes, same pale wood look.

Cost (ESTIMATE, COSTING.md method and rates, batch of 10): total $20.05 per kit, **59.1% margin at $49** (was $22.51, 54.1% in maple; qty 1: 37%, the $25 Pololu minimum); panel + 2 feet in birch 3 mm (one sheet type), small name engraving, felt dots $0.30, box $4, card fee.

Vendor split: ONE vendor, Pololu (Las Vegas): Baltic birch 3 mm cut + engraved in one order. No Ponoko part, no colour acrylic, no paint or stain. Felt dots are drop-shipped hardware.

Test cut: the 1.5 mm holes must take a standard earring post (0.8 mm) and a fish hook; the cross-lap (slots = sheet thickness + 0.15 mm in 3 mm birch) must hold the panel upright without glue. If the panel rocks, a drop of wood glue in each lap makes it permanent.

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut panel + 2 feet, engrave the name (birch ply 3 mm, one sheet type), pack flat | Fabricator (Pololu) | No finishing: raw birch |
| Felt dots | Hardware supplier, drop-shipped to the fabricator | |
| Per-order name into the SVG | Andrew | A web order form that fills NAME and re-runs `python run_kits.py earring-holder` removes it |
| Slot the feet on, felt dots under | Customer (1 minute) | |
"""


@product
def earring_holder(name=NAME):
    xl = -W / 2
    parts = [
        Part("panel", MAT, panel_shape(), engrave=engrave(name), poses=[upright(xl, t / 2, 0.0)],
             note="Birch panel: 90 earring holes 1.5 mm, name engraved on the top (front) face, two lap slots "
                  "up from the bottom edge."),
        Part("foot", MAT, foot_shape(),
             poses=[Pose((xl + x - t / 2, -FOOT_L / 2, 0.0), (90, 0, 90)) for x in (FOOT_X, W - FOOT_X)],
             note="Slim foot, 2 per kit: slot down from the top; cross-laps with a panel slot."),
    ]
    # a few earrings on the front, as in the concept (render only, not supplied)
    x0 = xl + W / 2 - (COLS - 1) * PITCH_X / 2

    def hole(c, r):
        return x0 + c * PITCH_X, HOLES_TOP - r * PITCH_Y

    yf = -t / 2
    studs = [hole(1, 1), hole(2, 1), hole(7, 1), hole(8, 1), hole(1, 3), hole(2, 3)]
    hoops = [hole(1, 7), hole(3, 7)]
    drops = [hole(7, 3), hole(8, 3), hole(7, 8), hole(8, 8)]
    comps = [Component("stud_earring", "cyl", (3.4, 2.5), "brass",
                       [Pose((x, yf, z), (90, 0, 0)) for x, z in studs]),
             Component("hoop_earring", "torus", (6.5, 1.3), "brass",
                       [Pose((x, yf - 2.0, z - 6.5), (90, 0, 0)) for x, z in hoops]),
             Component("drop_wire", "cyl", (0.5, 12.0), "brass", [Pose((x, yf - 1.0, z - 12.0)) for x, z in drops]),
             Component("drop_bead", "cyl", (3.5, 9.0), "cream", [Pose((x, yf - 1.0, z - 21.0)) for x, z in drops]),
             Component("felt_dot", "cyl", (4.0, 0.01), "rubber",
                       [Pose((xl + x, sy * (FOOT_L / 2 - 8), 0.0)) for x in (FOOT_X, W - FOOT_X) for sy in (-1, 1)])]
    summary = (f"Earring holder, {W:.0f} x {FOOT_L:.0f} x {H:.0f} mm ({W / 25.4:.1f} x {FOOT_L / 25.4:.1f} x "
               f"{H / 25.4:.1f} in): a Baltic birch panel with {COLS * ROWS} earring holes and \"{name}\" engraved, standing "
               "on two slim cross-lap birch feet.")
    prod = Product(
        SLUG, "Personalised Earring Holder", 49, "gift", summary, parts, components=comps,
        camera="front_3q", stand="table", priority=1,
        hardware=["4 x self-adhesive felt dots 8 mm (under the feet)"],
        assembly=[
            "Stand the panel up, engraved side toward you.",
            "Hold a foot with its slot facing up and slide it onto one of the slots in the panel's bottom edge, "
            "so the foot runs front to back. Push until the bottoms of the panel and foot are level. Repeat with "
            "the second foot.",
            "Stick a felt dot under each end of each foot.",
            "Push stud posts or hook wires through the holes from the front; fasten studs with their backs.",
        ],
        sample_text=name,
        personalization="NAME (up to ~10 characters, e.g. EMMA'S).",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._max_mm = H
    return prod
