"""Profit kit (round 9, #85): bought pine wine box with a laser-engraved walnut sliding lid.

Concept: 09_Ideabook/concepts/round9/85-wine-box-lid.png (round9/PROMPT.md concept 85).

  box   BOUGHT unfinished pine single-bottle wine box with a sliding lid (Component). Its own pine lid is
        set aside (or kept as a spare).
  lid   ONE laser part: walnut 6.4 panel cut to slide in the box's lid grooves, engraved on the top face with
        a fine inset border, LINE1, a short rule and LINE2.

LINE1 / LINE2 are the parameters. Measure the supplier's lid and set LID_L / LID_W (+ re-run) before the
first order: the lid must slide in the grooves.
World: box centred on the origin, long axis along X, bottom at z = 0, mm.
"""
from shapely.ops import unary_union

import geom as G
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "wine-box-lid"
LINE1 = "OPEN ON OUR 5TH ANNIVERSARY"
LINE2 = "J & M"

BOX_L, BOX_W, BOX_H = 356.0, 102.0, 102.0     # bought box outside, 14 x 4 x 4 in
WALL = 9.0                                    # pine wall thickness
GROOVE = 5.0                                  # lid groove depth in each long wall
LID_L, LID_W, LID_R = 346.0, BOX_W - 2 * WALL + 2 * GROOVE, 1.0   # 346 x 94 mm
LID_OPEN = 95.0                               # how far the lid is slid open in the render
HW_COST = 7.30   # ESTIMATE: unfinished pine 1-bottle wine box with slide lid $7.00 (wholesale, case qty), bag $0.30
tL = T("walnut_6")


def lid_engrave(line1=LINE1, line2=LINE2):
    cx, cy = LID_L / 2, LID_W / 2
    border = G.border_line(LID_L, LID_W, 10.0, 0.3)           # fine line: engraving is billed by area
    t1 = G.text(line1, "serif_book", 5.2, cx, cy + 5.0, "center", 0.9, max_w=LID_L - 60)
    rule = G.line_rect(cx - 12, cy - 3.0, cx + 12, cy - 3.0, 0.5)
    t2 = G.text(line2, "serif_book", 6.5, cx, cy - 15.0, "center", 0.6, max_w=LID_L - 60)
    return unary_union([border, t1, rule, t2])


@product
def wine_box_lid(line1=LINE1, line2=LINE2):
    x0, y0 = -BOX_L / 2, -BOX_W / 2
    z_lid = BOX_H - 4.0 - tL                       # lid sits in grooves 4 mm below the wall tops
    lid = Part("lid_panel", "walnut_6", G.rrect(LID_L, LID_W, LID_R), engrave=lid_engrave(line1, line2),
               poses=[Pose((x0 + WALL - GROOVE + LID_OPEN, y0 + WALL - GROOVE, z_lid))],
               note="Sliding lid. The long edges run in the box's grooves; sand the edges lightly only if it is "
                    "tight in a particular box. Engraved on the top face.")
    floor = 9.0
    comps = [
        Component("pine_box_bottom", "box", (BOX_L, BOX_W, floor), "pine", [Pose((x0, y0, 0))]),
        Component("pine_box_side", "box", (BOX_L, WALL, BOX_H - floor), "pine",
                  [Pose((x0, y0, floor)), Pose((x0, -y0 - WALL, floor))]),
        Component("pine_box_end_closed", "box", (WALL, BOX_W - 2 * WALL, BOX_H - floor), "pine",
                  [Pose((x0, y0 + WALL, floor))]),
        Component("pine_box_end_lid_side", "box", (WALL, BOX_W - 2 * WALL, z_lid - floor), "pine",
                  [Pose((-x0 - WALL, y0 + WALL, floor))]),
        Component("wine_bottle", "bottle", (37.0, 300.0), "bottle_glass",
                  [Pose((-x0 - WALL - 6.0, 0.0, floor + 37.0), (0, -90, 0))]),
    ]
    summary = (f"Wine anniversary box, {BOX_L:.0f} x {BOX_W:.0f} x {BOX_H:.0f} mm ({BOX_L / 25.4:.0f} x "
               f"{BOX_W / 25.4:.0f} x {BOX_H / 25.4:.0f} in): a bought pine single-bottle box with a walnut 6.4 mm "
               f"sliding lid ({LID_L:.0f} x {LID_W:.0f} mm) engraved \"{line1}\" / \"{line2}\" inside a fine border.")
    prod = Product(
        SLUG, "Anniversary Wine Box (walnut lid)", 65, "gift", summary, [lid], components=comps,
        camera="top_3q", priority=1,
        hardware=[
            f"1 x unfinished pine single-bottle wine box with sliding lid, about {BOX_L / 25.4:.0f} x "
            f"{BOX_W / 25.4:.0f} x {BOX_H / 25.4:.0f} in, 1/4 in lid grooves (wholesale craft blank; its pine "
            "lid is not used)",
        ],
        assembly=[
            "Slide the box's plain pine lid out and set it aside.",
            "Put the bottle in, then slide the engraved walnut lid into the grooves, text side up, until it "
            "closes against the far end.",
        ],
        sample_text=f"{line1} / {line2}",
        personalization="LINE1 (message, up to ~32 characters) and LINE2 (initials or names, up to ~20 "
                        "characters). Longer lines shrink to fit.",
        process_notes=(
            "Profit-designed round 9 kit. Price $65 is a guess (engraved wine boxes with a hardwood lid retail ~$40-75).\n\n"
            "Cost (ESTIMATE, COSTING.md method, batch of 10): laser $17.00 + pine box $7.30 + box $4 + card fee $2.19 = $30.49 per kit, 53% margin at $65 (qty 1: $38.48, 41%).  ONE laser "
            "part (about 35 in of cut), engraved on the top face only; the box is a bought blank.\n\n"
            "FIT: wholesale pine boxes vary. Before the first order, measure the supplier's own lid (length, "
            "width, thickness) and set LID_L / LID_W in this module; 1/4 in walnut ply suits boxes with 1/4 in "
            "grooves. Order one box and one lid as a test.\n\n"
            "## Fulfilment / touch points\n\n"
            "| Step | Who | Notes |\n|---|---|---|\n"
            "| Cut and engrave the walnut lid | Fabricator (e.g. Pololu) | No finish by us |\n"
            "| Pine wine boxes | Hardware supplier (craft-blank wholesaler) | Drop-ship to the fabricator, who "
            "packs the lid with the box and ships; or ship the box direct and the lid in a flat mailer |\n"
            "| Swap the lid, add the wine | Customer | 1 minute; we never ship wine |\n"
            "| Per-order text into the SVG | Andrew | A web form that fills LINE1 / LINE2 and re-runs "
            "`python run_kits.py wine-box-lid` removes it |\n"),
    )
    prod._hw_cost = HW_COST
    prod._max_mm = BOX_L
    return prod
