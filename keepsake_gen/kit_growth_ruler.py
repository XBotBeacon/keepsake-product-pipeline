"""Profit kit (round 9, #86): giant-ruler growth chart, one tall birch board in 2 lapped sections.

Audit FIX 2026-10-30 (AUDIT_3 #86): birch ply instead of maple (Pololu stocks birch, not maple); longer,
bolder half-inch/inch/foot ticks and larger name marks so it reads like the concept's bold giant ruler.

Concept: 09_Ideabook/concepts/round9/86-growth-ruler.png (round9/PROMPT.md concept 86).

The board is BOARD_H = 1000 mm tall, taller than one 305 x 508 mm sheet, so (like kit_hall_of_fame.py) it is
made in SECTIONS that lap: two birch 6.4 board sections with a straight butt seam, and a birch 3.2 splice
plate glued across the seam on the back (the lap). Everything else is engraving on the top (front) face:
  - inch ticks down the left edge (3-inch and foot ticks longer), foot numerals,
  - family height marks: a bold rule and a bold name at each mark (MARKS parameter).
The board hangs with its bottom edge MOUNT_IN inches above the floor (the tick scale starts there); a
paper gauge in the box sets that height.

World: wall plane y = 0, board front face toward -Y, z = 0 at the board's bottom edge (the render shows the
board alone); mm.
"""
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "growth-ruler"
IN = 25.4
MOUNT_IN = 22.0                     # bottom edge height above the floor (in)
BOARD_W, BOARD_H, R = 114.0, 1000.0, 3.0
SEAM_Y = 500.0                      # section split (both sections 500 mm: within the 508 mm sheet)
SPLICE_W, SPLICE_H = 80.0, 120.0   # birch 3.2 splice plate behind the seam
FOOT_L = 54.0                       # foot bar length (was 44)
NUM_CAP = 32.0                      # foot numeral cap height
MARK_X0 = 60.0                      # name marks run from here to the right edge
NAME_CAP = 9.0                      # was 6.5
# (name, height in inches from the floor). Parameter.
MARKS = [
    ("Emma 3", 38.5),
    ("Emma 5", 43.5),
    ("Leo 2", 33.5),
    ("Leo 4", 41.0),
]
HW_COST = 2.60   # ESTIMATE: 2 flush keyhole hangers + 4 #4 x 1/4 in screws $0.90, 2 wall screws + anchors $0.40,
                 # wood glue 10 ml $0.30, printed mounting gauge $0.30, 2 felt bumpers $0.10, bag $0.30, 2 m tape $0.30
MAT_B, MAT_S = "birch_6", "birch_3"   # was maple 6.4 / 3.2 (not Pololu stock)
tB, tS = T(MAT_B), T(MAT_S)


def board_y(inches):
    return (inches - MOUNT_IN) * IN


def ruler_engrave(marks=MARKS):
    """Giant-ruler face: bold engraved bars down the left edge (every inch), large foot numerals,
    and bold name marks. Bars stay 1.5 mm in from the edge for a clean engrave."""
    out = []
    # audit FIX: every inch tick is now 2-3x longer and bolder (was 12 x 2 mm inch / 44 x 3 mm foot)
    first = int(MOUNT_IN) + 1
    last = int(MOUNT_IN + BOARD_H / IN)
    for n in range(first, last + 1):
        y = board_y(n)
        if y < 8 or y > BOARD_H - 8 or abs(y - SEAM_Y) < 4:
            continue
        if n % 12 == 0:
            L, w = FOOT_L, 3.5
        elif n % 6 == 0:
            L, w = 42.0, 3.0
        elif n % 3 == 0:
            L, w = 34.0, 2.8
        else:
            L, w = 26.0, 2.5
        out.append(G.rect(L - 1.5, w, 1.5, y - w / 2))
        if n % 12 == 0:
            num = G.text(str(n // 12), "serif_book", NUM_CAP, 0, 0, "left")
            minx, miny, maxx, maxy = num.bounds
            out.append(G.fit_block_center(num, FOOT_L + 7.0 + (maxx - minx) / 2, y))
    for name, h in marks:
        y = board_y(h)
        if not (16 < y < BOARD_H - 16):
            raise ValueError(f"mark {name} at {h} in is off the board (board covers {MOUNT_IN}-"
                             f"{MOUNT_IN + BOARD_H / IN:.1f} in)")
        out.append(G.rect(BOARD_W - 7.0 - MARK_X0, 2.2, MARK_X0, y - 1.1))
        out.append(G.text(name, "serif_book_bold", NAME_CAP, BOARD_W - 7.0, y + 3.2, "right", 0.2,
                          max_w=BOARD_W - 7.0 - MARK_X0))
    return unary_union(out)


@product
def growth_ruler(marks=None):
    marks = marks or MARKS
    board = G.rrect(BOARD_W, BOARD_H, R)
    eng = ruler_engrave(marks)
    lower_box = G.rect(BOARD_W, SEAM_Y, 0, 0)
    upper_box = G.rect(BOARD_W, BOARD_H - SEAM_Y, 0, SEAM_Y)
    lower = board.intersection(lower_box)
    upper = board.intersection(upper_box)
    from shapely import affinity
    x0 = -BOARD_W / 2
    sec_lo = Part("board_lower", MAT_B, lower, engrave=eng.intersection(lower.buffer(-0.01)),
                  poses=[upright(x0, -tS, 0)],
                  note="Lower board section (0-500 mm). Ticks and marks engraved on the top (front) face.")
    up_shape = affinity.translate(upper, 0, -SEAM_Y)
    up_eng = affinity.translate(eng.intersection(upper.buffer(-0.01)), 0, -SEAM_Y)
    sec_up = Part("board_upper", MAT_B, up_shape, engrave=up_eng,
                  poses=[upright(x0, -tS, SEAM_Y)],
                  note="Upper board section (500-1000 mm).")
    splice = Part("splice_plate", MAT_S, G.rrect(SPLICE_W, SPLICE_H, 3.0),
                  poses=[upright(-SPLICE_W / 2, 0, SEAM_Y - SPLICE_H / 2)],
                  note="Glued across the seam on the back of both sections (the lap): centred left-right, "
                       "60 mm onto each section.")
    comps = [
        Component("keyhole_hanger", "box", (16.0, 1.5, 30.0), "brass",
                  [Pose((-8.0, -tS + 1.5, BOARD_H - 60.0)), Pose((-8.0, -tS + 1.5, 180.0))]),
    ]
    top_in = MOUNT_IN + BOARD_H / IN
    summary = (f"Giant-ruler growth chart, {BOARD_W:.0f} x {BOARD_H:.0f} x {tB + tS:.1f} mm "
               f"({BOARD_W / IN:.1f} x {BOARD_H / IN:.1f} in): a birch 6.4 mm board in 2 lapped sections (rear "
               f"birch splice plate), engraved with bold half-inch and inch ticks, foot numerals and {len(marks)} named height "
               f"marks. Hangs with its bottom edge {MOUNT_IN:.0f} in above the floor and reads "
               f"{MOUNT_IN:.0f}-{top_in:.0f} in.")
    prod = Product(
        SLUG, "Giant Ruler Growth Chart", 149, "nursery", summary, [sec_lo, sec_up, splice], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=[
            "2 x flush-mount brass keyhole hangers with 4 x #4 x 1/4 in brass screws",
            "2 x wall screws with plastic anchors",
            "Wood glue, 10 ml sachet",
            f"1 x printed mounting gauge (card strip marked at {MOUNT_IN:.0f} in from the floor)",
            "2 x clear felt bumpers (bottom corners, back)",
        ],
        assembly=[
            "Lay the two board sections face down on a clean, flat floor, top section above the bottom one, and "
            "push the seam tight. Hold a straight edge (or the box edge) along the long edges so they line up.",
            "Spread glue on the splice plate and press it on the back across the seam, centred left to right "
            "with 60 mm on each section. Put a few heavy books on it for 1 hour.",
            "Screw one keyhole hanger on the back, centred, 60 mm below the top, and the other 180 mm above the "
            "bottom (use the 1/4 in screws only: they must not come through the front). Stick the felt bumpers "
            "on the back at the bottom corners.",
            f"Stand the mounting gauge on the floor against the wall and mark {MOUNT_IN:.0f} in. Fit the two wall "
            "screws so the board's bottom edge sits exactly on that mark, and hang the board.",
            "Mark new heights with a pencil or a fine paint pen beside the scale.",
        ],
        sample_text="; ".join(f"{n} @ {h} in" for n, h in marks),
        personalization="MARKS: list of (name / age label, height in inches from the floor), each between "
                        f"{MOUNT_IN + 0.5:.0f} and {top_in - 0.5:.0f} in; MOUNT_IN (default {MOUNT_IN:.0f}) "
                        "moves the scale.",
        process_notes=(
            "Profit-designed round 9 kit. Price $149 is a guess (personalised 1 m hardwood ruler growth charts retail ~$80-180).\n\n"
            "Cost (ESTIMATE, COSTING.md method, batch of 10): laser $58.75 (birch, 2 sections + splice) + hardware $2.60 + long box $7 + card fee $4.62 = $72.97 per kit, 51.0% margin at $149 (was 50.5% in maple).\n\nAUDIT FIX 2026-10-30 (AUDIT_3 #86): birch 6.4/3.2 instead of maple (Pololu stocks birch); every inch tick is longer and bolder (inch 26 x 2.5 mm, 3-in 34 x 2.8, half-foot 42 x 3, foot 54 x 3.5 mm; was 12 x 2 / 44 x 3) and the name marks are 9 mm (was 6.5) on 2.2 mm rules. The 2-section splice stays (1000 mm > one sheet).\n\nVendor split: everything at Pololu in one order (birch 6.4 + 3.2, cut and engrave); no Ponoko part. Hangers, screws, glue and the gauge from the hardware supplier.\n\n3 laser "
            "parts, 2 sheet types (birch 6.4 and birch 3.2).\n\n"
            "SECTIONS: 1000 mm will not fit one 305 x 508 mm sheet, so the board is two 500 mm sections joined by "
            "a rear splice plate glued over the seam (a lap). The seam falls between two inch ticks. A taller "
            "board (the concept's ~5 ft, floor-standing) would need 3 sections; this one hangs at "
            f"{MOUNT_IN:.0f} in and covers {MOUNT_IN:.0f}-{top_in:.0f} in, which spans toddler to ~5 ft.\n\n"
            "## Fulfilment / touch points\n\n"
            "| Step | Who | Notes |\n|---|---|---|\n"
            "| Cut and engrave the 2 board sections and cut the splice plate; pack flat (box ~520 x 160 mm) | "
            "Fabricator (e.g. Pololu) | Birch left raw; no sanding or finish by us |\n"
            "| Keyhole hangers, screws, anchors, glue, felt; print the mounting gauge | Hardware supplier / "
            "fabricator | Gauge is a printed card strip; the fabricator can print it with the packing slip |\n"
            "| Glue the splice, fit hangers, hang | Customer | About 15 minutes plus 1 h glue time |\n"
            "| Per-order names and heights into the SVGs | Andrew | A web form that fills MARKS and re-runs "
            "`python run_kits.py growth-ruler` removes it |\n"),
    )
    prod._hw_cost = HW_COST
    prod._max_mm = 520.0      # ships as 500 mm sections
    return prod
