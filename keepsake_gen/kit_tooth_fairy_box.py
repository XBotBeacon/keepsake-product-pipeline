"""Profit kit (round 13, #148): tooth fairy box - a small bought wooden hinged box with the lid engraved
with a tooth outline and "LILY'S TOOTH".

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 148 (no concept picture yet): a small bought
wooden box with a lid engraved with a tooth outline and "LILY'S TOOTH", on a child's nightstand.

NO laser-cut parts. The box is a BOUGHT unfinished basswood hinged box 3 x 3 x 1-1/2 in; the engraver
marks the lid top only: a molar outline (2.2 mm stroke, our own geometry) with two small sparkles, over
NAME'S / TOOTH in bold sans capitals (7 and 6 mm). Three small engraving blocks, about 2.6 sq in billed.

NAME is the parameter. Per-name batch:
    python kit_tooth_fairy_box.py --csv names.csv [--name nov-orders]      # columns: name [, order_id]
World: box on the nightstand, centred on the origin, front toward -Y, mm.
"""
import sys

from shapely.ops import unary_union

import geom as G
import r12_corp as R
import r13_xmas_b as X
from model import Component, Part, Pose, Product
from products import product

SLUG = "tooth-fairy-box"
NAME = "LILY"
BOX, BOX_H, LID_T = 76.2, 38.1, 6.0           # 3 x 3 x 1-1/2 in, lid 6 mm
PRICE = 22.0
BLANK_COST = 2.20    # ESTIMATE: unfinished basswood hinged box 3 x 3 x 1.5 in with clasp, wholesale
HW_COST = 0.35       # ESTIMATE: small felt pad for the inside + "receipt from the tooth fairy" card
PACK = 2.50          # ESTIMATE: small mailer box + card


def possessive(name):
    n = name.strip().upper()
    return n + ("'" if n.endswith("S") else "'S")


def engrave(name=NAME):
    c = BOX / 2
    th = X.tooth(c, 52.0, 26.0)
    art = [X.outline_stroke(th, 2.2), X.sparkle(c + 20.0, 60.0, 5.6), X.sparkle(c - 19.0, 45.0, 4.4)]
    l1, f1 = R.fit_text(possessive(name), X.FONT_HEAD, 7.0, c, 22.0, BOX - 12.0, 0.6)
    l2, f2 = R.fit_text("TOOTH", X.FONT_HEAD, 6.0, c, 11.0, BOX - 12.0, 1.2)
    return unary_union(art + [l1, l2]), min(f1, f2)


def build(name=NAME):
    eng, fit = engrave(name)
    lid = Part("box_lid", "basswood_box_3x3_lid_blank", G.rrect(BOX, BOX, 2.0), engrave=eng, cut=False,
               poses=[Pose((-BOX / 2, -BOX / 2, BOX_H - LID_T))],
               note="BOUGHT basswood hinged box 3 x 3 x 1-1/2 in: engrave the lid top only (box closed, hinge at "
                    "the BACK = top of the file). Outline is the lid, for the nest jig.")
    wall, floor = 6.0, 6.0
    comps = X.open_box("box_body", BOX, BOX, BOX_H - LID_T, wall, floor, "birch", -BOX / 2, -BOX / 2) + [
        Component("brass_hinge", "box", (16.0, 1.2, 12.0), "brass",
                  [Pose((x, BOX / 2, BOX_H - LID_T - 6.0)) for x in (-26.0, 10.0)]),
        Component("brass_clasp", "box", (8.0, 1.2, 14.0), "brass", [Pose((-4.0, -BOX / 2 - 1.2, BOX_H - LID_T - 8.0))]),
    ]
    summary = (f"Tooth fairy box, {BOX:.0f} x {BOX:.0f} x {BOX_H:.0f} mm (3 x 3 x 1-1/2 in): a bought basswood "
               f"hinged box with the lid engraved with a tooth outline and \"{possessive(name)} TOOTH\".")
    prod = Product(
        SLUG, "Tooth Fairy Box", PRICE, "kids", summary, [lid], components=comps,
        camera="top_3q", stand="table", priority=1,
        hardware=["1 x unfinished basswood hinged box 3 x 3 x 1-1/2 in with brass hinges and clasp (bought blank, "
                  "lid engraved)",
                  "1 x self-adhesive felt pad 2-1/2 in square (for the inside of the box)",
                  "1 x printed 'receipt from the tooth fairy' card"],
        assembly=["Peel the felt pad and press it into the bottom of the box.",
                  "Put the tooth in the box and leave it on the nightstand (or under the pillow)."],
        sample_text=f"{possessive(name)} TOOTH",
        personalization="NAME (up to ~7 characters at full size; longer names shrink to fit, the batch flags "
                        "shrinking below 85%). The possessive 'S is added automatically (JAMES').",
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"basswood_box_3x3_lid_blank": BLANK_COST}
    prod._max_mm = BOX
    prod._text_fit = fit
    return prod


NOTES_HEAD = """Profit-designed round 13 kit. No laser cutting: the box is a bought blank and only the lid top is engraved. Round 13 rule: three small engraving blocks (tooth with sparkles, the name line, TOOTH), about 2.6 sq in billed. The tooth is a bold 2.2 mm outline (our own geometry), not a hairline.

Jig: a 3 x 3 in pocket cut once in scrap ply on the laser bed holds each closed box square, hinge at the back; the lid top must sit level (check the clasp does not tilt it).

Supplier to find: unfinished basswood (or pine) hinged box 3 x 3 x 1.5 in with a flat lid, about $2.20 in case quantity (ESTIMATE; craft-store packs run $3-4 each).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Boxes | Blank supplier (wholesale), shipped to the engraver in cases | |
| Engrave the lid, add felt pad + card, pack, ship | Local trophy shop / fabricator that accepts customer-supplied blanks | Felt pads and cards drop-shipped to the engraver |
| Per-order name into the SVG | Andrew | `python kit_tooth_fairy_box.py --csv names.csv`; pre-exporting the 200 most popular names once, or an order form that writes the CSV, removes it |
| Felt pad in, tooth in | Customer | |
"""


@product
def tooth_fairy_box():
    prod = build()
    notes, m10, _ = X.retail_notes(prod, PRICE, PACK,
                                   market="Market: personalised wooden tooth fairy boxes sell for about $12-28 on Etsy.")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod


def _make(r):
    p = build(r["name"])
    return p.parts[0], r["name"], p._text_fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Tooth fairy box: one lid file per name from a CSV")
    ap.add_argument("--csv", required=True, help="columns name [, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["name"], _make, ["name"],
                               shared_note="Plus {n} boxes, felt pads and cards.")
    R.print_manifest(out, man, "name")
    sys.exit(0 if all(m["file"] for m in man) else 1)
