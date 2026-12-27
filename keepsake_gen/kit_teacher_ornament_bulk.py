"""Round 14 B2B / class-bulk kit #167: apple-shaped maple teacher ornaments, engraved
"THANK YOU MRS. LOPEZ — 2026", sold by quantity.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 167: apple-shaped maple ornaments engraved
"THANK YOU MRS. LOPEZ — 2026", as a bulk class gift, in a pile with ribbons.

One laser part per ornament + one ribbon:
  apple   maple 3.2, ~73 x 86 mm: apple body with a stem and one leaf (all CUT outline). Engraved (bold sans,
          each line its own small billed box): "THANK YOU" and the TEACHER line (6.5 mm caps), then the year
          flanked by two short rules (the concept's em dash). Hanger: the round14 shared pattern - the 5 mm hole
          in solid wood just under the stem.
  ribbon  the shared round14 ribbon (1/8 in red satin, 25 cm).

Buyers: room parents / PTAs (one ornament per teacher, every teacher named), schools and tutoring centres,
or a teacher buying for helpers. The product's unit is ONE ornament; quantity tiers in the README.
    python kit_teacher_ornament_bulk.py --csv teachers.csv [--name pta-2026]   # columns teacher [, year, order_id]
    python kit_teacher_ornament_bulk.py --nest 30                               # 30 identical ornaments
World: a pile of ornaments with ribbons on a classroom desk, mm.
"""
import math
import os
import sys

from shapely import affinity
from shapely.ops import unary_union

import geom as G
import r12_corp as R
import r13_xmas_b as XB
import r14_xmas as X
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "teacher-ornament-bulk"
TEACHER, YEAR = "MRS. LOPEZ", "2026"
MAT = "maple_3"
t = T(MAT)
CAP, CAP_YEAR = 6.5, 6.0
SCALE = 0.92         # apple outline scale (cut length and sheet area drive the bulk cost)
HOLE = (0.0, 22.5)
PACK = 0.20          # ESTIMATE: share of a shipping carton + tissue + a printed card (bulk; no per-piece box)
TIERS = [(1, 55.0), (10, 15.0), (25, 14.0), (50, 13.0), (100, 12.5)]


def apple():
    """Apple body (top dip, slight shoulders, dimpled base) + stem + leaf, as one outline; hole under the stem."""
    half = [(0, 29), (8, 35), (20, 37), (32, 31), (39, 18), (40, 2), (37, -14), (29, -29), (17, -38),
            (7, -38), (0, -35)]
    pts = half + [(-x, y) for x, y in reversed(half[1:-1])]
    body = X.poly(pts, 3)
    stem = affinity.rotate(G.rrect(5.5, 17.0, 2.0, -2.75, 24.0), -12, origin=(0, 26))
    leaf = affinity.rotate(G.ellipse(13.5, 43.0, 12.5, 6.0, 48), 28, origin=(2, 38))
    g = X.smooth_join(unary_union([body, stem, leaf]), 1.5)
    g = affinity.scale(g, SCALE, SCALE, origin=(0, 0))
    return X.hole_in(g, *HOLE)


def engrave(teacher=TEACHER, year=YEAR):
    g, bottom, fit = X.bold_lines([("THANK YOU", CAP, 56.0), (teacher, CAP, 58.0)], 0.0, 9.5)
    yr = X.dash_year(year, CAP_YEAR, 0.0, bottom - 5.0 - CAP_YEAR, rule=5.0, gap=2.6)
    return unary_union([g, yr]), fit


def ornament(teacher=TEACHER, year=YEAR, poses=None):
    shape, hole = apple()
    shape = affinity.translate(shape, 42, 40)
    eng, fit = engrave(teacher, year)
    eng = affinity.translate(eng, 42, 40)
    return Part("apple", MAT, shape, engrave=eng, poses=poses or [Pose()],
                note=f"Maple 3.2 apple ornament '{teacher} {year}': cut outline + 5 mm ribbon hole; text "
                     "engraved on the top face."), fit


# a loose pile of six on a desk (x, y centre, rotation, stack level)
PILE = [(-62, 40, 14, 0), (56, 46, -10, 0), (-58, -52, -18, 0), (64, -46, 22, 0), (0, -2, -4, 1), (-6, 70, 172, 0)]


@product
def teacher_ornament_bulk(teacher=TEACHER, year=YEAR):
    part, fit = ornament(teacher, year)
    b = part.shape.bounds
    W, H = b[2] - b[0], b[3] - b[1]
    poses, rib = [], []
    for i, (x, y, a, lvl) in enumerate(PILE):
        z = 18.0 + lvl * (t + 0.8)
        poses.append(XB.centre_pose(W + 2 * b[0], H + 2 * b[1], x, y, z, a))
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        hx = 42.0 + HOLE[0] - (b[0] + b[2]) / 2                    # hole relative to the part centre ...
        hy = 40.0 + HOLE[1] + 12.0 - (b[1] + b[3]) / 2             # ... and the ribbon loop just beyond it
        rib.append(Pose((x + c * hx - s * hy, y + s * hx + c * hy, z + t + 1.0), (0, 0, a)))
    part.poses = poses
    part.count = 1
    desk = [Component("desk_top", "box", (330.0, 270.0, 18.0), "walnut", [Pose((-165.0, -135.0, 0.0))]),
            Component("ribbon_loop", "torus", (11.0, 1.4), "velvet", rib),
            Component("pencil", "cyl", (3.6, 150.0), "ochre_photo", [Pose((-150.0, -132.0, 21.6), (0, 90, 18))]),
            Component("pencil_tip", "cyl", (1.6, 14.0), "pale_photo", [Pose((-7.3, -85.6, 21.6), (0, 90, 18))])]
    prod = Product(
        SLUG, "Teacher Apple Ornament (bulk)", TIERS[1][1], "christmas",
        f"Ornament, {W:.0f} x {H:.0f} x {t} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in) maple apple with stem and leaf, "
        f"engraved \"THANK YOU {teacher} — {year}\", with a red satin ribbon; sold in class / school quantities "
        "(per-teacher names from a CSV), nested on 12 x 20 in sheets.",
        [part], components=desk, camera="top_3q", stand="table", priority=1,
        hardware=[X.RIBBON_LINE],
        assembly=X.RIBBON_STEPS[:2] + ["Hand out, or tie onto a gift bag; it hangs on the tree from the loop."],
        sample_text=f"THANK YOU / {teacher} / {year}",
        personalization="TEACHER line (up to ~11 characters at full 6.5 mm caps, e.g. MRS. LOPEZ, MR. NGUYEN-HALL "
                        "shrinks) and YEAR; one row per teacher in the CSV (columns teacher [, year, order_id]).",
    )
    prod._hw_cost = X.RIBBON_COST
    prod._text_fit = fit
    notes, m10, res = X.b2b_notes(prod, TIERS, box=PACK, unit="ornament", hw_note="(ribbon) ",
                                  box_note=f"packaging ${PACK:.2f} (carton share, tissue, one printed card; bulk)")
    worst = min(m for *_, m in res)
    prod.process_notes = (NOTES_HEAD + "\n" + notes + f"\n**Margin at 10 ornaments: {m10 * 100:.1f}%; lowest tier "
                          f"{worst * 100:.1f}%** (every tier must be 50% or more).\n\n" + X.touch_table(TOUCH))
    return prod


NOTES_HEAD = """Round 14 B2B / class-bulk kit. Concept text: "apple-shaped maple ornaments engraved THANK YOU MRS. LOPEZ — 2026, as a bulk class gift, in a pile with ribbons". No concept picture yet; built from the text.

Design (profit-first): one maple 3.2 mm part per ornament. The apple, stem and leaf are the CUT outline (no engraved art). Only the three text lines are engraved, each its own small billed box (6.5 mm caps THANK YOU and the teacher line, 6 mm year with two short rules for the concept's em dash), about 2.7 sq in billed in all. Hanger: the round14 shared pattern (5 mm hole in solid wood under the stem, 1/8 in red satin ribbon). Packaging is bulk (tissue layers in one carton; no per-piece box), which is what keeps the 10-piece tier above 50%.

Who buys: room parents and PTAs ordering one ornament per teacher (a CSV of names: `python kit_teacher_ornament_bulk.py --csv teachers.csv`), school offices, tutoring centres. Prices are guesses: personalised wooden teacher ornaments sell for about $10-18 each on Etsy; bulk class orders get ~10-25% off. A single ornament is a $55 sample (it carries the whole $25 Pololu minimum).
"""

TOUCH = [
    ("Cut + engrave the nested maple sheets, pop out, pack in tissue layers with the ribbons", "Fabricator (Pololu)",
     "No finish. 12 x 20 in sheet holds ~15 apples. Ask the fabricator to tie the ribbons, or ship them pre-cut."),
    ("Ribbon", "Hardware supplier, drop-shipped to the fabricator", "1/8 in satin ribbon, pre-cut 25 cm"),
    ("Teacher list -> nested sheets", "Andrew (once per order)",
     "`--csv teachers.csv` writes one file per teacher + nested sheets; an order form that writes the CSV removes it"),
    ("Tie and hand out", "Customer", ""),
]


def _make(r):
    p, fit = ornament(r["teacher"].upper(), r.get("year") or YEAR)
    return p, r["teacher"], fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Teacher apple ornaments: per-teacher files + nested sheets")
    ap.add_argument("--csv", help="columns teacher [, year, order_id]")
    ap.add_argument("--nest", type=int, help="number of identical ornaments (stock TEACHER) to nest")
    ap.add_argument("--name", default=None, help="batch folder name")
    a = ap.parse_args()
    if a.csv:
        out, man = X.csv_batch(SLUG, a.csv, a.name, ["teacher"], _make, ["teacher", "year"],
                               "Teacher apple ornaments (maple 3.2)")
        sys.exit(0 if all(m["file"] for m in man) else 1)
    elif a.nest:
        out = os.path.join(R.PROD_DIR, SLUG, "batch", a.name or f"standard-{a.nest}")
        p, _ = ornament()
        n, s = R.write_nest([p] * a.nest, out, "apples", "Teacher apple ornaments (maple 3.2)")
        print(f"nested {n} ornaments on {s} sheet(s) -> {out}")
    else:
        ap.error("give --csv or --nest")
