"""Profit kit (round 11, #108): walnut paw-print "Gotcha Day" plaque.

Concept: 09_Ideabook/concepts/round11/108-gotcha-day.png (round11/PROMPT.md concept 108).

Laser parts (walnut 6.4):
  paw   the plaque: one paw outline (pad + 4 toes), engraved on the top (front) face with a fine outline of
        each toe and the pad, and the three text lines inside the pad. A slot comes up from the flat bottom.
  foot  one low arched foot with a slot down from the top; it cross-laps onto the paw slot (no glue), so the
        paw stands on its flat bottom edge plus the foot.
Bought: 2 felt pads.

SIMPLIFIED from the concept to hold 50% margin: the concept is a thick (~19 mm) block with the toes and pad
sunk as dark filled recesses; here it is 6.4 mm walnut on a cross-lap foot, and the toes and pad are fine
engraved outlines (filling them would add ~$10 of engraving).

Parameters: HEADLINE ("HAPPY GOTCHA DAY"), NAME ("BISCUIT", between two engraved dashes) and DATE_LINE
("ADOPTED 03.12.2023").
World: paw stood on a shelf, front face toward -Y, bottom at z = 0, centred on x = 0, mm.
"""
from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import r10_art as A
import r11_life as L
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "gotcha-day-paw"
HEADLINE = "HAPPY GOTCHA DAY"
NAME = "BISCUIT"
DATE_LINE = "ADOPTED 03.12.2023"
FONT = "serif_book_bold"
t6 = T("walnut_6")
MARGIN = 10.0                  # walnut rim around the engraved pad / toe outlines
FOOT_L, FOOT_H = 90.0, 18.0   # FIX 2026-10-30: was 28 mm tall and its front half hid the ADOPTED date line
LW = 2.0                       # pad outline (bold-engraving rule; was a 0.4 mm hairline)
Y_HEAD, Y_NAME, Y_DATE = 64.0, 46.0, 30.0   # text baselines, all above the foot (was 59 / 40 / 25)
SCALE = 0.9                    # overall size of the paw art
HW_COST = 0.30   # ESTIMATE: 2 felt pads $0.10, bag + card $0.20


def pads():
    pad = Polygon(A.chaikin([(-58, 8), (-70, 40), (-48, 84), (0, 102), (48, 84), (70, 40), (58, 8), (0, 0)], 4,
                            closed=True))
    toes = [G.ellipse(sx * 78.0, 116.0, 19.0, 27.0, angle=sx * 28) for sx in (-1, 1)]
    toes += [G.ellipse(sx * 29.0, 152.0, 20.0, 29.0, angle=sx * 8) for sx in (-1, 1)]
    sc = lambda g: affinity.scale(g, SCALE, SCALE, origin=(0, 0))
    return sc(pad), [sc(t) for t in toes]


def paw_shape():
    pad, toes = pads()
    s = unary_union([pad.buffer(MARGIN, quad_segs=16)] + [t.buffer(MARGIN, quad_segs=16) for t in toes])
    s = s.buffer(9.0, quad_segs=16).buffer(-9.0, quad_segs=16)
    s = Polygon(s.exterior)                                    # no pin-holes between the toes
    s = s.intersection(G.rect(400, 400, -200, 0.0))            # flat bottom to stand on
    return s.difference(L.panel_slot(0.0, FOOT_H, t6))


def engrave(headline=HEADLINE, name=NAME, date_line=DATE_LINE):
    pad, toes = pads()
    # toes are FILLED (the concept's dark toe recesses). The pad gets no outline: the paw's cut edge already
    # draws it, and an outlined pad would be billed as one big engraving block (its whole bounding box).
    out = [t.buffer(-3.0) for t in toes]          # filled toe recesses, 3 mm inside the toe line
    out.append(G.text(headline, FONT, 5.4, 0.0, Y_HEAD, "center", 0.5, max_w=90.0))
    nm = G.text(name, FONT, 10.0, 0.0, Y_NAME, "center", 0.6, max_w=70.0)
    w = nm.bounds[2] - nm.bounds[0]
    out.append(nm)
    for sx in (-1, 1):
        x0 = sx * (w / 2 + 5.0)
        out.append(L.dash_line(x0, x0 + sx * 12.0, Y_NAME + 5.0, 2.0))
    out.append(G.text(date_line, FONT, 5.4, 0.0, Y_DATE, "center", 0.5, max_w=96.0))
    g = unary_union(out)
    return g.intersection(paw_shape().buffer(-3.0))


NOTES = "FIX 2026-10-30 (audit 108, fidelity 2). (1) **The foot covered the date:** the cross-lapped foot was 28 mm tall and its front half hid \"ADOPTED 03.12.2023\". The foot is now 18 mm tall and the three text lines moved up (baselines 64 / 46 / 30 mm), so the date sits ~12 mm clear above the foot. (2) **Toes:** the concept has dark recessed toes; the toes are now filled engraving (3 mm inside each toe line) instead of 0.4 mm outlines, and the name dashes are 2 mm. The pad has no outline (the cut edge draws it, and an outlined pad bills as one huge engraving block).\n\nPRICE (a guess; costing.py rates, batch of 10): **$69, was $59.** Filled toes add ~$7 of engraving (at $59 the fixed kit was ~42%). Cost: Ponoko walnut 6.4 paw + foot $27.79 (14.7 sq in engraving) + pads/card $0.30 + box $4 + card fee $2.30 = $34.40, **50.2% margin at $69** (old kit: $27.43, 53.5% at $59). Pet adoption plaques retail ~$30-70.\n\nStill differs from the concept: 6.4 mm walnut on a foot, not a ~19 mm block.\n\n**Vendor split.** Paw and foot are both solid walnut 6.4 mm, so the whole kit is cut and engraved at **Ponoko** (Pololu has no walnut): one vendor. Felt pads from a hardware supplier.\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Cut + engrave paw and foot, pack flat | Fabricator (Ponoko, solid walnut) | One walnut 6.4 sheet type, no finishing |\n| Felt pads | Hardware supplier | Pre-counted bags to the fabricator |\n| Per-order NAME / DATE_LINE: edit, run `python run_kits.py gotcha-day-paw`, send the SVG | Andrew (~3 min) | A web order form that writes the text and re-runs the script removes it |\n| Slide the foot on, pads on | Customer | 1 minute, no glue |\n"


@product
def gotcha_day_paw(headline=HEADLINE, name=NAME, date_line=DATE_LINE):
    shape = paw_shape()
    minx, _, maxx, maxy = shape.bounds
    paw = Part("paw", "walnut_6", shape, engrave=engrave(headline, name, date_line), poses=[upright(0.0, t6 / 2, 0.0)],
               note="Walnut 6.4 paw plaque: toe and pad outlines and the three text lines engraved on the top (front) "
                    "face. Slot up from the flat bottom for the foot.")
    foot = Part("foot", "walnut_6", L.foot_shape(FOOT_L, FOOT_H, t6), poses=[L.foot_pose(0.0, FOOT_L, t6)],
                note="Walnut 6.4 foot. Slides down over the paw slot (cross-lap), slot facing up.")
    comps = [Component("felt_pad", "cyl", (5.0, 0.01), "rubber",
                       [Pose((0.0, y, 0.0)) for y in (-FOOT_L / 2 + 8, FOOT_L / 2 - 8)])]
    W = maxx - minx
    summary = (f"Gotcha Day paw plaque, {W:.0f} x {FOOT_L:.0f} x {maxy:.0f} mm ({W / 25.4:.1f} x {FOOT_L / 25.4:.1f} x "
               f"{maxy / 25.4:.1f} in): a walnut 6.4 mm paw print with dark filled toes, engraved "
               f"\"{headline} / {name} / {date_line}\", standing on a cross-lapped foot.")
    prod = Product(
        SLUG, "Gotcha Day Paw Plaque", 69, "pet", summary, [paw, foot], components=comps,
        camera="front_3q", priority=1,
        hardware=["2 x felt pads 8 mm"],
        assembly=[
            "Slide the foot down over the slot in the bottom of the paw, slot to slot, until the bottoms are flush.",
            "Stick the two felt pads under the ends of the foot.",
            "Stand it on a shelf or table: it rests on the flat bottom of the paw and the foot.",
        ],
        sample_text=f"{headline} / {name} / {date_line}",
        personalization="HEADLINE (default HAPPY GOTCHA DAY), NAME (the pet's name, up to ~10 letters; shrinks to "
                        "fit) and DATE_LINE (default ADOPTED 03.12.2023, any short line).",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._max_mm = max(W, maxy)
    return prod
