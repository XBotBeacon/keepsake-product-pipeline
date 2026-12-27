"""Niche kit (2027-10, model railroading): golden spike layout completion plaque (MODEL_QUEUE row 97,
build_priority_70 rank 14).

Concept: 09_Ideabook/image_queue/out/concept/golden-spike-layout-plaque/main.png: a stadium-shaped (fully rounded
ends) walnut plaque with a raised birch rail tie across the middle (small notches in its ends) and a gold mirror
railroad spike laid along the tie's top edge, head at the left. Engraved in bold capitals: LAST SPIKE above, the
railroad name on the tie, COMPLETED 2027 below. Propped on a desk.

Parts (4 laser parts, 5 pieces, 3 materials, 1 vendor: Ponoko, one order):
  back   walnut 3.2, 280 x 150 stadium (R75 ends). Title above and completed line below the tie engraved. (Ponoko)
  tie    birch 3, 236 x 44 rail tie with notched ends, railroad name engraved, glued on the back.      (Ponoko)
  spike  gold mirror acrylic 3 (acrylic_gold_3), 200 x 40 railroad spike profile (head, shank, chisel
         point), glued along the tie's top edge.                                                        (Ponoko)
  foot   walnut 3.2 x 2, slot-in desk feet: the plaque's bottom edge drops into an angled slot and leans
         back 12 deg. Pull them off to hang it.                                                         (Ponoko)
Bought: glue sachet (tie), 6 ultra-clear glue dots (spike), 4 felt dots, self-adhesive sawtooth hanger, printed
placement card, flat mailer.

Lettering engine (glyph / run / flat_line / candidates) and min_stroke / min_gap / min_web are imported from
award_plaque_common.py (read-only use; it registers no product). Foot / lean pose copied from
kit_key_to_city_display_plaque.py.

World: plaque centred on x = 0; it stands in the feet leaning back LEAN deg, its rear-bottom edge at y = 0,
z = SLOT_Z; front toward -Y, desk at z = 0, mm.
"""
import math
import os
import sys
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from award_plaque_common import (candidates, flat_line, line_width, min_gap, min_stroke,  # noqa: E402,F401
                                 min_web, norm)
from builders import T  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "golden-spike-layout-plaque"
TITLES = ("LAST SPIKE", "GOLDEN SPIKE", "FINAL SPIKE", "THE LAST SPIKE")
TITLE, RAILROAD, COMPLETED = "LAST SPIKE", "Pine Ridge RR", "Completed 2027"        # concept text
LONG = dict(title="THE LAST SPIKE", railroad="Chesapeake & Blue Mtn RR", completed="Completed October 2027")
PRICE = 85
MEDIAN, CEILING = 85.0, 106.0

MB, MT, MS = "walnut_3", "birch_3", "acrylic_gold_3"   # all have costing.py rates (Pololu-route proxy for Ponoko)
tb, tt, ts = T(MB), T(MT), T(MS)

# ------------------------------------------------------------------ dimensions (mm, board lower-left = 0, 0)
BW, BH = 280.0, 150.0
BR = BH / 2                          # stadium: fully rounded ends
EDGE = 12.0                          # engraving keeps this far inside the board edge
CLEAR = 6.0                          # board engraving keeps this far from the tie / spike
TIE_X0, TIE_Y0, TIE_W, TIE_H = 22.0, 44.0, 236.0, 44.0
TIE_EDGE = 4.5                       # tie engraving keeps this far inside the tie edge
TIE_CLEAR = 4.0                      # tie engraving keeps this far from the spike
NOTCH_D, NOTCH_H, NOTCH_V = 3.0, 6.0, 0.42   # end notches: depth, height, centre at this fraction of the tie height
# spike profile (board coords): head block at the left, shank along the tie top edge, chisel point at the right
HEAD_X0, HEAD_W, HEAD_Y0, HEAD_H, HEAD_R = 30.0, 12.0, 66.0, 40.0, 3.5
SH_Y0, SH_H = 79.0, 17.0             # shank overlaps the tie top edge (y = 88) by 9 mm for the glue dots
SH_X1, TIP_X = 206.0, 230.0          # shank end, point
HANGER_DROP = 20.0

LEAN = 12.0                          # deg the plaque leans back in the feet
SLOT_Z = 6.0                         # plaque bottom edge height in the feet
SLOT_CLR = 0.15                      # slot clearance each side (3.2 walnut -> 3.5 slot)
FOOT_X = 45.0                        # foot centre lines at x = +-FOOT_X (stadium flat bottom is +-65)

MIN_STROKE, MIN_GAP, MIN_WEB, MIN_TEXT = 2.0, 1.5, 2.0, 6.0

# line layouts: key, nominal cap, min cap, baseline at nominal cap, fit modes
LAYOUT = [("title", 19.0, 10.0, 112.0, ("wide", "cond")),
          ("completed", 16.0, 10.0, 19.0, ("wide", "cond"))]
TIE_LINE = ("railroad", 13.0, 10.0, 56.0, ("wide", "cond"))

HW_COST = 0.75      # ESTIMATE: glue sachet 0.30, 6 glue dots 0.10, 4 felt dots 0.20, sawtooth hanger 0.15
BOX = 2.10          # ESTIMATE: 320 x 200 flat kraft mailer + stiffener 1.80, printed placement card 0.30
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 6 glue dots, 4 felt dots, sawtooth hanger, 320 x 200 flat "
          "mailer + placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0


# ------------------------------------------------------------------ shapes
def back_shape():
    return G.rrect(BW, BH, BR - 0.01, res=48)


def _closing(g, r):
    return g.buffer(r, quad_segs=12).buffer(-r, quad_segs=12)


def _opening(g, r):
    return g.buffer(-r, quad_segs=12).buffer(r, quad_segs=12)


@lru_cache(maxsize=None)
def tie_shape():
    """Rail tie on the board (board coords): a plank with a small rectangular notch in each end and 1.5 mm
    chamfered corners."""
    x0, y0, x1, y1 = TIE_X0, TIE_Y0, TIE_X0 + TIE_W, TIE_Y0 + TIE_H
    c = 1.5
    t = Polygon([(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c),
                 (x0, y0 + c)])
    nl = y0 + TIE_H * NOTCH_V                  # left notch lower on the end, right notch higher (concept)
    nr = y0 + TIE_H * (1 - NOTCH_V)
    t = t.difference(box(x0 - 1, nl - NOTCH_H / 2, x0 + NOTCH_D, nl + NOTCH_H / 2))
    t = t.difference(box(x1 - NOTCH_D, nr - NOTCH_H / 2, x1 + 1, nr + NOTCH_H / 2))
    return t


@lru_cache(maxsize=None)
def spike_shape():
    """Railroad spike side profile on the board (board coords)."""
    head = G.rrect(HEAD_W, HEAD_H, HEAD_R, HEAD_X0, HEAD_Y0)
    hx1 = HEAD_X0 + HEAD_W
    mid = SH_Y0 + SH_H / 2
    shank = Polygon([(hx1 - 1.0, SH_Y0), (SH_X1, SH_Y0), (TIP_X, mid - 2.0), (TIP_X, mid - 0.5),
                     (SH_X1, SH_Y0 + SH_H), (hx1 - 1.0, SH_Y0 + SH_H)])
    s = _closing(unary_union([head, shank]), 4.0)                  # fillets under the head
    return s.simplify(0.02)


def avail_width(y0, y1):
    """Width of the inset board (EDGE in from the stadium outline) over the band y0..y1."""
    r = BR - EDGE
    w = BW - 2 * BR
    worst = max(abs(y0 - BR), abs(y1 - BR))
    if worst >= r:
        return 0.0
    return w + 2 * math.sqrt(r * r - worst * worst)


def _fit(key, s, cap, cmin, base, modes, width_fn):
    for c, m in candidates(cap, cmin, modes):
        b = base + (cap - c) / 2
        if line_width(s, c, m) <= width_fn(b - 0.5, b + c + 0.5) + 1e-6:
            return c, m, b
    raise ValueError(f"{key} '{s}' too long for its line at >= {cmin:g} mm caps -> NEEDS_REVIEW")


def board_text(title, railroad, completed):
    title = norm(title)
    if title not in TITLES:
        raise ValueError(f"title must be one of {', '.join(TITLES)}")
    vals = dict(title=title, railroad=norm(railroad), completed=norm(completed))
    for k, v in vals.items():
        if not v:
            raise ValueError(f"{k} is required")
    geo, caps = [], {}
    for key, cap, cmin, base, modes in LAYOUT:
        c, m, b = _fit(key, vals[key], cap, cmin, base, modes, avail_width)
        geo.append(flat_line(vals[key], c, m, BW / 2, b))
        caps[key] = (c, m)
    # tie line: between the spike head and the tie's right end, under the shank
    tx0 = HEAD_X0 + HEAD_W + TIE_CLEAR
    tx1 = TIE_X0 + TIE_W - NOTCH_D - TIE_EDGE
    key, cap, cmin, base, modes = TIE_LINE
    c, m, b = _fit(key, vals[key], cap, cmin, base, modes, lambda a, z: tx1 - tx0)
    tie_eng = flat_line(vals[key], c, m, (tx0 + tx1) / 2, b)
    caps[key] = (c, m)
    return unary_union(geo), tie_eng, caps, vals


@lru_cache(maxsize=None)
def foot_shape():
    """Slot-in desk foot (side profile, local x = depth from the front, local y = height). The plaque's bottom edge
    drops into the angled slot; returns (shape, x offset of the plaque's rear-bottom edge in local x).
    Copied from kit_key_to_city_display_plaque.py."""
    s, c = math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN))

    def board_local(w0, w1, v0, v1):      # rectangle in plaque coords (w = thickness toward front, v = up the plaque)
        pts = [(w0, v0), (w1, v0), (w1, v1), (w0, v1)]
        return Polygon([(-w * c + v * s, SLOT_Z + w * s + v * c) for w, v in pts])   # world (Y, Z)

    t = tb
    base = box(-22.0, 0.0, 48.0, 8.0)
    lip = board_local(t + SLOT_CLR, t + SLOT_CLR + 6.0, -10.0, 10.0)
    rear = board_local(-SLOT_CLR - 6.0, -SLOT_CLR, -10.0, 30.0)
    under = board_local(-SLOT_CLR - 6.0, t + SLOT_CLR + 6.0, -10.0, 0.5)
    f = unary_union([base, lip, rear, under]).intersection(box(-60, 0, 80, 80))
    f = _opening(_closing(f, 6.0), 1.5)
    slot = board_local(-SLOT_CLR, t + SLOT_CLR, 0.0, 60.0)
    f = f.difference(slot).simplify(0.02)
    x0 = f.bounds[0]
    return affinity.translate(f, -x0, 0.0), -x0


# ------------------------------------------------------------------ build
def parts_for(title=TITLE, railroad=RAILROAD, completed=COMPLETED):
    board, tie, spike = back_shape(), tie_shape(), spike_shape()
    eng, tie_eng, caps, vals = board_text(title, railroad, completed)
    if not board.buffer(-EDGE + 1e-6).contains(eng):
        raise ValueError(f"engraving runs within {EDGE:g} mm of the board edge")
    if unary_union([tie, spike]).buffer(CLEAR).intersects(eng):
        raise ValueError("board text runs into the tie or spike")
    if not tie.buffer(-TIE_EDGE + 1e-6).contains(tie_eng):
        raise ValueError(f"railroad name runs within {TIE_EDGE:g} mm of the tie edge")
    if spike.buffer(TIE_CLEAR).intersects(tie_eng):
        raise ValueError("railroad name runs under the spike")
    if not board.buffer(-6.0).contains(unary_union([tie, spike])):
        raise ValueError("tie / spike runs off the board")
    allg = unary_union([eng, tie_eng])
    ms, mg = min_stroke(allg), min(min_gap(eng), min_gap(tie_eng))
    mw = min(min_web(spike), min_web(tie))
    mc = min(c for c, _ in caps.values())
    if ms < MIN_STROKE:
        raise ValueError(f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm")
    if mg < MIN_GAP:
        raise ValueError(f"engraved gap {mg:.2f} mm < {MIN_GAP} mm")
    if mw < MIN_WEB:
        raise ValueError(f"cut web {mw:.2f} mm < {MIN_WEB} mm")
    if mc < MIN_TEXT - 1e-6:
        raise ValueError(f"text {mc:.1f} mm < {MIN_TEXT} mm")
    return board, tie, spike, eng, tie_eng, caps, vals, dict(stroke=ms, gap=mg, web=mw, text=mc)


def _lean_pose(x_left, u, v, w):
    """Pose of a part lying on the plaque at plaque coords (u, v) on the face at depth w (0 = rear face)."""
    a = math.radians(90.0 - LEAN)
    return Pose((x_left + u, v * math.cos(a) - w * math.sin(a), SLOT_Z + v * math.sin(a) + w * math.cos(a)),
                (90.0 - LEAN, 0.0, 0.0))


def build(title=TITLE, railroad=RAILROAD, completed=COMPLETED):
    """Personalised parts (back, tie) + standard parts (spike, foot) + components + info.
    Raises ValueError -> NEEDS_REVIEW."""
    board, tie, spike, eng, tie_eng, caps, vals, meas = parts_for(title, railroad, completed)
    x0 = -BW / 2
    tx0, ty0 = tie.bounds[:2]
    sx0, sy0 = spike.bounds[:2]
    fs, fy = foot_shape()
    parts = [
        Part("back", MB, board, engrave=eng, poses=[_lean_pose(x0, 0.0, 0.0, 0.0)],
             note=f"Walnut 3.2 back, {BW:.0f} x {BH:.0f} stadium (R{BR:.0f} ends): title and completed line "
                  f"engraved (per order)."),
        Part("tie", MT, affinity.translate(tie, -tx0, -ty0), engrave=affinity.translate(tie_eng, -tx0, -ty0),
             poses=[_lean_pose(x0 + tx0, 0.0, ty0, tb)],
             note=f"Birch 3 rail tie, {TIE_W:.0f} x {TIE_H:.0f}, notched ends: railroad name engraved (per order). "
                  f"Glue on centred, its bottom edge {TIE_Y0:.0f} mm above the board's bottom edge (placement card)."),
        Part("spike", MS, affinity.translate(spike, -sx0, -sy0), poses=[_lean_pose(x0 + sx0, 0.0, sy0, tb + tt)],
             note=f"Gold mirror acrylic 3 railroad spike, {spike.bounds[2] - sx0:.0f} x {spike.bounds[3] - sy0:.0f}"
                  f" mm. Glue dots onto the tie: shank along the tie's top edge, head at the left end."),
        Part("foot", MB, fs, poses=[Pose((xc + tb / 2, -fy, 0.0), (90.0, 0.0, 90.0)) for xc in (-FOOT_X, FOOT_X)],
             note=f"Walnut 3.2 slot-in desk foot x 2: the plaque's bottom edge drops into the slot, "
                  f"{FOOT_X:.0f} mm either side of centre, and leans back {LEAN:.0f} deg."),
    ]
    hz = BH - HANGER_DROP - 4.0
    hp = _lean_pose(-20.0, 0.0, hz, -1.0)
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                       [Pose(hp.loc, (-LEAN, 0.0, 0.0))], note="included: self-adhesive sawtooth hanger (wall)")]
    if fab(parts) > fab_max() + 1e-9:
        raise ValueError(f"parts cost ${fab(parts):.2f} > ${fab_max():.2f} budget (50% margin) -> NEEDS_REVIEW")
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


NOTES = """Niche list: model railroading (build_priority_70 rank 14, BUILD, $85 at ~57.2%, ceiling ${ceil:.0f}, build by Oct 2027). No direct comp; research retail used as the median (${median:.0f}). Price ${price}.

**Design.** A walnut 3.2 stadium back ({bw:.0f} x {bh:.0f} mm, fully rounded R{br:.0f} ends) carries a raised birch rail tie ({tw:.0f} x {th:.0f} mm, small notches in its ends) across the middle and a gold mirror acrylic railroad spike ({sw:.0f} x {sh:.0f} mm: head block, shank, chisel point) laid along the tie's top edge, head at the left. Engraved in Outfit SemiBold capitals (award-plaque engine, per-glyph bolding to >= 2 mm strokes): the title above ({tcap}), the railroad name on the tie ({rcap}) and the completed line below ({ccap}). Lines condense and shrink to fit, never under 10 mm. No wood-grain or spike-hole engraving on the tie (kept off for the budget; the concept shows a plain tie).

**Display.** Desk (default, as the concept): two slot-in walnut feet; the plaque's bottom edge drops into their {slot:.1f} mm angled slots, {fx:.0f} mm either side of centre (inside the 130 mm flat of the stadium), and leans back {lean:.0f} deg (felt dots under the feet). Wall: pull the feet off; self-adhesive sawtooth hanger centred on the back, {hd:.0f} mm below the top edge.

**Vendor.** Ponoko only, one order (walnut back + 2 feet, birch tie, gold mirror spike), vendors {{"*": "Ponoko"}}. Costed at costing.py's Pololu-route rates as the Ponoko proxy (walnut_3 $8/sq ft, birch_3 $3/sq ft, acrylic_gold_3 $9/sq ft, $0.15/in cut, $1/sq in engraving), feet counted x 2.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> title, railroad name, completed line -> `personalize.py --csv` writes the back and tie files (spike and feet are standard files) and the packing slip | Store automation | Anything that fails the fit / stroke / gap / web / cost checks goes to NEEDS_REVIEW.csv |
| Cut + engrave walnut back and birch tie, cut 2 walnut feet and the gold mirror spike | Ponoko (one order) | Finished off the laser |
| Glue sachet, glue dots, felt dots, sawtooth hanger, mailer, placement card | Hardware supplier, drop-shipped | Stock items; the card is generic (tie + spike outlines in position) |
| Glue the tie on, stick the spike on with glue dots, felt dots / hanger, slot the feet on | Customer (~5 min + 1 h glue) | |
| Andrew touch | None in the routine flow | |
"""


@product
def golden_spike_layout_plaque():
    parts, comps, info = build()
    back, tie, spike, foot = parts
    assert info["stroke"] >= MIN_STROKE and info["gap"] >= MIN_GAP and info["web"] >= MIN_WEB
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    cl10, vl = unit_cost(lp, 10)
    vals, caps = info["vals"], info["caps"]
    prod = Product(
        SLUG, "Golden Spike Layout Plaque", PRICE, "hobby",
        f"Model railroad layout completion plaque, {BW:.0f} x {BH:.0f} x {tb + tt + ts:.1f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): rounded walnut back with a raised birch rail tie and a gold mirror acrylic railroad "
        f"spike laid along it; \"{vals['title']}\" engraved above, \"{vals['railroad']}\" on the tie and "
        f"\"{vals['completed']}\" below. Stands on a desk in two slot-in walnut feet or hangs on the wall.",
        parts, components=comps, camera="front_3q", stand="table", lean=0.0, priority=1,
        hardware=["Wood glue sachet (~3 ml, tie to back)",
                  "6 ultra-clear permanent glue dots, 8 mm (spike to tie)",
                  "4 clear felt bumper dots (under the feet)",
                  "Self-adhesive sawtooth hanger (wall display)",
                  "Printed placement card (generic): tie and spike outlines in position, full size"],
        assembly=[
            "Lay the walnut back face up and lay the placement card on it, edges together.",
            "Spread a thin film of glue on the back of the birch tie, 3 mm in from its edges, slide the card out and "
            f"press the tie in place, centred, its bottom edge {TIE_Y0:.0f} mm above the board's bottom edge. Put a "
            "book on it for 1 hour.",
            "Peel the protective film off the back of the gold spike. Stick 4 glue dots along the lower edge of the "
            "shank and 2 on the lower half of the head, then press the spike on: shank along the tie's top edge "
            f"(about {TIE_Y0 + TIE_H - SH_Y0:.0f} mm of it on the tie), head over the left end of the tie. Peel the "
            "front film off the gold.",
            "Desk: stick two felt dots under each foot, stand the feet up and drop the plaque's bottom edge into "
            f"their slots, {FOOT_X:.0f} mm either side of the centre; it leans back {LEAN:.0f} deg.",
            f"Wall: leave the feet off and stick the sawtooth hanger centred on the back, {HANGER_DROP:.0f} mm below "
            "the top edge. Indoor use only.",
        ],
        sample_text=f"{vals['title']} / {vals['railroad']} / {vals['completed']}",
        personalization="Title (LAST SPIKE, GOLDEN SPIKE, FINAL SPIKE or THE LAST SPIKE), railroad name (on the "
                        "tie), completed line (e.g. COMPLETED 2027). Bold capitals; lines condense and shrink to "
                        "10 mm for long names.",
    )
    prod._hw_cost = HW_COST
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    eng_l = sum(r["eng_sqin"] for r in cost_rows(lp))

    def cs(k, cc=caps):
        return f"{cc[k][0]:g} mm {cc[k][1]}"
    tab = "\n".join(f"| {r['part']} | {r['qty']} | {r['material']} | ${r['mat']:.2f} | {r['cut_in']:.0f} in "
                    f"${r['cut']:.2f} | {r['eng_sqin']:.2f} sq in ${r['eng']:.2f} |" for r in rows)
    sw, sh = spike.shape.bounds[2], spike.shape.bounds[3]
    prod.process_notes = (
        NOTES.format(median=MEDIAN, ceil=CEILING, price=PRICE, bw=BW, bh=BH, br=BR, tw=TIE_W, th=TIE_H, sw=sw,
                     sh=sh, tcap=cs("title"), rcap=cs("railroad"), ccap=cs("completed"), slot=tb + 2 * SLOT_CLR,
                     fx=FOOT_X, lean=LEAN, hd=HANGER_DROP)
        + "\n## Parts cost (default)\n\n| Part | Qty | Material | Material | Cut | Engrave |\n|---|---|---|---|---|---|\n"
        + tab
        + f"\n\n## Cost (costing.py rates x quantity, Ponoko + $50 floor)\n\nDefault ({vals['title']} / "
          f"{vals['railroad']} / {vals['completed']}): fab ${v:.2f}, unit batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%**; single unit ${c1:.2f} ({(PRICE - c1) / PRICE * 100:.1f}%). "
          f"Long ({linfo['vals']['title']} / {linfo['vals']['railroad']} ({cs('railroad', linfo['caps'])}) / "
          f"{linfo['vals']['completed']}): fab ${vl:.2f}, unit ${cl10:.2f}, margin "
          f"**{(PRICE - cl10) / PRICE * 100:.1f}%**. Floor at batch 10: ${v * 10:.0f} / ${vl * 10:.0f} of parts per "
          f"order vs $50 (not binding). Engraved {eng:.2f} sq in (long {eng_l:.2f}). EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod


if __name__ == "__main__":
    s = spike_shape()
    print("spike", [round(x, 1) for x in s.bounds], "web", round(min_web(s), 2), "cut mm", round(s.boundary.length))
    t = tie_shape()
    print("tie", [round(x, 1) for x in t.bounds], "web", round(min_web(t), 2), "cut mm", round(t.boundary.length))
    fs, fy = foot_shape()
    print("foot", [round(x, 1) for x in fs.bounds], "web", round(min_web(fs), 2))
    print("fab_max", round(fab_max(), 2))
    for case in (dict(), LONG, dict(title="GOLDEN SPIKE", railroad="Pine Ridge RR", completed="Completed 2027"),
                 dict(title="FINAL SPIKE", railroad="B&O", completed="2027")):
        p, _, info = build(**case)
        c10, v = unit_cost(p, 10)
        print(case or "default", {k: round(x, 2) for k, x in info.items() if k in ("stroke", "gap", "web", "text")},
              info["caps"])
        for r in cost_rows(p):
            print("   ", r["part"], r["qty"], f"mat {r['mat']:.2f} cut {r['cut_in']:.1f} in ${r['cut']:.2f} eng "
                  f"{r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
        print(f"   fab ${v:.2f}  unit10 ${c10:.2f}  margin {(PRICE - c10) / PRICE * 100:.1f}%  floor binding: "
              f"{v * 10 < PONOKO_MIN}  lowest price {lowest_price(p)}")
