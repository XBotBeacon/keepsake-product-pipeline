"""Round-9 profit kit 78: heirloom recipe cutting board ("GRANDMA ROSA'S TAMALES").

Concept: 09_Ideabook/concepts/round9/78-recipe-board.png (round9/PROMPT.md concept 78).

No laser cutting at all: the product is a BOUGHT solid hard-maple paddle cutting board (handle with a
hang hole), engraved on its front face with a handwritten-style recipe. The outline in the files is the
blank's reference outline (green, do not cut) for aligning the engraving.

Personalisation: RECIPE below (title, ingredient lines, method paragraph), or call build(recipe=...).
Lines are wrapped automatically to the engraving width.

Profit lever: engraving is billed by each text block's bounding box (COSTING.md, $1/sq in), so the text
is set as separate short lines (ingredient lines are short) with gaps between them, and the recipe is
kept to about 16 lines. A longer recipe costs about $1.70 per extra full-width line.
"""
import geom as G
import model
from builders import upright
from model import Part, Product
from products import product
from shapely.ops import unary_union

SLUG = "recipe-board"

# ------------------------------------------------------------------ personalisation
RECIPE = {
    "title": "GRANDMA ROSA'S TAMALES",
    "ingredients": [
        "4 cups masa harina",
        "1 1/3 cups lard, whipped",
        "3 cups warm chicken broth",
        "2 tsp baking powder",
        "1 1/2 tsp salt",
        "3 lb pork shoulder, simmered",
        "2 cups red chile sauce",
        "30 corn husks, soaked",
    ],
    "method": ("Soak the husks in hot water for an hour. Beat the lard until fluffy, then beat in the masa, "
               "broth, baking powder and salt until a little floats in water. Spread a thin layer on each "
               "husk, add pork in chile, fold the sides and the tail. Stand upright and steam 1 1/2 hours, "
               "until the masa pulls away clean. Made with love, always."),
}
FONT_TITLE, FONT_BODY = "script_bold", "script"   # typed fallback only (see HANDWRITING)
# audit FIX 2026-10-30 (AUDIT_3 #78): the customer's own HANDWRITING SCAN is now the default. A scan is cleaned to
# black-on-white (same steps as art/recipe-board/PROMPT.md), traced with trace_art.py, and engraved as-is. The
# sample here (art/recipe-board/handwriting.png) is a Codex-drawn stand-in for a scanned card. Set
# HANDWRITING = None to fall back to typed text through geom.FONTS (no Segoe Script file is used directly; the
# FONTS 'script' keys must point at an open-licence handwriting font before typed boards are sold).
HANDWRITING = "recipe-board/handwriting"

# ------------------------------------------------------------------ the bought blank (mm)
model.MATERIALS.setdefault("maple_paddle_board", dict(
    t=19.0, label='Hard maple paddle cutting board with handle and hang hole, about 15 x 8 x 3/4 in '
                  '(bought blank, engraved only; e.g. wholesale engraving-blank case)',
    render="maple", laser=False))
BW, BODY_H, R_BODY = 205.0, 270.0, 22.0       # board body (16 x 8 in overall with the longer handle)
HW_, HL, HR = 80.0, 136.0, 32.0              # handle width / length / tip radius (audit: was 96 mm, stubby)
HOLE_R, HOLE_FROM_TOP = 10.0, 24.0
BLANK_T = 19.0
BLANK_COST = 14.0                              # ESTIMATE: maple paddle board blank, case price
TEXT_W = 148.0                                 # engraving width
SCAN_TOP = 14.0                                # gap from the body top to the handwriting
TITLE_CAP, BODY_CAP = 7.6, 4.6
BODY_PITCH = 12.2                              # > glyph height + 4 mm: each line is its own engrave block
HW_COST = 0.0


def blank_outline():
    body = G.rrect(BW, BODY_H, R_BODY)
    neck = G.rrect(HW_, HL + 20, 12.0, (BW - HW_) / 2, BODY_H - 20)
    tip = G.circle(BW / 2, BODY_H + HL - HR, HR, 64).intersection(G.rect(BW, HR + 2, 0, BODY_H + HL - HR))
    fillet = G.rect(HW_ + 40, 30, (BW - HW_ - 40) / 2, BODY_H - 15).difference(
        G.circle((BW - HW_) / 2 - 20, BODY_H + 15, 20).union(G.circle((BW + HW_) / 2 + 20, BODY_H + 15, 20)))
    fillet = fillet.intersection(G.rect(HW_ + 40, 15, (BW - HW_ - 40) / 2, BODY_H))
    shape = unary_union([body, neck, tip, fillet]).buffer(1.0).buffer(-1.0)
    hole = G.circle(BW / 2, BODY_H + HL - HOLE_FROM_TOP, HOLE_R, 48)
    return shape.difference(hole)


def wrap(s, font, cap, width):
    words, lines, cur = s.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if cur and G.text_width(trial, font, cap) > width:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def build_scan(name=HANDWRITING):
    from trace_art import art
    g = art(name, width=TEXT_W, cx=BW / 2, cy=0.0).buffer(0)
    x0, y0, x1, y1 = g.bounds
    if y1 - y0 > BODY_H - SCAN_TOP - 14.0:            # very long card: fit the height instead
        g = art(name, height=BODY_H - SCAN_TOP - 14.0, cx=BW / 2, cy=0.0).buffer(0)
        x0, y0, x1, y1 = g.bounds
    from shapely import affinity
    g = affinity.translate(g, 0.0, BODY_H - SCAN_TOP - y1)
    return dict(blank=blank_outline(), eng=G.drop_small_holes(g, 0.2))


def build(recipe=RECIPE, handwriting=HANDWRITING):
    if handwriting:
        return build_scan(handwriting)
    x0 = (BW - TEXT_W) / 2
    y = BODY_H - 30.0
    out = [G.text(recipe["title"], FONT_TITLE, TITLE_CAP, BW / 2, y, "center", 0.4, max_w=TEXT_W)]
    out.append(G.line_rect(x0 + 4, y - 6.5, x0 + TEXT_W - 4, y - 6.5, 0.45))       # rule under the title
    y -= 6.5 + 4.0 + BODY_CAP + 6.0
    for ing in recipe["ingredients"]:
        out.append(G.text("- " + ing, FONT_BODY, BODY_CAP, x0 + 4, y, "left", 0.0, max_w=TEXT_W - 4))
        y -= BODY_PITCH
    y -= 3.0
    for ln in wrap(recipe["method"], FONT_BODY, BODY_CAP, TEXT_W):
        out.append(G.text(ln, FONT_BODY, BODY_CAP, x0, y, "left"))
        y -= BODY_PITCH
    if y < 18.0:
        raise ValueError(f"recipe too long for the board (ends {y:.0f} mm from the bottom; shorten it)")
    # the script font's outlines come in very finely sampled (~500k points); a 0.01 mm simplify keeps the
    # shapes identical to the eye and makes the files and the 3D boolean manageable
    eng = unary_union(out).buffer(0).simplify(0.01, preserve_topology=True).buffer(0)
    return dict(blank=blank_outline(), eng=eng)


@product
def recipe_board():
    g = build()
    parts = [
        Part("maple_board_blank", "maple_paddle_board", g["blank"], engrave=g["eng"], thickness=BLANK_T,
             cut=False, poses=[upright(-BW / 2, 0.0, 0.0)],
             note="BOUGHT maple paddle board; engrave the recipe on the top (front) face. Outline = reference "
                  "only, not cut."),
    ]
    total_h = BODY_H + HL
    summary = (f"Heirloom recipe cutting board, {BW:.0f} x {total_h:.0f} x {BLANK_T:.0f} mm (about 8 x 16 in): "
               f"a bought solid maple paddle board engraved with a family recipe in the customer's own handwriting "
               f"(scan), here \"{RECIPE['title']}\".")
    prod = Product(
        SLUG, "Heirloom Recipe Cutting Board", 112, "kitchen", summary, parts,
        camera="front_3q", stand="table", lean=10.0, priority=1,
        hardware=["None. The board ships pre-oiled from the blank supplier (food-safe mineral oil)."],
        assembly=[
            "Unwrap the board and wipe it with a dry cloth.",
            "Display it leaning on the counter or hang it from the handle hole. The engraved side is for show: "
            "cut on the plain back.",
            "Care: hand-wash, dry standing up, never soak or put it in the dishwasher. Rub in food-safe mineral "
            "oil once a month.",
        ],
        sample_text=f"{RECIPE['title']} / " + "; ".join(RECIPE["ingredients"]),
        personalization="DEFAULT: the customer's own handwritten recipe card (photo or scan), cleaned to black "
                        "ink and engraved full width (about 6-1/2 x 9 in). Option: typed recipe (title, up to 8 "
                        "ingredient lines and a short method).",
        process_notes=(
            "Price $112 is a guess (engraved heirloom recipe boards retail about $50-95). Nothing is laser-cut: "
            f"the product is a bought maple paddle board (ESTIMATE ${BLANK_COST:.0f}, case price) with one engraved "
            "text area. Engraving is the cost driver (COSTING.md bills each text block's bounding box), so the "
            "handwriting is kept to a 148 mm wide block (a long card is scaled to fit the board).\n\n"
            "Cost ESTIMATE (COSTING.md method, batch of 10): maple board blank $14 (guess) + engraving $32.70 (handwriting block 148 x 214 mm) + kit box $4 + card fee $3.55 = $54.25 per unit; at $112 that is a 51.6% margin (was $89 / 57% with small typed text).\n\nAUDIT FIX 2026-10-30 (AUDIT_3 #78): the customer's own handwriting scan is now the DEFAULT (traced to vector, engraved full width; demo = art/recipe-board/handwriting.png). No Segoe Script file is used any more: the typed fallback goes through geom.FONTS and needs an open-licence script font before it is sold. The handle is 40 mm longer (136 mm) so it reads as a proper paddle. Price rose $89 -> $112 because the full handwritten area is the product and engraving is billed by area; there is nothing to cut on a bought blank.\n\nVendor split: no Pololu or Ponoko laser parts. The solid hard-maple paddle board is a bought food-safe blank (a cutting board must be solid hardwood, so the maple-to-birch-ply rule does not apply); it is engraved by Pololu or a trophy shop. Blank supplier still to be quoted: a ~16 x 8 x 3/4 in maple paddle board with a hang hole (wholesale engraving-blank stock; teelaunch maple board is the drop-ship fallback).\n\n## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
            "| Supply the maple paddle board blanks (case) | Blank supplier, shipped to the engraver |\n"
            "| Engrave the recipe, pack in a board sleeve + box | Fabricator / trophy shop (e.g. Pololu or "
            "Abbott Trophies) |\n"
            "| Per-order recipe text: paste into RECIPE, run the generator, send the SVG | Andrew (about 5 min "
            "per order) |\n"
            "| Display / use | Customer |\n\n"
            "Still needs Andrew's hands: the per-order recipe edit. Remove it with a web form that fills RECIPE "
            "and runs `python run_kits.py recipe-board`, or hand the whole product to a print-on-demand "
            "engraver (e.g. teelaunch maple board, see costing.py DROPSHIP) that takes the SVG through an app. "
            "No finishing by us: the blank arrives oiled."),
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"maple_paddle_board": BLANK_COST}
    return prod
