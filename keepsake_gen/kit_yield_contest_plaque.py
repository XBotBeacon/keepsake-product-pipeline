"""Niche kit (2027-10, crop yield contests): yield contest plaque (MODEL_QUEUE row 91).

Variant of the shared award plaque family (award_plaque_common.py, cluster C2 of build_priority_61; lead kit
truck-championship-class-plaque). The concept drops the arched header band: a square birch board with rounded
corners, the yield figure engraved large across the top, a raised gold mirror ear of corn, a raised walnut name
bar, and two lines under it. So this kit lays out its own parts here and reuses only the common module's lettering,
measuring, icon and cost functions (A.build and the other variants are not touched).

Concept: 09_Ideabook/image_queue/out/concept/yield-contest-plaque/main.png: "312.6 BU/A" engraved across the top,
a gold corn ear with husk leaves, a walnut bar engraved "Dan Kowalczyk", then "Dryland Corn 2027" /
"Adams Co. Contest".

Parts (3 laser parts, 3 materials, 1 vendor: Ponoko, one order):
  board    birch 3, 190 x 175, rounded corners. Yield figure and the two bottom lines engraved (per order).
  namebar  walnut 3.2, rounded bar 22 tall, cut to the name (140-178 mm wide), name engraved (per order).
  icon     gold mirror acrylic 3, generic corn ear at 30 deg with 5 husk leaves 149 x 67: 18 kernel-lattice holes.
Bought: glue sachet, 4 felt dots, sawtooth hanger. The customer glues the name bar and corn on.

All lines are bold capitals (ALL CAPS accepted at planning, build_priority_61 rank 21). Yield 16 mm natural width,
shrinking / condensing to 12 mm; name 12 mm; bottom lines 10.5 mm, shrinking / condensing to 10 mm.

World: board centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import award_plaque_common as A  # noqa: E402
import costing  # noqa: E402
from award_plaque_common import Line, PlaqueSpec, min_gap, min_stroke, min_web  # noqa: E402,F401
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "yield-contest-plaque"
YIELD, NAME, LINE1, LINE2 = "312.6 BU/A", "Dan Kowalczyk", "Dryland Corn 2027", "Adams Co. Contest"   # concept text
ICON = "corn-ear"
ICONS = ("corn-ear",)
PRICE = 74      # planning $69 cannot hold 50% on the long case (Step 0); $74 = planning ceiling

BW, BH, CORNER = 190.0, 175.0, 12.0
YCAP, LCAP = 16.0, 10.5
BAR = (6.0, 44.0, BW - 6.0, 66.0)          # widest walnut name bar x0, y0, x1, y1 on the board
BAR_MIN, BAR_PAD = 140.0, 12.0             # the bar is cut to the name: ink width + 2 x 12 mm, at least 140 mm
BAR_R = 4.0
TW = BW - 14.0                             # board line width
YIELD_LINE = Line("yield_line", YCAP, 12.0, BH - 16.0 - YCAP, TW, ("wide", "cond"))
NAME_LINE = Line("name", 12.0, 10.0, 5.0, BAR[2] - BAR[0] - 8.0, ("wide", "cond"))   # base in the bar's own frame
LOWER = [Line("line1", LCAP, 10.0, 27.5, TW, ("wide", "cond")),
         Line("line2", LCAP, 10.0, 12.0, TW, ("wide", "cond"))]
ICON_ZONE = (70.0, BH - 16.0 - YCAP - 4.0)   # free band the corn is centred in
EDGE, CLEAR = 3.5, 4.0

# PlaqueSpec only carries the materials, price, extras and margin budget (A.build is not used by this kit)
SPEC = PlaqueSpec(SLUG, BW=BW, BH=BH, price=PRICE)

for _m in {A.icon_meta(n)["material"]: A.icon_meta(n) for n in ICONS}.values():
    A.register_material(_m)      # acrylic rate via setdefault (costing.py not edited)

HW_COST, BOX = SPEC.hw_cost, SPEC.box_cost
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, 210 x 200 flat mailer + "
          "placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
FAB_MAX = SPEC.fab_max
MB, MW = SPEC.MB, SPEC.MW
tb = T(MB)

# long case: 14-character yield, 20-character name (condenses), 22 / 20-character bottom lines
LONG = dict(yield_line="312.62 BU/ACRE", name="Alejandro Villanueva", line1="Irrigated Soybean 2027",
            line2="Franklin Co. Contest")


def board_shape():
    return box(0.0, 0.0, BW, BH).buffer(-CORNER, join_style=1).buffer(CORNER, join_style=1).simplify(0.02)


def bar_box(ink_w=None):
    w = BAR[2] - BAR[0] if ink_w is None else min(BAR[2] - BAR[0], max(BAR_MIN, ink_w + 2 * BAR_PAD))
    return (BW / 2 - w / 2, BAR[1], BW / 2 + w / 2, BAR[3])


def bar_shape(bb=BAR):
    return box(*bb).buffer(-BAR_R, join_style=1).buffer(BAR_R, join_style=1).simplify(0.02)


def _line(ls, s, cx, dy=0.0):
    s = A.norm(s)
    if not s:
        raise ValueError(f"{ls.key} is required")
    cap, mode = A.fit_line(s, ls)
    return A.flat_line(s, cap, mode, cx, ls.base + dy + (ls.cap - cap) / 2), (cap, mode)


def build(yield_line=YIELD, name=NAME, line1=LINE1, line2=LINE2, icon=ICON):
    """Personalised parts (board, namebar, icon). Raises ValueError -> NEEDS_REVIEW."""
    if icon not in ICONS:
        raise ValueError(f"icon must be one of {', '.join(ICONS)}")
    board = board_shape()
    caps, geo = {}, []
    g, caps["yield_line"] = _line(YIELD_LINE, yield_line, BW / 2)
    geo.append(g)
    for ls, s in zip(LOWER, (line1, line2)):
        g, caps[ls.key] = _line(ls, s, BW / 2)
        geo.append(g)
    eng = unary_union(geo)
    neng, caps["name"] = _line(NAME_LINE, name, 0.0)
    bb = bar_box(neng.bounds[2] - neng.bounds[0])
    bar = bar_shape(bb)
    neng = affinity.translate(neng, (bb[2] - bb[0]) / 2, 0.0)
    ic, meta = A.load_icon(icon)
    A.register_material(meta)
    iw, ih = ic.bounds[2], ic.bounds[3]
    if ih > ICON_ZONE[1] - ICON_ZONE[0] + 1e-6:
        raise ValueError(f"icon {icon} is {ih:.0f} mm tall; this plaque takes at most {ICON_ZONE[1] - ICON_ZONE[0]:.0f}")
    ic = affinity.translate(ic, BW / 2 - iw / 2 + meta.get("dx", 0.0), sum(ICON_ZONE) / 2 - ih / 2)
    if not board.buffer(-EDGE).contains(eng):
        raise ValueError(f"engraving runs within {EDGE} mm of the board edge")
    if not bar.buffer(-2.5).contains(affinity.translate(neng, bb[0], bb[1])):
        raise ValueError("name runs within 2.5 mm of the name bar edge")
    if ic.buffer(CLEAR).intersects(eng):
        raise ValueError("text runs into the icon")
    if eng.intersects(bar.buffer(2.0)) or ic.buffer(2.0).intersects(bar) or not board.buffer(-3.0).contains(ic):
        raise ValueError("text / icon runs into the name bar or the board edge")
    lbar = affinity.translate(bar, -bb[0], -bb[1])
    v = A.fab([Part("board", MB, board, engrave=eng), Part("namebar", MW, lbar, engrave=neng),
               Part("icon", meta["material"], ic)])
    if v > FAB_MAX + 1e-9:
        raise ValueError(f"parts cost ${v:.2f} > ${FAB_MAX:.2f} budget (50% margin at ${PRICE:.0f}) -> NEEDS_REVIEW")
    x0 = -BW / 2
    ix0, iz0 = ic.bounds[:2]
    out = [
        Part("board", MB, board, engrave=eng, poses=[upright(x0, 0.0, 0.0)],
             note="Birch 3 board: yield figure and the two bottom lines engraved (per order)."),
        Part("namebar", MW, lbar, engrave=neng, poses=[upright(x0 + bb[0], -tb, bb[1])],
             note="Walnut 3.2 name bar, name engraved (per order). Glue centred under the corn (placement card)."),
        Part("icon", meta["material"], affinity.translate(ic, -ix0, -iz0), poses=[upright(x0 + ix0, -tb, iz0)],
             note=f"{meta['label']}: {meta['desc']}. Glue centred between the yield and the name bar (placement "
                  f"card)."),
    ]
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                       [Pose((-20.0, 0.0, BH - 30.0))], note="included: self-adhesive sawtooth hanger")]
    return out, comps, dict(caps=caps, fab=v, icon_pos=(ix0, iz0))


def unit_cost(parts, n, price=PRICE):
    return A.unit_cost(SPEC, parts, n, price)


def cost_rows(parts):
    return A.cost_rows(parts)


@product
def yield_contest_plaque():
    parts, comps, info = build()
    board, bar, icon = parts
    ms = min(min_stroke(board.engrave), min_stroke(bar.engrave))
    mg = min(min_gap(board.engrave), min_gap(bar.engrave))
    mw = min(min_web(icon.shape), min_web(bar.shape))
    assert ms >= A.MIN_STROKE, f"engraved stroke {ms:.2f} mm < {A.MIN_STROKE} mm"
    assert mg >= A.MIN_GAP, f"inner gap {mg:.2f} mm < {A.MIN_GAP} mm"
    assert mw >= A.MIN_WEB, f"web {mw:.2f} mm < 2 mm"
    yl, nm, l1, l2 = (A.norm(x) for x in (YIELD, NAME, LINE1, LINE2))
    caps = info["caps"]
    prod = Product(
        SLUG, "Yield Contest Plaque", PRICE, "corporate",
        f"Crop yield contest plaque, {BW:.0f} x {BH:.0f} x {tb + 3 + 0.2:.0f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): square birch plaque with rounded corners, the yield engraved large across the top "
        f"(\"{yl}\"), a raised gold mirror ear of corn, a raised walnut name bar (\"{nm}\") and two lines engraved "
        f"below (\"{l1}\" / \"{l2}\"). Hangs on a wall or stands on a shelf.",
        parts, components=comps, camera="front_3q", stand="table", lean=10.0, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (back corners, wall-safe)",
                  "Self-adhesive sawtooth hanger (wall display)",
                  "Printed placement card (generic) showing the name bar and corn positions full size"],
        assembly=[
            "Lay the birch board face up and lay the placement card over it.",
            "Spread a thin layer of glue on the back of the walnut name bar 3 mm clear of its edges, press it in "
            "place between the corn outline and the bottom lines and wipe off any squeeze-out with a damp cloth.",
            "Peel the protective film off the gold corn. Glue it centred between the yield figure and the name bar, "
            "using only a thin film of glue kept 3 mm in from the edges and holes; wipe off any squeeze-out at once.",
            "Put a book on top for 1 hour. Wall: stick the sawtooth hanger centred on the back, about 30 mm below "
            "the top. Shelf: stick the felt dots on the back corners and lean it against the wall. Indoor use only.",
        ],
        sample_text=f"{yl} / {nm} / {l1} / {l2}",
        personalization="The yield figure (e.g. 312.6 BU/A), the grower's name and two lines (e.g. class and year, "
                        "contest), all engraved in bold capitals. Yield 16 mm caps, shrinking to 12 mm, up to 176 mm "
                        "(about 14 characters); name 12 mm on the walnut bar, shrinking to 10 mm, up to 170 mm (about "
                        "20 characters); bottom lines 10.5 mm, shrinking to 10 mm, up to 176 mm (about 22 characters). Longer lines "
                        "go to review. Contest names are trademark-sensitive: write 'Yield Contest', not a brand.",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    lp, _, linfo = build(**LONG)
    cl10, vl = unit_cost(lp, 10)
    prod.process_notes = (
        f"Niche list: crop yield contests (build_priority_61 rank 21; variant of the shared award plaque, "
        f"award_plaque_common.py lettering / measuring / cost, own layout). Price ${PRICE}.\n\n"
        f"Birch 3 board {BW:.0f} x {BH:.0f} mm; walnut 3.2 name bar {bar.shape.bounds[2]:.0f} x {bar.shape.bounds[3]:.0f} mm (cut to the name, 140-178 mm); "
        f"gold mirror acrylic corn {icon.shape.bounds[2]:.0f} x {icon.shape.bounds[3]:.0f} mm. Engraving Outfit "
        f"SemiBold capitals (OFL): yield {caps['yield_line'][0]} mm {caps['yield_line'][1]}, name {caps['name'][0]} mm "
        f"{caps['name'][1]}, lines {caps['line1'][0]} / {caps['line2'][0]} mm. Narrowest engraved stroke {ms:.2f} mm, "
        f"narrowest inner gap {mg:.2f} mm, narrowest cut web {mw:.2f} mm. Billed engraving {eng:.2f} sq in.\n\n"
        f"## Cost (costing.py rates, Ponoko only + $50 floor)\n\n"
        f"Fab ${v:.2f}; unit cost batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; single unit "
        f"${c1:.2f}. Long ({LONG['yield_line']} / {A.norm(LONG['name'])} / {A.norm(LONG['line1'])} / "
        f"{A.norm(LONG['line2'])}): fab ${vl:.2f}, batch 10 ${cl10:.2f}, {(PRICE - cl10) / PRICE * 100:.1f}%. "
        f"EXTRAS = {EXTRAS}.\n")
    return prod
