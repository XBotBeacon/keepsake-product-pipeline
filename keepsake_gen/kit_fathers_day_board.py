"""Profit kit (round 10, #91): bought walnut cutting board engraved "DAD'S GRILL" with grill rules.

Concept: 09_Ideabook/concepts/round10/91-fathers-day-bbq-board.png (round10/PROMPT.md concept 91).

NO laser-cut parts. The board is the catalog's BOUGHT 14 x 10 x 3/4 in walnut cutting-board blank
(`walnut_board_19`, MakerFlo, verified $19.96). The fabricator engraves the top face only: a bold
kettle grill with smoke (traced Codex drawing), the TITLE line with its dash, "RULES:" and the numbered rules.

Parameters: TITLE and RULES (1-3 short rules, numbered automatically).
World: board lying flat on a counter, centred on the origin, bottom at z = 0, mm.
"""
import math

from shapely.geometry import Point
from shapely.ops import unary_union

import geom as G
import r10_art as A
from model import Component, Part, Pose, Product
from products import product

SLUG = "fathers-day-board"
TITLE = "DAD'S GRILL"
RULES = ["DAD IS ALWAYS RIGHT"]
FONT = "serif_bold"
BL, BW, BT = 355.6, 254.0, 19.0          # 14 x 10 x 3/4 in
HW_COST = 1.00   # ESTIMATE: 1 oz food-safe board oil sachet $0.70, care card $0.30
LW = 0.5


def grill(cx, ground, h=104.0, w=LW):
    """Kettle grill on three legs with a wheel and rising smoke; total height ~h (without smoke)."""
    R = h * 0.29
    cy = ground + h - R * 1.25
    out = []
    lid = [(cx + R * math.cos(math.radians(a)), cy + 2.0 + R * 0.92 * math.sin(math.radians(a))) for a in range(0, 181, 4)]
    bowl = [(cx + R * 0.97 * math.cos(math.radians(a)), cy - 1.0 + R * 0.86 * math.sin(math.radians(a)))
            for a in range(180, 361, 4)]
    out += [A.ln(lid, w * 1.3), A.ln(bowl, w * 1.3)]
    out.append(A.outline(G.rrect(2 * R + 6, 4.0, 1.8, cx - R - 3, cy - 1.0), w))          # lid rim band
    out.append(A.outline(G.rrect(R * 0.7, 4.5, 2.0, cx - R * 0.35, cy + 2.0 + R * 0.92 + 4.0), w))  # handle
    for dx in (-R * 0.22, R * 0.22):
        out.append(A.ln([(cx + dx, cy + 2.0 + R * 0.92), (cx + dx, cy + 2.0 + R * 0.92 + 4.0)], w))
    out.append(A.outline(G.ellipse(cx + R * 0.45, cy + R * 0.62, 3.2, 1.6, angle=-30), w))     # lid vent
    for k in range(3):                                                                    # shading arcs
        rr = R * (0.72 - 0.12 * k)
        arc = [(cx + rr * math.cos(math.radians(a)), cy - 1.0 + rr * 0.8 * math.sin(math.radians(a)))
               for a in range(292, 341, 4)]
        out.append(A.ln(arc, w * 0.8))
        arc2 = [(cx + rr * math.cos(math.radians(a)), cy + 2.0 + rr * 0.85 * math.sin(math.radians(a)))
                for a in range(22, 61, 4)]
        out.append(A.ln(arc2, w * 0.8))
    by = cy - 1.0 - R * 0.86
    legs = [((cx - R * 0.55, by + 3), (cx - R * 0.78, ground + 7)), ((cx + R * 0.55, by + 3), (cx + R * 0.82, ground)),
            ((cx + R * 0.05, by), (cx + R * 0.1, ground + 9))]
    for a, b in legs:
        out.append(A.ln([a, b], w * 1.6))
    ry = ground + (by - ground) * 0.38                                                    # lower rack
    out.append(A.ln([(cx - R * 0.72, ry), (cx + R * 0.74, ry)], w))
    out.append(A.ln([(cx - R * 0.70, ry - 3), (cx + R * 0.72, ry - 3)], w))
    wx, wy = cx - R * 0.80, ground + 7                                                     # wheel
    out += [A.outline(Point(wx, wy).buffer(7.0, quad_segs=16), w * 1.3),
            A.outline(Point(wx, wy).buffer(2.0, quad_segs=8), w)]
    out.append(A.ln([(cx - R * 1.2, ground - 1), (cx + R * 1.2, ground - 1)], w * 0.8))       # ground line
    top = cy + 2.0 + R * 0.92 + 12.0
    for dx in (-8.0, 0.0, 8.0):                                                            # smoke
        pts = [(cx + dx + 2.5 * math.sin(i / 20 * 2.4 * math.pi), top + i * 1.25) for i in range(21)]
        out.append(A.ln(pts, w * 1.1))
    return unary_union(out)


GRILL_H = 84.0          # traced grill height incl. smoke (mm)
GRILL_GROUND = 128.0    # grill ground line, above the board's bottom edge
TITLE_CAP, RULE_CAP = 13.0, 8.0


def engrave(title=TITLE, rules=RULES):
    """Audit FIX 2026-10-30 (AUDIT_3 #91): the title collided with the grill's legs and wheel, and the grill was
    a thin outline. Now the grill is a bold traced drawing (art/fathers-day-board/grill.png, solid shading like
    the concept) standing on its own ground line, and the text block sits below it with a clear gap (checked)."""
    from trace_art import art
    if not 1 <= len(rules) <= 3:
        raise ValueError("RULES needs 1-3 lines")
    cx = BL / 2
    gr = art("fathers-day-board/grill", height=GRILL_H, cx=cx, cy=GRILL_GROUND + GRILL_H / 2).buffer(0)
    out = []
    y = 88.0
    out.append(G.text(title + " —", FONT, TITLE_CAP, cx, y, "center", 0.8, max_w=BL - 70))
    y -= 21.0
    out.append(G.text("RULES:", FONT, RULE_CAP, cx, y, "center", 0.6))
    y -= 15.5
    for i, r in enumerate(rules):
        out.append(G.text(f"{i + 1}. {r}", FONT, RULE_CAP, cx, y, "center", 0.6, max_w=BL - 70))
        y -= 13.5
    txt = unary_union(out)
    gap = txt.distance(gr)
    if gap < 18.0:
        raise ValueError(f"text block is only {gap:.1f} mm from the grill (need >= 18 mm)")
    if txt.bounds[1] < 14.0:
        raise ValueError("too many rules: the text runs off the bottom of the board")
    return unary_union([gr, txt])


NOTES = "Profit-designed round 10 kit. Price $89 is a guess (engraved walnut cutting boards retail ~$55-95). At $69 it would be 43%: the board alone is $20, so the engraving budget is tight.\n\nCost (ESTIMATE, COSTING.md method and rates, batch of 10): board blank $19.96 (verified) + engraving $16.21 + oil sachet + card $1.00 + box $4 + card fee $2.88 = $44.05 per kit, **50.5% margin at $89** (was $79 / 50.5%).\n\nAUDIT FIX 2026-10-30 (AUDIT_3 #91): the title no longer collides with the grill. The grill stands on its own ground line with a checked gap of at least 18 mm above the text block, and the text is larger (13 mm title). The grill is now a bold, solid-shaded traced drawing (art/fathers-day-board/grill.png) like the concept. The bolder art adds engraving area, so the price rose $79 -> $89 (the board is a fixed bought blank).\n\nVendor split: no Pololu or Ponoko sheet parts. The walnut board is the MakerFlo blank (verified), engraved by Pololu or a trophy shop; oil sachets from the hardware supplier.\n\nThe grill is a bold traced drawing (art/fathers-day-board/grill.png). The concept board is larger (~18 x 12 in); this uses the catalog's verified 14 x 10 in MakerFlo blank. Each extra rule line adds ~$2.\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Boards | MakerFlo (case of 10) | Ship to the engraver |\n| Engrave, add oil sachet + card, ship | Fabricator or trophy shop | Teelaunch can drop-ship engraved boards too (see cost_model.xlsx), at a lower margin |\n| Per-order personalisation into the SVG | Andrew | A web order form that fills the parameters and re-runs `python run_kits.py fathers-day-board` removes it |\n"


@product
def fathers_day_board(title=TITLE, rules=None):
    rules = rules or RULES
    board = Part("walnut_board", "walnut_board_19", G.rrect(BL, BW, 10.0), engrave=engrave(title, rules), cut=False,
                 poses=[Pose((-BL / 2, -BW / 2, 0.0))],
                 note="BOUGHT 14 x 10 x 3/4 in walnut cutting board; engrave the top face only (green outline = "
                      "the board, for alignment). Engrave the side that has no juice groove, if the blank has one.")
    comps = [Component("rubber_foot", "cyl", (6.0, 0.01), "rubber",
                       [Pose((x, y, 0.0)) for x in (-BL / 2 + 25, BL / 2 - 25) for y in (-BW / 2 + 25, BW / 2 - 25)])]
    summary = (f"Father's Day cutting board, {BL:.0f} x {BW:.0f} x {BT:.0f} mm (14 x 10 x 3/4 in): a bought walnut "
               f"board engraved with a bold kettle grill, \"{title} —\", \"RULES:\" and "
               + "; ".join(f"\"{i + 1}. {r}\"" for i, r in enumerate(rules)) + ".")
    prod = Product(
        SLUG, "Father's Day Grill Board", 89, "gift", summary, [board], components=comps,
        camera="top_3q", priority=1,
        hardware=["1 x walnut cutting board 14 x 10 x 3/4 in (catalog blank `walnut_board_19`, MakerFlo case of 10)",
                  "1 x food-safe board oil sachet (1 oz) and a care card"],
        assembly=["Nothing to assemble. Wash by hand before first use and wipe on the board oil; never put it in "
                  "the dishwasher. Use the plain side for cutting so the engraving stays crisp."],
        sample_text=f"{title} — / RULES: / " + " / ".join(f"{i + 1}. {r}" for i, r in enumerate(rules)),
        personalization="TITLE (e.g. DAD'S GRILL, PAPA'S BBQ; up to ~14 characters) and RULES: 1-3 rules, up to "
                        "~26 characters each (numbered automatically).",
        process_notes=NOTES,
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"walnut_board_19": 19.96}
    prod._max_mm = BL
    return prod
