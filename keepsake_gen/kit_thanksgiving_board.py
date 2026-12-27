"""Profit kit (round 10, #93): bought long walnut charcuterie (paddle) board, wheat wreath, "GATHER".

Concept: 09_Ideabook/concepts/round10/93-thanksgiving-board.png (round10/PROMPT.md concept 93).

NO laser-cut parts. The board is a BOUGHT solid walnut paddle board 20 x 7 x 3/4 in with a handle and hang
hole (wholesale engraving blank). The fabricator engraves the top face only: an full laurel ring
(traced Codex drawing) round "GATHER —", the family line and the EST. line.

Parameters: HEADLINE, FAMILY, EST.
World: board lying on a table, long axis along X, bottom at z = 0, mm.
"""
import math

from shapely.geometry import Point
from shapely.ops import unary_union

import geom as G
import model
import r10_art as A
from model import Component, Part, Pose, Product
from products import product

SLUG = "thanksgiving-board"
HEADLINE = "GATHER"
FAMILY = "THE MORALES FAMILY"
EST = "EST. 2010"
FONT_H, FONT_B = "serif_bold", "serif_book_bold"

BL, BW, BT = 508.0, 178.0, 19.0           # 20 x 7 x 3/4 in overall
HANDLE_L, HANDLE_W = 105.0, 46.0
BLANK_COST = 24.00   # ESTIMATE: solid walnut paddle/charcuterie board 20 x 7 x 3/4 in, wholesale case price
HW_COST = 1.00       # ESTIMATE: food-safe board oil sachet $0.70, care card $0.30
LW = 0.4
model.MATERIALS.setdefault("walnut_paddle_board_blank", dict(
    t=BT, label="Solid walnut paddle (charcuterie) board 20 x 7 x 3/4 in with handle and hang hole (bought blank; "
                "top face engraved only)", render="walnut", laser=False))


def board_shape():
    body = G.rrect(BL - HANDLE_L, BW, 14.0, HANDLE_L, 0.0)
    handle = G.rrect(HANDLE_L + 30.0, HANDLE_W, HANDLE_W / 2 - 1, 0.0, (BW - HANDLE_W) / 2)
    s = unary_union([body, handle]).buffer(10.0, quad_segs=12).buffer(-10.0, quad_segs=12)
    return s.difference(Point(22.0, BW / 2).buffer(9.5, quad_segs=24))


# ------------------------------------------------------------------ audit FIX 2026-10-30 (AUDIT_3 #93)
# The two thin, sparse wheat sprigs left the board looking blank. Now a full laurel ring (about 30 leaf pairs,
# two branches crossing at the bottom, open at the top) frames larger text, as in the concept. The laurel is a
# traced Codex drawing (art/thanksgiving-board/laurel.png) engraved as a fine double-outline line drawing
# (each leaf outlined, with its vein), the concept's engraving style, so it reads full without paying for a
# solid 9 x 5 in raster block.
WREATH_W = 204.0
WREATH_LINE = 0.5


def wreath(cx, cy, w=WREATH_LINE):
    from trace_art import art
    from shapely import affinity
    g = art("thanksgiving-board/laurel", width=WREATH_W, cx=cx, cy=cy).buffer(0)
    right = g.intersection(G.rect(400, 400, cx, cy - 200))            # the cleaner-drawn right branch,
    g = unary_union([right, affinity.scale(right, -1, 1, origin=(cx, cy))]).buffer(0.05).buffer(-0.05)  # mirrored
    return g.boundary.buffer(w / 2, quad_segs=4)


def engrave(headline=HEADLINE, family=FAMILY, est=EST):
    cx, cy = HANDLE_L + (BL - HANDLE_L) / 2, BW / 2
    out = [wreath(cx, cy)]
    out.append(G.text(headline + " —", FONT_H, 14.0, cx, cy + 15.0, "center", 1.4, max_w=112.0))
    out.append(G.text(family + " —", FONT_B, 7.0, cx, cy - 2.0, "center", 0.8, max_w=112.0))
    out.append(G.text(est, FONT_B, 7.0, cx, cy - 17.0, "center", 0.8, max_w=90.0))
    return unary_union(out).intersection(board_shape().buffer(-8.0))


NOTES = "Profit-designed round 10 kit. Price $119 is a guess (personalised long walnut charcuterie boards retail ~$60-120).\n\nCost (ESTIMATE, COSTING.md method and rates, batch of 10): paddle-board blank $24.00 + engraving $22.72 + oil + card $1.00 + large box $7 + card fee $3.75 = $58.47 per kit, **50.9% margin at $119** (was $89 / 50.3%).\n\nAUDIT FIX 2026-10-30 (AUDIT_3 #93): the two thin wheat sprigs are replaced by a full laurel ring (~30 leaf pairs, branches crossing at the bottom; traced Codex art art/thanksgiving-board/laurel.png) engraved as a fine double-outline drawing, with larger text inside it (14 mm GATHER). The crude grape/cheese props are removed from the render. Even as outlines the full wreath adds ~$13 of engraving on a fixed $24 blank, so the price rose $89 -> $119 (top of the ~$60-120 market).\n\nVendor split: no Pololu or Ponoko sheet parts. The walnut paddle board is a bought blank (supplier still to be found: ~20 x 7 x 3/4 in solid walnut with handle and hang hole), engraved by Pololu or a trophy shop.\n\nThe concept's board looks ~24 in long; this is 20 in so it fits a 12 x 20 in engraver bed. The laurel is engraved as fine outlines (0.5 mm) so the full ring costs ~$13 of engraving, not ~$45 as a solid raster.\n\nSupplier to find: solid walnut paddle board ~20 x 7 x 3/4 in with handle and hang hole ($24 is an ESTIMATE). Measure it and adjust BL/BW/HANDLE_L.\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Boards | Hardware supplier (wholesale blank) | Ship to the engraver |\n| Engrave, oil sachet + card, ship | Fabricator or trophy shop | |\n| Per-order personalisation into the SVG | Andrew | A web order form that fills the parameters and re-runs `python run_kits.py thanksgiving-board` removes it |\n"


@product
def thanksgiving_board(headline=HEADLINE, family=FAMILY, est=EST):
    board = Part("walnut_paddle_board", "walnut_paddle_board_blank", board_shape(), engrave=engrave(headline, family, est),
                 cut=False, poses=[Pose((-BL / 2, -BW / 2, 0.0))],
                 note="BOUGHT 20 x 7 x 3/4 in walnut paddle board; engrave the top face only (green outline = the "
                      "board with its handle and hang hole, for alignment). Max engraving bed 20 x 12 in: the board "
                      "fits lengthways.")
    comps = []   # audit FIX: the crude grape/cheese blob props are removed from the render
    summary = (f"Thanksgiving charcuterie board, {BL:.0f} x {BW:.0f} x {BT:.0f} mm (20 x 7 x 3/4 in): a bought solid "
               f"walnut paddle board engraved with a full laurel wreath, \"{headline} —\", \"{family} —\" and "
               f"\"{est}\".")
    prod = Product(
        SLUG, "Gather Thanksgiving Charcuterie Board", 119, "seasonal", summary, [board], components=comps,
        camera="top_3q", priority=1,
        hardware=["1 x solid walnut paddle (charcuterie) board about 20 x 7 x 3/4 in with handle and hang hole "
                  "(wholesale engraving blank), engraved", "1 x food-safe board oil sachet and a care card"],
        assembly=["Nothing to assemble. Wash by hand and wipe on the board oil before first use; serve on it, cut "
                  "on the back. Never in the dishwasher."],
        sample_text=f"{headline} — / {family} — / {est}",
        personalization="HEADLINE (e.g. GATHER, GRATEFUL; up to ~9 characters), FAMILY (up to ~24 characters) "
                        "and EST (e.g. EST. 2010).",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"walnut_paddle_board_blank": BLANK_COST}
    prod._max_mm = BL
    return prod
