"""Niche kit (2027-02, truck shows): truck show best-of-show plaque (MODEL_QUEUE row 77).

Variant of the shared award plaque (award_plaque_common.py, cluster C2 of build_priority_61; lead kit
truck-championship-class-plaque). Same board and walnut header; a gold mirror long-nose semi icon; all three body
lines under the truck, as in the concept.

Concept: 09_Ideabook/image_queue/out/concept/truck-show-best-of-show-plaque/main.png: a birch back with an arched top
and concave notched shoulders and bottom corners, a curved walnut header band engraved BEST OF SHOW, a large raised
gold mirror long-nose semi (sleeper, stacks, box trailer), and the name, class and event engraved below ("Kyle
Brandt" / "Working Combo" / "Summer Truck Show 2027").

Parts (3 laser parts, 3 materials, 1 vendor: Ponoko, one order):
  board   birch 3, 200 x 160, arched top, notched corners. Name / class / event engraved (per order).      (Ponoko)
  header  walnut 3.2, curved band following the arch, title engraved on the arc (per order).                (Ponoko)
  icon    gold mirror acrylic 3, long-nose semi + box trailer 160 x 57, grille / window / arch / hub holes.  (Ponoko)
Bought: glue sachet, 4 felt dots, sawtooth hanger. The customer glues the header and icon on.

All lines are bold capitals (ALL CAPS accepted at planning, build_priority_61 rank 10). Class / event lines are
10.5 mm condensed caps (award_plaque_common cond mode), the name 12 mm natural width, shrinking / condensing to
10 mm. Lines are spaced so each word bills as its own engraving block (costing.engrave_sqin).

World: board centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import award_plaque_common as A  # noqa: E402
import costing  # noqa: E402
from award_plaque_common import Line, PlaqueSpec, min_gap, min_stroke, min_web  # noqa: E402,F401
from builders import T  # noqa: E402
from model import Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "truck-show-best-of-show-plaque"
HEADER = "BEST OF SHOW"
HEADERS = ("BEST OF SHOW", "PEOPLE'S CHOICE", "FIRST PLACE", "SECOND PLACE", "THIRD PLACE", "GRAND CHAMPION")
NAME, CLASS, EVENT = "Kyle Brandt", "Working Combo", "Summer Truck Show 2027"     # concept text
ICON = "semi-longnose"
ICONS = ("semi-longnose",)
PRICE = 74

SPEC = PlaqueSpec(
    SLUG, BW=200.0, BH=160.0, RISE=14.0, RN_TOP=10.0, RN_BOT=10.0, LIP=4.0, BAND_T=32.0, BAND_X0=6.0, BAND_IN_K=3.0,
    H_CAP=13.0, H_MIN=10.0, H_TRACK=1.7, H_ARC_K=2.5, H_W=150.0,
    lines=[Line("name", 12.0, 10.0, 44.0, 186.0, ("wide", "cond")),
           Line("class_line", 10.5, 10.0, 28.5, 186.0),
           Line("event", 10.5, 10.0, 13.0, 186.0)],
    icon_zone=(60.5, 120.5), icon_max_w=176.0, price=PRICE)

for _m in {A.icon_meta(n)["material"]: A.icon_meta(n) for n in ICONS}.values():
    A.register_material(_m)      # acrylic rate via setdefault (costing.py not edited; acrylic_gold_3 already there)

HW_COST, BOX = SPEC.hw_cost, SPEC.box_cost
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, 230 x 200 flat mailer + "
          "placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
FAB_MAX = SPEC.fab_max
MB, MW = SPEC.MB, SPEC.MW
tb = T(MB)
BW, BH = SPEC.BW, SPEC.BH

# long case: 20-character name (condenses), 21-character class line, event as default
LONG = dict(name="Alejandro Villanueva", class_line="Antique Working Combo", event="Summer Truck Show 2027",
            header="BEST OF SHOW")


def build(name=NAME, class_line=CLASS, event=EVENT, header=HEADER, icon=ICON):
    """Personalised parts (board, header, icon). Raises ValueError -> NEEDS_REVIEW."""
    if icon not in ICONS:
        raise ValueError(f"icon must be one of {', '.join(ICONS)}")
    return A.build(SPEC, header, dict(name=name, class_line=class_line, event=event), icon)


def unit_cost(parts, n, price=PRICE):
    return A.unit_cost(SPEC, parts, n, price)


def cost_rows(parts):
    return A.cost_rows(parts)


@product
def truck_show_best_of_show_plaque():
    parts, comps, info = build()
    board, band, icon = parts
    ms = min(min_stroke(board.engrave), min_stroke(band.engrave))
    mg = min(min_gap(board.engrave), min_gap(band.engrave))
    mw = min(min_web(icon.shape), min_web(band.shape))
    assert ms >= A.MIN_STROKE, f"engraved stroke {ms:.2f} mm < {A.MIN_STROKE} mm"
    assert mg >= A.MIN_GAP, f"inner gap {mg:.2f} mm < {A.MIN_GAP} mm"
    assert mw >= A.MIN_WEB, f"web {mw:.2f} mm < 2 mm"
    nm, cl, ev = (A.norm(x) for x in (NAME, CLASS, EVENT))
    caps = info["caps"]
    prod = Product(
        SLUG, "Truck Show Best of Show Plaque", PRICE, "corporate",
        f"Truck show award plaque, {BW:.0f} x {BH:.0f} x {tb + 3 + 0.2:.0f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): arched birch plaque with notched corners, a curved walnut header engraved "
        f"\"{HEADER}\", a raised gold mirror acrylic long-nose semi with its trailer, and the name, class and event "
        f"engraved below (\"{nm}\" / \"{cl}\" / \"{ev}\"). Hangs on a wall or stands on a shelf.",
        parts, components=comps, camera="front_3q", stand="table", lean=10.0, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (back corners, wall-safe)",
                  "Self-adhesive sawtooth hanger (wall display)",
                  "Printed placement card (generic) showing the header and truck positions full size"],
        assembly=[
            f"Lay the birch board face up. Dry-fit the walnut header along the arch: its top edge {SPEC.LIP:.0f} mm "
            "inside the board edge all along, its ends level with each other.",
            "Spread a thin layer of glue on the back of the header 3 mm clear of its edges, press it in place and "
            "wipe off any squeeze-out with a damp cloth.",
            "Peel the protective film off the back of the gold truck only (keep the front film on until the end). "
            "Lay the placement card over the board and glue the truck centred between the header and the name, "
            "wheels level. Use only a thin film of glue, kept 3 mm in from the edges and holes.",
            "Put a book on top for 1 hour, then peel the front film off the gold. Wall: stick the sawtooth hanger "
            "centred on the back, about 30 mm below the top. Shelf: stick the felt dots on the back corners and "
            "lean it against the wall. Indoor use only.",
        ],
        sample_text=f"{HEADER} / {nm} / {cl} / {ev}",
        personalization=f"Header title (e.g. BEST OF SHOW, PEOPLE'S CHOICE, FIRST PLACE), the name, the class line "
                        f"and the event line, all engraved in bold capitals. Name {SPEC.lines[0].cap:.0f} mm caps, "
                        f"shrinking to 10 mm; class and event 10.5 mm condensed caps, shrinking to 10 mm, each line up to 186 mm (about "
                        f"24 characters). Longer lines go to review.",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    lp, _, linfo = build(**LONG)
    cl10, vl = unit_cost(lp, 10)
    prod.process_notes = (
        f"Niche list: truck shows (build_priority_61 rank 10; variant of the shared award plaque, "
        f"award_plaque_common.py). Price ${PRICE}.\n\n"
        f"Birch 3 board {BW:.0f} x {BH:.0f} mm; walnut 3.2 header ({HEADER}, {info['header'][0]} mm {info['header'][1]} "
        f"caps on the arc); gold mirror acrylic semi {icon.shape.bounds[2]:.0f} x {icon.shape.bounds[3]:.0f} mm. "
        f"Engraving Outfit SemiBold capitals (OFL): name {caps['name'][0]} mm {caps['name'][1]}, class "
        f"{caps['class_line'][0]} mm {caps['class_line'][1]}, event {caps['event'][0]} mm {caps['event'][1]}. Narrowest "
        f"engraved stroke {ms:.2f} mm, narrowest inner gap {mg:.2f} mm, narrowest cut web {mw:.2f} mm. Billed "
        f"engraving {eng:.2f} sq in.\n\n"
        f"## Cost (costing.py rates, Ponoko only + $50 floor)\n\n"
        f"Fab ${v:.2f}; unit cost batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; single unit "
        f"${c1:.2f}. Long ({A.norm(LONG['name'])} / {A.norm(LONG['class_line'])} / {LONG['header']}): fab ${vl:.2f}, "
        f"batch 10 ${cl10:.2f}, {(PRICE - cl10) / PRICE * 100:.1f}%. EXTRAS = {EXTRAS}.\n")
    return prod
