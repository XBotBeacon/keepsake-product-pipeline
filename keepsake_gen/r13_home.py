"""Round 13 (concepts 149-154: ring box, kitchen sign, address plaque, eggs sign, leash holder, treat jar)
- shared helpers. Not a kit module (no @product); imported by kit_walnut_ring_box.py ... kit_treat_jar_lid.py.

* bold_text: text through geom.FONTS, thickened so every stroke is at least MIN_STROKE (2 mm) wide.
* stencil: closes the islands (counters of 4, R, A ...) of CUT-OUT lettering with bridges so a cut-out word
  never drops a loose piece.
* catmull_rom / open_spline: smooth silhouettes from a few control points.
* profit_notes: the COSTING.md method (r12_corp.cost_per_unit) at one retail price for an order of
  1 / 10 / 25 kits, the margin at the batch of 10 and the price that would give 50%.
* acrylic_black_3 (gloss black cast acrylic 3 mm): costed at the Pololu 3 mm acrylic rate.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Polygon
from shapely.ops import unary_union

import costing
import geom as G
import model
import r12_corp as R

MIN_STROKE = 2.0
STEM = {"sans_bold": 0.20, "serif_bold": 0.19, "sans": 0.13, "serif": 0.12}   # stem width / cap height (approx.)

# same definition as kit_clapperboard.py (setdefault: identical whichever imports first)
model.MATERIALS.setdefault("acrylic_black_3", dict(
    t=3.0, label='Cast acrylic, gloss black 3 mm (1/8")', render="black_metal", laser=True))
R.RATE_ALIAS.setdefault("acrylic_black_3", "acrylic_white_3")   # same Pololu 3 mm cast-acrylic rate


# ------------------------------------------------------------------ text
def bold_text(s, font, cap, cx, y, max_w=None, tracking=None, min_stroke=MIN_STROKE):
    """Centred text (baseline y) whose strokes are at least min_stroke wide: thin fonts / small caps are
    buffered outward, with extra tracking so the letters stay apart. Returns (geometry, width)."""
    stem = STEM.get(font, 0.15) * cap
    grow = max(0.0, (min_stroke - stem) / 2)
    tr = (tracking if tracking is not None else 0.0) + 2 * grow
    g = G.text(s, font, cap, cx, y, "center", tr, max_w=(max_w - 2 * grow) if max_w else None)
    if grow:
        g = g.buffer(grow, join_style="mitre", mitre_limit=2.0)
    return g, g.bounds[2] - g.bounds[0]


def rule(cx, cy, w, h=MIN_STROKE + 0.4):
    """A short engraved bar (stands in for an em dash between lines)."""
    return G.rect(w, h, cx - w / 2, cy - h / 2)


# ------------------------------------------------------------------ cut-out lettering
def stencil(letters, bridge=2.6):
    """Bridge every island of a cut-out word (the counter of 4, A, R, O ...) to the surrounding sheet.
    Returns the letters with narrow vertical gaps cut through the stroke under each counter."""
    out = letters
    for p in G.polys(letters):
        for ring in p.interiors:
            hole = Polygon(ring)
            c = hole.representative_point()
            minx, miny, maxx, maxy = p.bounds
            # cut downward from the counter through the stroke below it
            gap = G.rect(bridge, c.y - miny + 2.0, c.x - bridge / 2, miny - 1.0)
            out = out.difference(gap)
    return out.buffer(0)


def islands(sheet):
    """Number of separate pieces in a cut part (1 = one piece)."""
    return len(G.polys(sheet))


# ------------------------------------------------------------------ smooth outlines
def catmull_rom(pts, n=14):
    out, m = [], len(pts)
    for i in range(m):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    return out


def open_spline(pts, n=14):
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def stroke(pts, w=MIN_STROKE + 0.2, smooth=False):
    """Round-capped engraved stroke along a polyline (>= 2 mm wide)."""
    if smooth:
        pts = open_spline(pts, 8)
    return LineString(pts).buffer(w / 2, cap_style="round", join_style="round", quad_segs=6)


def ring_outline(poly, w=MIN_STROKE + 0.2):
    return poly.boundary.buffer(w / 2, quad_segs=6)


def scale_fit(g, w=None, h=None):
    minx, miny, maxx, maxy = g.bounds
    k = min((w / (maxx - minx)) if w else 1e9, (h / (maxy - miny)) if h else 1e9)
    return affinity.scale(g, k, k, origin=(0, 0))


def centre_at(g, cx, cy):
    return G.fit_block_center(g, cx, cy)


# ------------------------------------------------------------------ small engraved icons (own geometry)
def bone(cx, cy, w, h):
    """Filled dog bone, w x h overall, centred."""
    b = G.bone_tag(w, h)
    return centre_at(b, cx, cy)


def whisk(cx, cy, length, ang=0.0):
    """Balloon whisk (handle + 3 wire loops), length overall, lying along +x then rotated `ang` degrees."""
    L = length
    hl = L * 0.36                                  # handle length
    handle = G.rrect(hl, L * 0.10, L * 0.05, 0.0, -L * 0.05)
    collar = G.rrect(L * 0.06, L * 0.13, 1.0, hl - 1.0, -L * 0.065)
    x0, s = hl + L * 0.04, L - hl - L * 0.04       # wires run from the collar to the tip
    wires = [stroke([(x0 - 2.0, 0.0), (x0 + s - 1.0, 0.0)], MIN_STROKE)]
    for ry in (L * 0.20, L * 0.10):
        pts = [(x0, 0.0), (x0 + 0.40 * s, ry * 0.80), (x0 + 0.80 * s, ry), (x0 + s, 0.0),
               (x0 + 0.80 * s, -ry), (x0 + 0.40 * s, -ry * 0.80)]
        loop = Polygon(catmull_rom(pts, 10)).buffer(0)
        wires.append(ring_outline(loop, MIN_STROKE))
    hole = G.circle(L * 0.06, 0.0, L * 0.02)
    g = unary_union([handle.difference(hole), collar] + wires)
    g = affinity.rotate(g, ang, origin=(0, 0))
    return centre_at(g, cx, cy)


# ------------------------------------------------------------------ costing (COSTING.md / r12_corp method)
def engrave_sqin(prod):
    return sum(costing.engrave_sqin(p.engrave) for p in prod.parts)


def cut_inches(prod):
    return sum(p.qty * (p.shape.boundary.length / 25.4) for p in prod.parts if p.cut)


def profit_notes(prod, price, market, box=4.0, hw_note="", target=0.50):
    """Markdown block: price/margin table at qty 1/10/25 (COSTING.md method), with the batch-of-10 margin
    called out and the price needed for `target`. Returns (text, margin at 10, cost at 10)."""
    tiers = [(1, price), (10, price), (25, price)]
    table, res = R.tier_table(prod, tiers, box=box, unit="kit")
    c10 = res[1][2]
    m10 = res[1][3]
    c_nofee = c10 - (price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1])
    p_target = (c_nofee + costing.PAYMENT_FEE[1]) / (1 - target - costing.PAYMENT_FEE[0])
    br = R.breakdown(prod)
    parts = ", ".join(f"{r} ${v:,.2f}" for r, v in br.items())
    eng = engrave_sqin(prod)
    cut = cut_inches(prod)
    verdict = ("**meets the 50% target**" if m10 >= target else
               f"**below the 50% target**: 50% needs ${p_target:,.0f}")
    txt = (f"## Price and margin (ESTIMATE)\n\n"
           f"Retail price **${price}** (my guess; {market}).\n\n"
           f"Cost per kit uses the COSTING.md method (`r12_corp.cost_per_unit`): laser parts by bounding box x 1.15 + "
           f"cut length ($0.15/in 3 mm, $0.25/in 6 mm), engraving $1/sq in of each text block's bounding box, bought "
           f"blanks at the estimates in this README, vendor minimums ($25 + $15 per extra Pololu material; $20 trophy "
           f"shop) spread over the order, hardware {hw_note}${getattr(prod, '_hw_cost', 0.0):.2f}, kit box + printed "
           f"card ${box:.2f}, card fee 2.9% + $0.30.\n\n"
           f"Drivers: cut length {cut:,.0f} in, engraving {eng:.1f} sq in billed. Variable cost per kit before "
           f"minimums: {parts}.\n\n{table}\n\n"
           f"Margin at the batch-of-10 cost: **{m10 * 100:.1f}%** at ${price} ({verdict}; the price for exactly 50% "
           f"would be ${p_target:,.2f}).\n")
    return txt, m10, c10


def paw(cx, cy, size, gap=4.0):
    """Paw print for CUTTING: a pad and 4 toes with at least `gap` mm of material between every pair
    (geom.paw's top toes touch, which would leave a zero-width web). `size` ~ overall width."""
    s = size / 100.0
    pad = G.ellipse(50 * s, 36 * s, 25 * s, 20 * s)
    toes = [G.ellipse(21 * s, 66 * s, 8.5 * s, 10.5 * s, angle=25), G.ellipse(38 * s, 84 * s, 8.5 * s, 11 * s, angle=8),
            G.ellipse(62 * s, 84 * s, 8.5 * s, 11 * s, angle=-8), G.ellipse(79 * s, 66 * s, 8.5 * s, 10.5 * s, angle=-25)]
    parts = [pad] + toes
    for i, a in enumerate(parts):
        for b in parts[i + 1:]:
            if a.distance(b) < gap:
                raise ValueError(f"paw parts closer than {gap} mm at size {size}")
    g = unary_union(parts)
    minx, miny, maxx, maxy = g.bounds
    return affinity.translate(g, cx - (minx + maxx) / 2, cy - (miny + maxy) / 2)
