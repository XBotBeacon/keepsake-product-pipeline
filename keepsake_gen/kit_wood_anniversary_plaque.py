"""Profit kit (round 11, #110): "wood" (5th) anniversary plaque - a tree growing from its own rings.

Concept: 09_Ideabook/concepts/round11/110-fifth-anniversary.png (round11/PROMPT.md concept 110).

NO laser-cut parts. The plaque is a BOUGHT solid walnut blank, 8 x 10 x 3/4 in, square edges
(`walnut_plaque_8x10`, ~$12 ESTIMATE, trophy-shop / wholesale stock). The fabricator engraves the top (front)
face only: a full, leafy tree (traced Codex silhouette, art/wood-anniversary-plaque/tree.png, FIX
2026-10-30 for audit 110 'sparse twigs') whose trunk drops onto YEARS concentric growth rings,
and the line "5 YEARS — WOOD — J & M". The plaque stands on its own 19 mm edge (felt pads under it).

Parameters: YEARS (number of rings and the "N YEARS" text, 1-12), WORD ("WOOD", the traditional gift) and
NAMES ("J & M").
World: plaque stood on a mantel, front face toward -Y, bottom at z = 0, centred on x = 0, mm.
"""
import math
import random

from shapely.geometry import LineString
from shapely.ops import unary_union

import geom as G
import r10_art as A
import r11_life as L
from builders import upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "wood-anniversary-plaque"
YEARS = 5
WORD = "WOOD"
NAMES = "J & M"
FONT = "serif_book"
PW, PH, PT = 203.2, 254.0, 19.0          # 8 x 10 x 3/4 in
BLANK = "walnut_plaque_8x10"
BLANK_COST = 12.00   # ESTIMATE: solid walnut plaque blank 8 x 10 x 3/4 in, square edge, wholesale (find a supplier)
HW_COST = 0.30       # ESTIMATE: 2 felt pads $0.10, care card + bag $0.20
LW = 0.8                 # ring line width (was 0.45 mm: too faint to read)
TREE_W = 108.0           # traced tree width, mm
TREE_GAP = 4.5           # trunk foot to outer ring: keeps the tree and rings separate engraving blocks
RING_CX, RING_CY = PW / 2, 73.0
RING_R0, RING_STEP = 9.0, 6.6


def tree(cx, base, seed=11):
    """Fine-line tree: tapered limbs (stroke widths 3.2 -> 0.45 mm) with small filled leaves at the twigs."""
    rnd = random.Random(seed)
    out, leaves = [], []

    def grow(x, y, ang, length, w, d):
        x2, y2 = x + length * math.cos(math.radians(ang)), y + length * math.sin(math.radians(ang))
        out.append(LineString([(x, y), (x2, y2)]).buffer(w / 2, cap_style="round", quad_segs=4))
        if d == 0:
            leaves.append(A.place(A.lens(5.0, 0.40), x2, y2, ang + rnd.uniform(-20, 20)))
            return
        if d <= 1:                                   # side leaves along the outer twigs
            for f in (0.5,):
                px, py = x + (x2 - x) * f, y + (y2 - y) * f
                leaves.append(A.place(A.lens(4.6, 0.42), px, py, ang + rnd.choice((-1, 1)) * rnd.uniform(35, 60)))
        spread = 26 + rnd.uniform(-4, 6)
        for k in (-1, 1):
            grow(x2, y2, ang + k * spread + rnd.uniform(-6, 6), length * rnd.uniform(0.72, 0.80),
                 max(w * 0.66, LW), d - 1)

    trunk_top = base + 26.0
    out.append(G.rect(4.0, 26.0 + 1.0, cx - 2.0, base - 1.0))
    for k, (a, ln_) in enumerate(((132, 23), (90, 25), (48, 23))):
        grow(cx, trunk_top, a + rnd.uniform(-3, 3), ln_, 2.6, 4)
    # root flare into the rings
    out.append(LineString([(cx - 6.0, base), (cx - 2.2, base + 6.0)]).buffer(0.9))
    out.append(LineString([(cx + 6.0, base), (cx + 2.2, base + 6.0)]).buffer(0.9))
    return unary_union(out + leaves)


def leafy_tree(cx, foot_y):
    """Traced leafy tree (solid filled silhouette, webs >= 2 mm), trunk foot centred at (cx, foot_y)."""
    from shapely import affinity
    from trace_art import art
    g = art("wood-anniversary-plaque/tree", width=TREE_W, cx=cx, cy=0.0)
    g = affinity.translate(g, 0.0, foot_y - g.bounds[1])
    return G.drop_small_holes(g, 1.5) if hasattr(G, "drop_small_holes") else g


def engrave(years=YEARS, word=WORD, names=NAMES):
    if not 1 <= years <= 12:
        raise ValueError("YEARS must be 1-12")
    step = RING_STEP if years <= 5 else RING_STEP * 5 / years
    rings = [L.ring_line(RING_CX, RING_CY, RING_R0 + i * step, LW * (1.6 if i == years - 1 else 1.0))
             for i in range(years)]
    r_out = RING_R0 + (years - 1) * step
    g = [leafy_tree(RING_CX, RING_CY + r_out + LW / 2 + TREE_GAP)] + rings
    unit = "YEAR" if years == 1 else "YEARS"
    g.append(G.text(f"{years} {unit} — {word} — {names}", FONT, 7.4, PW / 2, 24.0, "center", 0.6, max_w=PW - 40))
    out = unary_union(g)
    assert out.within(G.rect(PW, PH).buffer(-10.0)), "art runs off the plaque"
    return out


NOTES = "FIX 2026-10-30 (audit 110, fidelity 3: concept tree is full and leafy, render was sparse twigs). The tree is now a traced Codex silhouette (art/wood-anniversary-plaque/tree.png -> trace_art.py): a solid trunk, spreading limbs and ~150 filled leaves, 108 mm wide, all webs >= 2 mm. The growth rings are 0.8 mm (were 0.45 mm and vanished in photos) and sit 4.5 mm below the trunk foot so tree and rings engrave as two blocks (one combined block would bill the whole empty bounding box).\n\nPRICE (a guess; costing.py rates, batch of 10): **$95, was $79.** A filled leafy tree is ~$12 more engraving than the old twigs, so at $79 the fixed kit was 36.8%. The tree was first shrunk (118 -> 108 mm) before raising the price. Cost: walnut plaque blank $12.00 (ESTIMATE) + engraving $27.43 + pads/card $0.30 + box $4 + card fee $3.06 = $46.79, **50.7% margin at $95** (old kit: $38.29, 51.5% at $79). Etsy walnut anniversary plaques run ~$45-100, so $95 is at the top; a leafy tree is what that price buys.\n\n**Bought blank (kept, as the audit says: find the plaque supplier).** A 3/4 in solid plaque is not a flat-sheet job, so Pololu is not the route. Route: **Abbott Trophies (953 E Sahara, Las Vegas)** stocks walnut plaque blanks and engraves customer and stock blanks (they are in the cost model vendor list as the bought-blank engraver); ask them to supply AND engrave the 8 x 10 x 3/4 in square-edge blank, so it is one vendor. Backup: a trophy-supply wholesaler blank, shipped to Abbott.\n\n**Vendor split.** No Pololu or Ponoko parts: the only made part is the engraved bought plaque, so the whole product goes to one object engraver (Abbott Trophies), which also packs it with the pads and card.\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Plaque blanks | Hardware supplier (wholesale blank) | Shipped to the engraver |\n| Engrave, pack with pads + card, ship | Abbott Trophies (supplies + engraves the blank) | Engrave only, no finishing |\n| Per-order NAMES / YEARS: edit, run `python run_kits.py wood-anniversary-plaque`, send the SVG | Andrew (~3 min) | A web order form that writes the parameters removes it |\n| Pads on, stand it up | Customer | 1 minute |\n"


@product
def wood_anniversary_plaque(years=YEARS, word=WORD, names=NAMES):
    plaque = Part("walnut_plaque", BLANK, G.rect(PW, PH), engrave=engrave(years, word, names), cut=False,
                  thickness=PT, poses=[upright(-PW / 2, PT / 2, 0.0)],
                  note="BOUGHT 8 x 10 x 3/4 in walnut plaque blank; engrave the front (top) face only, grain "
                       "vertical (green outline = the blank, for alignment).")
    comps = [Component("felt_pad", "cyl", (5.0, 0.01), "rubber", [Pose((x, 0.0, 0.0)) for x in (-70.0, 70.0)])]
    text = f"{years} YEARS — {word} — {names}"
    summary = (f"Wood anniversary plaque, {PW:.0f} x {PT:.0f} x {PH:.0f} mm (8 x 3/4 x 10 in): a bought solid walnut "
               f"plaque engraved with a full leafy tree above {years} growth rings and \"{text}\"; it stands on "
               "its own edge.")
    prod = Product(
        SLUG, "Wood Anniversary Tree Plaque", 95, "anniversary", summary, [plaque], components=comps,
        camera="front_3q", priority=1,
        hardware=["1 x solid walnut plaque blank 8 x 10 x 3/4 in (wholesale), engraved",
                  "2 x felt pads 8 mm"],
        assembly=["Stick the two felt pads under the bottom edge, near the corners.",
                  "Stand it on a shelf or mantel (or lean it on the wall behind). Dust with a dry cloth; a little "
                  "furniture wax now and then keeps the walnut rich."],
        sample_text=text,
        personalization="YEARS (1-12: the number of growth rings and the 'N YEARS' text), WORD (the traditional "
                        "gift, default WOOD) and NAMES (default J & M; up to ~16 characters, the line shrinks to fit).",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {BLANK: BLANK_COST}
    prod._max_mm = PH
    return prod
