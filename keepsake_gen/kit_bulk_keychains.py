"""B2B kit (round 12, #136): bulk birch keychains with a company emblem, "WELCOME TO THE TEAM".
FIX 2026-10-30 (audit 136: $12 each at 250 vs Etsy/promo $3-6; stray mug prop in the render): Baltic birch
3 mm at Pololu instead of walnut, a 10 mm emblem, text spaced into separate small engraving blocks; mug prop removed.

Concept: 09_Ideabook/concepts/round12/136-keychain-bulk.png (round12/PROMPT.md concept 136):
a pile of walnut keychains engraved with a generic company emblem and "WELCOME TO THE TEAM", with metal
rings, on a desk.

One laser part per keychain + one bought split ring:
  tag   Baltic birch 3 mm, 51 x 66 mm (2 x 2.6 in), rounded corners, 5 mm ring hole; emblem (a diamond with a
        centre dot, our own geometry) and the 3 text lines engraved on the top face. An optional NAME line
        (per person, from the CSV) makes the tag 74 mm tall.
  ring  bought 25 mm nickel-plated split ring.
NESTING: tags are laid out on 12 x 20 in sheets with a 1.5 mm web (35 standard tags per sheet):
    python kit_bulk_keychains.py --nest 100                     # 100 identical tags
    python kit_bulk_keychains.py --csv staff.csv [--name onboarding-q1]   # one tag per person, nested
CSV columns: name [, order_id]. Output: 06_Production_Files/bulk-keychains/batch/<name>/.
The product's unit is ONE keychain; the 3D shows a pile of nine, as in the concept.

World: tags lying flat on the desk (z = 0), mm.
"""
import math
import os
import sys

from shapely import affinity
from shapely.ops import unary_union

import geom as G
import r12_corp as R
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "bulk-keychains"
LINES = ("WELCOME", "TO THE", "TEAM")
MAT = "birch_3"
t = T(MAT)
TW, TH, TH_NAME = 50.8, 66.0, 76.0      # 2 in wide so WELCOME keeps 6 mm caps
HOLE_D, HOLE_TOP = 5.0, 6.5               # ring hole: diameter, centre below the top edge
CAP = 6.0
RING_R, RING_WIRE = 12.5, 0.9             # 25 mm split ring
HW_COST = 0.06                            # ESTIMATE: 25 mm split ring, bought by the 1,000
PACK = 0.25                               # ESTIMATE: poly bag each + share of a shipping carton (sold in bulk)
TIERS = [(1, 39), (10, 12), (25, 10), (50, 9), (100, 9), (250, 8.5)]   # FIX: was 59/16/13/12/11.5/11


def emblem(cx, cy, s=10.0, w=2.0):
    """Generic company emblem: a diamond outline (2 mm stroke) with a centre dot - own geometry."""
    d = affinity.rotate(G.rect(s, s, cx - s / 2, cy - s / 2), 45, origin=(cx, cy))
    return unary_union([d.difference(d.buffer(-w, join_style="mitre")), G.circle(cx, cy, 1.8, 24)])


def tag_shape(h):
    return G.rrect(TW, h, 4.0).difference(G.circle(TW / 2, h - HOLE_TOP, HOLE_D / 2, 24))


def tag_engrave(name="", lines=LINES):
    h = TH_NAME if name else TH
    top = h - HOLE_TOP - HOLE_D / 2 - 3.0
    out = [emblem(TW / 2, top - 8.0)]
    y = top - 16.0 - 4.5             # FIX: >4 mm gaps keep the emblem and each line separate engraving blocks
    fits = []
    for ln in lines:
        g, f = R.fit_text(ln, R.FONT_HEAD, CAP, TW / 2, y - CAP, TW - 6, 0.2)
        out.append(g)
        fits.append(f)
        y -= CAP + 4.5
    if name:
        g, f = R.fit_text(name, R.FONT_BODY, CAP, TW / 2, y - CAP - 1.5, TW - 6, 0.2)
        out.append(g)
        fits.append(f)
    return unary_union(out), min(fits), h


def tag_part(name="", poses=None):
    eng, fit, h = tag_engrave(name)
    return Part("tag", MAT, tag_shape(h), engrave=eng, poses=poses or [Pose()],
                note="Baltic birch 3 mm keychain tag, engraved on the top face; 5 mm hole for a 25 mm split ring."), fit


# a desk pile of nine, as in the concept (x, y, rotation)
PILE = [(-109, 46, 20), (-17, 80, 100), (86, 57, 70), (-103, -63, -15), (0, -23, 10), (103, -46, -60),
        (-40, -126, 40), (63, -132, 20), (172, 34, 130)]
PILE = [(x, y - 30, a) for x, y, a in PILE]   # FIX: pile moved forward, clear of the studio sweep (no mug prop)


@product
def bulk_keychains():
    poses = []
    rings = []
    for i, (x, y, a) in enumerate(PILE):
        zt = i * (t + 0.2)                     # stack order: overlapping tags lie on each other, never through
        # rotate the tag about its centre: place lower-left so that the centre lands at (x, y)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        lx = x - (c * TW / 2 - s * TH / 2)
        ly = y - (s * TW / 2 + c * TH / 2)
        poses.append(Pose((lx, ly, zt), (0, 0, a)))
        hx, hy = TW / 2, TH - HOLE_TOP + RING_R - 2.0         # ring centre, beyond the hole, in tag coords
        rings.append(Pose((lx + c * hx - s * hy, ly + s * hx + c * hy, zt + RING_WIRE), (0, 0, 0)))
    tag, fit = tag_part("", poses)
    tag.count = 1
    prod = Product(
        SLUG, "Bulk Birch Keychains", TIERS[3][1], "corporate",
        f"Keychain, {TW:.0f} x {TH:.0f} x {t} mm (2 x 2.6 in) birch tag engraved with a company emblem and "
        f"\"{' '.join(LINES)}\" on a 25 mm split ring; sold in bulk, nested 35 to a 12 x 20 in sheet.",
        [tag], components=[Component("split_ring", "torus", (RING_R, RING_WIRE), "brushed_alu", rings)],
        camera="top_3q", stand="table", priority=1,
        hardware=["1 x 25 mm nickel-plated split ring per keychain (bought by the 1,000)",
                  "1 x small poly bag per keychain"],
        assembly=["Open the split ring with a thumbnail (or a ring opener) and wind it through the tag's hole "
                  "until the tag hangs free."],
        sample_text=" / ".join(LINES),
        personalization="LINES (3 lines of up to ~8 characters), the emblem (replace `emblem()` with the "
                        "client's logo as geometry), optional per-person NAME via the CSV.",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = TH
    notes, _ = R.cost_notes(prod, TIERS, box=PACK, unit="keychain", hw_note="(split ring) ",
                            box_note=f"packaging ${PACK:.2f} (poly bag + carton share; bulk only)")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod


NOTES_HEAD = """FIX 2026-10-30 (audit 136, and the brief: wedding/bulk kits were priced 2-3x the market). To approach the $3-6 promo market the material, size and engraving were all cut: Baltic birch 3 mm at Pololu (was walnut 3.2, not Pololu stock), emblem 10 mm (was 12), and the emblem and each text line are spaced more than 4 mm apart so each is billed as its own small engraving block instead of one big box (billed engraving per tag 2.25 sq in, was 3.0). The render's stray coffee-mug prop is gone. New tiers $39 sample / 12 / 10 / 9 / 9 / 8.50 for 1 / 10 / 25 / 50 / 100 / 250 (was 59 / 16 / 13 / 12 / 11.50 / 11): $8.50 at 250 (was $11), still above bare promo tags ($3-6) because engraving at costing.py's $1 per sq in is half the cost (~$4.40 a tag); a real Pololu quote on a 250-tag nest is the next lever.

**Vendor split.** Everything at **Pololu** (Las Vegas): one material (Baltic birch 3 mm), nested sheets cut and engraved there, rings threaded and bagged there. Nothing at Ponoko. Split rings and bags from a hardware supplier, drop-shipped to Pololu. A walnut upgrade (Ponoko) is possible at about +$1.50 a tag.

B2B kit for onboarding, conferences and client gifts. Sold by quantity; a single keychain is a $39 sample (the $25 laser minimum). Prices are guesses.

Engraving, top face only: emblem 12 mm diamond with a 2 mm stroke and 3.6 mm dot (own geometry, no font glyphs), text 6 mm caps bold sans (3 lines), optional name 6 mm caps sans. The emblem is a placeholder for the client's logo: convert the logo to filled outlines with strokes of 2 mm or more.

Nesting: `python kit_bulk_keychains.py --nest N` packs N tags on 12 x 20 in birch 3 mm sheets with a 1.5 mm web (5 x 7 = 35 per sheet). The cost model bills material by each tag's box x 1.15, close to the real nest yield.

Size: 2 in wide (the concept's tags look ~1.5 in) so WELCOME keeps the 6 mm caps of the bold-engraving rule.

Qty 1 is priced as a sample ($39) because the $25 Pololu minimum alone is more than a keychain's price.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave the nested sheets, pop the tags out, thread rings, bag | Pololu (birch 3 mm) | Ask the fabricator to thread the rings and bag (a few seconds each); otherwise the customer threads them |
| Split rings, poly bags | Hardware supplier, drop-shipped to the fabricator | 25 mm split rings by the 1,000 |
| Client logo -> geometry | Andrew (once per client) | Vectorise the logo into `emblem()`; a logo-upload step with a stroke-width check would remove it |
| Names list -> nested sheets | Andrew | `python kit_bulk_keychains.py --csv staff.csv`; an upload form would remove it |
| Hand them out | Customer | |
"""


def _make(r):
    p, fit = tag_part(r["name"])
    return p, r["name"], fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Bulk keychains: nested sheets of identical or per-person tags")
    ap.add_argument("--csv", help="columns name [, order_id] (one personalised tag per row)")
    ap.add_argument("--nest", type=int, help="number of identical standard tags to nest")
    ap.add_argument("--name", default=None, help="batch folder name")
    a = ap.parse_args()
    if a.csv:
        out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["name"], _make, ["name"],
                                   shared_note="Plus {n} split rings and bags.")
        rows = [r for r in R.read_csv(a.csv) if r.get("name")]
        n, s = R.write_nest([_make(r)[0] for r in rows], out, "keychains", "Keychains (walnut 3.2)")
        print(f"nested {n} tags on {s} sheet(s)")
        R.print_manifest(out, man, "name")
    elif a.nest:
        out = os.path.join(R.PROD_DIR, SLUG, "batch", a.name or f"standard-{a.nest}")
        tag, _ = tag_part("")
        n, s = R.write_nest([tag] * a.nest, out, "keychains", "Keychains (walnut 3.2)")
        print(f"nested {n} tags on {s} sheet(s) -> {out}")
    else:
        ap.error("give --csv or --nest")
    sys.exit(0)
