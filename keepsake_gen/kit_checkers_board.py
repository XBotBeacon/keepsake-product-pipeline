"""Profit kit (round 14, #179): a walnut and maple checkers board with 24 maple and walnut checkers.

2026-10-29 AUDIT FIX (AUDIT_5 #176): the bought board is re-estimated at $25 (was $18; still UNVERIFIED: a sample
order / supplier quote is the real price, see the README), and our own board on BIRCH is now costed as a third
option (birch 6 mm board, Pololu UV-printed checker grid, engraved name, bought checkers). The cut-checker option
is re-costed in birch + walnut (no maple: Pololu has none). The built product stays the bought inlaid board until
the quote is in. Backup: _replaced/kit_checkers_board_pre_fix.py.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 179 (built from the text): "a bought board blank with
an engraved grid, with 24 cut maple and walnut checkers".

What is built (the profit-first version - both concept choices were costed, see the README):
  board    BOUGHT 14 x 14 in hardwood checkerboard blank (walnut and maple squares already inlaid, 1.5 in
           squares, 1 in maple border, ~5/8 in thick). Keepsake engraves ONE line on the bottom border: the
           family name (personalisation, sample "THE MILLERS"). Not cut.
  checkers BOUGHT 24 x 1-1/4 in hardwood checkers (12 natural maple, 12 dark walnut-tone), stock item.
Rejected, with numbers in the README: (a) engraving the grid on a plain blank (32 squares billed at
$1/sq in of each block = ~$70 per board); (b) cutting the 24 checkers from 6.4 mm maple + walnut
(~$27 of laser per set + a second-material minimum vs ~$4.50 bought).

Parameters: NAME (engraved line). CSV batch: `python kit_checkers_board.py --csv orders.csv` (name [, order_id]).
World: board on a table, centred on the origin, top at z = BT, mm.
"""
import sys

import geom as G
import model
import r12_corp as R
import r13_home as HM
import r13_xmas_a as XA
import r14_home2 as H
from model import Component, Part, Pose, Product
from products import product

SLUG = "checkers-board"
NAME = "THE MILLERS"
BS, SQ, BORDER, BT = 355.6, 38.1, 25.4, 16.0      # 14 in board, 1.5 in squares, 1 in border, 5/8 in thick
CK_D, CK_T = 31.75, 8.0                          # 1-1/4 in checkers
NAME_CAP = 8.0
PRICE = 75
BLANK_COST = 25.00     # ESTIMATE (was $18): 14 in inlaid walnut/maple checkerboard blank, wholesale; NEEDS A REAL QUOTE
UV_SETUP, UV_SQFT = 50.0, 15.0   # Pololu UV print (costing.py, VERIFIED): $50 per layout + $15/sq ft
CHECKERS_COST = 4.50   # ESTIMATE: 24 hardwood checkers 1-1/4 in (12 natural, 12 dark), wholesale
HW_COST = CHECKERS_COST + 0.30   # + cotton bag for the checkers
BOX = 7.0              # 15 x 15 in game-board box + card (over 450 mm diagonal class)
model.MATERIALS.setdefault("checkerboard_14_blank", dict(
    t=BT, label="Hardwood checkerboard blank 14 x 14 in, inlaid walnut + maple 1.5 in squares, 1 in maple border, "
                "~5/8 in thick (bought; border engraved only)", render="maple", laser=False))


def board_engrave(name=NAME):
    g, fit = R.fit_text(name.upper(), "sans_bold", NAME_CAP, BS / 2, 0.0, BS - 2 * BORDER - 40, tracking=2.5)
    g = HM.bold_text(name.upper(), "sans_bold", NAME_CAP * fit, BS / 2, 0.0, tracking=2.5)[0]
    return G.fit_block_center(g, BS / 2, BORDER / 2), fit


def board_part(name=NAME, poses=None):
    eng, fit = board_engrave(name)
    return Part("board", "checkerboard_14_blank", G.rect(BS, BS), engrave=eng, cut=False,
                poses=poses or [Pose((-BS / 2, -BS / 2, 0.0))],
                note="BOUGHT inlaid checkerboard blank: engrave the name centred on the bottom border only "
                     "(outline = alignment reference, do not cut)."), fit


def squares():
    """Walnut squares (render only - they are inlaid in the bought blank)."""
    x0 = -BS / 2 + BORDER
    return [Pose((x0 + c * SQ, x0 + r * SQ, BT - 0.05)) for r in range(8) for c in range(8) if (r + c) % 2 == 0]


def checkers():
    """Opening position: maple on rows 0-2, walnut on rows 5-7, on the dark squares."""
    x0 = -BS / 2 + BORDER
    maple, walnut = [], []
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 or r in (3, 4):
                continue
            p = Pose((x0 + (c + 0.5) * SQ, x0 + (r + 0.5) * SQ, BT))
            (maple if r < 3 else walnut).append(p)
    return maple, walnut


# ------------------------------------------------------------------ the rejected options, costed honestly
def _alt_margins(name):
    """Batch-10 cost + margin of (a) engraved grid on a plain blank, (b) laser-cut checkers."""
    out = {}
    # (a) 32 engraved dark squares on a plain maple blank of the same size
    plain = Part("board", "checkerboard_14_blank", G.rect(BS, BS), cut=False,
                 engrave=G.rect(1, 1).union(board_engrave(name)[0]))
    sq = [G.rect(SQ - 5.0, SQ - 5.0, BORDER + c * SQ + 2.5, BORDER + r * SQ + 2.5)
          for r in range(8) for c in range(8) if (r + c) % 2 == 0]
    from shapely.ops import unary_union
    plain.engrave = unary_union(sq + [board_engrave(name)[0]])
    pa = Product(SLUG, "a", PRICE, "game", "", [plain])
    pa._blank_cost = {"checkerboard_14_blank": 12.00}         # ESTIMATE plain 14 in maple board
    pa._hw_cost = HW_COST
    out["grid"] = R.cost_per_unit(pa, 10, PRICE, BOX)
    # (b) bought inlaid board + 24 checkers cut from 6.4 mm maple and walnut
    disc = G.circle(CK_D / 2, CK_D / 2, CK_D / 2, 64)
    pb = Product(SLUG, "b", PRICE, "game", "", [board_part(name)[0],
                                                Part("checker_birch", "birch_6", disc, count=12),
                                                Part("checker_walnut", "walnut_6", disc, count=12)])
    pb._blank_cost = {"checkerboard_14_blank": BLANK_COST}
    pb._hw_cost = 0.30
    out["cut"] = R.cost_per_unit(pb, 10, PRICE, BOX)
    out["cut_laser"] = sum(v for r, v in R.breakdown(pb).items() if r == "Pololu")
    out["cut_p50"] = XA.price_for(pb, 0.5, 10, BOX)
    out["grid_p50"] = XA.price_for(pa, 0.5, 10, BOX)
    # (c) our own board: birch 6 mm square, the 8 x 8 grid UV-printed (one fixed layout, so the $50 setup is
    #     shared by the batch), the name engraved, bought checkers
    pc = Product(SLUG, "c", PRICE, "game", "", [Part("board", "birch_6", G.rrect(BS, BS, 6.0),
                                                     engrave=board_engrave(name)[0])])
    grid_sqft = (8 * SQ) ** 2 / 92903.04
    pc._hw_cost = HW_COST + grid_sqft * UV_SQFT + UV_SETUP / 10
    out["birch"] = R.cost_per_unit(pc, 10, PRICE, BOX)
    out["birch_p50"] = XA.price_for(pc, 0.5, 10, BOX)
    out["birch_laser"] = sum(R.breakdown(pc).values())
    return out


@product
def checkers_board(name=NAME):
    part, fit = board_part(name)
    maple, walnut = checkers()
    comps = [
        Component("walnut_square", "box", (SQ, SQ, 0.1), "walnut", squares()),
        Component("checker_maple", "cyl", (CK_D / 2, CK_T), "maple", maple),
        Component("checker_walnut", "cyl", (CK_D / 2, CK_T), "walnut", walnut),
    ]
    prod = Product(
        SLUG, "Personalised Checkers Set (walnut and maple)", PRICE, "game",
        f"Checkers set: a {BS:.0f} x {BS:.0f} x {BT:.0f} mm (14 x 14 in) walnut and maple checkerboard with the "
        f"family name engraved on the border ('{name}'), and 24 hardwood checkers (12 maple, 12 walnut-tone, "
        f"1-1/4 in).",
        [part], components=comps, camera="top_3q", stand="table", priority=1,
        hardware=["1 x hardwood checkerboard blank 14 x 14 in, inlaid walnut + maple squares (bought; border engraved)",
                  "24 x hardwood checkers 1-1/4 in: 12 natural maple, 12 dark walnut-tone (bought)",
                  "1 x cotton drawstring bag for the checkers, 1 x printed rules card"],
        assembly=[
            "No assembly: unbox, put the board with the engraved name toward one player.",
            "Set up: each player puts 12 checkers on the dark squares of the three rows nearest them.",
            "Rules (on the card): move diagonally forward one square; jump an opponent's piece to capture it; "
            "reach the far row to be crowned (stack a captured checker on top) - kings move both ways.",
        ],
        sample_text=name,
        personalization="NAME: one engraved line on the border, up to ~22 characters at full 8 mm caps "
                        "(e.g. THE MILLERS, GRANDPA JOE'S BOARD); longer lines shrink, flagged under 85%.",
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"checkerboard_14_blank": BLANK_COST}
    prod._max_mm = BS
    prod._text_fit = fit
    alt = _alt_margins(name)
    head = HEAD.format(grid=alt["grid"], grid_m=(PRICE - alt["grid"]) / PRICE * 100, grid_p50=alt["grid_p50"],
                       cut=alt["cut"], cut_m=(PRICE - alt["cut"]) / PRICE * 100, cut_laser=alt["cut_laser"],
                       cut_p50=alt["cut_p50"], ck=CHECKERS_COST, blank=BLANK_COST,
                       birch=alt["birch"], birch_m=(PRICE - alt["birch"]) / PRICE * 100, birch_p50=alt["birch_p50"],
                       birch_laser=alt["birch_laser"])
    H.finish(prod, PRICE, head, TOUCH, box=BOX,
             market="Etsy personalised wooden checkers / chess-checkers sets run about $55-120",
             hw_note="(24 bought checkers $4.50 + bag) ")
    return prod


HEAD = """Profit-designed round 14 kit. The price ($75) is my guess. Built from the written concept (no concept picture this round).

**AUDIT FIX 2026-10-29 (AUDIT_5 #176).** The audit asked for the real board price and to consider our own engraved-grid board on birch. (1) No vendor can be contacted from here, so the bought inlaid blank is re-estimated at **${blank:.0f}** (was $18; the audit puts retail boards at $35-60, so wholesale is unlikely to be under ~$25). **A real quote / one sample board is still needed** before listing; the price stays $75 until then. (2) Our own board on birch is now costed (row 3 below): a birch 6 mm square from Pololu with the 8 x 8 grid UV-printed (one fixed print layout for every order, so the $50 setup is shared by the batch) and the name engraved. (3) The cut-checker option is re-costed in birch + walnut (Pololu has no maple).

**Vendor split (built version):** no laser cutting at all: the inlaid board and the checkers come from a blank / game-parts supplier, and the one name line is engraved by Pololu (engrave-only, customer-supplied item) or a trophy shop. No Ponoko order. (Birch option: Pololu does everything, board cut + UV grid + engraving, one vendor plus the checker supplier.)

**The concept's cost questions, answered with the COSTING.md method (batch of 10, price $75):**

| Option | Est. cost per set | Margin at $75 | Price for 50% |
|---|---|---|---|
| Engraved grid on a plain maple blank (32 dark squares, each its own engraving block) + bought checkers | ${grid:,.2f} | {grid_m:.0f}% | ${grid_p50:,.0f} |
| Inlaid board blank + 24 checkers CUT from birch 6 and walnut 6.4 (laser ${cut_laser:,.2f} per set + a second-material minimum) | ${cut:,.2f} | {cut_m:.0f}% | ${cut_p50:,.0f} |
| Own board: birch 6 mm, UV-printed grid, engraved name + bought checkers (laser ${birch_laser:,.2f}; UV print incl.) | ${birch:,.2f} | {birch_m:.0f}% | ${birch_p50:,.0f} |
| **Built: inlaid board blank (${blank:.0f}) + 24 BOUGHT checkers (${ck:.2f}) + one engraved name line** | see the table below | see below | see below |

- The grid: under the $1 per square inch billing, 32 engraved squares cost ~$70 per board, and a line grid is worse (one block the size of the board). So the board comes with the squares already inlaid and we engrave only the personalisation.
- Own birch board: the 14 in square's cut length (56 in at the 6 mm rate) and the UV print cost more than the bought inlaid board at the estimate above, and birch with a printed grid is a lesser product than inlaid hardwood, so it is NOT the default; it becomes the better route only if the real blank quote comes in well above the row-3 cost.
- The checkers: 24 discs of 31.75 mm cut from 6 mm sheet are ~100 mm of cut each at $0.25/in, plus a second Pololu material. Bought hardwood checkers are ~$4.50 a set. **Buying them is the option that reaches 50%.** If Andrew wants Keepsake-made checkers as a premium line, the price would have to be about the "price for 50%" in row 2.
- The only Keepsake processing left is engraving one line on a bought board (trophy-shop / Pololu engrave-only route). That is a low-touch, high-margin SKU, but it is mostly resale: the board supplier's quality decides the product. **Order one sample board** and check the inlay, flatness and finish before listing.
"""

TOUCH = [
    ("Checkerboard blanks + checkers", "Blank / hardware supplier, drop-shipped (in cases) to the engraver", "Stock items"),
    ("Engrave the name on the border, bag the checkers, add the rules card, box, ship", "Engraver (trophy shop or Pololu engrave-only)",
     "Jig square for the 14 in board; one SVG per order"),
    ("Per-order name into an SVG", "Andrew",
     "`python kit_checkers_board.py --csv orders.csv`; an order form that writes the CSV removes it"),
    ("Play", "Customer", ""),
]


def _make(r):
    p, fit = board_part(r["name"])
    return p, r["name"], fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Checkers board: one engraving SVG per order")
    ap.add_argument("--csv", required=True, help="columns name [, order_id]")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["name"], _make, ["name"],
                               shared_note="Plus {n} boards and {n} checker sets.")
    R.print_manifest(out, man, "name")
    sys.exit(0 if all(m["file"] for m in man) else 1)
