"""Profit kit (round 11, #117): long walnut coffee-bar sign, engraved coffee branch and "BUT FIRST, COFFEE".

FIX 2026-10-30 (AUDIT_4 #117): the thin outline sprig is replaced by a bold FILLED traced coffee branch
(art/coffee-bar-sign/coffee_branch.png) 88 mm tall, and the words go up to 17 mm caps, so art + text fill the
plank. coffee_branch() below is the old procedural sprig, kept for reference. Previous version:
_replaced/kit_coffee_bar_sign_pre_fix.py.

Concept: 09_Ideabook/concepts/round11/117-coffee-bar-sign.png (round11/PROMPT.md concept 117).

NO laser-cut parts. The sign is a BOUGHT solid walnut plank 16 x 5 x 3/4 in with eased edges; the
fabricator engraves the top (front) face only: a fine-line coffee branch (leaves with veins and
clusters of coffee cherries, our own geometry) on the left and the WORDS on the right.
A sawtooth hanger (customer fits it with its 2 nails) hangs it.

Parameters: WORDS (one line).
World: sign hanging on the wall plane y = PT, front face toward -Y, bottom edge at z = 0, mm.
"""
import math

from shapely.geometry import Point
from shapely.ops import unary_union

import geom as G
import model
import r10_art as A
from builders import upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "coffee-bar-sign"
WORDS = "BUT FIRST, COFFEE"
FONT = "serif_bold"

PW, PH, PT = 406.4, 127.0, 19.0          # 16 x 5 x 3/4 in bought plank
ART_X1 = 122.0                           # right edge of the branch area
TEXT_CAP = 17.0                          # FIX: was 15 mm
ART_H, ART_CX = 88.0, 62.0              # FIX: traced branch, 88 mm tall (was a 0.5 mm line sprig)
LW = 0.5
BLANK_COST = 15.00   # ESTIMATE (same as LITE_VARIANTS.md): walnut plank 16 x 5 x 3/4 in, wholesale
HW_COST = 0.50       # ESTIMATE: sawtooth hanger + 2 nails + care card
model.MATERIALS.setdefault("walnut_plank_16x5_blank", dict(
    t=PT, label="Solid walnut plank 16 x 5 x 3/4 in, eased edges (bought blank; front face engraved only)",
    render="walnut", laser=False))


def cherry_cluster(cx, cy, n, r=3.3, w=LW, seed=0):
    """n round coffee cherries in a tight hex-packed bunch round (cx, cy), each with a blossom-end dot."""
    d = r * 2.1
    hexes = [(0, 0), (1, 0), (0.5, -0.87), (-0.5, -0.87), (-1, 0), (-0.5, 0.87), (0.5, 0.87)]
    rot = math.radians(seed * 37 % 360)
    placed = [(cx + d * (u * math.cos(rot) - v * math.sin(rot)), cy + d * (u * math.sin(rot) + v * math.cos(rot)))
              for u, v in hexes[:n]]
    out = []
    for x, y in placed:
        out.append(A.outline(Point(x, y).buffer(r, quad_segs=12), w))
        out.append(Point(x + r * 0.35, y + r * 0.35).buffer(w * 0.9, quad_segs=6))
    return unary_union(out), placed


def coffee_branch(w=LW):
    """Diagonal coffee branch: a woody stem with opposite pairs of large veined leaves and cherries at the
    leaf nodes. Fits in x 16..ART_X1, y 10..117 (plank coordinates)."""
    stem_pts = [(20.0, 14.0), (42.0, 38.0), (63.0, 60.0), (84.0, 82.0), (104.0, 104.0)]
    stem = A.curve(stem_pts, w * 1.8)
    leaves, holes, cherries = [stem], [], []
    nodes = [((38.0, 34.0), 44, 34.0, 3), ((61.0, 58.0), 40, 32.0, 4), ((84.0, 82.0), 38, 27.0, 3)]
    for (x, y), ang, ll, nc in nodes:
        for side in (1, -1):
            leaves.append(veined_leaf(x, y, 45 + side * ang, ll, w))
        cl, pts = cherry_cluster(x + 3.0, y - 4.0, nc, seed=int(x))
        holes += [Point(p).buffer(3.6) for p in pts]
        cherries.append(cl)
    leaves.append(veined_leaf(104.0, 104.0, 45, 22.0, w))                          # tip leaf
    # the cherries sit in front of the leaves: clear the leaf lines under each cherry
    return unary_union(leaves).difference(unary_union(holes)).union(unary_union(cherries))


def veined_leaf(x, y, ang, length, w=LW):
    """Coffee leaf: lens outline with a midrib and 3 pairs of side veins."""
    body = A.lens(length, 0.40)
    parts = [A.outline(body, w), A.ln([(0, 0), (length * 0.92, 0)], w * 0.9)]
    for k in range(3):
        u = length * (0.22 + 0.2 * k)
        half = length * 0.2 * math.sin(math.pi * u / length) * 0.95
        for s in (1, -1):
            parts.append(A.ln([(u, 0), (u + half * 0.55, s * half * 0.8)], w * 0.7))
    return A.place(unary_union(parts), x, y, ang)


def branch_art():
    """FIX 2026-10-30: traced Codex drawing art/coffee-bar-sign/coffee_branch.png: 7 big FILLED leaves with
    knocked-out veins, 3 clusters of filled cherries with highlights, a woody stem (all >= 2 mm)."""
    from trace_art import art
    g = art("coffee-bar-sign/coffee_branch", height=ART_H, cx=ART_CX, cy=PH / 2)
    return G.drop_small_holes(g, 2.0).buffer(-0.5).buffer(0.5)


def engrave(words=WORDS):
    art = branch_art()
    x1 = art.bounds[2]
    tx = (x1 + PW - 12) / 2
    text = G.text(words, FONT, TEXT_CAP, tx, PH / 2 - TEXT_CAP / 2, "center", 1.0, max_w=PW - x1 - 30)
    return unary_union([art, text])


NOTES = """Profit-designed round 11 kit. Price $69 is a guess (engraved walnut coffee-bar signs retail ~$40-75).

No laser cutting: a bought walnut plank (16 x 5 in, the LITE_VARIANTS plank) engraved on the front face only.

FIX 2026-10-30 (AUDIT_4 #117, fidelity 3, action "make the branch bolder (filled leaves, shaded cherries) and scale it up so the text plus art fill the plank"): the 0.5 mm line sprig is replaced by a traced Codex drawing of the concept's branch: 7 big filled leaves with knocked-out veins, three bunches of filled cherries with crescent highlights, a woody stem, 88 mm tall on the 127 mm plank. BUT FIRST, COFFEE goes from 15 to 17 mm caps and fills the rest of the length. The plank stays 16 in (the concept's ~24 in plank would need a longer blank and box; offer it as an upsell).

Cost (ESTIMATE, COSTING.md method and rates, batch of 10): plank $15.00 (ESTIMATE) + engraving (branch $13.16, words $8.48 at $1/sq in on each block's box) + hanger/card $0.50 + box $4 + card fee = $44.02 per kit, **50.5% margin at $89** (qty 1 the same). A filled branch is billed at its whole box, so it costs ~$8 more than the line sprig; the old $69 price would make ~35%. Price raised to $89 (old: $34.08, 50.6% at $69).

Vendor split: neither Pololu nor Ponoko cuts anything: the bought walnut plank goes from the blank supplier to an engraver that accepts customer blanks (trophy shop; ask Pololu first). No colour acrylic, no paint or stain.

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Planks | Blank supplier (wholesale), shipped to the engraver in cases | Same plank as christmas-village-lite |
| Engrave the front face, pack with the hanger bag, ship | Fabricator or trophy shop (must accept customer-supplied blanks) | |
| Sawtooth hanger | Hardware supplier, drop-shipped to the fabricator | |
| Per-order wording into the SVG | Andrew | The default wording needs no step; custom WORDS: a web order form that re-runs `python run_kits.py coffee-bar-sign` removes it |
| Nail the hanger on the back, hang | Customer (2 minutes) | |
"""


@product
def coffee_bar_sign(words=WORDS):
    plank = Part("walnut_plank", "walnut_plank_16x5_blank", G.rrect(PW, PH, 6.0), engrave=engrave(words), cut=False,
                 poses=[upright(-PW / 2, PT, 0.0)],
                 note="BOUGHT walnut plank 16 x 5 x 3/4 in: engrave the front face only (green outline = the plank, "
                      "for alignment). Grain runs along the length.")
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brass", [Pose((-20.0, PT, PH - 22.0))])]
    summary = (f"Coffee-bar sign, {PW:.0f} x {PH:.0f} x {PT:.0f} mm (16 x 5 x 3/4 in): a bought solid walnut plank "
               f"engraved with a bold filled coffee branch and \"{words}\".")
    prod = Product(
        SLUG, "Coffee Bar Sign", 89, "decor", summary, [plank], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=["1 x solid walnut plank 16 x 5 x 3/4 in (bought blank), engraved",
                  "1 x sawtooth picture hanger 40 mm with 2 nails"],
        assembly=[
            "Lay the sign face down on a towel. Centre the sawtooth hanger on the back, 20 mm below the top edge, "
            "and tap in its two nails.",
            "Hang it on a nail or picture hook in the wall. Wipe with a dry cloth only.",
        ],
        sample_text=words,
        personalization="WORDS (one line, up to ~20 characters; e.g. BUT FIRST, COFFEE or THE DAILY GRIND).",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"walnut_plank_16x5_blank": BLANK_COST}
    prod._max_mm = PW
    return prod
