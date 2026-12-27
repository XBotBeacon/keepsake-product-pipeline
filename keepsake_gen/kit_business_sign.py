"""Profit kit (round 9, #87): single-layer walnut business sign with a botanical line drawing (B2B).
REBUILD 2026-10-29 (audit: "generic 6-petal clip-art flowers on two wiry sprigs"). Old module:
_replaced/kit_business_sign_pre_rebuild.py.

Concept: 09_Ideabook/concepts/round9/87-business-sign.png (round9/PROMPT.md concept 87).

ONE laser part: a walnut 6.4 panel 480 x 250 mm (Ponoko: fits its 295 x 508 mm walnut limit), engraved on
the front with a traced botanical spray (Codex line drawing art/business-sign/floral.png -> trace_art.py:
two open peony/anemone flowers, side buds, berry sprigs, long leafy sprays, bold ~2 mm lines), the
business name and an EST. line. Hangs on two bought D-ring hangers on the back.

NAME / SUBLINE are the parameters (SEED is kept for call compatibility; unused).
World: wall plane y = 0, sign front toward -Y, bottom edge at z = 0, mm.
"""
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import Component, Pose, Part, Product
from products import product
from trace_art import art

SLUG = "business-sign"
NAME = "BLOOM & CO. FLORIST"
SUBLINE = "EST. 2021"
SEED = 21
PRICE = 185
W, H, R = 480.0, 250.0, 4.0
ART_W = 255.0                    # floral drawing width (engraving is billed by its bounding box)
HW_COST = 1.60   # ESTIMATE: 2 brass D-ring hangers + 4 #4 x 1/4 in screws $0.80, 2 wall hooks $0.50, 2 bumpers + bag $0.30
tS = T("walnut_6")


def floral_spray(cx, cy, width=ART_W):
    """Traced Codex line drawing (art/business-sign/floral.png): two open peony/anemone flowers, side buds,
    berry sprigs and long leafy sprays, bold ~2 mm lines. Returned centred on (cx, cy)."""
    g = art("business-sign/floral", width=width, cx=cx, cy=cy)
    return G.drop_small_holes(g.buffer(0.15).buffer(-0.15), 1.0)


def sign_engrave(name=NAME, subline=SUBLINE, seed=SEED):
    fl = floral_spray(W / 2, 168.0)
    title = G.text(name, "serif", 17.0, W / 2, 72.0, "center", 1.6, max_w=W - 70)
    sub = G.text(subline, "serif_book", 8.0, W / 2, 46.0, "center", 1.4)
    sw = G.text_width(subline, "serif_book", 8.0) + 14 * 1.4 / 2
    dashes = unary_union([G.line_rect(W / 2 - sw / 2 - 26, 50.0, W / 2 - sw / 2 - 8, 50.0, 0.8),
                          G.line_rect(W / 2 + sw / 2 + 8, 50.0, W / 2 + sw / 2 + 26, 50.0, 0.8)])
    return unary_union([fl.intersection(G.rect(W - 24, H - 24, 12, 12)), title, sub, dashes])


@product
def business_sign(name=NAME, subline=SUBLINE, seed=SEED):
    panel = Part("sign_panel", "walnut_6", G.rrect(W, H, R), engrave=sign_engrave(name, subline, seed),
                 poses=[upright(-W / 2, -2.0, 0)],
                 note="Single walnut 6.4 panel, engraved on the top (front) face. D-ring hangers screw to the "
                      "back, 40 mm in from each side and 30 mm below the top.")
    comps = [
        Component("d_ring_hanger", "box", (14.0, 2.0, 22.0), "brass",
                  [Pose((x - 7.0, -2.0 + 2.0, H - 52.0)) for x in (-W / 2 + 40.0, W / 2 - 40.0)]),
        Component("wall_hook", "cyl", (2.0, 8.0), "brass",
                  [Pose((x, 0.0, H - 34.0), (90, 0, 0)) for x in (-W / 2 + 40.0, W / 2 - 40.0)]),
    ]
    summary = (f"Business sign, {W:.0f} x {H:.0f} x {tS} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in): one walnut "
               f"6.4 mm panel engraved with a bold botanical line drawing (two peony/anemone flowers, buds and leafy sprays), \"{name}\" and \"— {subline} —\". Hangs "
               "on 2 brass D-ring hangers.")
    prod = Product(
        SLUG, "Engraved Walnut Business Sign", PRICE, "business", summary, [panel], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=[
            "2 x small brass D-ring hangers with 4 x #4 x 1/4 in screws (must not exceed 1/4 in: the panel is 6.4 mm)",
            "2 x picture hooks or wall screws",
            "2 x clear bumper dots (bottom corners, back)",
        ],
        assembly=[
            "Screw the two D-ring hangers to the back, 40 mm in from each side and 30 mm below the top edge.",
            "Stick the bumper dots on the back at the bottom corners.",
            "Fix two hooks in the wall 400 mm apart and level, and hang the sign on them.",
        ],
        sample_text=f"{name} / {subline}",
        personalization="NAME (business name, up to ~24 characters), SUBLINE (e.g. EST. 2021, or a tag line up "
                        "to ~20 characters). The botanical spray is a stock traced drawing; a customer's own logo can "
                        "replace it (B2B add-on, artwork from the client as SVG).",
        process_notes=(
            "Profit-designed round 9 kit, sold B2B. REBUILT 2026-10-29 (audit 87: clip-art flowers). The floral "
            "is now a traced Codex line drawing (art/business-sign/floral.png -> trace_art.py) of the concept's "
            "peony/anemone spray: two open layered flowers with stamen rings, side buds, berry sprigs and long "
            "leafy sprays, ~2 mm lines (outline style, no hatching: the concept's shaded engraving would add "
            "~$25 of engraving and hairlines that vanish on walnut).\n\n"
            "Price $185 (was $169) is a guess: custom engraved hardwood shop signs this size sell ~$120-250 on "
            "Etsy. Cost (ESTIMATE, COSTING.md method, batch of 10): walnut 6.4 panel $14.88 + cut $14.31 + "
            "engraving 48.9 sq in $48.90 (floral 255 x 92 mm, billed by bounding box) + hardware $1.60 + large "
            "box $7 + card fee $5.67 = $92.36, **50.1% margin at $185** (at the old $169: 45.6%). The "
            "material is a single panel already, so the cut was the drawing size (255 mm wide; 330 mm would "
            "cost +$15) and then a $16 price rise.\n\n"
            "**Vendor split.** Everything at Ponoko (solid walnut 6.4 mm, cut + engrave): Pololu has no walnut. "
            "One part, one vendor; hardware from a supplier.\n\n"
            "Ships nearly assembled: only the hangers go on. Raw walnut; an optional wipe of Danish oil by the "
            "client deepens the colour (no finishing by us).\n\n"
            "## Fulfilment / touch points\n\n"
            "| Step | Who | Notes |\n|---|---|---|\n"
            "| Cut and engrave the panel; pack flat with the hardware bag (box ~500 x 270 mm) | Fabricator "
            "(Ponoko) | |\n"
            "| D-rings, screws, hooks, bumpers | Hardware supplier | Pre-counted bag |\n"
            "| Fit hangers and hang | Customer (business) | 5 minutes |\n"
            "| Proof approval with the client (name, line, optional logo art) | Andrew | B2B clients expect a "
            "proof: send the `_proof.png`. A web form with an auto-rendered proof and an Approve button removes "
            "most of it; custom logos still need a human check |\n"),
    )
    prod._hw_cost = HW_COST
    prod._max_mm = W
    return prod
