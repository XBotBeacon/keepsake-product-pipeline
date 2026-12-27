"""Niche kit (2026-12, healthcare staff): personalised dialysis-tech clipboard (MODEL_QUEUE row 102,
build_priority_70 rank 20, BUILD-AT-PRICE).

Concept: 09_Ideabook/image_queue/out/concept/dialysis-tech-clipboard/main.png: a letter-size birch clipboard with
rounded corners, a bold two-line header engraved across the top in heavy capitals ("DIALYSIS TEAM" / "MARCUS LEE")
and a standard steel lever clip (wide curved jaw, lever with a hanging eye) centred below it. Leans on a wall.

Parts (1 laser part, 1 piece, 1 material, 1 vendor: Ponoko, one order):
  board  birch 3, 230 x 390 rounded-corner clipboard (R12), header + name engraved, two 4.3 x 12 mm fixing slots
         for the clip (slots, not round holes, so clips with a 52-68 mm hole pitch fit).               (Ponoko)
Bought (drop-shipped with the board): 100 mm (4 in) steel lever clip (jaw 281 mm up, letter sheet fits), 2 x M4 x 8 stainless pan-head screws + 2 M4
domed cap nuts, 400 x 260 rigid flat mailer + stiffener, fitting card. The customer screws the clip on (screwdriver,
2 min). Zero touches by Andrew.

Why one 3 mm board: a standard clipboard is a single 1/8 in (3.2 mm) hardboard; 3 mm Baltic birch ply is at least as
stiff (cross-laminated veneers). Two laminated 3 mm layers (+$9.1 fab, glue) or 6 mm birch (+$6.2 fab, ESTIMATE rate)
are costed in the notes and rejected: neither clears 50% at the $52 ceiling with this engraving.

Lettering: Outfit SemiBold capitals (geom.FONTS "clean_bold", OFL), set glyph by glyph like award_plaque_common.py,
but emboldened harder (stroke >= HEAVY x cap, never under 2.03 mm) so the header reads as heavy as the concept's.
min_stroke / min_gap / min_web / norm / candidates are imported read-only from award_plaque_common.py.

World: board centred on x = 0, leaning back LEAN deg against a wall, its rear-bottom edge at y = 0, z = 0;
front toward -Y, desk at z = 0, mm.
"""
import math
import os
import sys
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from award_plaque_common import (FONT, GAP, LEFT_OPEN, RIGHT_OPEN, candidates, glyph_sx,  # noqa: E402,F401
                                 min_gap, min_stroke, min_web, norm)
from builders import T  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "dialysis-tech-clipboard"
HEADER, NAME = "DIALYSIS TEAM", "MARCUS LEE"                 # concept text
LONG = dict(header="HOME DIALYSIS TEAM", name="ALEXANDRA DELACRUZ")
HEADER_MAX, NAME_MAX = 18, 18
PRICE = 52
RESEARCH, CEILING = 42.0, 52.0

MB = "birch_3"                       # costing.py rate (Pololu-route proxy for Ponoko)
tb = T(MB)

# ------------------------------------------------------------------ dimensions (mm, board lower-left = 0, 0)
BW, BH, BR = 230.0, 390.0, 12.0     # letter board + header band + full-height lever clip
CX = BW / 2
TOP_EDGE = 10.0                      # header cap top this far below the board top
W_MAX = 172.0                        # longest engraved line (29 mm side margins; caps the billed engraving area)
LEAD = 5.0                           # clear space between the two lines (> 4 mm: billed as two boxes)
CAP, CAP_MIN = 15.0, 10.0           # 15 mm nominal; only lines too wide for W_MAX shrink toward 10
MODES = ("wide", "cond")
HEAVY = 0.22                         # target stroke / cap (concept lettering is heavy; Outfit SemiBold is ~0.13)
TRACK = 1.8                          # clear space between glyphs after bolding (rule >= 1.5)
BOLDS = tuple(round(0.05 * i, 2) for i in range(0, 25))
WORD = 0.36                          # word space x cap, on top of TRACK (concept has wide word gaps)

# clip (bought 100 mm lever clip) in board coords: CLAMP = where the jaw meets the board (paper clamp line)
CLAMP = 281.0                        # jaw line >= 280 mm up: a full 279 mm letter sheet sits on the board
PITCH = 60.0                         # nominal clip hole pitch; slots take 52.3-67.7 mm
SLOT_W, SLOT_L = 4.3, 12.0           # M4 clearance, horizontal slots
HOLE_V = CLAMP + 34.0                # slot centre height (the clip's side ears, beside the lever)
CLIP_TOP = CLAMP + 60.0              # top of the lever clip's eye (3D model)

ENG_MAX = 9.55                       # billed engraving budget, sq in (fab_max at $52 - sheet - cut - $0.30 spare)

LEAN = 13.0                          # deg the board leans back against the wall (3D scene)

MIN_STROKE, MIN_GAP, MIN_WEB, MIN_TEXT = 2.0, 1.5, 2.0, 6.0

# ------------------------------------------------------------------ extras (ESTIMATES, no vendor contacted)
CLIP_COST = 0.85     # ESTIMATE: 100 mm (4 in) nickel-plated steel lever clipboard clip, 100+ lot
SCREWS = 0.20        # ESTIMATE: 2 x M4 x 8 stainless pan-head screws + 2 M4 domed cap nuts
HW_COST = CLIP_COST + SCREWS
BOX = 2.40           # ESTIMATE: 400 x 260 rigid flat mailer + stiffener 2.25, printed fitting card 0.15
EXTRAS = (round(HW_COST + BOX, 2), "100 mm steel lever clip (est $0.85), 2 M4x8 stainless screws + 2 domed cap nuts "
          "(est $0.20), 400 x 260 rigid flat mailer + stiffener + fitting card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0

# team packs: same header, a different name on each board; one pack = one Ponoko order
PACKS = {6: 299.0, 12: 589.0}        # priced so even a board at the full ENG_MAX keeps >= 50%
PACK_BOX = {6: 5.00, 12: 8.00}       # ESTIMATE: kraft carton 410 x 270 x 40 / x 75 + stiffeners + fitting card


# ------------------------------------------------------------------ lettering (heavy capitals)
@lru_cache(maxsize=None)
def glyph(ch, cap, mode):
    """(heavy glyph at pen 0 / baseline 0, advance) - award_plaque_common.glyph with a heavier stroke target."""
    sc = cap / G._cap_height(FONT)
    g, adv = G._glyph_geom(FONT, ch)
    sx = glyph_sx(ch, mode)
    if g.is_empty:
        return g, adv * sc * sx
    g = affinity.scale(g, sc * sx, sc, origin=(0, 0))
    target = max(2.03, HEAVY * cap)
    best = None
    for b in BOLDS:
        gb = g.buffer(b, join_style=1) if b else g
        if min_stroke(gb) >= target:
            best = gb
            break
    if best is None:
        raise ValueError(f"glyph {ch!r} stays under {target:.2f} mm strokes at {cap} mm caps")
    # keep counters / crotches open (>= 1.5 mm): back off the bolding if this glyph closed one
    if min_gap(best) < MIN_GAP + 0.05:
        for b in reversed([x for x in BOLDS if x < b]):
            gb = g.buffer(b, join_style=1) if b else g
            if min_gap(gb) >= MIN_GAP + 0.05 and min_stroke(gb) >= 2.03:
                return gb, adv * sc * sx
        raise ValueError(f"glyph {ch!r} closes a gap at {cap} mm caps")
    return best, adv * sc * sx


def run(s, cap, mode, track=TRACK):
    """Ink-spaced line (award_plaque_common.run with this kit's glyphs)."""
    out, right, prev, pend = [], None, None, 0.0
    for ch in s:
        if ch == " ":
            pend += WORD * cap
            continue
        g, _ = glyph(ch, round(cap, 3), mode)
        if g.is_empty:
            continue
        gx0, _, gx1, _ = g.bounds
        if right is None:
            pos = -gx0
        else:
            pos = right + track + pend - gx0
            if not pend and (prev[0] in RIGHT_OPEN or ch in LEFT_OPEN):      # optical tuck (Y-S, L-E ...)
                lo, hi = pos - 0.25 * cap, pos
                if prev[1].distance(affinity.translate(g, lo, 0.0)) >= track:
                    pos = lo
                else:
                    for _ in range(14):
                        m = (lo + hi) / 2
                        if prev[1].distance(affinity.translate(g, m, 0.0)) >= track:
                            hi = m
                        else:
                            lo = m
                    pos = hi
        gg = affinity.translate(g, pos, 0.0)
        out.append((ch, gg, pos + (gx0 + gx1) / 2))
        right = max(right if right is not None else -1e9, pos + gx1)
        prev, pend = (ch, gg), 0.0
    return out, (right or 0.0)


def line_width(s, cap, mode):
    return run(s, cap, mode)[1]


def flat_line(s, cap, mode, cx, base):
    pieces, w = run(s, cap, mode)
    return affinity.translate(unary_union([g for _, g, _ in pieces]), cx - w / 2, base)


def fit(key, s):
    for c, m in candidates(CAP, CAP_MIN, MODES):
        if line_width(s, c, m) <= W_MAX + 1e-6:
            return c, m
    raise ValueError(f"{key} '{s}' too long for {W_MAX:.0f} mm at >= {CAP_MIN:g} mm caps -> NEEDS_REVIEW")


# ------------------------------------------------------------------ shapes
def slot(cx, cy):
    return LineString([(cx - (SLOT_L - SLOT_W) / 2, cy), (cx + (SLOT_L - SLOT_W) / 2, cy)]).buffer(SLOT_W / 2,
                                                                                                    quad_segs=16)


@lru_cache(maxsize=None)
def board_shape():
    b = G.rrect(BW, BH, BR, res=16)
    for dx in (-PITCH / 2, PITCH / 2):
        b = b.difference(slot(CX + dx, HOLE_V))
    return b


def board_text(header, name):
    vals = dict(header=norm(header), name=norm(name))
    for k, v in vals.items():
        if not v:
            raise ValueError(f"{k} is required")
    if len(vals["header"]) > HEADER_MAX:
        raise ValueError(f"header over {HEADER_MAX} characters")
    if len(vals["name"]) > NAME_MAX:
        raise ValueError(f"name over {NAME_MAX} characters")
    caps = {k: fit(k, vals[k]) for k in ("header", "name")}
    while True:
        geo, top = [], BH - TOP_EDGE
        for key in ("header", "name"):
            c, m = caps[key]
            geo.append(flat_line(vals[key], c, m, CX, top - c))
            top -= c + LEAD
        eng = unary_union(geo)
        if costing.engrave_sqin(eng) <= ENG_MAX + 1e-9:
            return eng, caps, vals, top + LEAD
        # over the engraving budget: condense / shrink the wider line one step (keeps every order >= 50% at PRICE)
        key = max(caps, key=lambda k: line_width(vals[k], *caps[k]))
        c, m = caps[key]
        if c - 0.25 < CAP_MIN - 1e-6:
            raise ValueError(f"engraving over {ENG_MAX} sq in even at {CAP_MIN:g} mm caps -> NEEDS_REVIEW")
        caps[key] = (c, "cond") if m != "cond" else (round(c - 0.25, 2), "cond")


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
        q = p.qty
        rows.append(dict(part=p.name, qty=q, material=p.material, mat=mat * q, cut_in=cut_in * q,
                         cut=cut_in * cut_rate * q, eng_sqin=eng_sqin * q,
                         eng=eng_sqin * costing.ENGRAVE_PER_SQIN * q, sqin=sqin * q))
    return rows


def fab(parts):
    return sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))


def fee(price):
    return price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]


def fab_max(price=PRICE):
    return 0.5 * price - fee(price) - (HW_COST + BOX)


def unit_cost(parts, n, price=PRICE):
    v = fab(parts)
    return max(v * n, PONOKO_MIN) / n + HW_COST + BOX + fee(price), v


def lowest_price(parts, n=10):
    for p in range(30, 200):
        c, _ = unit_cost(parts, n, p)
        if (p - c) / p >= 0.5:
            return p
    return None


def pack_order(fabs, price=None):
    """One team-pack order: fabs = laser cost of each board. Ponoko floor, clip + screws per board, pack carton."""
    n = len(fabs)
    price = PACKS[n] if price is None else price
    cost = max(sum(fabs), PONOKO_MIN) + n * HW_COST + PACK_BOX[n] + fee(price)
    return dict(n=n, price=price, cost=cost, margin=(price - cost) / price)


def pack_check(header, names):
    """Team pack (6 or 12 boards, same header): builds every board and returns the pack order; raises ValueError
    (-> NEEDS_REVIEW) if a board fails or the pack is under 50%."""
    if len(names) not in PACKS:
        raise ValueError(f"pack size must be one of {tuple(PACKS)}")
    fabs = [fab(build(header, n)[0]) for n in names]
    o = pack_order(fabs)
    if o["margin"] < 0.5:
        raise ValueError(f"pack margin {o['margin'] * 100:.1f}% < 50% -> NEEDS_REVIEW")
    return o


# ------------------------------------------------------------------ build
def parts_for(header=HEADER, name=NAME):
    board = board_shape()
    eng, caps, vals, low = board_text(header, name)
    if not Polygon(board.exterior).buffer(-9.0).contains(eng):          # cap top at TOP_EDGE; bolded ink overshoots it by < 1 mm
        raise ValueError("engraving runs within 9 mm of the board edge")
    if low < CLIP_TOP + 3.0:
        raise ValueError("name line runs into the clip")
    ms, mg, mw = min_stroke(eng), min_gap(eng), min_web(board)
    mc = min(c for c, _ in caps.values())
    if ms < MIN_STROKE:
        raise ValueError(f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm")
    if mg < MIN_GAP:
        raise ValueError(f"engraved gap {mg:.2f} mm < {MIN_GAP} mm")
    if mw < MIN_WEB:
        raise ValueError(f"cut web {mw:.2f} mm < {MIN_WEB} mm")
    if mc < MIN_TEXT - 1e-6:
        raise ValueError(f"text {mc:.1f} mm < {MIN_TEXT} mm")
    return board, eng, caps, vals, dict(stroke=ms, gap=mg, web=mw, text=mc)


def _rot_x(a):
    return lambda v: (v[0], v[1] * math.cos(a) - v[2] * math.sin(a), v[1] * math.sin(a) + v[2] * math.cos(a))


A = math.radians(90.0 - LEAN)        # board plane rotation about X (board local y -> up the board)


def W(u, v, w):
    """Board coords (u across from the left edge, v up from the bottom edge, w out of the rear face) -> world mm."""
    x, y, z = _rot_x(A)((u, v, w))
    return (x - BW / 2, y, z)


def clip_components():
    """Bought 100 mm lever clip, built from primitives in board coords (front face at w = tb)."""
    f = tb
    comps = []

    def plate(name, width, p0, p1, th, mat="brushed_alu"):
        (v0, w0), (v1, w1) = p0, p1
        L = math.hypot(v1 - v0, w1 - w0)
        phi = math.atan2(w1 - w0, v1 - v0)
        comps.append(Component(name, "box", (width, L, th), mat,
                               [Pose(W(CX - width / 2, v0, w0), (math.degrees(A + phi), 0.0, 0.0))],
                               note="included: steel lever clip (bought)"))
        return phi

    def rod(name, r, length, v, w, mat="brushed_alu"):
        comps.append(Component(name, "cyl", (r, length), mat, [Pose(W(CX - length / 2, v, w), (0.0, 90.0, 0.0))],
                               note="included: steel lever clip (bought)"))

    c = CLAMP
    plate("clip_base", 78.0, (c + 26.0, f), (c + 42.0, f), 0.8)                      # base plate + side ears
    for dx in (-PITCH / 2, PITCH / 2):                                                # screw heads on the base
        comps.append(Component("clip_screw", "cyl", (3.6, 1.4), "brushed_alu",
                               [Pose(W(CX + dx, HOLE_V, f + 0.8), (math.degrees(A), 0.0, 0.0))],
                               note="included: M4 x 8 pan-head screw (cap nut behind)"))
    rod("clip_hinge", 2.3, 84.0, c + 30.0, f + 2.4)                                  # rolled hinge barrel
    plate("clip_jaw_upper", 100.0, (c + 30.0, f + 3.6), (c + 11.0, f + 8.2), 0.9)     # curved jaw, two facets
    plate("clip_jaw_lower", 100.0, (c + 11.0, f + 8.2), (c + 1.4, f + 1.6), 0.9)
    rod("clip_lip", 1.3, 100.0, c + 1.2, f + 1.3)                                    # rolled lip on the paper
    phi = plate("clip_lever", 40.0, (c + 30.0, f + 3.0), (c + 44.0, f + 6.4), 1.0)    # lever (between the ears)
    plate("clip_lever_top", 24.0, (c + 44.0, f + 6.4), (c + 49.0, f + 7.6), 1.0)      # narrower crown
    vt, wt = c + 49.0 + 4.0 * math.cos(phi), f + 7.6 + 4.0 * math.sin(phi)
    comps.append(Component("clip_eye", "torus", (5.2, 1.4), "brushed_alu",
                           [Pose(W(CX, vt, wt + 0.5), (math.degrees(A + phi), 0.0, 0.0))],
                           note="included: steel lever clip (bought)"))
    return comps


def build(header=HEADER, name=NAME):
    """Personalised board + clip components + info. Raises ValueError -> NEEDS_REVIEW."""
    board, eng, caps, vals, meas = parts_for(header, name)
    parts = [Part("board", MB, board, engrave=eng, poses=[Pose(W(0.0, 0.0, 0.0), (90.0 - LEAN, 0.0, 0.0))],
                  note=f"Birch 3 clipboard, {BW:.0f} x {BH:.0f} R{BR:.0f}: header + name engraved (per order); two "
                       f"{SLOT_W} x {SLOT_L:.0f} mm clip slots {PITCH:.0f} mm apart, {HOLE_V:.0f} mm up.")]
    if fab(parts) > fab_max() + 1e-9:
        raise ValueError(f"parts cost ${fab(parts):.2f} > ${fab_max():.2f} budget (50% margin) -> NEEDS_REVIEW")
    return parts, clip_components(), dict(caps=caps, vals=vals, **meas)


# ------------------------------------------------------------------ notes
NOTES = """Niche list: dialysis technicians / renal unit staff (build_priority_70 rank 20, BUILD-AT-PRICE). No like-for-like comp; research retail ${research:.0f} used as the median, ceiling ${ceil:.0f}. At ${research:.0f} it misses 50%, so the price is ${price}.

**Design.** One birch 3 board, {bw:.0f} x {bh:.0f} mm (9.1 x 15.4 in: a 9 x 12.5 in letter board plus a header band), R{br:.0f} corners. Header and name engraved in heavy capitals (Outfit SemiBold, glyphs emboldened to ~{heavy:.0%} of the cap height, >= 2 mm strokes, >= 1.5 mm counters), {cap:.0f} mm caps at natural width, condensing then shrinking to {cmin:.0f} mm for long text, never wider than {wmax:.0f} mm. Two {sw} x {sl:.0f} mm horizontal slots, {pitch:.0f} mm apart, {hv:.0f} mm above the bottom edge, take the clip's two fixing holes (pitch 52-68 mm fits). 100 mm lever clip: its jaw meets the board {clamp:.0f} mm up, so a full 279 mm letter sheet sits on the board ({over:.0f} mm spare at the bottom), and the whole clip stays under {ctop:.0f} mm, below the name line.

**Board stiffness.** Standard clipboards are one 1/8 in hardboard; 3 mm Baltic birch ply is at least as stiff. Costed alternatives (batch 10, default text): 2 x 3 mm birch laminated: fab ${lam:.2f} (+glue, customer glues a 230 x 390 lamination: poor); birch_6 (ESTIMATE rate $5/sq ft, $0.25/in): fab ${b6:.2f}. Both miss 50% at the ${ceil:.0f} ceiling, so single 3 mm.

**Vendor.** Ponoko only, one order, vendors {{"*": "Ponoko"}}. Costed at costing.py's Pololu-route birch_3 rate as the Ponoko proxy ($3/sq ft x 1.15 waste, $0.15/in cut, $1/sq in engraving on the 2 mm-buffered text boxes).

**Clip (bought, not laser).** 100 mm (4 in) nickel-plated steel lever clip (about 60 mm from jaw to eye) with two fixing holes (>= 4.2 mm), est ${clip:.2f}; 2 x M4 x 8 stainless pan-head screws + 2 M4 domed cap nuts, est ${scr:.2f}. Customer screws it on through the slots (screwdriver, 2 min). Confirm the chosen clip's hole pitch / diameter against the slots before the first order.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> header + name -> `personalize.py --csv` writes the board file and packing slip | Store automation | Fit / stroke / gap / web / cost failures go to NEEDS_REVIEW.csv. Team packs: one CSV row per board (order_id-1 ... -N), same header |
| Cut + engrave the birch board | Ponoko (one order) | Finished off the laser, no sanding |
| Lever clip, screws + cap nuts, mailer, fitting card | Hardware supplier, drop-shipped | Stock items |
| Screw the clip on through the two slots | Customer (~2 min, screwdriver) | Fitting card shows screw from the front, cap nut behind |
| Andrew touch | None in the routine flow | Idea: ask Ponoko to pack the board with the clip kit if they stock-hold customer hardware |
"""


@product
def dialysis_tech_clipboard():
    parts, comps, info = build()
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    cl10, vl = unit_cost(lp, 10)
    vals, caps = info["vals"], info["caps"]
    prod = Product(
        SLUG, "Dialysis Team Clipboard", PRICE, "office",
        f"Personalised clipboard, {BW:.0f} x {BH:.0f} x {tb:.0f} mm ({BW / 25.4:.1f} x {BH / 25.4:.1f} in) Baltic "
        f"birch with rounded corners: \"{vals['header']}\" and \"{vals['name']}\" engraved across the top in heavy "
        f"capitals, a 100 mm steel lever clip below (included, screws on).",
        parts, components=comps, camera="front_3q", stand="table", lean=0.0, priority=1,
        hardware=["100 mm (4 in) nickel-plated steel lever clipboard clip, 2 fixing holes (bought, ESTIMATE $0.85)",
                  "2 x M4 x 8 mm stainless pan-head machine screws + 2 x M4 domed cap nuts (ESTIMATE $0.20)",
                  "Printed fitting card",
                  "400 x 260 rigid flat mailer + stiffener"],
        assembly=[
            "Lay the board face down on a towel.",
            "Hold the clip on the front, its base plate over the two slots below the name, the jaw pointing down.",
            "Push an M4 screw from the front through each clip hole and slot; spin a domed cap nut onto each from "
            "the back.",
            "Centre the clip (the slots let it slide a few mm), then tighten both screws with a screwdriver until "
            "snug. Don't over-tighten into the wood.",
            "Indoor use. Wipe with a dry or barely damp cloth; no disinfectant soaks.",
        ],
        sample_text=f"{vals['header']} / {vals['name']}",
        personalization=f"Header (default DIALYSIS TEAM; any unit such as NICU TEAM or ICU NURSE, up to {HEADER_MAX} "
                        f"characters) and name (up to {NAME_MAX}). Heavy capitals; long lines condense and shrink "
                        f"to {CAP_MIN:.0f} mm. Team packs of 6 / 12: same header, a name per board.",
    )
    prod._hw_cost = HW_COST
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    eng_l = sum(r["eng_sqin"] for r in cost_rows(lp))
    cut = sum(r["cut_in"] for r in rows)
    lam = 2 * (v - rows[0]["eng"]) + rows[0]["eng"]
    r6 = costing.RATES["birch_6"]
    b6 = rows[0]["sqin"] / 144 * costing.WASTE * r6[1] + rows[0]["cut_in"] * r6[2] + rows[0]["eng"]

    def cs(k, cc=caps):
        return f"{cc[k][0]:g} mm {cc[k][1]}"
    tab = "\n".join(f"| {r['part']} | {r['qty']} | {r['material']} | {r['sqin']:.0f} sq in ${r['mat']:.2f} | "
                    f"{r['cut_in']:.1f} in ${r['cut']:.2f} | {r['eng_sqin']:.2f} sq in ${r['eng']:.2f} |" for r in rows)
    packs = []
    for n, pr in PACKS.items():
        o = pack_order([v] * n)
        ol = pack_order([vl] * n)
        packs.append(f"| {n}-pack | ${pr:.0f} (${pr / n:.2f} each) | ${o['cost']:.2f} | **{o['margin'] * 100:.1f}%** "
                     f"| ${ol['cost']:.2f} | **{ol['margin'] * 100:.1f}%** |")
    prod.process_notes = (
        NOTES.format(research=RESEARCH, ceil=CEILING, price=PRICE, bw=BW, bh=BH, br=BR, heavy=HEAVY, cap=CAP,
                     cmin=CAP_MIN, wmax=W_MAX, sw=SLOT_W, sl=SLOT_L, pitch=PITCH, hv=HOLE_V, clamp=CLAMP,
                     over=CLAMP - 279.4, ctop=CLIP_TOP, lam=lam, b6=b6, clip=CLIP_COST, scr=SCREWS)
        + "\n## Parts cost (default)\n\n| Part | Qty | Material | Sheet | Cut | Engrave |\n|---|---|---|---|---|---|\n"
        + tab
        + f"\n\n## Cost (costing.py rates, Ponoko + $50 floor)\n\nDefault ({vals['header']} {cs('header')} / "
          f"{vals['name']} {cs('name')}): fab ${v:.2f}, unit batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%** (lowest clearing price ${lowest_price(parts)}); single unit "
          f"${c1:.2f} ({(PRICE - c1) / PRICE * 100:.1f}%). Long ({linfo['vals']['header']} {cs('header', linfo['caps'])}"
          f" / {linfo['vals']['name']} {cs('name', linfo['caps'])}): fab ${vl:.2f}, unit ${cl10:.2f}, margin "
          f"**{(PRICE - cl10) / PRICE * 100:.1f}%** (lowest ${lowest_price(lp)}). Floor at batch 10: ${v * 10:.0f} / "
          f"${vl * 10:.0f} of parts per order vs $50 (not binding). Cut {cut:.1f} in. Engraved {eng:.2f} sq in "
          f"(long {eng_l:.2f}). EXTRAS = {EXTRAS}.\n\n"
          "## Team packs (same header, a name per board; one pack = one Ponoko order)\n\n"
          "| Pack | Price | Cost (default) | Margin | Cost (long) | Margin |\n|---|---|---|---|---|---|\n"
        + "\n".join(packs)
        + f"\n\nPack cost = boards' laser cost (floor not binding) + ${HW_COST:.2f} clip + screws per board + carton "
          f"(ESTIMATE ${PACK_BOX[6]:.2f} / ${PACK_BOX[12]:.2f}) + card fee.\n\n"
        + TOUCH)
    return prod


if __name__ == "__main__":
    print("board web", round(min_web(board_shape()), 2), "cut in", round(board_shape().boundary.length / 25.4, 1))
    print("fab_max", round(fab_max(), 2))
    for case in (dict(), LONG, dict(header="NICU TEAM", name="JO"), dict(header="PEDIATRIC DIALYSIS", name="ALEXANDRA MORALES")):
        p, _, info = build(**case)
        c10, v = unit_cost(p, 10)
        print(case or "default", {k: round(x, 2) for k, x in info.items() if k in ("stroke", "gap", "web", "text")},
              info["caps"])
        for r in cost_rows(p):
            print("   ", r["part"], f"mat {r['mat']:.2f} cut {r['cut_in']:.1f} in ${r['cut']:.2f} eng "
                  f"{r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
        print(f"   fab ${v:.2f} unit10 ${c10:.2f} margin {(PRICE - c10) / PRICE * 100:.1f}% lowest {lowest_price(p)}"
              f" packs {[round(pack_order([v] * n)['margin'] * 100, 1) for n in PACKS]}")
    worst = 3.33 + 7.54 + ENG_MAX
    print("packs at worst-case board fab", round(worst, 2),
          {n: round(pack_order([worst] * n)["margin"] * 100, 1) for n in PACKS})
