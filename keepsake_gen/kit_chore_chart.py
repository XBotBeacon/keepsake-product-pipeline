"""Profit kit (round 14, #175): a maple chore-chart board with 2 kids' names and 7 days of peg holes, with
wooden pegs, for a kitchen wall.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 175 (built from the text).

  board  ONE maple 6.4 part, 236 x 140 mm (9.3 x 5.5 in): the day initials M T W T F S S engraved across the top
         (each letter is its own small engraving block), one row per child with the name engraved at the left
         and 7 peg holes (9.9 mm, a loose fit for 3/8 in pegs) under the days; 2 screw holes to hang it.
  bought 14 x 3/8 in maple mushroom button plugs (the "pegs": a 15 mm domed head on a short shank),
         4 x self-adhesive felt bumpers (hold the board 3 mm off the wall so the peg shanks clear it),
         2 x #6 brass pan-head screws + wall plugs, a small cotton bag for the pegs not in use.
How it is used: each evening a child pushes a peg into today's hole when the chores are done; on Sunday
night the pegs go back in the bag.

Parameters: NAMES (2 names; CSV batch `python kit_chore_chart.py --csv orders.csv`, columns name1, name2
[, order_id]). World: board on the kitchen wall y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import sys

from shapely.ops import unary_union

import geom as G
import r12_corp as R
import r13_home as HM
import r14_home2 as H
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "chore-chart"
NAMES = ("EMMA", "LIAM")
DAYS = "MTWTFSS"
MAT = "maple_6"
t = T(MAT)
BW, BH, BR = 236.0, 140.0, 9.0
HOLE_D = 9.9                    # 3/8 in (9.5 mm) peg shank, loose
X0, PITCH = 77.0, 23.5          # first day column, column pitch
ROWS_Y = (80.0, 38.0)           # row centres
DAY_CAP, NAME_CAP = 9.0, 10.0
NAME_W = 56.0                   # name area width (x 10 .. 66)
HANG_D, HANG_IN = 4.5, 12.0
PEG_HEAD_R, PEG_HEAD_H, PEG_SHANK_L = 7.6, 7.0, 8.0
BUMPER_T = 3.2
PRICE = 55
HW_COST = 14 * 0.05 + 4 * 0.05 + 2 * 0.12 + 0.25   # ESTIMATE: 14 button plugs, 4 felt bumpers, 2 screws+plugs, bag
BOX = 4.0
DONE = ((0, 1, 2), (0, 1))      # pegs shown in the 3D: kid 1 Mon-Wed, kid 2 Mon-Tue


def col_x(i):
    return X0 + i * PITCH


def board_shape():
    s = G.rrect(BW, BH, BR)
    holes = [G.circle(col_x(i), y, HOLE_D / 2, 32) for y in ROWS_Y for i in range(7)]
    holes += [G.circle(x, BH - HANG_IN, HANG_D / 2, 24) for x in (HANG_IN, BW - HANG_IN)]
    return s.difference(unary_union(holes))


def engraving(names=NAMES):
    """Day initials + names. Returns (geometry, smallest name scale)."""
    out, fits = [], []
    for i, d in enumerate(DAYS):
        g, _ = HM.bold_text(d, "sans_bold", DAY_CAP, col_x(i), BH - 30.0)
        out.append(g)
    for y, nm in zip(ROWS_Y, names):
        g, fit = R.fit_text(nm.upper(), "sans_bold", NAME_CAP, 0.0, 0.0, NAME_W, tracking=1.0)
        out.append(G.fit_block_center(g, 10.0 + NAME_W / 2, y))
        fits.append(fit)
    return unary_union(out), min(fits)


def board_part(names=NAMES, poses=None):
    eng, fit = engraving(names)
    return Part("board", MAT, board_shape(), engrave=eng, poses=poses or [upright(0.0, -BUMPER_T, 0.0)],
                note="Maple 6.4 chore board: cut outline, 14 peg holes 9.9 mm, 2 screw holes 4.5 mm; engrave the "
                     "day initials and the two names."), fit


def pegs(y_front):
    out = []
    for r, days in enumerate(DONE):
        for i in days:
            x, z = col_x(i), ROWS_Y[r]
            out.append(Component(f"peg_r{r + 1}_d{i + 1}_head", "cyl", (PEG_HEAD_R, PEG_HEAD_H), "maple",
                                 [Pose((x, y_front, z), (90, 0, 0))]))
            out.append(Component(f"peg_r{r + 1}_d{i + 1}_shank", "cyl", (4.7, PEG_SHANK_L), "maple",
                                 [Pose((x, y_front + PEG_SHANK_L - 0.5, z), (90, 0, 0))]))
    return out


@product
def chore_chart(names=NAMES):
    part, fit = board_part(names)
    yf = -BUMPER_T - t
    comps = pegs(yf)
    comps += [Component("felt_bumper", "cyl", (5.0, BUMPER_T), "rubber",
                        [Pose((x, -BUMPER_T, z), (90, 0, 0)) for x in (14.0, BW - 14.0) for z in (14.0, BH - 30.0)])]
    comps += [Component("screw_head", "cyl", (4.2, 2.0), "brass",
                        [Pose((x, yf, BH - HANG_IN), (90, 0, 0)) for x in (HANG_IN, BW - HANG_IN)])]
    prod = Product(
        SLUG, "Kids' Chore Chart (2 names)", PRICE, "home",
        f"Maple chore chart {BW:.0f} x {BH:.0f} x {t} mm ({BW / 25.4:.1f} x {BH / 25.4:.1f} in): days M-S across the top, a row of 7 peg "
        f"holes per child with the name engraved ({' / '.join(names)}), 14 maple pegs.",
        [part], components=comps, camera="wall", stand="wall", priority=1,
        hardware=["14 x 3/8 in maple mushroom-head button plugs (the pegs; head ~5/8 in)",
                  "4 x self-adhesive felt bumpers 3 mm (3/8 in round)",
                  "2 x #6 x 1 in brass pan-head screws + 2 wall plugs",
                  "1 x small cotton drawstring bag (for the pegs not in use)"],
        assembly=[
            "Stick a felt bumper on each back corner of the board (they keep the peg tips off the wall).",
            "Hold the board on the wall at the children's eye height, level it, and mark the two screw holes.",
            "Drill and push in the wall plugs (or screw straight into a stud), then screw the board on - snug, not "
            "tight, so the bumpers just touch the wall.",
            "Put the pegs in the bag and hang the bag on one of the screws or keep it nearby.",
            "How to use it: when today's chores are done, push a peg into today's hole on your row. On Sunday "
            "night, pull the pegs and start again.",
        ],
        sample_text=" / ".join(names),
        personalization="NAMES: 2 children's names, up to ~6 letters at full 10 mm caps (longer names shrink; "
                        "the batch flags shrinking below 85%). A 3-child version would add one row (+44 mm).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = BW
    prod._text_fit = fit
    head = HEAD
    H.finish(prod, PRICE, head, TOUCH, box=BOX,
             market="Etsy personalised wooden chore charts with pegs sell for about $35-65",
             hw_note="(14 pegs, bumpers, screws, bag) ")
    return prod


HEAD = """Profit-designed round 14 kit. The price ($55) is my guess. Built from the written concept (no concept picture this round).

Profit choices: ONE maple 6.4 board, no backer layer - the peg holes go straight through and 4 felt bumpers hold the board 3 mm off the wall so the 8 mm peg shanks never touch it. The pegs are stock 3/8 in maple mushroom button plugs (~$0.05 each), not laser parts: cutting 14 two-part pegs would cost more than the whole board. Engraving is kept to small separate blocks (each day letter is its own block, the names are 10 mm caps, no rules or borders), so it bills ~3.6 sq in in total. A first draft at 254 x 150 mm with a rule under the days came out at 39.8% at $49; the smaller board, no rule and $55 clear 50%.

**Test cut:** check the 9.9 mm hole gives a loose, no-wobble fit on the vendor's button plugs (plugs vary 9.3-9.6 mm); change HOLE_D if the batch is fat.
"""

TOUCH = [
    ("Cut + engrave the board (maple 6.4), bag 14 pegs + bumpers + screws, card, ship", "Fabricator (e.g. Pololu)",
     "No finish needed (raw maple); one file per order"),
    ("Pegs, felt bumpers, screws, bag", "Hardware supplier, drop-shipped to the fabricator", "Stock items"),
    ("Per-order names into an SVG", "Andrew",
     "`python kit_chore_chart.py --csv orders.csv`; an order form that writes the CSV removes this step"),
    ("Hang it", "Customer", "Drill + 2 screws"),
]


def _make(r):
    p, fit = board_part((r["name1"], r["name2"]))
    return p, f"{r['name1']} {r['name2']}", fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Chore chart: one SVG per order (2 names)")
    ap.add_argument("--csv", required=True, help="columns name1, name2 [, order_id]")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["name1", "name2"], _make, ["name1", "name2"],
                               shared_note="Plus {n} peg kits (14 pegs, bumpers, screws, bag).")
    R.print_manifest(out, man, "name1")
    sys.exit(0 if all(m["file"] for m in man) else 1)
