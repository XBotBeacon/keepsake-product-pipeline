"""Profit kit (round 13, #145): set of 4 walnut stocking name tags with CUT-OUT names (EMMA, NOAH, MOM, DAD).

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 145 (no concept picture yet): a set of 4 small
walnut name tags with cut-out names hanging on knitted stockings by twine.

  tag   x4, walnut 3.2, 80 x 34 mm luggage-tag outline (clipped left corners) with a 5 mm twine hole.
        The name is CUT THROUGH in 13 mm bold capitals; closed letter centres (A, O, D...) stay on
        2.6 mm stencil bridges. No engraving at all (round 13: cut, don't engrave).
  twine bought natural jute twine, 4 x 30 cm lengths.

NAMES is the parameter (any number of tags; the product is the set of 4). Per-name batch + nested sheet:
    python kit_stocking_tags.py --csv family.csv [--name smith-2026]     # columns: name [, order_id]
World: four knitted stockings hanging from a mantel shelf, tags tied on the cuffs, front toward -Y, mm.
"""
import sys

import geom as G
import r12_corp as R
import r13_xmas_b as X
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "stocking-tags"
NAMES = ("EMMA", "NOAH", "MOM", "DAD")
MAT = "walnut_3"
t = T(MAT)
TW, TH, CLIP = 80.0, 34.0, 8.5
HOLE_R, HOLE_X = 2.5, 9.5
CAP, TRACK = 13.0, 1.8
PRICE = 36.0          # set of 4
PER_EXTRA = 9.0       # each extra tag
HW_COST = 0.20        # ESTIMATE: 4 x 30 cm jute twine
PACK = 2.50           # ESTIMATE: rigid flat mailer + printed card (flat, light)


def tag_outline():
    pts = [(CLIP, 0), (TW, 0), (TW, TH), (CLIP, TH), (0, TH - CLIP), (0, CLIP)]
    from shapely.geometry import Polygon
    p = Polygon(pts).buffer(1.5, quad_segs=6).buffer(-1.5, quad_segs=6)
    return p.difference(G.circle(HOLE_X, TH / 2, HOLE_R, 24))


def tag(name):
    """Returns (shape, text fit)."""
    area_x0 = HOLE_X + HOLE_R + 4.0
    area_w = TW - area_x0 - 4.0
    w = G.text_width(name, X.FONT_HEAD, CAP) + TRACK * (len(name) - 1)
    g = G.text(name, X.FONT_HEAD, CAP, area_x0 + area_w / 2, (TH - CAP) / 2, "center", TRACK, max_w=area_w)
    shape = tag_outline().difference(X.stencil(g, 2.6))
    return shape, (min(1.0, area_w / w) if w else 1.0)


def tag_part(name, poses=None):
    s, fit = tag(name)
    return Part(f"tag_{R.tag(name) or 'x'}", MAT, s, poses=poses or [Pose()],
                note=f"Walnut 3.2 stocking tag '{name}': cut only (the name is cut through, stencil bridges hold the "
                     "letter centres); 5 mm twine hole."), fit


# scene
ST_W, ST_GAP, CUFF_H = 110.0, 80.0, 46.0
SHELF_Z = 420.0


def stocking(i, x):
    """A knitted stocking hanging from the shelf front: cuff, leg, foot with a rounded heel and toe
    (render props)."""
    top = SHELF_Z - 18.0
    leg_h, foot_h, foot_l = 150.0, 70.0, ST_W + 34.0
    col = "velvet" if i % 2 == 0 else "forest_photo"
    zf = top - CUFF_H - leg_h - foot_h + 2
    r = foot_h / 2
    return [
        Component(f"stocking_{i}_cuff", "box", (ST_W + 8, 34.0, CUFF_H), "cream", [Pose((x - 4, -60.0, top - CUFF_H))]),
        Component(f"stocking_{i}_leg", "box", (ST_W, 28.0, leg_h), col, [Pose((x, -57.0, top - CUFF_H - leg_h + 2))]),
        Component(f"stocking_{i}_foot", "box", (foot_l - r, 28.0, foot_h), col, [Pose((x + r * 0.6, -57.0, zf))]),
        Component(f"stocking_{i}_heel", "cyl", (r, 26.0), col, [Pose((x + r * 0.95, -30.0, zf + r), (90, 0, 0))]),
        Component(f"stocking_{i}_toe", "cyl", (r, 26.0), col, [Pose((x + r * 0.6 + foot_l - r, -30.0, zf + r), (90, 0, 0))]),
        Component(f"stocking_{i}_hook", "box", (10.0, 30.0, 30.0), "brass", [Pose((x + ST_W / 2 - 5, -30.0, top - 6))]),
    ]


@product
def stocking_tags(names=NAMES):
    parts, comps, fits = [], [], []
    x0 = -(len(names) * ST_W + (len(names) - 1) * ST_GAP) / 2
    comps.append(Component("mantel_shelf", "box", (len(names) * (ST_W + ST_GAP) + 60, 150.0, 40.0), "ivory_photo",
                           [Pose((x0 - 30 - ST_GAP / 2, -36.0, SHELF_Z))]))
    for i, nm in enumerate(names):
        x = x0 + i * (ST_W + ST_GAP)
        comps += stocking(i, x)
        cx = x + ST_W / 2
        y_front = -60.0 - 1.0
        # tag hangs in front of the cuff, tilted a little, hole up-left -> twine to the hook
        tz = SHELF_Z - 18.0 - CUFF_H - 8.0 - TH
        p, fit = tag_part(nm, [upright(cx - TW / 2, y_front, tz)])
        parts.append(p)
        fits.append(fit)
        comps.append(X.twine(f"twine_{i}_up", cx - TW / 2 + HOLE_X, tz + TH / 2, cx + ST_W / 2 - 40, SHELF_Z - 22.0,
                             y_front - t / 2 - 1.0, 1.1))
    summary = (f"Stocking name tags, set of {len(names)}: walnut {TW:.0f} x {TH:.0f} x {t} mm tags with the names "
               f"cut through ({', '.join(names)}) and jute twine.")
    prod = Product(
        SLUG, "Stocking Name Tags (set of 4)", PRICE, "holiday", summary, parts, components=comps,
        camera="front_3q", stand="table", priority=1,
        hardware=[f"{len(names)} x 30 cm natural jute twine (2-ply), pre-cut"],
        assembly=["Fold a twine length in half and push the loop through the tag's hole from the front.",
                  "Pass both ends through the loop and pull snug (a lark's-head knot).",
                  "Tie the two ends around the stocking's hanging loop or hook with a bow."],
        sample_text=" / ".join(names),
        personalization="NAMES: one tag per name, up to ~5 characters at full 13 mm caps (MOM, DAD, EMMA, "
                        "NOAH...); 6-8 character names shrink to fit and the batch flags shrinking below 85%. "
                        f"Set of 4 ${PRICE:.0f}; extra tags ${PER_EXTRA:.0f} each.",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = TW
    prod._text_fit = min(fits)
    notes, m10, _ = X.retail_notes(prod, PRICE, PACK, unit="set",
                                   market="Market: personalised wooden stocking tags sell for about $7-12 each on Etsy, "
                                          "$28-45 for a set of 4.")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod


NOTES_HEAD = """Profit-designed round 13 kit: NO engraving. Each tag is one walnut 3.2 part with the name cut through in bold 13 mm capitals; the stocking shows through the letters. Closed letter centres (A, O, D, B, R...) are held by 2.6 mm stencil bridges (the min-web rule is 2 mm), which reads as a deliberate stencil style.

Test cut needed: cut EMMA / NOAH / MOM / DAD once and check that the A's small centre survives (it is about 3 mm across on two bridges) and the 2 mm webs between letters do not scorch through. If they do, raise TRACK (letter spacing) from 1.8 to 2.5 mm.

Extra tags: the CSV batch writes one file per name, so a family of 6 is the set plus 2 extra tags.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut the tags (walnut 3.2), bag them with 4 twine lengths and a card, ship in a flat mailer | Fabricator (e.g. Pololu) | No finish, no engraving; twine pre-cut by the supplier or the fabricator |
| Jute twine | Hardware supplier, drop-shipped to the fabricator | Stock item |
| Per-order names into SVGs | Andrew | `python kit_stocking_tags.py --csv family.csv` writes one SVG per name plus a nested sheet; an order form that writes the CSV removes it |
| Tie on the stockings | Customer | |
"""


def _make(r):
    p, fit = tag_part(r["name"].upper())
    return p, r["name"], fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Stocking tags: one tag file per name + a nested sheet")
    ap.add_argument("--csv", required=True, help="columns name [, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["name"], _make, ["name"],
                               shared_note="Plus {n} twine lengths.")
    rows = [r for r in R.read_csv(a.csv) if r.get("name")]
    n, s = R.write_nest([_make(r)[0] for r in rows], out, "tags", "Stocking tags (walnut 3.2)")
    print(f"nested {n} tags on {s} sheet(s)")
    R.print_manifest(out, man, "name")
    sys.exit(0 if all(m["file"] for m in man) else 1)
