"""Niche kit (2026-12, competitive swimmers: club banquets / end of season / holidays): swim best-times board.

Concept: 09_Ideabook/image_queue/out/concept/swim-best-times-board/main.png: a landscape birch board (about
400 x 250 mm) with a raised walnut wave layer along the top (one breaking curl at the left, a long rolling wave to
the right), a big bold engraved swimmer name "SOPHIE LANE", then event rows "50 FREE 26.41" / "100 FLY 1:02.88"
(event left-aligned, time right-aligned) separated by engraved rule lines. Leans on a shelf.

Distinct from swim-waves (an acrylic trophy on a base): here the product is a flat wooden personal-records board.

Parts (2 laser parts, 2 materials, 1 vendor: Ponoko, one order):
  board  birch 3, BW x BH(rows) mm, R8 corners. Name, a rule under it, 2-4 event/time rows with a rule between
         rows engraved.                                                                              (Ponoko)
  wave   walnut 3.2, BW x ~40 mm wave strip: rolling bottom edge, one crescent breaking curl, ends flush with
         the board's side edges. Glued on by the customer.                                           (Ponoko)
Bought: glue sachet, 4 felt dots, sawtooth hanger. Nothing is assembled by us.

Step 0 simplifications (BUILD_NOTES): board 220 x 136 (2 rows) instead of ~400 x 250; one walnut wave piece
(the concept's top ribbon with the curl) instead of the two-ribbon wave layer; name 15 mm caps (shrinks to 10.5,
then two 11 mm lines for long names), rows a fixed 10.5 mm (the smallest size where 4, 6, 8, 9, 0 and A/R/E stay
>= 1.5 mm open with >= 2 mm strokes); no rule under the last row. Price $62 (2 rows) + $13 per extra row (3 or 4
rows; the board grows 24.7 mm per row).

World: board centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402
from trace_art import art  # noqa: E402

SLUG = "swim-best-times-board"
NAME = "SOPHIE LANE"
ROWS = (("50 FREE", "26.41"), ("100 FLY", "1:02.88"))     # concept text

MB, MW = "birch_3", "walnut_3"
tb, tw = T(MB), T(MW)
FONT = "clean_bold"             # Outfit SemiBold (OFL): round heavy grotesque like the concept

# ------------------------------------------------------------------ dimensions (mm)
BW = 220.0                      # concept ~400 x 250; 0.55 scale for the Step 0 budget
BR = 8.0
M = 14.0                        # side margin: event text starts / time text ends / rules end here
BOT = 16.0                      # board bottom edge to the last row's baseline
ROW_CAP = 10.5                  # fixed: under 10.5 the 4 / 6 / 8 / 9 / 0 counters close below 1.5 mm
RULE_W = 2.2                    # engraved rule line height (>= 2 mm stroke rule)
RULE_GAP = 6.0                  # text <-> rule clear gap (> 4 mm keeps them separate billed blocks)
ROW_PITCH = ROW_CAP + 2 * RULE_GAP + RULE_W     # 24.7 mm baseline to baseline
NAME_CAP, NAME_MIN = 15.0, 10.5 # name: design cap, smallest after shrinking to fit NAME_W
NAME_W = 180.0                  # one-line name box (concept name spans ~80 % of the board)
NAME2_CAP = 11.0                # long names: two lines at <= 11 mm (the board grows by one line)
NAME_LINE_GAP = 3.0
NAME_HEAVY = 0.19               # name stroke target as a fraction of cap (concept: heavy display weight)
NAME_RULE_GAP = 6.0             # rule top -> name baseline
WAVE_GAP = 8.0                  # name cap top -> lowest point of the wave strip
EVENT_W, TIME_W = 104.0, 70.0   # row boxes (event left, time right)
ROW_SUM_W = 162.0               # event + time text together (bounds the billed engraving per row)
MIN_ROWS, MAX_ROWS = 2, 4
TRACK = 1.6                     # letter spacing: keeps the gaps between letters >= 1.5 mm after emboldening
MIN_STROKE, MIN_GAP = 2.0, 1.5
BOLDS = tuple(i * 0.02 for i in range(0, 40))

# wave strip (strip-local: x 0..BW, y up from the strip's lowest point)
ART = "swim-best-times-board/wave"
WAVE_TOP = 3.0                  # board top edge -> highest point of the strip (concept ~2 mm at this scale)
WAVE_SMOOTH = 1.05              # opening / closing radius: every web and tip >= 2.1 mm

PRICE = 62                      # 2 rows (ceiling $62.50)
ROW_STEP = 13                   # + per extra row (3 rows $75, 4 rows $88)
# EXTRAS (ESTIMATES): wood-glue sachet 0.30, 4 felt dots 0.20, sawtooth hanger 0.15, flat kraft mailer
# ~290 x 200 with stiffener + printed card 2.00
HW_COST = 0.65
BOX = 2.00
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, 290 x 200 flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0               # Ponoko per-order floor


def board_h(n, name_h=None):
    """Board height for n rows; name_h = height of the name block (NAME_CAP, or two lines + gap)."""
    name_h = NAME_CAP if name_h is None else name_h
    return BOT + (n - 1) * ROW_PITCH + ROW_CAP + RULE_GAP + RULE_W + NAME_RULE_GAP + name_h + WAVE_GAP \
        + WAVE_H + WAVE_TOP


# ------------------------------------------------------------------ measuring (drive-safe-keychain method)
def min_stroke(g, lo=0.5, hi=4.0):
    """Thinnest engraved stroke (mm): widest morphological opening that wipes out no stroke (a 2.0 mm bar
    reads 2.0). Same as kit_drive_safe_keychain."""
    if g is None or g.is_empty:
        return 99.0
    for _ in range(25):
        w = (lo + hi) / 2
        o = g.buffer(-w / 2, quad_segs=16).buffer(w / 2, quad_segs=16)
        if g.difference(o).buffer(-0.35).area < 0.3:
            lo = w
        else:
            hi = w
    return lo


def _gap_fails(g, d, band=2.5):
    """True if some unengraved gap in g is narrower than d: a counter a d-wide disc cannot enter, or a slot /
    aperture an opening of width d removes as a band longer than `band` mm (acute corner wedges not counted)."""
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
    """Narrowest unengraved gap (mm): counters / slots inside each glyph (binary search on _gap_fails) and the
    clear distance between separate glyphs, rules and lines. Same as kit_drive_safe_keychain.min_gap()."""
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


def min_web(piece):
    """Narrowest material web / tip of a cut piece."""
    return min_stroke(piece, 0.5, 10.0)


# ------------------------------------------------------------------ text
def _w(s, cap):
    return G.text_width(s, FONT, cap) + TRACK * max(len(s) - 1, 0)


def _bold(s, cap, x, y, align, heavy=0.0):
    """One line, baseline y, emboldened just enough for >= 2 mm strokes; raises if any inner gap < 1.5 mm.
    heavy > 0 (the name): keep emboldening toward heavy * cap strokes (the concept's heavy name) while every
    inner gap stays >= MIN_GAP + 0.3 mm. Billing is by block, so the heavier weight costs nothing."""
    g0 = G.text(s, FONT, cap, x=x, y=y, align=align, tracking=TRACK)
    for i, b in enumerate(BOLDS):
        g = g0.buffer(b, join_style=1) if b else g0
        if min_stroke(g) >= MIN_STROKE + 0.02:      # 0.02 mm margin over the rule
            if min_gap(g) < MIN_GAP:
                raise ValueError(f"'{s}': inner gaps close up under {MIN_GAP} mm at {cap:.1f} mm caps")
            for b2 in BOLDS[i + 1:]:
                if min_stroke(g) >= heavy * cap:
                    break
                g2 = g0.buffer(b2, join_style=1)
                if min_gap(g2) < MIN_GAP + 0.3:
                    break
                g = g2
            return g
    raise ValueError(f"'{s}': strokes stay under {MIN_STROKE} mm")


TIME_RE = re.compile(r"\d{1,2}(:[0-5]\d)?\.\d{2}")
EVENT_RE = re.compile(r"[0-9]{2,4}( [A-Z]{1,6}){1,2}")


def clean_rows(*vals):
    """(event1, time1, event2, time2, ...) -> [(EVENT, TIME), ...]; blank pairs dropped; 2-4 rows."""
    rows = []
    for i in range(0, len(vals), 2):
        e = (vals[i] or "").strip().upper()
        t = (vals[i + 1] if i + 1 < len(vals) else "") or ""
        t = t.strip()
        if not e and not t:
            continue
        if not e or not t:
            raise ValueError(f"row {i // 2 + 1}: event and time are both needed")
        if not EVENT_RE.fullmatch(e):
            raise ValueError(f"event '{e}' should look like 50 FREE / 100 FLY / 200 IM")
        if not TIME_RE.fullmatch(t):
            raise ValueError(f"time '{t}' should look like 26.41 / 1:02.88 / 16:02.88")
        rows.append((e, t))
    if not MIN_ROWS <= len(rows) <= MAX_ROWS:
        raise ValueError(f"{len(rows)} rows: the board takes {MIN_ROWS}-{MAX_ROWS} event rows")
    return rows


def name_lines(nm):
    """[(text, cap)]: one line at NAME_CAP shrinking to NAME_MIN; else two lines split at the space nearest the
    middle, each at the same cap (<= NAME2_CAP, >= NAME_MIN)."""
    cap = NAME_CAP * min(1.0, NAME_W / _w(nm, NAME_CAP))
    if cap >= NAME_MIN - 1e-6:
        return [(nm, cap)]
    sp = [i for i, ch in enumerate(nm) if ch == " "]
    if not sp:
        raise ValueError(f"name '{nm}' too long for one line and has no space to split at")
    i = min(sp, key=lambda j: abs(_w(nm[:j], NAME2_CAP) - _w(nm[j + 1:], NAME2_CAP)))
    l1, l2 = nm[:i].strip(), nm[i + 1:].strip()
    cap = min(NAME2_CAP * min(1.0, NAME_W / _w(l, NAME2_CAP)) for l in (l1, l2))
    if cap < NAME_MIN - 1e-6:
        raise ValueError(f"name '{nm}' too long: two lines would need {cap:.1f} mm letters (< {NAME_MIN} mm)")
    return [(l1, cap), (l2, cap)]


def name_block_h(lines):
    return lines[0][1] if len(lines) == 1 else 2 * lines[0][1] + NAME_LINE_GAP


def text_geom(name, rows):
    """Engraving in board coords (origin lower-left). Returns (geom, name caps, board height)."""
    n = len(rows)
    nm = " ".join((name or "").strip().upper().split())
    if not nm:
        raise ValueError("swimmer name is required")
    lines = name_lines(nm)
    out = []
    for k, (e, t) in enumerate(rows):
        y = BOT + (n - 1 - k) * ROW_PITCH
        we, wt = _w(e, ROW_CAP), _w(t, ROW_CAP)
        if we > EVENT_W:
            raise ValueError(f"event '{e}' wider than {EVENT_W:.0f} mm at {ROW_CAP} mm caps")
        if wt > TIME_W:
            raise ValueError(f"time '{t}' wider than {TIME_W:.0f} mm at {ROW_CAP} mm caps")
        if we + wt > ROW_SUM_W:
            raise ValueError(f"row '{e}  {t}' too long ({we + wt:.0f} > {ROW_SUM_W:.0f} mm of text)")
        out += [_bold(e, ROW_CAP, M, y, "left"), _bold(t, ROW_CAP, BW - M, y, "right")]
        if k > 0:       # rule between this row and the one above
            ry = y + ROW_CAP + RULE_GAP
            out.append(G.rect(BW - 2 * M, RULE_W, M, ry))
    ry = BOT + (n - 1) * ROW_PITCH + ROW_CAP + RULE_GAP            # rule under the name
    out.append(G.rect(BW - 2 * M, RULE_W, M, ry))
    ny = ry + RULE_W + NAME_RULE_GAP
    for txt, cap in reversed(lines):                                # bottom line first
        out.append(_bold(txt, cap, M, ny, "left", heavy=NAME_HEAVY))
        ny += cap + NAME_LINE_GAP
    return unary_union(out), tuple(c for _, c in lines), board_h(n, name_block_h(lines))


# ------------------------------------------------------------------ wave strip (traced from the concept)
def _smooth(p, step=0.3, win=3.0):
    """Moving-average the traced outline along its length: removes the threshold wobble without moving the shape."""
    ring = p.exterior
    n = int(ring.length / step)
    pts = [ring.interpolate(i * ring.length / n).coords[0] for i in range(n)]
    h = int(win / step) // 2
    out = []
    for i in range(n):
        wp = [pts[(i + j) % n] for j in range(-h, h + 1)]
        out.append((sum(q[0] for q in wp) / len(wp), sum(q[1] for q in wp) / len(wp)))
    return Polygon(out).buffer(0)


def wave_shape():
    """Walnut wave in strip-local coords (x 0..BW, lowest point y = 0): the concept's top walnut ribbon (rolling
    band + breaking curl + long second wave), perspective-corrected to a 400 x 250 frame, colour-thresholded and
    traced with potrace (art/swim-best-times-board/wave.json). The concept's separate lower ribbon is left out.
    Smoothed, closed and opened so every web and tip is >= 2.1 mm; square ends flush with the board edges."""
    g = art(ART, width=BW, cx=BW / 2, cy=0.0, simplify=0.1)
    s = max(G.polys(g), key=lambda q: q.area)
    s = _smooth(Polygon(s.exterior))
    r = WAVE_SMOOTH
    s = s.buffer(r, join_style=1).buffer(-r, join_style=1)                 # close: no pinches
    s = s.buffer(-r, join_style=1).buffer(r, join_style=1)                 # open: webs / tips >= 2r
    x0, y0, x1, y1 = s.bounds
    s = affinity.scale(s, BW / (x1 - x0) * 1.02, 1.0, origin=((x0 + x1) / 2, 0))   # ends past the edges ...
    s = s.intersection(G.rect(BW, 400, 0, -200))                            # ... trimmed square and flush
    s = max(G.polys(s), key=lambda q: q.area).simplify(0.05)
    x0, y0, x1, y1 = s.bounds
    return affinity.translate(s, -x0, -y0)


WAVE_H = None


def _wave_h():
    global WAVE_H
    if WAVE_H is None:
        WAVE_H = wave_shape().bounds[3]
    return WAVE_H


_wave_h()


def board_shape(h):
    return G.rrect(BW, h, BR)


# ------------------------------------------------------------------ assembly
LEAN = 10.0


def build(name=NAME, event1=ROWS[0][0], time1=ROWS[0][1], event2=ROWS[1][0], time2=ROWS[1][1],
          event3="", time3="", event4="", time4=""):
    rows = clean_rows(event1, time1, event2, time2, event3, time3, event4, time4)
    eng, cap, h = text_geom(name, rows)
    board = board_shape(h)
    wave = wave_shape()
    wy = h - WAVE_TOP - WAVE_H                    # strip bottom on the board
    wave_on_board = affinity.translate(wave, 0, wy)
    if not board.buffer(-6.0).contains(eng):
        raise ValueError("engraving runs within 6 mm of the board edge")
    if wave_on_board.buffer(5.0).intersects(eng):
        raise ValueError("text runs under the wave")
    x0 = -BW / 2
    parts = [
        Part("board", MB, board, engrave=eng, poses=[upright(x0, 0.0, 0.0)],
             note=f"Birch 3 board {BW:.0f} x {h:.1f}: name, rules and {len(rows)} event/time rows engraved."),
        Part("wave", MW, wave, poses=[upright(x0, -tb, wy)],
             note="Walnut 3.2 wave strip. Glue along the top of the board, ends flush with the side edges."),
    ]
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                       [Pose((-20.0, 0.0, h - 22.0))], note="included: self-adhesive sawtooth hanger")]
    return parts, comps, cap, h


# ------------------------------------------------------------------ cost (costing.py method, Ponoko + floor)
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


def unit_cost(parts, n, price, box_=BOX, hw=HW_COST):
    """Unit cost for an order of n kits, everything on one Ponoko order ($50 floor per order)."""
    v = sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))
    fab = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab + hw + box_ + fee, v


def price_for(nrows):
    return PRICE + ROW_STEP * (nrows - MIN_ROWS)


LONG = dict(name="ALEXANDRA MONTGOMERY", event1="50 FREE", time1="26.41", event2="1650 FREE", time2="16:02.88")
FULL = dict(name="MADISON COLE", event1="200 BREAST", time1="2:48.88", event2="1650 FREE",
            time2="18:08.88")     # name box ~full at the design cap, both rows at the row-width limit


@product
def swim_best_times_board():
    parts, comps, cap, h = build()
    board, wave = parts
    ms, mg, mw = min_stroke(board.engrave), min_gap(board.engrave), min_web(wave.shape)
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    assert mg >= MIN_GAP, f"inner gap {mg:.2f} mm < {MIN_GAP} mm"
    assert mw >= 2.0, f"wave web {mw:.2f} mm < 2 mm"
    wh = wave.shape.bounds[3]
    prod = Product(
        SLUG, "Swim Best Times Board", PRICE, "sports",
        f"Swimmer's best-times board, {BW:.0f} x {h:.0f} x {tb + tw:.1f} mm ({BW / 25.4:.1f} x {h / 25.4:.1f} in): "
        f"birch board with a raised walnut breaking-wave strip along the top, \"{NAME}\" engraved in bold, "
        f"then \"{ROWS[0][0]}  {ROWS[0][1]}\" / \"{ROWS[1][0]}  {ROWS[1][1]}\" rows (event left, time right) "
        f"between engraved rule lines. Leans on a shelf; sawtooth hanger included for the wall.",
        parts, components=comps, camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (back bottom corners for shelf display)",
                  "Self-adhesive sawtooth hanger (optional wall display)"],
        assembly=[
            "Lay the birch board face up. Dry-fit the walnut wave strip along the top: its two square ends "
            f"flush with the board's left and right edges, its highest point {WAVE_TOP:.0f} mm below the top "
            "edge (the curl on the left, opening to the right).",
            "Spread a thin layer of glue on the back of the strip, 3 mm clear of the edges and the curl, press "
            "it in place and wipe off any squeeze-out with a damp cloth. Put a book on top for 1 hour.",
            "Shelf: stick two felt dots on the back bottom corners and lean the board against the wall at about "
            "10 degrees. Wall: stick the sawtooth hanger centred on the back, 22 mm below the top edge, and hang "
            "it on one nail or a picture hook. Indoor use only.",
        ],
        sample_text=f"{NAME} / {ROWS[0][0]} {ROWS[0][1]} / {ROWS[1][0]} {ROWS[1][1]}",
        personalization=(
            f"Swimmer's name (one line, up to {NAME_W:.0f} mm: {NAME_CAP:.0f} mm letters, shrinking to "
            f"{NAME_MIN} mm, about 20 characters) and 2-4 event rows: event (distance + stroke, e.g. 50 FREE, "
            f"100 FLY, 200 IM, 200 BREAST, up to {EVENT_W:.0f} mm) and best time (26.41 / 1:02.88 / 16:02.88). "
            f"Rows are a fixed {ROW_CAP} mm (bold 2 mm strokes keep 8 / 0 / 6 / 9 and the colon open). "
            f"2 rows ${PRICE}; each extra row +${ROW_STEP} (board grows {ROW_PITCH:.1f} mm)."),
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(parts, 10, PRICE)
    c1, _ = unit_cost(parts, 1, PRICE)
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    lines = [f"Niche list: competitive-swimmer keepsakes (build_priority_43 rank 18, market $30-70). "
             f"Price ${PRICE} for 2 rows, +${ROW_STEP} per extra row, estimates.\n",
             f"Birch 3 board {BW:.0f} x {h:.1f} mm; name {cap[0]:.1f} mm caps, rows {ROW_CAP} mm (Outfit SemiBold, "
             f"OFL); walnut 3.2 wave strip {BW:.0f} x {wh:.0f} mm. Narrowest engraved stroke {ms:.2f} mm, "
             f"narrowest inner gap {mg:.2f} mm, narrowest wave web {mw:.2f} mm. Billed engraving {eng:.2f} sq in.\n",
             "## Cost (costing.py rates, Ponoko only + $50 floor)\n",
             f"Default: fab ${v:.2f}; batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; "
             f"single ${c1:.2f}."]
    for label, kw in (("Long", LONG), ("Full boxes", FULL)):
        lp = build(**kw)[0]
        cl, vl = unit_cost(lp, 10, PRICE)
        lines.append(f"{label} ({kw}): fab ${vl:.2f}, batch 10 ${cl:.2f}, {(PRICE - cl) / PRICE * 100:.1f}%.")
    for n in (3, 4):
        kw = dict(LONG)
        kw.update(event3="200 BREAST", time3="2:48.88")
        if n == 4:
            kw.update(event4="400 IM", time4="5:08.88")
        lp = build(**kw)[0]
        pr = price_for(n)
        cl, vl = unit_cost(lp, 10, pr)
        lines.append(f"{n} rows (long name) at ${pr}: fab ${vl:.2f}, batch 10 ${cl:.2f}, "
                     f"{(pr - cl) / pr * 100:.1f}%.")
    lines.append(f"EXTRAS = {EXTRAS}.")
    prod.process_notes = "\n".join(lines) + "\n"
    return prod
