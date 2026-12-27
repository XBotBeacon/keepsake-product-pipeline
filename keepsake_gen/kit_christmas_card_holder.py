"""Round 14 profit kit #165: walnut Christmas card holder with 3 cut slots, a cut-out pine tree on the
front panel and a small engraved "SEASON'S GREETINGS".

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 165: a walnut card holder with 3 cut slots, a
cut-out pine tree on the front panel and a small engraved "SEASON'S GREETINGS", holding cards.

Parts (3 pieces, one material, no glue, no hardware but felt dots):
  front  walnut 3.2, upright: a pine tree CUT OUT of the middle (three tiers, trunk, star) and
         "SEASON'S GREETINGS" engraved under it (6 mm caps bold sans, one small box). Two slots up from the
         bottom take the side rails.
  rail   walnut 3.2, x2: stepped side rails running front to back, rising in three steps toward the back. Each
         step has one CUT card slot down from its top (the 3 slots of the concept); the cards stand across the
         two rails, in three tiers. A slot down from the top at the front end cross-laps onto the front panel.
World: the holder on a sideboard with three cards standing in it, front toward -Y, mm.
"""
from shapely import affinity
from shapely.ops import unary_union

import geom as G
import r14_xmas as X
from builders import T, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "christmas-card-holder"
MAT = "walnut_3"
t = T(MAT)
PRICE = 49.0
HW_COST = 0.15          # ESTIMATE: 4 felt dots
FW, FH = 160.0, 118.0   # front panel
TREE_DY = 23.5          # tree raised above the text line
RAIL_X = 42.0           # rails at x = +/- RAIL_X (inner span 80.8 mm: smallest card 3.5 in = 89 mm)
STEP_L, STEPS = (34.0, 34.0, 36.0), (30.0, 54.0, 78.0)   # rail step lengths (front to back) and heights
LAP_X = 6.0             # front panel sits LAP_X from the rail's front end
CARD_SLOT = 2.6         # card slot width (cards and folded cards up to ~2 mm)
CARD_DEPTH = 20.0       # card slot depth
LAP = 15.0              # panel slot up from the bottom; the rail's lap slot is STEPS[0] - LAP deep


def tree():
    """Pine tree hole: three stacked tiers with drooping points, a trunk and a five-point star on top."""
    tiers = []
    for i, (w, y0, h) in enumerate(((50.0, 26.0, 22.0), (40.0, 41.0, 20.0), (29.0, 55.0, 18.0))):
        tiers.append(X.poly([(-w / 2, y0), (-w / 2 + 5, y0 + 2.5), (0, y0 + h), (w / 2 - 5, y0 + 2.5), (w / 2, y0),
                             (0, y0 - 1.5)], 1))
    trunk = G.rect(8.0, 7.0, -4.0, 20.5)
    star = G.star(0, 79.5, 7.0, 3.0)
    g = unary_union(tiers + [trunk])
    return unary_union([g, star.buffer(0.3)]), g


def front_shape():
    panel = G.rrect(FW, FH, 6.0, -FW / 2, 0.0)
    t_hole, _ = tree()
    hole = affinity.translate(X.smooth_join(t_hole, 0.6), 0, TREE_DY)
    slots = unary_union([G.rect(t + SLOT_CLEARANCE, LAP + 1.0, s * RAIL_X - (t + SLOT_CLEARANCE) / 2, -1.0) for s in (-1, 1)])
    return panel.difference(hole).difference(slots)


def front_engrave():
    return X.XA.bold_text("SEASON'S GREETINGS", X.FONT_HEAD, 6.0, 0.0, 34.0, "center", 0.3, max_w=FW - 22)


def rail_shape():
    """Side rail profile in (depth, height): x = 0 at the front end."""
    pts, x = [(0.0, 0.0)], 0.0
    for L_, h in zip(STEP_L, STEPS):
        pts += [(x, h), (x + L_, h)]
        x += L_
    pts += [(x, 0.0)]
    g = X.XA.poly(pts)
    g = X.smooth_join(g.buffer(-2.0, join_style="round").buffer(2.0, join_style="round"), 1.0)
    cuts = [G.rect(t + SLOT_CLEARANCE, STEPS[0] - LAP + 1.0, LAP_X - (t + SLOT_CLEARANCE) / 2, LAP)]
    x = 0.0
    for L_, h in zip(STEP_L, STEPS):
        cx = x + L_ * 0.62
        cuts.append(G.rect(CARD_SLOT, CARD_DEPTH + 1.0, cx - CARD_SLOT / 2, h - CARD_DEPTH))
        x += L_
    return g.difference(unary_union(cuts))


def card_slot_x():
    xs, x = [], 0.0
    for L_ in STEP_L:
        xs.append(x + L_ * 0.62)
        x += L_
    return xs


@product
def christmas_card_holder():
    front = front_shape()
    rail = rail_shape()
    fb = front.bounds
    depth = sum(STEP_L)
    y_front = -depth / 2 + LAP_X                    # front panel mid-plane (world y)
    p_front = Part("front", MAT, affinity.translate(front, -fb[0], 0), engrave=affinity.translate(front_engrave(), -fb[0], 0),
                   poses=[upright(fb[0], y_front + t / 2, 0.0)],
                   note="Walnut 3.2 front panel: cut-out pine tree + 2 slots up from the bottom; SEASON'S GREETINGS "
                        "engraved (front face).")
    # rails run front to back in the YZ plane (local x -> world +y), thickness centred on x = +/- RAIL_X
    p_rail = Part("rail", MAT, rail, poses=[Pose((s * RAIL_X - t / 2, -depth / 2, 0.0), (90, 0, 90)) for s in (-1, 1)],
                  note="Walnut 3.2 stepped side rail, 2 per kit: 3 card slots (one per step) + a lap slot at the front.")
    # three cards standing across the rails, one per slot (render props)
    import math
    cards = []
    lean = math.tan(math.radians(4.0))
    sizes = [(102.0, 152.0, "ivory_photo", -4.0), (127.0, 178.0, "burgundy_photo", 3.0), (127.0, 178.0, "paper", 9.0)]
    for i, (xs, h) in enumerate(zip(card_slot_x(), STEPS)):
        w, ht, mat, dx = sizes[i]
        z0 = h - CARD_DEPTH
        cards.append(Component(f"card_{i + 1}", "box", (w, 0.8, ht), mat,
                               [Pose((-w / 2 + dx, -depth / 2 + xs - 0.4, z0), (-4, 0, 0))]))
    # a printed tree on the front card (render prop): sits on the card face at its height
    z_art = STEPS[0] - CARD_DEPTH + 62.0
    y_art = -depth / 2 + card_slot_x()[0] - 0.4 + (z_art - (STEPS[0] - CARD_DEPTH)) * lean - 0.5
    cards.append(Component("card_1_art", "box", (44.0, 0.4, 58.0), "forest_photo",
                           [Pose((-26.0, y_art, z_art), (-4, 0, 0))]))
    comps = cards + [
        Component("sideboard", "box", (360.0, 220.0, 20.0), "oak_photo", [Pose((-180.0, -110.0, -20.0))]),
        Component("felt_dot", "cyl", (4.0, 0.3), "rubber",
                  [Pose((s * RAIL_X, y, -0.3)) for s in (-1, 1) for y in (-depth / 2 + 10, depth / 2 - 10)]),
    ]
    H = max(FH, max(STEPS))
    prod = Product(
        SLUG, "Christmas Card Holder", PRICE, "christmas",
        f"Card holder, {FW:.0f} W x {depth:.0f} D x {H:.0f} mm H ({FW / 25.4:.1f} x {depth / 25.4:.1f} x {H / 25.4:.1f} in): "
        "walnut 3.2 mm front panel with a cut-out pine tree and engraved \"SEASON'S GREETINGS\", on two stepped rails "
        "with 3 cut card slots (three tiers of cards). 3 pieces, slot together, no glue.",
        [p_front, p_rail], components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["4 x self-adhesive felt dots 8 mm (under the rails)"],
        assembly=["Stick two felt dots under each rail, near its ends.",
                  "Hold the front panel upright (engraving toward you). Push each rail's front slot (the short slot at "
                  "the low end) DOWN onto one of the panel's bottom slots, so the rail runs straight back with its steps "
                  "rising away from you. The bottom edges finish level.",
                  "Stand cards across the two rails, one in each of the three slots: the smallest card in front.",
                  "To store, lift the rails off and keep the three pieces flat."],
        sample_text="SEASON'S GREETINGS", personalization="None (stock item). Optional: a family name instead of "
                                                          "SEASON'S GREETINGS.",
    )
    prod._hw_cost = HW_COST
    return X.finish(prod, PRICE, HEAD, TOUCH, box=4.0,
                    market="wooden Christmas card holders sell for about $28-60 on Etsy",
                    hw_note="(felt dots) ")


HEAD = """Round 14 profit kit. Concept text: "a walnut card holder with 3 cut slots, a cut-out pine tree on the front panel and a small engraved SEASON'S GREETINGS, holding cards". No concept picture yet; built from the text.

Design: three walnut 3.2 mm pieces that cross-lap together (no glue): the front panel with the tree CUT out (so the tree reads from the cut, with no engraved art) and one small engraved line (placed above the rails' low front step, so the rail ends never cross it), and two stepped rails. The 3 cut slots are in the rails, one per step (2.6 mm wide, 20 mm deep): a card stands across both rails in each slot, giving three rising tiers. The rails are 80.8 mm apart inside, so any card 3.5 in (89 mm) wide or more spans them.

Test cut: check the card slots hold a folded card upright (if cards lean too far, narrow CARD_SLOT to 2.0 mm) and the lap slots fit the 3.2 mm walnut snugly."""

TOUCH = [
    ("Cut + engrave the 3 walnut pieces, bag with felt dots, box with a card", "Fabricator (Pololu)",
     "One material, no finish; ~3 kits per 12 x 20 in walnut 3.2 sheet."),
    ("Felt dots", "Hardware supplier / fabricator stock", "Standard 8 mm dots"),
    ("Slot together", "Customer", "1 minute, no tools, no glue"),
    ("First article", "Andrew (once)", "Card-slot width and lap fit; then nothing per order (stock item)."),
]
