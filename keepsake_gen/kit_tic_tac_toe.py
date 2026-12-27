"""Profit kit (round 11, #114): walnut tic-tac-toe board with 5 birch X and 5 birch O pieces.

FIX 2026-10-30 (AUDIT_4 #114): the 0.6 mm hairline grid read as "a board with lines on it". The grid is now
4 mm FILLED engraved bars (the verticals stop 5 mm short of each crossing, an over-under look that also keeps
every bar its own small engraving block) inside a filled 4 mm border frame with square corner blocks, so it
reads as a game board like the concept's routed grid and raised frame. Pieces: maple 3.2 -> Baltic birch 3 mm
(Pololu stock). Previous version: _replaced/kit_tic_tac_toe_pre_fix.py.

Concept: 09_Ideabook/concepts/round11/114-tic-tac-toe.png (round11/PROMPT.md concept 114).

Parts:
  board    BOUGHT solid walnut board 8 x 8 x 3/4 in; the engraver engraves the top face only:
           TITLE across the top, the 3 x 3 grid as 4 mm filled bars and a 4 mm filled border frame.
  x_piece  5 x birch 3 mm X, laser-cut (no engraving).
  o_piece  5 x birch 3 mm O ring, laser-cut (no engraving).

World: board lying flat, centred on the origin, bottom at z = 0, mm.
"""
from shapely import affinity
from shapely.ops import unary_union

import geom as G
import model
from model import Component, Part, Pose, Product
from products import product

SLUG = "tic-tac-toe"
TITLE = "FAMILY GAME NIGHT"
FONT = "serif_bold"

BS, BT = 203.2, 19.0                     # 8 x 8 x 3/4 in bought board
CELL = 47.0
GRID_Y0 = 22.0                           # bottom of the grid (board coordinates)
GRID_LW = 3.5                            # FIX: filled 3.5 mm bars (was 0.6 mm hairlines)
GAP = 5.0                                # vertical bars stop this far short of a horizontal bar
FRAME_IN, FRAME_W, CORNER = 9.0, 2.5, 7.0  # border frame inset, bar width, corner block size
TITLE_CAP = 7.0
PIECE = 32.0                             # X and O overall size
ARM = 8.5                                # X arm width
O_IN = 9.0                               # O inner radius
MAT = "birch_3"                          # FIX: Pololu has no maple
BLANK_COST = 10.00   # ESTIMATE: solid walnut board 8 x 8 x 3/4 in, eased edges, wholesale
HW_COST = 0.60       # ESTIMATE: 4 felt dots $0.30 + cotton bag for the pieces $0.30
model.MATERIALS.setdefault("walnut_board_8x8_blank", dict(
    t=BT, label="Solid walnut board 8 x 8 x 3/4 in, eased edges (bought blank; top face engraved only)",
    render="walnut", laser=False))


def grid_origin():
    return (BS - 3 * CELL) / 2, GRID_Y0


def engrave(title=TITLE):
    """Filled 4 mm grid + filled border frame with corner blocks + title. Each bar is its own block
    (>= 4.5 mm apart), so the engraving bills as a few thin strips, not one 141 mm square box."""
    gx, gy = grid_origin()
    g = 3 * CELL
    w = GRID_LW
    out = []
    ys = [gy + k * CELL for k in (1, 2)]
    for y in ys:                                                       # horizontal bars: continuous
        out.append(G.rect(g, w, gx, y - w / 2))
    spans = [(gy, ys[0] - w / 2 - GAP), (ys[0] + w / 2 + GAP, ys[1] - w / 2 - GAP), (ys[1] + w / 2 + GAP, gy + g)]
    for k in (1, 2):                                                   # vertical bars: broken at the crossings
        x = gx + k * CELL
        out += [G.rect(w, b - a, x - w / 2, a) for a, b in spans]
    # border frame: four side bars + four square corner blocks, 5 mm apart
    a0, a1 = FRAME_IN, BS - FRAME_IN
    c = CORNER
    for (x0, y0) in ((a0, a0), (a1 - c, a0), (a0, a1 - c), (a1 - c, a1 - c)):
        out.append(G.rect(c, c, x0, y0))
    L = a1 - a0 - 2 * c - 2 * GAP
    out += [G.rect(L, FRAME_W, a0 + c + GAP, a0 + (c - FRAME_W) / 2), G.rect(L, FRAME_W, a0 + c + GAP, a1 - c + (c - FRAME_W) / 2),
            G.rect(FRAME_W, L, a0 + (c - FRAME_W) / 2, a0 + c + GAP), G.rect(FRAME_W, L, a1 - c + (c - FRAME_W) / 2, a0 + c + GAP)]
    top = gy + g
    inner_top = a1 - c
    out.append(G.text(title, FONT, TITLE_CAP, BS / 2, top + (inner_top - top) / 2 - TITLE_CAP / 2, "center", 0.8,
                      max_w=g - 10))
    return unary_union(out)


def x_shape():
    h = PIECE / 2
    bar = G.rect(PIECE * 1.18, ARM, -PIECE * 0.59, -ARM / 2)
    x = unary_union([affinity.rotate(bar, 45, origin=(0, 0)), affinity.rotate(bar, -45, origin=(0, 0))])
    x = x.intersection(G.rect(PIECE, PIECE, -h, -h))
    x = x.buffer(-1.2, join_style="round").buffer(1.2, join_style="round")      # soften the corners
    return affinity.translate(x, h, h)


def o_shape():
    r = PIECE / 2
    return G.ring(G.circle(r, r, r, 64), G.circle(r, r, O_IN, 48))


NOTES = """Profit-designed round 11 kit. Price $87 (was $65) is a guess (personalised walnut tic-tac-toe sets retail ~$40-90).

FIX 2026-10-30 (AUDIT_4 #114, fidelity 3, action "filled 3-4 mm grid bars plus a filled border; pieces in birch"):
- Grid: the four 0.6 mm hairlines are now 3.5 mm FILLED engraved bars. The horizontal bars run through; the vertical bars stop 5 mm short of each crossing (an over-under look), so each bar engraves as its own thin strip instead of one 141 mm square block.
- Frame: a filled 2.5 mm border frame 9 mm in from the edge with 7 mm square corner blocks stands in for the concept's raised frame (the board is still a bought flat blank: no routing).
- Pieces: maple 3.2 -> Baltic birch 3 mm (Pololu stock). Same shapes; birch is the same pale colour against the walnut.
- Pieces are 32 mm (the concept's look ~45 mm); each 10 mm of piece size adds ~$3 of cutting.

Cost (ESTIMATE, COSTING.md method and rates, batch of 10): board blank $10.00 (ESTIMATE) + engraving (grid ~$6, frame ~$7, title ~$2) + 10 birch pieces cut on one sheet + felt and bag $0.60 + box $4 + card fee = $42.79 per kit, **50.8% margin at $87** (qty 1: 33%). Old: $32.26, 50.4% at $65 with hairlines. At $65 the new board would make 34%: the filled grid and frame add ~$12 of engraving at the $1/sq in estimate, and the cost already had nothing left to cut (the board is bought, the pieces are the cheapest sheet), so the price goes up. Ask the engraver for a real quote: if the frame is billed as a single pass, $75 holds 50%.

Vendor split: two vendors, as before. The bought walnut board goes to an engraver that accepts customer blanks (trophy shop; ask Pololu first so it can be one vendor). The 10 pieces are cut at Pololu in Baltic birch 3 mm (stock). No Ponoko part, no colour acrylic, no paint or stain.

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Walnut boards | Blank supplier (wholesale), shipped to the engraver | Order in cases |
| Engrave the board's top face | Engraver / trophy shop (must accept customer-supplied blanks) | Ask Pololu first; one vendor for both is simplest |
| Cut the 10 pieces (birch 3 mm, no engraving) | Fabricator (Pololu) | Same file for every order: keep a stock of piece sets |
| Felt dots, bag | Hardware supplier, drop-shipped to the fabricator | |
| Pack board + bagged pieces, ship | Engraver (pieces shipped to them in bulk) | |
| Per-order title into the SVG | Andrew | A web order form that fills TITLE and re-runs `python run_kits.py tic-tac-toe` removes it |
| Felt dots under the board | Customer | 1 minute |
"""


@product
def tic_tac_toe(title=TITLE):
    x0, y0 = -BS / 2, -BS / 2
    gx, gy = grid_origin()
    board = Part("walnut_board", "walnut_board_8x8_blank", G.rrect(BS, BS, 6.0), engrave=engrave(title), cut=False,
                 poses=[Pose((x0, y0, 0.0))],
                 note="BOUGHT solid walnut board 8 x 8 x 3/4 in: engrave the top face only (green outline = the "
                      "board, for alignment).")

    def cell(c, r):            # lower-left of a piece centred in grid cell (c, r)
        return (x0 + gx + (c + 0.5) * CELL - PIECE / 2, y0 + gy + (r + 0.5) * CELL - PIECE / 2, BT)

    # a game in progress on the board, the rest of the pieces in a row in front of it
    row_y = y0 - 60.0
    xs_on, os_on = [cell(0, 2), cell(2, 0)], [cell(1, 1)]
    xs_off = [(-2.5 * 40 + k * 40 - PIECE / 2, row_y, 0.0) for k in range(3)]
    os_off = [(-2.5 * 40 + k * 40 - PIECE / 2, row_y - 42.0, 0.0) for k in range(4)]
    parts = [
        board,
        Part("x_piece", MAT, x_shape(), poses=[Pose(p) for p in xs_on + xs_off],
             note="Birch 3 mm X piece, cut only. 5 per set."),
        Part("o_piece", MAT, o_shape(), poses=[Pose(p) for p in os_on + os_off],
             note="Birch 3 mm O ring, cut only. 5 per set."),
    ]
    comps = [Component("felt_dot", "cyl", (5.0, 0.01), "rubber",
                       [Pose((sx * (BS / 2 - 20), sy * (BS / 2 - 20), 0.0)) for sx in (-1, 1) for sy in (-1, 1)])]
    summary = (f"Tic-tac-toe set, board {BS:.0f} x {BS:.0f} x {BT:.0f} mm (8 x 8 x 3/4 in): a bought solid walnut "
               f"board engraved \"{title}\" with a filled 3 x 3 grid of {CELL:.0f} mm squares inside a border frame, and 5 birch X "
               f"and 5 birch O pieces ({PIECE:.0f} mm, 3 mm thick).")
    prod = Product(
        SLUG, "Walnut Tic-Tac-Toe", 87, "game", summary, parts, components=comps,
        camera="top_3q", priority=1,
        hardware=["1 x solid walnut board 8 x 8 x 3/4 in (bought blank), engraved",
                  "4 x self-adhesive felt dots 10 mm", "1 x cotton drawstring bag for the pieces"],
        assembly=[
            "Stick a felt dot under each corner of the board.",
            "Press the X and O pieces out of their packing sheet if any are still attached, and keep them in the "
            "bag between games.",
            "Play: one player takes the X pieces, the other the O pieces; take turns placing one piece in an empty "
            "square. Three in a row (across, down or diagonal) wins.",
        ],
        sample_text=title,
        personalization="TITLE (up to ~20 characters, one line; e.g. FAMILY GAME NIGHT, THE SMITHS).",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"walnut_board_8x8_blank": BLANK_COST}
    prod._max_mm = BS
    return prod
