"""Niche kit (batch_56): ski patrol seasons milestone wall plaque.

Concept: 09_Ideabook/image_queue/out/concept/ski-patrol-seasons-plaque/main.png: a portrait walnut plaque (slightly
rounded corners) with a raised birch mountain ridge (two main peaks, jagged snow-line notches) across its upper half,
a gold mirror acrylic six-arm snowflake above the peaks, and four bold engraved lines below: SKI PATROL /
JAKE MORROW / 25 SEASONS / 1999 - 2024. Shown leaning on a sideboard against the wall.

Parts (3 laser parts, 3 pieces, 3 materials, 1 vendor: Ponoko, one order):
  back       walnut 3.2, 200 x 250, R6 corners. All four lines engraved (per order).            (Ponoko)
  ridge      birch 3, ~184 x 74 mountain ridge, plain (no engraving), glued on the back.      (Ponoko)
  snowflake  gold mirror acrylic 3 (acrylic_gold_3), 56 mm six-arm snowflake, glue dots.       (Ponoko)
Bought: glue sachet (ridge), 4 ultra-clear glue dots (snowflake), 2 felt dots, self-adhesive sawtooth hanger,
printed placement card, flat mailer.

Step 0 budget (planned $79, 50% at batch 10): see BUILD_NOTES.md. Cut-length led: a simple ridge outline (one
closed polygon, three snow notches) and a simple snowflake (one branch pair per arm), no feet, compact text.

Lettering engine (glyph / run / flat_line / candidates) and min_stroke / min_gap / min_web are imported from
award_plaque_common.py (read-only use; it registers no product).

World: plaque centred on x = 0, leaning back LEAN deg on the desk, rear-bottom edge at y = 0, z = 0; front toward -Y.
"""
import math
import os
import re
import sys
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from award_plaque_common import (candidates, flat_line, line_width, min_gap, min_stroke,  # noqa: E402,F401
                                 min_web, norm)
from builders import T  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "ski-patrol-seasons-plaque"
TITLES = ("SKI PATROL", "SKI PATROLLER", "MOUNTAIN PATROL", "PATROL")
TITLE, NAME, SEASONS, YEAR_FROM, YEAR_TO = "SKI PATROL", "Jake Morrow", "25", "1999", "2024"   # concept text
LONG = dict(title="MOUNTAIN PATROL", name="Maximilian Rodriguez", seasons="40", year_from="1984",
            year_to="2024")
PRICE = 79
PLAN, CEILING = 79.0, 150.0

MB, MR, MS = "walnut_3", "birch_3", "acrylic_gold_3"   # all have costing.py rates (Pololu-route proxy for Ponoko)
tb, tr, ts = T(MB), T(MR), T(MS)

# ------------------------------------------------------------------ dimensions (mm, board lower-left = 0, 0)
BW, BH, BR = 200.0, 250.0, 6.0
EDGE = 12.0                          # engraving keeps this far inside the board edge
CLEAR = 5.0                          # engraving keeps this far from the ridge
FLAKE_R, FLAKE_CX, FLAKE_CY = 28.0, 104.0, 214.0
ARM_W, BR_W, BR_AT, BR_LEN, BR_ANG = 5.6, 4.6, 0.52, 10.5, 55.0   # arm / branch widths, branch position, length
HUB_R = 8.0
HANGER_DROP = 22.0
LEAN = 9.0                           # deg the plaque leans back against the wall (concept pose)

MIN_STROKE, MIN_GAP, MIN_WEB, MIN_TEXT = 2.0, 1.5, 2.0, 6.0

# line layouts: key, nominal cap, min cap, baseline at nominal cap, fit modes
LAYOUT = [("title", 14.0, 10.0, 95.0, ("wide", "cond")),
          ("name", 17.0, 10.0, 67.0, ("wide", "cond")),
          ("seasons", 13.5, 10.0, 42.0, ("wide", "cond")),
          ("years", 13.5, 10.0, 17.0, ("wide", "cond"))]

# Trademark / institution screen (brief, 2026-12-16): only the patroller's name and generic lines are engraved.
# Resort, mountain, club, school and brand names go to NEEDS_REVIEW.csv.
DENY = re.compile(r"\b(UNIVERSITY|UNIV|COLLEGE|STATE|INSTITUTE|ACADEMY|SCHOOL|U OF|RESORTS?|MOUNTAIN|MTN|MT|"
                  r"SKI|SKIING|SNOWBOARD|PATROL|NATIONAL|NSP|PSIA|AREA|VALLEY|BASIN|BOWL|PEAK|LODGE|CLUB|TEAM|"
                  r"ASSOCIATION|ASSN|INC|LLC|CORP|CO|COMPANY|VAIL|ASPEN|EPIC|IKON|WHISTLER|KILLINGTON|TAHOE)\b")

HW_COST = 0.70      # ESTIMATE: glue sachet 0.30, 4 glue dots 0.08, 2 felt dots 0.10, sawtooth hanger 0.15, card 0.07
BOX = 2.25          # ESTIMATE: 280 x 330 flat kraft mailer + stiffener 2.00, printed placement card 0.25
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 glue dots, 2 felt dots, sawtooth hanger, 280 x 330 flat "
          "mailer + placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0

# ridge outline (board coords): bottom edge left -> right, then the skyline right -> left
RIDGE_BOTTOM = [(6.0, 126.0), (60.0, 122.0), (120.0, 119.0), (194.0, 121.0)]
RIDGE_TOP = [(194.0, 128.0), (172.0, 142.0), (160.0, 154.0), (153.0, 150.0), (138.0, 177.0), (128.0, 160.0),
             (124.0, 165.0), (114.0, 150.0), (104.0, 144.0), (94.0, 150.0), (86.0, 160.0), (80.0, 157.0),
             (64.0, 188.0), (57.0, 171.0), (53.0, 176.0), (44.0, 157.0), (36.0, 153.0), (6.0, 132.0)]


# ------------------------------------------------------------------ shapes
def back_shape():
    return G.rrect(BW, BH, BR, res=12)


@lru_cache(maxsize=None)
def ridge_shape():
    """Birch mountain ridge (board coords): two main peaks (left taller), a shoulder peak at the right, snow-line
    notches cut down the left faces of both main peaks (concept), a gently sloping bottom edge."""
    p = Polygon(RIDGE_BOTTOM + RIDGE_TOP)
    return p.buffer(0.8, join_style=2).buffer(-0.8, join_style=1).simplify(0.02)


@lru_cache(maxsize=None)
def flake_shape():
    """Six-arm snowflake: hexagonal hub, straight arms with a blunt point, one V branch pair per arm."""
    cx, cy = FLAKE_CX, FLAKE_CY
    geo = [Polygon([(cx + HUB_R * math.cos(math.radians(30 + 60 * k)), cy + HUB_R * math.sin(math.radians(30 + 60 * k)))
                    for k in range(6)])]
    for k in range(6):
        a = math.radians(90 + 60 * k)
        ux, uy = math.cos(a), math.sin(a)
        tip = (cx + FLAKE_R * ux, cy + FLAKE_R * uy)
        geo.append(LineString([(cx, cy), (cx + (FLAKE_R - 3.0) * ux, cy + (FLAKE_R - 3.0) * uy)])
                   .buffer(ARM_W / 2, cap_style=2))
        # pointed tip
        nx, ny = -uy, ux
        b = (FLAKE_R - 3.2)
        geo.append(Polygon([(cx + b * ux + ARM_W / 2 * nx, cy + b * uy + ARM_W / 2 * ny), tip,
                            (cx + b * ux - ARM_W / 2 * nx, cy + b * uy - ARM_W / 2 * ny)]))
        bx, by = cx + BR_AT * FLAKE_R * ux, cy + BR_AT * FLAKE_R * uy
        for s in (1, -1):
            ba = a + s * math.radians(BR_ANG)
            geo.append(LineString([(bx, by), (bx + BR_LEN * math.cos(ba), by + BR_LEN * math.sin(ba))])
                       .buffer(BR_W / 2, cap_style=1, quad_segs=6))
    f = unary_union(geo)
    return f.buffer(0.6, join_style=1).buffer(-0.6, join_style=1).simplify(0.02)


def _fit(key, s, cap, cmin, base, modes, width):
    for c, m in candidates(cap, cmin, modes):
        b = base + (cap - c) / 2
        if line_width(s, c, m) <= width + 1e-6:
            return c, m, b
    raise ValueError(f"{key} '{s}' too long for its line at >= {cmin:g} mm caps -> NEEDS_REVIEW")


def check_name(name):
    n = norm(name)
    if not n:
        raise ValueError("name is required")
    if not re.fullmatch(r"[A-Z][A-Z .'\-]*", n):
        raise ValueError("name: letters, spaces, . ' - only")
    hit = DENY.search(n)
    if hit:
        raise ValueError(f"name contains '{hit.group(0)}': resort / club / school / brand names are not engraved "
                         f"-> NEEDS_REVIEW")
    return n


def text_lines(title, name, seasons, year_from, year_to):
    t = norm(title)
    if t not in TITLES:
        raise ValueError(f"title must be one of {', '.join(TITLES)}")
    n = check_name(name)
    s = norm(seasons)
    if not re.fullmatch(r"\d{1,2}", s) or not 1 <= int(s) <= 60:
        raise ValueError("seasons must be a whole number 1-60")
    y0, y1 = norm(year_from), norm(year_to)
    if not (re.fullmatch(r"(19|20)\d\d", y0) and re.fullmatch(r"(19|20)\d\d", y1)) or int(y1) < int(y0):
        raise ValueError("years must be 4-digit years, from <= to")
    return dict(title=t, name=n, seasons=f"{int(s)} SEASON" + ("" if int(s) == 1 else "S"), years=f"{y0} - {y1}")


def board_text(title, name, seasons, year_from, year_to):
    vals = text_lines(title, name, seasons, year_from, year_to)
    geo, caps = [], {}
    for key, cap, cmin, base, modes in LAYOUT:
        c, m, b = _fit(key, vals[key], cap, cmin, base, modes, BW - 2 * EDGE)
        geo.append(flat_line(vals[key], c, m, BW / 2, b))
        caps[key] = (c, m)
    return unary_union(geo), caps, vals


# ------------------------------------------------------------------ build
def parts_for(title=TITLE, name=NAME, seasons=SEASONS, year_from=YEAR_FROM, year_to=YEAR_TO):
    board, ridge, flake = back_shape(), ridge_shape(), flake_shape()
    eng, caps, vals = board_text(title, name, seasons, year_from, year_to)
    if not board.buffer(-EDGE + 1e-6).contains(eng):
        raise ValueError(f"engraving runs within {EDGE:g} mm of the board edge")
    if unary_union([ridge, flake]).buffer(CLEAR).intersects(eng):
        raise ValueError("text runs into the ridge")
    if not board.buffer(-5.0).contains(unary_union([ridge, flake])):
        raise ValueError("ridge / snowflake runs off the board")
    ms, mg = min_stroke(eng), min_gap(eng)
    mw = min(min_web(ridge), min_web(flake))
    mc = min(c for c, _ in caps.values())
    if ms < MIN_STROKE:
        raise ValueError(f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm")
    if mg < MIN_GAP:
        raise ValueError(f"engraved gap {mg:.2f} mm < {MIN_GAP} mm")
    if mw < MIN_WEB:
        raise ValueError(f"cut web {mw:.2f} mm < {MIN_WEB} mm")
    if mc < MIN_TEXT - 1e-6:
        raise ValueError(f"text {mc:.1f} mm < {MIN_TEXT} mm")
    return board, ridge, flake, eng, caps, vals, dict(stroke=ms, gap=mg, web=mw, text=mc)


def _lean_pose(x_left, u, v, w):
    """Pose of a part lying on the plaque at plaque coords (u, v) on the face at depth w (0 = rear face)."""
    a = math.radians(90.0 - LEAN)
    return Pose((x_left + u, v * math.cos(a) - w * math.sin(a), v * math.sin(a) + w * math.cos(a)),
                (90.0 - LEAN, 0.0, 0.0))


def build(title=TITLE, name=NAME, seasons=SEASONS, year_from=YEAR_FROM, year_to=YEAR_TO, price=PRICE):
    """Personalised part (back) + standard parts (ridge, snowflake) + components + info.
    Raises ValueError -> NEEDS_REVIEW."""
    board, ridge, flake, eng, caps, vals, meas = parts_for(title, name, seasons, year_from, year_to)
    x0 = -BW / 2
    rx0, ry0 = ridge.bounds[:2]
    fx0, fy0 = flake.bounds[:2]
    parts = [
        Part("back", MB, board, engrave=eng, poses=[_lean_pose(x0, 0.0, 0.0, 0.0)],
             note=f"Walnut 3.2 back, {BW:.0f} x {BH:.0f}, R{BR:.0f} corners: four lines engraved (per order)."),
        Part("ridge", MR, affinity.translate(ridge, -rx0, -ry0), poses=[_lean_pose(x0 + rx0, 0.0, ry0, tb)],
             note=f"Birch 3 mountain ridge, {ridge.bounds[2] - rx0:.0f} x {ridge.bounds[3] - ry0:.0f} mm, plain. "
                  f"Glue on with its left end {rx0:.0f} mm in from the board's left edge (placement card)."),
        Part("snowflake", MS, affinity.translate(flake, -fx0, -fy0), poses=[_lean_pose(x0 + fx0, 0.0, fy0, tb)],
             note=f"Gold mirror acrylic 3 snowflake, {2 * FLAKE_R:.0f} mm. Glue dots onto the walnut above the "
                  f"peaks."),
    ]
    hp = _lean_pose(-20.0, 0.0, BH - HANGER_DROP - 4.0, -1.0)
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                       [Pose(hp.loc, (-LEAN, 0.0, 0.0))], note="included: self-adhesive sawtooth hanger (wall)")]
    if fab(parts) > fab_max(price) + 1e-9:
        raise ValueError(f"parts cost ${fab(parts):.2f} > ${fab_max(price):.2f} budget (50% margin) -> NEEDS_REVIEW")
    return parts, comps, dict(caps=caps, vals=vals, **meas)


# ------------------------------------------------------------------ cost (costing.py method x part quantity, Ponoko floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        mat = sqin / 144 * costing.WASTE * sqft
        cut_in = p.shape.boundary.length / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        q = p.qty
        rows.append(dict(part=p.name, qty=q, material=p.material, mat=mat * q, cut_in=cut_in * q,
                         cut=cut_in * cut_rate * q, eng_sqin=eng_sqin * q,
                         eng=eng_sqin * costing.ENGRAVE_PER_SQIN * q, sqin=sqin * q))
    return rows


def fab(parts):
    return sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))


def fab_max(price=PRICE):
    return 0.5 * price - (price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) - (HW_COST + BOX)


def unit_cost(parts, n, price=PRICE):
    v = fab(parts)
    f = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return f + HW_COST + BOX + fee, v


def lowest_price(parts, n=10):
    """Lowest whole-dollar price that clears 50% at batch n."""
    for p in range(40, 200):
        c, _ = unit_cost(parts, n, p)
        if (p - c) / p >= 0.5:
            return p
    return None


NOTES = """Niche list batch_56: ski patrol seasons milestone plaque. Plan ${plan:.0f} (research: 50.1% at $79, ~11.4 sq in engraved, ~89 in cut); ceiling ${ceil:.0f} (generic engraved ski signs $40-150). Price ${price} (a guess at retail).

**Design.** A portrait walnut 3.2 back ({bw:.0f} x {bh:.0f} mm, R{br:.0f} corners) carries a raised birch mountain ridge ({rw:.0f} x {rh:.0f} mm: a taller left peak, a right peak and a shoulder, snow-line notches down the left faces) across its upper half and a gold mirror acrylic six-arm snowflake ({fd:.0f} mm, one branch pair per arm) above the peaks. Four lines engraved in Outfit SemiBold capitals (award-plaque engine, per-glyph bolding to >= 2 mm strokes): title ({tcap}), name ({ncap}), seasons ({scap}) and years ({ycap}). Lines condense and shrink to fit, never under 10 mm. Ridge and snowflake are hand-drawn polygons (kept deliberately simple: cut length is the cost driver at this price).

**Display.** Wall: self-adhesive sawtooth hanger centred on the back, {hd:.0f} mm below the top edge. Shelf: leans against the wall as in the concept (two felt dots under the bottom edge). No feet (saves ~$3 of walnut and cut).

**Trademarks.** Title is a fixed choice ({titles}); the name line rejects resort, mountain, club, school and brand words (deny-list in the kit) -> NEEDS_REVIEW. No logos, crosses or patrol emblems are drawn.

**Vendor split.** Ponoko only, one order (walnut back, birch ridge, gold mirror snowflake), vendors {{"*": "Ponoko"}}: walnut and gold mirror are Ponoko-only, so the birch goes with them rather than adding a Pololu minimum. Costed at costing.py's Pololu-route rates as the Ponoko proxy (walnut_3 $8/sq ft, birch_3 $3/sq ft, acrylic_gold_3 $9/sq ft, $0.15/in cut, $1/sq in engraving), with Ponoko's $50 order floor.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> title, name, seasons, years -> `personalize.py --csv` writes the back files (ridge and snowflake are standard files) and the packing slip | Store automation | Anything that fails the name screen / fit / stroke / gap / web / cost checks goes to NEEDS_REVIEW.csv |
| Cut + engrave the walnut back, cut the birch ridge and the gold mirror snowflake | Ponoko (one order) | Finished off the laser |
| Glue sachet, glue dots, felt dots, sawtooth hanger, mailer, placement card | Hardware supplier, drop-shipped | Stock items; the card is generic (ridge + snowflake outlines in position) |
| Glue the ridge on, stick the snowflake on with glue dots, hanger or felt dots | Customer (~5 min + 1 h glue) | |
| Andrew touch | None in the routine flow | |
"""


@product
def ski_patrol_seasons_plaque():
    parts, comps, info = build()
    back, ridge, flake = parts
    assert info["stroke"] >= MIN_STROKE and info["gap"] >= MIN_GAP and info["web"] >= MIN_WEB
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    cl10, vl = unit_cost(lp, 10)
    vals, caps = info["vals"], info["caps"]
    prod = Product(
        SLUG, "Ski Patrol Seasons Plaque", PRICE, "service",
        f"Ski patrol seasons milestone plaque, {BW:.0f} x {BH:.0f} x {tb + tr:.1f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): walnut back with a raised birch mountain ridge and a gold mirror acrylic snowflake "
        f"above the peaks; \"{vals['title']}\", \"{vals['name']}\", \"{vals['seasons']}\" and \"{vals['years']}\" "
        f"engraved below. Hangs on the wall or leans on a shelf.",
        parts, components=comps, camera="front_3q", stand="table", lean=0.0, priority=1,
        hardware=["Wood glue sachet (~3 ml, ridge to back)",
                  "4 ultra-clear permanent glue dots, 8 mm (snowflake to back)",
                  "2 clear felt bumper dots (bottom edge, shelf display)",
                  "Self-adhesive sawtooth hanger (wall display)",
                  "Printed placement card (generic): ridge and snowflake outlines in position, full size"],
        assembly=[
            "Lay the walnut back face up and lay the placement card on it, edges together.",
            "Spread a thin film of glue on the back of the birch ridge, 3 mm in from its edges, slide the card out "
            f"and press the ridge in place: left end {ridge.poses[0].loc[0] + BW / 2:.0f} mm in from the left "
            "edge, lowest point of its bottom edge just above the SKI PATROL line. Put a book on it for 1 hour.",
            "Peel the protective film off the back of the gold snowflake, put a glue dot behind the hub and three "
            "arms, and press it on above the peaks, one arm pointing straight up (placement card). Peel the front "
            "film off the gold.",
            f"Wall: stick the sawtooth hanger centred on the back, {HANGER_DROP:.0f} mm below the top edge. "
            "Indoor use only.",
            "Shelf: stick the two felt dots under the bottom edge and lean the plaque against the wall.",
        ],
        sample_text=f"{vals['title']} / {vals['name']} / {vals['seasons']} / {vals['years']}",
        personalization="Title (SKI PATROL, SKI PATROLLER, MOUNTAIN PATROL or PATROL), patroller's name, number of "
                        "seasons, first and last year. Bold capitals; lines condense and shrink to 10 mm for long "
                        "names. Resort, club, school or brand names are not engraved.",
    )
    prod._hw_cost = HW_COST
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    eng_l = sum(r["eng_sqin"] for r in cost_rows(lp))
    cut = sum(r["cut_in"] for r in rows)

    def cs(k, cc=caps):
        return f"{cc[k][0]:g} mm {cc[k][1]}"
    tab = "\n".join(f"| {r['part']} | {r['qty']} | {r['material']} | ${r['mat']:.2f} | {r['cut_in']:.0f} in "
                    f"${r['cut']:.2f} | {r['eng_sqin']:.2f} sq in ${r['eng']:.2f} |" for r in rows)
    rb = ridge.shape.bounds
    prod.process_notes = (
        NOTES.format(plan=PLAN, ceil=CEILING, price=PRICE, bw=BW, bh=BH, br=BR, rw=rb[2], rh=rb[3], fd=2 * FLAKE_R,
                     tcap=cs("title"), ncap=cs("name"), scap=cs("seasons"), ycap=cs("years"), hd=HANGER_DROP,
                     titles=", ".join(TITLES))
        + "\n## Parts cost (default)\n\n| Part | Qty | Material | Material | Cut | Engrave |\n|---|---|---|---|---|---|\n"
        + tab
        + f"\n\n## Cost (costing.py rates x quantity, Ponoko + $50 floor)\n\nDefault ({vals['title']} / "
          f"{vals['name']} / {vals['seasons']} / {vals['years']}): fab ${v:.2f}, unit batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%**; single unit ${c1:.2f} ({(PRICE - c1) / PRICE * 100:.1f}%). "
          f"Long ({linfo['vals']['title']} / {linfo['vals']['name']} ({cs('name', linfo['caps'])}) / "
          f"{linfo['vals']['seasons']} / {linfo['vals']['years']}): fab ${vl:.2f}, unit ${cl10:.2f}, margin "
          f"**{(PRICE - cl10) / PRICE * 100:.1f}%**. Lowest price clearing 50%: ${lowest_price(parts)} default, "
          f"${lowest_price(lp)} long. Engraved {eng:.2f} sq in (long {eng_l:.2f}); cut {cut:.0f} in. "
          f"EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod


if __name__ == "__main__":
    for nm, s in (("ridge", ridge_shape()), ("flake", flake_shape())):
        print(nm, [round(x, 1) for x in s.bounds], "web", round(min_web(s), 2), "cut in",
              round(s.boundary.length / 25.4, 1), "valid", s.is_valid, s.geom_type)
    print("back cut in", round(back_shape().boundary.length / 25.4, 1))
    print("fab_max", round(fab_max(), 2))
    for case in (dict(), LONG, dict(name="Al Li", seasons="1", year_from="2023", year_to="2024")):
        p, _, info = build(**case)
        c10, v = unit_cost(p, 10)
        print(case or "default", {k: round(x, 2) for k, x in info.items() if k in ("stroke", "gap", "web", "text")},
              info["caps"])
        for r in cost_rows(p):
            print("   ", r["part"], r["qty"], f"mat {r['mat']:.2f} cut {r['cut_in']:.1f} in ${r['cut']:.2f} eng "
                  f"{r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
        print(f"   fab ${v:.2f}  unit10 ${c10:.2f}  margin {(PRICE - c10) / PRICE * 100:.1f}%  lowest price "
              f"{lowest_price(p)}")
    for bad in ("Vail Ski Patrol", "Jake Morrow LLC", "Mt Hood"):
        try:
            build(name=bad)
            print("NOT CAUGHT", bad)
        except ValueError as e:
            print("caught:", e)
