"""Profit kit (round 11, #112): maple first-day-of-school sign with a ruled, chalkboard-style layout.

Concept: 09_Ideabook/concepts/round11/112-back-to-school.png (round11/PROMPT.md concept 112).

ONE laser part: a maple 3.2 mm rounded-corner board, engraved on the top (front) face with the heading line
"FIRST DAY OF 3RD GRADE — MIA", a fine frame and 4 blank writing lines. The family writes on it each year
(paint pen or, after their own sealing, dry-erase marker) and props it up for the photo.

DRY-ERASE: making the board dry-erase friendly is a CUSTOMER step, not ours (the card gives the recipe: 2 thin
coats of clear water-based polyurethane or a dry-erase clear coat, 24 h cure). The kit ships as raw,
laser-finished maple, so the fabricator does no finishing.

Parameters: HEADING ("FIRST DAY OF 3RD GRADE"), NAME ("MIA") and N_LINES (writing lines, default 4).
World: board leaning against a wall on a bench, front face toward -Y, bottom at z = 0, centred on x = 0, mm.
"""
from shapely.ops import unary_union

import geom as G
import r10_art as A
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "back-to-school-sign"
HEADING = "FIRST DAY OF 3RD GRADE"
NAME = "MIA"
N_LINES = 4
FONT = "humanist"
MAT = "maple_3"
t3 = T(MAT)
BW, BH, BR = 254.0, 170.0, 9.0           # 10 x 6.7 in board
LW = 0.3
HW_COST = 0.40   # ESTIMATE: 2 felt dots $0.10, printed card (writing + dry-erase sealing recipe) + bag $0.30


def engrave(heading=HEADING, name=NAME, n_lines=N_LINES):
    if not 1 <= n_lines <= 6:
        raise ValueError("N_LINES must be 1-6")
    out = [G.text(f"{heading} — {name}", FONT, 9.5, BW / 2, BH - 24.0, "center", 0.6, max_w=BW - 34.0)
           .buffer(0.03, join_style="mitre").buffer(-0.03, join_style="mitre")]     # weld the sans font's abutting strokes
    fx0, fy0, fx1, fy1 = 14.0, 13.0, BW - 14.0, BH - 36.0
    out.append(A.outline(G.rrect(fx1 - fx0, fy1 - fy0, 3.0, fx0, fy0), LW))
    gap = (fy1 - fy0) / (n_lines + 1)
    for i in range(n_lines):
        y = fy1 - gap * (i + 1) - gap * 0.15
        out.append(A.ln([(fx0 + 12.0, y), (fx1 - 12.0, y)], LW))
    return unary_union(out)


NOTES = "Profit-designed round 11 kit. Price $49 is a guess (personalised first-day-of-school boards retail ~$25-50). At $45 it is ~48%.\n\nCost (ESTIMATE, COSTING.md method and rates, batch of 10): laser $17.64 (one maple 3.2 board, 33 in of cut, 8.4 sq in engraving) + felt dots, card $0.40 + box $4 + card fee $1.72 = $23.76 per kit, **51.5% margin at $49** (qty 1: $31.12, 36%).\n\nSIMPLIFIED to reach 50% (the first version was 42%): 254 x 170 mm (10 x 6.7 in; the concept looks ~12 x 8), 0.3 mm frame and writing lines, 9.5 mm heading in the FONTS humanist sans. DRY-ERASE is a customer step, not ours: the card gives the sealing recipe (2 thin coats of clear water-based polyurethane or a dry-erase clear coat, 24 h cure). The board ships raw. A bought maple sign blank could replace the cut (saves ~$5 of cutting) if a supplier is found.\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Cut + engrave the board, pack with dots + card | Fabricator (e.g. Pololu) | One maple 3.2 sheet type, no finishing |\n| Felt dots, printed card | Hardware supplier | Pre-counted bags to the fabricator |\n| Per-order HEADING / NAME: edit, run `python run_kits.py back-to-school-sign`, send the SVG | Andrew (~3 min) | A web order form that writes them removes it; grade-only stock SVGs (no name) remove it for un-named orders |\n| Optional dry-erase sealing, writing, photo | Customer | Recipe on the card |\n"


@product
def back_to_school_sign(heading=HEADING, name=NAME, n_lines=N_LINES):
    board = Part("board", MAT, G.rrect(BW, BH, BR), engrave=engrave(heading, name, n_lines),
                 poses=[upright(-BW / 2, t3 / 2, 0.0)],
                 note="The whole product: maple 3.2 board; heading, frame and writing lines engraved on the top "
                      "(front) face. Raw maple - any sealing is the customer's (recipe on the card).")
    comps = [Component("felt_dot", "cyl", (4.0, 1.0), "rubber",
                       [Pose((x, t3 / 2 + 0.5, BH - 20.0), (90, 0, 0)) for x in (-BW / 2 + 25, BW / 2 - 25)])]
    text = f"{heading} — {name}"
    summary = (f"First-day-of-school sign, {BW:.0f} x {BH:.0f} x {t3:.1f} mm ({BW / 25.4:.1f} x {BH / 25.4:.1f} in): "
               f"one maple board engraved \"{text}\" with a frame and {n_lines} blank writing lines, to write on and "
               "prop up for the first-day photo.")
    prod = Product(
        SLUG, "First Day of School Sign", 49, "kids", summary, [board], components=comps,
        camera="front_3q", lean=12.0, priority=1,
        hardware=["2 x clear felt / bumper dots 8 mm (stop it marking the wall when leaned)",
                  "Printed card: what to write, and the optional dry-erase sealing recipe"],
        assembly=[
            "Write on the lines with a paint pen or chalk marker (favourite subject, teacher, what I want to be...). "
            "Paint pen is permanent on raw maple.",
            "Optional, to reuse it every year with dry-erase markers: brush 2 thin coats of clear water-based "
            "polyurethane (or a dry-erase clear coat) on the front, letting each dry, and cure 24 hours. This is a "
            "customer step; the board ships raw.",
            "Stick the two felt dots on the back near the top and lean it against a wall or the front door for "
            "the photo.",
        ],
        sample_text=text,
        personalization="HEADING (default FIRST DAY OF 3RD GRADE; e.g. LAST DAY OF KINDERGARTEN), NAME (default "
                        "MIA; the heading line shrinks to fit, ~32 characters in all) and N_LINES (1-6 writing "
                        "lines, default 4).",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._max_mm = BW
    return prod
