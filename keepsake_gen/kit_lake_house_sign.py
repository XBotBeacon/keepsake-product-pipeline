"""Profit kit (round 13, #155): bought walnut plank sign, "THE LAKE HOUSE — EST. 2020" with crossed paddles.

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 155 (no concept picture yet; built from the text):
a bought walnut plank engraved "THE LAKE HOUSE — EST. 2020" with crossed paddles, on a cabin wall.

NO laser-cut parts. The sign is a BOUGHT solid walnut plank 16 x 5 x 3/4 in (the same blank as
coffee-bar-sign); the fabricator engraves the front face only:
  * a small pair of crossed canoe paddles (filled silhouettes, our own geometry), centred at the top,
  * NAME in bold serif caps,
  * the EST. line between two short 2 mm rules.
Round 13 rule: the three engraved blocks are kept compact and >= 6 mm apart, so they are billed as
three small boxes instead of one big one.
A sawtooth hanger (customer fits it with its 2 nails) hangs it.

Parameters: NAME, YEAR.
World: sign hanging on the wall plane y = PT, front face toward -Y, bottom edge at z = 0, mm.
"""
from shapely.ops import unary_union

import geom as G
import model
import r13_hobby as H
from builders import upright
from model import Part, Product
from products import product

SLUG = "lake-house-sign"
NAME = "THE LAKE HOUSE"
YEAR = "2020"

PW, PH, PT = 406.4, 127.0, 19.0          # 16 x 5 x 3/4 in bought plank
NAME_CAP = 14.0
EST_CAP = 8.0
PADDLE_L, PADDLE_W, PADDLE_ANG = 62.0, 11.0, 34.0
BLANK_COST = 15.00   # ESTIMATE (as coffee-bar-sign / LITE_VARIANTS.md): walnut plank 16 x 5 x 3/4 in, wholesale
HW_COST = 0.50       # ESTIMATE: sawtooth hanger + 2 nails + care card
PRICE = 69
model.MATERIALS.setdefault("walnut_plank_16x5_blank", dict(
    t=PT, label="Solid walnut plank 16 x 5 x 3/4 in, eased edges (bought blank; front face engraved only)",
    render="walnut", laser=False))


def engrave(name=NAME, year=YEAR):
    cx = PW / 2
    top = PH - 11.0
    pad = H.crossed(H.canoe_paddle(PADDLE_L, PADDLE_W, grip_w=PADDLE_W * 0.8), PADDLE_ANG, cx, 0, blades_up=True)
    pad = G.fit_block_center(pad, cx, top - (pad.bounds[3] - pad.bounds[1]) / 2)
    y_name = pad.bounds[1] - 9.0 - NAME_CAP
    name_g = G.text(name, H.FONT_HEAD, NAME_CAP, cx, y_name, "center", 0.6, max_w=PW - 90)
    y_est = y_name - 10.0 - EST_CAP
    est = G.text(f"EST. {year}", H.FONT_HEAD, EST_CAP, cx, y_est, "center", 1.4)
    ew = est.bounds[2] - est.bounds[0]
    rules = [H.rule(cx - ew / 2 - 3.5 - 22, cx - ew / 2 - 3.5, y_est + EST_CAP / 2),
             H.rule(cx + ew / 2 + 3.5, cx + ew / 2 + 3.5 + 22, y_est + EST_CAP / 2)]
    return unary_union([pad, name_g, est] + rules)


TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Planks | Blank supplier (wholesale), shipped to the engraver in cases | Same plank as coffee-bar-sign |
| Engrave the front face, pack with the hanger bag, ship | Fabricator or trophy shop (must accept customer-supplied blanks) | |
| Sawtooth hanger | Hardware supplier, drop-shipped to the fabricator | |
| Per-order NAME / YEAR into the SVG | Andrew | The default needs no step; a web order form that re-runs `python run_kits.py lake-house-sign` removes it |
| Nail the hanger on the back, hang | Customer (2 minutes) | |
"""


@product
def lake_house_sign(name=NAME, year=YEAR):
    plank = Part("walnut_plank", "walnut_plank_16x5_blank", G.rrect(PW, PH, 6.0), engrave=engrave(name, year),
                 cut=False, poses=[upright(-PW / 2, PT, 0.0)],
                 note="BOUGHT walnut plank 16 x 5 x 3/4 in: engrave the front face only (green outline = the plank, "
                      "for alignment). Grain runs along the length.")
    summary = (f"Lake-house sign, {PW:.0f} x {PH:.0f} x {PT:.0f} mm (16 x 5 x 3/4 in): a bought solid walnut plank "
               f"engraved with crossed canoe paddles, \"{name}\" and \"EST. {year}\".")
    prod = Product(
        SLUG, "Lake House Sign", PRICE, "decor", summary, [plank],
        components=[H.sawtooth(0.0, PT, PH - 14.0)],
        camera="wall", stand="wall", priority=1,
        hardware=["1 x solid walnut plank 16 x 5 x 3/4 in (bought blank), engraved",
                  "1 x sawtooth picture hanger 40 mm with 2 nails"],
        assembly=[
            "Lay the sign face down on a towel. Centre the sawtooth hanger on the back, 15 mm below the top edge, "
            "and tap in its two nails.",
            "Hang it on a nail or picture hook. Indoors or a covered porch only; wipe with a dry cloth.",
        ],
        sample_text=f"{name} / EST. {year}",
        personalization="NAME (one line, up to ~16 characters, e.g. THE LAKE HOUSE, THE MILLERS' CABIN) and YEAR.",
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"walnut_plank_16x5_blank": BLANK_COST}
    prod._max_mm = PW
    cost, m10, _ = H.retail_notes(prod, PRICE, hw_note="(sawtooth hanger) ",
                                  box_note="kit box + printed card $4.00")
    prod.process_notes = (
        f"Profit-designed round 13 kit. Price ${PRICE} is a guess (personalised lake-house / cabin wood signs on "
        f"Etsy run ~$40-90; a solid walnut 16 in plank sits in the upper half). Built from the written concept "
        f"(no concept picture this round).\n\n"
        f"No laser cutting: a bought walnut plank engraved on the front face only. Engraving is three compact "
        f"blocks (crossed paddles {PADDLE_L:.0f} mm long, NAME {NAME_CAP:.0f} mm caps, EST line {EST_CAP:.0f} mm caps), "
        f"{H.eng_lines(prod)} billed. Headline: {H.headline(prod, PRICE)}.\n\n{cost}\n{TOUCH}")
    return prod
