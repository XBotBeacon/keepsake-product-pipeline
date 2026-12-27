"""Niche kit (school clubs / teachers, monthly awards): student of the month desk block (MODEL_QUEUE row 104,
build_priority_70 cluster C3 lead).

Concept: 09_Ideabook/image_queue/out/concept/club-student-of-month-block/main.png: a birch block with rounded top
corners standing in a slot-in birch foot; an arched walnut ribbon band with swallowtail tails across the upper middle
carries STUDENT OF THE MONTH; engraved below it the name (script in the concept) and the month (bold sans); an
engraved star with two rays each side at the top and a small star at the bottom; an engraved inset border line.

Parts (3 laser parts, 2 materials, 1 vendor: Ponoko, one order; upright and band per order, foot standard):
  upright  birch 3, 160 x 110 face, R14 top corners, two 22 mm tabs. Name, month, stars and rays engraved.
  band     walnut 3.2, arched ribbon with swallowtail tails (~190 x 32), title engraved on the arc. Glued on.
  foot     birch 3, 162 x 28, R6, two through-slots for the tabs.
Bought: glue sachet (band), 4 felt dots, flat mailer + stiffener, printed placement card.

Built on desk_block_common.py (shared desk-block layout: outline, slot-in foot, ribbon band, fitted lines, ornament
helpers, institution screen, Ponoko cost model). This module only supplies the spec, ornaments and default text.

Simplified from the concept for the 50% budget at <= $49 (see BUILD_NOTES.md Step 0): no inset border line (a thin
border is billed at 6x its ink, ~$4-6), name in bold capitals instead of script (the bundled scripts cannot hold
>= 2 mm strokes with >= 1.5 mm gaps), month in capitals (lower-case e / o counters close under 1.5 mm).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import desk_block_common as D  # noqa: E402
from model import Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "club-student-of-month-block"
TITLE, NAME, MONTH = "STUDENT OF THE MONTH", "Ava Morales", "October 2027"          # concept text
LONG = dict(title="READER OF THE MONTH", name="Isabella Martinez", month="FEBRUARY 2028")
PRICE = 49
RESEARCH_PRICE, CEILING = 39.0, 49.0
PACKS = ((10, 4.20), (12, 4.60))   # (awards, pack box + 10/12 tissue sleeves + one placement card) ESTIMATES


def ornaments(sp):
    cx = sp.W / 2
    g = [D.star(cx, 94.0, 6.6), D.star(cx, 12.0, 5.2)]
    for s in (-1, 1):
        g.append(D.ray(cx + s * 14.0, 95.5, 90 - s * 72, 8.0))      # upper ray, angled up-out
        g.append(D.ray(cx + s * 14.0, 88.0, 90 - s * 100, 8.0))     # lower ray, angled slightly down-out
    return unary_union(g)


SPEC = D.BlockSpec(
    slug=SLUG, W=160.0, H=110.0, outline="round_top", R=14.0, MU="birch_3", MF="birch_3",
    FW=162.0, FD=28.0, FR=6.0, SLOT_OFF=4.0, TAB_W=13.0, TAB_X=50.0, EDGE=6.0, CLEAR=3.0,
    band=D.Band(key="title", material="walnut_3", half=81.5, height=18.0, y_low=59.0, rise=2.5, tail_len=12.0,
                tail_h=13.0, tail_drop=6.0, tail_tilt=12.0, notch=6.0, cap=10.5, cmin=9.0, modes=("cond",),
                track=1.55, pad=2.5, order="cheap"),
    lines=[D.Line("name", 10.5, 9.0, 41.0, 138.0),
           D.Line("month", 9.0, 9.0, 24.0, 120.0, modes=("cond", "wide"), order="cheap", cap_max=10.5)],
    ornaments=ornaments, price=PRICE, hw_cost=0.50, box_cost=1.90, packs=PACKS)

EXTRAS = (round(SPEC.hw_cost + SPEC.box_cost, 2), "glue sachet, 4 felt dots, 200 x 150 flat mailer + stiffener, "
          "printed placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def build(title=TITLE, name=NAME, month=MONTH):
    """Personalised parts (upright, band) + standard foot. Raises ValueError -> NEEDS_REVIEW."""
    return D.build(SPEC, dict(title=title, name=name, month=month))


min_stroke, min_gap = D.min_stroke, D.min_gap      # personalization geometry checks


NOTES = """Niche list: school clubs / teachers, monthly student awards (build_priority_70 cluster C3 lead, BUILD-AT-PRICE). Research retail ${research:.0f} fails (pre-screen 31.9%); ceiling ${ceil:.0f}. Price ${price}; lowest price clearing 50% at batch 10 with the default text: ${lp}, long text ${lpl}.

**Design.** A birch 3 upright ({w:.0f} x {h:.0f} mm face, R{r:.0f} top corners) stands in a slot-in birch 3 foot ({fw:.0f} x {fd:.0f} mm; two {tw:.0f} mm tabs drop through two slots, wider ledge in front). An arched walnut ribbon band ({bw:.0f} x {bh:.0f} mm, swallowtail tails reaching past both sides) is glued across the upper middle with the title engraved on its arc ({tcap}). Engraved on the birch in Outfit SemiBold capitals (award-plaque engine, per-glyph bolding to >= 2 mm strokes): the name ({ncap}) and the month ({mcap}); a rounded star with two tapered rays each side above the band and a small star at the bottom. No border, crest, mascot or school name.

**Cost layout.** Each text line is one tight billed block, lines >= 5 mm apart; stars and rays are separate small blocks. No border line (billed at 6x its ink). Title engraved on the band (cheaper than cutting it as stencil letters, ~$4 of cut length).

**Vendor.** Ponoko only, one order (birch upright + foot, walnut band), vendors {{"*": "Ponoko"}}. Costed at costing.py's Pololu-route rates as the Ponoko proxy (birch_3 $3/sq ft, walnut_3 $8/sq ft, $0.15/in cut, $1/sq in engraving), $50 floor per order.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> title, name, month -> `personalize.py --csv` writes the upright and band files (foot is a standard file) and the packing slip | Store automation | Fit / stroke / gap / web / cost failures and any school, team or mascot name go to NEEDS_REVIEW.csv |
| Cut + engrave birch upright and walnut band, cut the birch foot | Ponoko (one order; class packs = one order per pack) | Finished off the laser |
| Glue sachet, felt dots, mailer, placement card | Hardware supplier, drop-shipped | Stock items; the card is generic (band outline in position) |
| Glue the band on, felt dots under the foot, push the tabs into the foot | Customer (~3 min + 1 h glue) | |
| Andrew touch | None in the routine flow | Review only for NEEDS_REVIEW orders |
"""


def report():
    parts, comps, info = build()
    lp_parts, _, linfo = build(**LONG)
    c10, v = D.unit_cost(SPEC, parts, 10)
    c1, _ = D.unit_cost(SPEC, parts, 1)
    cl10, vl = D.unit_cost(SPEC, lp_parts, 10)
    packs = []
    for units, box_ in PACKS:
        pp = D.lowest_pack_price(SPEC, lp_parts, units, box_)
        pp = int(pp // 10 * 10 + 9) if pp % 10 else pp + 9      # round up to a ...9 price
        cd = D.pack_cost(SPEC, parts, units, box_, pp)
        cl = D.pack_cost(SPEC, lp_parts, units, box_, pp)
        packs.append((units, pp, cd, cl))
    return parts, comps, info, linfo, lp_parts, (c10, v, c1, cl10, vl), packs


@product
def club_student_of_month_block():
    parts, comps, info, linfo, lp_parts, (c10, v, c1, cl10, vl), packs = report()
    up, band, foot = parts
    caps, lcaps = info["caps"], linfo["caps"]

    def cs(k, cc=caps):
        return f"{cc[k][0]:g} mm {cc[k][1]}"
    prod = Product(
        SLUG, "Student of the Month Desk Block", PRICE, "school",
        f"Student of the month desk award, {SPEC.W:.0f} x {SPEC.H + SPEC.tf:.0f} mm on a {SPEC.FW:.0f} x "
        f"{SPEC.FD:.0f} mm foot ({SPEC.W / 25.4:.1f} x {(SPEC.H + SPEC.tf) / 25.4:.1f} in): engraved birch block "
        f"with rounded top corners and an arched walnut ribbon band engraved \"{TITLE}\", the name and month "
        f"engraved below, stars and rays; stands in a slot-in birch foot.",
        parts, components=comps, camera="front_3q", stand="table", lean=0.0, priority=1,
        hardware=["Wood glue sachet (~2 ml, band to block)",
                  "4 clear felt bumper dots (under the foot)",
                  "Printed placement card (generic): band outline in position, full size"],
        assembly=[
            "Lay the birch block face up and lay the placement card on it, edges together.",
            "Spread a thin film of glue on the back of the walnut band, 3 mm in from its edges (body only, not the "
            "tails), slide the card out and press the band in place: centred, tails reaching past both sides, the "
            "middle of its lower edge 59 mm above the block's bottom edge (the top of the foot). Put a book on it "
            "for 1 hour.",
            "Stick a felt dot under each corner of the foot.",
            "Push the block's two tabs down through the foot's slots, the engraved face toward the wider front "
            "ledge. A drop of glue in each slot makes it permanent.",
        ],
        sample_text=f"{TITLE} / {NAME.upper()} / {MONTH.upper()}",
        personalization="Title (default STUDENT OF THE MONTH; any '<WORD> OF THE MONTH / WEEK / YEAR', e.g. READER "
                        "OF THE MONTH), name (up to 20 characters), month (up to 16, e.g. OCTOBER 2027). Bold "
                        "capitals; lines condense and shrink to fit. School, team and mascot names are not engraved.",
    )
    rows = D.cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    eng_l = sum(r["eng_sqin"] for r in D.cost_rows(lp_parts))
    cut = sum(r["cut_in"] for r in rows)
    tab = "\n".join(f"| {r['part']} | {r['qty']} | {r['material']} | ${r['mat']:.2f} | {r['cut_in']:.1f} in "
                    f"${r['cut']:.2f} | {r['eng_sqin']:.2f} sq in ${r['eng']:.2f} |" for r in rows)
    bb = band.shape.bounds
    ptxt = "; ".join(f"{u}-pack ${p} (${p / u:.2f}/award): default {(p - cd) / p * 100:.1f}%, long "
                     f"{(p - cl) / p * 100:.1f}%" for u, p, cd, cl in packs)
    prod.process_notes = (
        NOTES.format(research=RESEARCH_PRICE, ceil=CEILING, price=PRICE, lp=D.lowest_price(SPEC, parts),
                     lpl=D.lowest_price(SPEC, lp_parts), w=SPEC.W, h=SPEC.H, r=SPEC.R, fw=SPEC.FW, fd=SPEC.FD,
                     tw=SPEC.TAB_W, bw=bb[2], bh=bb[3], tcap=cs("title"), ncap=cs("name"), mcap=cs("month"))
        + "\n## Parts cost (default)\n\n| Part | Qty | Material | Material | Cut | Engrave |\n|---|---|---|---|---|---|\n"
        + tab
        + f"\n\n## Cost (costing.py rates x quantity, Ponoko + $50 floor)\n\nDefault: fab ${v:.2f}, unit batch 10 "
          f"${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; single unit ${c1:.2f} "
          f"({(PRICE - c1) / PRICE * 100:.1f}%). Long ({LONG['title']} / {LONG['name'].upper()} "
          f"({cs('name', lcaps)}) / {LONG['month']}): fab ${vl:.2f}, unit ${cl10:.2f}, margin "
          f"**{(PRICE - cl10) / PRICE * 100:.1f}%**. Floor at batch 10: ${v * 10:.0f} / ${vl * 10:.0f} of parts per "
          f"order vs $50 (not binding). Engraved {eng:.2f} sq in (long {eng_l:.2f}), cut {cut:.1f} in. "
          f"Class packs (one Ponoko order per pack, one pack box, one card fee): {ptxt}. EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod


if __name__ == "__main__":
    import time
    t0 = time.time()
    parts, comps, info, linfo, lp_parts, (c10, v, c1, cl10, vl), packs = report()
    for nm, p, inf in (("default", parts, info), ("long", lp_parts, linfo)):
        print(nm, {k: (round(x, 2) if isinstance(x, float) else x) for k, x in inf.items()})
        for r in D.cost_rows(p):
            print("   ", r["part"], r["qty"], f"mat {r['mat']:.2f} cut {r['cut_in']:.1f} in ${r['cut']:.2f} eng "
                  f"{r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
        c, f = D.unit_cost(SPEC, p, 10)
        print(f"   fab ${f:.2f} unit10 ${c:.2f} margin {(PRICE - c) / PRICE * 100:.1f}% lowest price "
              f"{D.lowest_price(SPEC, p)}  fab_max ${D.fab_max(SPEC):.2f}")
    print("packs", [(u, p, round((p - cd) / p * 100, 1), round((p - cl) / p * 100, 1)) for u, p, cd, cl in packs])
    for case in (dict(title="READER OF THE MONTH", name="Li Wu", month="MAY 2027"),
                 dict(title="ATHLETE OF THE MONTH", name="Jordan Smith", month="2027-2028")):
        p, _, inf = build(**case)
        print(case, inf["caps"], f"fab {D.fab(p):.2f}")
    for bad in (dict(name="Lincoln High Eagles"), dict(title="STUDENT OF THE MONTH", name="Ava", month="Oak Academy")):
        try:
            build(**bad)
            print("NOT REJECTED", bad)
        except ValueError as e:
            print("rejected:", e)
    print(f"{time.time() - t0:.0f} s")
