"""Profit kit (round 13, #156): one-piece walnut vintage-camper sign, "HAPPY CAMPERS — THE GARCIAS".

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 156 (no concept picture yet; built from the text):
a one-piece walnut sign shaped like a vintage camper trailer (cut windows), engraved "HAPPY CAMPERS — THE GARCIAS".

ONE laser part: walnut 3.2 cut as a canned-ham camper silhouette (rounded roof, sloped nose, one wheel with a
cut hub, A-frame hitch with a ball coupler). The three windows and the hub are CUT through (round 13: cut shapes
instead of engraved art); only the two text lines are engraved, on the top (front) face.
It hangs on a bought jute cord through two small holes in the roof line.

Parameters: HEADLINE, FAMILY.
World: sign hanging on a wall (plane y = 0, front toward -Y), bottom of the wheel at z = 0, mm.
"""
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import r10_art as A
import r13_hobby as H
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "happy-campers-sign"
HEADLINE = "HAPPY CAMPERS"
FAMILY = "THE GARCIAS"

MAT = "walnut_3"
HEAD_CAP, FAM_CAP = 11.0, 7.0
HOLE_D = 5.0
HW_COST = 0.45   # ESTIMATE: 70 cm jute cord $0.15, 2 clear bumper dots $0.05, bag + card $0.25
PRICE = 49

# body outline control points (mm), smoothed with Chaikin; bottom edge straight at y = BODY_Y
BODY_Y = 24.0
BODY = [(52, BODY_Y), (283, BODY_Y), (297, 34), (301, 70), (298, 112), (286, 140), (262, 157), (205, 164),
        (130, 163), (82, 154), (56, 136), (42, 108), (37, 72), (40, 40)]
WHEEL = (190.0, 22.0, 21.0)          # cx, cy, r
HUB_R = 7.0
WINDOWS = [  # (x, y, w, h, r) rounded windows, cut through
    (62.0, 92.0, 30.0, 36.0, 8.0),       # front (nose) window
    (122.0, 104.0, 58.0, 32.0, 7.0),     # side window
    (212.0, 104.0, 58.0, 32.0, 7.0),     # rear window
]
HOLES = [(118.0, 152.0), (262.0, 146.0)]


def outline():
    body = Polygon(A.chaikin(BODY, 4, closed=True))
    body = body.union(G.rect(BODY[1][0] - BODY[0][0], 10.0, BODY[0][0], BODY_Y))      # keep the bottom straight
    body = body.intersection(G.rect(400, 400, 0, BODY_Y))
    cx, cy, r = WHEEL
    wheel = G.circle(cx, cy, r, 64)
    fender = G.rrect(2 * r + 18, 12.0, 6.0, cx - r - 9, BODY_Y - 4.0)                  # wheel arch skirt
    # A-frame hitch: tapered tongue to a ball coupler, and a jack post with a foot
    tongue = Polygon([(70, BODY_Y + 10), (70, BODY_Y), (12, BODY_Y + 2), (12, BODY_Y + 8)])
    coupler = G.circle(12, BODY_Y + 5, 6.0, 32)
    s = unary_union([body, wheel, fender, tongue, coupler]).buffer(0.8).buffer(-0.8)
    cuts = [G.circle(cx, cy, HUB_R, 32)] + [G.rrect(w, h, rr, x, y) for x, y, w, h, rr in WINDOWS]
    cuts += [G.circle(x, y, HOLE_D / 2, 24) for x, y in HOLES]
    s = s.difference(unary_union(cuts))
    return s


def engrave(headline=HEADLINE, family=FAMILY):
    cx = 172.0
    y1 = 64.0
    g1 = G.text(headline, H.FONT_HEAD, HEAD_CAP, cx, y1, "center", 0.6, max_w=200)
    g2 = G.text(family, H.FONT_SANS, FAM_CAP, cx, y1 - 10.0 - FAM_CAP, "center", 1.2, max_w=150)
    return unary_union([g1, g2])


TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut and engrave the sign (walnut 3.2), pack with the cord bag | Fabricator (e.g. Pololu) | No finishing: raw walnut, as cut |
| Pre-cut jute cord + bumper dots | Hardware supplier, drop-shipped to the fabricator | Same cord pack as cat-sign |
| Per-order family name into the SVG: edit FAMILY, run `python run_kits.py happy-campers-sign` | Andrew (about 2 min) | A web order form that writes FAMILY removes it |
| Thread and knot the cord, dots on, hang | Customer (2 minutes) | |
"""


@product
def happy_campers_sign(headline=HEADLINE, family=FAMILY):
    shape = outline()
    minx, miny, maxx, maxy = shape.bounds
    w, h = maxx - minx, maxy - miny
    eng = engrave(headline, family)
    sign = Part("camper_sign", MAT, shape, engrave=eng, poses=[upright(-w / 2 - minx, 0.0, -miny)],
                note="Walnut 3.2 camper silhouette: windows, hub and 2 cord holes cut through; text engraved on the "
                     "top (front) face.")
    holes = [(x - w / 2 - minx, z - miny) for x, z in HOLES]
    comps = H.cord_runs(holes, T(MAT) * -0.5 + 1.0, rise=55.0)
    comps.append(Component("bumper_dots", "cyl", (4.0, 1.0), "rubber",
                           [Pose((x, 1.0, 30.0), (90, 0, 0)) for x in (-90.0, 90.0)]))
    summary = (f"Camper sign, {w:.0f} x {h:.0f} x {T(MAT)} mm: one walnut piece cut as a vintage camper trailer "
               f"with cut-through windows and wheel hub, engraved \"{headline}\" and \"{family}\"; hangs on a "
               f"jute cord.")
    prod = Product(
        SLUG, "Happy Campers Sign", PRICE, "decor", summary, [sign], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=["1 x natural jute cord 3 mm, 70 cm (pre-cut)", "2 x clear self-adhesive bumper dots 8 mm"],
        assembly=[
            "Push the sign out of its sheet if any tab still holds it; brush off any soot with a dry cloth.",
            "Thread the cord through the two roof holes from the back, so both ends come out at the front, and "
            "knot each end.",
            "Stick the two bumper dots on the back, near the bottom corners, so the sign hangs flat.",
            "Hang the cord on a nail or hook (indoors, a camper or a covered porch).",
        ],
        sample_text=f"{headline} / {family}",
        personalization="FAMILY (one line, up to ~14 characters, e.g. THE GARCIAS, EST. 2019); HEADLINE "
                        "(default HAPPY CAMPERS).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = w
    cost, m10, _ = H.retail_notes(prod, PRICE, hw_note="(cord + dots) ")
    prod.process_notes = (
        f"Profit-designed round 13 kit. Price ${PRICE} is a guess (personalised camper signs on Etsy ~$25-60; "
        f"walnut one-piece silhouettes ~$40-55). Built from the written concept (no concept picture this round).\n\n"
        f"Round 13 choices: the windows, wheel hub and hitch are CUT (part of the silhouette), not engraved; the "
        f"only engraving is the two text lines ({H.eng_lines(prod)} billed). One 3.2 mm walnut part (the cheaper "
        f"3 mm cut rate). Headline: {H.headline(prod, PRICE)}.\n\n"
        f"Test cut: hang a sample to check 3.2 mm walnut ply stays flat at {w:.0f} mm wide (if it bows, walnut 6.4 "
        f"costs ~$6 more: price $59).\n\n{cost}\n{TOUCH}")
    return prod
