"""Round 14 profit kit #162: "Our first Christmas as Mr & Mrs" walnut round ornament with cut-out
interlocking rings.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 162: a walnut round ornament with cut-out
interlocking rings, engraved "OUR FIRST CHRISTMAS AS MR & MRS — 2026".

ONE laser part + a ribbon:
  disc    walnut 3.2, 94 mm round + the round14 bail (5 mm ribbon hole). Two wedding rings CUT OUT of the
          middle as a real over-under interlock: where one ring passes under the other, a 2.4 mm bridge of
          wood is left in the cut band, and those four bridges are what hold the ring centres in (no loose
          pieces). Engraved (6 mm caps, bold sans, each line its own small box): "OUR FIRST" / "CHRISTMAS"
          above the rings, "AS MR & MRS" / "2026" below (the em dash is the line break; two short rules
          flank the year).
  ribbon  the shared round14 ribbon.

COUPLE ("MR & MRS", "MRS & MRS", "MR & MR") and YEAR are parameters. CSV batch:
    python kit_first_christmas_married.py --csv orders.csv      # columns: couple, year [, order_id]
World: the ornament hanging from a fir bough by its ribbon, front toward -Y, mm.
"""
from shapely.ops import unary_union

import geom as G
import r14_xmas as X
from builders import T
from model import Part, Pose, Product
from products import product

SLUG = "first-christmas-married"
COUPLE, YEAR = "MR & MRS", "2026"
MAT = "walnut_3"
t = T(MAT)
R_DISC = 47.0
RING_R, RING_W, RING_DX, BRIDGE = 14.0, 3.6, 10.0, 2.4
CAP = 6.0
PRICE = 26.0
PACK = 2.50          # ESTIMATE: kraft ornament box with a slot insert + printed card


def annulus(cx, cy):
    return G.circle(cx, cy, RING_R + RING_W / 2, 96).difference(G.circle(cx, cy, RING_R - RING_W / 2, 96))


def rings_cut(cy=0.0):
    """Cut-out region of two interlocked rings centred on (0, cy). Left ring passes OVER at the top crossing,
    UNDER at the bottom one; the 'under' ring keeps a BRIDGE-wide strip of wood each side of the 'over' band."""
    a, b = annulus(-RING_DX, cy), annulus(RING_DX, cy)
    top = G.rect(200, 100, -100, cy)
    bot = G.rect(200, 100, -100, cy - 100)
    br_top = b.intersection(a.buffer(BRIDGE)).difference(a).intersection(top)      # B goes under A at the top
    br_bot = a.intersection(b.buffer(BRIDGE)).difference(b).intersection(bot)      # A goes under B at the bottom
    g = unary_union([a, b]).difference(unary_union([br_top, br_bot]))
    return g.buffer(-0.05, join_style="mitre").buffer(0.05, join_style="mitre")    # no pinch points


def engrave(couple=COUPLE, year=YEAR):
    up, _, f1 = X.bold_lines([("OUR FIRST", CAP, 60.0), ("CHRISTMAS", CAP, 66.0)], 0.0, 36.4)
    lo, _, f2 = X.bold_lines([("AS " + couple, CAP, 66.0)], 0.0, -20.0)
    return unary_union([up, lo, X.dash_year(year, CAP, 0.0, -36.4)]), min(f1, f2)


def ornament(couple=COUPLE, year=YEAR, poses=None):
    disc = G.circle(0, 0, R_DISC, 160)
    disc, hole = X.add_bail(disc, 0.0)
    shape = disc.difference(rings_cut(0.0))
    eng, fit = engrave(couple, year)
    return Part("disc", MAT, shape, engrave=eng, poses=poses or [Pose()],
                note=f"Walnut 3.2 round ornament ({couple} {year}): cut outline + interlocked ring cut-out "
                     "(4 bridges hold the centres) + 5 mm ribbon hole; text engraved on the top face."), hole, fit


HEAD = """Round 14 profit kit. Concept text: "a walnut round ornament with cut-out interlocking rings, engraved OUR FIRST CHRISTMAS AS MR & MRS — 2026". No concept picture yet; built from the text.

Design: one walnut 3.2 mm disc. The rings are CUT, not engraved: two 3.6 mm bands drawn as a true over-under interlock. Where a ring passes under the other, a 2.4 mm strip of wood is left across its band, so the three ring centres stay attached through four small bridges (the bridges ARE the over-under look). The text is four 6 mm bold lines, each its own small billed box; the em dash of the concept text is the line break, with two short rules either side of the year. The hanger is the round14 shared pattern (5 mm hole in a top bail, 1/8 in red satin ribbon).

Personalisation: COUPLE (MR & MRS / MRS & MRS / MR & MR) and YEAR. `python kit_first_christmas_married.py --csv orders.csv` (columns couple, year) writes one file per order plus a nested sheet.

Test cut: the four 2.4 mm ring bridges are the weak point in 3.2 mm walnut ply; check they survive popping the part out of the sheet. If one breaks, raise BRIDGE to 3.0 mm (it still reads as an interlock)."""

TOUCH = [
    ("Cut + engrave (walnut 3.2), bag with a pre-cut ribbon, box with a card", "Fabricator (Pololu)",
     "One material, comes off the laser finished. ~12 ornaments per 12 x 20 in sheet."),
    ("Ribbon", "Hardware supplier, drop-shipped to the fabricator", "1/8 in satin ribbon, pre-cut 25 cm"),
    ("Per-order couple/year -> SVG", "Andrew", "`--csv` batch; the stock 'MR & MRS 2026' needs no per-order step"),
    ("Tie the ribbon and hang", "Customer", ""),
]


@product
def first_christmas_married(couple=COUPLE, year=YEAR):
    part, hole, fit = ornament(couple, year)
    hole_world = (0.0, 150.0)
    part.poses = [X.hang_pose(part.shape, hole, hole_world, 0.0, t)]
    comps = X.hang_scene("orn", hole_world, 0.0, t, X.size_of(part.shape),
                         above=part.shape.bounds[3] - hole[1])
    b = part.shape.bounds
    W, H = b[2] - b[0], b[3] - b[1]
    prod = Product(
        SLUG, "Our First Christmas Married Ornament", PRICE, "christmas",
        f"Ornament, {W:.0f} mm round ({W / 25.4:.1f} in; {H:.0f} mm tall with the hanger), walnut {t} mm, cut-out "
        f"interlocking rings, engraved \"OUR FIRST CHRISTMAS AS {couple} — {year}\", on a red satin ribbon. "
        "1 laser part, no glue.",
        [part], components=comps, camera="wall", stand="wall", priority=1,
        hardware=[X.RIBBON_LINE],
        assembly=X.RIBBON_STEPS,
        sample_text=f"OUR FIRST / CHRISTMAS / AS {couple} / {year}",
        personalization="COUPLE (MR & MRS, MRS & MRS, MR & MR) and YEAR. CSV batch: columns couple, year "
                        "[, order_id].",
    )
    prod._hw_cost = X.RIBBON_COST
    prod._text_fit = fit
    return X.finish(prod, PRICE, HEAD, TOUCH, box=PACK,
                    market="personalised 'first Christmas married' wood ornaments sell for about $16-32 on Etsy",
                    hw_note="(ribbon) ")


def _make(r):
    p, _, fit = ornament(r["couple"].upper(), r["year"])
    return p, f"{r['couple']}-{r['year']}", fit


if __name__ == "__main__":
    X.batch_cli(SLUG, ["couple", "year"], _make, ["couple", "year"], "First Christmas ornaments (walnut 3.2)",
                "First-Christmas-married ornament: one file per order + a nested sheet")
