"""B2B kit (round 13, #143): bulk birch snowflake ornament, "HAPPY HOLIDAYS FROM NORTHWIND DENTAL".

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 143 (no concept picture yet): a maple snowflake
ornament with a small engraved "HAPPY HOLIDAYS FROM NORTHWIND DENTAL" and a red ribbon; a pile of them in a
gift box on an office desk.

One laser part per ornament + one ribbon:
  snowflake  Baltic birch 3 mm (Pololu; was maple 3.2, not Pololu stock), 112 mm tip to tip (4.4 in): six CUT pointed arms with one pair of branches each round a solid hexagonal medallion;
             the five text lines are engraved on the medallion (bold sans, 6 mm caps), each line its own
             small block so the billed engraving boxes stay small. 4 mm ribbon hole at the top of the medallion.
  ribbon     bought red satin ribbon 3/8 in x 10 in, tied as a loop.
Batch / nesting (the product's unit is ONE ornament):
    python kit_corporate_ornament.py --nest 100                    # 100 identical ornaments
    python kit_corporate_ornament.py --csv clients.csv [--name dental-2026]
CSV columns: company [, name, order_id]: one ornament per row (company on lines 4-5; an optional NAME
replaces "FROM", e.g. a per-employee or per-client ornament), nested on 12 x 20 in sheets.

World: ornaments lying in an open gift box on a desk, mm.
"""
import os
import sys

from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import r12_corp as R
import r13_xmas_b as X
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "corporate-ornament"
COMPANY = "NORTHWIND DENTAL"
MAT = "birch_3"
t = T(MAT)
R_TIP, R_DISC = 56.0, 37.0
BRANCHES = ((0.45, 11.0),)
D = 2 * R_TIP
HOLE_R = 2.0
CAP = 6.0
GAP = 4.4                     # > 4 mm between lines: each line is its own billed engraving box
HW_COST = 0.12                # ESTIMATE: 10 in of 3/8 in red satin ribbon, bought by the 100 yd roll
PACK = 0.15                   # ESTIMATE: share of the shipping carton + tissue layers (bulk; no per-piece sleeve)
TIERS = [(1, 55), (10, 16), (25, 15.5), (50, 15), (100, 15)]   # FIX 2026-10-30: was 55/18/17.75/17.50/17.50


def split_company(company):
    """Company name on one or two lines (break at the space nearest the middle)."""
    w = company.split()
    if len(w) < 2 or G.text_width(company, X.FONT_HEAD, CAP) < 50:
        return [company]
    best = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:]))))
    return [" ".join(w[:best]), " ".join(w[best:])]


def engrave(company=COMPANY, middle="FROM"):
    lines = ["HAPPY", "HOLIDAYS", middle] + split_company(company)
    n = len(lines)
    h = n * CAP + (n - 1) * GAP
    y = h / 2 - CAP
    out, fits = [], []
    safe = medallion().buffer(-3.0)
    for ln in lines:
        band = safe.intersection(G.rect(200, CAP, -100, y))
        max_w = (band.bounds[2] - band.bounds[0]) if not band.is_empty else 10.0
        g, f = R.fit_text(ln, X.FONT_HEAD, CAP, 0.0, y, max_w, 0.2)
        out.append(g)
        fits.append(f)
        y -= CAP + GAP
    return unary_union(out), min(fits)


def medallion():
    import math
    return Polygon([(R_DISC * math.cos(math.radians(90 + 60 * k)), R_DISC * math.sin(math.radians(90 + 60 * k)))
                    for k in range(6)])


def shape():
    g = X.snowflake2(R_TIP, R_DISC, branches=BRANCHES, hex_disc=True, arm_w=7.0)
    hole_y = R_DISC - 6.0
    return g.difference(X.ring_hole(0.0, hole_y, HOLE_R))


def ornament(company=COMPANY, middle="FROM", poses=None):
    eng, fit = engrave(company, middle)
    s = shape()
    from shapely import affinity
    s = affinity.translate(s, R_TIP, R_TIP)
    eng = affinity.translate(eng, R_TIP, R_TIP)
    return Part("snowflake", MAT, s, engrave=eng, poses=poses or [Pose()],
                note="Baltic birch 3 mm snowflake ornament: cut outline + 4 mm ribbon hole; text engraved on the top face."), fit


# a pile of five in an open gift box (x, y centre, rotation, stack level)
PILE = [(-70, 48, 8, 0), (68, 50, -14, 0), (-66, -62, -20, 0), (70, -58, 12, 0), (2, -4, 4, 1)]
BOX_L, BOX_W, BOX_H, WALL = 290.0, 260.0, 45.0, 4.0


@product
def corporate_ornament():
    floor = 3.0
    poses, ribbons = [], []
    for x, y, a, lvl in PILE:
        z = floor + 0.4 + lvl * (t + 0.6)
        poses.append(X.centre_pose(D, D, x, y, z, a))
        import math
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        hx, hy = 0.0, R_DISC - 6.0 + 9.0                 # ribbon loop centre beyond the hole
        ribbons.append(Pose((x + c * hx - s * hy, y + s * hx + c * hy, z + t + 1.2), (0, 0, a)))
    part, fit = ornament(COMPANY, "FROM", poses)
    part.count = 1
    comps = X.open_box("gift_box", BOX_L, BOX_W, BOX_H, WALL, floor, "velvet", -BOX_L / 2, -BOX_W / 2) + [
        Component("kraft_tissue", "box", (BOX_L - 2 * WALL, BOX_W - 2 * WALL, 0.4), "hardboard",
                  [Pose((-BOX_L / 2 + WALL, -BOX_W / 2 + WALL, floor))]),
        Component("ribbon_loop", "torus", (9.0, 1.3), "velvet", ribbons),
    ]
    prod = Product(
        SLUG, "Corporate Snowflake Ornament", TIERS[1][1], "corporate",
        f"Ornament, {D:.0f} mm (4.4 in) birch snowflake, {t} mm thick, engraved \"HAPPY HOLIDAYS FROM "
        f"{COMPANY}\" on its medallion, with a red satin ribbon; sold in bulk, nested on 12 x 20 in sheets.",
        [part], components=comps, camera="top_3q", stand="table", priority=1,
        hardware=["1 x 10 in red satin ribbon, 3/8 in (bought by the 100 yd roll), per ornament"],
        assembly=["Thread the ribbon through the hole at the top of the medallion, tie the ends in a knot about 7 cm "
                  "above the ornament and trim the tails at an angle.",
                  "Hang it on the tree, or tie it to a gift bag or a client card."],
        sample_text=f"HAPPY / HOLIDAYS / FROM / {COMPANY}",
        personalization="COMPANY (up to ~2 x 10 characters on two lines; longer names shrink to fit) and the "
                        "middle line (FROM, or a recipient NAME per ornament via the CSV).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = D
    prod._text_fit = fit
    notes, m10, _ = X.b2b_notes(prod, TIERS, box=PACK, unit="ornament", hw_note="(ribbon) ",
                                box_note=f"packaging ${PACK:.2f} (carton share + tissue layers; bulk only)")
    prod.process_notes = NOTES_HEAD + "\n" + notes + f"\n**Margin at 10 ornaments: {m10 * 100:.1f}%.**\n\n" + TOUCH
    return prod


NOTES_HEAD = """FIX 2026-10-30 (audit 143: $18 each with no volume break vs Etsy bulk $5-10; target $9-12 at 50+ after re-costing on birch and gang-cutting). Maple 3.2 -> Baltic birch 3 mm at Pololu (material $0.47 vs $1.25 an ornament), nested (gang-cut) on 12 x 20 in sheets; engraving was already minimal (5 small line boxes, ~3.2 sq in). New tiers $55 sample / 16 / 15.50 / 15 / 15 for 1 / 10 / 25 / 50 / 100 (was 55 / 18 / 17.75 / 17.50 / 17.50): $15 at 50+ (47% margin). The audit's $9-12 is NOT reachable at costing.py's estimated rates: cutting the snowflake (22 in, $3.30) and the engraving ($3.20) alone are ~$6.50 an ornament, so $10 would be ~25%. Loses no money, but a real Pololu quote on a 100-piece nest is needed before going lower (50% at $10 needs a laser cost of ~$4.40).

**Vendor split.** Everything at **Pololu** (Las Vegas): one material, Baltic birch 3 mm, cut, engraved and packed there. Nothing at Ponoko. Ribbon from a hardware supplier, drop-shipped to Pololu.

B2B kit for dental and medical offices, realtors, banks and small firms that send client gifts. Sold by quantity; a single ornament is a $55 sample (the $25 Pololu minimum). Prices are guesses: engraved wooden corporate ornaments sell for about $10-20 each at 10-50 pieces and $8-12 at 100+. The unit cost barely falls with quantity (laser cut + engraving dominate), so the volume discount is small.

Round 13 rule (small engraving boxes): the snowflake is CUT, not engraved; only the five text lines are engraved, each line 6 mm caps bold sans, spaced 4.4 mm apart so each line is billed as its own small box (about 3.2 sq in in total) instead of one large block. The concept's "ring" is the solid hexagonal medallion the arms grow from; a text ring would roughly double the billed engraving area.

Nesting: `python kit_corporate_ornament.py --nest N` packs N ornaments on 12 x 20 in birch 3 mm sheets (97 x 112 mm each). A sample 100-piece nest is in `batch/standard-100/`.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave the nested birch sheets, pop the ornaments out, pack them in tissue layers | Pololu | No finish; birch comes off the laser clean. Ask the fabricator to tie ribbons (a few seconds each) or ship the ribbon cut to length |
| Ribbon | Hardware supplier, drop-shipped to the fabricator | Stock items |
| Company name / names list -> nested sheets | Andrew (once per order) | `python kit_corporate_ornament.py --csv clients.csv`; an order form that writes the CSV removes it |
| Client logo instead of text | Andrew | Not in this version: a logo would replace HAPPY/HOLIDAYS; convert to filled outlines with strokes of 2 mm or more |
| Tie and hand out | Customer | |
"""


def _make(r):
    p, fit = ornament(r.get("company") or COMPANY, r.get("name") or "FROM")
    return p, f"{r.get('company') or COMPANY}-{r.get('name', '')}", fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Corporate ornament: nested sheets of identical or per-row ornaments")
    ap.add_argument("--csv", help="columns company [, name, order_id]")
    ap.add_argument("--nest", type=int, help="number of identical ornaments to nest")
    ap.add_argument("--name", default=None, help="batch folder name")
    a = ap.parse_args()
    if a.csv:
        out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["company"], _make, ["company", "name"],
                                   shared_note="Plus {n} ribbons.")
        rows = [r for r in R.read_csv(a.csv) if r.get("company")]
        n, s = R.write_nest([_make(r)[0] for r in rows], out, "ornaments", "Snowflake ornaments (birch 3 mm)")
        print(f"nested {n} ornaments on {s} sheet(s)")
        R.print_manifest(out, man, "company")
    elif a.nest:
        out = os.path.join(R.PROD_DIR, SLUG, "batch", a.name or f"standard-{a.nest}")
        p, _ = ornament()
        n, s = R.write_nest([p] * a.nest, out, "ornaments", "Snowflake ornaments (birch 3 mm)")
        print(f"nested {n} ornaments on {s} sheet(s) -> {out}")
    else:
        ap.error("give --csv or --nest")
    sys.exit(0)
