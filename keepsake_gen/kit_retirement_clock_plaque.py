"""Profit kit (round 11, #111): walnut retirement plaque with an engraved clock stopped at 5 o'clock.

Concept: 09_Ideabook/concepts/round11/111-retirement-clock-plaque.png (round11/PROMPT.md concept 111).

NO laser-cut parts and NO clock movement. The plaque is a BOUGHT solid walnut blank, 12 x 12 x 3/4 in, square
edges (`walnut_plaque_12x12`, ~$14 ESTIMATE, the same blank COSTING / LITE_VARIANTS use). The fabricator
engraves the top (front) face only: a clock ring with 12 hour ticks, the hands (ENGRAVED, they do not move)
pointing to HOUR o'clock, the CLOCK_TEXT under the hub, and "OFFICIALLY RETIRED — DAVE" along the bottom.
It stands on its own 19 mm edge (felt pads under it).

Parameters: HEADLINE ("OFFICIALLY RETIRED"), NAME ("DAVE"), CLOCK_TEXT ("5 O'CLOCK") and HOUR (5: the hour
hand points there, the minute hand to 12).
World: plaque stood on a shelf, front face toward -Y, bottom at z = 0, centred on x = 0, mm.
"""
import math

from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import r11_life as L
from builders import upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "retirement-clock-plaque"
HEADLINE = "OFFICIALLY RETIRED"
NAME = "DAVE"
CLOCK_TEXT = "5 O'CLOCK"
HOUR = 5
FONT = "serif_book_bold"
PW = PH = 304.8                          # 12 x 12 in
PT = 19.0
BLANK = "walnut_plaque_12x12"
BLANK_COST = 14.00   # ESTIMATE (LITE_VARIANTS.md): solid walnut plaque blank 12 x 12 x 3/4 in, wholesale
HW_COST = 0.30       # ESTIMATE: 2 felt pads $0.10, card + bag $0.20
CX, CY, R = PW / 2, 176.0, 104.0         # clock ring
RING_W = 0.8


def hand(cx, cy, ang_deg, length, w_base, w_tip, tail=8.0):
    """Tapered hand from a short tail behind the hub to a point (filled)."""
    a = math.radians(ang_deg)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    pts = [(cx - ux * tail + nx * w_base / 2, cy - uy * tail + ny * w_base / 2),
           (cx + ux * length * 0.92 + nx * w_tip / 2, cy + uy * length * 0.92 + ny * w_tip / 2),
           (cx + ux * length, cy + uy * length),
           (cx + ux * length * 0.92 - nx * w_tip / 2, cy + uy * length * 0.92 - ny * w_tip / 2),
           (cx - ux * tail - nx * w_base / 2, cy - uy * tail - ny * w_base / 2)]
    return Polygon(pts)


def engrave(headline=HEADLINE, name=NAME, clock_text=CLOCK_TEXT, hour=HOUR):
    if not 1 <= hour <= 12:
        raise ValueError("HOUR must be 1-12")
    out = [L.ring_line(CX, CY, R, RING_W)]
    for i in range(12):
        a = math.radians(90 - 30 * i)
        r0, r1 = R - 20.0, R - 9.0
        out.append(G.line_rect(CX + r0 * math.cos(a), CY + r0 * math.sin(a), CX + r1 * math.cos(a), CY + r1 * math.sin(a), 2.0))
    hands = unary_union([hand(CX, CY, 90.0, R - 24.0, 3.4, 2.4),                         # minute hand to 12
                         hand(CX, CY, 90.0 - 30.0 * (hour % 12), R * 0.50, 4.4, 3.0),       # hour hand
                         G.circle(CX, CY, 4.6, 32)])
    out.append(hands.difference(G.circle(CX, CY, 1.8, 24)))
    # clock text under the hub, clear of the hour hand when it points to the lower half
    ty = CY - 64.0
    out.append(G.text(clock_text, FONT, 9.0, CX, ty, "center", 0.5, max_w=R * 1.1))
    out.append(G.text(f"{headline} — {name}", FONT, 11.0, CX, 34.0, "center", 0.5, max_w=PW - 50.0))
    g = unary_union(out)
    assert g.within(G.rect(PW, PH).buffer(-12.0)), "art runs off the plaque"
    return g


NOTES = "Profit-designed round 11 kit. Price $89 is a guess (12 in walnut retirement plaques retail ~$60-130). At $79 it is ~49%.\n\nCost (ESTIMATE, COSTING.md method and rates, batch of 10): walnut 12 x 12 x 3/4 in plaque blank $14.00 (LITE_VARIANTS estimate) + engraving $18.49 + felt pads, card $0.30 + box $4 + card fee $2.88 = $39.67 per kit, **55.4% margin at $89**. No laser cutting.\n\nThe clock hands are ENGRAVED (minute hand at 12, hour hand at HOUR): it is not a working clock and there is no movement. The ring, ticks and hands are fine lines / small fills; the concept's carved look comes from engraving depth, not area. Find a supplier for 12 x 12 x 3/4 in solid walnut square-edge plaques; the engraver refocuses to the 19 mm blank.\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Plaque blanks | Hardware supplier (wholesale blank) | Shipped to the engraver |\n| Engrave, pack with pads + card, ship | Fabricator or trophy shop | Engrave only |\n| Per-order NAME (and HEADLINE / CLOCK_TEXT / HOUR): edit, run `python run_kits.py retirement-clock-plaque`, send the SVG | Andrew (~3 min) | A web order form that writes the parameters removes it |\n| Pads on, stand it up | Customer | 1 minute |\n"


@product
def retirement_clock_plaque(headline=HEADLINE, name=NAME, clock_text=CLOCK_TEXT, hour=HOUR):
    plaque = Part("walnut_plaque", BLANK, G.rect(PW, PH), engrave=engrave(headline, name, clock_text, hour), cut=False,
                  thickness=PT, poses=[upright(-PW / 2, PT / 2, 0.0)],
                  note="BOUGHT 12 x 12 x 3/4 in walnut plaque blank; engrave the front (top) face only, grain "
                       "vertical (green outline = the blank, for alignment). The clock hands are engraved: there is "
                       "no movement.")
    comps = [Component("felt_pad", "cyl", (5.0, 0.01), "rubber", [Pose((x, 0.0, 0.0)) for x in (-110.0, 110.0)])]
    text = f"{clock_text} / {headline} — {name}"
    summary = (f"Retirement clock plaque, {PW:.0f} x {PT:.0f} x {PH:.0f} mm (12 x 3/4 x 12 in): a bought solid "
               f"walnut plaque engraved with a clock whose hands stop at {hour}:00 (engraved, not a working clock), "
               f"\"{clock_text}\" and \"{headline} — {name}\"; it stands on its own edge.")
    prod = Product(
        SLUG, "Five O'Clock Retirement Plaque", 89, "retirement", summary, [plaque], components=comps,
        camera="front_3q", priority=1,
        hardware=["1 x solid walnut plaque blank 12 x 12 x 3/4 in (wholesale), engraved",
                  "2 x felt pads 8 mm"],
        assembly=["Stick the two felt pads under the bottom edge, near the corners.",
                  "Stand it on a desk or shelf, or lean it on the wall behind. It is a keepsake, not a working "
                  "clock: the hands are engraved."],
        sample_text=text,
        personalization="HEADLINE (default OFFICIALLY RETIRED), NAME (default DAVE; the bottom line shrinks to fit, "
                        "~28 characters in all), CLOCK_TEXT (default 5 O'CLOCK) and HOUR (1-12, where the hour hand "
                        "points; default 5).",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {BLANK: BLANK_COST}
    prod._max_mm = PH
    return prod
