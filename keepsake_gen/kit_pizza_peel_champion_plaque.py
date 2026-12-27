"""Niche kit (2027, food / cook-off awards): pizza peel champion plaque (MODEL_QUEUE row 96, build_priority_70 row 13).

Concept: 09_Ideabook/image_queue/out/concept/pizza-peel-champion-plaque/main.png: a walnut pizza peel (round blade,
long handle with a hang hole at the top) with a raised gold mirror acrylic pizza on the blade (scalloped crust, a
wavy crust line, 8 slices, round pepperoni holes), PIZZA CHAMPION arched over the pizza, MARCO RUIZ arched under it
and 2027 across the handle. Propped against a kitchen wall.

Parts (2 laser parts, 2 pieces, 2 materials, 1 vendor: Ponoko, one order):
  peel   walnut 3.2, 190 x 300 peel outline (190 round blade, 50 mm handle, 9 mm hang hole). Title arched over
         the pizza, name arched under it, year across the handle.
  pizza  gold mirror acrylic 3, one piece, 116 mm across with a scalloped crust edge: 8 slices (4 through-slots,
         2.2 mm, from 6.5 mm off the centre out to the crust, so the slice lines end in a solid ~9 mm crust band
         and the piece stays whole) and 16 round pepperoni holes (7.2 mm).
Simplified from the concept for cost: the concept's separate wavy crust line (a second gold ring with a walnut gap)
is dropped (it added ~$5 of cut and material); the crust reads from where the slice lines stop.
Bought: glue sachet, 4 felt dots (back), 1 brass 38 mm picture nail, flat mailer.
Display: WALL through the peel's own 9 mm hang hole on the included nail (or a #6 screw), hanging plumb; the 4
felt dots on the back keep it flat to the wall and stop it swinging. No sawtooth needed.

Lettering: award_plaque_common.py engine (glyph / run, Outfit SemiBold, per-glyph bolding to >= 2 mm strokes);
the title uses its arc_line (spacing set on the inner baseline), the name a "smile" arc set on the cap line (inner
radius) so gaps only grow outward. min_gap / min_stroke / min_web from kit_drive_safe_keychain.py.

World: peel upright, centred on x = 0, bottom at z = 0, back face at y = 0, front toward -Y, mm.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import award_plaque_common as AP  # noqa: E402
import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T  # noqa: E402
from kit_drive_safe_keychain import min_gap, min_stroke, min_web  # noqa: E402,F401  (personalize hooks use these)
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "pizza-peel-champion-plaque"
TITLES = ("PIZZA CHAMPION", "BEST PIZZA", "PEOPLE'S CHOICE", "PIZZA MASTER", "1ST PLACE PIZZA", "BEST IN SHOW")
TITLE, NAME, YEAR = "PIZZA CHAMPION", "Marco Ruiz", "2027"          # concept text
LONG = dict(title="PEOPLE'S CHOICE", name="Maximilian Rodriguez", year="2027")     # 20 chars = name max_len
TARGET = 79             # pre-screen price: fails the 50% margin (see NOTES)
PRICE = 89              # lowest whole-dollar price that clears 50% at batch 10 for default, long and sample names
CEILING = 99.0

MB, MK = "walnut_3", "acrylic_gold_3"      # both have costing.py rates (Pololu-route proxy for Ponoko)
tb, tk = T(MB), T(MK)

# ------------------------------------------------------------------ dimensions (mm), board coords: lower-left 0, 0
R = 95.0                    # blade radius (190 round)
CX, CY = R, R               # blade centre
H = 300.0                   # overall length (concept proportion: ~1.6 x the blade)
HW = 50.0                   # handle width
FLARE = 24.0                # closing radius: smooth flare from handle into blade
HOLE_R, HOLE_DROP = 4.5, 16.0   # 9 mm hang hole, centre 16 mm below the top
EDGE = 6.0                  # engraving keeps this far inside the peel edge

PR = 58.0                   # pizza (crust) outer radius
SCAL_N, SCAL_A = 24, 1.6    # scalloped crust: lobes, depth
CRUST = 9.0                 # solid crust band inside the scallop tips (slice lines stop here)
SLOT_W, HUB = 2.2, 6.5
SLOT_ROT = 8.0              # slice lines at 8, 53, 98, 143 deg
PEP_R = 3.6
PEPS = [(21.0, 0.05), (36.5, -0.13)]     # (radius, offset in rad from the slice centre), sign alternates per slice

CLEAR = 5.0                 # text keeps this far from the pizza
R_IN = PR + CLEAR + 1.0     # inner text radius: title baseline / name cap line
MAX_T, MAX_N = 72.0, 62.0   # half-span limits of the arcs (deg)
MAX_N_LONG = 78.0           # a name that needs more than +-62 deg at 10 mm caps may run to +-78 deg

YEAR_CY = H - 58.0          # year line centre on the handle
YEAR_W = HW - 2 * EDGE

MIN_STROKE, MIN_GAP, MIN_WEB, MIN_TEXT = 2.0, 1.5, 2.0, 6.0
T_TRACK, N_TRACK = AP.GAP, AP.GAP + 0.3

# lines: nominal cap, min cap, modes
L_TITLE = (15.0, 10.0, ("wide", "cond"))
L_NAME = (16.5, 10.0, ("wide", "cond"))
L_YEAR = (12.0, 10.0, ("wide", "cond"))

HW_COST = 0.55      # ESTIMATE: glue sachet 0.30, 4 felt dots 0.20, brass picture nail 0.05
BOX = 2.60          # ESTIMATE: 360 x 220 flat kraft mailer + stiffener
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, brass picture nail, 360 x 220 flat mailer")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0


# ------------------------------------------------------------------ text
def norm(s):
    return " ".join((s or "").upper().replace("’", "'").split())


def bottom_arc(s, cap, mode, cx, cy, r_in, track):
    """Smile arc under the centre: glyph tops on radius r_in (spacing set there), baselines outside, upright."""
    pieces, w = AP.run(s, cap, mode, track)
    out = []
    for ch, g, mid in pieces:
        th = (mid - w / 2) / r_in
        gg = affinity.translate(g, -mid, -(r_in + cap))
        gg = affinity.rotate(gg, math.degrees(th), origin=(0, 0))
        out.append(affinity.translate(gg, cx, cy))
    return unary_union(out)


def fit_arc(key, s, cap, cmin, modes, r, max_deg, track, long_deg=None):
    """Largest cap (wide, then condensed, shrinking) whose arc stays within +-max_deg; a line that still does not
    fit at the smallest cap may run on to +-long_deg (long names)."""
    for c, m in AP.candidates(cap, cmin, modes):
        if AP.line_width(s, c, m, track) / r <= math.radians(2 * max_deg) + 1e-9:
            return c, m
    if long_deg and AP.line_width(s, cmin, modes[-1], track) / r <= math.radians(2 * long_deg) + 1e-9:
        return cmin, modes[-1]
    raise ValueError(f"{key} '{s}' too long for its arc at >= {cmin:g} mm caps -> NEEDS_REVIEW")


def fit_flat(key, s, cap, cmin, modes, width):
    for c, m in AP.candidates(cap, cmin, modes):
        if AP.line_width(s, c, m) <= width + 1e-6:
            return c, m
    raise ValueError(f"{key} '{s}' too long for the {width:.0f} mm line at >= {cmin:g} mm caps -> NEEDS_REVIEW")


def board_text(title, name, year):
    title, name, year = norm(title), norm(name), norm(year)
    if title not in TITLES:
        raise ValueError(f"title must be one of {', '.join(TITLES)}")
    if not name:
        raise ValueError("name is required")
    if not (len(year) == 4 and year.isdigit()):
        raise ValueError("year must be 4 digits")
    caps = {}
    c, m = fit_arc("title", title, *L_TITLE[:2], L_TITLE[2], R_IN, MAX_T, T_TRACK)
    caps["title"] = (c, m)
    gt = AP.arc_line(title, c, m, CX, CY, R_IN, T_TRACK)
    c, m = fit_arc("name", name, *L_NAME[:2], L_NAME[2], R_IN, MAX_N, N_TRACK, MAX_N_LONG)
    caps["name"] = (c, m)
    gn = bottom_arc(name, c, m, CX, CY, R_IN, N_TRACK)
    c, m = fit_flat("year", year, *L_YEAR[:2], L_YEAR[2], YEAR_W)
    caps["year"] = (c, m)
    gy = AP.flat_line(year, c, m, CX, YEAR_CY - c / 2)
    return unary_union([gt, gn, gy]), caps, dict(title=title, name=name, year=year)


# ------------------------------------------------------------------ shapes
def _closing(g, r):
    return g.buffer(r, quad_segs=16).buffer(-r, quad_segs=16)


def peel_shape():
    blade = G.circle(CX, CY, R, 128)
    handle = G.rrect(HW, H - (2 * R - 20.0), HW / 2 - 0.01, CX - HW / 2, 2 * R - 20.0, 24)
    p = _closing(unary_union([blade, handle]), FLARE)
    return p.difference(G.circle(CX, H - HOLE_DROP, HOLE_R, 32)).simplify(0.02)


def _polar(fn, n=720):
    return Polygon([(CX + fn(a) * math.cos(a), CY + fn(a) * math.sin(a))
                    for a in (2 * math.pi * i / n for i in range(n))])


def _r_out(a):
    return PR - SCAL_A * (1.0 - abs(math.cos(SCAL_N / 2 * a)))


def pizza_shape():
    disc = _polar(_r_out)
    r1 = PR - SCAL_A - CRUST - SLOT_W / 2        # slot centre-line end: the crust band stays solid
    slots, peps = [], []
    for k in range(4):
        a = math.radians(SLOT_ROT + 45.0 * k)
        for sgn in (1, -1):
            x0, y0 = CX + sgn * HUB * math.cos(a), CY + sgn * HUB * math.sin(a)
            x1, y1 = CX + sgn * r1 * math.cos(a), CY + sgn * r1 * math.sin(a)
            slots.append(LineString([(x0, y0), (x1, y1)]).buffer(SLOT_W / 2, quad_segs=12))
    for k in range(8):
        mid = math.radians(SLOT_ROT + 22.5 + 45.0 * k)
        sg = 1 if k % 2 == 0 else -1
        for r, off in PEPS:
            a = mid + sg * off
            peps.append(G.circle(CX + r * math.cos(a), CY + r * math.sin(a), PEP_R, 32))
    return disc.difference(unary_union(slots + peps)).simplify(0.02)


# ------------------------------------------------------------------ build
def parts_for(title=TITLE, name=NAME, year=YEAR):
    peel = peel_shape()
    pizza = pizza_shape()
    eng, caps, vals = board_text(title, name, year)
    if not peel.buffer(-EDGE + 1e-6).contains(eng):
        raise ValueError(f"engraving runs within {EDGE:g} mm of the peel edge")
    if G.circle(CX, CY, PR + CLEAR - 0.01, 128).intersects(eng):
        raise ValueError("text runs into the pizza")
    if eng.intersects(G.circle(CX, H - HOLE_DROP, HOLE_R + EDGE, 32)):
        raise ValueError("year runs into the hang hole")
    ms, mg = min_stroke(eng), min_gap(eng)
    mw = min(min_web(pizza), min_web(peel))
    mc = min(c for c, _ in caps.values())
    if ms < MIN_STROKE:
        raise ValueError(f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm")
    if mg < MIN_GAP:
        raise ValueError(f"engraved gap {mg:.2f} mm < {MIN_GAP} mm")
    if mw < MIN_WEB:
        raise ValueError(f"acrylic / peel web {mw:.2f} mm < {MIN_WEB} mm")
    if mc < MIN_TEXT - 1e-6:
        raise ValueError(f"text {mc:.1f} mm < {MIN_TEXT} mm")
    return peel, pizza, eng, caps, vals, dict(stroke=ms, gap=mg, web=mw, text=mc)


def _up(u, v, w):
    """Pose of a flat part with board coords (u, v) at world x = u - R, z = v, front face depth w (0 = back)."""
    return Pose((u - R, -w, v), (90.0, 0.0, 0.0))


def build(title=TITLE, name=NAME, year=YEAR, price=PRICE):
    """Personalised parts (peel, pizza) + components + info. Raises ValueError -> NEEDS_REVIEW."""
    peel, pizza, eng, caps, vals, meas = parts_for(title, name, year)
    px0, py0 = pizza.bounds[:2]
    parts = [
        Part("peel", MB, peel, engrave=eng, poses=[_up(0.0, 0.0, 0.0)],
             note=f"Walnut 3.2 pizza peel, {2 * R:.0f} x {H:.0f} ({2 * R:.0f} round blade, {HW:.0f} mm handle, "
                  f"{2 * HOLE_R:.0f} mm hang hole): title arched over the pizza, name arched under it, year across "
                  f"the handle (per order)."),
        Part("pizza", MK, affinity.translate(pizza, -px0, -py0), poses=[_up(px0, py0, tb)],
             note=f"Gold mirror acrylic 3: pizza, {2 * PR:.0f} mm across, scalloped crust, 8 slices, 16 pepperoni "
                  f"holes. Glue on centred: scallop tips {R - PR:.0f} mm in from the blade edge all round."),
    ]
    comps = [Component("felt_dot", "cyl", (5.0, 1.5), "rubber",
                       [Pose((x, 0.0, z), (-90.0, 0.0, 0.0))
                        for x, z in ((-55.0, 40.0), (55.0, 40.0), (-55.0, 150.0), (55.0, 150.0))],
                       note="included: 4 felt dots on the back")]
    if fab(parts) > fab_max(price) + 1e-9:
        raise ValueError(f"parts cost ${fab(parts):.2f} > ${fab_max(price):.2f} budget (50% margin) -> NEEDS_REVIEW")
    return parts, comps, dict(caps=caps, vals=vals, text_sqin=costing.engrave_sqin(eng), **meas)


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


def margin(parts, n=10, price=PRICE):
    c, _ = unit_cost(parts, n, price)
    return (price - c) / price


NOTES = """Niche list: food / cook-off awards (build_priority_70 row 13, BUILD at $79 / ~55.9%, ceiling ${ceil:.0f}). **Price ${price}**: the $79 pre-screen fails the 50% margin (its 7.8 sq in engraving estimate; arched words bill at their bounding boxes, ~{eng:.0f} sq in here).

**Design.** A walnut 3.2 pizza peel ({w:.0f} x {h:.0f} mm: {w:.0f} round blade, {hw:.0f} mm handle flaring into it, {hole:.0f} mm hang hole) carries a raised gold mirror acrylic pizza ({pd:.0f} mm across, one piece) with a scalloped crust edge, 8 slices (4 through-slots {sw:.1f} mm wide from {hub:.1f} mm off the centre out to a solid {crust:.0f} mm crust band, so it stays one piece) and 16 round pepperoni holes ({pep:.1f} mm). Simplified for cost: the concept's separate wavy crust line (a second gold ring with a walnut gap) is dropped (~$5 of cut and material). Engraved in Outfit SemiBold capitals (award-plaque engine, per-glyph bolding to >= 2 mm strokes): the title arched over the pizza ({tcap}), the name arched under it ({ncap}), the year across the handle ({ycap}). Nothing under 10 mm.

**Display.** Wall: through the peel's own {hole:.0f} mm hang hole on the included brass 38 mm (1.5 in) picture nail driven at 45 deg into drywall or wood (or a #6 x 1 in pan-head screw with a plug). It hangs plumb under its own weight; 4 felt dots on the back (2 at the lower blade, 2 at the shoulders) hold it flat 1.5 mm off the wall and stop it swinging, so no sawtooth is needed. Indoor use only.

**Vendor.** Ponoko only, one order (walnut peel, gold mirror pizza), vendors {{"*": "Ponoko"}}. Costed at costing.py's Pololu-route rates as the Ponoko proxy (walnut_3 $8/sq ft, acrylic_gold_3 $9/sq ft, $0.15/in cut, $1/sq in engraving).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> title, name, year -> `personalize.py --csv` writes the peel file (the pizza is a standard file) and the packing slip | Store automation | Anything that fails the fit / stroke / gap / web / cost checks goes to NEEDS_REVIEW.csv |
| Cut + engrave walnut peel, cut the gold mirror pizza | Ponoko (one order) | Finished off the laser |
| Glue sachet, felt dots, picture nail, mailer | Hardware supplier, drop-shipped | Stock items |
| Glue the pizza on, stick the felt dots, hang | Customer (~5 min + 1 h glue) | |
| Andrew touch | None in the routine flow | |
"""


@product
def pizza_peel_champion_plaque():
    parts, comps, info = build()
    peel, pizza = parts
    assert info["stroke"] >= MIN_STROKE and info["gap"] >= MIN_GAP and info["web"] >= MIN_WEB
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    cl10, vl = unit_cost(lp, 10)
    vals, caps = info["vals"], info["caps"]
    prod = Product(
        SLUG, "Pizza Peel Champion Plaque", PRICE, "award",
        f"Pizza competition champion wall plaque, {2 * R:.0f} x {H:.0f} x {tb + tk:.1f} mm ({2 * R / 25.4:.1f} x "
        f"{H / 25.4:.1f} in): a walnut pizza peel with a raised gold mirror acrylic pizza on the blade, "
        f"\"{vals['title']}\" arched over it, \"{vals['name']}\" arched under it and \"{vals['year']}\" on the handle. "
        f"Hangs from the peel's own hang hole.",
        parts, components=comps, camera="wall", stand="wall", lean=0.0, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 black felt dots, 10 mm (back)",
                  "1 brass picture nail, 38 mm (1.5 in)"],
        assembly=[
            "Peel the protective film off the back of the gold pizza only (keep the front film on).",
            "Lay the peel face up. Spread a thin film of glue on the back of the pizza, 3 mm in from its edges and "
            f"away from the holes, and press it on centred on the blade: the scallop tips sit {R - PR:.0f} mm in from "
            "the blade edge all round (check with a ruler at 4 points; the arched text is concentric with it). Put a "
            "book on it for 1 hour, then peel the front film off the gold.",
            "Stick the 4 felt dots on the back: 2 near the bottom of the blade, 2 at the shoulders.",
            f"Hang it through the {2 * HOLE_R:.0f} mm hole on the brass nail (driven in at 45 deg, head up) or a #6 "
            "screw. Indoor use only.",
        ],
        sample_text=f"{vals['title']} / {vals['name']} / {vals['year']}",
        personalization="Title (PIZZA CHAMPION, BEST PIZZA, PEOPLE'S CHOICE, PIZZA MASTER, 1ST PLACE PIZZA or BEST "
                        "IN SHOW), name (up to 20 characters), 4-digit year. Bold capitals; the name is 16.5 mm "
                        "caps, condensing / shrinking to 10 mm to stay on its arc.",
    )
    prod._hw_cost = HW_COST
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    eng_l = sum(r["eng_sqin"] for r in cost_rows(lp))
    c79, _ = unit_cost(parts, 10, TARGET)

    def cs(k, cc=caps):
        return f"{cc[k][0]:g} mm {cc[k][1]}"
    tab = "\n".join(f"| {r['part']} | {r['qty']} | {r['material']} | ${r['mat']:.2f} | {r['cut_in']:.0f} in "
                    f"${r['cut']:.2f} | {r['eng_sqin']:.2f} sq in ${r['eng']:.2f} |" for r in rows)
    prod.process_notes = (
        NOTES.format(ceil=CEILING, price=PRICE, eng=eng, w=2 * R, h=H, hw=HW, hole=2 * HOLE_R, pd=2 * PR, crust=CRUST,
                     sw=SLOT_W, hub=HUB, pep=2 * PEP_R, tcap=cs("title"), ncap=cs("name"), ycap=cs("year"))
        + "\n## Parts cost (default)\n\n| Part | Qty | Material | Material | Cut | Engrave |\n|---|---|---|---|---|---|\n"
        + tab
        + f"\n\n## Cost (costing.py rates x quantity, Ponoko + $50 floor)\n\nDefault ({vals['title']} / "
          f"{vals['name']} / {vals['year']}): fab ${v:.2f}, unit batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%**; single unit ${c1:.2f} ({(PRICE - c1) / PRICE * 100:.1f}%). "
          f"Long ({linfo['vals']['title']} / {linfo['vals']['name']} ({cs('name', linfo['caps'])}) / 2027): fab "
          f"${vl:.2f}, unit ${cl10:.2f}, margin **{(PRICE - cl10) / PRICE * 100:.1f}%**. At the ${TARGET} pre-screen "
          f"price the default would be {(TARGET - c79) / TARGET * 100:.1f}%. Floor at batch 10: ${v * 10:.0f} / "
          f"${vl * 10:.0f} of parts per order vs $50 (not binding). Engraved {eng:.2f} sq in billed "
          f"(long {eng_l:.2f}). EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod


if __name__ == "__main__":
    pe, pz = peel_shape(), pizza_shape()
    print("peel", [round(x, 1) for x in pe.bounds], "web", round(min_web(pe), 2))
    print("pizza", [round(x, 1) for x in pz.bounds], "web", round(min_web(pz), 2), "cut in",
          round(pz.boundary.length / 25.4, 1), "pieces", len(G.polys(pz)))
    for case in [dict(title=t) for t in TITLES] + [LONG, dict(name="Jo Li")]:
        p, _, info = build(price=CEILING, **case)
        c10, v = unit_cost(p, 10)
        print(case, {k: round(x, 2) for k, x in info.items() if k in ("stroke", "gap", "web", "text", "text_sqin")},
              info["caps"])
        for r in cost_rows(p):
            print("   ", r["part"], r["qty"], f"mat {r['mat']:.2f} cut {r['cut_in']:.1f} in ${r['cut']:.2f} eng "
                  f"{r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
        for pr in (TARGET, PRICE, CEILING):
            c, _ = unit_cost(p, 10, pr)
            print(f"   ${pr:g}: fab ${v:.2f}  unit10 ${c:.2f}  margin {(pr - c) / pr * 100:.1f}%  "
                  f"floor binding: {v * 10 < PONOKO_MIN}")
