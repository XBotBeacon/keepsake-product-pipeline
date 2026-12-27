"""Niche kit (2026-12, niche list #5 teachers): layered apple desk name sign.

Concept: 09_Ideabook/image_queue/out/concept/teacher-layered-apple-name-sign/main.png (+ in-use.png).

Four laser parts, one stacked layer, no fasteners:
  board  Birch 3 mm. A long board with rounded right corners; its left end follows the apple with a ~3.5 mm
         birch rim, plus the stem (engraved solid dark, like the concept's brown stem) and a 2.5 mm rim behind
         the leaf. "Mrs. Lopez" / "Grade 2" engraved large on the front. Two tabs under the bottom edge.
  foot   Birch 3 mm, a flat board the full length of the sign with two slots; the board's tabs drop through
         the slots and stand on the desk.
  apple  Red cast acrylic 3 mm (Ponoko stock colour), glued by the customer onto the board's apple rim.
  leaf   Green cast acrylic 3 mm (Ponoko stock colour), glued onto the board's leaf rim.
Art: apple body, leaf and stem traced from Codex drawings (art/teacher-layered-apple-name-sign/, prompt in
PROMPT.md, log codex_teacher-layered-apple-name-sign.log).

World: board centred on x = 0, front toward -Y, standing on the desk (z = 0), mm.
"""
import os
import sys

from shapely import affinity
from shapely.ops import unary_union

import costing
import geom as G
import model
import r13_home as H
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product
from trace_art import ART_DIR, art

SLUG = "teacher-layered-apple-name-sign"
NAME, GRADE = "Mrs. Lopez", "Grade 2"

model.MATERIALS.setdefault("acrylic_red_3", dict(
    t=3.0, label='Cast acrylic, red 3 mm (Ponoko stock colour)', render="burgundy_photo", laser=True))
model.MATERIALS.setdefault("acrylic_green_3", dict(
    t=3.0, label='Cast acrylic, green 3 mm (Ponoko stock colour)', render="forest_photo", laser=True))
# costing.py has no coloured-acrylic rate yet: COSTING.md maps coloured cast acrylic 3 mm to $6/sq ft, $0.15/in
for _m in ("acrylic_red_3", "acrylic_green_3"):
    costing.RATES.setdefault(_m, ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm)",
                                  "https://www.ponoko.com/laser-cutting/acrylic"))

MB, MF, MA, ML = "birch_3", "birch_3", "acrylic_red_3", "acrylic_green_3"
TB, TF, TA = T(MB), T(MF), T(MA)
FONT = "clean_bold"                  # Outfit SemiBold (OFL, bundled): closest to the concept's rounded bold sans

W, HB = 276.0, 90.0                  # board: overall length (apple rim to right end), height of the main body
R_CORNER = 9.0
APPLE_W = 80.0                       # red apple body width
APPLE_CX = 44.0                      # apple centre x (board coords; board's left rim edge ~0.5)
APPLE_GAP = 3.0                      # apple bottom sits this far above the foot
RIM = 3.5                            # birch rim around the apple and leaf
LEAF_H = 30.0
TAB_W, TAB_X = 16.0, (70.0, 226.0)   # tabs under the board (centres, board coords)
FL, FD = W + 6.0, 35.0               # foot length / depth
SLOT_Y = 9.0                         # slot centre in from the foot's back edge
NAME_CAP, GRADE_CAP = 18.0, 11.0
GROW = 0.20                          # embolden the font a little (concept's letters are heavy)
PRICE = 49
HW_COST = 0.35                       # ESTIMATE: glue sachet
BOX = 2.40                           # ESTIMATE: flat kraft mailer + printed card
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


# ------------------------------------------------------------------ art
def _have(name):
    return os.path.exists(os.path.join(ART_DIR, SLUG, name + ".json"))


def apple_body():
    """Apple body, bottom at y = 0, centred on x = 0."""
    if _have("apple_body"):
        g = art(f"{SLUG}/apple_body", width=APPLE_W)
    else:   # fallback: hand-built from the concept (two shoulders, soft top dip, two bottom lobes)
        g = unary_union([G.ellipse(-17, 6, 24, 34), G.ellipse(17, 6, 24, 34),
                         G.ellipse(-14, -18, 21, 22), G.ellipse(14, -18, 21, 22)]).buffer(4).buffer(-4)
        g = affinity.scale(g, APPLE_W / (g.bounds[2] - g.bounds[0]), APPLE_W / (g.bounds[2] - g.bounds[0]))
    b = g.bounds
    g = affinity.translate(g, -(b[0] + b[2]) / 2, -b[1])
    return max(G.polys(g), key=lambda p: p.area)


def leaf_shape():
    if _have("leaf"):
        g = art(f"{SLUG}/leaf", height=LEAF_H)
    else:
        g = affinity.rotate(G.ellipse(0, 0, 9.5, LEAF_H / 2, 64), -28)
    return max(G.polys(g), key=lambda p: p.area)


def stem_shape():
    if _have("stem"):
        g = art(f"{SLUG}/stem", height=24.0)
    else:
        g = affinity.rotate(G.rrect(5.5, 24, 2.5, -2.75, -12), 18)
    return max(G.polys(g), key=lambda p: p.area)


def layout():
    """Board-local placement (x along the board, y up, y = 0 at the board's tab bottoms)."""
    y0 = TF                                                   # board body bottom (top of the foot)
    ab = affinity.translate(apple_body(), APPLE_CX, y0 + APPLE_GAP)
    top = ab.bounds[3]
    # the stem rises from the dip between the shoulders, leaning left; the leaf sits right of it
    st = stem_shape()
    sb = st.bounds
    st = affinity.translate(st, APPLE_CX - 4.0 - (sb[0] + sb[2]) / 2, top - 7.0 - sb[1])
    lf = leaf_shape()
    lb = lf.bounds
    lf = affinity.translate(lf, APPLE_CX + 5.0 - lb[0], top - 6.0 - lb[1])
    while lf.distance(ab) < 1.0:                              # same layer as the apple: keep 1 mm clear
        lf = affinity.translate(lf, 0.0, 0.5)
    return ab, st, lf


def board_shape():
    ab, st, lf = layout()
    y0 = TF
    body = G.rrect(W - APPLE_CX, HB, R_CORNER, APPLE_CX, y0)
    rim = unary_union([ab.buffer(RIM, quad_segs=12), lf.buffer(2.5, quad_segs=12), st.buffer(0.4)])
    g = unary_union([body, rim]).intersection(G.rect(W + 40, 400, -20, y0))      # nothing below the foot top
    g = g.buffer(1.5, quad_segs=8).buffer(-1.5, quad_segs=8)                       # fillet the joins
    tabs = [G.rect(TAB_W, TF + 0.5, x - TAB_W / 2, 0.0) for x in TAB_X]
    g = unary_union([g] + tabs)
    return g


def engrave_text(name=NAME, grade=GRADE):
    ab, _, _ = layout()
    x0, x1 = ab.bounds[2] + RIM + 6.0, W - 8.0
    cx = (x0 + x1) / 2
    yb1 = TF + HB * 0.50
    g1, _ = H.bold_text(name, FONT, NAME_CAP, cx, yb1, max_w=x1 - x0)
    g2, _ = H.bold_text(grade, FONT, GRADE_CAP, cx, yb1 - GRADE_CAP - 13.0, max_w=x1 - x0)
    g = unary_union([g1, g2])
    if GROW:
        g = g.buffer(GROW, join_style="round")
    w = G.text_width(name, FONT, NAME_CAP)
    return g, min(1.0, (x1 - x0) / w)


def build(name=NAME, grade=GRADE):
    ab, st, lf = layout()
    txt, fit = engrave_text(name, grade)
    stem_eng = st.intersection(board_shape().buffer(-0.4))
    yb = SLOT_Y - FD / 2                               # board back face, world y (slot centre)
    xl = -W / 2
    board = Part("board", MB, board_shape(), engrave=unary_union([txt, stem_eng]),
                 poses=[upright(xl, yb + TB / 2, 0.0)],
                 note="Birch 3 mm board: cut the outline; engrave the name, the grade and the solid stem on the top "
                      "(front) face. Two tabs drop through the foot.")
    bx0, by0 = ab.bounds[0], ab.bounds[1]
    apple = Part("apple", MA, affinity.translate(ab, -bx0, -by0),
                 poses=[upright(xl + bx0, yb + TB / 2 - TB, by0)],
                 note="Red cast acrylic 3 mm apple, cut only. Peel the film; glue onto the board's apple rim.")
    lx0, ly0 = lf.bounds[0], lf.bounds[1]
    leaf = Part("leaf", ML, affinity.translate(lf, -lx0, -ly0),
                poses=[upright(xl + lx0, yb + TB / 2 - TB, ly0)],
                note="Green cast acrylic 3 mm leaf, cut only. Peel the film; glue onto the board's leaf rim.")
    sw, sl = TB + SLOT_CLEARANCE, TAB_W + SLOT_CLEARANCE
    slots = [G.rect(sl, sw, x + (FL - W) / 2 - sl / 2, FD - SLOT_Y - sw / 2) for x in TAB_X]
    foot = Part("foot", MF, G.rrect(FL, FD, 3.0).difference(unary_union(slots)),
                poses=[flat(-FL / 2, -FD / 2 + 0.0, 0.0)],
                note="Birch 3 mm foot with two slots for the board tabs. No engraving.")
    # foot slot (foot-local y = FD - SLOT_Y) -> world y = -FD/2 + FD - SLOT_Y = FD/2 - SLOT_Y; board must match
    yb2 = FD / 2 - SLOT_Y
    board.poses = [upright(xl, yb2 + TB / 2, 0.0)]
    apple.poses = [upright(xl + bx0, yb2 - TB / 2, by0)]
    leaf.poses = [upright(xl + lx0, yb2 - TB / 2, ly0)]
    comps = []
    Hh = board_shape().bounds[3]
    summary = (f"Teacher's desk name sign, {FL:.0f} x {FD:.0f} x {Hh:.0f} mm ({FL / 25.4:.1f} x {FD / 25.4:.1f} x "
               f"{Hh / 25.4:.1f} in): a birch board engraved \"{name}\" / \"{grade}\" with a glossy red acrylic "
               "apple and green leaf layered on its left end, standing in a flat birch foot.")
    prod = Product(
        SLUG, "Layered Apple Teacher Name Sign", PRICE, "home", summary, [board, foot, apple, leaf],
        components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["Glue sachet (clear craft glue / tacky glue, ~2 ml)"],
        assembly=[
            "Peel the protective film off both sides of the red apple and the green leaf.",
            "Lay the board face up. Put a thin zig-zag of glue on the birch apple shape (keep 3 mm in from the "
            "edge so none squeezes out), press the red apple on so an even birch rim shows all round, and do the "
            "same with the green leaf on the leaf rim beside the stem. Weigh it down with a book for 1 hour.",
            "Push the board's two tabs down through the two slots in the foot until the board sits on the foot. "
            "The wide ledge of the foot goes in front. For a permanent fit, put a drop of glue in each slot first.",
        ],
        sample_text=f"{name} / {grade}",
        personalization="NAME (line 1, up to ~11 characters at full size; longer names shrink to fit) and GRADE / "
                        "ROOM / SUBJECT (line 2, up to ~10 characters).",
    )
    prod._hw_cost = HW_COST
    prod._text_fit = fit
    return prod


NOTES_HEAD = """Niche list #5 (teachers, K-12 classroom gifts; typical price US$18-45). Built from the 2026-12 concept image.

**Design.** One birch board carries the name; its left end follows the apple with a 3.5 mm birch rim (the concept's light edge round the red apple), and the stem is part of the board outline, engraved solid dark like the concept's brown stem. The red apple and the green leaf are separate 3 mm acrylic parts glued on by the customer, one layer deep. A flat birch foot with two slots holds the board upright. Text: Outfit SemiBold (`geom.FONTS["clean_bold"]`, OFL, bundled), emboldened 0.2 mm, name 18 mm caps, grade 11 mm caps (smaller than the concept's, see below).

**Profit choices.** 4 parts, 1 stacked layer, 3 mm stock throughout (one birch thickness, so one Pololu material), no finger joints, no hardware but a glue sachet. Engraving is the biggest cost (billed by each text block's bounding box at $1/sq in): the concept's ~30 mm name would add ~$4 a kit, so the name is 18 mm caps and the grade 11 mm. The foot is plain 3 mm birch (the concept's looks 6 mm; a second Pololu material would add ~$2.70 a kit). Even so, 50% at the costing.py rates needs $49, above the $29-39 target; see BUILD_NOTES.md for the cheaper options.

**Vendor split.** Birch board + foot: Pololu (birch ply, engraving). Red + green acrylic: Ponoko (Pololu has no coloured acrylic; 2 stock colours, under the 3-colour limit). To keep it to ONE shipment, the whole kit can go on the Ponoko order (Ponoko also cuts and engraves birch ply); costing uses the Pololu birch rate as a proxy.

Price is a guess. Render: `teacher_layered_apple_name_sign_blender.py` after `blender_build.py --no-render` (glossy red / green acrylic, deep engraving burn).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave the birch board, cut the foot | Fabricator (Pololu, or Ponoko with the acrylic for one shipment) | Comes off the laser finished; no sanding or finish |
| Cut the red apple and green leaf | Fabricator (Ponoko, stock 3 mm colours) | Leave the film on |
| Glue sachet | Hardware supplier, drop-shipped to the fabricator | Stock items |
| Pack flat in a kraft mailer with the printed card | Fabricator | |
| Name + grade -> board file | Andrew (per order) | Change NAME / GRADE and run `python run_kits.py teacher-layered-apple-name-sign`; an order form that writes the two lines and runs it would remove this step |
| Glue the apple and leaf, push the board into the foot | Customer (~5 min + 1 h glue) | |
"""


@product
def teacher_layered_apple_name_sign():
    prod = build()
    notes, _, _ = H.profit_notes(prod, PRICE, "niche list: teacher gifts US$18-45; personalised apple desk name "
                                 "signs sell for about $25-45", box=BOX, hw_note="(glue) ")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod
