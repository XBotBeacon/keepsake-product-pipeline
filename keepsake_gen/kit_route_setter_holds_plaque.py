"""Niche kit (2027-11, climbing gyms): route setter of the year holds plaque (MODEL_QUEUE row 98, build_priority_70 #16).

Concept: 09_Ideabook/image_queue/out/concept/route-setter-holds-plaque/main.png: a portrait walnut plaque with four
generic colour acrylic climbing holds (yellow, blue, pink, green), each with a bolt hole, raised in a rising diagonal
line like a route across the top, and ROUTE SETTER / OF THE YEAR / MAYA ORTIZ / 2027 engraved below in bold capitals.

Overlap: climbing-hold-comp-trophy (an upright birch "wall" in a walnut base with ONE teal hold). This kit is a wall
plaque with a four-hold route. It reuses that kit's code READ-ONLY: the generic hold silhouette
(upright_icons/climbing_hold.svg via upright_trophy_common.load_icon, used for the blue and green holds; the yellow
and pink holds are drawn here with the same bulb + lobe + waist method as upright_icons/_draw_climbing_hold.py), the
TrophySpec / board_text flow layout (award_plaque_common lettering: Outfit SemiBold capitals, per-glyph bolding to
>= 2 mm strokes, 1.7 mm letter gaps, "cond" 0.8 width), the cost model (cost_rows / fab) and the min_stroke /
min_gap / min_web measures. Nothing shared is modified.

Parts (5 laser parts, 5 pieces, 5 materials, ONE Ponoko order, vendors {"*": "Ponoko"}):
  back    walnut 3.2, 200 x 270, R10 corners. Title line(s), name and year engraved; a 9.6 mm dark locating dot under
          each hold's bolt hole (shows through the hole, as in the concept, and centres the hold).
  hold_yellow / hold_blue / hold_pink / hold_green   colour cast acrylic 3 (one sheet colour each), ~44 x 32 mm
          generic holds with an 8 mm bolt hole, glued on (placement card + locating dots).
Bought: glue sachet, 4 felt dots (wall bumpers, lower back corners), self-adhesive sawtooth hanger (centred on the
back, 20 mm below the top edge), flat mailer + placement card.

Costing: costing.py Pololu-route rates as the Ponoko proxy (walnut_3 $8/sq ft; coloured cast acrylic 3 mm $6/sq ft
as acrylic_orange_3 / the art-league dabs, $0.15/in cut; engraving $1/sq in of bounding box), Ponoko $50 order floor.
Each hold colour is its own material key and is costed on its own bounding box x WASTE.

World: plaque hangs flat on a wall, centred on x = 0, bottom edge at z = 0, back face at y = 0, front toward -Y, mm.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402
from shapely.ops import polylabel, unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
import upright_trophy_common as U  # noqa: E402  (read-only reuse)
from builders import upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402
from upright_trophy_common import TLine, TrophySpec, min_gap, min_stroke, min_web  # noqa: E402,F401

SLUG = "route-setter-holds-plaque"
TITLE1, TITLE2, NAME, YEAR = "ROUTE SETTER", "OF THE YEAR", "MAYA ORTIZ", "2027"     # concept text
LONG = dict(title1="ROUTE SETTER", title2="OF THE YEAR", name="ALEXANDRA OKONKWO-VILLANUEVA", year="2027")
ALT = [dict(title1="HEAD SETTER", title2="OF THE YEAR", name="MAYA ORTIZ", year="2027"),
       dict(title1="10 YEARS SETTING", title2="", name="MAYA ORTIZ", year="2017 - 2027")]
PRICE = 85
CEILING = 106
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,'&-#/"

# ------------------------------------------------------------------ materials
MB = "walnut_3"
COLOUR_RATE = ("Ponoko", 6.0, 0.15, "ESTIMATE (as acrylic_orange_3: COSTING.md coloured cast acrylic 3 mm; Pololu-route "
               "cut rate as proxy)", "https://www.ponoko.com/laser-cutting/acrylic")
# own keys (another kit's render colour cannot leak in). Render keys reuse blender_build's existing acrylic finishes;
# route_setter_holds_plaque_blender.py re-tints them in this kit's .blend (pink has no stock render key).
HOLD_RENDER = {"yellow": "paint_yellow_photo", "blue": "paint_blue_photo", "pink": "paint_red_photo",
               "green": "paint_green_photo"}
HOLD_MATS = {}
for _c, _r in HOLD_RENDER.items():
    _k = f"rsh_acrylic_{_c}_3"
    model.MATERIALS.setdefault(_k, dict(t=3.0, label=f"Cast acrylic, {_c} 3 mm (Ponoko stock colour, gloss)",
                                        render=_r, laser=True))
    costing.RATES.setdefault(_k, COLOUR_RATE)
    HOLD_MATS[_c] = _k
TB = model.MATERIALS[MB]["t"]
TA = 3.0

# ------------------------------------------------------------------ dimensions (mm, board lower-left = 0, 0)
BW, BH, BR = 200.0, 270.0, 10.0
HOLD_EDGE = 9.0              # holds stay this far inside the board edge
HOLD_GAP = 6.0               # clear space between neighbouring holds
BOLT_D = 8.0                 # hole in each hold
DOT_D = BOLT_D + 1.6         # engraved locating dot under the hole (0.8 mm placement tolerance all round)
HANGER_DROP = 20.0

# hold: colour, centre on the board, rotation (deg CCW), shape source
HOLDS = [("yellow", (37.0, 157.0), 8.0, "tri_a"),
         ("blue", (79.0, 187.0), -15.0, "trophy"),
         ("pink", (124.0, 215.0), -10.0, "tri_b"),
         ("green", (162.0, 243.0), 15.0, "trophy_m")]

SPEC = TrophySpec(
    SLUG, W=BW, H=BH, outline="rect", corner_r=0.0,
    lines=[TLine("title1", 17.0, 10.0, 104.0, ("wide", "cond"), max_chars=18),
           TLine("title2", 17.0, 10.0, gap=8.0, required=False, max_chars=18),
           TLine("name", 21.0, 10.0, gap=9.0, wrap=True, max_chars=30),
           TLine("year", 18.0, 10.0, gap=10.0, max_chars=14)],
    EDGE=12.0, CLEAR=6.0, LINE_CLEAR=3.0, dots=False, price=PRICE,
    hw_cost=0.65,           # ESTIMATE: glue sachet 0.30, 4 felt dots 0.20, self-adhesive sawtooth hanger 0.15
    box_cost=1.95)          # ESTIMATE: 300 x 230 flat kraft mailer + stiffener 1.65, printed placement card 0.30
EXTRAS = (round(SPEC.hw_cost + SPEC.box_cost, 2), "glue sachet, 4 felt dots, self-adhesive sawtooth hanger, "
          "300 x 230 flat mailer + stiffener + placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
BUDGET_STEPS = (1.0, 0.94, 0.88, 0.82)


# ------------------------------------------------------------------ holds
def _blob(circles, waist=None, rnd=4.0):
    g = unary_union([Point(x, y).buffer(r, quad_segs=48) for x, y, r in circles]).convex_hull
    if waist:
        g = g.difference(Point(waist[:2]).buffer(waist[2], quad_segs=64))
    g = g.buffer(rnd, join_style=1).buffer(-rnd, join_style=1)
    return g


def hold_outline(kind):
    """Generic hold silhouette (no hole), lower-left at 0, 0, and the bolt-hole centre in the same frame."""
    if kind in ("trophy", "trophy_m"):
        g, meta = U.load_icon("climbing-hold")          # read-only: the comp trophy's generic hold (49.5 x 35)
        g = Polygon(g.exterior)                          # its 8 mm hole is re-cut below
        bx, by = meta["bolt"][:2]
        g = affinity.scale(g, 0.9, 0.9, origin=(0, 0))
        bx, by = bx * 0.9, by * 0.9
        if kind == "trophy_m":                           # mirrored: lobe up-left, the green hold
            g = affinity.scale(g, -1, 1, origin=(0, 0))
            bx = -bx
    elif kind == "tri_a":                                # rounded pear-triangle (yellow)
        g = _blob([(13.0, 12.0, 12.0), (33.0, 19.0, 10.5), (31.0, 5.5, 5.5)], waist=(24.0, 44.0, 16.0))
        bx, by = 15.0, 13.0
    else:                                                # rounded triangle pointing down-left (pink)
        g = _blob([(10.0, 8.0, 8.0), (31.0, 22.0, 11.5), (13.0, 24.0, 9.5)], waist=(42.0, 0.0, 12.0))
        bx, by = 19.0, 19.0
    x0, y0 = g.bounds[:2]
    return affinity.translate(g, -x0, -y0), (bx - x0, by - y0)


def holds_on_board():
    """[(colour, hold shape with hole, bolt centre (x, y))] in board coordinates."""
    out = []
    for colour, (cx, cy), rot, kind in HOLDS:
        g, (bx, by) = hold_outline(kind)
        c0 = ((g.bounds[0] + g.bounds[2]) / 2, (g.bounds[1] + g.bounds[3]) / 2)
        g = affinity.rotate(g, rot, origin=c0)
        b = affinity.rotate(Point(bx, by), rot, origin=c0)
        dx, dy = cx - c0[0], cy - c0[1]
        g = affinity.translate(g, dx, dy)
        b = (b.x + dx, b.y + dy)
        g = g.difference(Point(b).buffer(BOLT_D / 2, quad_segs=32)).simplify(0.02)
        out.append((colour, g, b))
    return out


def check_holds(holds, board):
    inner = board.buffer(-HOLD_EDGE)
    for i, (c, g, _) in enumerate(holds):
        if not inner.contains(g):
            raise ValueError(f"{c} hold within {HOLD_EDGE} mm of the board edge")
        for c2, g2, _ in holds[i + 1:]:
            if g.distance(g2) < HOLD_GAP - 1e-6:
                raise ValueError(f"{c} and {c2} holds {g.distance(g2):.1f} mm apart (< {HOLD_GAP})")


# ------------------------------------------------------------------ build
def _text(values, zone, k):
    return U.board_text(SPEC, values, zone, k)


def build(title1=TITLE1, title2=TITLE2, name=NAME, year=YEAR):
    """Personalised parts (back + 4 holds), components, info. Raises ValueError -> NEEDS_REVIEW."""
    vals = dict(title1=title1, title2=title2, name=name, year=year)
    for key, v in vals.items():
        bad = sorted({ch for ch in U.norm(v) if ch not in CHARS})
        if bad:
            raise ValueError(f"{key}: characters not engraveable: {''.join(bad)}")
    board = G.rrect(BW, BH, BR, res=16)
    holds = holds_on_board()
    check_holds(holds, board)
    zone = unary_union([Polygon(g.exterior) for _, g, _ in holds])
    dots = unary_union([Point(b).buffer(DOT_D / 2, quad_segs=24) for _, _, b in holds])
    for k in BUDGET_STEPS:
        text, caps = _text(vals, zone, k)
        eng = unary_union([text, dots])
        parts = _parts(board, eng, holds)
        v = U.fab(parts)
        if v <= SPEC.fab_max + 1e-9:
            break
    else:
        raise ValueError(f"parts cost ${v:.2f} > ${SPEC.fab_max:.2f} budget (50% margin at ${PRICE}) -> NEEDS_REVIEW")
    if not board.buffer(-SPEC.EDGE + 1e-6).contains(text):
        raise ValueError("engraving runs within 12 mm of the board edge")
    ms, mg = min_stroke(text), min_gap(text)
    mw = min(min_web(p.shape) for p in parts)
    mc = min(c[0] for c in caps.values() if c)
    if ms < U.MIN_STROKE - 1e-6 or mg < U.MIN_GAP - 1e-6:
        raise ValueError(f"engraving stroke {ms:.2f} / gap {mg:.2f} mm under 2 / 1.5 mm -> NEEDS_REVIEW")
    if mw < U.MIN_WEB - 1e-6:
        raise ValueError(f"web {mw:.2f} mm < 2 mm")
    if mc < 6.0:
        raise ValueError(f"text {mc:.1f} mm < 6 mm")
    hp = Pose((-20.0, 1.0, BH - HANGER_DROP - 8.0), (0.0, 0.0, 0.0))
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu", [hp],
                       note="included: self-adhesive sawtooth hanger"),
             Component("felt_dot", "cyl", (5.0, 1.5), "rubber",
                       [Pose((sx * (BW / 2 - 15.0), 0.0 + 0.0, 15.0), (90.0, 0.0, 0.0)) for sx in (-1, 1)],
                       note="included: felt bumper dots (lower back corners)")]
    return parts, comps, dict(stroke=ms, gap=mg, web=mw, text=mc, caps=caps, fab=v, k=k, holds=holds)


def _parts(board, eng, holds):
    x0 = -BW / 2
    parts = [Part("back", MB, board, engrave=eng, poses=[upright(x0, TB, 0.0)],
                  note=f"Walnut 3.2 back, {BW:.0f} x {BH:.0f}, R{BR:.0f} corners: title, name and year engraved, plus "
                       f"a {DOT_D:.1f} mm locating dot under each hold's bolt hole (per order).")]
    for colour, g, b in holds:
        hx, hy = g.bounds[:2]
        parts.append(Part(f"hold_{colour}", HOLD_MATS[colour], affinity.translate(g, -hx, -hy),
                          poses=[upright(x0 + hx, 0.0, hy)],
                          note=f"{colour.capitalize()} cast acrylic 3: generic climbing hold "
                               f"{g.bounds[2] - hx:.0f} x {g.bounds[3] - hy:.0f} mm, {BOLT_D:.0f} mm bolt hole. Glue on "
                               f"with the hole over its engraved dot ({b[0]:.0f} mm from the left edge, "
                               f"{BH - b[1]:.0f} mm below the top edge)."))
    return parts


def unit_cost(parts, n, price=PRICE):
    return U.unit_cost(SPEC, parts, n, price)


def budget_table():
    """Step-0 budget (markdown rows) from costing.py rates."""
    fee = PRICE * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fee, SPEC.fab_max


NOTES = """Niche list: climbing gyms / route setters (build_priority_70 #16, BUILD, $85 at ~57.0%, ceiling ${ceil}). Price ${price}.

**Design.** Walnut 3.2 back {bw:.0f} x {bh:.0f} mm (R{br:.0f}), portrait. Four generic colour cast-acrylic climbing holds (3 mm, one piece each, 8 mm bolt hole) rise in a diagonal "route" across the top: yellow, blue, pink, green. Blue and green reuse the climbing-hold-comp-trophy hold silhouette (scaled 0.9, green mirrored); yellow and pink are drawn with the same bulb / lobe / waist method. A {dot:.1f} mm dark dot is engraved under each bolt hole: it shows through the hole like the concept and centres the hold. Below, engraved in Outfit SemiBold capitals (award-plaque engine, per-glyph bolding): title line 1 ({t1}), optional title line 2 ({t2}), name ({nm}) and year ({yr}).

**Hanging.** Self-adhesive sawtooth hanger centred on the back, {hd:.0f} mm below the top edge (single 3.2 mm board: no keyhole); 2 felt dots on the lower back corners as wall bumpers (2 spare). Also leans on a shelf. Indoor use.

**Vendor.** Ponoko only, one order (walnut back + four 3 mm acrylic colours = 5 materials), vendors {{"*": "Ponoko"}}. Costed at costing.py's Pololu-route rates as the Ponoko proxy; each acrylic colour on its own bounding box x WASTE.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> title line(s), name, year -> `personalize.py --csv` writes the back file (holds are standard files) and the packing slip | Store automation | Anything that fails the fit / stroke / gap / web / cost checks goes to NEEDS_REVIEW.csv |
| Cut + engrave the walnut back, cut the 4 acrylic holds | Ponoko (one order) | Finished off the laser |
| Glue sachet, felt dots, sawtooth hanger, mailer, placement card | Hardware supplier, drop-shipped | Stock items; the card is generic (hold outlines in position) |
| Glue the 4 holds on, stick hanger + felt dots | Customer (~5 min + 1 h glue) | |
| Andrew touch | None in the routine flow | |
"""


@product
def route_setter_holds_plaque():
    parts, comps, info = build()
    assert info["stroke"] >= U.MIN_STROKE and info["gap"] >= U.MIN_GAP and info["web"] >= U.MIN_WEB
    caps = info["caps"]
    prod = Product(
        SLUG, "Route Setter Holds Plaque", PRICE, "award",
        f"Route setter of the year wall plaque, {BW:.0f} x {BH:.0f} x {TB + TA:.1f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): portrait walnut back with four raised yellow, blue, pink and green acrylic climbing "
        f"holds rising in a diagonal route, and \"{TITLE1}\" / \"{TITLE2}\" / \"{NAME}\" / \"{YEAR}\" engraved "
        f"below. Generic hold shapes.",
        parts, components=comps, camera="front_3q", stand="wall", priority=1,
        hardware=["Wood glue sachet (~3 ml; or clear gel super glue)",
                  "4 clear felt bumper dots (2 on the lower back corners, 2 spare)",
                  "Self-adhesive sawtooth hanger",
                  "Printed placement card (generic): the 4 hold outlines in position, full size"],
        assembly=[
            "Peel the protective film off both faces of each acrylic hold.",
            "Lay the walnut back face up. Each hold has a bolt hole; each has a dark dot engraved where it goes "
            "(the placement card shows which colour goes where: yellow lowest left, then blue, pink, green at the "
            "top right).",
            "Spread a thin film of glue on the back of a hold, 3 mm in from its edges and its hole, and press it "
            "down with the hole centred over its dot, turned to match the card. Wipe any squeeze-out at once. "
            "Repeat for the other three. Leave flat for 1 hour.",
            f"Stick the sawtooth hanger centred on the back, {HANGER_DROP:.0f} mm below the top edge, and two felt "
            "dots on the lower back corners. Hang on one nail. Indoor use only.",
        ],
        sample_text=f"{TITLE1} / {TITLE2} / {NAME} / {YEAR}",
        personalization="Title line 1 (ROUTE SETTER default; e.g. HEAD SETTER, 10 YEARS SETTING), optional title "
                        "line 2 (OF THE YEAR default; leave empty for a 3-line layout), name and year (or years). "
                        "Bold capitals; title 17 mm, name 21 mm, year 18 mm, each condensing / shrinking to 10 mm "
                        "if long. Anything that does not fit goes to review.",
    )
    prod._hw_cost = SPEC.hw_cost
    c10, v, fl = unit_cost(parts, 10)
    c1, _, _ = unit_cost(parts, 1)
    rows = U.cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    cut = sum(r["cut_in"] for r in rows)
    lp, _, linfo = build(**LONG)
    cl10, vl, fll = unit_cost(lp, 10)
    leng = sum(r["eng_sqin"] for r in U.cost_rows(lp))

    def cs(k, cc=caps):
        return f"{cc[k][0]:g} mm {cc[k][1]}" + (" (2 lines)" if cc[k][2] == 2 else "") if cc.get(k) else "none"
    tab = "\n".join(f"| {r['part']} | {r['qty']} | {r['material']} | ${r['mat']:.2f} | {r['cut_in']:.0f} in "
                    f"${r['cut']:.2f} | {r['eng_sqin']:.2f} sq in ${r['eng']:.2f} |" for r in rows)
    prod.process_notes = (
        NOTES.format(ceil=CEILING, price=PRICE, bw=BW, bh=BH, br=BR, dot=DOT_D, t1=cs("title1"), t2=cs("title2"),
                     nm=cs("name"), yr=cs("year"), hd=HANGER_DROP)
        + "\n## Parts cost (default)\n\n| Part | Qty | Material | Material | Cut | Engrave |\n|---|---|---|---|---|---|\n"
        + tab
        + f"\n\n## Cost (costing.py rates, Ponoko + $50 floor)\n\nDefault: fab ${v:.2f} (cut {cut:.0f} in, engraved "
          f"{eng:.2f} sq in), unit batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; single unit "
          f"${c1:.2f} ({(PRICE - c1) / PRICE * 100:.1f}%). Long name ({LONG['name']}, {cs('name', linfo['caps'])}): "
          f"fab ${vl:.2f}, engraved {leng:.2f} sq in, unit ${cl10:.2f}, margin **{(PRICE - cl10) / PRICE * 100:.1f}%**. "
          f"Floor at batch 10: ${v * 10:.0f} / ${vl * 10:.0f} of parts per order vs $50 ({'binding' if fl or fll else 'not binding'}). "
          f"build() refuses orders over ${SPEC.fab_max:.2f} fab. EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod


if __name__ == "__main__":
    fee, fmax = budget_table()
    print(f"fee {fee:.2f} fab_max {fmax:.2f}")
    for c, g, b in holds_on_board():
        print(c, [round(x, 1) for x in g.bounds], "web", round(min_web(g), 2), "cut mm", round(g.boundary.length))
    for case in (dict(), LONG, *ALT):
        p, _, info = build(**case)
        c10, v, fl = unit_cost(p, 10)
        rows = U.cost_rows(p)
        print(case or "default", {k: round(info[k], 2) for k in ("stroke", "gap", "web", "text")}, info["caps"],
              "k", info["k"])
        for r in rows:
            print(f"    {r['part']:12} mat {r['mat']:.2f} cut {r['cut_in']:.1f} in ${r['cut']:.2f} eng "
                  f"{r['eng_sqin']:.2f} sqin")
        print(f"   fab ${v:.2f} unit10 ${c10:.2f} margin {(PRICE - c10) / PRICE * 100:.1f}% floor {fl}")
