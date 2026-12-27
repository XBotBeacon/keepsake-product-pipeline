"""Round-10 niche kit 99: walnut propagation station ("GROW SLOW") holding bought glass test tubes.

2026-10-29 AUDIT FIX (AUDIT_3 #99): the audit offered "laminate or buy walnut blocks for the posts, or accept and
reprice ($59 is fair)". Laminated 12.8 mm posts (2 x walnut 6.4) with a 6.4 rail were built and costed: 24.5% margin
at $59 (50% needs ~$87, above the $30-65 market), so the plate posts are ACCEPTED at $59 and the build is unchanged
except for better cutting props in the render (round leaves). Walnut from Ponoko. Backup:
_replaced/kit_propagation_station_pre_fix.py.

Concept: 09_Ideabook/concepts/round10/99-plant-propagation.png (round10/PROMPT.md concept 99).

Four flat walnut parts, slotted together with no glue:
  leg x2   walnut 6.4, upright end posts, each with two through mortises.
  shelf    walnut 3.2, horizontal, with N_TUBES holes the tubes hang in; its end tenons pass through the
           legs' lower mortises.
  fascia   walnut 3.2, the front rail engraved "GROW SLOW" (top = front face); its end tenons pass through
           the legs' front mortises and it covers the shelf edge, as in the picture.
Bought: N_TUBES rimmed glass test tubes 20 x 150 mm (the rim sits on the shelf) and 4 felt dots.

N_TUBES is a parameter (1-6): the shelf, fascia and overall width follow it.
World: centred on x = 0, front toward -Y, bottom at z = 0, mm.
"""
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "propagation-station"

# ------------------------------------------------------------------ personalisation
WORDS = "GROW SLOW"
N_TUBES = 3
FONT = "sans"

# ------------------------------------------------------------------ sizes (mm)
TUBE_D, TUBE_L, RIM_D = 20.0, 150.0, 23.0   # bought rimmed test tube
HOLE_D = TUBE_D + 1.0                        # body slips through, rim rests on the shelf
PITCH = 46.0                                 # tube spacing
SD = 32.0                                    # shelf depth (y)
HOLE_Y = SD / 2 + 2.0                        # hole centre, a little behind the shelf middle
TEN_W = SD - 10.0                            # shelf tenon width (y)
FH = 26.0                                    # fascia height
LEG_H = 157.0
TOP_OVER = 4.0                               # leg top above the shelf / fascia top
LEG_FRONT = 5.0                              # leg wood in front of the fascia mortise
LEG_BACK = 5.0                               # leg wood behind the shelf
MAT6, MAT3 = "walnut_6", "walnut_3"
t6, t3 = T(MAT6), T(MAT3)
TEN_L = t6 + 0.6                             # tenons stand 0.6 mm proud of the leg face
HW_COST_PER_TUBE = 0.75                      # ESTIMATE: rimmed borosilicate tube 20 x 150, bulk
HW_FIXED = 0.40                              # ESTIMATE: 4 felt dots $0.10, bag $0.10, care card $0.20


def dims(n):
    inner = n * PITCH                        # clear width between the legs
    shelf_top = LEG_H - TOP_OVER
    leg_d = LEG_FRONT + t3 + SD + LEG_BACK
    return inner, shelf_top, leg_d


def leg_shape(n):
    """Leg in its own (u = world y from the leg front, v = world z) coordinates."""
    inner, shelf_top, leg_d = dims(n)
    outline = G.rrect(leg_d, LEG_H, 3.0).union(G.rect(leg_d, 10))       # square feet
    y_sh0 = LEG_FRONT + t3                                              # shelf front edge
    shelf_m = G.rect(TEN_W + SLOT_CLEARANCE, t3 + SLOT_CLEARANCE,
                     y_sh0 + (SD - TEN_W) / 2 - SLOT_CLEARANCE / 2, shelf_top - t3 - SLOT_CLEARANCE / 2)
    fh_ten = FH - 10.0
    fascia_m = G.rect(t3 + SLOT_CLEARANCE, fh_ten + SLOT_CLEARANCE,
                      LEG_FRONT - SLOT_CLEARANCE / 2, shelf_top - FH + 5.0 - SLOT_CLEARANCE / 2)
    return outline.difference(shelf_m).difference(fascia_m)


def shelf_shape(n):
    inner, _, _ = dims(n)
    body = G.rect(inner, SD, TEN_L, 0)                         # body between the legs
    tens = [G.rect(TEN_L, TEN_W, 0, (SD - TEN_W) / 2), G.rect(TEN_L, TEN_W, TEN_L + inner, (SD - TEN_W) / 2)]
    holes = [G.circle(TEN_L + PITCH / 2 + i * PITCH, HOLE_Y, HOLE_D / 2, 32) for i in range(n)]
    return unary_union([body] + tens).difference(unary_union(holes))


def fascia_shape(n, words=WORDS):
    inner, _, _ = dims(n)
    fh_ten = FH - 10.0
    body = G.rect(inner, FH, TEN_L, 0)
    tens = [G.rect(TEN_L, fh_ten, 0, 5.0), G.rect(TEN_L, fh_ten, TEN_L + inner, 5.0)]
    shape = unary_union([body] + tens)
    cap = min(6.5, FH * 0.3)
    eng = G.text(words, FONT, cap, TEN_L + inner / 2, FH / 2 - cap / 2, "center", 1.4, max_w=inner - 14)
    return shape, eng


PROCESS_NOTES = (
    "**AUDIT FIX 2026-10-29 (AUDIT_3 #99).** The concept shows chunky solid posts and a solid rail. Laminated posts (two walnut 6.4 layers glued by the customer, 12.8 mm) with the shelf and rail in walnut 6.4 were built and costed: $44.52 per kit at batch 10, **24.5% at $59** (50% would need ~$87, above the $30-65 market); bought walnut blocks would add a block supplier and a second shipment. So, as the audit allows, the plate design is **accepted at $59** (the audit: \"$59 is fair\"): the posts stay 6.4 mm plates with visible through-tenons, the tubes hang below the rail by design (the rim sits on the shelf). Render: the cuttings now have round leaves instead of square cards.\n\n**Vendor split:** all four parts are walnut (6.4 legs, 3.2 shelf and rail) from **Ponoko** (solid walnut; Pololu has none), one order with two thicknesses; tubes, dots and card drop-ship from a lab-glass / craft supplier. A one-thickness version (shelf and rail in 6.4) was ~44%, so the two thicknesses stay.\n\nRound-10 profit kit. Price $59 is a guess (walnut propagation stations retail about $30-65; engraved / personalised ones sit at the top). Cost ESTIMATE (COSTING.md method, batch of 10): laser $18.82 (cut 75 in: legs 39 in of 6.4 walnut, shelf 22 in + rail 14 in of 3.2 walnut; engraving 1.1 sq in) + tubes and felt $2.65 + kit box $4 + card fee $2.01 = $27.48 per kit, **53% margin** (qty 1: 18%, because two walnut thicknesses mean a $40 Pololu minimum: batch the orders). Profit levers: 4 small flat parts, 3.2 mm stock for the shelf and rail, only the two words engraved.\n\nDIFFERS FROM THE CONCEPT: the picture's posts look like solid square blocks; here they are 6.4 mm walnut plates with through-tenons (the joinery shows on the post faces). The tube shelf sits behind the engraved rail. N_TUBES (1-6) rescales the shelf and rail. Test cut: the shelf (3.2) and rail (3.2) tenons in their 3.35 mm mortises, and the 21 mm tube holes with the supplier's actual tube (the rim must not drop through).\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Cut and engrave the 4 parts (walnut 6.4 + walnut 3.2), pack flat with the tubes and dots | Fabricator (Ponoko) | No finishing: raw walnut. Oil is optional, by the customer |\n| Rimmed 20 x 150 mm glass test tubes, felt dots, care card | Hardware supplier (lab-glass / craft catalog), drop-shipped to the fabricator | Tubes need padded packing (bubble sleeve) |\n| Per-order rail words (if personalised): edit WORDS, run `python run_kits.py propagation-station`, send the rail SVG | Andrew (about 3 min) | A web order form that writes WORDS and runs the script removes it; plain 'GROW SLOW' stock needs no step |\n| Slot together, add felt dots, fill the tubes | Customer (5 minutes) | |\n")


def build_product(n=N_TUBES, words=WORDS, slug=SLUG):
    assert 1 <= n <= 6, "N_TUBES 1-6 keeps the shelf inside the 508 mm sheet and stiff enough"
    inner, shelf_top, leg_d = dims(n)
    y_front = -(LEG_FRONT + t3 + SD / 2)          # leg front face (world y); shelf centred on y = 0
    y_shelf0 = -SD / 2
    legs = Part("leg", MAT6, leg_shape(n),
                poses=[Pose((-inner / 2 - t6, y_front, 0.0), (90, 0, 90)),
                       Pose((inner / 2, y_front, 0.0), (90, 0, 90))],
                note="End post (make 2). The lower mortise takes the shelf tenon, the front one the fascia "
                     "tenon. Not engraved.")
    shelf = Part("tube_shelf", MAT3, shelf_shape(n),
                 poses=[Pose((-inner / 2 - TEN_L, y_shelf0, shelf_top - t3))],
                 note=f"Horizontal shelf with {n} x {HOLE_D:.0f} mm tube holes; end tenons go through the legs.")
    fshape, feng = fascia_shape(n, words)
    fascia = Part("front_rail", MAT3, fshape, engrave=feng,
                  poses=[upright(-inner / 2 - TEN_L, y_shelf0, shelf_top - FH)],
                  note=f"Front rail, \"{words}\" engraved on the top (front) face. End tenons go through the "
                       "legs' front mortises.")
    tube_z = shelf_top + 1.5 - TUBE_L
    xs = [-inner / 2 + PITCH / 2 + i * PITCH for i in range(n)]
    yc = y_shelf0 + HOLE_Y
    comps = [
        Component("glass_tube", "cyl", (TUBE_D / 2, TUBE_L - 2.0), "glass", [Pose((x, yc, tube_z)) for x in xs]),
        Component("glass_tube_rim", "cyl", (RIM_D / 2, 1.5), "glass", [Pose((x, yc, shelf_top)) for x in xs]),
        Component("cutting_stem", "cyl", (1.6, 150.0), "forest_photo",
                  [Pose((x + 2.0, yc, tube_z + 35.0)) for x in xs]),
        Component("cutting_leaf", "cyl", (8.5, 0.8), "forest_photo",
                  [Pose((x + 2.0 + dx, yc + dy, tube_z + 35.0 + 150.0 + dz), (rx, ry, 0))
                   for x in xs for (dx, dy, dz, rx, ry) in ((-7, 0, -4, 70, -40), (7, 1, 2, 70, 45),
                                                             (-2, -4, 10, 35, -10), (3, 4, -12, 80, 25))]),
        Component("felt_dots", "cyl", (4.0, 1.0), "rubber",
                  [Pose((sx * (inner / 2 + t6 / 2), y_front + sy, -1.0)) for sx in (-1, 1)
                   for sy in (6.0, leg_d - 6.0)]),
    ]
    W = inner + 2 * t6 + 1.2
    summary = (f"Propagation station, {W:.0f} x {leg_d:.0f} x {LEG_H:.0f} mm ({W / 25.4:.1f} x {leg_d / 25.4:.1f} x "
               f"{LEG_H / 25.4:.1f} in): two walnut end posts, a walnut shelf holding {n} glass test tubes "
               f"(20 x 150 mm) and a front rail engraved \"{words}\". Slots together, no glue.")
    hw_cost = HW_FIXED + n * HW_COST_PER_TUBE
    prod = Product(
        slug, "Walnut Propagation Station", 59, "decor", summary, [legs, shelf, fascia], components=comps,
        camera="front_3q", stand="table", priority=1,
        hardware=[
            f"{n} x borosilicate glass test tube with rim, 20 x 150 mm (round bottom), catalog item",
            "4 x self-adhesive felt dots 8-10 mm",
            "1 x printed care card (water change, cuttings)",
        ],
        assembly=[
            "Peel any masking off the parts. The engraved rail faces you; the two end posts are identical.",
            "Push the shelf's two end tenons (the wide ones) and the rail's two end tenons part-way into the "
            "mortises of ONE end post together: the shelf goes in the upper-back mortise, the rail in the "
            "narrow front mortise, engraved face outward.",
            "Fit the second end post onto the other ends in the same way, then press both posts home until the "
            "tenons sit flush with the outer faces. It is a snug fit and needs no glue.",
            "Stick a felt dot under each corner of the two posts.",
            f"Drop the {n} test tubes into the shelf holes (the rim rests on the shelf), fill them two-thirds "
            "with water and add your cuttings. Change the water every 1-2 weeks.",
        ],
        sample_text=words,
        personalization="Rail words (WORDS, up to ~14 characters at full size; e.g. a name or 'GROW SLOW'). "
                        "N_TUBES = number of tubes (1-6).",
        process_notes=PROCESS_NOTES,
    )
    prod._hw_cost = hw_cost
    prod._max_mm = W
    return prod


@product
def propagation_station():
    return build_product()
