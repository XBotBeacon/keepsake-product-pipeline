"""Round 13 Christmas kit #141: family Christmas sign - a bought walnut plank engraved
"MERRY CHRISTMAS / THE MILLERS / EST. 2015" with a small pine sprig.

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 141 (no concept picture yet; built from the text).

NO laser-cut parts: a BOUGHT solid walnut plank blank (12 x 5.5 x 3/4 in), front face engraved. The concept's
dashes are read as line breaks (three short lines), which also keeps each engraved block small.
Personalised per order: FAMILY and YEAR (CSV batch, see below).

    python kit_christmas_family_sign.py --csv orders.csv [--name dec-week1]
CSV columns: family, year [, order_id]. Writes one engraving file per row + a manifest.

World: plank centred on x = 0, standing on the mantel at z = 0, front face toward -Y, mm.
"""
import sys

from shapely.ops import unary_union

import geom as G
import r12_corp as RC
import r13_xmas_a as X
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "christmas-family-sign"
MAT = "walnut_plank_12x5"
t = T(MAT)
W, H = 304.8, 139.7          # 12 x 5.5 in
LINE1 = "MERRY CHRISTMAS"
FAMILY = "THE MILLERS"
YEAR = "2015"
CAP1, CAP2, CAP3 = 12.0, 9.0, 7.0
BLANK_COST = 9.00            # ESTIMATE: solid walnut plank sign blank 12 x 5.5 x 3/4 in, wholesale case price
HW_COST = 0.35               # ESTIMATE: sawtooth hanger + 2 brads + 2 felt dots
PRICE = 54.0


def engraving(family=FAMILY, year=YEAR):
    cx = W / 2
    y1 = 64.0
    g1 = X.bold_text(LINE1, "serif_bold", CAP1, cx, y1, "center", 1.6, max_w=W - 60)
    g2, f2 = RC.fit_text(family, "sans_bold", CAP2, cx, y1 - CAP2 - 13.0, W - 70, 1.2)
    g2 = g2.buffer(max(0.0, (2.0 - X.STEM["sans_bold"] * CAP2 * f2) / 2), quad_segs=4)
    g3 = X.bold_text(f"EST. {year}", "sans_bold", CAP3, cx, y1 - CAP2 - CAP3 - 23.0, "center", 1.2)
    sprig = X.pine_sprig(cx, y1 + CAP1 + 22.0, 38.0, 0.0)
    return unary_union([g1, g2, g3, sprig]), f2


HEAD = f"""Round 13 profit kit. Concept text: "a bought walnut plank sign engraved "MERRY CHRISTMAS — THE MILLERS — EST. 2015" with a small pine sprig, on a mantel". No concept picture yet; built from the text.

Design: no laser cutting. A bought solid walnut plank 12 x 5.5 x 3/4 in; only the front face is engraved. The dashes in the concept text are read as line breaks: MERRY CHRISTMAS (Georgia Bold {CAP1:.0f} mm caps) / THE MILLERS ({CAP2:.0f} mm bold sans) / EST. 2015 ({CAP3:.0f} mm, thickened to 2 mm strokes), with a small bold pine swag (own geometry: 4 fir boughs, 2 mm needles, 3 berries) above. ~{{eng}} sq in billed engraving. It stands on its own on a mantel (3/4 in thick) or hangs from the sawtooth hanger.

Personalisation: FAMILY (up to ~16 characters at full size; longer names are shrunk) and YEAR. Batch per order list: `python kit_christmas_family_sign.py --csv orders.csv` writes one engraving file per order plus a manifest that flags shrunk names."""

TOUCH = [
    ("Walnut plank blanks", "Blank supplier (wholesale case), shipped to the engraver", ""),
    ("Engrave the front face, add hanger + felt dots, box, ship", "Fabricator or trophy shop (takes supplied blanks)",
     "A corner stop on the bed squares every plank; no finishing (blanks come oiled)"),
    ("Order list -> engraving files", "Andrew", "`--csv` batch writes every file + manifest in one go. A web order form "
     "that writes the CSV removes this step."),
    ("Proof for the family name", "Andrew -> customer (optional)", "Only if the name was shrunk (manifest flags it)"),
    ("Nothing to assemble", "Customer", ""),
]


def build(family=FAMILY, year=YEAR):
    eng, fit = engraving(family, year)
    plank = Part("plank", MAT, G.rrect(W, H, 3.0), engrave=eng, cut=False, poses=[upright(-W / 2, t / 2, 0.0)],
                 note="BOUGHT solid walnut plank 12 x 5.5 x 3/4 in: engrave the front face only (green = blank outline).")
    comps = [Component("felt_dot", "cyl", (4.0, 0.3), "rubber",
                       [Pose((sx * (W / 2 - 25), 0.0, -0.3)) for sx in (-1, 1)])]
    summary = (f"Family Christmas sign, {W:.0f} x {H:.0f} x {t:.0f} mm (12 x 5.5 x 3/4 in): a bought solid walnut plank "
               f"engraved \"{LINE1} / {family} / EST. {year}\" with a small pine sprig. Stands on a mantel or hangs.")
    prod = Product(
        SLUG, "Family Christmas Sign (walnut plank)", PRICE, "christmas", summary, [plank], components=comps,
        camera="front_3q", stand="table", priority=1,
        hardware=["1 x solid walnut plank 12 x 5.5 x 3/4 in (bought blank), front engraved",
                  "1 x sawtooth hanger + 2 brads (fitted by the engraver), 2 x felt dots"],
        assembly=["Nothing to assemble. Stand it on a mantel or shelf, or hang it from the sawtooth hanger on the back.",
                  "Care: dust with a dry cloth; a little furniture wax once a year."],
        sample_text=f"{LINE1} / {family} / EST. {year}",
        personalization="FAMILY (up to ~16 characters at full size) and YEAR.",
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {MAT: BLANK_COST}
    prod._text_fit = fit
    return prod


@product
def christmas_family_sign():
    import costing
    prod = build()
    eng = costing.engrave_sqin(prod.parts[0].engrave)
    return X.finish(prod, PRICE, HEAD.replace("{eng}", f"{eng:.1f}"), TOUCH,
                    market="personalised walnut family Christmas signs sell for about $40-90 on Etsy",
                    hw_note="(hanger, brads, felt dots) ")


def _make(r):
    p = build(r["family"].upper(), r.get("year") or YEAR)
    return p.parts[0], r["family"], p._text_fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Family Christmas sign: one engraving file per order from a CSV")
    ap.add_argument("--csv", required=True, help="columns family, year [, order_id]")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    out, man = RC.run_csv_batch(SLUG, a.csv, a.name, ["family"], _make, ["family", "year"],
                                shared_note="{n} walnut plank blanks needed.")
    RC.print_manifest(out, man, "family")
    sys.exit(0 if all(m["file"] for m in man) else 1)
