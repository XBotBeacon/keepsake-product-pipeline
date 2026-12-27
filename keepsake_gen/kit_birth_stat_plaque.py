"""Profit kit (round 14, #170): birth-stat plaque, one walnut plaque with a CUT-OUT pair of baby footprints and the
birth stats engraved: "MILO — 04.02.2026 — 7 LB 6 OZ — 20 IN".

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 170 (built from the text).

  plaque  x1, walnut 3.2, arch-topped 7 x 9 in: a pair of baby footprints CUT THROUGH (sole + 5 separate toes
          each, every web >= 3 mm) so the wall shows through; under them the name and two stat lines engraved
          (bold sans, 2 mm strokes, small blocks).
  hanging 2 pairs of removable picture-hanging strips (bought); it also stands on a small plate easel.

Different from the catalog `baby-stats-plaque` (sage-painted birch backer + engraved maple panel, two parts, a
glued layup): this is ONE walnut part, the footprints are cut, not engraved, and nothing is painted or glued.

Parameters: NAME, DATE, WEIGHT, LENGTH. Per-order batch:
    python kit_birth_stat_plaque.py --csv births.csv [--name oct]    # columns: name, date, weight, length [, order_id]
World: plaque on the wall plane y = 0, front toward -Y, bottom at z = 0, mm.
"""
import sys

from shapely.ops import unary_union

import geom as G
import r12_corp as R
import r13_home as H
import r14_family as F
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "birth-stat-plaque"
NAME, DATE, WEIGHT, LENGTH = "MILO", "04.02.2026", "7 LB 6 OZ", "20 IN"
MAT = "walnut_3"
t = T(MAT)
W, HT = 178.0, 229.0             # 7 x 9 in
FOOT = 74.0                      # footprint length
NAME_CAP, STAT_CAP = 17.0, 7.0
PRICE = 49.0
HW_COST = 0.45                   # ESTIMATE: 2 pairs of removable picture-hanging strips (bulk)
BOX = 4.0


def outline():
    return G.arch_top(W, HT, rise=34.0)


def feet():
    return F.footprint_pair(W / 2, HT - 92.0, FOOT, gap=12.0, tilt=7.0)


def stats(name=NAME, date=DATE, weight=WEIGHT, length=LENGTH):
    """Engraving: NAME / rule / DATE / WEIGHT — LENGTH. Returns (geometry, text fit)."""
    mw = W - 30.0
    n, _ = H.bold_text(name, "sans_bold", NAME_CAP, W / 2, 0.0, max_w=mw, tracking=3.0)
    n = G.fit_block_center(n, W / 2, 74.0)
    d, _ = H.bold_text(date, "sans_bold", STAT_CAP, W / 2, 0.0, max_w=mw, tracking=1.5)
    d = G.fit_block_center(d, W / 2, 45.0)
    s_txt = f"{weight} — {length}"
    w_full = G.text_width(s_txt, "sans_bold", STAT_CAP) + 1.5 * len(s_txt)
    s, _ = H.bold_text(s_txt, "sans_bold", STAT_CAP, W / 2, 0.0, max_w=mw, tracking=1.5)
    s = G.fit_block_center(s, W / 2, 28.0)
    rule = H.rule(W / 2, 59.0, 26.0)
    fit = min(1.0, mw / w_full) if w_full else 1.0
    return unary_union([n, rule, d, s]), fit


def plaque_part(name=NAME, date=DATE, weight=WEIGHT, length=LENGTH, poses=None):
    eng, fit = stats(name, date, weight, length)
    return Part("plaque", MAT, outline().difference(feet()), engrave=eng, poses=poses or [Pose()],
                note="Walnut 3.2 plaque: footprints CUT THROUGH (sole + 5 toes each, webs >= 3 mm), stats engraved on "
                     "the front (top) face."), fit


NOTES_HEAD = """Profit-designed round 14 kit: ONE walnut part, footprints CUT instead of engraved (round 14 rule: prefer cut shapes), the stats in three small engraved blocks (5.4 sq in billed in all). No paint, no glue, no backer.

Wording exact: "MILO — 04.02.2026 — 7 LB 6 OZ — 20 IN". On the plaque the first two dashes become line breaks (the name, a short engraved rule, the date), and the last stays as an em dash between weight and length: MILO / — / 04.02.2026 / 7 LB 6 OZ — 20 IN.

Footprints: drawn as own geometry (`r14_family.baby_foot`): a sole and five separate round toes per foot, big toes on the inside, every gap at least 3 mm so the toe webs survive cutting and handling (the rule is 2 mm). 74 mm long, close to a real newborn foot (~75-80 mm).

Related catalog item: `baby-stats-plaque` (products.py) is a 12 x 7 in two-part plaque, a sage-painted birch backer with an engraved maple panel glued on. This kit is a different product: one walnut part, cut-out footprints, nothing painted or glued, and about half the cost.

Material and price decision: walnut 3.2 at $49 gives ~53% at batch 10. The same plaque in walnut 6.4 needs $59 for 50% (cut length is 40% dearer per inch), so 3.2 is the default; a 6.4 "heirloom" version at $59 is a possible upsell.

Test cut for Andrew: the smallest toes are 4.3 mm holes in 3.2 mm walnut ply; check they cut clean (no charred-through webs) on the first plaque.
"""

TOUCH = [
    ("Cut and engrave the plaque (walnut 3.2), pack with the strips and a card", "Fabricator (e.g. Pololu)",
     "One material, one part"),
    ("Picture-hanging strips", "Hardware supplier, drop-shipped to the fabricator", "Stock item"),
    ("Per-order name and stats into the SVG", "Andrew",
     "`python kit_birth_stat_plaque.py --csv births.csv` writes one file per order; an order form that writes the CSV "
     "removes it"),
    ("Stick the strips on, hang", "Customer", ""),
]


@product
def birth_stat_plaque(name=NAME, date=DATE, weight=WEIGHT, length=LENGTH):
    part, fit = plaque_part(name, date, weight, length, [upright(-W / 2, 0.0, 0.0)])
    comps = []
    summary = (f"Birth-stat plaque: one walnut plaque {W:.0f} x {HT:.0f} x {t} mm (7 x 9 in), arched top, a pair of "
               f"baby footprints cut through, \"{name}\", \"{date}\" and \"{weight} — {length}\" engraved; "
               "hangs with removable strips.")
    prod = Product(
        SLUG, "Birth Stat Plaque", PRICE, "family", summary, [part], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=["2 pairs of removable picture-hanging strips (Command-type, medium)"],
        assembly=[
            "Optional: wipe the plaque with a food-safe oil or wax and let it dry 24 h (it ships ready to hang).",
            "Press each strip pair together and stick them on the back: one near each lower corner, 15 mm in from the "
            "edges (keep them off the footprint holes).",
            "Peel the liners, press the plaque to the wall for 30 s; the wall colour shows through the footprints. "
            "Or stand it on a small plate easel on a shelf.",
        ],
        sample_text=f"{name} / {date} / {weight} — {length}",
        personalization="NAME (up to ~8 letters at full size), DATE, WEIGHT and LENGTH; longer text shrinks to fit "
                        "(the batch flags below 85%).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = HT
    prod._text_fit = fit
    return F.finish(prod, PRICE, NOTES_HEAD, TOUCH, box=BOX,
                    market="wooden birth-stat / baby-announcement plaques sell for about $30-65 on Etsy; walnut ones "
                           "with cut or engraved footprints mostly $45-60",
                    hw_note="(2 strip pairs) ")


def H_saw(cx, back_y, z_top):
    """Sawtooth hanger on the back face (render prop)."""
    return Component("sawtooth_hanger", "box", (44.0, 1.0, 8.0), "brass", [Pose((cx - 22.0, back_y, z_top - 23.0))])


def _make(r):
    p, fit = plaque_part(r["name"].upper(), r["date"], r["weight"].upper(), r["length"].upper())
    return p, f"{r['name']} {r['date']}", fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Birth-stat plaque: one plaque file per row")
    ap.add_argument("--csv", required=True, help="columns name, date, weight, length [, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["name", "date", "weight", "length"], _make,
                               ["name", "date", "weight", "length"], shared_note="Plus {n} sets of 2 strip pairs.")
    R.print_manifest(out, man, "name")
    sys.exit(0 if all(m["file"] for m in man) else 1)
