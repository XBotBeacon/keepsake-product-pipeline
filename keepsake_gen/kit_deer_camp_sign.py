"""Profit kit (round 14, #177): a walnut sign with a cut-out antler silhouette and engraved
"DEER CAMP — EST. 1998", for a cabin wall.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 177 (built from the text).

  sign   ONE walnut 3.2 part: a rounded plank 300 x 112 mm with an 8-point whitetail rack (r14_home2.antlers,
         own geometry) rising from its top edge as part of the same cut outline, so the rack is a true
         cut silhouette against the wall. Engraved on the plank: DEER CAMP (serif bold 16 mm caps) and
         EST. 1998 (8 mm) between two short bars (the dash of the concept text). 2 x 5 mm rope holes.
  bought 70 cm natural jute rope 6 mm (hangs from one nail, cabin style).

Parameters: TITLE ("DEER CAMP"), YEAR ("1998"). World: wall y = 0, front toward -Y, plank bottom at z = 0, mm.
"""
from shapely.ops import unary_union

import geom as G
import r13_home as HM
import r13_xmas_b as XB
import r14_home2 as H
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "deer-camp-sign"
TITLE, YEAR = "DEER CAMP", "1998"
MAT = "walnut_3"
t = T(MAT)
PW, PH, PR = 300.0, 112.0, 12.0
RACK_SPAN, RACK_H = 250.0, 140.0
TITLE_CAP, YEAR_CAP = 16.0, 8.0
HOLE_D, HOLE_IN = 5.0, 14.0
ROPE_D = 6.0
PRICE = 69
HW_COST = 0.35          # ESTIMATE: 70 cm jute rope 6 mm
BOX = 4.0


def sign_shape():
    plank = G.rrect(PW, PH, PR)
    rack = H.antlers(RACK_SPAN, RACK_H)
    from shapely import affinity
    rack = affinity.translate(rack, PW / 2, PH - 4.0)
    s = unary_union([plank, rack])
    s = H.closing(s, 3.0)                                   # soft fillets where the rack meets the plank
    holes = unary_union([G.circle(x, PH - HOLE_IN, HOLE_D / 2, 24) for x in (HOLE_IN + 4, PW - HOLE_IN - 4)])
    return s.difference(holes).buffer(0)


def engraving(title=TITLE, year=YEAR):
    g1, _ = HM.bold_text(title, "serif_bold", TITLE_CAP, PW / 2, 0.0, max_w=PW - 60, tracking=1.5)
    g1 = G.fit_block_center(g1, PW / 2, 66.0)
    g2, w2 = HM.bold_text(f"EST. {year}", "sans_bold", YEAR_CAP, PW / 2, 0.0, tracking=1.5)
    g2 = G.fit_block_center(g2, PW / 2, 30.0)
    bars = [HM.rule(PW / 2 + s * (w2 / 2 + 7 + 14), 30.0, 28.0) for s in (-1, 1)]
    return unary_union([g1, g2] + bars)


@product
def deer_camp_sign(title=TITLE, year=YEAR):
    shape = sign_shape()
    assert H.pieces(shape) == 1 and H.web(shape) >= 2.0
    W = shape.bounds[2] - shape.bounds[0]
    Ht = shape.bounds[3] - shape.bounds[1]
    part = Part("sign", MAT, shape, engrave=engraving(title, year), poses=[upright(0.0, -ROPE_D, 0.0)],
                note="Walnut 3.2 deer-camp sign: cut the plank + antler outline and the 2 rope holes; engrave the "
                     "title, year and the two bars.")
    # rope: from each hole up to a nail above the rack's centre (render)
    nail = (PW / 2, PH + RACK_H + 60.0)
    # the rope runs up BEHIND the sign (knots behind the holes), so the rack stays clear in front
    comps = [XB.twine(f"rope_{k}", x, PH - HOLE_IN, nail[0], nail[1], -ROPE_D / 2, ROPE_D / 2, "pale_photo")
             for k, x in enumerate((HOLE_IN + 4, PW - HOLE_IN - 4))]
    comps.append(Component("rope_knot", "cyl", (5.5, 7.0), "pale_photo",
                           [Pose((x, -ROPE_D - t, PH - HOLE_IN), (90, 0, 0)) for x in (HOLE_IN + 4, PW - HOLE_IN - 4)]))
    comps.append(Component("nail_head", "cyl", (4.0, 10.0), "black_metal", [Pose((nail[0], -ROPE_D - 2.0, nail[1]), (-90, 0, 0))]))
    prod = Product(
        SLUG, "Deer Camp Sign (antler silhouette)", PRICE, "home",
        f"Walnut deer-camp sign {W:.0f} x {Ht:.0f} x {t} mm ({W / 25.4:.1f} x {Ht / 25.4:.1f} in): an 8-point "
        f"antler rack cut as one silhouette with the plank, engraved '{title}' and 'EST. {year}', on a jute rope.",
        [part], components=comps, camera="wall", stand="wall", priority=1,
        hardware=["70 cm natural jute rope, 6 mm (pre-cut)"],
        assembly=[
            "Push each rope end through its hole from the BACK and tie a stopper knot in front (an overhand knot, "
            "trim the tail to 1 cm); the rope then runs up behind the sign, so the antlers stay clear.",
            "Hang the rope's middle on a nail or a cabin hook; slide the knots to level the sign.",
            "Optional: a coat of furniture wax brings up the walnut grain (wipe on, buff off after 10 minutes).",
        ],
        sample_text=f"{title} / EST. {year}",
        personalization="TITLE (default DEER CAMP; up to ~12 characters at full size, e.g. 'MILLER CAMP'), YEAR.",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = W
    H.finish(prod, PRICE, HEAD, TOUCH, box=BOX,
             market="Etsy deer-camp / hunting-cabin wood signs sell for about $40-90; walnut with a cut rack at $69 is mid-range",
             hw_note="(jute rope) ")
    return prod


HEAD = """Profit-designed round 14 kit. The price ($69) is my guess. Built from the written concept (no concept picture this round).

Profit choices: ONE walnut 3.2 part. The antler rack is not a separate layer or a cut-through window: it rises from the plank as part of the same outline, so its edge is cut once and it reads as a silhouette against the wall. Engraving is limited to the two short lines (serif bold 16 mm caps for DEER CAMP, 8 mm for the year; the concept's dash is drawn as two short bars beside the year), billed as their own small blocks. Hangs on a jute rope through two holes - no hanger hardware to fit.

**Check on the test cut:** the brow tines and tine tips are ~4 mm wide at the tip; in 3.2 mm walnut ply they are sturdy enough for a wall sign but will snap if the sign is dropped on them. If that is a worry for shipping, pack the sign rack-down in a rigid mailer with a card stiffener.
"""

TOUCH = [
    ("Cut + engrave the sign (walnut 3.2), add the rope, ship flat in a rigid mailer", "Fabricator (e.g. Pololu)",
     "No finish; same file every order unless the title/year changes"),
    ("Jute rope (pre-cut 70 cm)", "Hardware supplier, drop-shipped to the fabricator", "Stock item"),
    ("Custom title / year into an SVG", "Andrew", "Edit TITLE/YEAR and `python run_kits.py deer-camp-sign` (~2 s); an order form removes it"),
    ("Tie the rope, hang it", "Customer", ""),
]
