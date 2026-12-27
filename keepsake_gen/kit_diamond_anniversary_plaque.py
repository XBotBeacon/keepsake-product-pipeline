"""Niche kit (2026-12, anniversary): diamond (60th) anniversary plaque (MODEL_QUEUE row 94, build_priority_70 row 11).

Concept: 09_Ideabook/image_queue/out/concept/diamond-anniversary-plaque/main.png: a walnut cartouche plaque
(raised centre crest, concave scallops to rounded shoulders, bulging sides, broad convex bottom with small notches
near the lower corners) with a raised clear acrylic faceted diamond sitting on the crest, engraved facet lines,, and three bold engraved lines below it: 60 YEARS / RUTH & WALTER / MARRIED 1967.

Parts (2 laser parts, 2 materials, 1 vendor: Ponoko, one order):
  back     walnut 3.2, 220 x 170 cartouche outline. Number / names / MARRIED year engraved below the diamond. (Ponoko)
  diamond  clear cast acrylic 3, 96 x 65 mm, facet lines engraved (frosted) on its front face, 2.2 mm; seated
           fully on the crest with ~8-10 mm of walnut above its table.                                 (Ponoko)
Bought: 4 ultra-clear glue dots, 4 felt dots, self-adhesive sawtooth hanger, printed placement card, flat mailer.
Hanging: self-adhesive sawtooth hanger centred on the back 22 mm below the crest (a keyhole needs a recess deeper than a
single 3.2 mm board; a nail-on sawtooth's brads would go through it). Felt dots let it lean on a shelf like the concept.

Lettering engine (glyph / run / flat_line / candidates) and min_stroke / min_gap / min_web are imported from
award_plaque_common.py (read-only use; it registers no product). The engraved border line in the concept is left
off: as a 2 mm raster stroke round the whole board it would bill ~13 sq in on its own (costing.engrave_sqin).

World: back centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from award_plaque_common import (candidates, flat_line, line_width, min_gap, min_stroke,  # noqa: E402,F401
                                 min_web, norm)
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "diamond-anniversary-plaque"
NUMBER, NAMES, YEAR = "60", "Ruth & Walter", "1967"          # concept text
LONG = dict(number="60", names="Elizabeth & Bartholomew", year="1966")
PRICE = 69
MARKET, CEILING = "$22-80", 80.0

MB, MD = "walnut_3", "acrylic_clear_3"     # both have costing.py rates (Pololu-route proxy for Ponoko)
tb, td = T(MB), T(MD)

# ------------------------------------------------------------------ dimensions (mm)
BW, BH = 220.0, 180.0
# cartouche outline: a polar superellipse with a raised centre crest, concave scallops down to the shoulders, bulging
# sides, a broad convex bottom and small concave notches near the lower corners (see back_shape)
# wide calm oval: crest arc ~59% of the width, short scallops, shoulders ~20 mm below the crest top
CART = dict(a=100.0, b=82.0, n=2.8, crest=8.0, crest_s=34.0, sc=6.0, sc_at=43.0, sc_s=4.0, sh=11.0, sh_at=60.0,
            sh_s=9.0, bot=6.0, bot_s=35.0, ln=7.0, ln_at=60.0, ln_s=4.0, side=5.0, side_s=25.0)
EDGE = 8.0                # engraving keeps this far inside the board outline
CLEAR = 4.0               # engraving keeps this far from the diamond
HANGER_DROP = 22.0

# diamond (board coordinates, x = 0 at the board's left edge)
DW, TABLE_W = 96.0, 62.0  # girdle width (44% of the board), table width
CROWN, D_H = 18.0, 65.0   # girdle 18 below the table, point 65 below it
OVERHANG = -11.0          # table 11 mm below the board's top (~8.7 mm of walnut above its corners): the diamond sits fully inside the crest (concept)
D_TOP = BH + OVERHANG     # table line (board coordinates)
FACET_W = 2.2             # engraved facet-line width (rule >= 2 mm)
CROWN_G = 0.80            # crown chevrons meet the girdle at +-CROWN_G * DW / 2 and at the centre ...
CROWN_T = 0.40            # ... and the table at +-CROWN_T * DW / 2
PAV_G = 0.42              # pavilion lines leave the girdle at +-PAV_G * DW / 2 and meet at the point
GLUE_R = 3.0              # 6 mm glue dots; GLUE_AT = fractions down the pavilion lines where they go
GLUE_AT = (0.25, 0.62)
MIN_GLUE_OVERLAP = 0.999  # the whole diamond sits on the board

MIN_STROKE, MIN_GAP, MIN_WEB, MIN_TEXT = 2.0, 1.5, 2.0, 6.0

# lines: key, nominal cap, min cap, baseline at nominal cap, max width, fit modes
# (24 / 15 / 12 mm caps were tried: worst-case names then bill $30.78 of parts = 48.1% at $69, needing $72-74;
#  the price rise was only cleared for facet / outline cost, so the caps stay 22 / 14 / 11 and the lines spread out)
LINES = [("number", 22.0, 18.0, 78.0, 180.0, ("wide",)),
         ("names", 14.0, 10.0, 58.0, 196.0, ("wide", "cond")),
         ("year", 11.0, 11.0, 35.0, 160.0, ("wide",))]

NAMES_WIDE_W, NAMES_COND_CAP = 186.0, 13.0    # see names_candidates()

HW_COST = 0.85      # ESTIMATE: 4 ultra-clear glue dots 0.20, 4 felt dots 0.20, self-adhesive sawtooth 0.15, card 0.30
BOX = 1.85          # ESTIMATE: 280 x 220 flat kraft mailer + stiffener
EXTRAS = (round(HW_COST + BOX, 2), "4 ultra-clear glue dots, 4 felt dots, self-adhesive sawtooth hanger, "
          "printed placement card, 280 x 220 flat mailer + stiffener")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0


# ------------------------------------------------------------------ shapes
def _bump(x, s):
    return math.exp(-0.5 * (x / s) ** 2)


def _angd(a, b):
    return (a - b + 180.0) % 360.0 - 180.0


def back_shape(P=CART, res=1440):
    """Cartouche outline, 0..BW x 0..BH: radius of a superellipse (centre of the box) in each direction, plus a crest
    bump at 90 deg, scallop dips at 90 +- sc_at, shoulder bumps at 90 +- sh_at, a broad bottom bulge, lower-corner notch dips at 270 +- ln_at and
    a slight side bulge; then scaled to exactly BW x BH. Smooth everywhere (no sharp cusps for the laser)."""
    pts = []
    for i in range(res):
        t = 360.0 * i / res
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        r = (abs(c / P["a"]) ** P["n"] + abs(s / P["b"]) ** P["n"]) ** (-1.0 / P["n"])
        r += P["crest"] * _bump(_angd(t, 90), P["crest_s"])
        r -= P["sc"] * (_bump(_angd(t, 90 - P["sc_at"]), P["sc_s"]) + _bump(_angd(t, 90 + P["sc_at"]), P["sc_s"]))
        r += P["bot"] * _bump(_angd(t, 270), P["bot_s"])
        r -= P["ln"] * (_bump(_angd(t, 270 - P["ln_at"]), P["ln_s"]) + _bump(_angd(t, 270 + P["ln_at"]), P["ln_s"]))
        r += P["side"] * (_bump(_angd(t, 0), P["side_s"]) + _bump(_angd(t, 180), P["side_s"]))
        r += P.get("sh", 0.0) * (_bump(_angd(t, 90 - P.get("sh_at", 60.0)), P.get("sh_s", 8.0))
                                 + _bump(_angd(t, 90 + P.get("sh_at", 60.0)), P.get("sh_s", 8.0)))
        pts.append((r * c, r * s))
    g = Polygon(pts).buffer(0)
    x0, y0, x1, y1 = g.bounds
    g = affinity.scale(g, BW / (x1 - x0), BH / (y1 - y0), origin=(x0, y0))
    return affinity.translate(g, -x0, -y0).simplify(0.02)


def diamond_pts(cx=BW / 2):
    yg, yp = D_TOP - CROWN, D_TOP - D_H
    h = DW / 2
    return dict(tl=(cx - TABLE_W / 2, D_TOP), tr=(cx + TABLE_W / 2, D_TOP), gl=(cx - h, yg), gr=(cx + h, yg),
                pt=(cx, yp), cgl=(cx - CROWN_G * h, yg), cgr=(cx + CROWN_G * h, yg), gc=(cx, yg),
                ctl=(cx - CROWN_T * h, D_TOP), ctr=(cx + CROWN_T * h, D_TOP),
                pl=(cx - PAV_G * h, yg), pr=(cx + PAV_G * h, yg))


def diamond_shape():
    p = diamond_pts()
    g = Polygon([p["tl"], p["tr"], p["gr"], p["pt"], p["gl"]])
    return g.buffer(-0.6, join_style=1).buffer(0.6, join_style=1)      # 0.6 mm corner radius (no sharp tips)


def facet_lines():
    """Frosted facet lines on the diamond's front: girdle; crown chevrons girdle-table-centre-table-girdle (5 crown
    facets between the table and the girdle); two pavilion lines converging on the point (3 pavilion facets).
    Round-capped 2.2 mm strokes, clipped to the outline."""
    p = diamond_pts()
    paths = [[p["gl"], p["gr"]],
             [p["cgl"], p["ctl"], p["gc"], p["ctr"], p["cgr"]],
             [p["pl"], p["pt"]], [p["pr"], p["pt"]]]
    g = unary_union([LineString(q).buffer(FACET_W / 2, quad_segs=12, join_style=1) for q in paths])
    return g.intersection(diamond_shape()).buffer(0)


def glue_dots():
    """Glue-dot centres (board coordinates): on the frosted pavilion lines, so the frosting hides them."""
    p = diamond_pts()
    out = []
    for q in (p["pl"], p["pr"]):
        for f in GLUE_AT:
            out.append((q[0] + (p["pt"][0] - q[0]) * f, q[1] + (p["pt"][1] - q[1]) * f))
    return out


def mount_check(board, dia):
    """Share of the diamond's back that sits on the board, and whether every glue dot is fully on the board."""
    share = dia.intersection(board).area / dia.area
    dots_ok = all(board.buffer(-1.0).contains(G.circle(x, y, GLUE_R, 24)) for x, y in glue_dots())
    return share, dots_ok


def names_candidates():
    """Names: 14 mm natural width up to NAMES_WIDE_W, else condensed from NAMES_COND_CAP down to 10 mm on the full
    196 mm line. Keeps the engraved (billed) box of full-width names under the cost budget."""
    _, cap, cmin, _, _, _ = LINES[1]
    out = [(cap, "wide")]
    c = NAMES_COND_CAP
    while c >= cmin - 1e-6:
        out.append((round(c, 2), "cond"))
        c -= 0.25
    return out


def board_text(number, names, year):
    num = norm(number)
    if not (num.isdigit() and 1 <= int(num) <= 99):
        raise ValueError("anniversary number must be 1-99")
    vals = dict(number=f"{int(num)} YEAR" + ("" if int(num) == 1 else "S"), names=norm(names),
                year="MARRIED " + norm(year))
    geo, caps = [], {}
    for key, cap, cmin, base, width, modes in LINES:
        s = vals[key]
        if not s or s == "MARRIED":
            raise ValueError(f"{key} is required")
        for c, m in names_candidates() if key == "names" else candidates(cap, cmin, modes):
            w_max = NAMES_WIDE_W if (key == "names" and m == "wide") else width
            if line_width(s, c, m) <= w_max + 1e-6:
                break
        else:
            raise ValueError(f"{key} '{s}' too long for the {width:.0f} mm line at >= {cmin:g} mm caps "
                             "-> NEEDS_REVIEW")
        geo.append(flat_line(s, c, m, BW / 2, base + (cap - c) / 2))
        caps[key] = (c, m)
    return unary_union(geo), caps, vals


# ------------------------------------------------------------------ build
def parts_for(number=NUMBER, names=NAMES, year=YEAR):
    y = norm(year)
    if not (len(y) == 4 and y.isdigit() and y[:2] in ("19", "20")):
        raise ValueError("wedding year must be a 4-digit year")
    board = back_shape()
    dia = diamond_shape()
    fac = facet_lines()
    eng, caps, vals = board_text(number, names, year)
    if not board.buffer(-EDGE + 1e-6).contains(eng):
        raise ValueError(f"engraving runs within {EDGE:g} mm of the board edge")
    if dia.buffer(CLEAR).intersects(eng):
        raise ValueError("text runs into the diamond")
    share, dots_ok = mount_check(board, dia)
    if share < MIN_GLUE_OVERLAP or not dots_ok:
        raise ValueError(f"diamond mounting: {share:.0%} on the board, glue dots on board: {dots_ok}")
    ms, mg, mw = min_stroke(eng), min_gap(eng), min_web(dia)
    fs = min_stroke(fac)
    if ms < MIN_STROKE or fs < MIN_STROKE:
        raise ValueError(f"engraved stroke {min(ms, fs):.2f} mm < {MIN_STROKE} mm")
    if mg < MIN_GAP:
        raise ValueError(f"engraved gap {mg:.2f} mm < {MIN_GAP} mm")
    if mw < MIN_WEB:
        raise ValueError(f"diamond web {mw:.2f} mm < {MIN_WEB} mm")
    if min(c for c, _ in caps.values()) < MIN_TEXT:
        raise ValueError("text under 6 mm")
    return board, dia, fac, eng, caps, vals, dict(stroke=ms, gap=mg, web=mw, facet_stroke=fs, on_board=share)


def build(number=NUMBER, names=NAMES, year=YEAR):
    """Personalised parts (back, diamond) + components + info. Raises ValueError -> NEEDS_REVIEW."""
    board, dia, fac, eng, caps, vals, meas = parts_for(number, names, year)
    x0 = -BW / 2
    dx0, dz0 = dia.bounds[:2]
    parts = [
        Part("back", MB, board, engrave=eng, poses=[upright(x0, 0.0, 0.0)],
             note="Walnut 3.2 back, 220 x 170 cartouche outline: anniversary number, names and MARRIED year "
                  "engraved below the diamond (per order)."),
        Part("diamond", MD, affinity.translate(dia, -dx0, -dz0), engrave=affinity.translate(fac, -dx0, -dz0),
             poses=[upright(x0 + dx0, -tb, dz0)],
             note=f"Clear cast acrylic 3: faceted diamond {DW:.0f} x {D_H:.0f} mm, facet lines engraved on the FRONT "
                  "face (frosted). Same file every order. Peel both films before gluing."),
    ]
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                       [Pose((-20.0, 0.0, BH - HANGER_DROP - 4.0))], note="included: self-adhesive sawtooth hanger")]
    if fab(parts) > fab_max() + 1e-9:
        raise ValueError(f"parts cost ${fab(parts):.2f} > ${fab_max():.2f} budget (50% margin) -> NEEDS_REVIEW")
    return parts, comps, dict(caps=caps, vals=vals, **meas)


# ------------------------------------------------------------------ cost (costing.py method, Ponoko + $50 floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        mat = sqin / 144 * costing.WASTE * sqft
        cut_in = p.shape.boundary.length / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, mat=mat, cut_in=cut_in, cut=cut_in * cut_rate,
                         eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN, sqin=sqin))
    return rows


def fab(parts):
    return sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))


def fee(price=PRICE):
    return price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]


def fab_max(price=PRICE):
    return 0.5 * price - fee(price) - (HW_COST + BOX)


def unit_cost(parts, n, price=PRICE):
    v = fab(parts)
    f = max(v * n, PONOKO_MIN) / n
    return f + HW_COST + BOX + fee(price), v


def lowest_price(parts, n=10):
    """Lowest whole-dollar price with >= 50% margin at batch n."""
    for pr in range(40, int(CEILING) + 1):
        c, _ = unit_cost(parts, n, pr)
        if (pr - c) / pr >= 0.5:
            return pr
    return None


NOTES = """Niche list: anniversary (build_priority_70 row 11, BUILD, $69 at ~56.5%, est. unit $30.05). Market {market} (prints, frames, plaques); ceiling ${ceil:.0f}. Price ${price}.

**Design.** A walnut 3.2 back, {bw:.0f} x {bh:.0f} mm, wide calm cartouche outline (raised centre crest spanning ~59% of the width, short concave scallops to rounded shoulders ~19 mm lower, bulging sides, broad convex bottom, small concave notches near the lower corners; one smooth curve, no cusps), carries a raised clear cast acrylic 3 diamond ({dw:.0f} x {dh:.0f} mm, 44% of the board width: table, crown, girdle, pavilion point) seated fully on the crest, its table {oh:.0f} mm below the board's top. Facet lines engraved frosted on the front, {fw:.1f} mm strokes: girdle line, crown chevrons (5 crown facets), two pavilion lines to the point (3 pavilion facets). Below it, engraved in Outfit SemiBold capitals (award-plaque engine, per-glyph bolding to >= 2 mm strokes): the anniversary number + YEARS ({ncap}), the names ({mcap}) and MARRIED + year ({ycap}). The concept's thin routed border line is omitted (a 2 mm raster border alone would bill ~13 sq in).

**Hanging.** Self-adhesive sawtooth hanger centred on the back, {hd:.0f} mm below the crest (single 3.2 mm board: a keyhole needs a deeper recess, nail-on sawtooth brads would come through). Four felt dots on the back for leaning on a shelf as in the concept. Weight ~110 g.

**Diamond fixing.** {share:.0%} of the diamond's back ({on:.0f} mm2) sits on the board. Four 6 mm ultra-clear permanent glue dots go on the two frosted pavilion lines (a quarter and five-eighths of the way down), all fully on the board; the 13 g diamond needs far less than their ~110 mm2 of bond. No liquid glue under clear acrylic.

**Vendor.** Ponoko only, one order (walnut back + clear diamond), vendors {{"*": "Ponoko"}}. Costed at costing.py's Pololu-route rates as the Ponoko proxy (walnut_3 $8/sq ft, acrylic_clear_3 $5/sq ft, $0.15/in cut, $1/sq in engraving).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> number, names, wedding year -> `personalize.py --csv` writes the back + diamond files and the packing slip | Store automation | Anything that fails the fit / stroke / gap / web / cost checks goes to NEEDS_REVIEW.csv |
| Cut + engrave walnut back; cut + engrave clear diamond (same file every order) | Ponoko (one order) | Per-order back file, finished off the laser |
| Glue dots, felt dots, sawtooth hanger, mailer, placement card | Hardware supplier, drop-shipped | Stock items; the card is generic (220 x 151: bottom edge to the girdle line, pavilion V printed) |
| Cut the V on the card, stick the diamond, the hanger / dots | Customer (~5 min) | |
| Andrew touch | None in the routine flow | |
"""


@product
def diamond_anniversary_plaque():
    parts, comps, info = build()
    assert info["stroke"] >= MIN_STROKE and info["gap"] >= MIN_GAP and info["web"] >= MIN_WEB
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    cl10, vl = unit_cost(lp, 10)
    vals = info["vals"]
    capstr = {k: f"{c:g} mm" + (" condensed" if m == "cond" else "") for k, (c, m) in info["caps"].items()}
    p = diamond_pts()
    prod = Product(
        SLUG, "Diamond Anniversary Plaque", PRICE, "wedding",
        f"60th (diamond) wedding anniversary wall plaque, {BW:.0f} x {BH:.0f} x {tb + td:.1f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): walnut cartouche plaque with a raised clear acrylic faceted diamond on its crest and "
        f"\"{vals['number']}\" / \"{vals['names']}\" / \"{vals['year']}\" engraved below. Hangs on the wall or "
        "leans on a shelf.",
        parts, components=comps, camera="front_3q", stand="table", lean=10.0, priority=1,
        hardware=["4 ultra-clear permanent glue dots, 6 mm (diamond to back)",
                  "4 clear felt bumper dots (back corners, wall-safe)",
                  "Self-adhesive sawtooth hanger (wall display)",
                  "Printed placement card (generic, full width): bottom edge to the diamond's girdle line, the "
                  "pavilion V printed for cutting"],
        assembly=[
            "Peel both protective films off the diamond. Cut the printed V out of the placement card with scissors "
            "(two straight cuts).",
            "Lay the walnut back face up. Lay the card on it with the card's bottom edge touching the lowest point "
            "of the board's curved bottom at the printed centre mark, and the card's centre line on the crest's "
            "highest point. The diamond drops into the V with its two side corners on the card's top edge "
            f"({D_TOP - CROWN:.0f} mm up); the table ends up {-OVERHANG:.0f} mm below the crest top.",
            "Stick the 4 glue dots on the diamond's back on the two frosted pavilion lines (the lines running "
            "down to the point), two on each, a quarter and five-eighths of the way down. Lower the diamond into "
            "the V and press it down firmly for 30 s, then slide the card out.",
            f"Wall: stick the sawtooth hanger centred on the back, {HANGER_DROP:.0f} mm below the crest. Shelf: stick "
            "the felt dots on the back corners and lean it against the wall. Indoor use only.",
        ],
        sample_text=f"{vals['number']} / {vals['names']} / {vals['year']}",
        personalization="Anniversary number (1-99, engraved as N YEARS; the diamond suits 60), couple's names "
                        "(14 mm caps, condensing / shrinking to 10 mm for long names) and wedding year (engraved "
                        "MARRIED YYYY), all bold capitals.",
    )
    prod._hw_cost = HW_COST
    rows = cost_rows(parts)
    lrows = cost_rows(lp)
    eng = sum(r["eng_sqin"] for r in rows)
    eng_l = sum(r["eng_sqin"] for r in lrows)
    tab = "\n".join(f"| {r['part']} | {r['material']} | ${r['mat']:.2f} | {r['cut_in']:.1f} in ${r['cut']:.2f} | "
                    f"{r['eng_sqin']:.2f} sq in ${r['eng']:.2f} |" for r in rows)
    lo = lowest_price(parts)
    mshare, _ = mount_check(back_shape(), diamond_shape())
    mon = mshare * diamond_shape().area
    lol = lowest_price(lp)
    prod.process_notes = (
        NOTES.format(market=MARKET, ceil=CEILING, price=PRICE, bw=BW, bh=BH, oh=-OVERHANG, share=mshare, on=mon, dw=DW, dh=D_H,
                     fw=FACET_W, ncap=capstr["number"], mcap=capstr["names"], ycap=capstr["year"], hd=HANGER_DROP)
        + "\n## Parts cost, default (costing.py rates)\n\n| Part | Material | Material | Cut | Engrave |\n|---|---|---|---|---|\n"
        + tab
        + f"\n\n## Cost (Ponoko + $50 floor)\n\nDefault (60 YEARS / RUTH & WALTER / MARRIED 1967): fab ${v:.2f}, unit "
          f"batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; single unit ${c1:.2f} "
          f"({(PRICE - c1) / PRICE * 100:.1f}%). Long ({linfo['vals']['names']}, {linfo['caps']['names'][0]:g} mm "
          f"{linfo['caps']['names'][1]}): fab ${vl:.2f}, unit ${cl10:.2f}, margin "
          f"**{(PRICE - cl10) / PRICE * 100:.1f}%**. Lowest price clearing 50% at batch 10: ${lo} (long ${lol}). "
          f"Floor at batch 10: ${v * 10:.0f} / ${vl * 10:.0f} of parts per order vs $50 (not binding). Engraved "
          f"{eng:.2f} sq in billed (long {eng_l:.2f}; pre-screen 10.4). EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod


if __name__ == "__main__":
    for case in (dict(), LONG, dict(number="5", names="Jo & Al", year="2021")):
        try:
            p, _, info = build(**case)
        except ValueError as e:
            print(case, "ERR", e)
            continue
        c10, v = unit_cost(p, 10)
        print(case or "default", {k: (round(x, 2) if isinstance(x, float) else x) for k, x in info.items()
                                  if k in ("stroke", "gap", "web", "facet_stroke")}, info["caps"])
        for r in cost_rows(p):
            print("   ", r["part"], f"{r['sqin']:.1f} sqin mat {r['mat']:.2f} cut {r['cut_in']:.1f} in ${r['cut']:.2f}"
                  f" eng {r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
        print(f"   fab ${v:.2f}  unit10 ${c10:.2f}  margin {(PRICE - c10) / PRICE * 100:.1f}%  fab_max "
              f"${fab_max():.2f}  floor binding: {v * 10 < PONOKO_MIN}  lowest price {lowest_price(p)}")
