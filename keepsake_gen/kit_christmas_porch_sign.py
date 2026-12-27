"""Round 14 profit kit #166: 5 ft Christmas porch-leaner sign, "MERRY CHRISTMAS" running vertically.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 166: a tall bought pine porch-leaner plank (5 ft)
engraved vertically "MERRY CHRISTMAS", beside a front door with a wreath.

CHANGED FROM THE CONCEPT (profit): the words are CUT-OUT walnut letters glued onto the plank, not engraved
into it. Engraving is billed at $1/sq in of each block's box: two 1.2 m columns of 3 in letters come to
~$150+ of engraving (and a 5 ft plank needs a pass-through laser). Cut letters cost ~$40.

Parts:
  plank   bought blank: unfinished pine 1x6 x 5 ft (5.5 x 60 x 3/4 in). Not lasered.
  merry   walnut 3.2: "MERRY" stacked top to bottom as ONE connected piece (each letter joined to the next
          by a 6 mm upright bar).
  chris / t / mas  walnut 3.2: "CHRISTMAS" in the same style as three one-piece strips (CHRIS + T + MAS):
          the whole word is longer than the 508 mm sheet, and a T's stem cannot be bridged straight to the
          top of an M. The splits sit in normal letter gaps, so they are invisible once glued.
  Customer glues the four strips onto the plank (exterior wood glue, included) using the printed
  spacing card.
World: the plank leaning against the house wall beside a front door with a wreath, front toward -Y, mm.
"""
import math

from shapely import affinity

import geom as G
import r14_xmas as X
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "christmas-porch-sign"
MAT = "walnut_3"
PLANK = "pine_plank_1x6_5ft_blank"
t = T(MAT)
tp = T(PLANK)
PW, PL = 139.7, 1524.0          # plank 5.5 in x 60 in
CAP, GAP = 76.0, 11.0           # letter cap height and the gap between letters
PITCH = CAP + GAP
WORD_GAP = 64.0                 # extra space between MERRY and CHRISTMAS
PRICE = 149.0
PLANK_COST = 16.0               # ESTIMATE: 1x6 x 5 ft pine porch-sign blank, sanded, from a blank supplier
HW_COST = 1.60                  # ESTIMATE: 1 oz exterior wood glue (Titebond II type) + printed spacing card
BOX = 9.0                       # ESTIMATE: flat mailer for the letter strips + the plank supplier's long carton share
LEAN = 7.0                      # degrees the plank leans back against the wall
STRIPS = (("merry", "MERRY"), ("chris", "CHRIS"), ("t", "T"), ("mas", "MAS"))


_CACHE = {}


def strip(word):
    key = (word, CAP, PITCH)
    if key not in _CACHE:
        _CACHE[key] = X.one_piece_column(word, X.FONT_HEAD, CAP, PITCH, bar=6.0)
    return _CACHE[key]


def layout():
    """(name, word, geometry, top y on the plank measured down from the plank top)."""
    out, y = [], 0.0
    heights = {w: strip(w)[1] for _, w in STRIPS}
    total = sum(heights.values()) + WORD_GAP + GAP * (len(STRIPS) - 1)
    y = (PL - total) / 2
    for name, w in STRIPS:
        g, h = strip(w)
        out.append((name, w, g, y))
        y += h + (WORD_GAP + GAP if w == "MERRY" else GAP)
    return out


def plank_pose_point(lx, ly, lz):
    """World point of plank-local (x, y, z) (x across, y up the plank, z out of the front face)."""
    a = math.radians(90 - LEAN)
    # upright pose rotated about X by (90 - LEAN): local y -> (0, cos a, sin a), local z -> (0, -sin a, cos a)
    return (lx, ly * math.cos(a) - lz * math.sin(a), ly * math.sin(a) + lz * math.cos(a))


@product
def christmas_porch_sign():
    rot = (90 - LEAN, 0, 0)
    y0 = 40.0                                         # plank bottom-back corner sits here (world y)
    lay = layout()
    parts = [Part("plank", PLANK, G.rect(PW, PL), cut=False,
                  poses=[Pose((-PW / 2, y0, 0.0), rot)],
                  note="Bought pine 1x6 x 5 ft blank (not lasered). Outline = reference for the letter spacing.")]
    org = parts[0].poses[0].loc                       # plank origin = its back-bottom-left corner
    for name, w, g, top in lay:
        b = g.bounds
        sh = affinity.translate(g, -b[0], -b[1])
        h = b[3] - b[1]
        # strip lower-left on the plank face: centred across, its top `top` mm below the plank top
        lx, ly = PW / 2 + b[0], PL - top - h         # letters' centre line on the plank's centre line
        p = plank_pose_point(lx, ly, tp)
        parts.append(Part(name, MAT, sh, poses=[Pose((org[0] + p[0], org[1] + p[1], org[2] + p[2]), rot)],
                          note=f"Walnut 3.2 cut-out '{w}', letters stacked vertically as one connected piece; "
                               "glued to the plank."))
    comps = scene(y0)
    prod = Product(
        SLUG, "Merry Christmas Porch Sign", PRICE, "christmas",
        f"Porch leaner, {PW:.0f} W x {PL:.0f} H x {tp + t:.0f} mm ({PW / 25.4:.1f} x {PL / 25.4:.0f} x "
        f"{(tp + t) / 25.4:.2f} in): bought unfinished pine 1x6 x 5 ft plank with \"MERRY CHRISTMAS\" running top to "
        f"bottom in {CAP:.0f} mm ({CAP / 25.4:.1f} in) cut-out walnut letters (4 one-piece strips, customer-glued).",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["1 x unfinished pine board 1x6 x 5 ft (5.5 x 60 x 3/4 in), sanded - bought blank, shipped by the "
                  "blank supplier", "1 x 1 oz bottle exterior wood glue (Titebond II type)",
                  "1 x printed spacing card (full-size marks for the strip tops)"],
        assembly=["Lay the plank face up. Lay the four walnut strips on it top to bottom: MERRY, CHRIS, T, MAS. "
                  "Centre them across the board and set the gaps with the spacing card (MERRY's top "
                  f"{lay[0][3]:.0f} mm from the top end; one letter gap between CHRIS, T and MAS; a bigger gap "
                  "after MERRY). Mark each strip's top with a pencil.",
                  "Glue one strip at a time: thin beads of glue on the back of each letter (not the joining bars), "
                  "press it down on its marks, and wipe any squeeze-out with a damp cloth. Lay a flat board with a "
                  "few books on top for 1 hour.",
                  "Optional for outdoors: once dry, spray two coats of clear exterior (spar) varnish over the "
                  "whole board.",
                  "Lean it beside the door, out of standing water."],
        sample_text="MERRY / CHRISTMAS (vertical)", personalization="None (stock item). A family name could "
                    "replace MERRY in the same one-piece style.",
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {PLANK: PLANK_COST}
    cut_in = sum(p.shape.boundary.length for p in parts if p.cut) / 25.4
    return X.finish(prod, PRICE, HEAD.replace("{cut}", f"{cut_in:.0f}"), TOUCH, box=BOX,
                    market="5 ft wooden porch-leaner Christmas signs sell for about $70-180 on Etsy; layered "
                           "cut-letter ones sit at the top of that range",
                    hw_note="(glue, spacing card) ")


def scene(y0):
    a = math.radians(90 - LEAN)
    wall = y0 + PL * math.cos(a) + 0.5               # the plank's top back edge rests on the wall
    door_x0, door_w, door_h = 230.0, 915.0, 2030.0
    df = wall - 45.0                                 # door front face
    return [
        Component("porch_floor", "box", (1500.0, 700.0, 30.0), "oak_photo", [Pose((-380.0, wall - 700.0, -30.0))]),
        Component("house_wall", "box", (1500.0, 40.0, 2250.0), "ivory_photo", [Pose((-380.0, wall, 0.0))]),
        Component("door", "box", (door_w, 45.0, door_h), "navy_photo", [Pose((door_x0, df, 0.0))]),
        Component("door_panel", "box", (door_w - 220.0, 8.0, 700.0), "navy_photo",
                  [Pose((door_x0 + 110.0, df - 8.0, 200.0)), Pose((door_x0 + 110.0, df - 8.0, 1050.0))]),
        Component("door_casing", "box", (80.0, 60.0, door_h + 80.0), "ivory_photo",
                  [Pose((door_x0 - 80.0, wall - 60.0, 0.0)), Pose((door_x0 + door_w, wall - 60.0, 0.0))]),
        Component("door_head", "box", (door_w + 160.0, 60.0, 80.0), "ivory_photo", [Pose((door_x0 - 80.0, wall - 60.0, door_h))]),
        Component("door_knob", "cyl", (30.0, 60.0), "brass", [Pose((door_x0 + 90.0, df, 980.0), (90, 0, 0))]),
        Component("wreath", "torus", (200.0, 64.0), "forest_photo",
                  [Pose((door_x0 + door_w / 2, df - 70.0, 1520.0), (90, 0, 0))]),
        Component("wreath_bow", "torus", (42.0, 15.0), "velvet",
                  [Pose((door_x0 + door_w / 2 + s * 40.0, df - 140.0, 1305.0), (90, 0, s * 30)) for s in (-1, 1)]),
    ]


HEAD = """Round 14 profit kit. Concept text: "a tall bought pine porch-leaner plank (5 ft) engraved vertically MERRY CHRISTMAS, beside a front door with a wreath". No concept picture yet; built from the text.

**Changed from the concept, for profit: the letters are CUT, not engraved.** At the COSTING.md engraving rate ($1/sq in of each block's box) two vertical columns of 3 in letters would be ~$120-150 of engraving on their own (one 76 mm MERRY alone bills ~44 sq in set horizontally), and a 60 in plank needs a pass-through laser most shops do not have. Instead the bought plank is not lasered at all, and the words are four one-piece walnut 3.2 mm strips (MERRY, CHRIS, T, MAS: CHRISTMAS is longer than the 508 mm sheet, and a T's stem cannot be bridged straight down to an M's top, so it splits there too; the splits fall in normal letter gaps). Each strip is ONE connected piece: every letter is joined to the next by a 6 mm upright bar where both letters have wood (the bar positions are found automatically). Walnut on pale pine reads from the street.

Cut length is the main cost (~{cut} in of 3 mm cut). Letter size is the lever: 76 mm (3 in) caps reach 50% at $149 (47% at $139); 68 mm caps would reach 51% at $139.

Andrew's decision: (1) confirm the $149 price (porch leaners with layered letters sell $90-180), or drop to 68 mm letters at $139, or sell a LETTERS-ONLY kit (no plank, $89) for buyers who have a board; (2) a test strip to check the 6 mm bars and the glue-up on rough pine."""

TOUCH = [
    ("Cut the 4 walnut letter strips; pack flat with the glue and the spacing card", "Fabricator (Pololu)",
     "One material, no engraving, no finish. The 4 strips nest on one 12 x 20 in sheet."),
    ("Pine 1x6 x 5 ft blank", "Blank supplier, drop-shipped to the customer", "Sanded, square ends; long carton"),
    ("Glue", "Hardware supplier / fabricator stock", "1 oz exterior wood glue"),
    ("Glue the strips on (+ optional spar varnish)", "Customer", "~15 minutes plus drying"),
    ("Two-box shipping (letters + plank)", "Andrew (order routing)",
     "Two shipments per order; a supplier that stocks the plank and ships both removes it"),
]
