"""Niche kit (2027-02, truck driving championships): truck championship class plaque (MODEL_QUEUE row 74).

Lead kit of the shared award plaque (award_plaque_common.py, cluster C2 of build_priority_61): later variants only
add an icon file in award_icons/ and their own text / PlaqueSpec.

Concept: 09_Ideabook/image_queue/out/concept/truck-championship-class-plaque/main.png: a birch back (about
190 x 160 mm) with an arched top and concave notched shoulders and bottom corners, a curved walnut header band
engraved FIRST PLACE, the name engraved under it, a raised orange acrylic generic semi with twin trailers, and the
class and event lines engraved below ("Dale Ruiz" / "Twin Trailer Class" / "State Truck Driving 2027").

Parts (3 laser parts, 3 materials, 1 vendor: Ponoko, one order):
  board   birch 3, 190 x 160, arched top, notched corners. Name / class / event engraved (per order).      (Ponoko)
  header  walnut 3.2, curved band following the arch, title engraved on the arc (per order).                (Ponoko)
  icon    orange cast acrylic 3, semi + twin trailers 159 x 47, window / grille / arch / hub holes.          (Ponoko)
Bought: glue sachet, 4 felt dots, sawtooth hanger. The customer glues the header and icon on.

All lines are bold capitals (ALL CAPS accepted at planning, build_priority_61 rank 3): the concept's mixed-case
lines need ~14 mm caps to stay legible with 2 mm strokes and do not fit 190 mm. Class / event lines are set in the
condensed per-glyph mode of award_plaque_common (Outfit SemiBold, 0.8 width, A M W 4 8 & kept wider).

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

SLUG = "truck-championship-class-plaque"
HEADER = "FIRST PLACE"
HEADERS = ("FIRST PLACE", "SECOND PLACE", "THIRD PLACE", "GRAND CHAMPION", "BEST OF SHOW", "CLASS CHAMPION")
NAME, CLASS, EVENT = "Dale Ruiz", "Twin Trailer Class", "State Truck Driving 2027"     # concept text
ICON = "semi-twin"
PRICE = 74

SPEC = PlaqueSpec(
    SLUG, BW=200.0, BH=160.0, RISE=14.0, RN_TOP=10.0, RN_BOT=10.0, LIP=4.0, BAND_T=32.0, BAND_X0=6.0, BAND_IN_K=3.0,
    H_CAP=13.0, H_MIN=10.0, H_TRACK=1.7, H_ARC_K=2.5, H_W=150.0,
    lines=[Line("name", 12.0, 10.0, 102.0, 186.0, ("wide", "cond")),
           Line("class_line", 10.5, 10.0, 30.0, 186.0),
           Line("event", 10.5, 10.0, 14.0, 186.0)],
    icon_zone=(45.0, 97.5), icon_max_w=176.0, price=PRICE)

for _m in {A.icon_meta(n)["material"]: A.icon_meta(n) for n in A.icon_names()}.values():
    A.register_material(_m)      # colour acrylic rate via setdefault (costing.py not edited)

HW_COST, BOX = SPEC.hw_cost, SPEC.box_cost
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, 230 x 200 flat mailer + "
          "placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
FAB_MAX = SPEC.fab_max
MB, MW = SPEC.MB, SPEC.MW
tb = T(MB)
BW, BH = SPEC.BW, SPEC.BH

# long case of the brief: name and class shrink / condense, event as default
LONG = dict(name="Alejandro Villanueva", class_line="Straight Truck Class", event="State Truck Driving 2027",
            header="GRAND CHAMPION")


def build(name=NAME, class_line=CLASS, event=EVENT, header=HEADER, icon=ICON):
    """Personalised parts (board, header, icon). Raises ValueError -> NEEDS_REVIEW."""
    if icon not in A.icon_names():
        raise ValueError(f"icon must be one of {', '.join(A.icon_names())}")
    return A.build(SPEC, header, dict(name=name, class_line=class_line, event=event), icon)


def unit_cost(parts, n, price=PRICE):
    return A.unit_cost(SPEC, parts, n, price)


def cost_rows(parts):
    return A.cost_rows(parts)


@product
def truck_championship_class_plaque():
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
        SLUG, "Truck Championship Class Plaque", PRICE, "corporate",
        f"Truck driving championship award plaque, {BW:.0f} x {BH:.0f} x {tb + 3 + 0.2:.0f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): arched birch plaque with notched corners, a curved walnut header engraved "
        f"\"{HEADER}\", the name engraved under it, a raised orange acrylic semi with twin trailers, and the class "
        f"and event lines engraved below (\"{nm}\" / \"{cl}\" / \"{ev}\"). Hangs on a wall or stands on a shelf.",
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
            "Lay the placement card over the board and glue the orange truck centred between the name and the class "
            "line, wheels level. Use only a thin film of glue on the acrylic, kept 3 mm in from its edges and "
            "holes; wipe off any squeeze-out at once.",
            "Put a book on top for 1 hour. Wall: stick the sawtooth hanger centred on the back, about 30 mm below "
            "the top. Shelf: stick the felt dots on the back corners and lean it against the wall. Indoor use only.",
        ],
        sample_text=f"{HEADER} / {nm} / {cl} / {ev}",
        personalization=f"Header title (e.g. FIRST PLACE, SECOND PLACE, GRAND CHAMPION, BEST OF SHOW), the name, the "
                        f"class line and the event line, all engraved in bold capitals, plus the icon "
                        f"({', '.join(A.icon_names())}). Name {SPEC.lines[0].cap:.0f} mm caps, shrinking to 10 mm; "
                        f"class and event 10.5 mm condensed caps, shrinking to 10 mm, each line up to 176 mm (about "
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
        f"Niche list: truck driving championships (build_priority_61 rank 3; lead of the shared award plaque, "
        f"award_plaque_common.py). Price ${PRICE}.\n\n"
        f"Birch 3 board {BW:.0f} x {BH:.0f} mm; walnut 3.2 header ({HEADER}, {info['header'][0]} mm {info['header'][1]} "
        f"caps on the arc); orange cast acrylic semi {icon.shape.bounds[2]:.0f} x {icon.shape.bounds[3]:.0f} mm. "
        f"Engraving Outfit SemiBold capitals (OFL): name {caps['name'][0]} mm {caps['name'][1]}, class "
        f"{caps['class_line'][0]} mm {caps['class_line'][1]}, event {caps['event'][0]} mm {caps['event'][1]}. Narrowest "
        f"engraved stroke {ms:.2f} mm, narrowest inner gap {mg:.2f} mm, narrowest cut web {mw:.2f} mm. Billed "
        f"engraving {eng:.2f} sq in.\n\n"
        f"## Cost (costing.py rates, Ponoko only + $50 floor)\n\n"
        f"Fab ${v:.2f}; unit cost batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; single unit "
        f"${c1:.2f}. Long ({A.norm(LONG['name'])} / {A.norm(LONG['class_line'])} / {LONG['header']}): fab ${vl:.2f}, "
        f"batch 10 ${cl10:.2f}, {(PRICE - cl10) / PRICE * 100:.1f}%. EXTRAS = {EXTRAS}.\n")
    return prod
