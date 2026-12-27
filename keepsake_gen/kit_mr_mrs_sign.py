"""Bulk wedding kit 127: "MR & MRS" sign - a walnut panel engraved MR & MRS, standing in a slotted walnut base.

Concept: 09_Ideabook/concepts/round12/127-cake-stand-sign.png (round12/PROMPT.md concept 127).

Parts (both walnut ply 6.4 mm, one material):
  panel  204 x 64 mm visible face + 2 tabs underneath, "MR & MRS" fill-engraved on the front (top) face.
  base   214 x 36 mm flat plate with 2 slots; the panel tabs drop through it flush with its underside.
Friction fit, no glue: the customer can take it apart to store it. The text is fixed (no personalisation), so it
is a stock item: cut in batches of 10-100 for shops, planners and rental companies.
"""
from shapely.ops import unary_union

import geom as G
import r12_wedding as R
from builders import T
from model import SLOT_CLEARANCE, Part, Pose, Product
from products import product

SLUG = "mr-mrs-sign"
TEXT = "MR & MRS"
FONT = "serif"                   # geom.FONTS key (Georgia, the concept's classic serif)

PANEL_W, PANEL_H = 204.0, 64.0
TAB_W, TAB_X = 26.0, 60.0        # tab width; tab centres at +/- TAB_X from the middle
BASE_W, BASE_D = 214.0, 36.0
CAP = 23.0
t6 = T("walnut_6")
SW = t6 + SLOT_CLEARANCE

PRICE_TIERS = [(1, 89.0), (10, 57.0), (25, 56.0), (50, 55.0), (100, 55.0)]


def engraving(text):
    g = G.text(text, FONT, CAP, 0, 0, "center", tracking=1.0)
    g, fit = R.fit_w(g, PANEL_W - 28.0)
    return R.centre(g, PANEL_W / 2, t6 + PANEL_H / 2), fit


def build(text=TEXT, slug=SLUG):
    # panel: local y = 0 at the tab bottoms (flush with the base underside); face starts at y = t6
    body = G.rect(PANEL_W, PANEL_H, 0.0, t6)
    tabs = [G.rect(TAB_W, t6 + 0.5, PANEL_W / 2 + s * TAB_X - TAB_W / 2, 0.0) for s in (-1, 1)]
    panel = unary_union([body] + tabs)
    eng, fit = engraving(text)
    if not eng.within(body.buffer(-8.0)):
        raise RuntimeError("text runs off the panel")
    slots = unary_union([G.rect(TAB_W + SLOT_CLEARANCE, SW, BASE_W / 2 + s * TAB_X - (TAB_W + SLOT_CLEARANCE) / 2,
                                BASE_D / 2 - SW / 2) for s in (-1, 1)])
    base = G.rrect(BASE_W, BASE_D, 3.0).difference(slots)
    parts = [
        Part("panel", "walnut_6", panel, engrave=eng,
             poses=[Pose((-PANEL_W / 2, t6 / 2, 0.0), (90, 0, 0))],
             note="Walnut sign panel, MR & MRS engraved on the front (top) face; 2 tabs drop into the base."),
        Part("base", "walnut_6", base, poses=[Pose((-BASE_W / 2, -BASE_D / 2, 0.0))],
             note="Flat walnut base plate with 2 slots for the panel tabs."),
    ]
    R.check_parts(parts)
    table, rows, worst = R.tier_table(Product(slug, "", 0, "", "", parts), PRICE_TIERS, units_in_model=1,
                                      hardware=0.10, pack_unit=4.0, unit_word="sign")
    H = t6 + PANEL_H
    summary = (f"\"MR & MRS\" table sign for the cake or sweetheart table, {BASE_W:.0f} W x {BASE_D:.0f} D x {H:.0f} mm "
               f"H ({BASE_W / 25.4:.1f} x {BASE_D / 25.4:.1f} x {H / 25.4:.1f} in). Walnut ply 6.4 mm panel with "
               f"{CAP:.0f} mm serif capitals engraved, standing in a slotted walnut base. 2 parts, no glue.")
    hardware = ["4 x clear 8 mm self-adhesive bumper dots for the base underside (protects linens; ~$0.10)"]
    asm = ["Push the two tabs under the sign panel down into the two slots of the base, engraved side facing out, "
           "until the tab ends are flush with the underside. Snug fit; no glue.",
           "Stick the 4 clear bumper dots under the base corners.",
           "Set it in front of the cake. To store, pull the panel straight up out of the base."]
    notes = (
        "PRICE: a guess (tier table below). Walnut MR & MRS signs sell for about $25-60; $55-57 in quantity is what "
        "keeps 50% at COSTING.md rates, so this sits at the top of the market. The engraved capitals are ~7 sq in "
        "($7, billed on each word's box) and the 6.4 mm cut ~$12. Cheaper options if the Pololu quote is high: a "
        "3.2 mm walnut panel in the same base saves ~$2.50 (adds a second material to the Pololu order), and 20 mm "
        "capitals save ~$1.70.\n\n"
        f"QUANTITY TIERS (per sign):\n\n{table}\n\n"
        "BULK: no personalisation, so it is a stock SKU. Nest 5 panels + 5 bases per 305 x 508 mm walnut 6.4 sheet "
        "(panel 204 x 70, base 214 x 36); one Pololu job file per 5 kits.\n\n"
        "ENGRAVING: front (top) face only. `geom.FONTS['serif']` at 23 mm caps: stems are about 3 mm, well over the "
        "2 mm rule. The '&' is the font's ampersand (text, not an icon).\n\n"
        "CONCEPT DIFFERENCES: none of substance. The concept's base is a full-length plate; ours uses two short slots "
        "so the base stays one strong piece.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut + engrave panel and base | Fabricator (Pololu) | Walnut ply 6.4 mm, transfer-tape mask, comes off "
        "finished. Stock SKU: cut 10-50 at a time. |\n"
        "| Bumper dots | Hardware supplier / fabricator stock | Standard 3M-type clear bumpers. |\n"
        "| Pack: flat in a kit box with the dots | Fabricator | |\n"
        "| Assembly (push the tabs into the base) | Customer | 10 seconds. |\n"
        "| First article | Andrew (once) | Check the tab fit in real 6.4 mm stock (sheets run thin). After that: none. |\n"
    )
    prod = Product(slug, "MR & MRS Sign (walnut)", PRICE_TIERS[2][1], "wedding", summary, parts,
                   camera="front_3q", stand="table", priority=1, hardware=hardware, assembly=asm,
                   sample_text=text, personalization="None (stock item). Optional: swap TEXT for MR & MR / MRS & MRS.",
                   process_notes=notes)
    prod._margin = worst
    prod._tiers = rows
    return prod


@product
def mr_mrs_sign():
    return build()
