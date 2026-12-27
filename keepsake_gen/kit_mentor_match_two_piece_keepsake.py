"""Niche kit (2027-11, youth mentoring programmes): mentor match two-piece keepsake (MODEL_QUEUE row 99,
build_priority_70 row 17).

Concept: 09_Ideabook/image_queue/out/concept/mentor-match-two-piece-keepsake/main.png: a house-shaped (pentagon)
plaque split down the middle along a puzzle edge, the left half walnut, the right half birch, a gold mirror acrylic
keystone across the join at mid height, MAYA on the walnut half, JORDAN on the birch half and MATCHED 2024 across
the bottom. Each half stands in its own small laminated birch base, so mentor and mentee each keep one.

Parts (5 part files, 10 pieces, 3 materials, 1 vendor: Ponoko, one order):
  left        walnut 3.2: left half, 90 x 146 (+ 2 base tabs). First name + the match line's first word(s).
  right       birch 3: right half with the two puzzle knobs, 107 x 146 (+ 2 base tabs). Second name + the year.
  keystone    gold mirror acrylic 3, 39 x 33 keystone; glued to the FRONT of the walnut half, centred on the seam,
              so its right half overhangs the seam.
  base_solid  birch 3, 78 x 34, x 2 (bottom layer of each base).
  base_slot   birch 3, 78 x 34 with two 14 mm tab slots, x 4 (top two layers of each base: 6 mm deep sockets).

How it joins: the puzzle knobs lock the halves in the plane, so the birch half (in its base) slides in from BEHIND
the walnut half until its front face meets the back of the keystone overhang: the knobs drop into the walnut
sockets and the keystone is the front stop that sets the two faces flush. Pull it back to part them. Apart, each
half stands on its own in its base (walnut half keeps the keystone).

Puzzle edge: knob_edge() / chaikin() copied from kit_unity_puzzle_frame.py (not imported: that module registers
its own product). Lettering (glyph / run / flat_line, per-glyph bolding to >= 2 mm strokes, 1.7 mm ink gaps) and
min_gap / min_stroke / min_web are imported from award_plaque_common.py.

Plaque coords (every part's shape and engraving): x 0..180 left to right, y 0..146 up from the halves' bottom
edge; the seam is x = 90. World: centred on x = 0, the halves' front faces on y = 0 (front toward -Y), desk z = 0.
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
from award_plaque_common import GAP, flat_line, line_width, min_gap, min_stroke, min_web, norm  # noqa: E402,F401
from builders import T, flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "mentor-match-two-piece-keepsake"
NAME1, NAME2, MATCH = "MAYA", "JORDAN", "MATCHED 2024"           # concept text
LONG = dict(name1="Elizabeth", name2="Christian", match="MATCHED 2024")
PRICE = 65
CEILING = 81.0

ML, MR, MK, MB = "walnut_3", "birch_3", "acrylic_gold_3", "birch_3"   # all have costing.py (Pololu-route) rates
tl, tr, tk, tbase = T(ML), T(MR), T(MK), T(MB)

# ------------------------------------------------------------------ dimensions (mm)
W, SIDE_H, APEX_H = 180.0, 109.0, 146.0     # plaque width, shoulder height, apex height
SEAM = W / 2
R_SHOULDER, R_FOOT = 10.0, 1.5
KNOB_R = 8.0                                # puzzle knob radius (neck 0.6 r x 2 = 9.6 mm)
KNOBS = (38.0, 113.0)                       # knob centre heights on the seam (birch knobs into walnut sockets)
KEY_C = (SEAM, 60.0)                        # keystone centre
EDGE, SEAM_CLR, KEY_CLR = 5.0, 5.0, 4.0     # text keeps this far from the outline / seam / keystone

BL, BD, BLAYERS, SLOT_LAYERS = 78.0, 34.0, 3, 2
BASE_CX = (45.0, 135.0)                     # base centre lines (under each half)
TAB_W, TAB_OFF = 14.0, 22.0                 # tabs on each half's bottom edge at base centre +- TAB_OFF
TAB_D = SLOT_LAYERS * tbase - 0.2           # tab depth (slot is 6 mm deep)

MIN_STROKE, MIN_GAP, MIN_WEB, MIN_TEXT = 2.0, 1.5, 2.0, 6.0
# line layouts: (key, nominal cap, min cap, baseline, x0, x1)
NAME_CAP, NAME_MIN, NAME_BASE = 15.0, 10.0, 82.0     # 10 mm: smallest cap keeping >= 1.5 mm counters
MATCH_CAP, MATCH_MIN, MATCH_BASE = 12.0, 10.0, 12.0
WIDE_MIN = {"name": 13.0, "match": 11.0}              # wide letters down to this cap, then condensed
HEAVY = (0.4, 0.3, 0.2, 0.1, 0.0)    # extra stroke weight (mm per side) over the 2 mm bolding, for the concept's
                                     # heavy type: the heaviest that keeps every gap / counter >= 1.55 mm is used

HW_COST = 0.65      # ESTIMATE: glue sachet 0.30, 8 felt dots 0.35 (4 under each base)
BOX = 1.80          # ESTIMATE: 230 x 200 flat kraft mailer + stiffener 1.55, printed keystone placement card 0.25
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 8 felt dots, 230 x 200 flat mailer + keystone placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0


# ------------------------------------------------------------------ puzzle edge (copied from kit_unity_puzzle_frame.py)
def chaikin(pts, n=2):
    for _ in range(n):
        new = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            new += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        new.append(pts[-1])
        pts = new
    return pts


def knob_edge(p0, p1, side, r=KNOB_R, at=0.5):
    """Straight seam p0 -> p1 with one classic puzzle knob at `at` on `side` (+1 left / -1 right)."""
    (x0, y0), (x1, y1) = p0, p1
    L = math.dist(p0, p1)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    vx, vy = -uy * side, ux * side
    mx, my = x0 + (x1 - x0) * at, y0 + (y1 - y0) * at
    n = 0.60 * r
    dc = 1.12 * r
    h = math.sqrt(r * r - n * n)
    cx, cy = mx + vx * dc, my + vy * dc
    A = (mx - ux * n, my - uy * n)
    B = (mx + ux * n, my + uy * n)
    ang = lambda p: math.atan2(p[1] - cy, p[0] - cx)  # noqa: E731
    Ap = (A[0] + vx * (dc - h), A[1] + vy * (dc - h))
    Bp = (B[0] + vx * (dc - h), B[1] + vy * (dc - h))
    a_s, a_e = ang(Ap), ang(Bp)
    sweep = (a_e - a_s) % (2 * math.pi)
    far = math.atan2(vy, vx)
    if not ((far - a_s) % (2 * math.pi)) < sweep:
        sweep -= 2 * math.pi
    arc = [(cx + r * math.cos(a_s + sweep * i / 36), cy + r * math.sin(a_s + sweep * i / 36)) for i in range(37)]
    pts = [p0, A, (A[0] + vx * (dc - h) * 0.35, A[1] + vy * (dc - h) * 0.35)] + arc + \
          [(B[0] + vx * (dc - h) * 0.35, B[1] + vy * (dc - h) * 0.35), B, p1]
    return chaikin(pts, 2)


# ------------------------------------------------------------------ shapes
def _round(g, r):
    return g.buffer(-r, quad_segs=12).buffer(r, quad_segs=12)


@lru_cache(maxsize=None)
def outline():
    """Whole house-shaped plaque (both halves joined)."""
    p = Polygon([(0, 0), (W, 0), (W, SIDE_H), (SEAM, APEX_H), (0, SIDE_H)])
    top = _round(p, R_SHOULDER)
    return _round(unary_union([top, box(0, 0, W, 40.0)]), R_FOOT)


@lru_cache(maxsize=None)
def seam_line():
    """Seam polyline bottom -> top (x = 90), a knob at each KNOBS height bulging left (birch into walnut)."""
    lo, mid, hi = -5.0, 75.0, APEX_H + 10.0
    s1 = knob_edge((SEAM, lo), (SEAM, mid), +1, KNOB_R, (KNOBS[0] - lo) / (mid - lo))
    s2 = knob_edge((SEAM, mid), (SEAM, hi), +1, KNOB_R, (KNOBS[1] - mid) / (hi - mid))
    return s1 + s2[1:]


def _tabs(cx):
    return unary_union([box(cx + d - TAB_W / 2, -TAB_D, cx + d + TAB_W / 2, 0.5) for d in (-TAB_OFF, TAB_OFF)])


@lru_cache(maxsize=None)
def halves():
    o = outline()
    pts = seam_line()
    left_region = Polygon(pts + [(-20.0, pts[-1][1]), (-20.0, pts[0][1])]).buffer(0)
    left = unary_union([o.intersection(left_region), _tabs(BASE_CX[0])]).simplify(0.01)
    right = unary_union([o.difference(left_region), _tabs(BASE_CX[1])]).simplify(0.01)
    return left, right


@lru_cache(maxsize=None)
def keystone_shape():
    """Keystone centred on KEY_C: clipped top corners flare out, a small step in, then the body tapers down."""
    h, top, flare, step, bot = 33.0, 31.0, 40.0, 35.0, 25.0
    y_flare, y_step = 4.5, 7.0
    pts = [(-top / 2, 0), (top / 2, 0), (flare / 2, -y_flare), (step / 2, -y_step), (bot / 2, -h),
           (-bot / 2, -h), (-step / 2, -y_step), (-flare / 2, -y_flare)]
    k = Polygon(pts)
    k = k.buffer(1.0, quad_segs=8).buffer(-2.0, quad_segs=8).buffer(1.0, quad_segs=8)
    return affinity.translate(k, KEY_C[0], KEY_C[1] + h / 2)


def base_shapes():
    """(solid layer, slotted layer) in base-local coords (0..BL x 0..BD). The panel sits on the depth centre line."""
    solid = G.rrect(BL, BD, 3.0)
    sw = max(tl, tr) + SLOT_CLEARANCE
    slots = unary_union([G.rect(TAB_W + 0.3, sw, BL / 2 + d - (TAB_W + 0.3) / 2, BD / 2 - sw / 2)
                         for d in (-TAB_OFF, TAB_OFF)])
    return solid, solid.difference(slots)


# ------------------------------------------------------------------ lettering
def fit_common(strings, cap, cmin, wide_min, width, track=GAP, pad=0.0):
    """One cap + mode for every string (both names, or both halves of the match line): wide letters from `cap`
    down to `wide_min`, then condensed from `cap` down to `cmin` in 0.25 mm steps."""
    cands = []
    c = cap
    while c >= wide_min - 1e-6:
        cands.append((round(c, 2), "wide"))
        c -= 0.25
    c = cap
    while c >= cmin - 1e-6:
        cands.append((round(c, 2), "cond"))
        c -= 0.25
    for c, m in cands:
        if all(line_width(s, c, m, track) + pad <= width + 1e-6 for s in strings):
            return c, m
    raise ValueError(f"{' / '.join(strings)} does not fit its {width:.0f} mm line at >= {cmin:g} mm letters "
                     f"-> NEEDS_REVIEW")


def engraving(name1=NAME1, name2=NAME2, match=MATCH):
    n1, n2, mt = norm(name1), norm(name2), norm(match)
    if not n1 or not n2:
        raise ValueError("both first names are required")
    words = mt.split(" ")
    if len(words) < 2:
        raise ValueError("match line needs two or more words (e.g. MATCHED 2024): the last word goes on the "
                         "birch half -> NEEDS_REVIEW")
    m_left, m_right = " ".join(words[:-1]), words[-1]
    left, right = halves()
    lw = SEAM - SEAM_CLR - EDGE                 # usable line width on each half
    caps = {}

    def heavy(strings, cap, cmin, wmin, place):
        """Heaviest HEAVY weight whose lines all keep >= MIN_GAP + 0.05 mm gaps; place(s, c, m, w) -> (cx, base)."""
        last = None
        for ex in HEAVY:
            tr = GAP + 2 * ex
            try:
                c, m = fit_common(strings, cap, cmin, wmin, lw, tr, 2 * ex)
            except ValueError as e:
                last = e
                continue
            geo = []
            for s in strings:
                w = line_width(s, c, m, tr) + 2 * ex
                g = flat_line(s, c, m, *place(s, c, w), track=tr)
                geo.append(g.buffer(ex, join_style=1, quad_segs=8) if ex else g)
            if all(min_gap(g) >= MIN_GAP + 0.05 for g in geo):
                return geo, c, m, ex
        raise last or ValueError(f"{' / '.join(strings)}: gaps under {MIN_GAP} mm at every weight -> NEEDS_REVIEW")

    # names: centred on each half, one cap / mode / weight for both
    cx = {n1: (EDGE + SEAM - SEAM_CLR) / 2, n2: (SEAM + SEAM_CLR + W - EDGE) / 2}
    if n1 == n2:
        cx = None
    (g1, g2), c, m, ex_n = heavy((n1, n2), NAME_CAP, NAME_MIN, WIDE_MIN["name"],
                                  lambda s, c, w: (cx[s] if cx else 0.0, NAME_BASE + (NAME_CAP - c) / 2))
    if cx is None:              # same name twice: centre each copy on its own half
        g2 = affinity.translate(g1, (SEAM + SEAM_CLR + W - EDGE) / 2, 0.0)
        g1 = affinity.translate(g1, (EDGE + SEAM - SEAM_CLR) / 2, 0.0)
    out_l, out_r = [g1], [g2]
    caps["name1"] = caps["name2"] = (c, m)
    # match line: one cap for both parts; first word(s) end SEAM_CLR left of the seam, last word starts right of it
    (gl, gr), c, ml, ex_m = heavy((m_left, m_right), MATCH_CAP, MATCH_MIN, WIDE_MIN["match"],
                                  lambda s, c, w: ((SEAM - SEAM_CLR - w / 2) if s == m_left and s != m_right else
                                                   (SEAM + SEAM_CLR + w / 2), MATCH_BASE))
    if m_left == m_right:
        gl = affinity.translate(gr, -(2 * SEAM_CLR + (gr.bounds[2] - gr.bounds[0])), 0.0)
    out_l.append(gl)
    out_r.append(gr)
    caps["match"] = (c, ml)
    caps["weight"] = (ex_n, ex_m)
    el, er = unary_union(out_l), unary_union(out_r)
    key = keystone_shape()
    for nm, e, half in (("walnut", el, left), ("birch", er, right)):
        if not half.buffer(-SEAM_CLR + 1e-6).contains(e):
            raise ValueError(f"engraving on the {nm} half runs within {SEAM_CLR:g} mm of its edge / the seam")
        if e.intersects(key.buffer(KEY_CLR)):
            raise ValueError(f"engraving on the {nm} half runs under the keystone")
    return el, er, caps, dict(name1=n1, name2=n2, match=mt)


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


# ------------------------------------------------------------------ build
def build(name1=NAME1, name2=NAME2, match=MATCH):
    """Personalised parts + info. Raises ValueError -> NEEDS_REVIEW."""
    left, right = halves()
    el, er, caps, vals = engraving(name1, name2, match)
    key = keystone_shape()
    solid, slotted = base_shapes()
    meas = dict(stroke=min(min_stroke(el), min_stroke(er)), gap=min(min_gap(el), min_gap(er)),
                web=min(min_web(left), min_web(right), min_web(key), min_web(slotted)),
                text=min(caps[k][0] for k in ("name1", "name2", "match")))
    if meas["stroke"] < MIN_STROKE:
        raise ValueError(f"engraved stroke {meas['stroke']:.2f} mm < {MIN_STROKE} mm")
    if meas["gap"] < MIN_GAP:
        raise ValueError(f"engraved gap {meas['gap']:.2f} mm < {MIN_GAP} mm")
    if meas["web"] < MIN_WEB:
        raise ValueError(f"web {meas['web']:.2f} mm < {MIN_WEB} mm")
    if meas["text"] < MIN_TEXT - 1e-6:
        raise ValueError(f"text {meas['text']:.1f} mm < {MIN_TEXT} mm")
    z0 = BLAYERS * tbase                            # halves' bottom edge sits on the base top
    x0 = -W / 2
    # bases: panel thickness centred on the base depth centre line; fronts of both halves on y = 0
    base_poses = []
    for cx, t in zip(BASE_CX, (tl, tr)):
        base_poses.append((x0 + cx - BL / 2, t / 2 - BD / 2))
    parts = [
        Part("left", ML, left, engrave=el, poses=[upright(x0, tl, z0)],
             note=f"Walnut 3.2 left half (mentor or mentee): '{vals['name1']}' and the match line's first word(s) "
                  f"engraved; 2 tabs drop into its base."),
        Part("right", MR, right, engrave=er, poses=[upright(x0, tr, z0)],
             note=f"Birch 3 right half with the two puzzle knobs: '{vals['name2']}' and the year engraved; "
                  f"2 tabs drop into its base."),
        Part("keystone", MK, key, poses=[upright(x0, 0.0, z0)],
             note="Gold mirror acrylic 3 keystone, 40 x 33 mm: glued to the FRONT of the walnut half only, centred "
                  "on the seam (its right half overhangs and is the front stop for the birch half)."),
        Part("base_solid", MB, solid, poses=[flat(bx, by, 0.0) for bx, by in base_poses],
             note=f"Birch 3 base bottom layer, {BL:.0f} x {BD:.0f}, x 2 (one per base)."),
        Part("base_slot", MB, slotted,
             poses=[flat(bx, by, (1 + i) * tbase) for bx, by in base_poses for i in range(SLOT_LAYERS)],
             note=f"Birch 3 base top layers with two {TAB_W:.0f} mm tab slots, x 4 (two per base, glued on the "
                  f"solid layer)."),
    ]
    if fab(parts) > fab_max() + 1e-9:
        raise ValueError(f"parts cost ${fab(parts):.2f} > ${fab_max():.2f} budget (50% margin) -> NEEDS_REVIEW")
    return parts, [], dict(caps=caps, vals=vals, **meas)


NOTES = """Niche list: youth mentoring programmes (build_priority_70 row 17, BUILD, $65 at ~53.6%, ceiling ${ceil:.0f}). Programmes buy 10-pair packs for match-anniversary nights; mentors buy single pairs.

**Design.** A house-shaped plaque ({w:.0f} x {h:.0f} mm, R{rs:.0f} shoulders) split down the middle along a two-knob puzzle seam: the left half walnut 3.2, the right half birch 3 (its two {kd:.0f} mm knobs lock into sockets in the walnut). A gold mirror acrylic keystone (40 x 33 mm) sits across the seam at mid height. Engraved in Outfit SemiBold capitals (award-plaque engine, per-glyph bolding to >= 2 mm strokes): the first name on each half ({n1cap} / {n2cap}) and the match line along the bottom ({mcap}), its first word(s) on the walnut ending {sc:.0f} mm left of the seam and its last word (the year) on the birch starting {sc:.0f} mm right of it, so no letter is cut by the seam.

**Two pieces, one keepsake.** Each half has two {tw:.0f} mm tabs that drop into its own laminated birch base ({bl:.0f} x {bd:.0f} x {bh:.0f} mm, solid bottom + two slotted layers = 6 mm sockets), so each stands on its own: one for the mentor, one for the mentee. The keystone is glued to the front of the walnut half only, its right half overhanging the seam. To join: stand the walnut half, slide the birch half (in its base) in from behind until its face meets the back of the keystone; the knobs drop into the sockets and the keystone is the stop that sets both faces flush. Pull it back to part them.

**Vendor.** Ponoko only, one order (walnut half, birch half + 6 base layers, gold mirror keystone), vendors {{"*": "Ponoko"}}. Costed at costing.py's Pololu-route rates as the Ponoko proxy (walnut_3 $8, birch_3 $3, acrylic_gold_3 $9 /sq ft x 1.15 waste, $0.15/in cut, $1/sq in engraving billed on text-block boxes), quantity-aware.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> two first names + match line -> `personalize.py --csv` writes the two half files (keystone and base layers are standard files) and the packing slip | Store automation | Anything that fails the fit / stroke / gap / web / cost checks goes to NEEDS_REVIEW.csv |
| Cut + engrave walnut half and birch half, cut 6 birch base layers and the gold keystone | Ponoko (one order) | Finished off the laser |
| Glue sachet, felt dots, mailer, placement card | Hardware supplier, drop-shipped | Stock items; the card is generic |
| Glue the bases, glue the keystone on the walnut half, stand the halves in their bases | Customer (~10 min + 1 h glue) | |
| Andrew touch | None | |
"""


@product
def mentor_match_two_piece_keepsake(name1=NAME1, name2=NAME2, match=MATCH):
    parts, comps, info = build(name1, name2, match)
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    cl10, vl = unit_cost(lp, 10)
    vals, caps = info["vals"], info["caps"]
    bh = BLAYERS * tbase
    prod = Product(
        SLUG, "Mentor Match Two-Piece Keepsake", PRICE, "corporate",
        f"Mentoring match keepsake, {W:.0f} x {APEX_H + bh:.0f} mm joined ({W / 25.4:.1f} x "
        f"{(APEX_H + bh) / 25.4:.1f} in): a house-shaped plaque in two puzzle-edged halves, walnut and birch, with a "
        f"gold mirror acrylic keystone across the join and \"{vals['name1']}\" / \"{vals['name2']}\" / "
        f"\"{vals['match']}\" engraved. Each half stands in its own slotted birch base, so mentor and mentee each "
        f"keep one; they slide together to make the whole.",
        parts, components=comps, camera="front_3q", stand="table", lean=0.0, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "8 clear felt bumper dots (4 under each base)",
                  "Printed placement card (generic): keystone outline across the seam, full size"],
        assembly=[
            "Bases: glue two slotted layers on each solid layer, slots lined up and edges flush; press under a "
            "book for 1 hour. Stick 4 felt dots under each base.",
            "Stand each half in its base (the two tabs drop into the slots). Add a drop of glue in the slots for a "
            "permanent fit, or leave them dry.",
            "Keystone: stand the halves side by side and slide the birch half in from behind so the knobs drop "
            "into the walnut sockets. Peel the film off the back of the keystone, put glue on its LEFT half only, "
            "lay the placement card over the seam and press the keystone on, centred on the seam. Leave 1 hour, "
            "then peel the front film off the gold.",
            "To part them, pull the birch half straight back; to join, slide it in from behind until it stops "
            "against the keystone. Indoor use only.",
        ],
        sample_text=f"{vals['name1']} / {vals['name2']} / {vals['match']}",
        personalization="Two first names (one per half, up to 12 letters; 15 mm bold capitals, condensing / "
                        "shrinking to 8 mm) and the match line (default MATCHED + year; its last word goes on the "
                        "birch half, the rest on the walnut half).",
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
    prod.process_notes = (
        NOTES.format(ceil=CEILING, w=W, h=APEX_H, rs=R_SHOULDER, kd=2 * KNOB_R, n1cap=cs("name1"),
                     n2cap=cs("name2"), mcap=cs("match"), sc=SEAM_CLR, tw=TAB_W, bl=BL, bd=BD, bh=bh)
        + "\n## Parts cost (default)\n\n| Part | Qty | Material | Material | Cut | Engrave |\n|---|---|---|---|---|---|\n"
        + tab
        + f"\n\n## Cost (costing.py rates x quantity, Ponoko + $50 floor)\n\nDefault ({vals['name1']} / "
          f"{vals['name2']} / {vals['match']}): fab ${v:.2f}, unit batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%**; single unit ${c1:.2f} ({(PRICE - c1) / PRICE * 100:.1f}%). "
          f"Long ({' / '.join(linfo['vals'].values())}): fab ${vl:.2f}, unit ${cl10:.2f}, margin "
          f"**{(PRICE - cl10) / PRICE * 100:.1f}%**. Floor at batch 10: ${v * 10:.0f} / ${vl * 10:.0f} of parts "
          f"per order vs $50 (not binding). Cut {cut:.0f} in. Engraved {eng:.2f} sq in billed (long {eng_l:.2f}). "
          f"EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod


if __name__ == "__main__":
    left, right = halves()
    print("left", [round(x, 1) for x in left.bounds], "web", round(min_web(left), 2))
    print("right", [round(x, 1) for x in right.bounds], "web", round(min_web(right), 2))
    k = keystone_shape()
    print("key", [round(x, 1) for x in k.bounds], "web", round(min_web(k), 2))
    print("base_slot web", round(min_web(base_shapes()[1]), 2))
    print("fab_max", round(fab_max(), 2))
    for case in (dict(), LONG, dict(name1="Jo", name2="Al", match="MATCHED 2031"),
                 dict(name1="Ana", name2="Li", match="MENTORS 2025")):
        p, _, info = build(**case)
        c10, v = unit_cost(p, 10)
        print(case or "default", {k: round(x, 2) for k, x in info.items() if k in ("stroke", "gap", "web", "text")},
              info["caps"])
        for r in cost_rows(p):
            print("   ", r["part"], r["qty"], f"mat {r['mat']:.2f} cut {r['cut_in']:.1f} in ${r['cut']:.2f} eng "
                  f"{r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
        print(f"   fab ${v:.2f}  unit10 ${c10:.2f}  margin {(PRICE - c10) / PRICE * 100:.1f}%  floor binding: "
              f"{v * 10 < PONOKO_MIN}")
