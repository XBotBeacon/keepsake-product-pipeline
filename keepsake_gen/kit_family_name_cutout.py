"""Profit kit (round 14, #174): a cut-out script surname "Johnson" with a small "EST. 2019" bar underneath,
walnut, for a living-room wall.

2026-10-29 AUDIT FIX (AUDIT_5 #171): in this script the capital J's hook sits ON the baseline, so the baseline bar
swallowed it and the sign read "lohnson". A leading J now gets its own descender (j_descender): the glyph's
baseline hook is removed and a proper J tail is drawn as own geometry, dropping ~0.45 cap below the bar and curling
back left, so the J is unmistakable. The script still comes from geom.FONTS["script_bold"] (Segoe Script Bold);
the licence fix is the planned one-line FONTS swap (shared file, not edited here). Walnut 3.2 from Ponoko.
Backup: _replaced/kit_family_name_cutout_pre_fix.py.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 174 (built from the text).

  name   ONE walnut 3.2 piece, no backer board: the surname in connected script (geom.FONTS "script_bold")
         welded into one piece by r14_home2.connected_word (letters fused where they nearly touch, strokes
         thickened to >= 3 mm, a 6 mm baseline bar under the word, struts for any letter that misses the bar).
         Under the middle of the bar hangs a small tab with "EST. 2019" CUT THROUGH (stencil bridges keep
         the 0 and 9 centres), so the wall shows through the year. No engraving at all.
  bought 4 removable picture-hanging strip pairs (small) - no nails, no holes in the letters.

Not the site's `family-sign` (an engraved oak photo frame, catalog id family-sign): this is a free-standing
cut-out word with no frame or backer.
Parameters: NAME, EST (CSV batch: `python kit_family_name_cutout.py --csv orders.csv`, columns name, est
[, order_id]). World: on the wall plane y = 0, front toward -Y, bottom of the year tab at z = 0, mm.
"""
import sys

from shapely import affinity
from shapely.ops import unary_union

import geom as G
import r12_corp as R
import r14_home2 as H
from builders import T, upright
from model import Part, Product
from products import product

SLUG = "family-name-cutout"
NAME, EST = "Johnson", "2019"
MAT = "walnut_3"
WIDTH = 405.0                  # overall width target (16 in)
CAP = 70.0                     # script cap height before fitting to WIDTH
TAB_W, TAB_H, EST_CAP = 120.0, 25.0, 12.5
PRICE = 59
HW_COST = 0.60                 # ESTIMATE: 4 small removable picture-hanging strip pairs + printed card insert
BOX = 4.0                      # flat mailer (16 x 5 in) + card


def j_descender(g, name, cap, bar):
    """AUDIT_5 #171: replace a leading capital J's baseline hook (which the bar swallows -> "lohnson") with a real
    descender: the J stem continues down through the bar and curls back left below it (own geometry)."""
    if not name.startswith("J"):
        return g
    j = G.text("J", "script_bold", cap, 0.0, 0.0, "left", -1.0)
    y_cut = 0.32 * cap                                   # everything of the J below this is its old hook
    sl = j.intersection(G.rect(1e3, 2.0, -500, 0.45 * cap))
    stem = max(G.polys(sl), key=lambda q: q.bounds[0])     # the J's main stem (right-most slice)
    sx0, _, sx1, _ = stem.bounds
    sw = max(sx1 - sx0, 3.0)
    sc = (sx0 + sx1) / 2
    g = g.difference(G.rect(sx0 - 0.4 + 500, y_cut + 500, -500, -500))     # old hook + bar stub left of the stem
    x0, x1, by0, by1 = bar
    tail = H.stroke([(sc, y_cut + 2.0), (sc - 0.02 * cap, by0 - 0.10 * cap), (sc - 0.10 * cap, by0 - 0.36 * cap),
                     (sc - 0.28 * cap, by0 - 0.45 * cap), (sc - 0.46 * cap, by0 - 0.38 * cap),
                     (sc - 0.56 * cap, by0 - 0.22 * cap)], sw, smooth=True)
    return H.closing(unary_union([g, tail]), 1.6).buffer(0)


def name_shape(name=NAME, est=EST, width=WIDTH):
    """Returns (shape, info). The word is sized so the whole piece is `width` wide (long names get smaller
    letters; info['cap'] says by how much)."""
    cap = CAP
    for _ in range(3):
        g, info = H.connected_word(name, "script_bold", cap, 0.0, 0.0, tracking=-1.0)
        w = g.bounds[2] - g.bounds[0]
        if abs(w - width) < 1.0:
            break
        cap *= width / w
    g = j_descender(g, name, cap, info["bar"])
    x0, x1, by0, by1 = info["bar"]
    cx = (x0 + x1) / 2
    # year tab under the middle of the bar, its top overlapping the bar
    tab = G.rrect(TAB_W, TAB_H + (by1 - by0), 5.0, cx - TAB_W / 2, by0 - TAB_H)
    year = G.text(f"EST. {est}", "sans_bold", EST_CAP, cx, 0.0, "center", 2.8, max_w=TAB_W - 14)
    year = G.drop_small_holes(G.fit_block_center(year, cx, by0 - TAB_H / 2 + 0.5), 6.0)
    shape = unary_union([g, tab]).difference(H.stencil_cut(year, 2.4, slim=0.35)).buffer(0)
    minx, miny, _, _ = shape.bounds
    shape = affinity.translate(shape, -minx, -miny)
    info.update(cap=cap, pieces=H.pieces(shape), web=H.web(shape))
    return shape, info


def name_part(name=NAME, est=EST, poses=None):
    s, info = name_shape(name, est)
    p = Part("name", MAT, s, poses=poses or [upright(0.0, 0.0, 0.0)],
             note=f"Walnut 3.2 cut-out script surname '{name}' + 'EST. {est}' tab (cut through, stencil bridges). "
                  f"ONE connected piece; min web {info['web']:.1f} mm. Cut only, no engraving.")
    return p, info


@product
def family_name_cutout(name=NAME, est=EST):
    part, info = name_part(name, est)
    w = part.shape.bounds[2]
    h = part.shape.bounds[3]
    assert info["pieces"] == 1 and info["web"] >= 2.0, info
    prod = Product(
        SLUG, "Family Name Cut-Out (script)", PRICE, "home",
        f"Cut-out script family name, {w:.0f} x {h:.0f} x {T(MAT)} mm ({w / 25.4:.1f} x {h / 25.4:.1f} in): "
        f"'{name}' in connected walnut script on a baseline bar, with a small 'EST. {est}' tab cut through "
        f"underneath. One piece, no backer.",
        [part], camera="wall", stand="wall", priority=1,
        hardware=["4 x small removable picture-hanging strip pairs (about 5/8 x 1-3/4 in)",
                  "1 x printed card with a pencil-line hanging guide"],
        assembly=[
            "Unwrap the name and dust it off with a dry cloth (the laser edges are dark by design).",
            "Choose the spot and hold the piece up with a small level on the baseline bar; mark both ends of the "
            "bar lightly with a pencil.",
            "Wipe the wall where the strips go with rubbing alcohol and let it dry.",
            "Press the strip pairs together, then stick them to the back of the piece: two on the baseline bar "
            "(under the first and last letters), one behind the year tab and one behind the tallest letter.",
            "Peel the backing, line the bar up with your pencil marks and press each strip firmly for 30 seconds. "
            "Wait an hour before touching it.",
        ],
        sample_text=f"{name} / EST. {est}",
        personalization="NAME (any surname; long names get smaller letters to stay "
                        f"{WIDTH:.0f} mm wide - the batch flags caps under 55 mm), EST (year). Script = "
                        "geom.FONTS['script_bold'] (Segoe Script Bold, pending the open-licence FONTS swap); a leading J "
                        "gets the own-geometry descender.",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = w
    head = HEAD.format(w=w, h=h, cap=info["cap"], web=info["web"], cut=part.shape.boundary.length / 25.4)
    H.finish(prod, PRICE, head, TOUCH, box=BOX,
             market="Etsy cut-out wooden family-name signs run about $35-90; 16 in walnut at $59 sits mid-market",
             hw_note="(hanging strips + card) ")
    return prod


HEAD = """Profit-designed round 14 kit. The price ($59) is my guess. Built from the written concept (no concept picture this round).

**AUDIT FIX 2026-10-29 (AUDIT_5 #171).** (1) **"lohnson":** Segoe Script's capital J ends in a small hook that sits ON the baseline, and the 6 mm baseline bar welded over it, leaving a plain upright stroke that read as an l. `j_descender` now cuts that hook (and the bar stub left of the J stem) away and draws a real J tail as own geometry: the stem runs down through the bar and curls back left about 0.45 x cap below it, so the J reads at a glance (render checked). (2) **Every capital re-checked** against the bar ("Aohn" ... "Zohn" set at the same size): only J lost its identity. I and L also stand on the bar but their top loops/strokes keep them readable; T, F, G, Q, Y, Z keep their features above or below the line. (3) **Font licence:** still `geom.FONTS["script_bold"]` = Segoe Script Bold (a Windows font, pending the planned one-line FONTS swap to an open-licence script; geom.py is shared, so not edited here, and no font file is loaded directly). Re-run this kit after the swap and re-check the J: the descender code works on any script whose J sits on the baseline. **Do not sell until the swap.**

**Vendor split:** the one walnut 3.2 part goes to **Ponoko** (solid walnut; Pololu has no walnut; 405 mm long fits Ponoko's 295 x 508 mm walnut limit). One vendor; strips drop-shipped.

Not the same product as the site's **family-sign** (catalog name "Engraved Photo Frame", an engraved oak photo frame, `keepsake-site/products.js`): this is a cut-out script surname with **no backer board and no frame**; the wall shows through and around the letters.

Design: ONE walnut 3.2 part, {w:.0f} x {h:.0f} mm. The word is geom.FONTS['script_bold'] at {cap:.0f} mm cap height, made one piece by `r14_home2.connected_word` (our own routine): strokes that nearly touch are welded, strokes under 3 mm are thickened, a 6 mm baseline bar runs under the whole word (its top 1.5 mm above the baseline, so every letter that sits on the line is welded to it; the J's tail and the s join the bar). The year tab hangs from the bar's middle with "EST. 2019" cut through in 10 mm bold capitals; the 0 and 9 centres stay on 2.4 mm stencil bridges. Checked in code: 1 piece, minimum web {web:.1f} mm (rule: 2 mm). No engraving: cut length {cut:.0f} in is the whole laser cost.

**Test cut:** cut one and check the 2.4 mm stencil bridges in the 0 and 9 survive in walnut ply, and that the 6 mm bar stays flat (3.2 mm ply over 405 mm can bow; if it does, Andrew can switch MAT to walnut_6 - the margin at $59 then drops, see the cost driver line below).
"""

TOUCH = [
    ("Cut the name (walnut 3.2), add 4 strip pairs and the card, ship in a flat rigid mailer", "Fabricator (Ponoko)",
     "No engraving, no finish; one file per order"),
    ("Hanging strips", "Hardware supplier, drop-shipped to the fabricator", "Stock item"),
    ("Per-order name + year into an SVG", "Andrew",
     "`python kit_family_name_cutout.py --csv orders.csv` writes one SVG per order; an order form that writes the CSV removes this step"),
    ("Hang it", "Customer", "Strips: no tools"),
]


def _make(r):
    p, info = name_part(r["name"], r.get("est") or EST)
    if info["pieces"] != 1 or info["web"] < 2.0:
        raise ValueError(f"not one piece / thin web: {info['pieces']} pieces, web {info['web']:.1f} mm")
    return p, f"{r['name']} {r.get('est', '')}", min(1.0, info["cap"] / 55.0)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Family name cut-out: one SVG per order")
    ap.add_argument("--csv", required=True, help="columns name, est [, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["name"], _make, ["name", "est"],
                               shared_note="Plus {n} sets of hanging strips.")
    R.print_manifest(out, man, "name")
    sys.exit(0 if all(m["file"] for m in man) else 1)
