"""Profit kit (round 11, #109): small maple pregnancy-announcement plaque with engraved baby footprints.

Concept: 09_Ideabook/concepts/round11/109-pregnancy-announcement.png (round11/PROMPT.md concept 109).

Laser parts (maple 3.2):
  plaque  a round plaque with a flat bottom, engraved on the top (front) face with a pair of baby footprints
          (our own drawing, filled) and the text lines. A slot comes up from the flat bottom.
  foot    one low arched foot with a slot down from the top; it cross-laps onto the plaque slot (no glue).
Bought: 2 felt pads. The ultrasound photo in the concept is the customer's own (not included).

SIMPLIFIED from the concept to hold 50% margin: the concept disc stands on its own and looks ~10 mm thick;
here it is maple 3.2 mm on a small cross-lap foot (6.4 mm stock would add ~$4 of cutting).

Parameter: LINES (1-3 short lines, default ["BABY COMING", "MAY 2027"]).
World: plaque stood on a dresser, front face toward -Y, bottom at z = 0, centred on x = 0, mm.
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

SLUG = "pregnancy-plaque"
LINES = ["BABY COMING", "MAY 2027"]
FONT = "serif_book"
MAT = "maple_3"
t3 = T(MAT)
R = 68.0                       # disc radius (136 mm)
FLAT = 9.0                     # height of the cut-off segment (flat bottom to stand on)
FOOT_L, FOOT_H = 70.0, 22.0
HW_COST = 0.30   # ESTIMATE: 2 felt pads $0.10, bag + card $0.20


def plaque_shape():
    d = G.circle(0.0, R - FLAT, R, 96).intersection(G.rect(400, 400, -200, 0.0))
    return d.difference(L.panel_slot(0.0, FOOT_H, t3))


def footprint(cx, cy, h, mirror=False):
    """Baby footprint (sole + 5 toes), filled, `h` tall; right foot unless mirror."""
    s = h / 100.0
    sole = Polygon(A.chaikin([(0, 0), (12, 2), (17, 18), (14, 38), (19, 56), (17, 68), (4, 72), (-11, 68),
                              (-15, 52), (-9, 36), (-12, 16), (-9, 3)], 4, closed=True))
    toes = [G.ellipse(-10.5, 82.0, 6.6, 7.6), G.ellipse(1.5, 85.0, 4.6, 5.2), G.ellipse(9.5, 82.5, 4.0, 4.5),
            G.ellipse(16.0, 77.5, 3.4, 3.8), G.ellipse(21.0, 70.5, 3.0, 3.3)]
    g = unary_union([sole] + toes)
    if mirror:
        g = affinity.scale(g, -1, 1, origin=(0, 0))
    return affinity.translate(affinity.scale(g, s, s, origin=(0, 0)), cx, cy)


def engrave(lines=None):
    lines = lines or LINES
    if not 1 <= len(lines) <= 3:
        raise ValueError("LINES needs 1-3 lines")
    cy = R - FLAT
    out = [footprint(-14.0, cy + 6.0, 44.0, mirror=True), footprint(14.0, cy + 6.0, 44.0)]
    cap = 7.2
    y = cy - 12.0
    for ln in lines:
        y -= cap
        out.append(G.text(ln.upper(), FONT, cap, 0.0, y, "center", 1.2, max_w=100.0))
        y -= cap * 0.75
    g = unary_union(out)
    assert g.within(plaque_shape().buffer(-4.0)), "text runs off the plaque"
    return g


NOTES = "Profit-designed round 11 kit. Price $39 is a guess (engraved pregnancy-announcement plaques retail ~$20-40).\n\nCost (ESTIMATE, COSTING.md method and rates, batch of 10): laser $10.79 (maple 3.2 plaque + foot, 25 in of cut, 5.2 sq in engraving) + felt pads, card $0.30 + box $4 + card fee $1.43 = $16.52 per kit, **57.6% margin at $39** (qty 1: $30.73, 21%: batch the orders).\n\nDIFFERS FROM THE CONCEPT: the concept disc stands on its own and looks ~10 mm thick; here it is a 136 mm maple 3.2 mm disc with a flat bottom on a small cross-lap foot. Maple 6.4 (if the thin disc feels too light after a sample) costs ~$3 more and sits right at ~50%. The footprints are our own drawing, engraved filled. The ultrasound photo is the customer's.\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Cut + engrave plaque and foot, pack flat | Fabricator (e.g. Pololu) | One maple 3.2 sheet type |\n| Felt pads | Hardware supplier | Pre-counted bags to the fabricator |\n| Per-order LINES (due date): edit, run `python run_kits.py pregnancy-plaque`, send the SVG | Andrew (~3 min) | A web order form removes it; a stock set of 'BABY COMING <MONTH YEAR>' SVGs for the next 12 months removes it for most orders |\n| Slide the foot on | Customer | 1 minute |\n"


@product
def pregnancy_plaque(lines=None):
    lines = lines or LINES
    shape = plaque_shape()
    plaque = Part("plaque", MAT, shape, engrave=engrave(lines), poses=[upright(0.0, t3 / 2, 0.0)],
                  note="Maple 3.2 round plaque: footprints and text engraved on the top (front) face. Slot up from the "
                       "flat bottom for the foot.")
    foot = Part("foot", MAT, L.foot_shape(FOOT_L, FOOT_H, t3), poses=[L.foot_pose(0.0, FOOT_L, t3)],
                note="Maple 3.2 foot. Slides down over the plaque slot (cross-lap), slot facing up.")
    comps = [Component("felt_pad", "cyl", (5.0, 0.01), "rubber",
                       [Pose((0.0, y, 0.0)) for y in (-FOOT_L / 2 + 7, FOOT_L / 2 - 7)])]
    Hh = shape.bounds[3]
    summary = (f"Pregnancy announcement plaque, {2 * R:.0f} x {FOOT_L:.0f} x {Hh:.0f} mm ({2 * R / 25.4:.1f} x "
               f"{FOOT_L / 25.4:.1f} x {Hh / 25.4:.1f} in): a round maple plaque engraved with baby footprints and "
               f"\"{' '.join(lines)}\", standing on a cross-lapped foot.")
    prod = Product(
        SLUG, "Baby Footprints Announcement Plaque", 39, "baby", summary, [plaque, foot], components=comps,
        camera="front_3q", priority=1,
        hardware=["2 x felt pads 8 mm"],
        assembly=[
            "Slide the foot down over the slot in the bottom of the plaque, slot to slot, until the bottoms are "
            "flush.",
            "Stick the two felt pads under the ends of the foot.",
            "Stand it next to the ultrasound photo for the reveal.",
        ],
        sample_text=" / ".join(lines),
        personalization="LINES: 1-3 short lines (default BABY COMING / MAY 2027; up to ~14 characters each, they "
                        "shrink to fit), e.g. a due date, BIG SISTER OF ... or a baby's name later.",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._max_mm = 2 * R
    return prod
