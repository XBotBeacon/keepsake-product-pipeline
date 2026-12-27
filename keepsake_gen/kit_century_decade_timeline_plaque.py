"""Niche kit (2027, 100th birthdays): century decade timeline plaque (MODEL_QUEUE row 100, build_priority_70 row 18).

Concept: 09_Ideabook/image_queue/out/concept/century-decade-timeline-plaque/main.png: a tall rounded walnut plaque,
leaning on a shelf against the wall, with a big raised gold mirror acrylic "100" at the top, the honouree's name
engraved under it in bold capitals (ROSE MARIE) and ten engraved decade lines, each a year plus one word
(1927 BORN / 1937 FARM / 1946 NURSE / 1951 WED / 1958 TWINS / 1967 OHIO / 1979 NANA / 1989 RETIRED / 2003 ROME /
2027 100), years in one column and words in a second.

Parts (2 laser parts, 2 materials, 1 vendor: Ponoko, one order; both per order):
  back     walnut 3.2, 170 x 334, R12 corners. Name + up to ten YEAR WORD lines engraved.               (Ponoko)
  numeral  gold mirror acrylic 3 (acrylic_gold_3), the birthday number (100 default, any 2-3 digits) in
           Fraunces SemiBold, digits overlapped into one piece, about 120 x 62; glued on the top.       (Ponoko)
Bought: glue sachet, 4 felt dots (back corners), self-adhesive sawtooth hanger, printed placement card, flat mailer.
Display: hangs on the wall (sawtooth hanger centred on the back, 20 mm below the top edge) or leans on a shelf
against the wall like the concept (felt dots on the back corners keep it off the paint and stop it sliding).

Step 0 (cost): engraving is billed by costing.engrave_sqin(): every cluster of engraving closer than 4 mm is one
block billed at its bounding box (capped at 6x its ink). So the layout keeps each year and each word a separate
tight block (column gap 6 mm > 4 mm, line gap 8 mm > 4 mm), Outfit Bold sized so the decade block spans ~78% of
the width (13 mm caps, name 17 mm; a cost guard steps the lines down to 10 mm for text-heavy orders), no rules, borders
or ornaments. See BUILD_NOTES.md for the budget.

Overlap: family-milestone-timeline (05_3D_Models, top level) is a UV-printed acrylic rail + clip-on markers; nothing
of its geometry fits a flat engraved plaque. Reused instead: the award-plaque lettering engine and min_stroke /
min_gap / min_web (imported from award_plaque_common.py, read-only), the Ponoko cost method and lowest_price()
of kit_golden_spike_layout_plaque.py, and the gold-mirror preview pass of kit_key_to_city_display_plaque.py.

World: plaque centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm; the whole assembly
leans back LEAN deg (shelf display) in the render.
"""
import os
import re
import sys
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from award_plaque_common import (BOLDS, CAP_STEP, COND_SX, GAP, LEFT_OPEN, RIGHT_OPEN, SX_FIX,  # noqa: E402
                                 STROKE_TARGET, WORD, min_gap, min_web, norm, polys)
from award_plaque_common import min_stroke as _min_stroke_all  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "century-decade-timeline-plaque"
NAME, NUMBER = "Rose Marie", "100"                                                    # concept text
LINES = ["1927 BORN", "1937 FARM", "1946 NURSE", "1951 WED", "1958 TWINS", "1967 OHIO", "1979 NANA",
         "1989 RETIRED", "2003 ROME", "2027 100"]
# long text: longest accepted name (24, breaks onto two lines) + ten lines with 10-character words full of wide letters
LONG = dict(name="Wilhelmina Montgomery-Wu", number="100",
            lines=["1927 WASHINGTON", "1937 MASSACHUSE", "1946 GRANDMOTHR", "1951 WEDDINGDAY", "1958 MOTHERHOOD",
                   "1967 MANAGEMENT", "1979 WOMENSWEAR", "1989 MEMBERSHIP", "2003 MOUNTWHITE", "2027 MILESTONE"])
PRICE = 129
RESEARCH_PRICE, CEILING = 119.0, 149.0

MB, MN = "walnut_3", "acrylic_gold_3"        # both have costing.py rates (Pololu-route proxy for Ponoko)
tb, tn = T(MB), T(MN)

# ------------------------------------------------------------------ dimensions (mm, board lower-left = 0, 0)
BW, BH, BR = 170.0, 334.0, 12.0
EDGE = 11.0                         # engraving keeps this far inside the board edge
TEXT_W = BW - 2 * EDGE              # 148: hard limit for any line
BLOCK_W = 0.78 * BW                 # 133: the decade block is sized to span ~78% of the width (concept)
CLEAR = 6.0                         # engraving keeps this far from the numeral
LINE_CAP, LINE_MIN = 13.0, 10.0     # decade lines: as big as fits BLOCK_W up to 13 mm, never under 10 mm
PITCH = LINE_CAP + 8.0              # baseline to baseline (8 mm clear between lines: separate billing blocks)
BASE0 = 16.0                        # baseline of the 10th (bottom) line slot
COL_GAP = 6.0                       # year -> word ink gap (> 4 mm: separate billing blocks)
NAME_CAP, NAME_MIN = 17.0, 10.0     # one-line name, up to 17 mm and TEXT_W wide (wider than the block)
NAME2_CAP, NAME2_GAP = 11.0, 5.0    # long names break onto two lines (11 -> 10 mm caps, 5 mm apart)
ZONE_LO = BASE0 + 9 * PITCH + LINE_CAP                   # top of the top decade line slot (218)
NUM_BOT = ZONE_LO + 40.0                                 # numeral bottom edge on the board; the name is centred between
NUM_H, NUM_W = 62.0, 142.0          # numeral height (digits), max width
JOINT_H = 14.0                      # neighbouring digits overlap until their joint is this tall (one piece)
NUM_FONT = "display"                # Fraunces SemiBold (OFL): bracketed serif 1 with a foot, like the concept
HANGER_DROP = 20.0
LEAN = 9.0                          # shelf display: leans back against the wall

MAX_LINES, YEAR_RE = 10, re.compile(r"^(\d{4}) +([A-Z0-9&'.\-]{1,10})$")
NAME_MAX, WORD_MAX = 24, 10
MIN_STROKE, MIN_GAP, MIN_WEB, MIN_TEXT = 2.0, 1.5, 2.0, 6.0

HW_COST = 0.65      # ESTIMATE: glue sachet 0.30, 4 felt dots 0.20, sawtooth hanger 0.15
BOX = 2.80          # ESTIMATE: 380 x 230 flat kraft mailer + stiffener 2.50, printed placement card 0.30
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, 380 x 230 flat mailer + "
          "placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0


# ------------------------------------------------------------------ lettering: award_plaque_common's engine (glyph /
# run copied, not imported, because its FONT is fixed to Outfit SemiBold) on Outfit Bold, the heavy wide capitals
# of the concept. Constants (bolding steps, 1.7 mm track, condensing table) are imported unchanged.
FONT = "clean_heavy"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Outfit-Bold.ttf"))      # OFL, bundled


def glyph_sx(ch, mode):
    if mode == "cond":
        return SX_FIX.get(ch, COND_SX)
    return max(1.0, SX_FIX.get(ch, 1.0))


@lru_cache(maxsize=None)
def glyph(ch, cap, mode):
    sc = cap / G._cap_height(FONT)
    g, adv = G._glyph_geom(FONT, ch)
    sx = glyph_sx(ch, mode)
    if g.is_empty:
        return g, adv * sc * sx
    g = affinity.scale(g, sc * sx, sc, origin=(0, 0))
    for b in BOLDS:
        gb = g.buffer(b, join_style=1) if b else g
        if _min_stroke_all(gb) >= STROKE_TARGET:
            return gb, adv * sc * sx
    raise ValueError(f"glyph {ch!r} stays under {MIN_STROKE} mm strokes at {cap} mm caps")


def run(s, cap, mode, track=GAP):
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
            if not pend and prev[0] in RIGHT_OPEN and ch in LEFT_OPEN:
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


def _steps(cap, cmin):
    out, c = [], cap
    while c >= cmin - 1e-6:
        out.append(round(c, 2))
        c -= CAP_STEP
    return out


def min_stroke(g):
    """award_plaque_common.min_stroke measured word block by word block (each cluster of ink closer than 4 mm).
    Its opening test sums the leftover slivers over the whole geometry, so on a plaque carrying ~20 words the
    tiny residues of every glyph add up and under-read the stroke (1.98 for glyphs that each measure >= 2.03);
    per block it reads the same as on the award plaques. Personalisation hook: the same function."""
    if g is None or g.is_empty:
        return 99.0
    return min(_min_stroke_all(g.intersection(cl)) for cl in polys(g.buffer(2.0)))


# ------------------------------------------------------------------ shapes
def back_shape():
    return G.rrect(BW, BH, BR)


def _closing(g, r):
    return g.buffer(r, quad_segs=12).buffer(-r, quad_segs=12)


@lru_cache(maxsize=None)
def numeral_shape(number=NUMBER):
    """The birthday number as one gold piece: Fraunces SemiBold digits, each overlapping the next until the joint is JOINT_H tall,
    scaled to NUM_H tall (or NUM_W wide if wider). Lower-left at (0, 0)."""
    if not re.fullmatch(r"\d{2,3}", number or ""):
        raise ValueError("number must be 2 or 3 digits")
    digs = []
    for ch in number:
        g, _ = G._glyph_geom(NUM_FONT, ch)
        digs.append(g)
    h = max(d.bounds[3] - min(q.bounds[1] for q in digs) for d in digs)
    sc = NUM_H / h
    out = []
    for g in digs:
        g = affinity.scale(g, sc, sc, origin=(0, 0))
        g = affinity.translate(g, -g.bounds[0], 0.0)
        if out:
            prev = out[-1]
            x1 = prev.bounds[2]

            def joint(dx):
                i = prev.intersection(affinity.translate(g, dx, 0.0))
                return 0.0 if i.is_empty else i.bounds[3] - i.bounds[1]
            lo, hi = x1 - 0.6 * (g.bounds[2] - g.bounds[0]), x1          # lo: deep overlap, hi: just touching
            for _ in range(24):                     # largest shift that still gives a JOINT_H tall glue joint
                m = (lo + hi) / 2
                if joint(m) >= JOINT_H:
                    lo = m
                else:
                    hi = m
            g = affinity.translate(g, lo, 0.0)
        out.append(g)
    n = _closing(unary_union(out), 1.0).buffer(0)
    if n.bounds[2] - n.bounds[0] > NUM_W:
        k = NUM_W / (n.bounds[2] - n.bounds[0])
        n = affinity.scale(n, k, k, origin=(0, 0))
    n = n.simplify(0.02)
    if n.geom_type != "Polygon":
        raise ValueError(f"numeral {number} is not one piece -> NEEDS_REVIEW")
    x0, y0 = n.bounds[:2]
    return affinity.translate(n, -x0, -y0)


def numeral_on_board(number=NUMBER):
    n = numeral_shape(number)
    w = n.bounds[2]
    return affinity.translate(n, (BW - w) / 2, NUM_BOT)


# ------------------------------------------------------------------ text
def parse_lines(lines):
    """['1927 BORN', ...] -> [(year, word)] (empty entries dropped). Raises ValueError -> NEEDS_REVIEW."""
    out = []
    for s in lines or []:
        s = norm(s)
        if not s:
            continue
        m = YEAR_RE.match(s)
        if not m:
            raise ValueError(f"line '{s}' must be a 4-digit year, a space and one word of <= {WORD_MAX} characters")
        out.append((m.group(1), m.group(2)))
    if not 1 <= len(out) <= MAX_LINES:
        raise ValueError(f"give 1 to {MAX_LINES} YEAR WORD lines")
    return out


NAME_SPACE = 0.5                    # name word space x cap (the engine's 0.28 + 1.7 mm reads as ROSEMARIE)


def _name_line(s, cap, mode, cx=0.0, base=0.0):
    """Name line with a wider word space: (geometry centred on cx, width)."""
    geo, x = [], 0.0
    for w in s.split(" "):
        pieces, ww = run(w, cap, mode)
        geo.append(affinity.translate(unary_union([g for _, g, _ in pieces]), x, 0.0))
        x += ww + NAME_SPACE * cap
    width = x - NAME_SPACE * cap
    return affinity.translate(unary_union(geo), cx - width / 2, base), width


def _name_width(s, cap, mode):
    return _name_line(s, cap, mode)[1]


def _fit_name(s):
    """[(text, cap, mode)] for the name: one line at 17 -> 12 mm caps (then condensed to 10), else broken at the most
    balanced space onto two lines at 11 -> 10 mm caps."""
    for c, m in [(c, "wide") for c in _steps(NAME_CAP, 12.0)] + [(c, "cond") for c in _steps(NAME_CAP, NAME_MIN)]:
        if _name_width(s, c, m) <= TEXT_W + 1e-6:
            return [(s, c, m)]
    words = s.split(" ")
    splits = sorted(((" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))),
                    key=lambda ab: abs(_name_width(ab[0], 10.0, "cond") - _name_width(ab[1], 10.0, "cond")))
    for a, b in splits[:1]:
        for c, m in [(c, "wide") for c in _steps(NAME2_CAP, NAME_MIN)] + [(c, "cond") for c in _steps(NAME2_CAP, NAME_MIN)]:
            if max(_name_width(a, c, m), _name_width(b, c, m)) <= TEXT_W + 1e-6:
                return [(a, c, m), (b, c, m)]
    raise ValueError(f"name '{s}' too long for two {TEXT_W:.0f} mm lines at >= {NAME_MIN:g} mm caps -> NEEDS_REVIEW")


def _fit_lines(items, cmax=LINE_CAP):
    """One cap / mode for every decade line (a tidy two-column block): the biggest natural-width cap (13 -> 10 mm) whose
    block fits BLOCK_W (~78% of the plaque), then condensed, then 10 mm up to the full TEXT_W.
    Returns cap, mode, year col width, block w."""
    order = ([(c, "wide", BLOCK_W) for c in _steps(cmax, LINE_MIN)]
             + [(c, "cond", BLOCK_W) for c in _steps(cmax, LINE_MIN)]
             + [(LINE_MIN, "wide", TEXT_W), (LINE_MIN, "cond", TEXT_W)])
    for c, m, lim in order:
        yw = max(line_width(y, c, m) for y, _ in items)
        ww = max(line_width(w, c, m) for _, w in items)
        if yw + COL_GAP + ww <= lim + 1e-6:
            return c, m, yw, yw + COL_GAP + ww
    raise ValueError(f"a decade line is too long for the {TEXT_W:.0f} mm block at {LINE_MIN:g} mm caps "
                     "-> NEEDS_REVIEW")


def _left_line(s, cap, mode, x, base):
    pieces, _ = run(s, cap, mode)
    return affinity.translate(unary_union([g for _, g, _ in pieces]), x, base)


def board_text(name, lines, cmax=LINE_CAP):
    nm = norm(name)
    if not nm:
        raise ValueError("name is required")
    if len(nm) > NAME_MAX:
        raise ValueError(f"name longer than {NAME_MAX} characters")
    items = parse_lines(lines)
    nlines = _fit_name(nm)
    nc, nmode = nlines[0][1], nlines[0][2]
    mid_z = (ZONE_LO + NUM_BOT) / 2
    if len(nlines) == 1:
        geo = [_name_line(nm, nc, nmode, BW / 2, mid_z - nc / 2)[0]]
    else:
        geo = [_name_line(t, nc, nmode, BW / 2, mid_z + NAME2_GAP / 2 - (nc + NAME2_GAP) * i)[0]
               for i, (t, _, _) in enumerate(nlines)]
    c, m, yw, bw = _fit_lines(items, cmax)
    x0 = (BW - bw) / 2
    n = len(items)
    mid = BASE0 + 4.5 * PITCH + (LINE_CAP - c) / 2  # block stays centred in the 10-line slot
    for i, (y, w) in enumerate(items):
        base = mid + ((n - 1) / 2 - i) * PITCH
        geo.append(_left_line(y, c, m, x0, base))
        geo.append(_left_line(w, c, m, x0 + yw + COL_GAP, base))
    caps = dict(name=(nc, nmode), lines=(c, m))
    vals_name_lines = len(nlines)
    return unary_union(geo), caps, dict(name=nm, name_lines=vals_name_lines, lines=[f"{y} {w}" for y, w in items])


# ------------------------------------------------------------------ build
def parts_for(name=NAME, number=NUMBER, lines=None):
    lines = LINES if lines is None else lines
    number = (number or NUMBER).strip()
    board = back_shape()
    num = numeral_on_board(number)
    # cost guard: a text-heavy order (every line long at 13 mm) can bill past the 50% budget; step the decade-line
    # cap down (13 -> 10 mm) until the parts fit it (anything still over goes to NEEDS_REVIEW in build())
    for cmax in _steps(LINE_CAP, LINE_MIN):
        eng, caps, vals = board_text(name, lines, cmax)
        if fab([Part("back", MB, board, engrave=eng), Part("numeral", MN, num)]) <= fab_max() + 1e-9:
            break
    if not board.buffer(-EDGE + 1e-6).contains(eng):
        raise ValueError(f"engraving runs within {EDGE:g} mm of the board edge")
    if num.buffer(CLEAR).intersects(eng):
        raise ValueError("text runs into the numeral")
    if not board.buffer(-8.0).contains(num):
        raise ValueError("numeral runs off the board")
    ms, mg, mw = min_stroke(eng), min_gap(eng), min_web(num)
    mc = min(caps["name"][0], caps["lines"][0])
    if ms < MIN_STROKE:
        raise ValueError(f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm")
    if mg < MIN_GAP:
        raise ValueError(f"engraved gap {mg:.2f} mm < {MIN_GAP} mm")
    if mw < MIN_WEB:
        raise ValueError(f"numeral web {mw:.2f} mm < {MIN_WEB} mm")
    if mc < MIN_TEXT - 1e-6:
        raise ValueError(f"text {mc:.1f} mm < {MIN_TEXT} mm")
    vals["number"] = number
    return board, num, eng, caps, vals, dict(stroke=ms, gap=mg, web=mw, text=mc)


def build(name=NAME, number=NUMBER, lines=None):
    """Personalised parts (back, numeral) + components + info. Raises ValueError -> NEEDS_REVIEW."""
    board, num, eng, caps, vals, meas = parts_for(name, number, lines)
    x0 = -BW / 2
    nx0, nz0 = num.bounds[:2]
    parts = [
        Part("back", MB, board, engrave=eng, poses=[upright(x0, 0.0, 0.0)],
             note=f"Walnut 3.2 back, {BW:.0f} x {BH:.0f}, R{BR:.0f} corners: name and the YEAR WORD decade lines "
                  f"engraved (per order)."),
        Part("numeral", MN, affinity.translate(num, -nx0, -nz0), poses=[upright(x0 + nx0, -tb, nz0)],
             note=f"Gold mirror acrylic 3: the number {vals['number']} as one piece, "
                  f"{num.bounds[2] - nx0:.0f} x {num.bounds[3] - nz0:.0f} mm (per order). Glue on centred, its "
                  f"bottom {NUM_BOT:.0f} mm above the board's bottom edge (placement card)."),
    ]
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                       [Pose((-20.0, 0.0, BH - HANGER_DROP - 8.0))],
                       note="included: self-adhesive sawtooth hanger (wall)")]
    comps += [Component(f"felt_dot_{i}", "cyl", (5.0, 1.5), "rubber",
                        [Pose((x, 0.0, z), (-90.0, 0.0, 0.0))], note="included: felt bumper dot")
              for i, (x, z) in enumerate([(-BW / 2 + 15, 15), (BW / 2 - 15, 15), (-BW / 2 + 15, BH - 15),
                                          (BW / 2 - 15, BH - 15)])]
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
    for p in range(40, 250):
        c, _ = unit_cost(parts, n, p)
        if (p - c) / p >= 0.5:
            return p
    return None


NOTES = """Niche list: 100th birthdays (build_priority_70 row 18, BUILD-AT-PRICE, TEXT-HEAVY; research retail ${research:.0f} failed the pre-screen at 46.7% on an estimated $63.73 unit cost; ceiling ${ceil:.0f}). Price ${price} (the bottom of the $129-$149 band).

**Design.** A tall walnut 3.2 back ({bw:.0f} x {bh:.0f} mm, R{br:.0f}) carries a raised gold mirror acrylic numeral at the top ({nw:.0f} x {nh:.0f} mm, Fraunces SemiBold digits overlapped into one piece with {over:.0f} mm tall joints: a bracketed serif 1 with a foot, round 0s, as the concept). Engraved under it in heavy Outfit Bold capitals (award-plaque engine, per-glyph bolding to >= 2 mm strokes): the name ({ncap}; a name too long for one line at 10 mm breaks at its most balanced space onto two lines, 11 -> 10 mm caps) and up to ten decade lines ({lcap}; sized to span ~78% of the width, 13 mm max, condensed / shrunk to 10 mm for long words or by the cost guard), years in a left column and one word each in a second column {gap:.0f} mm to the right, the block centred, {pitch} mm pitch. Fewer lines stay centred in the ten-line slot.

**Engraving cost layout.** costing.engrave_sqin() bills each cluster of ink closer than 4 mm at its bounding box (cap 6x ink). Each year and each word is its own tight block (column gap {gap:.0f} mm, {lclear:.1f} mm clear between lines), no rules, borders or ornaments: the billed area is just the sum of the word boxes.

**Display.** Wall: self-adhesive sawtooth hanger centred on the back, {hd:.0f} mm below the top edge; 2 felt dots on the lower back corners keep it straight and off the paint. Shelf (the concept): lean it against the wall, felt dots on all four back corners. Indoor use.

**Vendor.** Ponoko only, one order (walnut back + gold mirror numeral), vendors {{"*": "Ponoko"}}. Costed at costing.py's Pololu-route rates as the Ponoko proxy (walnut_3 $8/sq ft, acrylic_gold_3 $9/sq ft, $0.15/in cut, $1/sq in engraving).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> name, number, up to ten YEAR WORD lines -> `personalize.py --csv` writes the back and numeral files and the packing slip | Store automation | Anything that fails the format / fit / stroke / gap / web / cost checks goes to NEEDS_REVIEW.csv |
| Cut + engrave walnut back, cut the gold mirror numeral | Ponoko (one order) | Finished off the laser |
| Glue sachet, felt dots, sawtooth hanger, mailer, placement card | Hardware supplier, drop-shipped | Stock items; the card is generic (numeral zone + hanger position) |
| Glue the numeral on, stick felt dots / hanger | Customer (~5 min + 1 h glue) | |
| Andrew touch | None in the routine flow | |
"""


@product
def century_decade_timeline_plaque():
    parts, comps, info = build()
    back, num = parts
    assert info["stroke"] >= MIN_STROKE and info["gap"] >= MIN_GAP and info["web"] >= MIN_WEB
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG)
    cl10, vl = unit_cost(lp, 10)
    vals, caps = info["vals"], info["caps"]
    nw, nh = num.shape.bounds[2], num.shape.bounds[3]
    prod = Product(
        SLUG, "Century Decade Timeline Plaque", PRICE, "milestone",
        f"100th birthday timeline plaque, {BW:.0f} x {BH:.0f} x {tb + tn:.1f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): tall rounded walnut back with a raised gold mirror acrylic \"{vals['number']}\" at "
        f"the top, \"{vals['name']}\" and ten engraved decade lines (year + one word) below. Hangs on the wall or "
        f"leans on a shelf.",
        parts, components=comps, camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (back corners)",
                  "Self-adhesive sawtooth hanger (wall display)",
                  "Printed placement card (generic): numeral zone and hanger position, full size"],
        assembly=[
            "Peel the protective film off the back of the gold numeral only (keep the front film on until the end).",
            "Lay the walnut back face up and the placement card on it, top edges together. Spread a thin film of "
            "glue on the back of the numeral, 3 mm in from its edges, and press it on centred left to right, its "
            f"bottom on the card line ({NUM_BOT:.0f} mm above the bottom edge, just above the name). Put a book on "
            "it for 1 hour, then peel the front film off the gold.",
            f"Wall: stick the sawtooth hanger centred on the back, {HANGER_DROP:.0f} mm below the top edge, and two "
            "felt dots on the lower back corners. Shelf: felt dots on all four back corners and lean it against "
            "the wall. Indoor use only.",
        ],
        sample_text=f"{vals['number']} / {vals['name']} / " + " / ".join(vals["lines"]),
        personalization=f"Name (up to {NAME_MAX} characters), number (100 default; any 2-3 digit birthday, cut in "
                        f"gold), up to {MAX_LINES} decade lines, each a 4-digit year + one word of up to "
                        f"{WORD_MAX} characters. Heavy capitals: name 17 mm (shrinking / condensing to 10 mm, then "
                        f"two lines), lines 13 mm (down to 10 mm for long words).",
    )
    prod._hw_cost = HW_COST
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    eng_l = sum(r["eng_sqin"] for r in cost_rows(lp))

    def cs(k, cc=caps):
        return f"{cc[k][0]:g} mm {cc[k][1]}"
    tab = "\n".join(f"| {r['part']} | {r['qty']} | {r['material']} | ${r['mat']:.2f} | {r['cut_in']:.0f} in "
                    f"${r['cut']:.2f} | {r['eng_sqin']:.2f} sq in ${r['eng']:.2f} |" for r in rows)
    prod.process_notes = (
        NOTES.format(research=RESEARCH_PRICE, ceil=CEILING, price=PRICE, bw=BW, bh=BH, br=BR, nw=nw, nh=nh,
                     over=JOINT_H, ncap=cs("name"), lcap=cs("lines"), gap=COL_GAP, pitch=PITCH,
                     lclear=PITCH - LINE_CAP, hd=HANGER_DROP)
        + "\n## Parts cost (default)\n\n| Part | Qty | Material | Material | Cut | Engrave |\n|---|---|---|---|---|---|\n"
        + tab
        + f"\n\n## Cost (costing.py rates x quantity, Ponoko + $50 floor)\n\nDefault ({vals['name']}, ten lines): "
          f"fab ${v:.2f}, unit batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; single unit "
          f"${c1:.2f} ({(PRICE - c1) / PRICE * 100:.1f}%). Long ({linfo['vals']['name']} "
          f"({cs('name', linfo['caps'])}), ten lines with 10-character words ({cs('lines', linfo['caps'])})): fab "
          f"${vl:.2f}, unit ${cl10:.2f}, margin **{(PRICE - cl10) / PRICE * 100:.1f}%**. Floor at batch 10: "
          f"${v * 10:.0f} / ${vl * 10:.0f} of parts per order vs $50 (not binding). Engraved {eng:.2f} sq in "
          f"billed (long {eng_l:.2f}). Lowest clearing price: ${lowest_price(parts)} default, "
          f"${lowest_price(lp)} long. EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod


if __name__ == "__main__":
    n = numeral_shape()
    print("numeral", [round(x, 1) for x in n.bounds], "web", round(min_web(n), 2), "holes",
          len(n.interiors), "cut mm", round(n.boundary.length))
    print("fab_max", round(fab_max(), 2), "zone", ZONE_LO, "num bot", NUM_BOT)
    for case in (dict(), LONG, dict(name="Jo Li", number="95", lines=LINES[:6]), dict(name="Margaret Anderson", number="105"), dict(name="Rose Marie", lines=["1989 RETIRED"] * 10)):
        p, _, info = build(**case)
        c10, v = unit_cost(p, 10)
        print(case.get("name", "default"), {k: round(x, 2) for k, x in info.items()
                                            if k in ("stroke", "gap", "web", "text")}, info["caps"])
        for r in cost_rows(p):
            print("   ", r["part"], r["qty"], f"mat {r['mat']:.2f} cut {r['cut_in']:.1f} in ${r['cut']:.2f} eng "
                  f"{r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
        print(f"   fab ${v:.2f}  unit10 ${c10:.2f}  margin {(PRICE - c10) / PRICE * 100:.1f}%  floor binding: "
              f"{v * 10 < PONOKO_MIN}  lowest price {lowest_price(p)}")
