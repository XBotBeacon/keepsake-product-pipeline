"""Round 13 Christmas kit #140: magic elf door - a small walnut arched door, cut-out window panes, "NORTH POLE ENTRANCE".

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 140 (no concept picture yet; built from the text).

Profit-first: one walnut 3.2 door (arched top, a 4-pane arched window cut right through, two strap hinges
and the text engraved) + a small round knob disc from the same sheet that the customer glues on.
It leans against a baseboard; 2 clear bumper dots stop it sliding.

World: door centred on x = 0, bottom back edge on y = 0, z = 0, leaning back LEAN degrees, mm.
"""
import math

from shapely.geometry import Point
from shapely.ops import unary_union

import geom as G
import r13_xmas_a as X
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "elf-door"
MAT = "walnut_3"
t = T(MAT)
W, H = 120.0, 190.0
LEAN = 8.0
LINE1, LINE2 = "NORTH POLE", "ENTRANCE"
CAP1, CAP2 = 8.0, 7.0
KNOB_R = 7.0
KNOB = (W - 17.0, 104.0)
PRICE = 37.0
HW_COST = 0.20              # ESTIMATE: 2 clear bumper dots + a glue dot for the knob


def door_shape():
    door = G.arch_top(W, H, 0, 0)
    # arched 4-pane window: arch-topped opening minus a 5 mm cross of mullions
    ww, wh, wx, wy = 60.0, 50.0, (W - 60.0) / 2, 120.0
    win = G.arch_top(ww, wh, wx, wy)
    cross = unary_union([G.rect(5.0, wh + 10, W / 2 - 2.5, wy - 5), G.rect(ww + 10, 5.0, wx - 5, wy + 18.0)])
    panes = X.smooth(win.difference(cross), 1.2)
    return door.difference(panes)


def hinge(y):
    """Strap hinge on the left edge: tapered strap + round knuckle + 2 'nails' (left as wood)."""
    strap = X.poly([(0, y - 3.6), (23, y - 2.2), (26, y), (23, y + 2.2), (0, y + 3.6)])
    nails = unary_union([Point(x, y).buffer(1.0) for x in (9.0, 18.0)])
    return unary_union([strap, G.rect(4.5, 10.0, 0, y - 5.0)]).difference(nails)


def engraving():
    g = [X.bold_text(LINE1, "sans_bold", CAP1, W / 2 - 4, 70.0, "center", 0.8),
         X.bold_text(LINE2, "sans_bold", CAP2, W / 2 - 4, 55.0, "center", 1.4),
         hinge(30.0), hinge(140.0)]
    return unary_union(g).intersection(door_shape().buffer(-1.0))


HEAD = f"""Round 13 profit kit. Concept text: "a small walnut arched "magic elf door" with cut-out window panes and an engraved "NORTH POLE ENTRANCE", leaning against a baseboard with tiny boots beside it". No concept picture yet; built from the text.

Design: one walnut 3.2 door, {W:.0f} x {H:.0f} mm (4.7 x 7.5 in), arched top. The 4-pane arched window is cut right through (cut, not engraved). Engraved: NORTH POLE ({CAP1:.0f} mm bold caps) / ENTRANCE ({CAP2:.1f} mm) and two strap hinges, all solid fills with >= 2 mm strokes. The knob is a {2 * KNOB_R:.0f} mm walnut disc cut from the same sheet; the customer sticks it on with the glue dot. The boots in the concept are props, not part of the kit.

Test cut: confirm the 5 mm window mullions feel sturdy in 3.2 mm walnut ply."""

TOUCH = [
    ("Cut door + knob (walnut 3.2), engrave, pack flat with 2 bumper dots + glue dot", "Fabricator (Pololu)",
     "One material, comes off the laser finished. Stock SKU; 8 doors per sheet."),
    ("Bumper dots, glue dot", "Hardware supplier / fabricator stock", "Standard clear 8 mm bumpers, glue dots"),
    ("Assembly: stick the knob on, lean the door on the baseboard", "Customer", "30 seconds"),
    ("Personalised name (optional upsell, e.g. 'THE MILLERS' under ENTRANCE)", "Andrew per order",
     "Not in the concept; leave it out to keep zero touches"),
]


@product
def elf_door():
    shape = door_shape()
    eng = engraving()
    a = math.radians(LEAN)
    rot = (90.0 - LEAN, 0, 0)
    door_pose = Pose((-W / 2, 0.0, 0.0), rot)
    # knob disc: on the front face (local z = t) at KNOB, same lean
    kx, ky = KNOB
    # place the disc by its own lower-left corner in the door's frame: corner (kx - r, ky - r, t)
    cx, cy = kx - KNOB_R, ky - KNOB_R
    knob_loc = (-W / 2 + cx, cy * math.sin(a) - t * math.cos(a), cy * math.cos(a) + t * math.sin(a))
    parts = [
        Part("door", MAT, shape, engrave=eng, poses=[door_pose],
             note="Arched elf door: window panes cut through; NORTH POLE ENTRANCE, and hinges engraved."),
        Part("knob", MAT, G.circle(KNOB_R, KNOB_R, KNOB_R, 48), poses=[Pose(knob_loc, rot)],
             note="Door knob disc, glued on by the customer (glue dot supplied)."),
    ]
    bb_y = 100.0 * math.tan(a)                        # baseboard front face, where the door rests on its top edge
    comps = [Component("baseboard", "box", (300.0, 16.0, 100.0), "cream", [Pose((-150.0, bb_y, 0.0))]),
             Component("bumper_dot", "cyl", (4.0, 1.0), "rubber",
                       [Pose((sx * 40.0, 100.0 * math.tan(a) - 0.2, 99.0), (90, 0, 0)) for sx in (-1, 1)])]
    summary = (f"Magic elf door, {W:.0f} W x {H:.0f} mm H x {t:.1f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in): an arched walnut "
               "door with a cut-out 4-pane window, engraved NORTH POLE ENTRANCE, and hinges, plus a glue-on "
               "knob. Leans against a baseboard. 2 pieces.")
    prod = Product(
        SLUG, "Magic Elf Door", PRICE, "christmas", summary, parts, components=comps,
        camera="front_3q", stand="table", priority=1,
        hardware=["2 x clear self-adhesive bumper dots 8 mm (back of the door, where it touches the baseboard)",
                  "1 x glue dot 10 mm (for the knob)"],
        assembly=["Peel the glue dot onto the back of the round knob and press it onto the door, on the right, level "
                  "with the top hinge.",
                  "Stick the two bumper dots on the back of the door about two-thirds of the way up.",
                  "Lean the door against a baseboard (bottom edge on the floor) on Christmas Eve, or all of December."],
        sample_text=f"{LINE1} {LINE2}", personalization="None (stock item).",
    )
    prod._hw_cost = HW_COST
    return X.finish(prod, PRICE, HEAD, TOUCH,
                    market="wooden elf / fairy doors sell for about $20-45 on Etsy", hw_note="(bumper + glue dots) ")
