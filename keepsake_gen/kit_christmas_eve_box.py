"""Profit kit (round 13, #144): Christmas Eve box - a bought pine hinged box with a walnut lid plate,
"CHRISTMAS EVE BOX — LUCAS".

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 144 (no concept picture yet): a bought pine
keepsake box with a walnut lid insert engraved "CHRISTMAS EVE BOX — LUCAS", pajamas and a book peeking out.

  box    BOUGHT unfinished pine box with a hinged flat lid, 12 x 8 x 4 in (Component; hardware line).
  plate  ONE laser part: walnut 3.2 label plate 150 x 84 mm with scooped corners. The NAME is CUT THROUGH
         (designed stencil capitals, 18 mm, one bridge up through each counter; FIX 2026-10-30) so the pale pine lid shows through it - high contrast, no
         engraving bill. A small star is cut through above. Only "CHRISTMAS EVE BOX" (6.5 mm caps) is
         engraved. The customer sticks the plate to the lid with the 6 included adhesive mounting squares.

NAME is the parameter. Per-name batch:
    python kit_christmas_eve_box.py --csv names.csv [--name xmas-2026]      # columns: name [, order_id]
World: box centred on the origin, front toward -Y, bottom at z = 0, lid hinged at the back, mm.
"""
import sys

from shapely.ops import unary_union

import geom as G
import r12_corp as R
import r13_xmas_b as X
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "christmas-eve-box"
NAME = "LUCAS"
HEAD = "CHRISTMAS EVE BOX"
MAT = "walnut_3"
t = T(MAT)

BOX_L, BOX_W, BOX_H = 305.0, 203.0, 102.0      # bought box outside, 12 x 8 x 4 in
LID_T, WALL, FLOOR = 13.0, 10.0, 8.0
PW, PH = 150.0, 84.0                            # plate
NAME_CAP, HEAD_CAP = 18.0, 6.5
OPEN = 20.0                                     # lid opening angle in the render
PRICE = 52.0
BOX_COST = 10.00     # ESTIMATE: unfinished pine hinged box 12 x 8 x 4 in, wholesale case price
HW_COST = BOX_COST + 0.30   # + 6 double-sided foam mounting squares (ESTIMATE)
PACK = 4.00          # shipping carton for the box + printed card


def stencil_cut(text_geom, bridge=2.6):
    """FIX 2026-10-30 (audit 144: 'the stencil A in LUCAS reads as a broken glyph'). The shared stencil()
    runs a full-height bar through every counter, which chops an A's small triangular counter into two slivers
    and also cuts its crossbar. Designed stencil bridges instead: each counter is held by ONE bridge that runs
    from the counter UP and out through the top of the letter (the classic stencil A with a split apex; O, D, R
    split at the top). The crossbar and the lower legs stay whole. Returns the geometry to SUBTRACT."""
    from shapely.geometry import Polygon
    out = []
    for p in G.polys(text_geom):
        if not p.interiors:
            out.append(p)
            continue
        maxy = p.bounds[3]
        holes = [Polygon(r) for r in p.interiors]
        bars = []
        for h in holes:
            c = h.representative_point()
            hx0, hy0, hx1, hy1 = h.bounds
            x = (hx0 + hx1) / 2 if h.area > 4.0 else c.x
            bars.append(G.rect(bridge, maxy - c.y + 1.0, x - bridge / 2, c.y))
        g = Polygon(p.exterior).difference(unary_union(holes)).difference(unary_union(bars))
        out.append(g)
    return G.drop_small_holes(unary_union(out), 2.0)


def plate(name=NAME):
    shp = X.label_plate(PW, PH, 9.0)
    nm = G.text(name, X.FONT_HEAD, NAME_CAP, PW / 2, 15.0, "center", 1.6, max_w=PW - 30)
    w = G.text_width(name, X.FONT_HEAD, NAME_CAP) + 1.6 * (len(name) - 1)
    fit = min(1.0, (PW - 30) / w) if w else 1.0
    star = G.star(PW / 2, 68.0, 7.0, 3.0)
    shp = shp.difference(stencil_cut(nm, 2.6)).difference(star)
    head = G.text(HEAD, X.FONT_HEAD, HEAD_CAP, PW / 2, 45.0, "center", 0.4, max_w=PW - 36)
    return shp, head, fit


def build(name=NAME):
    shp, eng, fit = plate(name)
    hinge_y, hinge_z = BOX_W / 2, BOX_H - LID_T
    px, py = (BOX_L - PW) / 2, (BOX_W - PH) / 2
    lid_pose = X.hinged(hinge_y, hinge_z, BOX_W, OPEN, -BOX_L / 2)
    plate_pose = X.hinged(hinge_y, hinge_z, BOX_W, OPEN, -BOX_L / 2, (px, py, LID_T + 0.2))
    part = Part("lid_plate", MAT, shp, engrave=eng, poses=[plate_pose],
                note="Walnut 3.2 lid plate: the name and the star are CUT THROUGH (stencil bridges keep the "
                     "letter centres); CHRISTMAS EVE BOX engraved on the top face.")
    y0 = -BOX_W / 2
    zt = BOX_H - LID_T
    comps = X.open_box("pine_box", BOX_L, BOX_W, zt, WALL, FLOOR, "pine", -BOX_L / 2, y0) + [
        Component("pine_lid", "box", (BOX_L, BOX_W, LID_T), "pine", [lid_pose]),
        Component("brass_hinge", "box", (40.0, 3.0, 22.0), "brass",
                  [Pose((-BOX_L / 2 + x, BOX_W / 2, zt - 11.0)) for x in (50.0, BOX_L - 90.0)]),
        # folded plaid pajamas and a picture book peeking out under the lid (render props)
        Component("pajamas_folded", "box", (BOX_L - 2 * WALL - 20, 118.0, zt - FLOOR + 14.0), "velvet",
                  [Pose((-BOX_L / 2 + WALL + 10, y0 + WALL + 2, FLOOR))]),
        Component("pajama_cuff", "box", (BOX_L - 2 * WALL - 20, 6.0, 8.0), "cream",
                  [Pose((-BOX_L / 2 + WALL + 10, y0 + WALL + 1.0, zt + 2.0))]),
        Component("picture_book", "box", (150.0, 105.0, 12.0), "forest_photo",
                  [Pose((-30.0, y0 + WALL + 6, zt + 14.0), (0, 0, 4))]),
    ]
    summary = (f"Christmas Eve box, {BOX_L:.0f} x {BOX_W:.0f} x {BOX_H:.0f} mm (12 x 8 x 4 in): a bought pine "
               f"hinged box with a {PW:.0f} x {PH:.0f} mm walnut lid plate, \"{HEAD} — {name}\" (name cut through).")
    prod = Product(
        SLUG, "Christmas Eve Box (walnut name plate)", PRICE, "holiday", summary, [part], components=comps,
        camera="top_3q", stand="table", priority=1,
        hardware=["1 x unfinished pine box with hinged flat lid, 12 x 8 x 4 in outside (wholesale craft blank, "
                  "brass hinges, flat lid top at least 7 x 4 in)",
                  "6 x double-sided foam mounting squares 1/2 in (for the plate)"],
        assembly=["Wipe the box lid clean and dry.",
                  "Peel one side of the 6 mounting squares and press them onto the back of the walnut plate: "
                  "one in each corner area and two in the middle, away from the cut-out letters.",
                  "Peel the other side, centre the plate on the lid (about 77 mm in from each end and 60 mm "
                  "from front and back) and press it down firmly for 30 seconds.",
                  "Fill the box on December 23rd: pajamas, a book, a mug, hot chocolate."],
        sample_text=f"{HEAD} — {name}",
        personalization="NAME (cut through, up to ~8 characters at full size; longer names shrink to fit, "
                        "the batch flags shrinking below 85%).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = BOX_L
    prod._text_fit = fit
    return prod


NOTES_HEAD = """Profit-designed round 13 kit. The box is a bought blank that needs no processing; the only laser part is a small walnut plate. Round 13 rule: the NAME is CUT THROUGH (pale pine shows through, much higher contrast than dark engraving on walnut) and only the short header line is engraved (about 1.3 sq in billed). The concept's "insert" is a surface plate: a true inset would need a routed lid.

FIX 2026-10-30 (audit 144: the stencil "A" in LUCAS read as a broken glyph). There is no stencil face in geom.FONTS (and kits may not load other font files), so the stencil is designed in `stencil_cut()`: each closed counter is held by ONE 2.6 mm bridge running up from the counter and out through the top of the letter, like a classic stencil A with a split apex. The crossbar and legs of the A stay whole; O/D/R split at the top only. Test-cut one plate and check the A's counter is firm.

**Laser-cut design or bought blank?** Keep the bought box: it needs NO processing (nobody engraves it), so the Pololu flat-sheet-only limit does not apply; the only made part is the flat walnut plate. A flat-pack laser box would cost more than the ~$10 pine box and need customer gluing. The render's box is unfinished pine on purpose: the pale lid is what shows through the cut-out name (no stain or paint, by rule).

**Vendor split.** The walnut 3.2 plate is cut and engraved at **Ponoko** (Pololu has no walnut): one laser part, one vendor. The pine boxes come from a wholesale craft-box supplier (to confirm), mounting squares from a hardware supplier. Ship the plate in a flat mailer from Ponoko and the box from the supplier as two parcels, or have one packer stock both.

Box supplier to find: unfinished pine (or paulownia) hinged box 12 x 8 x 4 in with a flat lid top, at about $10 in case quantity (ESTIMATE; craft-store retail is ~$15-20).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Pine boxes | Blank supplier (wholesale), drop-shipped to the fabricator in cases | No processing |
| Cut + engrave the walnut plate | Fabricator (Ponoko, solid walnut) | One material, one part |
| Pack box + plate + 6 mounting squares + card, ship | Box supplier ships the box; Ponoko ships the plate (flat mailer); otherwise **Andrew** packs | Two parcels removes Andrew |
| Per-order name into the SVG | Andrew | `python kit_christmas_eve_box.py --csv names.csv`; an order form that writes the CSV removes it |
| Stick the plate on, fill the box | Customer (2 minutes) | |
"""


@product
def christmas_eve_box():
    prod = build()
    notes, m10, _ = X.retail_notes(prod, PRICE, PACK, market="Market: personalised wooden Christmas Eve boxes sell for about $35-65 on Etsy.")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod


def _make(r):
    p = build(r["name"].upper())
    return p.parts[0], r["name"], p._text_fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Christmas Eve box: one lid-plate file per name from a CSV")
    ap.add_argument("--csv", required=True, help="columns name [, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["name"], _make, ["name"],
                               shared_note="Plus {n} pine boxes and {n} bags of 6 mounting squares.")
    R.print_manifest(out, man, "name")
    sys.exit(0 if all(m["file"] for m in man) else 1)
