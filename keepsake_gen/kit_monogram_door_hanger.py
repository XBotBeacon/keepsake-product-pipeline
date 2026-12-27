"""Profit kit (round 14, #172): monogram door hanger, a large cut-out letter "H" inside a cut-out laurel wreath,
ONE piece of black cast acrylic, hung on the front door with a ribbon.

2026-10-29 AUDIT FIX (AUDIT_5 #169, High): (1) the "leaf wreath" (thin ring with pointed nubs) read as a thorny vine /
crown of thorns; it is now a traced laurel wreath (art/monogram-door-hanger/wreath.png, Codex line art: two
branches of plump almond leaves meeting at the top, stems crossed at the bottom); (2) 10 in -> 14 in across;
(3) exterior material: 3.2 mm walnut ply on a front door (customer-sealed) cups and delaminates, so it is now
gloss black cast acrylic 3 mm (Ponoko stock colour, weatherproof, nothing to seal). 14 in is over Pololu's 12 in
sheet width; it fits Ponoko's 790 x 384 mm acrylic sheet. Backup: _replaced/kit_monogram_door_hanger_pre_fix.py.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 172 (built from the text).

  hanger  x1, walnut 3.2, ~10 in across: a round band with 16 leaves alternating outside / inside (own geometry,
          r14_family.leaf_wreath) and the monogram letter in Georgia Bold (geom.FONTS "serif_bold"), scaled so its
          four serif corners run into the band: one connected piece, no engraving.
  ribbon  bought 1.5 in satin or burlap ribbon, 1.2 m, looped round the band at the top and tied over a door hook.

OUTDOOR: cast acrylic, weatherproof as cut (no sealing, no paint).
Parameter: LETTER ("H"). Per-order batch:
    python kit_monogram_door_hanger.py --csv letters.csv [--name oct]   # columns: letter [, order_id]
World: hanger on the door plane y = 0, front toward -Y, bottom of the wreath at z = 0, mm.
"""
import math
import sys

from shapely import affinity
from shapely.ops import unary_union

import geom as G
import r12_corp as R
import r14_family as F
import r13_home  # noqa: F401  (defines acrylic_black_3)
from trace_art import art
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "monogram-door-hanger"
LETTER = "H"
FONT = "serif_bold"
MAT = "acrylic_black_3"         # was walnut_3 (exterior door: ply delaminates)
t = T(MAT)
D = 355.6                       # 14 in across (was ~10 in)
R_IN = 0.357 * D                # inner edge of the traced wreath (largest empty circle, measured)
RC = R_IN + 7.0                 # letter corners run this far out (into the leaves)
BAND = 9.0
LEAVES = 16
LEAF = 34.0
TILT = 34.0
PRICE = 79.0                    # was $59 at 10 in; see the AUDIT FIX cost note (needs a real Ponoko quote)
HW_COST = 0.85                  # ESTIMATE: 1.2 m of 1.5 in ribbon (bulk roll) + 2 felt pads
BOX = 4.0


def letter_shape(letter=LETTER):
    """Letter centred at (0, 0), scaled so the corners of its bounding box sit 4 mm into the band."""
    g = G.text(letter, FONT, 100.0, 0.0, 0.0, "center")
    minx, miny, maxx, maxy = g.bounds
    g = affinity.translate(g, -(minx + maxx) / 2, -(miny + maxy) / 2)
    half_diag = math.hypot(maxx - minx, maxy - miny) / 2
    k = RC / half_diag
    return affinity.scale(g, k, k, origin=(0, 0))


def hanger_shape(letter=LETTER):
    wreath = art("monogram-door-hanger/wreath", width=D, cx=0.0, cy=0.0)
    wreath = G.drop_small_holes(wreath, 16.0)
    let = letter_shape(letter)
    g = unary_union([wreath, let])
    if len(G.polys(g)) > 1:              # round letters (C, G, O, Q, S...) miss the leaves: add side bars at mid-height
        minx, _, maxx, _ = let.bounds
        bh = 8.0
        g = unary_union([g, G.rect(minx + 8.0 + RC + 12.0, bh, -RC - 16.0, -bh / 2),
                         G.rect(RC + 16.0 - maxx + 4.0, bh, maxx - 4.0, -bh / 2)])
    for _ in range(6):                   # any piece still loose (letter strokes between leaves): a short bridge
        ps = sorted(G.polys(g), key=lambda q: -q.area)
        if len(ps) == 1:
            break
        g = unary_union([g, F._bridge(ps[-1], unary_union(ps[:-1]), 6.0)])
    g = g.buffer(1.2, quad_segs=6).buffer(-1.2, quad_segs=6)          # close gaps narrower than 2.4 mm
    g = G.drop_small_holes(g, 16.0)
    minx, miny = g.bounds[0], g.bounds[1]
    g = affinity.translate(g, -minx, -miny)
    rep = F.check_cutout(g)
    if not rep["ok"]:
        raise ValueError("monogram hanger: " + "; ".join(rep["problems"]))
    return g


def hanger_part(letter=LETTER, poses=None):
    return Part(f"hanger_{letter.lower()}", MAT, hanger_shape(letter), poses=poses or [Pose()],
                note=f"Black cast acrylic 3 mm monogram '{letter}' + laurel wreath, ONE piece, cut only (keep the film on "
                     "until hung). Weatherproof, no finish.")


NOTES_HEAD = """Profit-designed round 14 kit: ONE laser part, no engraving, no glue. The monogram letter (Georgia Bold, `serif_bold`) is scaled so its four corners run ~5 mm into the inner leaves of the wreath, so letter and wreath are one connected piece; gaps narrower than 2.4 mm are closed and the part is checked (1 piece, every web >= 2 mm). Round letters (C, G, O, Q...) whose corners miss the leaves get two 8 mm side bars at mid-height.

**AUDIT FIX 2026-10-29 (AUDIT_5 #169, make risk High).**
1. **Wreath:** the old own-geometry "leaf wreath" (a 9 mm ring with 16 small pointed nubs) read as a thorny vine or a crown of thorns. It is replaced by a traced laurel wreath (`art/monogram-door-hanger/wreath.png`, Codex line art traced with trace_art.py): two branches of plump, solid almond-shaped leaves on both sides of a stem, meeting at the top with the stems crossed at the bottom. Welcoming, and the classic monogram look.
2. **Size:** 10 in -> **14 in** across (the audit's 14-16 in front-door range).
3. **Exterior material:** 3.2 mm walnut ply on a front door, sealed by the customer, cups and delaminates. The hanger is now **gloss black cast acrylic 3 mm**: UV-stable, waterproof, nothing to seal, the matte-black-monogram look buyers expect on a door. The customer sealing recipe is gone (no solvent work).

**Vendor split:** the one part goes to **Ponoko** (black is a Ponoko stock acrylic colour; Pololu in practice has only clear acrylic, and a 14 in part is wider than Pololu's 12 in sheet anyway; it fits Ponoko's 790 x 384 mm acrylic sheet). Ribbon and felt pads drop-ship. One vendor.

**Cost note (Andrew to decide):** cut length is the whole cost: the 14 in laurel has ~235 in of outline (about 60 leaves, both edges) against ~102 in for the old 10 in nub ring, so at costing.py rates ($0.15/in) the part costs ~$36 to cut and **50% would need ~$103**. Material was already cut to the minimum (one 3 mm part, no backer, the audit's smallest size of 14 in). I tried merging the inner leaves into a plain ring (saves ~30% of the cut) but it turned the wreath heavy and blotchy, so the full laurel stays. Price raised **$59 -> $79** (top of the 14 in acrylic/wood monogram range, ~$60-90), not doubled: about 36% margin at the estimate. **A real Ponoko quote is needed**: Ponoko prices per part (instant quote), and acrylic cut rates there may well be below the costing.py rate. If the quote does not bring it near 50%, the next lever is a sparser wreath (re-prompt the art for ~12 larger leaves per branch: roughly -35% cut length).

Ribbon: 1.2 m of 1.5 in satin or burlap ribbon, looped round the wreath at the top (no hole needed) and tied over a door hook or wreath hanger (not included).

Letters: any capital A-Z in Georgia Bold. Letters with a closed counter (A, B, D, O, P, Q, R) keep the counter as a hole. The check in `hanger_shape` raises an error if a letter would not make one piece with 2 mm webs.

Test cut for Andrew: the narrowest leaf necks and the letter's serifs where they meet the leaves; cut one H and one O.
"""

TOUCH = [
    ("Cut the hanger (black cast acrylic 3 mm, film on), pack with the ribbon, felt pads and a card", "Fabricator (Ponoko)",
     "One material, cut only; 14 in part on Ponoko's 790 x 384 mm acrylic sheet"),
    ("Ribbon (pre-cut 1.2 m)", "Hardware supplier, drop-shipped to the fabricator", "Stock roll item"),
    ("Per-order letter into the SVG", "Andrew",
     "`python kit_monogram_door_hanger.py --csv letters.csv`; or pre-generate all 26 letters once and the fabricator "
     "picks the file (removes Andrew entirely)"),
    ("Peel the film, tie the ribbon, hang", "Customer", "No finishing"),
]


@product
def monogram_door_hanger(letter=LETTER):
    s = hanger_shape(letter)
    w, h = s.bounds[2], s.bounds[3]
    part = hanger_part(letter, [upright(-w / 2, 0.0, 0.0)])
    # ribbon: a loop round the band at the top, two tails up to a door hook, a bow at the hook
    cz = h / 2
    ztop = cz + RC
    hook_z = ztop + 170.0
    comps = []
    rl = hook_z - ztop + 8.0
    for i, (dx, ang) in enumerate(((-12.0, 4.0), (12.0, -4.0))):      # two straps converging on the knot
        comps.append(Component(f"ribbon_{i}", "box", (20.0, 1.0, rl), "velvet",
                               [Pose((dx - 10.0, -t - 1.2, ztop - 8.0), (0, ang, 0))]))
    comps.append(Component("ribbon_loop_back", "box", (44.0, 1.0, 16.0), "velvet", [Pose((-22.0, 0.0, ztop - 8.0))]))
    comps += [Component("ribbon_bow_l", "box", (44.0, 3.0, 24.0), "velvet",
                        [Pose((-46.0, -t - 3.5, hook_z - 4.0), (0, 22, 0))]),
              Component("ribbon_bow_r", "box", (44.0, 3.0, 24.0), "velvet",
                        [Pose((6.0, -t - 3.5, hook_z - 20.0), (0, -22, 0))]),
              Component("ribbon_tail_l", "box", (18.0, 2.0, 60.0), "velvet",
                        [Pose((-24.0, -t - 2.6, hook_z - 62.0), (0, -12, 0))]),
              Component("ribbon_tail_r", "box", (18.0, 2.0, 60.0), "velvet",
                        [Pose((8.0, -t - 2.6, hook_z - 66.0), (0, 12, 0))]),
              Component("ribbon_knot", "box", (18.0, 5.0, 20.0), "velvet", [Pose((-9.0, -t - 5.0, hook_z - 12.0))])]
    summary = (f"Monogram door hanger: the letter \"{letter}\" inside a laurel wreath, cut from gloss black cast "
               f"acrylic as one piece, {w:.0f} x {h:.0f} x {t} mm ({w / 25.4:.1f} in across), with a ribbon. "
               "Weatherproof: nothing to seal.")
    prod = Product(
        SLUG, "Monogram Door Hanger", PRICE, "home", summary, [part], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=["1.2 m of 1.5 in (38 mm) satin or burlap ribbon, pre-cut",
                  "2 small felt pads for the back"],
        assembly=[
            "Peel the protective film off both faces.",
            "Stick the 2 felt pads on the back near the bottom so it does not knock the door.",
            "Fold the ribbon in half, pass the fold behind the wreath band at the top and pull both tails through the "
            "fold (a lark's-head knot) so the knot sits on top of the band.",
            "Hang the tails over your door hook or wreath hanger, adjust the height, and tie a bow.",
        ],
        sample_text=letter,
        personalization="LETTER: one capital A-Z (Georgia Bold).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = max(w, h)
    return F.finish(prod, PRICE, NOTES_HEAD, TOUCH, box=BOX,
                    market="monogram door hangers 14-16 in across (wood or acrylic) sell for about $45-90 on Etsy; "
                           "laurel-wreath acrylic ones mostly $60-90",
                    hw_note="(ribbon, felt pads) ")


def _make(r):
    letter = r["letter"].strip().upper()[:1]
    return hanger_part(letter), letter, 1.0


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Monogram door hanger: one file per letter")
    ap.add_argument("--csv", required=True, help="columns letter [, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["letter"], _make, ["letter"],
                               shared_note="Plus {n} ribbons.")
    R.print_manifest(out, man, "letter")
    sys.exit(0 if all(m["file"] for m in man) else 1)
