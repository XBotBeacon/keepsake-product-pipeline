"""Round 13 (concepts 137-142: Christmas, profit-first, low engraving area) - shared helpers.

Not a kit module (no @product); imported by kit_nativity.py, kit_tree_topper_star.py,
kit_santa_cookie_tray.py, kit_elf_door.py, kit_christmas_family_sign.py and kit_nutcracker.py.

* bold_text: geom.text with strokes thickened to the 2 mm rule (small caps get a small outward buffer).
* smooth / opening: tidy silhouettes (round corners, drop slivers under the 2 mm web rule).
* lap_slot: cross-lap slot rectangles.
* pine_sprig: a small bold fir sprig (own geometry, 2 mm strokes).
* retail_notes: the COSTING.md method (r12_corp.cost_per_unit) at one retail price for batches of
  1 / 10 / 25 / 50, the price needed for 50% at batch 10, and the README/process_notes text.
* touch_table: the "## Fulfilment / touch points" table.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

import costing
import geom as G
import model
import r12_corp as RC
from model import SLOT_CLEARANCE

# ------------------------------------------------------------------ bought blanks (engrave only)
model.MATERIALS.setdefault("round_tray_10_blank", dict(
    t=6.0, label="Round wooden serving tray 10 in (254 mm), raised rim, flat floor ~8.5 in, beech/acacia "
                 "(bought blank; floor engraved only)", render="maple", laser=False))
model.MATERIALS.setdefault("walnut_plank_12x5", dict(
    t=19.0, label="Solid walnut plank sign blank 12 x 5.5 x 3/4 in, eased edges (bought blank; front engraved only)",
    render="walnut", laser=False))

# stem width of geom.FONTS faces as a share of the cap height (measured on 'I'/'H' stems)
STEM = {"sans_bold": 0.207, "serif_bold": 0.24, "sans": 0.13, "serif": 0.14}


def bold_text(s, font="sans_bold", cap=10.0, x=0.0, y=0.0, align="center", tracking=0.0, max_w=None, stroke=2.0):
    """geom.text, buffered outward so stems are at least `stroke` mm (the bold-engraving rule)."""
    g = G.text(s, font, cap, x, y, align, tracking + 0.6, max_w=max_w)
    k = 1.0
    if max_w:
        w = G.text_width(s, font, cap) + (tracking + 0.6) * max(len(s) - 1, 0)
        k = min(1.0, max_w / w) if w else 1.0
    need = (stroke - STEM.get(font, 0.15) * cap * k) / 2
    if need > 0:
        g = g.buffer(need, quad_segs=4)
    return g


def centre_on(g, cx, cy):
    minx, miny, maxx, maxy = g.bounds
    return affinity.translate(g, cx - (minx + maxx) / 2, cy - (miny + maxy) / 2)


def smooth(g, r=2.0):
    """Round outside and inside corners by r (keeps size)."""
    return g.buffer(r, quad_segs=6).buffer(-2 * r, quad_segs=6).buffer(r, quad_segs=6)


def opening(g, web=2.2):
    """Remove material thinner than `web` (morphological opening), keep the largest piece."""
    o = g.buffer(-web / 2, quad_segs=6).buffer(web / 2, quad_segs=6)
    ps = G.polys(o)
    return max(ps, key=lambda p: p.area) if ps else o


def lap_slot(x, y0, y1, t):
    """Vertical cross-lap slot of material thickness t (+ clearance), centred on x, from y0 to y1."""
    w = t + SLOT_CLEARANCE
    return G.rect(w, y1 - y0, x - w / 2, y0)


def stroke(pts, w=2.0):
    return LineString(pts).buffer(w / 2, cap_style="round", join_style="round", quad_segs=6)


def poly(pts):
    return Polygon(pts).buffer(0)


def _bough(x0, y0, ang, length, w, n):
    """One fir bough: a stem from (x0, y0) along `ang` with n needle pairs swept toward the tip."""
    out = []
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    out.append(stroke([(x0, y0), (x0 + length * ca, y0 + length * sa)], w * 1.1))
    for i in range(n):
        f = 0.12 + 0.86 * i / max(n - 1, 1)
        px, py = x0 + length * f * ca, y0 + length * f * sa
        nl = min(length * (0.36 - 0.16 * f), 7.0)
        for s in (1, -1):
            a = math.radians(ang + s * 42)
            out.append(stroke([(px, py), (px + nl * math.cos(a), py + nl * math.sin(a))], w))
    return unary_union(out)


def pine_sprig(cx, cy, length=48.0, ang=0.0, w=2.0, berries=3):
    """Bold fir swag: two long and two short boughs fanning out from a centre berry cluster (needles swept
    toward the tips, all strokes >= 2 mm). Centred on (cx, cy), main bough along `ang` degrees."""
    L = length
    g = [_bough(0, 0, 16, L * 0.62, w, 6), _bough(0, 0, -16, L * 0.62, w, 6),
         _bough(0, 0, 180 - 16, L * 0.38, w, 4), _bough(0, 0, 180 + 16, L * 0.38, w, 4)]
    for k in range(berries):
        a = math.radians(90 + 120 * k)
        g.append(Point(3.4 * math.cos(a), 3.4 * math.sin(a)).buffer(2.7, quad_segs=8))
    g = unary_union(g)
    g = affinity.rotate(g, ang, origin=(0, 0))
    return centre_on(g, cx, cy)


# ------------------------------------------------------------------ costing (COSTING.md method)
BATCHES = (1, 10, 25, 50)


def price_for(prod, margin, n=10, box=4.0):
    """Lowest retail price that reaches `margin` at batch n (the card fee depends on the price)."""
    p = 10.0
    for _ in range(40):
        c = RC.cost_per_unit(prod, n, p, box)
        p = c / (1 - margin)
    return p


def retail_notes(prod, price, box=4.0, market="", hw_note=""):
    """Markdown block: cost per kit at batches of 1/10/25/50 at one retail price, the batch-10 margin,
    and the price needed for 50%. Returns (text, margin at batch 10, cost at batch 10)."""
    rows = []
    for n in BATCHES:
        c = RC.cost_per_unit(prod, n, price, box)
        rows.append((n, c, (price - c) / price))
    c10, m10 = rows[1][1], rows[1][2]
    br = RC.breakdown(prod)
    parts = ", ".join(f"{r} ${v:,.2f}" for r, v in br.items())
    eng = sum(costing.engrave_sqin(p.engrave) * p.qty for p in prod.parts)
    L = ["## Price and margin (ESTIMATE)", "",
         f"Retail price: **${price:.0f}** (a guess{': ' + market if market else ''}).", "",
         "Cost per kit uses the COSTING.md method and rates (`r12_corp.cost_per_unit`): laser parts by bounding "
         "box x 1.15 + cut length ($0.15/in 3 mm, $0.25/in 6 mm), engraving $1/sq in of each text block's box "
         f"(this kit: {eng:.1f} sq in), bought blanks at the estimates below, vendor minimums ($25 Pololu + $15 per "
         "extra material; $20 trophy shop) spread over the batch, hardware "
         f"{hw_note}${getattr(prod, '_hw_cost', 0.0):.2f}, kit box + printed card ${box:.2f}, card fee 2.9% + $0.30.",
         "", f"Variable cost per kit before minimums: {parts}.", "",
         "| Batch (kits cut together) | Price | Est. cost per kit | Margin |", "|---|---|---|---|"]
    for n, c, m in rows:
        b = "**" if n == 10 else ""
        L.append(f"| {n} | ${price:.0f} | ${c:,.2f} | {b}{m * 100:.1f}%{b} |")
    p50 = price_for(prod, 0.5, 10, box)
    verdict = ("meets" if m10 >= 0.5 else "MISSES")
    L += ["", f"Batch-of-10 margin: **{m10 * 100:.1f}%** ({verdict} the 50% target). "
          f"Price for exactly 50% at batch 10: ${p50:.2f}.", ""]
    return "\n".join(L), m10, c10


def touch_table(rows):
    """rows: [(step, who, notes)] -> markdown section."""
    L = ["## Fulfilment / touch points", "", "| Step | Who | Notes |", "|---|---|---|"]
    L += [f"| {a} | {b} | {c} |" for a, b, c in rows]
    return "\n".join(L) + "\n"


def finish(prod, price, head, touch, box=4.0, market="", hw_note=""):
    """Attach costing + notes to a product; returns the product."""
    txt, m10, c10 = retail_notes(prod, price, box, market, hw_note)
    prod.process_notes = head.strip() + "\n\n" + txt + "\n" + touch_table(touch)
    prod._margin10, prod._cost10 = m10, c10
    return prod
