"""Profit kit (round 11, #107): one-piece birch shamrock door sign, "LUCKY TO BE A MURPHY".

Concept: 09_Ideabook/concepts/round11/107-st-patricks-sign.png (round11/PROMPT.md concept 107).

ONE laser part: a Baltic birch 3 mm shamrock (was maple 3.2, which Pololu does not stock) (three heart leaves + a curved stem, one outline) with two hanging
holes in the top leaf, the words engraved on the top (front) face. It hangs on a bought jute cord.
Built like kit_cat_sign.py (round 10).

Parameters: LINES (the words above the name, default ["LUCKY", "TO BE A"]) and NAME (default "MURPHY").
The first and last lines are big, the middle one small, as in the concept; long names shrink to fit.
World: sign upright facing -Y (as hung on a door), back face at y = 0, bottom at z = 0, mm.
"""
from shapely import affinity
from shapely.geometry import LineString
from shapely.ops import unary_union

import geom as G
import r11_life as L
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "st-patricks-sign"
LINES = ["LUCKY", "TO BE A"]
NAME = "MURPHY"
FONT = "serif_bold"
MAT = "birch_3"
LEAF = 112.0          # heart-leaf width
D = 50.0              # leaf centre distance from the shamrock centre
SIDE_ANG = 98.0       # side leaves rotated this far from the top leaf
HOLE_D = 5.0
BIG, SMALL = 15.0, 8.5
HW_COST = 0.45   # ESTIMATE: 70 cm jute cord $0.15, 2 clear bumper dots $0.05, bag + card $0.25


def shamrock():
    import math
    leaves = []
    for rot in (0.0, SIDE_ANG, -SIDE_ANG):
        th = math.radians(90 + rot)
        h = G.heart(0.0, 0.0, LEAF)
        h = affinity.rotate(h, rot, origin=(0, 0))
        leaves.append(affinity.translate(h, D * math.cos(th), D * math.sin(th)))
    import r10_art as A
    # FIX 2026-10-30 (audit 107): the stem was 92 mm long and 9-14 mm wide in 3 mm sheet and would snap in
    # shipping. Now ~62 mm long and 13-20 mm wide, curling out from the leaves.
    pts = A.chaikin([(0.0, -20.0), (4.0, -55.0), (14.0, -82.0)], 3)
    n = len(pts)
    stem = unary_union([LineString(pts[i:i + 2]).buffer(10.0 - 3.5 * i / n, cap_style="round") for i in range(n - 1)])
    stem = stem.intersection(G.rect(200, 200, -100, -110.0))
    s = unary_union(leaves + [G.circle(0, 0, 40), stem]).buffer(7.0).buffer(-7.0)
    minx, miny, _, _ = s.bounds
    return affinity.translate(s, -minx, -miny), (-minx, -miny), leaves


def sign_parts(lines=None, name=NAME):
    lines = lines or LINES
    shape, (dx, dy), leaves = shamrock()
    top = affinity.translate(leaves[0], dx, dy)
    tx0, ty0, tx1, ty1 = top.bounds
    holes = [((tx0 + tx1) / 2 + k * LEAF * 0.24, ty1 - 14.0) for k in (-1, 1)]
    shape = shape.difference(unary_union([G.circle(x, y, HOLE_D / 2, 24) for x, y in holes]))
    cx, cy = dx, dy
    rows = list(lines) + [name]
    caps = [BIG] + [SMALL] * (len(rows) - 2) + [BIG]
    ys = {3: [cy + 52.0, cy + 24.0, cy - 10.0], 2: [cy + 26.0, cy - 14.0]}.get(len(rows))
    if ys is None:
        raise ValueError("LINES needs 1 or 2 lines")
    widths = {3: [82.0, 64.0, 150.0], 2: [110.0, 150.0]}[len(rows)]
    eng = unary_union([G.text(t.upper(), FONT, c, cx, y, "center", 0.6, max_w=w)
                       for t, c, y, w in zip(rows, caps, ys, widths)])
    assert eng.within(shape.buffer(-4.0)), "text runs off the shamrock"
    return shape, eng, holes, rows


NOTES = "FIX 2026-10-30 (audit 107): (1) the stem was long (92 mm) and thin (9-14 mm) in 3 mm sheet and would snap in shipping; it is now 62 mm long and 13-20 mm wide. (2) Maple 3.2 -> Baltic birch 3 mm (Pololu stock; same pale look once engraved).\n\n**Vendor split.** One birch 3 mm part: cut, engraved and packed at **Pololu** (Las Vegas). Nothing from Ponoko. The jute cord and bumper dots are drop-shipped by a hardware supplier.\n\nProfit-designed round 11 kit, built like `cat-sign`. Price $49 is a guess (personalised St Patrick's door signs retail ~$25-55).\n\nCost after the fix (ESTIMATE, costing.py rates, batch of 10): laser $13.87 (one birch 3 mm shamrock + engraving) + cord and dots $0.45 + box $4 + card fee $1.72 = $20.04 per kit, **59.1% margin at $49** (was $23.19 / 52.7% in maple). Price unchanged.\n\nDIFFERS FROM THE CONCEPT: about 8 in wide, birch 3 mm; the concept sign looks ~11-12 in and a little thicker (that size drops it under 50% at $49). The shamrock is our own outline (three heart leaves and a curved stem). Indoors or a covered door only (raw birch). Test: hang a sample to check 3 mm birch stays flat.\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Cut + engrave the sign, pack with the cord bag | Fabricator (e.g. Pololu) | No finishing |\n| Pre-cut jute cord + bumper dots | Hardware supplier, drop-shipped to the fabricator | |\n| Per-order NAME (and LINES): edit, run `python run_kits.py st-patricks-sign`, send the SVG | Andrew (~3 min) | A web order form that writes NAME and re-runs the script removes it |\n| Thread the cord, hang | Customer | 2 minutes |\n"


@product
def st_patricks_sign(lines=None, name=NAME):
    t = T(MAT)
    shape, eng, holes, rows = sign_parts(lines, name)
    W, H = shape.bounds[2], shape.bounds[3]
    sign = Part("shamrock_sign", MAT, shape, engrave=eng, poses=[upright(-W / 2, 0.0, 0.0)],
                note="The whole product: Baltic birch 3 mm shamrock with two hanging holes; words engraved on the top "
                     "(front) face.")
    hz = [(x - W / 2, z) for x, z in holes]
    comps = L.cord(hz, 1.5)
    comps.append(Component("bumper_dots", "cyl", (4.0, 1.0), "rubber",
                           [Pose((x, 1.0, 70.0), (-90, 0, 0)) for x in (-W / 2 + 40, W / 2 - 40)]))
    text = " ".join(rows)
    summary = (f"Shamrock door sign, {W:.0f} x {H:.0f} x {t:.1f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in): one "
               f"birch shamrock engraved \"{text}\", hung on a jute cord through two holes.")
    prod = Product(
        SLUG, "Lucky Shamrock Door Sign", 49, "seasonal", summary, [sign], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=["1 x natural jute cord 3 mm, 70 cm (pre-cut)", "2 x clear self-adhesive bumper dots 8 mm"],
        assembly=[
            "Thread the cord through the two holes from the back, so both ends come out at the front.",
            "Tie each end in a double knot big enough not to pull through. Adjust so the sign hangs level.",
            "Stick the two bumper dots on the back of the side leaves so the sign sits flat on the door.",
            "Hang it on a door hook, knob or nail. Indoors or a covered porch: raw birch marks in the rain.",
        ],
        sample_text=text,
        personalization="NAME (the family name, default MURPHY; long names shrink to fit, up to ~10 letters "
                        "comfortably) and LINES (1-2 lines above it, default LUCKY / TO BE A).",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._max_mm = max(W, H)
    return prod
