"""Niche kit (2027-01, climbing / bouldering competitions): climbing hold comp trophy (MODEL_QUEUE row 84).

LEAD KIT of the shared upright trophy (upright_trophy_common.py): an engraved birch upright with one raised
colour-acrylic icon, standing in a slotted walnut base. Later variants (tattoo convention, lineworker rodeo, latte
art ...) add an icon to upright_icons/ and a kit file like this one with their own TrophySpec and text.

Concept: 09_Ideabook/image_queue/out/concept/climbing-hold-comp-trophy/main.png: a birch "climbing wall" upright
(vertical left side, a facet up to a long sloping top ending in a peak at the top right, a notch on the right edge)
engraved with bolt-hole dots and "1ST" / "YOUTH B" / "BOULDER 2027", one raised teal generic climbing hold with a
black bolt, in a slotted walnut base. Ranking: build_priority_70.csv row 2 (BUILD, $49, ceiling about $61).

Parts (3 laser parts, 3 materials, ONE Ponoko order, vendors {"*": "Ponoko"}):
  upright   birch 3, 120 x 160 mm above the base + 50 x 6.1 mm tab. Text, 3 mm bolt-hole dots (square 20 mm grid,
            dropped near the edge / text / hold) and the bolt head under the hold's bolt hole engraved (per order).
  icon      teal cast acrylic 3, generic hold 45 x 42 mm (drawn 50 x 35, rotated 16 deg), 8 mm bolt hole.
  base_top  walnut 6.4, 132 x 50 mm, R6 corners, 50.6 x 3.15 mm through-slot (snug on 3 mm birch).
Bought: wood-glue sachet, 4 felt dots. The customer glues the tab into the slot and the hold over the bolt head.

Costing: costing.py Pololu-route rates as the Ponoko proxy, Ponoko $50 order floor; acrylic_teal_3 assumed at the
coloured-acrylic rate used for acrylic_orange_3 ($6/sq ft, $0.15/in), added with setdefault from icons.json.

World: base centred on the origin, bottom at z = 0, front toward -Y; the upright stands at y = 0.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import costing  # noqa: E402
import upright_trophy_common as U  # noqa: E402
from model import Product  # noqa: E402
from products import product  # noqa: E402
from upright_trophy_common import TLine, TrophySpec, min_gap, min_stroke, min_web  # noqa: E402,F401

SLUG = "climbing-hold-comp-trophy"
PLACING, DIVISION, EVENT = "1ST", "YOUTH B", "BOULDER 2027"            # concept text
LONG = dict(placing="2ND", division="OPEN WOMENS", event="SPRING BOULDER 2027")
ICON = "climbing-hold"
PRICE = 49

SPEC = TrophySpec(
    SLUG, W=120.0, H=160.0, outline="facet", corner_r=1.5,
    lines=[TLine("placing", 21.0, 10.0, 71.0, ("wide", "cond"), max_chars=10),
           TLine("division", 12.0, 10.0, gap=6.5, wrap=True, max_chars=22),
           TLine("event", 11.0, 10.0, gap=7.5, wrap=True, max_chars=30)],
    icon_xy=(66.0, 119.5), icon_rot=16.0, icon_max=(60.0, 50.0), icon_layers=1,
    dots=True, dot_d=3.0, dot_pitch=(20.0, 20.0), dot_origin=(10.0, 7.0), dot_stagger=False,
    tab_w=50.0, base_L=132.0, base_D=50.0, base_R=6.0, base_layers=(("walnut_6", True),),
    price=PRICE, hw_cost=0.50, box_cost=1.90)

U.register_material(U.icon_meta(ICON))       # teal acrylic rate via setdefault (costing.py not edited)
EXTRAS = (round(SPEC.hw_cost + SPEC.box_cost, 2), "wood-glue sachet, 4 felt dots, 180 x 140 x 40 kraft kit box + "
          "stiffener + placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def build(placing=PLACING, division=DIVISION, event=EVENT, icon=ICON):
    """Personalised parts (upright, icon, base). Raises ValueError -> NEEDS_REVIEW."""
    if icon not in U.icon_names():
        raise ValueError(f"icon must be one of {', '.join(U.icon_names())}")
    return U.build(SPEC, dict(placing=placing, division=division, event=event), icon)


def unit_cost(parts, n, price=PRICE):
    return U.unit_cost(SPEC, parts, n, price)


@product
def climbing_hold_comp_trophy():
    parts, comps, info = build()
    m = dict(stroke=info["stroke"], gap=info["gap"], web=min(min_web(p.shape) for p in parts))
    assert m["stroke"] >= U.MIN_STROKE, f"engraved stroke {m['stroke']:.2f} mm < 2 mm"
    assert m["gap"] >= U.MIN_GAP, f"inner gap {m['gap']:.2f} mm < 1.5 mm"
    assert m["web"] >= U.MIN_WEB, f"web {m['web']:.2f} mm < 2 mm"
    st = info["stability"]
    caps = info["caps"]
    W, H, bh = SPEC.W, SPEC.H, SPEC.base_h
    prod = Product(
        SLUG, "Climbing Hold Comp Trophy", PRICE, "award",
        f"Climbing / bouldering competition trophy, {SPEC.base_L:.0f} x {SPEC.base_D:.0f} x {H + bh:.0f} mm tall "
        f"({SPEC.base_L / 25.4:.1f} x {SPEC.base_D / 25.4:.1f} x {(H + bh) / 25.4:.1f} in): a faceted birch "
        f"\"climbing wall\" upright engraved with bolt-hole dots and the placing, division and event "
        f"(\"{PLACING}\" / \"{DIVISION}\" / \"{EVENT}\"), a raised teal acrylic climbing hold with an engraved bolt "
        f"showing through its bolt hole, standing in a slotted walnut base. Generic hold shape.",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt dots (under the base)",
                  "Printed placement card (generic) showing the hold position full size"],
        assembly=[
            "Dry-fit the upright's tab into the walnut base slot from above: the shoulders sit flat on the base, "
            "the upright stands square. Take it out again.",
            "Run a thin bead of glue along both faces of the tab, push it fully into the slot and wipe off any "
            "squeeze-out with a damp cloth. Check it stands square, leave it 30 minutes.",
            "Lay the placement card over the upright. Glue the teal hold with its hole centred over the engraved "
            "bolt head (lobe pointing up to the right). Use a thin film of glue kept 3 mm in from the hold's "
            "edges and hole; wipe off any squeeze-out at once. Leave it flat for 1 hour.",
            "Stick the 4 felt dots under the base corners. Indoor use only.",
        ],
        sample_text=f"{PLACING} / {DIVISION} / {EVENT}",
        personalization=f"Placing (e.g. 1ST, 2ND, 3RD, CHAMPION), division (e.g. YOUTH B, OPEN WOMENS) and event + "
                        f"year (e.g. BOULDER 2027), engraved in bold capitals. Placing {SPEC.lines[0].cap:.0f} mm, "
                        f"division {SPEC.lines[1].cap:.0f} mm, event {SPEC.lines[2].cap:.0f} mm, each shrinking to "
                        f"10 mm (condensed if needed); a long event line breaks onto 2 lines. Longer text or an "
                        f"order over the cost budget goes to review.",
    )
    prod._hw_cost = SPEC.hw_cost
    c10, v, fl = unit_cost(parts, 10)
    c1, _, _ = unit_cost(parts, 1)
    rows = U.cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    lp, _, linfo = build(**LONG)
    cl10, vl, fll = unit_cost(lp, 10)
    leng = sum(r["eng_sqin"] for r in U.cost_rows(lp))
    icon = parts[1]
    prod.process_notes = (
        f"Niche list: climbing / bouldering competitions (build_priority_70 row 2; lead of the shared upright "
        f"trophy, upright_trophy_common.py). Price ${PRICE}.\n\n"
        f"Birch 3 upright {W:.0f} x {H:.0f} mm above the base ('facet' outline) with a {SPEC.tab_w:.0f} x "
        f"{SPEC.tab_d:.1f} mm tab; teal cast acrylic hold {icon.shape.bounds[2]:.0f} x {icon.shape.bounds[3]:.0f} mm "
        f"with an 8 mm bolt hole; walnut 6.4 base {SPEC.base_L:.0f} x {SPEC.base_D:.0f} mm, slot "
        f"{SPEC.tab_w + 0.6:.1f} x 3.15 mm. Engraving Outfit SemiBold capitals (OFL): placing {caps['placing'][0]} mm "
        f"{caps['placing'][1]}, division {caps['division'][0]} mm {caps['division'][1]}, event {caps['event'][0]} mm "
        f"{caps['event'][1]}; {info['n_dots']} bolt-hole dots of {SPEC.dot_d:.0f} mm; bolt head 8.8 mm with a hex "
        f"socket under the hold's hole. Narrowest stroke {m['stroke']:.2f} mm, narrowest inner gap {m['gap']:.2f} mm, "
        f"narrowest cut web {m['web']:.2f} mm. Billed engraving {eng:.2f} sq in.\n\n"
        f"Stability: {st['mass_g']:.0f} g, centre of mass {st['cog_z']} mm up; tips only past {st['tip_front']} deg "
        f"forward / {st['tip_back']} deg back (base depth / overall height {st['depth_to_height']}).\n\n"
        f"## Cost (costing.py rates, Ponoko only + $50 floor)\n\n"
        f"Fab ${v:.2f}; unit cost batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%** (floor "
        f"{'binding' if fl else 'not binding'}); single unit ${c1:.2f}. Long ({LONG['placing']} / {LONG['division']} / "
        f"{LONG['event']}, event on 2 lines): fab ${vl:.2f}, engraving {leng:.2f} sq in, batch 10 ${cl10:.2f}, "
        f"{(PRICE - cl10) / PRICE * 100:.1f}%. build() refuses orders over ${SPEC.fab_max:.2f} fab. EXTRAS = {EXTRAS}.\n")
    return prod
