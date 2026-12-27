"""Niche kit (2026-12, evergreen with a December peak: streamers and content creators): ON AIR gamertag desk sign.

Concept: 09_Ideabook/image_queue/out/concept/on-air-gamertag-sign/main.png: a black acrylic panel with rounded top
corners standing in a slotted walnut base, the gamertag "PixelFox" in big raised birch cut-out letters (mixed
case, heavy rounded sans) across it, and a red acrylic "ON AIR" pill (engraved) breaking above the top edge.

Distinct from callsign-desk-sign (walnut panel, ONE birch part with the letters fused into an engraved strip,
ON AIR bar below the text), neon-name-sign (script name, lit) and desk-nameplate (one engraved plate): here the
panel is black acrylic, the gamertag is separate mixed-case letters and the red pill crowns the top edge.

Parts (3 laser materials, 4 parts, all on ONE Ponoko order, no finger joints):
  panel    black cast acrylic 3, 240 x 72 mm visible, R14 top corners, two tabs under it. Engraved: hidden 2.1 mm
           locator dots only (two under every letter, the i-dot and the pill), so letter placement is foolproof.
           Per order (the dots follow the gamertag).
  letters  birch 3, the gamertag as separate cut letters (one file; counters cut out so the black shows through).
  pill     red cast acrylic 3, 76 x 22 stadium, "ON AIR" (or "LIVE") engraved (frosts pale). Glued centred on the
           panel's top edge, half above it.
  base     walnut 3.2, 244 x 28 mm, two through-slots for the panel tabs.

World: panel centred on x = 0, front face toward -Y, base on the desk (z = 0), mm.
Panel-local coords: y = 0 at the desk (tab feet), base top at y = tb, panel top at y = tb + PH.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import fixkit_post  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
from builders import T, flat, upright  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "on-air-gamertag-sign"
TAG = "PixelFox"
PILL_TEXT = "ON AIR"
PILL_CHOICES = ("ON AIR", "LIVE")

# ------------------------------------------------------------------ materials (Ponoko stock colours)
model.MATERIALS.setdefault("acrylic_black_3", dict(
    t=3.0, label='Cast acrylic, gloss black 3 mm (1/8"), Ponoko stock colour', render="black_metal", laser=True))
model.MATERIALS.setdefault("acrylic_red_3", dict(
    t=3.0, label='Cast acrylic, red 3 mm (Ponoko stock colour)', render="burgundy_photo", laser=True))
# costing.py has no coloured-acrylic rate: COSTING.md maps coloured cast acrylic 3 mm to $6/sq ft, $0.15/in
for _k in ("acrylic_black_3", "acrylic_red_3"):
    costing.RATES.setdefault(_k, ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm)",
                                  "https://www.ponoko.com/laser-cutting/acrylic"))

MP, ML, MR, MB = "acrylic_black_3", "birch_3", "acrylic_red_3", "walnut_3"
tp, tl, tr, tb = T(MP), T(ML), T(MR), T(MB)

# Outfit Black: static wght-900 instance of the bundled OFL Outfit-VF (same recipe as first-salute-coin-plaque).
_FONT_FILE = os.path.join(HERE, "art", SLUG, "Outfit-Black-900.ttf")
if not os.path.exists(_FONT_FILE):
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    os.makedirs(os.path.dirname(_FONT_FILE), exist_ok=True)
    instancer.instantiateVariableFont(TTFont(os.path.join(HERE, "fonts", "Outfit-VF.ttf")),
                                      {"wght": 900}).save(_FONT_FILE)
G.FONTS.setdefault("outfit_black", _FONT_FILE)
FONT = "outfit_black"

# ------------------------------------------------------------------ dimensions (mm)
PW, PH, PR = 240.0, 72.0, 14.0         # panel visible face (above the base), top-corner radius
TAB_W, TAB_X = 20.0, 40.0              # tab width, tab centre in from each panel end
BW, BD, BR = 244.0, 28.0, 4.0          # base
SLOT_Y = 3.0                           # slot centre behind the base centre (wider ledge in front)
TOP = tb + PH                          # panel top edge, panel coords

LW = 205.0                             # gamertag width (85% of the panel, as the concept)
SX = 0.85                              # horizontal condense: the concept's letters are taller than Outfit's
CAP_MAX = 42.0                         # short tags stop growing here
CAP_MIN = 14.0                         # below this (very long / very wide tags) -> NEEDS_REVIEW
TRACK = 2.4                            # mm of extra spacing between letters (at full size)
SIDE_MIN = 12.0                        # letters keep this far from the panel's side edges
LET_BOTTOM_MIN = tb + 4.0              # lowest ink (descenders) above the base top
TAG_MAX = 16

PILL_W, PILL_H = 80.0, 24.0
PILL_CY = TOP                          # pill centred on the panel's top edge (half above, like the concept)
PILL_CAP = 12.0
PILL_TRACK = 1.2
PILL_CLEAR = 3.5                       # black gap between the tallest letter and the pill

DOT_R, DOT_MARGIN = 1.05, 1.2          # 2.1 mm locator dots, >= 1.2 mm inside each piece
MIN_WEB = 2.0
MIN_HOLE = 1.5                         # narrowest counter (hole) in a letter
HOLE_MIN_AREA = 4.0                    # holes smaller than this would just char: filled

PRICE = 47
GLUE, FELT, BOX = 0.30, 0.20, 1.75     # ESTIMATES: 3 g super-glue gel mini tube, 4 felt dots, flat mailer + card
HW_COST = GLUE + FELT
EXTRAS = (round(HW_COST + BOX, 2), "3 g super-glue gel tube, 4 felt dots, flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0
# $ per unit at batch 10 that keeps >= 50% at PRICE: 0.5 P - card fee - EXTRAS (Step 0, BUILD_NOTES)
FAB_BUDGET = round(PRICE * (0.5 - costing.PAYMENT_FEE[0]) - costing.PAYMENT_FEE[1] - EXTRAS[0], 2)


# ------------------------------------------------------------------ measuring
def min_stroke(geom, lo=0.4, hi=4.0):
    """Narrowest engraved stroke (mm): largest 2r such that an opening with radius r loses nothing but corner
    tips (< 0.6 mm^2 pieces). Same test as the other kits."""
    if geom is None or geom.is_empty:
        return 99.0

    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


def min_web(shape):
    """Narrowest cut material (mm), per island (the letters are separate pieces)."""
    out = 99.0
    for p in G.polys(shape):
        lo, hi = 0.0, 8.0
        for _ in range(14):
            mid = (lo + hi) / 2
            g = p.buffer(-mid / 2)
            ok = not g.is_empty and len(G.polys(g)) <= 1
            lo, hi = (mid, hi) if ok else (lo, mid)
        out = min(out, lo)
    return out


def min_hole(shape):
    """Narrowest counter (mm): the largest disc that fits in the tightest hole."""
    out = 99.0
    for p in G.polys(shape):
        for r in p.interiors:
            h = Polygon(r)
            lo, hi = 0.0, 20.0
            for _ in range(14):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if not h.buffer(-mid / 2).is_empty else (lo, mid)
            out = min(out, lo)
    return out


def _gap_fails(g, d, band=2.5):
    """True if some unengraved gap in g is narrower than d (copied from kit_drive_safe_keychain.min_gap)."""
    for p in G.polys(g):
        for r in p.interiors:
            if Polygon(r).buffer(-d / 2).is_empty:
                return True
        white = p.envelope.buffer(d + 1.0).difference(p).buffer(0)
        lost = white.difference(white.buffer(-d / 2).buffer(d / 2)).buffer(-0.05)
        for q in G.polys(lost):
            xs, ys = q.minimum_rotated_rectangle.exterior.coords.xy
            L = max(math.hypot(xs[i + 1] - xs[i], ys[i + 1] - ys[i]) for i in range(4))
            if L > band and q.area > 0.3:
                return True
    return False


def min_gap(g):
    """Narrowest unengraved gap (mm): counters / slots inside each letter and the gap between letters."""
    if g is None or g.is_empty:
        return 99.0
    lo, hi = 0.2, 4.0
    for _ in range(12):
        m = (lo + hi) / 2
        if _gap_fails(g, m):
            hi = m
        else:
            lo = m
    ps = G.polys(g)
    sp = min([a.distance(b) for i, a in enumerate(ps) for b in ps[i + 1:]] or [99.0])
    return min(lo, sp)


# ------------------------------------------------------------------ shapes
def panel_outline():
    body = G.rrect(PW, PH + PR, PR, 0, tb - PR, res=16).intersection(G.rect(PW, PH, 0, tb))
    tabs = [G.rect(TAB_W, tb + 0.5, x - TAB_W / 2, 0.0) for x in (TAB_X, PW - TAB_X)]
    return unary_union([body] + tabs)


def base_shape():
    sw, sl = tp + SLOT_CLEARANCE, TAB_W + SLOT_CLEARANCE
    yc = BD / 2 + SLOT_Y
    off = (BW - PW) / 2
    slots = [G.rect(sl, sw, off + x - sl / 2, yc - sw / 2) for x in (TAB_X, PW - TAB_X)]
    return G.rrect(BW, BD, BR).difference(unary_union(slots))


def pill_shape():
    return G.rrect(PILL_W, PILL_H, PILL_H / 2 - 0.01, PW / 2 - PILL_W / 2, PILL_CY - PILL_H / 2, res=24)


def pill_engrave(text=PILL_TEXT):
    text = (text or PILL_TEXT).upper()
    if text not in PILL_CHOICES:
        raise ValueError(f"pill text {text!r} must be one of {PILL_CHOICES}")
    g = G.text(text, FONT, PILL_CAP, PW / 2, PILL_CY - PILL_CAP / 2, "center", PILL_TRACK, max_w=PILL_W - 18)
    return g


def letters_geom(tag=TAG, k=1.0):
    """The gamertag as separate cut letters, panel coords. k < 1 shrinks the width (cost step-down).
    Returns (geometry, cap height mm)."""
    tag = (tag or "").strip()
    if not tag:
        raise ValueError("gamertag is empty")
    if " " in tag:
        raise ValueError("gamertag must be one word (no spaces)")
    if len(tag) > TAG_MAX:
        raise ValueError(f"gamertag {len(tag)} characters (max {TAG_MAX})")
    cap = CAP_MAX
    g = G.text(tag, FONT, cap, 0.0, 0.0, "left", tracking=TRACK / SX)
    g = affinity.scale(g, SX, 1.0, origin=(0, 0))
    w = g.bounds[2] - g.bounds[0]
    s = min(1.0, LW * k / w)
    g = affinity.scale(g, s, s, origin=(0, 0))
    cap *= s
    # band between the base top and the pill: centre the ink vertically, keep clear of both
    band_top = PILL_CY - PILL_H / 2 - PILL_CLEAR
    h = g.bounds[3] - g.bounds[1]
    if h > band_top - LET_BOTTOM_MIN:
        s2 = (band_top - LET_BOTTOM_MIN) / h
        g = affinity.scale(g, s2, s2, origin=(0, 0))
        cap *= s2
    g = G.drop_small_holes(g, HOLE_MIN_AREA)
    g = g.buffer(0.35, join_style="round").buffer(-0.35, join_style="round")   # fuse kissing letters, ease tips
    g = _grow_small(g)
    minx, miny, maxx, maxy = g.bounds
    yc = (LET_BOTTOM_MIN + band_top) / 2
    g = affinity.translate(g, PW / 2 - (minx + maxx) / 2, yc - (miny + maxy) / 2)
    if g.bounds[0] < SIDE_MIN - 1e-6 or g.bounds[2] > PW - SIDE_MIN + 1e-6:
        raise ValueError("gamertag runs too close to the panel's side edges")
    if cap < CAP_MIN - 1e-6:
        raise ValueError(f"gamertag {tag!r} too long/wide: capitals would be {cap:.1f} mm (< {CAP_MIN:.0f} mm)")
    return g.buffer(0), cap


def _inradius(p):
    lo, hi = 0.0, 20.0
    for _ in range(14):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if not p.buffer(-mid).is_empty else (lo, mid)
    return lo


def _grow_small(g):
    """Tiny pieces (i / j dots on long tags) grow by up to 1.2 mm so they can hide one locator dot."""
    need = DOT_R + 0.9 + 0.05
    out = []
    for p in G.polys(g):
        r = _inradius(p)
        if r < need and need - r <= 1.2:
            p = p.buffer(need - r + 0.02, quad_segs=16)
        out.append(p)
    return unary_union(out)


# ------------------------------------------------------------------ locator dots
def locator_dots(piece, n_max=2):
    """Up to two engraved dots (r DOT_R) inside one piece's footprint, as far apart as possible, each at least
    DOT_MARGIN inside its outline (so the glued piece hides them). Tiny pieces (an i-dot) get one dot."""
    reg = None
    for margin in (DOT_MARGIN, 0.9):
        reg = piece.buffer(-(DOT_R + margin))
        if not reg.is_empty:
            break
    else:
        raise ValueError("a letter piece is too small to hide a locator dot")
    pts = []
    for p in G.polys(reg):
        if p.area < 0.02:
            continue
        ring = p.exterior
        n = max(8, int(ring.length / 1.0))
        pts += [ring.interpolate(i / n, normalized=True) for i in range(n)]
    if not pts:
        pts = [reg.representative_point()]
    if len(pts) > 160:
        pts = pts[:: len(pts) // 160 + 1]
    best, pair = -1.0, (pts[0], pts[0])
    for i, a in enumerate(pts):
        for b in pts[i + 1:]:
            d = a.distance(b)
            if d > best:
                best, pair = d, (a, b)
    dots = [Point(q.x, q.y).buffer(DOT_R, 24) for q in pair]
    return unary_union(dots) if (n_max > 1 and best > 3 * DOT_R) else dots[0]


def panel_dots(letters):
    pieces = list(G.polys(letters))
    # pill: only the part glued onto the panel (below the top edge)
    pill_on = pill_shape().intersection(G.rect(PW, PILL_H, 0, PILL_CY - PILL_H))
    pieces.append(pill_on)
    return unary_union([locator_dots(p) for p in pieces])


# ------------------------------------------------------------------ cost (costing.py rates, Ponoko route + floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        mat = sqin / 144 * costing.WASTE * sqft
        cut_in = (p.shape.boundary.length + sum(ln.length for ln in p.open_cuts)) / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        q = p.qty
        rows.append(dict(part=p.name, material=p.material, route="Ponoko", qty=q, mat=mat * q, cut_in=cut_in * q,
                         cut=cut_in * cut_rate * q, eng_sqin=eng_sqin * q, eng=eng_sqin * costing.ENGRAVE_PER_SQIN * q,
                         sqin=sqin * q, w=maxx - minx, h=maxy - miny))
    return rows


def fab_unit(parts):
    return sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))


def unit_cost(parts, n, price=PRICE):
    """Unit cost for an order of n kits, everything on one Ponoko order ($50 floor per order)."""
    v = fab_unit(parts)
    fab = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab + HW_COST + BOX + fee, v


# ------------------------------------------------------------------ assembly
def _parts(letters, pill_text):
    panel = panel_outline()
    dots = panel_dots(letters)
    pill = pill_shape()
    if letters.buffer(PILL_CLEAR - 0.5).intersects(pill):
        raise ValueError("letters run into the pill")
    if not panel.contains(letters):
        raise ValueError("letters run off the panel")
    xl = -PW / 2
    ys = SLOT_Y
    y_front = ys - tp / 2
    lx0, ly0 = letters.bounds[:2]
    px0, py0 = pill.bounds[:2]
    n = len(G.polys(letters))
    return [
        Part("panel", MP, panel, engrave=dots, poses=[upright(xl, ys + tp / 2, 0.0)],
             note="Black acrylic 3 panel. Engraved: hidden 2.1 mm locator dots only (every letter and the pill covers "
                  "its own dots). Two tabs drop through the base slots."),
        Part("letters", ML, affinity.translate(letters, -lx0, -ly0), poses=[upright(xl + lx0, y_front, ly0)],
             note=f"Birch 3: the gamertag as {n} separate cut letters (one file). Glue each over its dots."),
        Part("pill", MR, affinity.translate(pill, -px0, -py0),
             engrave=affinity.translate(pill_engrave(pill_text), -px0, -py0), engrave_render="eng_frost",
             poses=[upright(xl + px0, y_front, py0)],
             note=f"Red cast acrylic 3: {PILL_W:.0f} x {PILL_H:.0f} pill, \"{pill_text}\" engraved (frosted). "
                  "Glued centred on the panel's top edge, half above it."),
        Part("base", MB, base_shape(), poses=[flat(-BW / 2, ys - BD / 2 - SLOT_Y, 0.0)],
             note="Walnut 3.2 base, two 20 mm through-slots for the panel tabs. No engraving."),
    ]


def build(tag=TAG, pill_text=PILL_TEXT):
    pill_text = (pill_text or PILL_TEXT).strip().upper() or PILL_TEXT
    k = 1.0
    for _ in range(12):
        letters, cap = letters_geom(tag, k)
        parts = _parts(letters, pill_text)
        v = fab_unit(parts)
        if v <= FAB_BUDGET:
            break
        k *= 0.96                     # costly tags step down until the order fits the cost budget
    if v > FAB_BUDGET:
        raise ValueError(f"order fabrication ${v:.2f} > ${FAB_BUDGET} budget")
    mw = min_web(parts[1].shape)
    if mw < MIN_WEB:
        raise ValueError(f"letters: web {mw:.2f} mm < {MIN_WEB} mm")
    mh = min_hole(parts[1].shape)
    if mh < MIN_HOLE:
        raise ValueError(f"letters: counter {mh:.2f} mm < {MIN_HOLE} mm")
    comps = [Component("felt_dot", "cyl", (4.0, 0.01), "rubber",
                       [Pose((sx * (BW / 2 - 16), sy * (BD / 2 - 7), 0.0)) for sx in (-1, 1) for sy in (-1, 1)],
                       note="included")]
    return parts, comps, cap


# ------------------------------------------------------------------ alternatives (cost comparison only)
def alt_engraved_strip(tag=TAG):
    """Pre-screen simplification: the gamertag fill-engraved on a plain birch strip (no cut letters)."""
    g, cap = letters_geom(tag)
    b = g.bounds
    strip = G.rrect(b[2] - b[0] + 12, b[3] - b[1] + 10, 4, b[0] - 6, b[1] - 5)
    return Part("strip", ML, strip, engrave=g)


def alt_bridged(tag=TAG):
    """One birch piece: letters joined by a 4 mm baseline bar (visible), no locator dots for the letters."""
    g, cap = letters_geom(tag)
    b = g.bounds
    base_y = b[1] + 0.0
    bar = G.rect(b[2] - b[0], 4.0, b[0], base_y - 3.0)
    return Part("letters_bridged", ML, unary_union([g, bar]).buffer(0))


# ------------------------------------------------------------------ product
NOTES = """Niche list: streamers and content creators (typical price US$20-55, median $37.50, ceiling +25% = $46.88; build_priority_43 rank 27, pre-screen NEEDS-SIMPLIFY at $44). Price ${price} is an estimate.

**Design.** Black cast acrylic 3 panel {pw:.0f} x {ph:.0f} mm visible (R{pr:.0f} top corners) in a slotted walnut 3.2 base ({bw:.0f} x {bd:.0f} mm). The gamertag "{tag}" is {n} separate raised birch 3 cut letters (Outfit Black OFL, condensed {sx}; {cap:.1f} mm capitals, {lw:.0f} mm wide). A red cast acrylic pill ({qw:.0f} x {qh:.0f} mm) engraved "ON AIR" ({qc:.0f} mm caps, frosted) is glued centred on the panel's top edge, half above it. The panel's only engraving is {nd} hidden 2.1 mm locator dots: every letter, the i-dot and the pill covers its own dots, so placement is foolproof. No platform logos or brand names.

**Profit choices.** Cut letters, not engraving: fill-engraving the {lw:.0f} mm gamertag on a birch strip bills ~{eng_alt:.1f} sq in (${strip:.2f} for the strip part) against ${letters:.2f} for the cut letters, so the pre-screen's engraved strip is the DEARER option here. A visible baseline bar joining the letters (one piece, no dots) costs ${bridged:.2f} against ${letters:.2f} + ${dots:.2f} of dots, and loses the concept's free-standing letters. Panel 240 mm (not 300) and a 3.2 mm base keep cut length inside the budget.

**Vendor.** Ponoko only, one order and one shipment (vendors {{"*": "Ponoko"}}). Birch, cutting and engraving are costed at costing.py's Pololu-route rates as a stand-in (Pololu is closed to new laser projects through 2026); walnut at the walnut_3 ESTIMATE; black and red acrylic at the COSTING.md coloured cast acrylic estimate ($6/sq ft, $0.15/in). Parts cost ${fab:.2f} a unit, so a batch of 10 (${fab10:.0f}) is far above the $50 floor.

Test cut: the 3.35 mm slots must hold the 3 mm acrylic panel upright (a drop of glue makes it permanent); check the 2.1 mm dots hide under the letters.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> gamertag (+ ON AIR / LIVE) -> `personalize.py --csv` writes the panel (locator dots), letters and pill files + packing slip | Store automation (`personalize.py`) | Base never changes. Tags over 16 characters, capitals under 14 mm, webs under 2 mm, counters under 1.5 mm or an order over the cost budget go to NEEDS_REVIEW.csv |
| Cut + engrave panel (black acrylic) and pill (red acrylic); cut letters (birch) and base (walnut) | Fabricator: Ponoko (one order) | Off the laser finished; no paint or stain |
| Glue tube, felt dots, mailer + card | Hardware supplier, drop-shipped to the packer (or Ponoko packs) | Stock items |
| Glue letters and pill over their dots; push the panel into the base | Customer (~10 min) | Assembly steps below |
| Remaining Andrew touch | None in the routine flow | |
"""


@product
def on_air_gamertag_sign():
    fixkit_post.reset(SLUG)
    fixkit_post.tints(SLUG, {MR: ((0.42, 0.004, 0.008), 0.08, 0.4),
                             MP: ((0.006, 0.006, 0.007), 0.12, 0.5)})
    parts, comps, cap = build()
    ms = min_stroke(parts[2].engrave)
    mg = min_gap(parts[2].engrave)
    assert ms >= 2.0, f"pill engraved stroke {ms:.2f} mm < 2 mm"
    assert mg >= 1.5, f"pill engraved gap {mg:.2f} mm < 1.5 mm"
    prod = Product(
        SLUG, "ON AIR Gamertag Desk Sign", PRICE, "hobby",
        f"Streamer's ON AIR desk sign, {BW:.0f} x {BD:.0f} x {TOP + PILL_H / 2:.0f} mm ({BW / 25.4:.1f} x "
        f"{BD / 25.4:.1f} x {(TOP + PILL_H / 2) / 25.4:.1f} in): a black acrylic panel in a walnut base with the "
        f"gamertag \"{TAG}\" in raised cut birch letters and a red acrylic ON AIR pill on top.",
        parts, components=comps, camera="front_3q", stand="table", priority=1,
        hardware=["Super-glue gel, 3 g tube", "4 x self-adhesive felt dots 8 mm (under the base)"],
        assembly=[
            "Lay the black panel face up, tabs toward you. You will see small frosted dots: each letter, the i-dot "
            "and the red pill covers its own dots completely.",
            "Lay all the letters on their dots dry first to check the order. Then, one at a time, put 3-4 small "
            "drops of glue gel on the back of a letter (2 mm in from the edges), press it down so no dot shows, and "
            "hold 20 seconds.",
            "Glue the red pill over its two dots: its lower half sits on the panel, the upper half stands above the "
            "top edge.",
            "Leave flat for 1 hour. Stick a felt dot under each corner of the base, then push the panel's tabs down "
            "through the base slots, letters toward the wider front ledge (a drop of glue in each slot makes it "
            "permanent).",
        ],
        sample_text=f"{PILL_TEXT} / {TAG}",
        personalization=f"GAMERTAG (3-{TAG_MAX} characters: letters, digits, _ and -; mixed case kept). "
                        f"Shrinks to fit {LW:.0f} mm; capitals under {CAP_MIN:.0f} mm go to review. "
                        "Pill text: ON AIR (default) or LIVE.",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(parts, 10)
    rows = {r["part"]: r for r in cost_rows(parts)}
    strip = alt_engraved_strip()
    srow = cost_rows([strip])[0]
    brow = cost_rows([alt_bridged()])[0]
    d = rows["panel"]
    long_parts = build("xXShadowKnightXx")[0]
    cl, _ = unit_cost(long_parts, 10)
    prod.process_notes = (
        NOTES.format(price=PRICE, pw=PW, ph=PH, pr=PR, bw=BW, bd=BD, tag=TAG, n=len(G.polys(parts[1].shape)), sx=SX,
                     cap=cap, lw=LW, qw=PILL_W, qh=PILL_H, qc=PILL_CAP, nd=len(G.polys(parts[0].engrave)),
                     eng_alt=srow["eng_sqin"], strip=srow["mat"] + srow["cut"] + srow["eng"],
                     letters=rows["letters"]["mat"] + rows["letters"]["cut"], dots=d["eng"],
                     bridged=brow["mat"] + brow["cut"], fab=v, fab10=v * 10)
        + f"\n## Cost (costing.py rates, Ponoko route + $50 floor, batch of 10)\n\nUnit cost ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE}. Long tag (\"xXShadowKnightXx\"): ${cl:.2f}, "
          f"{(PRICE - cl) / PRICE * 100:.1f}%. FAB_BUDGET ${FAB_BUDGET}. EXTRAS = {EXTRAS}.\n\n" + TOUCH)
    return prod


if __name__ == "__main__":
    for tag in (TAG, "xXShadowKnightXx", "Ace", "GG_EZ", "SnipeGodXx99", "Jumping_Jaguar7", "WWWWWWWWWWWWWWWW"):
        try:
            parts, comps, cap = build(tag)
        except ValueError as e:
            print(f"{tag:18} REVIEW: {e}")
            continue
        c10, v = unit_cost(parts, 10)
        c1, _ = unit_cost(parts, 1)
        L = parts[1].shape
        print(f"{tag:18} cap {cap:5.1f}  w {L.bounds[2] - L.bounds[0]:.0f} h {L.bounds[3] - L.bounds[1]:.1f}  "
              f"pieces {len(G.polys(L))}  web {min_web(L):.2f} hole {min_hole(L):.2f}  fab ${v:.2f}  "
              f"b10 ${c10:.2f} {(PRICE - c10) / PRICE * 100:.1f}%  qty1 ${c1:.2f}")
    parts, comps, cap = build()
    for r in cost_rows(parts):
        print(f"  {r['part']:8} {r['material']:15} {r['w']:.0f} x {r['h']:.0f}  mat ${r['mat']:.2f}  "
              f"cut {r['cut_in']:.1f} in ${r['cut']:.2f}  eng {r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
    for nm, p in (("ON AIR", parts[2].engrave), ("LIVE", pill_engrave("LIVE"))):
        print(f"  pill {nm}: stroke {min_stroke(p):.2f} gap {min_gap(p):.2f} eng {costing.engrave_sqin(p):.2f} sqin")
    print(f"  dots stroke {min_stroke(parts[0].engrave):.2f}  n {len(G.polys(parts[0].engrave))}")
    for alt in (alt_engraved_strip(), alt_bridged()):
        r = cost_rows([alt])[0]
        print(f"  ALT {r['part']:16} mat ${r['mat']:.2f} cut {r['cut_in']:.1f} in ${r['cut']:.2f} "
              f"eng {r['eng_sqin']:.2f} sqin ${r['eng']:.2f}  total ${r['mat'] + r['cut'] + r['eng']:.2f}")
    print("FAB_BUDGET", FAB_BUDGET)
