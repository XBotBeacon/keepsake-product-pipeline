"""Niche kit (2027-07, snowplow roadeos): snowplow roadeo plaque (MODEL_QUEUE row 86).

Variant of the shared award plaque (award_plaque_common.py, cluster C2 of build_priority_61; lead kit
truck-championship-class-plaque). Same header band and arched board (190 x 160); a orange acrylic generic
plow truck with front and wing blades; the award line, name and event under it, as in the concept.

Concept: 09_Ideabook/image_queue/out/concept/snowplow-roadeo-plaque/main.png: walnut header engraved SNOWPLOW ROADEO, a raised
orange plow truck with front and wing blades, then "1st Place" / "Josh Brenner" / "District 4 - 2027".

Parts (3 laser parts, 3 materials, 1 vendor: Ponoko, one order):
  board   birch 3, 190 x 160, arched top, notched corners. Award line / name / event engraved (per order).
  header  walnut 3.2, curved band following the arch, title engraved on the arc (per order).
  icon    orange cast acrylic 3, plow truck with a tall curved front blade and a slanted wing 167 x 52: cab window, 2 grille slots, blade curve slot, 3 hub holes.
Bought: glue sachet, 4 felt dots, sawtooth hanger. The customer glues the header and icon on.

All lines are bold capitals (ALL CAPS accepted at planning, build_priority_61 rank 18). Award line 11.5 mm and
name 12 mm natural width, shrinking / condensing to 10 mm; event 10.5 mm condensed.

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

SLUG = "snowplow-roadeo-plaque"
HEADER = "SNOWPLOW ROADEO"
HEADERS = ("SNOWPLOW ROADEO", "PLOW ROADEO", "WINTER ROADEO", "EQUIPMENT ROADEO")
NAME, CLASS, EVENT = "Josh Brenner", "1st Place", "District 4 - 2027"     # concept text
ICON = "snowplow"
ICONS = ("snowplow",)
PRICE = 69

SPEC = PlaqueSpec(
    SLUG, BW=190.0, BH=160.0, RISE=14.0, RN_TOP=10.0, RN_BOT=10.0, LIP=4.0, BAND_T=32.0, BAND_X0=6.0, BAND_IN_K=3.0,
    H_CAP=13.0, H_MIN=10.0, H_TRACK=1.7, H_ARC_K=2.5, H_W=150.0,
    lines=[Line("class_line", 11.5, 10.0, 44.0, 176.0, ("wide", "cond")),
           Line("name", 12.0, 10.0, 28.5, 176.0, ("wide", "cond")),
           Line("event", 10.5, 10.0, 13.0, 176.0)],
    icon_zone=(60.5, 120.5), icon_max_w=176.0, price=PRICE)

for _m in {A.icon_meta(n)["material"]: A.icon_meta(n) for n in ICONS}.values():
    A.register_material(_m)      # acrylic rate via setdefault (costing.py not edited)

HW_COST, BOX = SPEC.hw_cost, SPEC.box_cost
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, 220 x 200 flat mailer + "
          "placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
FAB_MAX = SPEC.fab_max
MB, MW = SPEC.MB, SPEC.MW
tb = T(MB)
BW, BH = SPEC.BW, SPEC.BH

# long case: 16-character award line, 20-character name (condenses), 18-character event line
LONG = dict(class_line="Overall Champion", name="Alejandro Villanueva", event="District 12 - 2027",
            header="SNOWPLOW ROADEO")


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
def snowplow_roadeo_plaque():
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
        SLUG, "Snowplow Roadeo Plaque", PRICE, "corporate",
        f"Snowplow roadeo award plaque, {BW:.0f} x {BH:.0f} x {tb + 3 + 0.2:.0f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): arched birch plaque with notched corners, a curved walnut header engraved "
        f"\"{HEADER}\", a raised orange acrylic plow truck with front and wing blades, and the award line, name and event "
        f"engraved below (\"{cl}\" / \"{nm}\" / \"{ev}\"). Hangs on a wall or stands on a shelf.",
        parts, components=comps, camera="front_3q", stand="table", lean=10.0, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (back corners, wall-safe)",
                  "Self-adhesive sawtooth hanger (wall display)",
                  "Printed placement card (generic) showing the header and plow truck positions full size"],
        assembly=[
            f"Lay the birch board face up. Dry-fit the walnut header along the arch: its top edge {SPEC.LIP:.0f} mm "
            "inside the board edge all along, its ends level with each other.",
            "Spread a thin layer of glue on the back of the header 3 mm clear of its edges, press it in place and "
            "wipe off any squeeze-out with a damp cloth.",
            "Peel the protective paper off the orange plow truck. Lay the placement card over the board and "
            "glue it centred between the header and the award line, wheels level. Use only a thin film of glue, kept 3 mm in from "
            "the edges and holes; wipe off any squeeze-out at once.",
            "Put a book on top for 1 hour. Wall: stick the sawtooth hanger "
            "centred on the back, about 30 mm below the top. Shelf: stick the felt dots on the back corners and "
            "lean it against the wall. Indoor use only.",
        ],
        sample_text=f"{HEADER} / {cl} / {nm} / {ev}",
        personalization=f"Header title (e.g. SNOWPLOW ROADEO), the award line (e.g. GRAND CHAMPION, 1ST PLACE), "
                        f"the name and the event line, all engraved in bold capitals. Award line and name {SPEC.lines[0].cap} / {SPEC.lines[1].cap:.0f} mm caps, "
                        f"shrinking to 10 mm; event 10.5 mm condensed caps, shrinking to 10 mm, each line up to 176 mm (about "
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
        f"Niche list: snowplow roadeos (build_priority_61 rank 18; variant of the shared award plaque, "
        f"award_plaque_common.py). Price ${PRICE}.\n\n"
        f"Birch 3 board {BW:.0f} x {BH:.0f} mm; walnut 3.2 header ({HEADER}, {info['header'][0]} mm {info['header'][1]} "
        f"caps on the arc); orange cast acrylic plow truck {icon.shape.bounds[2]:.0f} x {icon.shape.bounds[3]:.0f} mm. "
        f"Engraving Outfit SemiBold capitals (OFL): name {caps['name'][0]} mm {caps['name'][1]}, award line "
        f"{caps['class_line'][0]} mm {caps['class_line'][1]}, event {caps['event'][0]} mm {caps['event'][1]}. Narrowest "
        f"engraved stroke {ms:.2f} mm, narrowest inner gap {mg:.2f} mm, narrowest cut web {mw:.2f} mm. Billed "
        f"engraving {eng:.2f} sq in.\n\n"
        f"## Cost (costing.py rates, Ponoko only + $50 floor)\n\n"
        f"Fab ${v:.2f}; unit cost batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; single unit "
        f"${c1:.2f}. Long ({A.norm(LONG['name'])} / {A.norm(LONG['class_line'])} / {LONG['header']}): fab ${vl:.2f}, "
        f"batch 10 ${cl10:.2f}, {(PRICE - cl10) / PRICE * 100:.1f}%. EXTRAS = {EXTRAS}.\n")
    return prod
