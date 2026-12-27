"""B2B kit (round 12, #132): walnut café menu board with slide-in maple price strips.

Concept: 09_Ideabook/concepts/round12/132-menu-board.png (round12/PROMPT.md concept 132):
"TODAY'S BREW" with ESPRESSO $3.00, AMERICANO $4.00, LATTE $5.00 (sample items from the concept image).

457 x 305 mm (18 x 12 in, fits one 12 x 20 in sheet), three glued layers:
  face    walnut 3.2: title and item names engraved on the top (front) face; one window per price.
  spacer  walnut 3.2: the gaps are the price-strip channels, open at the RIGHT edge; two pockets for the
          keyhole screw heads.
  back    hardboard 3 mm (hidden, dark edge): two keyhole slots for hidden wall screws.
  strips  maple 3.2, one per item, price engraved; slide in from the right edge, under the face's right
          margin, and show through the window. A price change = slide out, slide in a new strip.
Items are a parameter: ITEMS = [(name, price), ...], 1-5 rows; the rows re-space to fit.
Price-strip refills (recurring): `python kit_menu_board.py --strips "$3.25" "$4.50"` writes strip files.

World: board hanging on the wall plane y = 3 layers, front toward -Y, bottom edge at z = 0, mm.
"""
import os
import sys

from shapely.ops import unary_union

import geom as G
import r12_corp as R
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "menu-board"
TITLE = "TODAY'S BREW"
ITEMS = [("ESPRESSO", "$3.00"), ("AMERICANO", "$4.00"), ("LATTE", "$5.00")]
MAT_FACE = MAT_SPACER = "walnut_3"
MAT_BACK = "hardboard_3"
MAT_STRIP = "maple_3"
tf, ts, tb = T(MAT_FACE), T(MAT_SPACER), T(MAT_BACK)

W, H = 457.2, 304.8
TITLE_CAP, ITEM_CAP, PRICE_CAP = 22.0, 11.0, 11.0
X_TEXT = 36.0
ROWS_TOP, ROWS_BOT = 222.0, 22.0       # band the item rows share
STRIP_X0, STRIP_L, STRIP_H = 280.0, 150.0, 44.0
HIDE_X, LIP_Y = 19.0, 6.0
CH_H = STRIP_H + 1.0
KEY_X, KEY_Z = 70.0, H - 48.0          # keyhole centres (x from each side)
HW_COST = 2 * 0.15 + 0.30              # ESTIMATE: 2 pan-head screws + anchors, removable putty
STRIP_MAILER = 1.00
TIERS = [(1, 329), (5, 279), (10, 259), (25, 249), (50, 239)]
STRIP_TIERS = [(1, 59), (5, 19), (10, 15), (25, 13), (50, 12)]


def rows(n):
    pitch = (ROWS_TOP - ROWS_BOT) / n
    return [ROWS_TOP - pitch * (i + 0.5) for i in range(n)]       # row centre lines, top first


def window(zc):
    return G.rrect(STRIP_L - 2 * HIDE_X, STRIP_H - 2 * LIP_Y, 1.5, STRIP_X0 + HIDE_X, zc - STRIP_H / 2 + LIP_Y)


def channel(zc):
    return G.rect(W - STRIP_X0 + 5.0, CH_H, STRIP_X0, zc - CH_H / 2)


def keyholes():
    out = []
    for x in (KEY_X, W - KEY_X):
        out += [G.circle(x, KEY_Z, 4.6, 24), G.rect(4.6, 13.0, x - 2.3, KEY_Z), G.circle(x, KEY_Z + 13.0, 2.3, 16)]
    return unary_union(out)


def pockets():
    return unary_union([G.rrect(16.0, 32.0, 6.0, x - 8.0, KEY_Z - 10.0) for x in (KEY_X, W - KEY_X)])


def face_engrave(title, items):
    out = [R.fit_text(title, R.FONT_HEAD, TITLE_CAP, W / 2, H - 58.0, W - 60, 1.0)[0]]
    for (name, _), zc in zip(items, rows(len(items))):
        out.append(G.text(name, R.FONT_HEAD, ITEM_CAP, X_TEXT, zc - ITEM_CAP / 2, "left", 0.6,
                          max_w=STRIP_X0 + HIDE_X - X_TEXT - 14))
    return unary_union(out)


def strip_shape():
    return G.rect(STRIP_L, STRIP_H)


def strip_engrave(price):
    g, f = R.fit_text(price, R.FONT_BODY, PRICE_CAP, STRIP_L / 2, STRIP_H / 2 - PRICE_CAP / 2,
                      STRIP_L - 2 * HIDE_X - 12, 0.6)
    return g, f


def build(title=TITLE, items=ITEMS):
    if not 1 <= len(items) <= 5:
        raise ValueError("ITEMS: 1 to 5 rows")
    zs = rows(len(items))
    board = G.rect(W, H)
    face = board.difference(unary_union([window(z) for z in zs]))
    spacer = board.difference(unary_union([channel(z) for z in zs] + [pockets()]))
    back = board.difference(keyholes())
    xl = -W / 2
    yw = tf + ts + tb
    parts = [
        Part("face", MAT_FACE, face, engrave=face_engrave(title, items), poses=[upright(xl, tf, 0.0)],
             note="Walnut 3.2 face: title and item names engraved on the top (front) face; one window per price."),
        Part("spacer", MAT_SPACER, spacer, poses=[upright(xl, tf + ts, 0.0)],
             note="Walnut 3.2 spacer: the gaps are the price-strip channels (open at the right edge) and the two "
                  "keyhole screw-head pockets."),
        Part("back", MAT_BACK, back, poses=[upright(xl, yw, 0.0)],
             note="Hardboard (MDF) 3 mm back (hidden): two keyhole slots for the wall screws."),
    ]
    for i, ((name, price), zc) in enumerate(zip(items, zs)):
        parts.append(Part(f"strip_{i + 1}", MAT_STRIP, strip_shape(), engrave=strip_engrave(price)[0],
                          poses=[upright(xl + STRIP_X0, tf + ts, zc - STRIP_H / 2)],
                          note=f"Maple 3.2 price strip '{price}' ({name}), engraved on the top (front) face."))
    return parts


NOTES_HEAD = """B2B kit for cafés, bakeries and taprooms (multi-site chains order several). Prices are guesses (custom engraved hardwood menu boards ~$150-400).

Items are parameters (`ITEMS`, 1-5 rows; the rows re-space). The concept prompt gives only "TODAY'S BREW" and "items"; the three items and prices here are the concept image's sample (ESPRESSO $3.00, AMERICANO $4.00, LATTE $5.00).

Engraving: title 22 mm caps, item names 11 mm caps (bold sans), prices 11 mm caps (sans) on maple.

Slide-in strips: maple 3.2 strips in walnut 3.2 channels - same nominal stock, so **test-fit first**; if a strip binds, cut the spacer from the thickest walnut 3.2 sheet or 4 mm stock. The back is 3 mm hardboard (hidden, ~$11 cheaper than walnut); its edge reads as a dark 3 mm line, close to the walnut.

Hidden mounting: two keyhole slots in the back with screw-head pockets in the spacer, so no screws show (as in the concept).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut and engrave face, spacer, back, strips; pack flat | Fabricator (e.g. Pololu) | Three sheet types (walnut 3.2, hardboard 3, maple 3.2). No finishing |
| Screws, anchors, putty | Hardware supplier, drop-shipped to the fabricator | |
| Menu text -> files | Andrew | Edit `ITEMS` and re-run `python run_kits.py menu-board`; a web form for title + items would remove it |
| Price-change strips (recurring) | Fabricator cuts, engraves, mails | `python kit_menu_board.py --strips "$3.25" "$4.50"`; batch refills to spread the $25 minimum |
| Glue the 3 layers, hang, slide strips in | Customer (30 min + glue time) | |
"""


@product
def menu_board():
    parts = build()
    names = ", ".join(f"{n} {p}" for n, p in ITEMS)
    prod = Product(
        SLUG, "Café Menu Board", TIERS[0][1], "corporate",
        f"Menu board, {W:.0f} x {H:.0f} x {tf + ts + tb:.1f} mm (18 x 12 in): three-layer walnut board engraved "
        f"\"{TITLE}\" with {len(ITEMS)} items ({names}) and slide-in maple price strips.",
        parts, camera="wall", stand="wall", priority=1,
        hardware=["2 x #8 pan-head screws 1-1/4 in + 2 wall anchors", "1 x pack removable putty",
                  "Wood glue (customer's own, ~20 ml)"],
        assembly=[
            "Lay the face engraved side down. Spread wood glue thinly on its back, keeping glue 5 mm away from the "
            "windows.",
            "Lay the spacer on it, edges flush, with its open channels on the same side as the windows (right "
            "when the board faces you). Keep glue out of the channels.",
            "Glue the hardboard back on top, keyhole slots at the top. Press flat under books for 1 hour.",
            "Drive two screws into the wall 317 mm apart, level, leaving the heads 4 mm proud. Hang the board on "
            "the keyholes and slide it down.",
            "Slide each price strip into its channel from the right edge, engraved side out, until it stops. A pea "
            "of putty at the right end keeps it from walking.",
        ],
        sample_text=f"{TITLE} / {names}",
        personalization="TITLE (up to ~14 characters), ITEMS: 1-5 rows of (name up to ~11 characters, price up to "
                        "~7 characters).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = W
    notes, _ = R.cost_notes(prod, TIERS, box=7.0, unit="board", hw_note="(screws, anchors, putty) ",
                            box_note="kit box + printed card $7.00 (over 450 mm)")
    sp = strip_product("$4.25")
    snotes, _ = R.cost_notes(sp, STRIP_TIERS, box=STRIP_MAILER, unit="strip",
                             box_note=f"rigid mailer ${STRIP_MAILER:.2f}")
    prod.process_notes = (NOTES_HEAD + "\n" + notes + "\n### Price-strip refills (recurring)\n\n"
                          + snotes.split("\n", 2)[2] + "\n" + TOUCH)
    return prod


def strip_product(price):
    eng, fit = strip_engrave(price)
    pr = Product(SLUG + "-strip", "Menu Board Price Strip", STRIP_TIERS[1][1], "corporate", "price strip",
                 [Part("strip", MAT_STRIP, strip_shape(), engrave=eng)])
    pr._hw_cost = 0.0
    pr._text_fit = fit
    return pr


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Menu board price-strip refills: one strip file per price")
    ap.add_argument("--strips", nargs="+", required=True, help='prices, e.g. "$3.25" "$4.50"')
    ap.add_argument("--name", default="refill", help="batch folder name")
    a = ap.parse_args()
    out = os.path.join(R.PROD_DIR, SLUG, "batch", a.name)
    os.makedirs(out, exist_ok=True)
    for i, p in enumerate(a.strips, 1):
        sp = strip_product(p)
        R.write_part_files(sp.parts[0], out, f"{i:03d}_{R.tag(p)}__strip", f"Menu board price strip {p} - maple 3.2")
        print(("OK   " if sp._text_fit >= 0.85 else "CHECK") + f" strip {p}")
    print("->", out)
    sys.exit(0)
