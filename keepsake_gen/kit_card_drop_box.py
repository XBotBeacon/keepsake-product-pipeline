"""Bulk wedding kit 128: card drop box - a walnut box with a card slot in a lift-off lid, engraved "CARDS" and the
couple's initials on the front.

Concept: 09_Ideabook/concepts/round12/128-guest-drop-box.png (round12/PROMPT.md concept 128).

Parts (walnut ply 3.2 mm shows; Baltic birch 3 mm for the hidden bottom and lid locators):
  front, back   240 x 145 mm walnut; the front is engraved "CARDS" + initials on its outside (top) face
  side (2)      158.6 x 145 mm walnut, glued between front and back
  bottom        233.6 x 158.6 mm birch, glued inside the four walls (squares the box)
  lid           240 x 165 mm walnut with a 150 x 9 mm card slot; lifts off to empty the box
  lid_locator(2) 120 x 12 mm birch strips glued under the lid; they drop just inside the front and back walls
The four walls are cut as ONE common-line sheet (2 x 2 grid, shared edges): `walls_common_line.svg/.dxf`.
Parameters: WORD ("CARDS"), INITIALS ("S & J").
"""
import os

from shapely import affinity
from shapely.ops import unary_union

import geom as G
import r12_wedding as R
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "card-drop-box"
WORD = "CARDS"
INITIALS = "S & J"
FONT = "serif"                   # geom.FONTS key (Georgia, the concept's classic serif)

W, D, H = 240.0, 165.0, 145.0    # outside width, depth, wall height
SLOT_L, SLOT_W = 150.0, 9.0
LOC_L, LOC_W = 120.0, 12.0
t = T("walnut_3")
tb = T("birch_3")

PRICE_TIERS = [(1, 179.0), (10, 139.0), (25, 135.0), (50, 132.0), (100, 129.0)]


def front_engraving(word, initials):
    w = G.text(word.upper(), FONT, 26.0, 0, 0, "center", tracking=1.5)
    w, f1 = R.fit_w(w, W - 50.0)
    i = R.bold_text(initials.upper(), FONT, 12.0, 0, 0, "center", tracking=1.0)
    i, f2 = R.fit_w(i, 90.0)
    w = R.centre(w, W / 2, H * 0.56)
    i = R.centre(i, W / 2, H * 0.56 - 38.0)
    return unary_union([w, i]), min(f1, f2)


def wall_sheet_layout(front_eng):
    """2 x 2 common-line grid: [front | side] over [back | side]. Returns cells and total cut (mm)."""
    m = R.SHEET_MARGIN
    sw = D - 2 * t
    cells = [(m, m + H, W, H, None, affinity.translate(front_eng, m, m + H)),
             (m + W, m + H, sw, H, None, None),
             (m, m, W, H, None, None),
             (m + W, m, sw, H, None, None)]
    total = 3 * 2 * H + 3 * (W + sw)               # 3 vertical lines x 2 rows, 3 horizontal lines x full width
    return cells, total


def build(word=WORD, initials=INITIALS, slug=SLUG, write_sheet=True):
    sw = D - 2 * t
    eng, fit = front_engraving(word, initials)
    front = G.rect(W, H)
    if not eng.within(front.buffer(-10.0)):
        raise RuntimeError("engraving runs off the front")
    lid = G.rect(W, D).difference(G.rrect(SLOT_L, SLOT_W, SLOT_W / 2 - 0.01, W / 2 - SLOT_L / 2, D / 2 - SLOT_W / 2))
    bottom = G.rect(W - 2 * t, sw)
    loc = G.rect(LOC_L, LOC_W)

    up = lambda x, y_back, z=0.0: Pose((x, y_back, z), (90, 0, 0))
    side_pose = lambda x: Pose((x, -D / 2 + t, 0.0), (90, 0, 90))
    parts = [
        Part("front", "walnut_3", front, engrave=eng, poses=[up(-W / 2, -D / 2 + t)],
             note="Front wall, engraved on the outside (top) face. Cut in the common-line wall sheet."),
        Part("back", "walnut_3", G.rect(W, H), poses=[Pose((W / 2, D / 2 - t, 0.0), (90, 0, 180))],
             note="Back wall (plain)."),
        Part("side", "walnut_3", G.rect(sw, H), poses=[side_pose(-W / 2), side_pose(W / 2 - t)],
             note="Side walls (2), glued between the front and back."),
        Part("bottom", "birch_3", bottom, poses=[Pose((-W / 2 + t, -D / 2 + t, 0.0))],
             note="Hidden bottom, glued inside the walls flush with their lower edges."),
        Part("lid", "walnut_3", lid, poses=[Pose((-W / 2, -D / 2, H))],
             note="Lift-off lid with the card slot."),
        Part("lid_locator", "birch_3", loc,
             poses=[Pose((-LOC_L / 2, -D / 2 + t + 0.6, H - tb)), Pose((-LOC_L / 2, D / 2 - t - 0.6 - LOC_W, H - tb))],
             note="2 strips glued under the lid, just inside the front and back walls, so the lid cannot slide."),
    ]
    R.check_parts(parts)

    cells, wall_total = wall_sheet_layout(eng)
    wall_per_in = wall_total / 25.4
    sep = {"front": 2 * (W + H), "back": 2 * (W + H), "side": 2 * (sw + H)}
    sep_total = sep["front"] + sep["back"] + 2 * sep["side"]
    over = {k: v / sep_total * wall_total / 25.4 for k, v in sep.items()}      # share the saving pro rata
    if write_sheet:
        out = os.path.join(R.PROD, slug)
        os.makedirs(out, exist_ok=True)
        R.write_gang_sheet(os.path.join(out, f"{slug}__walls_common_line"), cells,
                           f"Card drop box - 4 walls - walnut ply 3.2 mm - common-line cut, engrave the front face")
    table, rows, worst = R.tier_table(Product(slug, "", 0, "", "", parts), PRICE_TIERS, units_in_model=1,
                                      hardware=0.60, pack_unit=7.0, cut_in_override=over, unit_word="box")

    summary = (f"Wedding card drop box, {W:.0f} W x {D:.0f} D x {H + t:.0f} mm H ({W / 25.4:.1f} x {D / 25.4:.1f} x "
               f"{(H + t) / 25.4:.1f} in). Walnut ply walls and lift-off lid with a {SLOT_L:.0f} mm card slot; the front "
               f"is engraved \"{word.upper()}\" and \"{initials.upper()}\". Butt-glued by the customer (7 parts).")
    hardware = ["Wood glue (Titebond II), about 20 ml, in a small bottle",
                "4 x clear 8 mm self-adhesive bumper dots for the underside"]
    asm = ["Lay out the parts: engraved front, plain back, 2 sides, the birch bottom, the lid with the slot and 2 small "
           "birch strips.",
           "Glue the two sides to the back: run a thin bead along each side's end and press it against the inside of "
           "the back, flush with its ends and lower edge. Then glue the front on the other ends of the sides, "
           "engraving facing out and right way up.",
           "Run glue along the lower inside edges and press the birch bottom up into the box until it is flush with "
           "the bottom edges. This squares the box. Wipe off squeeze-out with a damp cloth; leave 1 hour.",
           "Glue the 2 birch strips under the lid, centred, each about 1 mm in from where the front and back walls "
           "will sit (dry-fit the lid on the box first and pencil the wall lines). Let it set.",
           "Stick the bumper dots under the corners. Put the lid on: it drops in place and lifts off to take the cards out.",
           ]
    notes = (
        "PRICE: a guess (tier table below). Personalised walnut card boxes sell for about $60-150; $129-139 keeps 50% "
        "at COSTING.md rates. Rental companies and planners can buy the same box with only the initials changed "
        "(one engraved part). Material is the largest cost (about 2 sq ft of walnut ply per box), then cutting.\n\n"
        f"QUANTITY TIERS (per box):\n\n{table}\n\n"
        f"COMMON-LINE WALLS: `{slug}__walls_common_line.svg/.dxf` puts front, back and both sides on one 305 x 508 mm "
        f"sheet in a 2 x 2 grid that shares edges: {wall_per_in:.0f} in of cut instead of {sep_total / 25.4:.0f} in. "
        "Use that file for production; the single-part files are for reference and re-cuts. The lid, bottom and "
        "strips go on a second sheet (walnut lid; birch bottom + strips on a birch sheet).\n\n"
        "ENGRAVING: front (top/outside) face only. CARDS in `geom.FONTS['serif']` 26 mm caps (stems ~3.5 mm), "
        "initials 12 mm caps fattened toward the 2 mm rule.\n\n"
        "CONCEPT DIFFERENCES: smaller than the concept (it fits one 305 x 508 sheet for all four walls) and the lid "
        "is a flat lift-off panel without the concept's thick rim. Walls are 3.2 mm ply butt-joints; a 6.4 mm "
        "version looks closer to the concept's solid box but costs ~$30 more at these rates.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Set WORD / INITIALS, run the kit | Andrew | Two fields. Idea to remove it: the shared wedding order form. |\n"
        "| Cut + engrave (wall sheet, lid, birch parts) | Fabricator (Pololu) | Walnut 3.2 + birch 3 mm, masked, no "
        "sanding. |\n"
        "| Glue bottle + bumper dots | Hardware supplier / fabricator stock | |\n"
        "| Pack flat with a printed assembly card | Fabricator | |\n"
        "| Glue-up | Customer | About 20 minutes + 1 hour set. Option: the fabricator glues it for a fee (their call). |\n"
        "| First article | Andrew (once) | Check squareness with the inset bottom and the lid locators' fit. |\n"
    )
    if fit < 0.999:
        notes += f"\nNOTE: text shrunk to {fit:.0%} to fit.\n"
    prod = Product(slug, "Wedding Card Drop Box (walnut)", PRICE_TIERS[2][1], "wedding", summary, parts,
                   camera="front_3q", stand="table", priority=1, hardware=hardware, assembly=asm,
                   sample_text=f"{word.upper()} / {initials.upper()}",
                   personalization="WORD (default CARDS), INITIALS (e.g. S & J).", process_notes=notes)
    prod._margin = worst
    prod._tiers = rows
    return prod


@product
def card_drop_box():
    return build()
