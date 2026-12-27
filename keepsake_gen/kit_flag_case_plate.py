"""Profit kit (round 13, #146): memorial flag case with an engraved brass-tone plate,
"SGT. ROBERT HAYES — U.S. ARMY — 1968–1972".

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 146 (no concept picture yet): a bought walnut
folded-flag display case with an engraved brass-tone plate, on a bookshelf.

  case   BOUGHT solid walnut folded-flag display case (5 x 9.5 ft burial flag size, glass front) on a
         matching pedestal base. No processing: packed as supplied (outline file is reference only).
  plate  ONE laser part: two-tone engraving plastic, brushed gold over black 1/16 in (Rowmark LaserMax
         type), 4-1/2 x 1-1/2 in (114 x 38 mm), adhesive-backed. Three engraved lines (black shows through
         the gold) + two small stars, each line its own small billed box. The customer sticks it centred on
         the pedestal's front face (the face is 2-1/2 in tall).
LINES are the parameters. Per-order batch:
    python kit_flag_case_plate.py --csv honorees.csv [--name veterans-day]   # columns: line1, line2, line3 [, order_id]
World: case centred on x = 0, front toward -Y, pedestal on the shelf (z = 0), mm.
"""
import math
import sys

from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import r12_corp as R
import r13_xmas_b as X
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "flag-case-plate"
LINES = ("SGT. ROBERT HAYES", "U.S. ARMY", "1968–1972")
MAT = "rowmark_gold_black"
t = T(MAT)
PW, PH = 114.3, 38.1
CAPS = (7.0, 6.0, 6.0)
GAP = 4.3                       # > 4 mm: each line is its own billed engraving box

CW, CH, CD, RAIL = 610.0, 305.0, 83.0, 24.0       # case: hypotenuse width, height, depth, frame width
BW, BD, BH = 640.0, 110.0, 64.0                     # pedestal base
PRICE = 129.0
CASE_COST = 40.00   # ESTIMATE: solid walnut flag case for 5 x 9.5 ft flag with pedestal base, wholesale
HW_COST = 0.30      # ESTIMATE: adhesive backing on the plate (trophy-shop stock) + alcohol wipe
PACK = 9.00         # ESTIMATE: 26 x 15 x 6 in double-wall carton + corner foam + card
PLATE_ONLY = 29.0   # plate sold alone (customer already has a case)


def engrave(lines=LINES):
    out, fits = [], []
    h = sum(CAPS) + GAP * 2
    y = PH / 2 + h / 2
    for i, (ln, cap) in enumerate(zip(lines, CAPS)):
        y -= cap
        mw = PW - 10.0 if i != 1 else PW - 36.0
        g, f = R.fit_text(ln, X.FONT_HEAD, cap, PW / 2, y, mw, 0.2 if i == 0 else 0.8)
        out.append(g)
        fits.append(f)
        if i == 1:                                     # small stars either side of the service line
            w = g.bounds[2] - g.bounds[0]
            for s in (-1, 1):
                out.append(G.star(PW / 2 + s * (w / 2 + 7.0), y + cap / 2, 3.6, 1.5))
        y -= GAP
    return unary_union(out), min(fits)


def plate_part(lines=LINES, poses=None):
    eng, fit = engrave(lines)
    return Part("name_plate", MAT, G.rrect(PW, PH, 3.0), engrave=eng, poses=poses or [Pose()],
                note="Two-tone engraving plastic gold/black 1/16 in, adhesive back: cut outline, engrave the "
                     "text and stars (gold removed, black core shows)."), fit


def case_shape():
    outer = Polygon([(0, 0), (CW, 0), (CW / 2, CH)])
    return outer.difference(outer.buffer(-RAIL, join_style="mitre"))


def build(lines=LINES):
    y_front = -BD / 2
    plate, fit = plate_part(lines, [upright(-PW / 2, y_front, (BH - PH) / 2)])
    case = Part("flag_case", "walnut_flag_case_blank", case_shape(), cut=False,
                poses=[upright(-CW / 2, CD / 2, BH)],
                note="BOUGHT walnut flag display case (frame shown; glass front and back panel as supplied). "
                     "No processing; outline is reference only.")
    comps = [Component("pedestal_base", "box", (BW, BD, BH), "walnut", [Pose((-BW / 2, -BD / 2, 0.0))])]
    # folded flag inside (render prop): navy staircase hidden at its edges by the frame, white stars
    inner_h = CH - RAIL - RAIL * math.sqrt(2)
    comps += X.tri_steps("flag_field", 0.0, BH + RAIL, inner_h, inner_h, -CD / 2 + 14.0, 50.0, "navy", 3.0)
    stars = X.dots_in_triangle(0.0, BH + RAIL, inner_h, inner_h, 5, 26.0)
    comps.append(Component("flag_star", "cyl", (5.0, 1.0), "cream",
                           [Pose((x, -CD / 2 + 13.5, z), (90, 0, 0)) for x, z in stars]))
    summary = (f"Memorial flag case with plate, {BW:.0f} x {BD:.0f} x {BH + CH:.0f} mm (25 x 4.3 x 14.5 in): a "
               f"bought walnut flag case on a pedestal base with a {PW:.0f} x {PH:.0f} mm gold/black engraved "
               f"plate, \"{' — '.join(lines)}\".")
    prod = Product(
        SLUG, "Memorial Flag Case with Engraved Plate", PRICE, "memorial", summary, [case, plate],
        components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["1 x solid walnut folded-flag display case for a 5 x 9.5 ft memorial (burial) flag, glass front, "
                  "with pedestal base; about 24 x 12 x 3-1/4 in case, 25 x 4-1/4 x 2-1/2 in base (bought, "
                  "no processing)",
                  "1 x alcohol wipe (to clean the base before the plate goes on)"],
        assembly=["Wipe the front face of the pedestal base with the alcohol wipe and let it dry.",
                  "Peel the backing off the plate. Hold it by its edges, line its bottom edge up 13 mm above the "
                  "bottom of the base, centred left to right, and press it on from the centre outwards.",
                  "Open the case back, lay the folded flag in (stars facing out) and close it.",
                  "Peel the protective film off the gold face of the plate."],
        sample_text=" — ".join(lines),
        personalization="LINES: rank and name (up to ~20 characters), branch (up to ~14) and years or a short "
                        "date line (up to ~16). Longer lines shrink to fit; the batch flags shrinking below 85%.",
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"walnut_flag_case_blank": CASE_COST}
    prod._max_mm = BW
    prod._text_fit = fit
    return prod


NOTES_HEAD = """Profit-designed round 13 kit. The case is a bought blank that needs no processing; the only laser part is the small two-tone plate (rate: r12_corp RATE_ALIAS -> the trophy-shop two-tone rate). Engraving: line 1 7 mm caps, lines 2-3 6 mm caps, bold sans, 4.3 mm between lines so each line is billed as its own small box (about 3 sq in in total). Stars are our own geometry.

Plate position: the concept shows the plate on the case; most flag cases have a narrow (~1 in) frame, so the plate goes on the pedestal base's 2-1/2 in front face, which takes a 1-1/2 in plate with margin. If the chosen case has no base, use the same file on the bottom rail only if the rail is 1-3/4 in or taller; otherwise order the plate at 4 x 1 in (set PH = 25.4 and drop to two lines).

Case supplier to find: solid walnut (not walnut-stained pine) flag case with pedestal, wholesale about $40 (ESTIMATE). Measure the base face and the case before the first order.

Plate only (customer has a case): ${plate_only:.0f}; cost at batch 10 ${plate_cost:.2f} (plate, trophy-shop minimum share, adhesive, flat mailer $1.50, card fee) = **{plate_margin:.0f}% margin**.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Flag cases with bases | Blank supplier, drop-shipped direct to the customer | No processing; large carton |
| Cut + engrave the plate, apply adhesive backing | Local trophy shop or fabricator (two-tone plastic is a trophy-shop stock item) | Ships flat in a mailer with the alcohol wipe and a card |
| Per-order lines into the SVG | Andrew | `python kit_flag_case_plate.py --csv honorees.csv`; an order form that writes the CSV removes it |
| Two parcels (case + plate) per order | Supplier + trophy shop | **Needs Andrew** only if one parcel is wanted: ask the case supplier to accept the plate and pack it in the case carton |
| Stick the plate, place the flag | Customer (5 minutes) | |
"""


@product
def flag_case_plate():
    prod = build()
    notes, m10, _ = X.retail_notes(prod, PRICE, PACK,
                                   market="Market: walnut flag cases with an engraved plate sell for about $95-180 "
                                          "on Etsy; plates alone $15-35.")
    v = R.breakdown(prod).get("Local trophy shop", 0.0)
    plate_cost = max(v * 10, 20.0) / 10 + HW_COST + 1.50 + PLATE_ONLY * 0.029 + 0.30
    head = NOTES_HEAD.format(plate_only=PLATE_ONLY, plate_cost=plate_cost,
                             plate_margin=(PLATE_ONLY - plate_cost) / PLATE_ONLY * 100)
    prod.process_notes = head + "\n" + notes + "\n" + TOUCH
    return prod


def _make(r):
    lines = (r["line1"], r.get("line2", ""), r.get("line3", ""))
    p = build(lines)
    return p.parts[1], r["line1"], p._text_fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Flag case plate: one plate file per honoree from a CSV")
    ap.add_argument("--csv", required=True, help="columns line1, line2, line3 [, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["line1"], _make, ["line1", "line2", "line3"],
                               shared_note="Plus {n} flag cases (drop-shipped) and {n} alcohol wipes.")
    R.print_manifest(out, man, "line1")
    sys.exit(0 if all(m["file"] for m in man) else 1)
