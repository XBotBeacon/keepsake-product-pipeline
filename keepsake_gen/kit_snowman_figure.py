"""Round 14 profit kit #164: flat-pack birch snowman (2 cross-slotted pieces) with an engraved dark top hat,
scarf, buttons, coal face and carrot nose.

2026-10-29 AUDIT FIX (AUDIT_5 #162): (1) the buttons existed but sat behind the side piece; the side piece is now
only the bottom ball, so three coal buttons run down the middle ball in plain view; (2) a real carrot nose (long
tapered carrot with ridge nicks) and a coal smile; (3) a proper knitted scarf: a band round the neck with knit stripes,
a knot and two tails with fringes; (4) maple -> Baltic birch and the walnut hat overlays -> the hat is ENGRAVED dark
on the front piece (with a birch hat band), so the kit is one material, one Pololu order. Engrave only, no extra
parts. Backup: _replaced/kit_snowman_figure_pre_fix.py.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 164: a flat-pack maple snowman (2 cross-slotted
pieces) with a walnut top hat overlay and an engraved scarf and buttons, on a windowsill.

Parts (2 pieces, 1 material, no hardware):
  front   birch 3: the full snowman seen from the front - three balls and the hat silhouette on
          top. Engraved on the front face: the top hat (solid, with a birch band), a knitted scarf, three
          coal buttons, coal eyes and smile and a carrot nose. A slot runs UP from the bottom to half the side
          piece's height.
  side    birch 3: the snowman's bottom ball seen from the side, with a slot DOWN from the top. It crosses
          the front at 90 degrees so the figure stands on its own (flat foot on both pieces).
World: the snowman standing on a painted windowsill in front of a window, front toward -Y, mm.
"""
from shapely import affinity
from shapely.ops import unary_union

import geom as G
import r14_xmas as X
from builders import T, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "snowman-figure"
MAT = "birch_3"        # was maple_3 + walnut_3 hat overlays (neither is Pololu stock)
t = T(MAT)
PRICE = 36.0
HW_COST = 0.10        # ESTIMATE: 4 felt dots
# balls: (centre y, radius)
BALLS = [(27.0, 33.0), (80.0, 25.0), (121.0, 18.0)]
HAT_BRIM = (44.0, 5.0)          # width, height
HAT_CROWN = (28.0, 27.0)
SIDE_TOP = BALLS[0][0] + BALLS[0][1]          # side piece = the bottom ball only (keeps the buttons in view)
SLOT_H = SIDE_TOP / 2


def balls(which):
    return unary_union([G.circle(0, y, r, 128) for y, r in which])


def hat_shape():
    """Top hat silhouette, sitting with the brim's underside at y = 0, centred on x = 0."""
    bw, bh = HAT_BRIM
    cw, ch = HAT_CROWN
    brim = G.rrect(bw, bh, 2.0, -bw / 2, 0.0)
    crown = G.rrect(cw, ch + 2.0, 2.0, -cw / 2, bh - 2.0)
    return X.smooth_join(unary_union([brim, crown]), 0.8)


def hat_y():
    y, r = BALLS[2]
    return y + r - 6.0                         # brim sits low on the head


def front_shape():
    g = unary_union([balls(BALLS), affinity.translate(hat_shape(), 0, hat_y())])
    g = X.smooth_join(g, 2.0).intersection(G.rect(400, 400, -200, 0.0))          # flat foot at y = 0
    slot = G.rect(t + SLOT_CLEARANCE, SLOT_H, -(t + SLOT_CLEARANCE) / 2, -1.0)
    return g.difference(slot)


def side_shape():
    g = X.smooth_join(balls(BALLS[:1]), 2.0).intersection(G.rect(400, 400, -200, 0.0))
    slot = G.rect(t + SLOT_CLEARANCE, SIDE_TOP - SLOT_H + 1.0, -(t + SLOT_CLEARANCE) / 2, SLOT_H)
    return g.difference(slot)


def scarf():
    """Knitted scarf: a band round the neck with two knit-stripe gaps, a knot on the viewer's left and two tails
    (one long, one short) with 3-notch fringes. Filled engraving; every stroke and gap >= 2 mm."""
    y_neck = BALLS[1][0] + BALLS[1][1] - 3.0
    band = affinity.rotate(G.rrect(42.0, 9.0, 3.5, -21.0, y_neck - 4.5), 5, origin=(0, y_neck))
    kx, ky = -12.0, y_neck - 4.0
    knot = G.ellipse(kx, ky, 4.6, 4.2)
    # two tails hanging from the knot, splayed, with a 2.5 mm gap between them
    tail1 = X.poly([(kx - 5.0, ky - 2.5), (kx + 0.5, ky - 2.5), (kx - 2.5, ky - 25), (kx - 9.5, ky - 24)], 1)
    tail2 = X.poly([(kx + 3.0, ky - 3.0), (kx + 8.0, ky - 4.0), (kx + 8.5, ky - 20), (kx + 2.5, ky - 21)], 1)
    fringe = []
    for (x0, y0, ang) in ((kx - 10.0, ky - 28.6, -8), (kx + 2.2, ky - 25.0, 2)):
        fr = unary_union([G.rect(2.0, 4.0, x0 + 2.8 * i, y0) for i in range(3)])
        fringe.append(affinity.rotate(fr, ang, origin=(x0 + 3.8, y0 + 4.0)))
    g = unary_union([band, knot, tail1, tail2] + fringe)
    # knit stripes: two gaps across the band (right of the knot) and one across each tail
    stripes = unary_union(
        [affinity.rotate(G.rect(2.0, 14.0, x, y_neck - 7.0), 5, origin=(0, y_neck)) for x in (0.0, 8.0)]
        + [affinity.rotate(G.rect(12.0, 2.0, kx - 12.0, ky - 15.0), -8, origin=(kx - 6.0, ky - 14.0)),
           affinity.rotate(G.rect(10.0, 2.0, kx + 0.5, ky - 13.0), 3, origin=(kx + 5.5, ky - 12.0))])
    return g.difference(stripes)


def hat_engrave():
    """The top hat engraved solid (dark), with a 3 mm birch hat band left unengraved; in front-piece coords."""
    bw, bh = HAT_BRIM
    cw, ch = HAT_CROWN
    hat = affinity.translate(hat_shape(), 0, hat_y()).buffer(-1.0)
    band = G.rect(cw + 4.0, 3.2, -cw / 2 - 2.0, hat_y() + bh + 1.0)
    return hat.difference(band)


def face_and_buttons():
    y, r = BALLS[2]
    eyes = [G.ellipse(s * 6.0, y + 4.0, 2.4, 2.7, 32) for s in (-1, 1)]
    nose = X.poly([(-1.5, y + 1.0), (-1.5, y - 5.0), (16.0, y - 2.6)], 1).buffer(0.3)     # long tapered carrot
    nose = nose.difference(unary_union([G.rect(0.8, 2.2, x, y + 1.6 - 0.18 * x) for x in (4.0, 8.5)]))  # ridge nicks
    smile = [G.circle(5.6 * k, y - 9.5 + 0.18 * (5.6 * k) ** 2 / 4.0, 1.25, 20) for k in (-2, -1, 0, 1, 2)]
    by, br = BALLS[1]
    buttons = [G.circle(0.0, by + dy, 3.3, 40) for dy in (8.0, -2.5, -13.0)]                  # down the middle ball
    return unary_union(eyes + [nose] + smile + buttons)


@product
def snowman_figure():
    front = front_shape()
    side = side_shape()
    hat = hat_shape()
    eng = unary_union([hat_engrave(), scarf(), face_and_buttons()]).intersection(front.buffer(-1.0))
    fb = front.bounds
    sb = side.bounds
    W, H = fb[2] - fb[0], fb[3] - fb[1]
    D = sb[2] - sb[0]
    # front piece in the XZ plane, centred on y = 0
    p_front = Part("front", MAT, affinity.translate(front, -fb[0], 0), engrave=affinity.translate(eng, -fb[0], 0),
                   poses=[upright(fb[0], t / 2, 0.0)],
                   note="Birch 3 snowman front: cut + engraved hat, scarf, buttons, eyes, smile and carrot nose "
                        "(front face). Slot up from the bottom.")
    p_side = Part("side", MAT, affinity.translate(side, -sb[0], 0),
                  poses=[Pose((-t / 2, sb[0], 0.0), (90, 0, 90))],
                  note="Birch 3 snowman side piece (bottom ball): slot down from the top; crosses the front.")
    sill_w, sill_d, win_h = 250.0, 96.0, 205.0
    comps = [
        Component("sill", "box", (sill_w, sill_d, 22.0), "ivory_photo", [Pose((-sill_w / 2, -sill_d / 2 - 6, -22.0))]),
        Component("sill_nose", "box", (sill_w + 24, 22.0, 8.0), "ivory_photo", [Pose((-sill_w / 2 - 12, -sill_d / 2 - 20, -8.0))]),
        Component("window_glass", "box", (sill_w - 36, 4.0, win_h), "glass", [Pose((-sill_w / 2 + 18, 44.0, 0.0))]),
        Component("window_frame_side", "box", (20.0, 34.0, win_h), "ivory_photo",
                  [Pose((-sill_w / 2 + 2, 38.0, 0.0)), Pose((sill_w / 2 - 22, 38.0, 0.0))]),
        Component("window_rail", "box", (sill_w - 36, 26.0, 14.0), "ivory_photo", [Pose((-sill_w / 2 + 18, 40.0, 0.0))]),
        Component("felt_dot", "cyl", (4.0, 0.3), "rubber",
                  [Pose((s * 14.0, 0.0, -0.3)) for s in (-1, 1)] + [Pose((0.0, s * 14.0, -0.3)) for s in (-1, 1)]),
    ]
    prod = Product(
        SLUG, "Flat-Pack Snowman", PRICE, "christmas",
        f"Snowman figure, {W:.0f} W x {D:.0f} D x {H:.0f} mm H ({W / 25.4:.1f} x {D / 25.4:.1f} x {H / 25.4:.1f} in): "
        "two cross-slotted birch 3 mm pieces with an engraved top hat, knitted scarf, coal buttons and face and a "
        "carrot nose. 2 pieces; slots together, no glue.",
        [p_front, p_side], components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["4 x self-adhesive felt dots 8 mm (under the foot)"],
        assembly=["Hold the front piece upright (scarf toward you). Slide the side piece's top slot DOWN onto the front "
                  "piece's bottom slot until both feet are level - the side piece runs front to back.",
                  "Stick the 4 felt dots under the cross-shaped foot and stand him on the windowsill or mantel. "
                  "To store, slide the pieces apart and keep them flat."],
        sample_text="(no text)", personalization="None (stock item). Optional later: a name on the scarf tail.",
    )
    prod._hw_cost = HW_COST
    return X.finish(prod, PRICE, HEAD, TOUCH, box=3.0,
                    market="wooden snowman shelf-sitters and flat-pack figures sell for about $22-45 on Etsy",
                    hw_note="(felt dots) ")


HEAD = """Round 14 profit kit. Concept text: "a flat-pack maple snowman (2 cross-slotted pieces) with a walnut top hat overlay and an engraved scarf and buttons, on a windowsill". No concept picture yet; built from the text.

**AUDIT FIX 2026-10-29 (AUDIT_5 #162).** (1) **Buttons:** the old model had them, but they sat on the centre line right behind the side piece, so no view showed them. The side piece is now only the bottom ball (still a cross-shaped foot), and three 6.6 mm coal buttons run down the middle ball in plain view. (2) **Face:** a long tapered carrot nose with two ridge nicks and a five-dot coal smile, instead of a dash. (3) **Scarf:** a knitted band round the neck with knit stripes, a knot and two tails with fringes, instead of a blocky polygon. All engraving only, no extra parts (the audit's condition); the twig arms stay dropped. (4) **Sourcing:** maple -> Baltic birch, and the two walnut hat overlays are replaced by the hat ENGRAVED solid dark on the front piece with a 3 mm birch hat band, as the audit suggested, so the kit is one material.

**Vendor split:** everything at **Pololu** (birch 3 mm, cut + engrave); no Ponoko order, no glue. Felt dots from fabricator stock.

Design: two birch 3 mm pieces cross-slot at 90 degrees. The FRONT piece is the whole snowman (three balls, hat silhouette); the SIDE piece is only the bottom ball, so it gives the figure a cross-shaped foot while leaving the middle ball, head and hat flat for the engraving. The slots are 3.15 mm (material + 0.15). The back of the hat is plain birch (front-only engraving; engraving the back too would add ~$2 and a flip).

Test cut: check the slot fit in birch 3 (the figure should stand without glue)."""

TOUCH = [
    ("Cut + engrave the 2 birch pieces; bag with felt dots, box with a card",
     "Fabricator (Pololu)", "One material (birch 3), no finish; nest ~5 kits per 12 x 20 in sheet."),
    ("Felt dots", "Fabricator stock", "Standard craft item"),
    ("Slot together", "Customer", "1 minute, no tools"),
    ("First article", "Andrew (once)", "Check the slot fit; after that nothing per order (stock item)."),
]
