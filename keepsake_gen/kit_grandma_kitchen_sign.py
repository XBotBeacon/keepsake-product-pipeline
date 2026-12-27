"""Profit kit (round 13, #150): bought maple plank engraved "GRANDMA'S KITCHEN — LOVE IS THE SECRET INGREDIENT"
with a small whisk.

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 150 (no concept picture yet; built from the text).

NO laser-cut parts. The sign is a BOUGHT solid hard-maple plank 16 x 5 x 3/4 in with eased edges; the engraver
engraves the front face only: the title in bold serif, a divider made of two short bars and a small whisk (our own
geometry, 2 mm strokes) standing in for the dash, and the tagline in bold sans. A sawtooth hanger hangs it.

Parameters: TITLE, TAGLINE.
World: sign hanging on the wall plane y = PT, front face toward -Y, bottom edge at z = 0, mm.
"""
from shapely.ops import unary_union

import geom as G
import model
import r13_home as H
from builders import upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "grandma-kitchen-sign"
TITLE = "GRANDMA'S KITCHEN"
TAGLINE = "LOVE IS THE SECRET INGREDIENT"

PW, PH, PT = 406.4, 127.0, 19.0          # 16 x 5 x 3/4 in bought plank
PRICE = 55
BLANK_COST = 12.00   # ESTIMATE: solid hard-maple plank 16 x 5 x 3/4 in, eased edges, wholesale case
HW_COST = 0.50       # ESTIMATE: sawtooth hanger + 2 nails + care card
model.MATERIALS.setdefault("maple_plank_16x5_blank", dict(
    t=PT, label="Solid hard-maple plank 16 x 5 x 3/4 in, eased edges (bought blank; front face engraved only)",
    render="maple", laser=False))


def engrave(title=TITLE, tagline=TAGLINE):
    cx = PW / 2
    t1, _ = H.bold_text(title, "serif_bold", 10.0, cx, 74.0, max_w=PW - 130)
    t2, _ = H.bold_text(tagline, "sans_bold", 6.0, cx, 33.0, max_w=PW - 170)
    wy = 55.0
    wk = H.whisk(cx, wy, 40.0, 0.0)
    return unary_union([t1, t2, wk])


NOTES_HEAD = """Profit-designed round 13 kit. No laser cutting: a bought hard-maple plank (16 x 5 x 3/4 in), engraved on the
front face only. Hard maple engraves to a dark, high-contrast brown, so the text reads across a kitchen.

**Bought blank:** solid hard-maple plank 16 x 5 x 3/4 in (406 x 127 x 19 mm), sanded, eased or rounded edges, no
finish (a standard sign/engraving blank; the same size as coffee-bar-sign's walnut plank).

**Engraving (bold, compact, round 13 rule):** title 10 mm caps bold serif (~180 x 11 mm), tagline 6 mm caps bold sans
thickened to 2 mm strokes (~146 x 7 mm), and a 40 mm whisk drawn with 2 mm wires between them. Three small blocks
(about 8 sq in billed) instead of one big panel; the plank's grain fills the rest.

**Differences from the concept:** the whisk sits between the two phrases in place of the dash, so the title and
the tagline are on separate lines. Wording is otherwise exact. A first version with 12 mm caps and two divider bars
came to 11 sq in of engraving and 40% margin at $49, so the text was made smaller and the bars dropped.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Maple planks | Blank supplier (wholesale), shipped to the engraver in cases | |
| Engrave the front face, pack with the hanger bag, ship | Trophy shop or fabricator that accepts customer-supplied blanks | Raw maple, no finish |
| Sawtooth hanger + nails | Hardware supplier, drop-shipped to the engraver | |
| Per-order wording (e.g. NANA'S KITCHEN) into the SVG | Andrew | The default wording needs no step; a web form that writes TITLE/TAGLINE and re-runs `python run_kits.py grandma-kitchen-sign` removes it |
| Nail the hanger on the back, hang | Customer (2 minutes) | |
"""


@product
def grandma_kitchen_sign(title=TITLE, tagline=TAGLINE):
    plank = Part("maple_plank", "maple_plank_16x5_blank", G.rrect(PW, PH, 6.0), engrave=engrave(title, tagline),
                 cut=False, poses=[upright(-PW / 2, PT, 0.0)],
                 note="BOUGHT maple plank 16 x 5 x 3/4 in: engrave the front face only (green outline = the plank, "
                      "for alignment). Grain runs along the length.")
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brass", [Pose((-20.0, PT, PH - 22.0))])]
    summary = (f"Kitchen sign, {PW:.0f} x {PH:.0f} x {PT:.0f} mm (16 x 5 x 3/4 in): a bought solid maple plank engraved "
               f"\"{title}\", a whisk divider and \"{tagline}\".")
    prod = Product(
        SLUG, "Grandma's Kitchen Sign", PRICE, "decor", summary, [plank], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=["1 x solid hard-maple plank 16 x 5 x 3/4 in (bought blank), engraved",
                  "1 x sawtooth picture hanger 40 mm with 2 nails"],
        assembly=[
            "Lay the sign face down on a towel. Centre the sawtooth hanger on the back, 20 mm below the top edge, "
            "and tap in its two nails.",
            "Hang it on a nail or picture hook, away from the stove's direct steam. Wipe with a dry cloth only.",
        ],
        sample_text=f"{title} — {tagline}",
        personalization="TITLE (up to ~18 characters: GRANDMA'S, NANA'S, MOM'S KITCHEN ...) and TAGLINE (up to ~30 "
                        "characters). Longer text shrinks to fit.",
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"maple_plank_16x5_blank": BLANK_COST}
    prod._max_mm = PW
    notes, _, _ = H.profit_notes(prod, PRICE, "engraved solid-wood kitchen signs for grandma sell for about $30-60 on "
                                 "Etsy; solid maple sits at the upper half", hw_note="(sawtooth hanger, card) ")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod
