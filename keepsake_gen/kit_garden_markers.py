"""Profit kit (round 14, #176): a set of 8 garden stakes with CUT-OUT vegetable names (TOMATO, BASIL, MINT...),
in a raised bed.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 176 (built from the text): walnut stakes.

  card   ONE sheet part, 192 x 150 mm: 8 stakes 24 mm wide side by side, cut on SHARED lines ("common-line"
         cutting: the 7 lines between neighbouring stakes are single open cut lines, CUT layer), with pointed
         tips along the bottom edge. Each name is CUT THROUGH along its stake, reading bottom-to-top, 10 mm
         bold capitals with stencil bridges for the letter centres (O, A, R, P...). No engraving.
         Common-line nesting removes ~20% of the cutting a separate-stake layout would bill.
  stake  (3D only, qty 0) one stake per name, for the bed render; production is the card file.
Material: MATERIAL = "walnut_3" (the concept). For beds that stay planted all season, "acrylic_black_3" is the
recommended build (see the README: weather notes and the sealing recipe for walnut).

Parameters: NAMES (8 names). CSV batch: `python kit_garden_markers.py --csv orders.csv`, columns names
("TOMATO;BASIL;...", 8 per set) [, order_id]. World: raised bed, soil top at z = SOIL_Z, front toward -Y, mm.
"""
import math
import sys

from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import geom as G
import r12_corp as R
import r14_home2 as H
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "garden-markers"
NAMES = ("TOMATO", "BASIL", "MINT", "PEPPER", "CARROT", "ONION", "KALE", "SAGE")
MATERIAL = "walnut_3"          # concept; "acrylic_black_3" = recommended for all-season beds
t = T(MATERIAL)
SW, SL, TIP = 24.0, 150.0, 22.0   # stake width, length (incl. tip), tip length
CAP, TRACK = 10.0, 2.2
TEXT_Y0, TEXT_Y1 = 60.0, 143.0    # name runs along the stake between these heights (above the soil line)
BURY = 50.0                       # pushed into the soil this deep
PRICE = 59                        # set of 8
HW_COST = 0.0
BOX = 3.0                         # flat mailer + care card


def stake_outline():
    return Polygon([(0, TIP), (SW / 2, 0), (SW, TIP), (SW, SL), (0, SL)])


def name_cut(name):
    """Cut-through name along the stake (stake coords: x across, y up). Returns (geometry, fit)."""
    L = TEXT_Y1 - TEXT_Y0
    g, fit = H.cut_text(name, "sans_bold", CAP, 0.0, 0.0, "center", TRACK, max_w=L)
    g = affinity.rotate(g, 90, origin=(0, 0))
    return G.fit_block_center(g, SW / 2, TEXT_Y0 + L / 2), fit


def stake_shape(name):
    cut, fit = name_cut(name)
    return stake_outline().difference(cut).buffer(0), fit


def card(names=NAMES):
    """The production sheet: (shape, open common lines, min fit)."""
    n = len(names)
    pts = [(0, SL)]
    pts += [(0, TIP)]
    for i in range(n):
        pts += [(i * SW + SW / 2, 0), ((i + 1) * SW, TIP)]
    pts += [(n * SW, SL)]
    outline = Polygon(pts)
    holes, fits = [], []
    for i, nm in enumerate(names):
        c, fit = name_cut(nm)
        holes.append(affinity.translate(c, i * SW, 0))
        fits.append(fit)
    shape = outline.difference(unary_union(holes)).buffer(0)
    lines = [LineString([(i * SW, TIP), (i * SW, SL)]) for i in range(1, n)]
    return shape, lines, min(fits)


def separate_cut_in(names=NAMES):
    """Cut length (in) if the 8 stakes were nested apart instead (for the notes)."""
    return sum(stake_shape(nm)[0].boundary.length for nm in names) / 25.4


# ------------------------------------------------------------------ scene
BED_L, BED_W, BED_H, BOARD = 400.0, 200.0, 70.0, 20.0
SOIL_Z = BED_H - 12.0


def stake_pose(x, y, lean=0.0):
    """Upright stake, face toward -Y, tip BURY below the soil."""
    return Pose((x - SW / 2, y, SOIL_Z - BURY), (90, lean, 0))


def scene(names):
    comps = [
        Component("bed_side", "box", (BED_L, BOARD, BED_H), "pine",
                  [Pose((-BED_L / 2, -BED_W / 2, 0)), Pose((-BED_L / 2, BED_W / 2 - BOARD, 0))]),
        Component("bed_end", "box", (BOARD, BED_W - 2 * BOARD, BED_H), "pine",
                  [Pose((-BED_L / 2, -BED_W / 2 + BOARD, 0)), Pose((BED_L / 2 - BOARD, -BED_W / 2 + BOARD, 0))]),
        Component("soil", "box", (BED_L - 2 * BOARD, BED_W - 2 * BOARD, SOIL_Z), "leather",
                  [Pose((-BED_L / 2 + BOARD, -BED_W / 2 + BOARD, 0))]),
    ]
    # seedlings: a few leaves (flattened cylinders) behind each stake
    leaves = []
    for i in range(len(names)):
        x = -BED_L / 2 + 50 + i * (BED_L - 100) / (len(names) - 1)
        y = 34.0 if i % 2 else 46.0
        for k in range(4):
            a = 90 * k + 20 * i
            leaves.append(Pose((x + 16 * math.cos(math.radians(a)), y + 16 * math.sin(math.radians(a)), SOIL_Z),
                               (0, 25 if k % 2 else -25, a)))
    comps.append(Component("seedling_leaf", "cyl", (11.0, 3.0), "forest_photo", leaves))
    comps.append(Component("seedling_stem", "cyl", (2.0, 30.0), "forest_photo",
                           [Pose((-BED_L / 2 + 50 + i * (BED_L - 100) / (len(names) - 1), 34.0 if i % 2 else 46.0,
                                  SOIL_Z)) for i in range(len(names))]))
    return comps


@product
def garden_markers(names=NAMES):
    shape, lines, fit = card(names)
    parts = [Part("stake_card", MATERIAL, shape, open_cuts=lines, poses=[], count=1,
                  note=f"{len(names)} stakes on ONE sheet: cut the outline, the name letters AND the "
                       f"{len(lines)} single lines between the stakes (common-line cut). Cut only, no engraving.")]
    for i, nm in enumerate(names):
        x = -BED_L / 2 + 50 + i * (BED_L - 100) / (len(names) - 1)
        y = (34.0 if i % 2 else 46.0) - 22.0
        s, _ = stake_shape(nm)
        parts.append(Part(f"view_stake_{R.tag(nm)}", MATERIAL, s, poses=[stake_pose(x, y, (-4, 3, -2, 4)[i % 4])],
                          count=0, note="3D view only (qty 0): this stake is cut from the stake_card file."))
    sep = separate_cut_in(names)
    card_in = (shape.boundary.length + sum(l.length for l in lines)) / 25.4
    prod = Product(
        SLUG, "Garden Markers (set of 8, cut-out names)", PRICE, "home",
        f"Set of {len(names)} garden stakes, each {SW:.0f} x {SL:.0f} x {t} mm with the plant name cut through "
        f"({', '.join(names)}); push {BURY:.0f} mm into the soil.",
        parts, components=scene(names), camera="front_3q", stand="table", priority=1,
        hardware=["1 x printed care card (sealing recipe for walnut; none needed for acrylic)"],
        assembly=[
            "Press each stake out of the sheet if any are still held (they are fully cut; a fingernail frees them).",
            "Walnut set only: seal every stake before it goes outside (recipe on the card and below).",
            f"Push each stake straight down about {BURY / 10:.0f} cm (to just under the first letter) next to its "
            "plants. In hard soil, open a slot with a trowel first - don't hammer the stakes.",
            "At the end of the season pull them, rinse, dry and store them flat.",
        ],
        sample_text=" / ".join(names),
        personalization="NAMES: 8 plant names, up to ~8 letters at full 10 mm caps (LETTUCE, CILANTRO); longer "
                        "names shrink, the batch flags shrinking below 85%. Custom sets are the same price.",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = SW * len(names)
    prod._text_fit = fit
    head = HEAD.format(sep=sep, card=card_in, save=(1 - card_in / sep) * 100, n=len(names))
    H.finish(prod, PRICE, head + WEATHER, TOUCH, box=BOX,
             market="Etsy cut-out / personalised wooden garden markers sell for about $4-7 each; sets of 8 at $38-55",
             hw_note="(none) ")
    acr = _acrylic_margin(names)
    prod.process_notes = prod.process_notes.replace("## Fulfilment / touch points", acr + "\n## Fulfilment / touch points")
    return prod


def _acrylic_margin(names):
    """Same set in black acrylic 3 mm, costed the same way."""
    import r13_xmas_a as XA
    shape, lines, _ = card(names)
    alt = Product(SLUG + "-acrylic", "x", PRICE, "home", "", [Part("stake_card", "acrylic_black_3", shape,
                                                                     open_cuts=lines, poses=[], count=1)])
    alt._hw_cost = HW_COST
    c = R.cost_per_unit(alt, 10, PRICE, BOX)
    p50 = XA.price_for(alt, 0.5, 10, BOX)
    return (f"**Acrylic version (recommended for in-ground beds):** the same card in black cast acrylic 3 mm costs "
            f"${c:,.2f} per set at batch 10, **{(PRICE - c) / PRICE * 100:.1f}% at ${PRICE}** (50% at ${p50:,.2f}); "
            f"switch with MATERIAL = \"acrylic_black_3\".\n")


HEAD = """Profit-designed round 14 kit. The price ($59 for the set of 8) is my guess. Plainly: at the typical $45-49 a set sells for, this kit makes ~40% (walnut) / ~42% (acrylic); 50% needs ~$58-60, which is the top of the market range - fair for walnut with custom names included, but it will sell slower than a $45 set. Built from the written concept (no concept picture this round).

Profit choices: all {n} stakes are ONE sheet cut on shared lines. Cut separately they would bill {sep:.0f} in of cutting; on the common-line card it is {card:.0f} in ({save:.0f}% less). The names are cut through (no engraving) in 10 mm bold capitals with 2.4 mm stencil bridges for the letter centres; letters sit 7 mm from each stake edge.

**Test cut (Andrew):** (1) ask the fabricator to confirm they cut the open single lines between the stakes as drawn (common-line cutting; kerf ~0.2 mm makes each stake 23.8 mm wide, which is fine); (2) push one stake into damp bed soil and check the 3.2 mm tip does not snap - if it does, the 6.4 mm sheet is the fallback (cutting at $0.25/in makes it ~$12 dearer per set).
"""

WEATHER = """## Outdoors / weather (read before choosing the material)

- **Walnut ply 3.2 (the concept):** hardwood ply has thin face veneers over a glued core. In wet soil, unsealed, it swells, greys and the veneers lift within weeks. **Sealed** as below it lasts a season or two in a raised bed, longer in pots or above the soil line. It is the right choice for a gift look, herb pots, and covered or seasonal use.
- **Black cast acrylic 3 mm (recommended for beds that stay planted):** does not rot, swell or need any finish; the cut-out names stay crisp for years. It is a one-line material switch (`MATERIAL`) and costs less than walnut (see below). Offer it as the "all-season" option, or make it the default.
- **Sealing recipe for walnut (customer or fabricator; ~10 minutes of work over 2 days):**
  1. Wipe off laser soot with a damp cloth; let dry 1 hour.
  2. Brush or dip every stake in **exterior water-based spar urethane (satin)**, all faces and all cut edges including the inside of every letter. Hang to dry 2-3 hours.
  3. Light rub with a grey scuff pad, then a second coat. For the bottom 7 cm (the part that goes in the soil) give a **third coat** or dip it in the can - end grain and edges wick water first.
  4. Cure 24 hours before use. Re-coat once a year at the start of the season.
  - Alternative for an oiled look: 3 flood coats of exterior penetrating oil (24 h apart), wiped off after 15 minutes; it needs re-oiling every 2-3 months outdoors.
- We do not seal before shipping (no finishing touch for Andrew); the care card carries the recipe. If buyers want them ready to plant, a fabricator dip line is the option to quote.
"""

TOUCH = [
    ("Cut the card (walnut 3.2 or black acrylic 3), add the care card, ship flat", "Fabricator (e.g. Pololu)",
     "One file per set; stakes ship on/with the card"),
    ("Seal (walnut only)", "Customer (recipe on the care card)", "Or quote a fabricator dip-seal step"),
    ("Per-order names into an SVG", "Andrew",
     "Only for custom sets: `python kit_garden_markers.py --csv orders.csv`; the stock set needs nothing"),
    ("Plant them", "Customer", ""),
]


def _make(r):
    names = [x.strip().upper() for x in r["names"].replace(",", ";").split(";") if x.strip()]
    shape, lines, fit = card(names)
    p = Part("stake_card", MATERIAL, shape, open_cuts=lines, poses=[Pose()])
    return p, " ".join(names[:3]), fit


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Garden markers: one card SVG per custom set")
    ap.add_argument("--csv", required=True, help="columns names ('TOMATO;BASIL;...') [, order_id]")
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    out, man = R.run_csv_batch(SLUG, a.csv, a.name, ["names"], _make, ["names"])
    R.print_manifest(out, man, "names")
    sys.exit(0 if all(m["file"] for m in man) else 1)
