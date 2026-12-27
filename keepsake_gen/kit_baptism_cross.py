"""Profit kit (round 14, #171): baptism wall cross, walnut, with a CUT-OUT dove and "NOAH — BAPTIZED 05.10.2026".

2026-10-29 AUDIT FIX (AUDIT_5 #168): the cut-out dove was a lumpy blob. It is redrawn here (dove()) as the classic
olive-branch peace dove: slim body, round head and beak flying left, both wings raised in a V with pointed feather
tips, a three-feather fanned tail and an olive sprig with five leaves in the beak. (The Codex art pass was tried
twice: the first drawing read as a hand and the second run hit the Codex usage limit, so the dove is hand-built
from spline points.) The gallery photo's ~10 mm cross must be regenerated from this 3.2 mm part. Walnut from
Ponoko. Backup: _replaced/kit_baptism_cross_pre_fix.py.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 171 (built from the text).

  cross   x1, walnut 3.2, a Latin cross 8 x 12 in with 64 mm arms: a flying dove CUT THROUGH in the upper arm (own
          geometry, r14_family.dove), NOAH engraved across the cross-bar, a short rule, BAPTIZED and the date
          engraved down the lower stem.
  hanging 2 pairs of removable picture-hanging strips (bought) on the back of the cross-bar.

Different from the catalog `baby-blessing-plaque` (a rectangular maple plaque with an engraved verse): this is a
cross-shaped walnut part with a cut-out dove and a short engraved name and date.

Parameters: NAME, DATE. Per-order batch:
    python kit_baptism_cross.py --csv baptisms.csv [--name may]     # columns: name, date [, order_id]
World: cross on the wall plane y = 0, front toward -Y, foot of the cross at z = 0, mm.
"""
import sys

from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import r10_art as A

import geom as G
import r12_corp as R
import r13_home as H
import r14_family as F
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "baptism-cross"
NAME, DATE = "NOAH", "05.10.2026"
MAT = "walnut_3"
t = T(MAT)
CW, CH = 203.0, 305.0           # 8 x 12 in
ARM = 66.0                      # arm width
BAR_Z = 196.0                   # cross-bar centre height
DOVE_W = 58.0                   # was 54 (the new dove's olive sprig needs the room)
NAME_CAP, SMALL_CAP = 15.0, 7.0
PRICE = 49.0
HW_COST = 0.45                  # ESTIMATE: 2 pairs of removable picture-hanging strips (bulk)
BOX = 4.0


def cross_outline():
    stem = G.rrect(ARM, CH, 4.0, CW / 2 - ARM / 2, 0.0)
    bar = G.rrect(CW, ARM, 4.0, 0.0, BAR_Z - ARM / 2)
    # small concave fillets in the four inner corners
    return unary_union([stem, bar]).buffer(3.0, join_style="round").buffer(-3.0, join_style="round")


def dove(width=DOVE_W):
    """Classic olive-branch peace dove, flying left (AUDIT_5 #168 redraw; own geometry): slim body, round head
    and beak, near and far wings raised in a V with pointed feather tips, fanned tail, olive sprig in the beak.
    One solid shape (cut through), `width` wide, centred on (0, 0)."""
    body = Polygon(H.catmull_rom([(-47, 10), (-40, 17), (-33, 19), (-26, 15), (-12, 9), (6, 5), (24, 3),
                                  (28, -4), (12, -8), (-10, -8), (-26, -4), (-36, 4), (-42, 7)], 8)).buffer(0)
    head = G.circle(-35, 13, 7.5, 48)
    beak = Polygon([(-41, 15), (-50, 11.5), (-41, 9)])
    tail = Polygon([(22, 4), (52, 15), (44, 5), (56, 2), (45, -3), (51, -10), (22, -6)])
    near = Polygon(H.catmull_rom([(-20, 10), (-25, 26), (-22, 42), (-15, 56)], 6)[:-1]
                   + [(-11, 63), (-6, 50), (2, 59), (2, 46), (12, 51), (9, 38), (20, 41), (14, 29), (24, 29),
                      (8, 6)]).buffer(0)
    far = Polygon([(2, 7), (8, 26), (15, 44), (18, 41), (25, 47), (24, 36), (32, 39), (28, 28), (37, 28), (16, 4)])
    stem = LineString(H.open_spline([(-47, 10), (-52, 3), (-58, -4), (-62, -12)], 8)).buffer(1.4, cap_style=1)
    leaves = [A.place(A.lens(11, 0.42), x, y, a)
              for (x, y, a) in ((-52, 3, 120), (-56, -2, 230), (-59, -7, 135), (-61, -12, 245), (-62, -13, 180))]
    g = unary_union([body, head, beak, tail, near, far, stem] + leaves)
    minx, miny, maxx, maxy = g.bounds
    k = width / (maxx - minx)
    g = affinity.scale(g, k, k, origin=(0, 0)).buffer(0.5).buffer(-0.5)
    return G.fit_block_center(g, 0.0, 0.0)


def dove_hole():
    top = CH - (BAR_Z + ARM / 2)                  # length of the upper arm above the cross-bar
    return G.fit_block_center(dove(DOVE_W), CW / 2, BAR_Z + ARM / 2 + top * 0.5 + 2.0)


def text(name=NAME, date=DATE):
    """NAME across the bar (centred on the crossing), rule, BAPTIZED, DATE down the lower stem."""
    n, _ = H.bold_text(name, "serif_bold", NAME_CAP, CW / 2, 0.0, max_w=CW - 24.0, tracking=4.0)
    n = G.fit_block_center(n, CW / 2, BAR_Z)
    rule = H.rule(CW / 2, BAR_Z - ARM / 2 - 16.0, 22.0)
    b, _ = H.bold_text("BAPTIZED", "sans_bold", SMALL_CAP, CW / 2, 0.0, max_w=ARM - 10.0, tracking=1.0)
    b = G.fit_block_center(b, CW / 2, BAR_Z - ARM / 2 - 32.0)
    d, _ = H.bold_text(date, "sans_bold", SMALL_CAP, CW / 2, 0.0, max_w=ARM - 10.0, tracking=0.6)
    d = G.fit_block_center(d, CW / 2, BAR_Z - ARM / 2 - 46.0)
    wn = G.text_width(name, "serif_bold", NAME_CAP) + 4.0 * len(name)
    fit = min(1.0, (CW - 24.0) / wn) if wn else 1.0
    return unary_union([n, rule, b, d]), fit


def cross_part(name=NAME, date=DATE, poses=None):
    eng, fit = text(name, date)
    return Part("cross", MAT, cross_outline().difference(dove_hole()), engrave=eng, poses=poses or [Pose()],
                note="Walnut 3.2 cross: dove CUT THROUGH in the upper arm, name / BAPTIZED / date engraved on the front "
                     "(top) face."), fit


NOTES_HEAD = """Profit-designed round 14 kit: ONE walnut part. The dove is CUT (round 14 rule: prefer cut shapes), so the wall shows through it; only the name, a short rule, BAPTIZED and the date are engraved (bold: serif 15 mm caps for the name, sans 7 mm caps with 2 mm strokes for the rest).

Wording exact: "NOAH — BAPTIZED 05.10.2026". On the cross the em dash becomes a short engraved rule between the name on the cross-bar and BAPTIZED / 05.10.2026 stacked on the lower stem (the 66 mm stem is too narrow for the whole line at a readable size).

**AUDIT FIX 2026-10-29 (AUDIT_5 #168).** The old dove (`r14_family.dove`) was a lumpy blob that read as a leaf or a bird sitting badly. The new dove (`dove()` in this module, own geometry from spline points) is the classic olive-branch peace dove: slim body, round head and short beak flying left, near and far wings raised in a V with pointed feather tips, a three-feather fanned tail and an olive sprig with five almond leaves in the beak; 58 mm wide, one cut-through shape, at least 6 mm of walnut all round it. The Codex art pass was tried: the first drawing read as a hand and the second run hit the Codex usage limit, so this one is hand-built. **Gallery:** the gallery photo shows a ~10 mm thick cross; the product is 3.2 mm, so the photo must be regenerated from this render before listing.

**Vendor split:** the one walnut 3.2 part goes to **Ponoko** (solid walnut; Pololu has none; 203 x 305 mm fits the 295 x 508 mm walnut limit). One vendor; strips drop-shipped.

Related catalog item: `baby-blessing-plaque` (products.py) is a 10 x 7 in rectangular maple plaque with an engraved blessing verse. This kit is a different product: a cross-shaped walnut part with a cut-out dove and only a name and date.

Material and price decision: walnut 3.2 at $49 gives ~51% at batch 10. In walnut 6.4 the cross makes only 38% at $49 (50% needs ~$61): the cross's bounding box wastes sheet and the 6.4 cut rate is higher. A 6.4 "heirloom" version at $64 is a possible upsell; it would hang on a sawtooth hanger.

Test cut for Andrew: none needed beyond a first-article check of the dove's tail and wing-tip points (sharp inner points of a cut hole can scorch).
"""

TOUCH = [
    ("Cut and engrave the cross (walnut 3.2), pack with the strips and a card", "Fabricator (Ponoko)",
     "One material, one part"),
    ("Picture-hanging strips", "Hardware supplier, drop-shipped to the fabricator", "Stock item"),
    ("Per-order name and date into the SVG", "Andrew",
     "`python kit_baptism_cross.py --csv baptisms.csv` writes one file per order; an order form that writes the CSV "
     "removes it"),
    ("Stick the strips on, hang", "Customer", ""),
]


@product
def baptism_cross(name=NAME, date=DATE):
    part, fit = cross_part(name, date, [upright(-CW / 2, 0.0, 0.0)])
    comps = []
    summary = (f"Baptism wall cross: one walnut cross {CW:.0f} x {CH:.0f} x {t} mm (8 x 12 in) with a dove cut through "
               f"and \"{name}\" / \"BAPTIZED {date}\" engraved; hangs with removable strips.")
    prod = Product(
        SLUG, "Baptism Wall Cross", PRICE, "family", summary, [part], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=["2 pairs of removable picture-hanging strips (Command-type, medium)"],
        assembly=[
            "Optional: wipe the cross with a food-safe oil or wax and let it dry 24 h (it ships ready to hang).",
            "Press each strip pair together and stick one on the back of each end of the cross-bar.",
            "Peel the liners, check the cross is upright and press it to the wall for 30 s; the wall shows through "
            "the dove.",
        ],
        sample_text=f"{name} / BAPTIZED / {date}",
        personalization="NAME (up to ~8 letters at full size; longer names shrink, the batch flags below 85%) and DATE.",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = CH
    prod._text_fit = fit
    return F.finish(prod, PRICE, NOTES_HEAD, TOUCH, box=BOX,
                    market="personalised wooden baptism / christening wall crosses sell for about $30-65 on Etsy; walnut "
                           "with a cut-out dove mostly $40-60",
                    hw_note="(2 strip pairs) ")


def _make(r):
    p, fit = cross_part(r["name"].upper(), r["date"])
    return p, f"{r['name']} {r['date']}", fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Baptism cross: one file per row")
    ap.add_argument("--csv", required=True, help="columns name, date [, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["name", "date"], _make, ["name", "date"],
                               shared_note="Plus {n} sets of 2 strip pairs.")
    R.print_manifest(out, man, "name")
    sys.exit(0 if all(m["file"] for m in man) else 1)
