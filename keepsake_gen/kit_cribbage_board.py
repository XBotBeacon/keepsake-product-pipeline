"""Profit kit (round 11, #113): solid walnut cribbage board, engraved "THE HENDERSON GAME NIGHT".

FIX 2026-10-30 (AUDIT_4 #113, make risk High): sourcing only, the model is unchanged. ONE CNC wood shop must
supply the walnut blank, drill the 125 blind peg holes AND engrave the top face (CNC V-carve or its own laser),
then pack and ship: no blank-supplier -> engraver hand-off. Go / no-go: drop the kit if that shop's all-in
quote is over $30 per board (the 50% line at $79). Previous version: _replaced/kit_cribbage_board_pre_fix.py.

Concept: 09_Ideabook/concepts/round11/113-cribbage-board.png (round11/PROMPT.md concept 113).

NO laser-cut parts. The board is a BOUGHT solid walnut blank 12 x 4 x 3/4 in.
Peg holes: a CO2 laser cannot make blind holes, and it cannot cut cleanly through 19 mm hardwood
either, so ONE CNC wood shop supplies the blank, drills the holes (1/8 in x 1/2 in deep) to the hole
pattern in this file AND engraves the top face in the same setup: the lane lines, the group-of-five
ticks, the start line, the ring round the game hole and the title. The pattern is the REFERENCE (green)
layer of the DXF/SVG; the engraving is the ENGRAVE layer of the same file, so holes and lines are
registered by the shop's own machine.

Track layout (standard 121-point board, the classic two-lap form):
  * each player has one lane of 60 holes: 30 out along one side (6 groups of 5) and 30 back along the
    other side; the lane turns round the far end with no holes on the bend;
  * a game is twice round the lane (2 x 60 = 120) and the winning peg goes in the GAME HOLE (121);
  * each lane has 2 start holes, one at the start of each side, where the two pegs wait;
  * one shared game hole at the start end, on the centre line.
LANES = 2 (two players or two teams of two) or 3 (three players).

World: board lying flat, long axis along X, centred on the origin, bottom at z = 0, mm.
"""
import math

from shapely.geometry import LineString, Point
from shapely.ops import unary_union

import geom as G
import model
from model import Component, Part, Pose, Product
from products import product

SLUG = "cribbage-board"
TITLE = "THE HENDERSON GAME NIGHT"
LANES = 2
FONT = "serif_bold"

BL, BW, BT = 304.8, 101.6, 19.0          # 12 x 4 x 3/4 in bought blank
HOLE_D = 3.2                             # 1/8 in peg holes
HOLE_DEPTH = 12.7                        # 1/2 in (supplier drills, blind)
P = 6.35                                 # hole pitch inside a group of five (1/4 in)
S = 35.5                                 # group-to-group pitch (5 groups gaps per side)
LP = 9.0                                 # lane pitch (row to row)
Y0 = 34.0                                # outermost row offset from the centre line
X0 = 48.0                                # first track hole (from the left end of the board)
LW = 0.35                                # engraved line width
BLANK_COST = 20.00   # ESTIMATE: solid walnut 12x4x3/4 in, eased edges, 125 holes drilled to pattern (CNC shop)
HW_COST = 3.00       # ESTIMATE: 6 brass pegs ~$0.40 + cotton bag $0.30 + 4 felt dots $0.30
model.MATERIALS.setdefault("walnut_cribbage_blank", dict(
    t=BT, label="Solid walnut cribbage blank 12 x 4 x 3/4 in: supplied, drilled (1/8 in x 1/2 in peg holes) and "
                "top-engraved by ONE CNC wood shop to this file",
    render="walnut", laser=False))


def rows(lanes):
    """Row offsets (positive side) from the outer lane inwards."""
    return [Y0 - k * LP for k in range(lanes)]


def track_x(i):
    """x of hole i (0..29) along a side."""
    g, k = divmod(i, 5)
    return X0 + g * S + k * P


def layout(lanes=LANES):
    """Hole centres: dict(track=[(x, y)...], start=[...], game=(x, y)) in board coordinates (origin at
    the lower-left corner of the blank)."""
    cy = BW / 2
    track, start = [], []
    for y in rows(lanes):
        for sgn in (1, -1):
            track += [(track_x(i), cy + sgn * y) for i in range(30)]
            start.append((X0 - 14.0, cy + sgn * y))
    game = (X0 - 30.0, cy)
    return dict(track=track, start=start, game=game)


def holes(lanes=LANES):
    L = layout(lanes)
    pts = L["track"] + L["start"] + [L["game"]]
    return unary_union([G.circle(x, y, HOLE_D / 2, 20) for x, y in pts]), len(pts)


def u_line(r, xa, xc, cy):
    """U-shaped lane line: top straight, half circle round (xc, cy), bottom straight back to xa."""
    pts = [(xa, cy + r), (xc, cy + r)]
    pts += [(xc + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(88, -91, -4)]
    pts += [(xc, cy - r), (xa, cy - r)]
    return LineString(pts).buffer(LW / 2, cap_style="flat", join_style="round")


def engrave(title=TITLE, lanes=LANES):
    cy = BW / 2
    rs = rows(lanes)
    x_last = track_x(29)
    xc = x_last + 6.0
    xa = X0 - 22.0
    r_out, r_in = rs[0] + LP / 2, rs[-1] - LP / 2
    out = [u_line(rs[0] + LP / 2 - k * LP, xa, xc, cy) for k in range(lanes + 1)]
    # group-of-five ticks and the start line, across all lanes on both sides
    tick_x = [X0 - 7.0] + [X0 + g * S + 4 * P + (S - 4 * P) / 2 for g in range(5)]
    for x in tick_x:
        for sgn in (1, -1):
            out.append(G.line_rect(x, cy + sgn * r_in, x, cy + sgn * r_out, LW))
    gx, gy = layout(lanes)["game"]
    out.append(Point(gx, gy).buffer(HOLE_D / 2 + 2.6, 40).difference(Point(gx, gy).buffer(HOLE_D / 2 + 2.6 - LW, 40)))
    band = 2 * r_in - 6.0                                   # free height between the inner lane lines
    cap = min(7.0, band * 0.55)
    tx = (X0 + xc) / 2
    out.append(G.text(title, FONT, cap, tx, cy - cap / 2, "center", 0.6, max_w=xc - X0 - 14))
    return unary_union(out)


NOTES = """Profit-designed round 11 kit. Price $79 is a guess (personalised solid walnut cribbage boards retail ~$45-120).

FIX 2026-10-30 (AUDIT_4 #113: fidelity 4, make risk High, "125 blind peg holes in 19 mm walnut need a CNC shop: a third vendor"). The model is unchanged (it reads as a cribbage board); the production route is now ONE vendor:

**One CNC wood shop does everything.** It supplies the 12 x 4 x 3/4 in walnut blank, CNC-drills the 125 peg holes (1/8 in x 1/2 in deep, the green REFERENCE layer of `cribbage-board__walnut_board.dxf`), engraves the ENGRAVE layer on the top face in the same fixture (CNC V-carve with a 60-90 degree bit, or the shop's own laser; most CNC sign shops have both), eases the edges, packs the board with the drop-shipped peg bag and ships to the customer. No blank -> engraver hand-off, nothing passes through Andrew.

**Go / no-go (Andrew, before listing):** send this DXF to 2-3 CNC sign/woodworking shops and ask for an all-in price per board in runs of 10 (blank + holes + engraving + pack). At $79 the kit holds 50% up to **$30 per board all-in** (the estimate below is $29.52). $30-35: reprice to $89. Over $35, or nobody will take the job: drop the kit (the audit's threshold was ~$25 for blank + holes alone). Pololu cannot do it (flat sheet only, no hardwood blanks, no drilling).

Track: the standard 121-point layout in its classic two-lap form. Each player's lane has 60 holes (30 out, 30 back, groups of five, the lane turns round the far end), 2 start holes, and one shared game hole (121) on the centre line at the start end. Twice round = 120, then the game hole. `LANES = 3` gives a three-player board on the same blank (smaller title).

Cost (ESTIMATE, COSTING.md method and rates, batch of 10): CNC shop $29.52 (blank + holes $20.00 ESTIMATE + engraving $9.52 at the $1/sq in estimate) + 6 brass pegs, bag and felt $3.00 + box $4 + card fee = $39.11 per kit, **50.5% margin at $79** (unchanged; qty 1 the same).

Vendor split: neither Pololu nor Ponoko. The one CNC wood shop makes the finished board (walnut blank, holes, engraving); brass pegs, bag and felt dots are drop-shipped by a hardware supplier to that shop. No laser-cut sheet parts, no colour acrylic, no paint or stain (the walnut is left oiled by the shop, or raw).

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Walnut blank, 125 holes drilled, top engraved, edges eased | ONE CNC wood shop | Send them the DXF once; they keep the program and fixture. Order in runs of 10 |
| Brass pegs, bag, felt dots | Hardware supplier, drop-shipped to the CNC shop | Standard 1/8 in cribbage pegs |
| Pack and ship | CNC shop | |
| Per-order title into the DXF | Andrew | A web order form that fills TITLE and re-runs `python run_kits.py cribbage-board` removes it |
| Felt dots under the board | Customer | 1 minute |
"""


@product
def cribbage_board(title=TITLE, lanes=LANES):
    if lanes not in (2, 3):
        raise ValueError("LANES must be 2 or 3")
    hole_g, n_holes = holes(lanes)
    shape = G.rrect(BL, BW, 6.0).difference(hole_g)
    x0, y0 = -BL / 2, -BW / 2
    board = Part("walnut_board", "walnut_cribbage_blank", shape, engrave=engrave(title, lanes), cut=False,
                 poses=[Pose((x0, y0, 0.0))],
                 note=f"CNC wood shop part: walnut blank, {n_holes} holes 1/8 in x 1/2 in deep drilled at the green circles "
                      "(drill template) and the top face engraved in the same fixture.")
    # brass pegs: two per lane in play (as in the concept), two spares lying on the table
    L = layout(lanes)
    tr = L["track"]
    peg_holes = [tr[8], tr[3], tr[60 + 13] if lanes > 1 else tr[13], tr[60 + 30 + 4] if lanes > 1 else tr[34]]
    shank, head = [], []
    for (x, y) in peg_holes:
        shank.append(Pose((x0 + x, y0 + y, BT - 10.0)))
        head.append(Pose((x0 + x, y0 + y, BT + 12.0)))
    comps = [Component("brass_peg_shank", "cyl", (1.5, 22.0), "brass", shank),
             Component("brass_peg_head", "cyl", (2.5, 4.5), "brass", head),
             Component("brass_peg_cap", "torus", (1.4, 1.1), "brass",
                       [Pose((p.loc[0], p.loc[1], p.loc[2] + 4.5)) for p in head]),
             Component("brass_peg_loose", "cyl", (1.6, 30.0), "brass",
                       [Pose((-60.0 + 9 * k, -BW / 2 - 28.0 - 4 * k, 1.6), (0, 90, 12 * k)) for k in range(2)]),
             Component("felt_dot", "cyl", (5.0, 0.01), "rubber",
                       [Pose((sx * (BL / 2 - 20), sy * (BW / 2 - 15), 0.0)) for sx in (-1, 1) for sy in (-1, 1)])]
    players = {2: "two players (or two teams of two)", 3: "three players"}[lanes]
    summary = (f"Cribbage board, {BL:.0f} x {BW:.0f} x {BT:.0f} mm (12 x 4 x 3/4 in): a bought solid walnut blank "
               f"with {n_holes} supplier-drilled peg holes in a standard 121-point track for {players}, the lanes, "
               f"groups of five and \"{title}\" engraved on top, and 6 brass pegs.")
    prod = Product(
        SLUG, "Walnut Cribbage Board", 79, "game", summary, [board], components=comps,
        camera="top_3q", priority=1,
        hardware=[f"1 x solid walnut cribbage board 12 x 4 x 3/4 in, {n_holes} holes 1/8 in x 1/2 in deep, top engraved: "
                  "made complete by one CNC wood shop to this file",
                  "6 x brass cribbage pegs, 1/8 in shank x 1-1/4 in (4 to play + 2 spare)",
                  "1 x cotton drawstring bag for the pegs", "4 x self-adhesive felt dots 10 mm"],
        assembly=[
            "Stick a felt dot under each corner of the board.",
            "Each player takes one lane and two pegs, and puts both pegs in that lane's two start holes "
            "(nearest the single game hole).",
            "Score by leap-frogging: move your back peg ahead of your front peg by the points scored, counting "
            "one hole per point along the outside of your lane, round the far end and back.",
            "Go round your lane twice (120 points); the first peg into the game hole in the middle (121) wins.",
            "Care: wipe with a dry cloth; a little furniture wax now and then keeps the walnut rich.",
        ],
        sample_text=title,
        personalization="TITLE (up to ~26 characters, one line) and LANES (2 or 3 players).",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"walnut_cribbage_blank": BLANK_COST}
    prod._max_mm = BL
    return prod
