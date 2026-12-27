"""B2B / bulk kit (round 13, #158): walnut bookmarks with a cut-out reading lamp, "MAPLE GROVE BOOK CLUB".

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 158 (no concept picture yet; built from the text):
a fan of thin walnut bookmarks with a cut-out reading-lamp silhouette and a small engraved
"MAPLE GROVE BOOK CLUB", with tassels, on an open book.

One laser part per bookmark + one bought tassel:
  bookmark  walnut 3.2, 38 x 140 mm (1.5 x 5.5 in), rounded ends; a desk-lamp silhouette CUT through
            (round 13: cut, not engraved) and a 5 mm tassel hole; CLUB engraved as two short lines running
            up the bookmark (6 mm caps), the only engraving. Optional per-member NAME (CSV) adds a third line.
  tassel    bought 3 in silk tassel with a loop (larks-head knot through the hole).
Sold by quantity (book clubs, libraries, bookshops, schools). The product's unit is ONE bookmark; the 3D
shows a fan of five on an open book, as in the concept.
NESTING:  python kit_book_club_bookmarks.py --nest 100                    # 100 identical bookmarks
          python kit_book_club_bookmarks.py --csv members.csv [--name fall-2026]   # one per member
CSV columns: name [, order_id]. Output: 06_Production_Files/book-club-bookmarks/batch/<name>/.

World: book lying open on a table, bookmarks flat on its right-hand page, mm.
"""
import math
import os
import sys

from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import r10_art as A
import r12_corp as R
import r13_hobby as H
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "book-club-bookmarks"
CLUB = ("MAPLE GROVE", "BOOK CLUB")
MAT = "walnut_3"
BW, BL = 38.1, 139.7                     # 1.5 x 5.5 in
HOLE_D, HOLE_TOP = 5.0, 7.5
CAP = 6.0
FONT = "sans_bold"                       # bold sans: 6 mm caps read at a glance
HW_COST = 0.22                           # ESTIMATE: 3 in silk tassel with loop, by the 100
PACK = 0.30                              # ESTIMATE: kraft sleeve each + carton share (bulk)
TIERS = [(1, 35), (10, 16), (25, 15), (50, 14.5), (100, 14)]


def outline():
    s = G.rrect(BW, BL, 6.0)
    return s.difference(G.circle(BW / 2, BL - HOLE_TOP, HOLE_D / 2, 24))


def lamp(cx, y0, s=1.0):
    """Desk (anglepoise) lamp silhouette, base at y0, ~28 x 44 mm: base, two arms, knuckles, conical shade
    hanging from the head and pointing down at the 'desk'."""
    base = G.rrect(18 * s, 4.5 * s, 2.0 * s, cx - 2 * s, y0)
    p0, p1, p2 = (cx + 6 * s, y0 + 4 * s), (cx - 8 * s, y0 + 21 * s), (cx + 4 * s, y0 + 38 * s)
    arms = unary_union([A.ln([p0, p1], 3.4 * s), A.ln([p1, p2], 3.4 * s)])
    knuckles = unary_union([G.circle(*p1, 2.7 * s, 24), G.circle(*p0, 2.5 * s, 24), G.circle(*p2, 2.7 * s, 24)])
    L, w0, w1 = 14 * s, 5.0 * s, 14.0 * s                       # cone: neck width, mouth width
    shade = Polygon([(0, -w0 / 2), (L, -w1 / 2), (L, w1 / 2), (0, w0 / 2)])
    shade = A.place(shade, p2[0] + 0.5 * s, p2[1] - 1.5 * s, -74.0)
    return unary_union([base, arms, knuckles, shade]).buffer(0.5).buffer(-0.5)


def engrave(lines=CLUB, name=""):
    """Club lines (and an optional NAME) running up the bookmark, as a block below the lamp."""
    ls = list(lines) + ([name] if name else [])
    gap = 3.2
    blk_w = len(ls) * CAP + (len(ls) - 1) * gap
    out, fits = [], []
    for i, ln in enumerate(ls):
        y = -blk_w / 2 + (len(ls) - 1 - i) * (CAP + gap)
        g, f = R.fit_text(ln, FONT, CAP, 0, y, 66.0, 0.4)
        out.append(g)
        fits.append(f)
    g = unary_union(out)
    g = affinity.rotate(g, 90, origin=(0, 0))
    return G.fit_block_center(g, BW / 2, 12.0 + 31.0), min(fits)


def bookmark_part(name="", poses=None):
    eng, fit = engrave(CLUB, name)
    shape = outline().difference(lamp(BW / 2 - 2.0, 82.0))
    return Part("bookmark", MAT, shape, engrave=eng, poses=poses or [Pose()],
                note="Walnut 3.2 bookmark: lamp window and tassel hole cut through; club name engraved on the top "
                     "face, reading up the bookmark."), fit


# open book (cm-scale props) and a fan of five bookmarks on the right-hand page
BOOK_W, BOOK_H, BOOK_T = 135.0, 200.0, 12.0
FAN = [(-66.0, 0), (-78.0, 1), (-90.0, 2), (-102.0, 3), (-114.0, 4)]   # rotation (deg), stack level


@product
def book_club_bookmarks():
    px, py = -BOOK_W * 0.72, -6.0                                    # fan pivot (bottom of the bookmarks)
    poses, tassels, cords = [], [], []
    z0 = 3.0 + BOOK_T
    for a, k in FAN:
        R_ = H.rz(a)
        poses.append(H.pose_pivot(R_, (BW / 2, 0.0, 0.0), (px, py, z0 + k * (T(MAT) + 0.05))))
        # tassel: a short cord out of the hole, then the tassel lying on the page past the top
        ca, sa = math.cos(math.radians(a + 90)), math.sin(math.radians(a + 90))
        hx, hy = px + (BL - HOLE_TOP) * ca, py + (BL - HOLE_TOP) * sa
        zc = z0 + k * (T(MAT) + 0.05) + T(MAT) / 2
        zt = z0 + 3.0                                               # tassel lies on the page
        run = 14.0
        pitch = math.degrees(math.atan2(zc - zt, run))
        cords.append(Pose((hx, hy, zc), H.euler_xyz(H.rz(a + 90) @ H.ry(90 + pitch))))
        tx, ty = hx + run * ca, hy + run * sa
        tassels.append(Pose((tx, ty, zt), (0, 90, a + 90)))
    bm, fit = bookmark_part("", poses)
    bm.count = 1
    comps = [
        Component("book_cover", "box", (2 * BOOK_W + 10, BOOK_H + 8, 3.0), "navy",
                  [Pose((-BOOK_W - 5, -BOOK_H / 2 - 4, 0.0))]),
        Component("book_pages_left", "box", (BOOK_W, BOOK_H, BOOK_T), "paper", [Pose((-BOOK_W - 1, -BOOK_H / 2, 3.0))]),
        Component("book_pages_right", "box", (BOOK_W, BOOK_H, BOOK_T), "paper", [Pose((1.0, -BOOK_H / 2, 3.0))]),
        Component("tassel_loop", "cyl", (0.9, 14.0), "tassel", cords),
        Component("tassel", "cyl", (3.0, 48.0), "tassel", tassels),
    ]
    prod = Product(
        SLUG, "Book Club Bookmarks", TIERS[2][1], "corporate",
        f"Bookmark, {BW:.0f} x {BL:.0f} x {T(MAT)} mm (1.5 x 5.5 in): walnut with a cut-out reading-lamp silhouette "
        f"and \"{' '.join(CLUB)}\" engraved up its length, with a silk tassel; sold in bulk for book clubs.",
        [bm], components=comps, camera="top_3q", stand="table", priority=1,
        hardware=["1 x 3 in silk tassel with a hanging loop per bookmark (navy; bought by the 100)",
                  "1 x kraft bookmark sleeve per bookmark"],
        assembly=["Push the tassel's loop through the hole from the front, pass the tassel through the loop and "
                  "pull it snug (a larks-head knot)."],
        sample_text=" / ".join(CLUB),
        personalization="CLUB (two lines of up to ~12 characters); optional per-member NAME via the CSV "
                        "(third line); the lamp can be swapped for another cut-out (book stack, coffee cup) in "
                        "`lamp()`.",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = BL
    notes, res = R.cost_notes(prod, TIERS, box=PACK, unit="bookmark", hw_note="(tassel) ",
                              box_note=f"packaging ${PACK:.2f} (kraft sleeve + carton share; bulk only)")
    m10 = [m for q, _, _, m in res if q == 10][0]
    prod.process_notes = NOTES_HEAD.format(eng=H.eng_lines(prod), m10=m10 * 100,
                                           cut=bm.shape.boundary.length / 25.4) + "\n" + notes + "\n" + TOUCH
    return prod


NOTES_HEAD = """B2B / bulk kit for book clubs, libraries, bookshops and school reading programmes. Sold by quantity; a single bookmark is a $35 sample (the $25 laser minimum). Built from the written concept (no concept picture this round).

Round 13 choices: the reading lamp is CUT through (a window, no engraving cost); the club name is the only engraving, two 6 mm-cap lines in bold sans running up the bookmark so the billed box stays small ({eng}). Bookmark {cut:.1f} in of cut. Margin at an order of 10: **{m10:.1f}%**.

PRICE vs MARKET (plain answer): wooden bookmarks on Etsy sell for ~$8-18 each (single personalised walnut ones with a tassel ~$12-18), bulk club orders ~$8-12 each. 50% at the COSTING.md rates needs about $14 per bookmark (cost ~$6.90), so **50% is NOT reachable at the usual bulk price**; the tiers below are priced like single retail bookmarks, at the top of the market. The cost is cut length on 3.2 mm walnut (~$3.30) and the $2.10 engraving box. Two ways down, both need Pololu's answer: (1) common-line nesting (bookmarks sharing their long edges on the sheet; square ends) cuts ~35% of the cut length, (2) 1/16 in (1.6 mm) walnut veneer ply, the usual bookmark stock, if Pololu stocks it at a lower rate. Together they should allow ~$10-11 at 50%.

Nesting: `python kit_book_club_bookmarks.py --nest N` packs N bookmarks on 12 x 20 in walnut 3.2 sheets with a 1.5 mm web (7 x 3 = 21 per sheet). A sample 50-bookmark nest is in `batch/standard-50/`.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave the nested sheets, pop the bookmarks out | Fabricator (e.g. Pololu) | |
| Knot the tassels on, sleeve, pack | Fabricator (a few seconds each), or ship tassels loose for the club to knot | Ask the fabricator for a per-piece price |
| Tassels, sleeves | Hardware supplier, drop-shipped to the fabricator | 3 in silk tassels by the 100 |
| Club name -> files | Andrew (2 minutes per order) | Edit CLUB and run `--nest N`; an order form that does it removes the step |
| Member names -> nested sheets (optional) | Andrew | `python kit_book_club_bookmarks.py --csv members.csv` |
"""


def _make(r):
    p, fit = bookmark_part(r["name"])
    return p, r["name"], fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Book-club bookmarks: nested sheets of identical or per-member bookmarks")
    ap.add_argument("--csv", help="columns name [, order_id] (one personalised bookmark per row)")
    ap.add_argument("--nest", type=int, help="number of identical bookmarks to nest")
    ap.add_argument("--name", default=None, help="batch folder name")
    a = ap.parse_args()
    if a.csv:
        out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["name"], _make, ["name"],
                                   shared_note="Plus {n} tassels and sleeves.")
        rows = [r for r in R.read_csv(a.csv) if r.get("name")]
        n, s = R.write_nest([_make(r)[0] for r in rows], out, "bookmarks", "Bookmarks (walnut 3.2)")
        print(f"nested {n} bookmarks on {s} sheet(s)")
        R.print_manifest(out, man, "name")
    elif a.nest:
        out = os.path.join(R.PROD_DIR, SLUG, "batch", a.name or f"standard-{a.nest}")
        bm, _ = bookmark_part("")
        n, s = R.write_nest([bm] * a.nest, out, "bookmarks", "Bookmarks (walnut 3.2)")
        print(f"nested {n} bookmarks on {s} sheet(s) -> {out}")
    else:
        ap.error("give --csv or --nest")
    sys.exit(0)
