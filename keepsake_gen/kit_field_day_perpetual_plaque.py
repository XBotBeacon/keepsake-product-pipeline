"""Niche kit (2026-12, amateur radio clubs: ARRL Field Day in June): field day perpetual plaque.
MODEL_QUEUE row 72; niche_batches/build_priority_61.csv rank 1 (BUILD at $94 with ALL CAPS text).

Concept: 09_Ideabook/image_queue/out/concept/field-day-perpetual-plaque/main.png: a birch perpetual award board
(about 230 x 290 mm) with an arched walnut header engraved "FIELD DAY" / "Valley Amateur Radio Club", a gold
mirror acrylic lattice antenna tower (Yagi beam on top) down the left side and a column of 10 plate positions
on the right: the first is a pinned walnut plate "2027 - 3A - 2,140 pts", the other 9 are engraved outlines
with two pin holes each. Leans on a shelf.

Accepted change (planning): all text in capitals ("VALLEY AMATEUR RADIO CLUB", "2027 - 3A - 2,140 PTS").

Parts (4 laser parts, 3 materials, 1 vendor: Ponoko, one order):
  back    birch 3, 230 x ~270 mm, R6 corners. 9 empty positions marked by engraved corner brackets + 2 pin
          dots each (the dots are also the pilot marks for the add-on plates' pins).          (Ponoko)
  header  walnut 3.2, 230 wide, shouldered arch top. Event title + club name engraved.         (Ponoko)
  tower   gold mirror acrylic 3, lattice tower (4 X-braced panels), mast and a 4-element Yagi.  (Ponoko)
  plate   walnut 3.2, the first year plate, 2 x 1.3 mm pin holes, year line engraved.          (Ponoko)
Bought: 2 brass escutcheon pins per plate, glue sachet, VHB squares for the tower, felt dots, sawtooth hanger.

Recurring add-on: `field-day-year-plate` (one walnut year plate, engraved, with 2 pins) is a second product in
this module, sold single / 3-pack / 5-pack; it rides the regular batched Ponoko order (see BUILD_NOTES).

World: back centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "field-day-perpetual-plaque"
PLATE_SLUG = "field-day-year-plate"
EVENT = "FIELD DAY"
CLUB = "VALLEY AMATEUR RADIO CLUB"
LINE = "2027 - 3A - 2,140 PTS"

MB, MW, MG = "birch_3", "walnut_3", "acrylic_gold_3"
tb, tw, tg = T(MB), T(MW), T(MG)
FONT = "clean_heavy"            # Outfit Bold (OFL; static wght 700 instance of the bundled Outfit-VF)
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Outfit-Bold.ttf"))

# ------------------------------------------------------------------ dimensions (mm)
W = 250.0                       # back width (concept ~230; the 10.5 mm plate line needs a 172 mm plate)
BR = 6.0                        # back corner radius
M = 8.0                         # outer margins
N_POS = 10                      # plate positions (1 fitted + 9 engraved)
PH, PITCH = 17.0, 21.5          # plate height, position pitch
PW = 172.0                      # plate width
PX0 = W - M - PW                # plate column left edge (70)
BOT = 10.0                      # back bottom edge -> lowest position
HDR_GAP = 7.0                   # top position -> header bottom
PIN_IN = 5.0                    # pin centre from plate end
PIN_D = 1.3                     # pin hole in the plate (#18 escutcheon pin = 1.2 mm)
DOT_D = 2.1                     # engraved pin dot on the back (>= 2 mm)
BRK_L = BRK_V = 8.0             # corner L-bracket legs (>= 8 mm), 2.2 mm stroke
STROKE = 2.2                    # bracket stroke (>= 2 mm with margin)

# header
HR1 = 50.0                      # rectangle part height (1 club line); +CLUB2_STEP with 2 lines
RISE = 16.0                     # arch rise above the shoulders
SH = 12.0                       # shoulder inset each side
EV_CAP, EV_MIN, EV_W = 19.0, 13.0, 212.0
EV_CAP2 = 16.0                  # event title over a two-line club name (keeps the header and the engraving down)
CLUB_CAP, CLUB_MIN, CLUB_W = 10.5, 10.0, 222.0
CLUB2_GAP = 4.5
CLUB_BASE = 9.0                 # header bottom -> lowest club baseline
EV_GAP = 6.5                    # club cap top -> event baseline
PLATE_CAP = 10.5                # fixed: 4 / 6 / 8 / 9 / 0 stay >= 1.5 mm open with 2 mm strokes
PLATE_TXT_W = PW - 2 * (PIN_IN + 2.0)     # 158 mm between the pin zones
LETTER_GAP = 1.6                # clear gap between glyphs (rule >= 1.5)
WORD_GAP = 4.2                  # word space (box to box) at 10.5 mm caps, scales with cap
PLATE_WORD_GAP = 3.2            # plate lines: tighter spaces around the " - " separators
MIN_STROKE, MIN_GAP = 2.0, 1.5
BOLDS = tuple(i * 0.02 for i in range(0, 45))
EV_HEAVY = 0.17                 # event title stroke target (concept: heavy display weight)

# tower (tower-local: x 0.. , y 0 = feet bottom)
TOW_X = M                       # left edge of the tower's base on the back
TOW_WB, TOW_WT = 54.0, 16.0     # lattice width at base / top
TOW_PANELS = 4
LEG, GIRT, BRACE = 4.0, 3.2, 3.0          # members: >= 3 mm (mirror acrylic), every web >= 2 mm
MAST_H, BOOM_L, BOOM_ANG, N_EL = 24.0, 60.0, 12.0, 4

PRICE = 119                     # planning said $94; at the legibility rules the parts cost ~$47 (see BUILD_NOTES)
HW_COST = 1.00   # ESTIMATE: glue sachet 0.30, 4 VHB squares 0.25, 2 escutcheon pins 0.10, 4 felt dots 0.20,
                 # sawtooth hanger 0.15
BOX = 2.50       # ESTIMATE: flat kraft mailer ~340 x 340 with stiffener + printed card / placement guide
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 VHB squares, 2 brass escutcheon pins, 4 felt dots, sawtooth "
          "hanger, 340 x 340 flat mailer + placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
# add-on plate SKU
PLATE_PRICES = {1: 19, 3: 49, 5: 79}
PLATE_HW = 0.10                 # 2 escutcheon pins per plate
PLATE_BOX = 1.00                # rigid card mailer + slip (any pack size)
costing.EXTRAS.setdefault(PLATE_SLUG, (PLATE_HW + PLATE_BOX, "2 brass escutcheon pins, rigid card mailer + slip"))
PONOKO_MIN = 50.0


# ------------------------------------------------------------------ measuring (drive-safe-keychain method)
def min_stroke(g, lo=0.5, hi=4.0):
    """Thinnest stroke (mm): widest morphological opening that wipes out no stroke. Same as
    kit_drive_safe_keychain / kit_swim_best_times_board."""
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
    """Narrowest unengraved gap (mm): counters / slots inside each glyph and the clear distance between separate
    glyphs. Same as kit_drive_safe_keychain.min_gap()."""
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
def _glyph(ch, cap):
    """One glyph at `cap`, emboldened on its own just enough for >= 2 mm strokes (Outfit Bold needs 0-0.1 mm on
    letters and digits, ~0.4 mm on the comma). Raises if its own counters / apertures close under 1.5 mm.
    Cached; left edge at x = 0, baseline y = 0."""
    key = (ch, round(cap, 3))
    if key not in _GLYPHS:
        g0 = G.text(ch, FONT, cap, 0, 0, align="left")
        if g0.is_empty:
            _GLYPHS[key] = g0
            return g0
        b0 = max(0.0, (MIN_STROKE + 0.02 - min_stroke(g0)) / 2 - 0.02)
        for b in (b0 + i * 0.01 for i in range(60)):
            g = g0.buffer(b, join_style=1) if b > 0 else g0
            if min_stroke(g) >= MIN_STROKE + 0.02:
                if min_gap(g) < MIN_GAP:
                    raise ValueError(f"'{ch}': its counter closes under {MIN_GAP} mm at {cap:.1f} mm caps")
                break
        else:
            raise ValueError(f"'{ch}': strokes stay under {MIN_STROKE} mm")
        _GLYPHS[key] = affinity.translate(g, -g.bounds[0], 0)
    return _GLYPHS[key]


_GLYPHS = {}


def set_line(s, cap, gap=None, space=None):
    """Lay a line out glyph by glyph at a measured clearance: every glyph sits exactly `gap` mm (>= 1.5 mm, the
    letter-gap rule) from everything before it, word spaces are `space` mm. Tightest legal setting, so the 10.5 mm
    plate line fits the plate. Returns (geometry with left edge at x = 0 and baseline y = 0, width)."""
    gap = LETTER_GAP if gap is None else gap
    space = WORD_GAP * cap / 10.5 if space is None else space
    placed, prev, right, pend = [], None, 0.0, 0.0
    for ch in s:
        if ch == " ":
            pend = space
            continue
        g = _glyph(ch, cap)
        if prev is None:
            x = 0.0
        else:
            x = right + (pend if pend else gap)
            gg = affinity.translate(g, x, 0)
            for _ in range(6 if not pend else 0):  # close in until the true clearance is `gap` (A next to V);
                d = gg.distance(prev)              # word spaces stay a plain box-to-box space
                if abs(d - gap) < 0.03:
                    break
                x -= (d - gap)
                gg = affinity.translate(g, x, 0)
            if gg.distance(prev) < gap - 0.01:
                x += gap - gg.distance(prev)
        gg = affinity.translate(g, x, 0)
        placed.append(gg)
        prev = gg if prev is None else unary_union([prev, gg])
        right = max(right, gg.bounds[2])
        pend = 0.0
    geom = unary_union(placed) if placed else Polygon()
    return geom, (geom.bounds[2] if placed else 0.0)


def _w(s, cap):
    return set_line(s, cap)[1]


def _bold(s, cap, x, y, align="center", heavy=0.0):
    """Line `s` (cap height `cap`) with baseline y, aligned on x. heavy > 0 (the event title): embolden the whole
    line further toward heavy * cap strokes while every gap stays >= MIN_GAP + 0.3 mm (concept's heavy title)."""
    g, wid = set_line(s, cap, gap=LETTER_GAP if not heavy else LETTER_GAP + 1.2)
    if heavy:
        b = max(0.0, (heavy * cap - min_stroke(g)) / 2)
        while b > 0.05:
            g2 = g.buffer(b, join_style=1)
            if min_gap(g2) >= MIN_GAP + 0.3:
                g = g2
                break
            b -= 0.1
        wid = g.bounds[2] - g.bounds[0]
        g = affinity.translate(g, -g.bounds[0], 0)
    dx = {"left": 0.0, "center": -wid / 2, "right": -wid}[align]
    return affinity.translate(g, x + dx, y)


def clean(s):
    return " ".join((s or "").strip().upper().replace("–", "-").replace("—", "-").split())


LINE_RE = re.compile(r"[A-Z0-9][A-Z0-9 ,.#&/+'-]*")


def club_lines(club):
    """[(text, cap)]: one line at CLUB_CAP shrinking to CLUB_MIN to fit CLUB_W; else two lines split at the space
    nearest the middle, both at the same cap (<= CLUB_CAP, >= CLUB_MIN)."""
    cap = CLUB_CAP * min(1.0, CLUB_W / _w(club, CLUB_CAP))
    if cap >= CLUB_MIN - 1e-6:
        return [(club, cap)]
    sp = [i for i, ch in enumerate(club) if ch == " "]
    if not sp:
        raise ValueError(f"club name '{club}' too long for one line and has no space to split at")
    i = min(sp, key=lambda j: max(_w(club[:j], CLUB_CAP), _w(club[j + 1:], CLUB_CAP)))
    l1, l2 = club[:i].strip(), club[i + 1:].strip()
    cap = min(CLUB_CAP * min(1.0, CLUB_W / _w(l, CLUB_CAP)) for l in (l1, l2))
    if cap < CLUB_MIN - 1e-6:
        raise ValueError(f"club name '{club}' too long: two lines would need {cap:.1f} mm letters (< {CLUB_MIN})")
    return [(l1, cap), (l2, cap)]


def header_h(lines):
    return HR1 if len(lines) == 1 else HR1 + lines[0][1] + CLUB2_GAP - (EV_CAP - EV_CAP2)


def header_shape(hr):
    """Header in header-local coords (x 0..W, y 0 = bottom): full-width rectangle up to the shoulders, then an
    arch (rise RISE) between SH and W - SH. Outer corners R4, shoulder corners R3 (concept)."""
    body = G.rect(W, hr)
    arch = G.arch_top(W - 2 * SH, 10.0 + RISE, x=SH, y=hr - 10.0, rise=RISE, res=96)
    s = unary_union([body, arch])
    s = s.buffer(3.0, join_style=1).buffer(-3.0, join_style=1)       # fillet the shoulders
    s = s.buffer(-4.0, join_style=1).buffer(4.0, join_style=1)       # round the outer corners
    return s.simplify(0.02)


def header_engrave(event, club):
    """(geometry in header-local coords, header rectangle height, event cap, club caps)."""
    ev, cl = clean(event), clean(club)
    if not ev:
        raise ValueError("event title is required")
    if not cl:
        raise ValueError("club name is required")
    for s in (ev, cl):
        if not LINE_RE.fullmatch(s):
            raise ValueError(f"'{s}': letters, digits, spaces and , . # & / + ' - only")
    lines = club_lines(cl)
    hr = header_h(lines)
    out, y = [], CLUB_BASE
    for txt, cap in reversed(lines):                       # bottom line first
        out.append(_bold(txt, cap, W / 2, y))
        y += cap + CLUB2_GAP
    y += EV_GAP - CLUB2_GAP
    ev_cap = EV_CAP if len(lines) == 1 else EV_CAP2
    ecap = ev_cap * min(1.0, EV_W / _w(ev, ev_cap))
    if ecap < EV_MIN - 1e-6:
        raise ValueError(f"event title '{ev}' too long ({ecap:.1f} mm letters < {EV_MIN})")
    out.append(_bold(ev, ecap, W / 2, y, heavy=EV_HEAVY))
    g = unary_union(out)
    if not header_shape(hr).buffer(-4.0).contains(g):
        raise ValueError("header text runs within 4 mm of the header edge")
    return g, hr, ecap, tuple(c for _, c in lines)


# ------------------------------------------------------------------ plates
def plate_shape():
    s = G.rrect(PW, PH, 2.0)
    holes = unary_union([G.circle(x, PH / 2, PIN_D / 2, 20) for x in (PIN_IN, PW - PIN_IN)])
    return s.difference(holes)


def plate_engrave(line=LINE):
    ln = clean(line)
    if not ln:
        raise ValueError("plate line is required")
    if not LINE_RE.fullmatch(ln):
        raise ValueError(f"plate line '{ln}': letters, digits, spaces and , . # & / + ' - only")
    g, wid = set_line(ln, PLATE_CAP, space=PLATE_WORD_GAP)
    g = affinity.translate(g, PW / 2 - wid / 2, (PH - PLATE_CAP) / 2)
    x0, _, x1, _ = g.bounds
    if x1 - x0 > PLATE_TXT_W:
        raise ValueError(f"plate line '{ln}' is {x1 - x0:.0f} mm at {PLATE_CAP} mm caps (> {PLATE_TXT_W:.0f} mm "
                         "between the pins)")
    return g


def pos_y(k):
    """Bottom edge of position k (0 = top position, the fitted plate)."""
    return BOT + (N_POS - 1 - k) * PITCH


def position_marks():
    """Engraving on the back for the 9 empty positions: an L bracket at all 4 corners of every slot (legs
    BRK_L x BRK_V >= 8 mm, 2.2 mm stroke, outer corner rounded like the plate) + 2 pin dots inside, at the plate's
    pin positions. In a 17 mm slot two 8 mm vertical legs would leave a 1 mm sliver (< 1.5 mm gap rule), so the
    two L's on each end are drawn joined into one [ ] end bracket; it bills the same bounding box either way.
    Each slot therefore reads as one plate-sized rectangle: [ .  ... . ]"""
    out = []
    for k in range(1, N_POS):
        x0, y0, x1, y1 = PX0, pos_y(k), PX0 + PW, pos_y(k) + PH
        for xa, sx in ((x0, 1), (x1, -1)):
            xb = xa + sx * BRK_L
            outer = G.rrect(BRK_L + 4.0, PH, 2.0, min(xa, xb) - (0.0 if sx > 0 else 4.0), y0)
            inner = G.rect(BRK_L + 10.0, PH - 2 * STROKE, (xa + sx * STROKE) if sx > 0 else xa - STROKE - BRK_L - 10.0,
                           y0 + STROKE)
            br = outer.difference(inner).intersection(G.rect(BRK_L, PH, min(xa, xb), y0))
            out.append(br)
        out += [G.circle(x, y0 + PH / 2, DOT_D / 2, 24) for x in (x0 + PIN_IN, x1 - PIN_IN)]
    return unary_union(out)


# ------------------------------------------------------------------ tower
def _seg(a, b, w):
    return LineString([a, b]).buffer(w / 2, cap_style=2, join_style=2)


def tower_shape(top_y):
    """Gold mirror acrylic tower in back coords: tapered lattice (TOW_PANELS X-braced panels, shrinking upward),
    feet, top cap, mast and a 4-element Yagi on a slightly tilted boom (the concept's perspective boom), all
    members >= 3 mm, every corner rounded r 0.6. top_y = highest point allowed (top of the Yagi)."""
    yagi_h = 18.0
    H = top_y - BOT - MAST_H - yagi_h                     # lattice height (feet at BOT - 4)
    y0 = BOT
    cx = TOW_X + TOW_WB / 2

    def xl(y):
        return cx - (TOW_WB / 2 + (TOW_WT / 2 - TOW_WB / 2) * (y - y0) / H)

    def xr(y):
        return 2 * cx - xl(y)
    outer = Polygon([(xl(y0), y0), (xr(y0), y0), (xr(y0 + H), y0 + H), (xl(y0 + H), y0 + H)])
    frame = outer.difference(outer.buffer(-LEG, join_style=2))
    r = 0.80
    hs = [r ** i for i in range(TOW_PANELS)]
    hs = [h * H / sum(hs) for h in hs]
    ys = [y0]
    for h in hs:
        ys.append(ys[-1] + h)
    mem = [_seg((xl(y) - 1, y), (xr(y) + 1, y), GIRT) for y in ys[1:-1]]
    for i in range(TOW_PANELS):
        a, b = ys[i] + GIRT / 2, ys[i + 1] - GIRT / 2
        mem += [_seg((xl(a), a), (xr(b), b), BRACE), _seg((xr(a), a), (xl(b), b), BRACE)]
    lattice = unary_union([frame] + [m.intersection(outer) for m in mem])
    feet = unary_union([G.rect(11.0, 5.0, xl(y0) - 3.5, y0 - 4.0), G.rect(11.0, 5.0, xr(y0) - 7.5, y0 - 4.0)])
    cap = G.rect(TOW_WT + 5.0, 5.0, cx - TOW_WT / 2 - 2.5, y0 + H - 2.5)
    mast = G.rect(4.5, MAST_H + 2.0, cx - 2.25, y0 + H)
    by = y0 + H + MAST_H
    a = math.radians(BOOM_ANG)
    boom = affinity.rotate(G.rect(BOOM_L, 4.0, cx - BOOM_L / 2, by - 2.0), BOOM_ANG, origin=(cx, by))
    els = []
    d = math.radians(BOOM_ANG - 62.0)
    for k in range(N_EL):
        t = -BOOM_L / 2 + 6.0 + k * (BOOM_L - 12.0) / (N_EL - 1)
        px, py = cx + t * math.cos(a), by + t * math.sin(a)
        L = 21.0 - 1.5 * k                                  # reflector longest, directors shorter
        els.append(_seg((px - L / 2 * math.cos(d), py - L / 2 * math.sin(d)),
                        (px + L / 2 * math.cos(d), py + L / 2 * math.sin(d)), 3.2))
    g = unary_union([lattice, feet, cap, mast, boom] + els)
    g = g.buffer(0.6, join_style=1).buffer(-1.2, join_style=1).buffer(0.6, join_style=1)
    g = max(G.polys(g), key=lambda q: q.area).simplify(0.03)
    # keep the Yagi under top_y
    dy = top_y - g.bounds[3]
    return affinity.translate(g, 0, min(0.0, dy))


# ------------------------------------------------------------------ assembly
LEAN = 10.0


def build(event=EVENT, club=CLUB, line=LINE):
    heng, hr, ecap, ccaps = header_engrave(event, club)
    y_hdr = pos_y(0) + PH + HDR_GAP                     # header bottom on the back
    HB = y_hdr + hr - 3.0                               # back top edge: 3 mm under the shoulders (hidden)
    back = G.rrect(W, HB, BR)
    marks = position_marks()
    header = header_shape(hr)
    tower = tower_shape(pos_y(0) + PH)
    peng = plate_engrave(line)
    if tower.bounds[2] > PX0 - 3.0:
        raise ValueError("tower runs into the plate column")
    if not back.buffer(-4.0).contains(marks):
        raise ValueError("position marks run off the back")
    x0 = -W / 2
    parts = [
        Part("back", MB, back, engrave=marks, poses=[upright(x0, 0.0, 0.0)],
             note=f"Birch 3 back {W:.0f} x {HB:.1f}, R{BR:.0f}: 9 empty plate positions marked by engraved corner "
                  "brackets and 2 pin dots each (pilot marks for the add-on plates' pins)."),
        Part("header", MW, header, engrave=heng, poses=[upright(x0, -tb, y_hdr)],
             note=f"Walnut 3.2 arched header {W:.0f} x {header.bounds[3]:.1f}: event title {ecap:.1f} mm and club "
                  f"name {ccaps[0]:.1f} mm caps engraved. Glue flush with the back's top and side edges."),
        Part("tower", MG, tower, poses=[upright(x0, -tb, 0.0)],
             note="Gold mirror acrylic 3 lattice tower with a Yagi beam. Stick on with the 4 VHB squares."),
        Part("plate_01", MW, plate_shape(), engrave=peng, poses=[upright(x0 + PX0, -tb, pos_y(0))],
             note="Walnut 3.2 first year plate, 2 pin holes 1.3 mm. Glue + 2 brass escutcheon pins."),
    ]
    pins = Component("escutcheon_pin_head", "cyl", (1.6, 0.9), "brass",
                     [Pose((x0 + PX0 + x, -tb - tw - 0.45, pos_y(0) + PH / 2), (90, 0, 0))
                      for x in (PIN_IN, PW - PIN_IN)], note="2 brass escutcheon pins #18 x 3/16 in")
    saw = Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                    [Pose((-20.0, 0.0, HB - 26.0))], note="included: self-adhesive sawtooth hanger")
    info = dict(ev_cap=ecap, club_caps=ccaps, H=y_hdr + header.bounds[3], HB=HB, y_hdr=y_hdr)
    return parts, [pins, saw], info


# ------------------------------------------------------------------ cost (costing.py rates, Ponoko + floor)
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


def fab(parts):
    return sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))


def unit_cost(parts, n, price, box_=BOX, hw=HW_COST, other_fab=0.0):
    """Unit cost for n identical items on one Ponoko order ($50 floor per order). other_fab = fabrication of other
    kits on the same order (they share the floor)."""
    v = fab(parts)
    order = v * n + other_fab
    fab_u = v if order >= PONOKO_MIN else v + (PONOKO_MIN - order) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab_u + hw + box_ + fee, v


def pack_cost(parts, n, price, other_fab=0.0):
    """Cost of an n-plate add-on pack: n plates + n pin pairs + one mailer + card fee. other_fab = fabrication of
    the other kits on the same Ponoko order (they carry the $50 floor); 0 = the pack is its own order."""
    v = fab(parts)
    floor_top_up = max(0.0, PONOKO_MIN - v * n - other_fab)
    return v * n + floor_top_up + PLATE_HW * n + PLATE_BOX + price * costing.PAYMENT_FEE[0] + \
        costing.PAYMENT_FEE[1], v


LONG = dict(club="NORTHERN KENTUCKY AMATEUR RADIO ASSOCIATION", line="2027 - 2A - 12,480 PTS")
CLUB_MAX = 44                   # characters (2 lines)


def addon_plate(line="2028 - 3A - 2,315 PTS"):
    return Part("plate", MW, plate_shape(), engrave=plate_engrave(line), poses=[upright(-PW / 2, tw, 0.0)],
                note="Walnut 3.2 add-on year plate, 2 pin holes 1.3 mm, year line engraved.")


def plate_parts(line="2028 - 3A - 2,315 PTS"):
    """personalize.py builder for the add-on plate SKU (one order line = one plate)."""
    return [addon_plate(line)]


@product
def field_day_perpetual_plaque():
    parts, comps, info = build()
    back, header, tower, plate = parts
    ms = min(min_stroke(header.engrave), min_stroke(plate.engrave), min_stroke(back.engrave))
    mg = min(min_gap(header.engrave), min_gap(plate.engrave))
    mw = min_web(tower.shape)
    mwp = min_web(plate.shape)
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} < {MIN_STROKE}"
    assert mg >= MIN_GAP, f"gap {mg:.2f} < {MIN_GAP}"
    assert mw >= 2.0, f"tower web {mw:.2f} < 2"
    H, HB = info["H"], info["HB"]
    prod = Product(
        SLUG, "Field Day Perpetual Plaque", PRICE, "hobby",
        f"Amateur radio club perpetual award board, {W:.0f} x {H:.0f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in): "
        f"birch back with an arched walnut header engraved \"{EVENT}\" / \"{CLUB}\", a gold mirror acrylic lattice "
        f"antenna tower with a Yagi beam down the left, and 10 plate positions on the right: the first walnut "
        f"year plate \"{LINE}\" pinned with brass pins, 9 engraved positions for the years to come (add-on plates "
        f"sold separately). Leans on a shelf; sawtooth hanger included.",
        parts, components=comps, camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet (~3 ml)", "4 VHB foam squares 12 mm (tower)",
                  "2 brass escutcheon pins #18 x 3/16 in (first plate)",
                  "4 clear felt bumper dots", "Self-adhesive sawtooth hanger (optional wall display)"],
        assembly=[
            "Lay the birch back face up (the corner brackets on the right). Glue the walnut header along the top: "
            "its straight lower part flush with the back's side edges, its shoulders 3 mm above the back's top "
            "edge (the arch stands above the back). Put a book on it for 1 hour.",
            "Peel the 4 VHB squares onto the back of the gold tower (two on the feet, one mid-height, one on the "
            "top cap). Stand it on the left with its feet 6 mm above the bottom edge and press firmly.",
            "Spread a thin film of glue on the back of the walnut year plate, place it in the top position (the "
            "two pin holes over the position's dots) and tap the two brass pins through the holes into the back.",
            "Each year: fit the next add-on plate in the next position down the same way.",
            "Shelf: felt dots on the back bottom corners, lean at about 10 degrees. Wall: sawtooth hanger centred "
            "on the back 26 mm below the top edge, on one nail. Indoor use only.",
        ],
        sample_text=f"{EVENT} / {CLUB} / {LINE}",
        personalization=(
            f"Event title (default FIELD DAY, up to ~16 characters, {EV_CAP:.0f} mm shrinking to {EV_MIN:.0f} mm), "
            f"club name (one line up to {CLUB_W:.0f} mm at {CLUB_CAP} mm caps shrinking to {CLUB_MIN} mm, else two "
            f"lines; up to {CLUB_MAX} characters), first plate line (year - class - points, fixed "
            f"{PLATE_CAP} mm caps, up to {PLATE_TXT_W:.0f} mm, about 21 characters). All capitals. Add-on year plates: "
            f"product {PLATE_SLUG}."),
    )
    prod._hw_cost = HW_COST
    rows = cost_rows(parts)
    c10, v = unit_cost(parts, 10, PRICE)
    c1, _ = unit_cost(parts, 1, PRICE)
    eng = sum(r["eng_sqin"] for r in rows)
    lp, _, linfo = build(**LONG)
    cl, vl = unit_cost(lp, 10, PRICE)
    L = [f"Niche list: amateur radio clubs (build_priority_61 rank 1, market $57-160, ceiling $160). "
         f"Price ${PRICE}. All capitals (accepted change).\n",
         "| part | material | mat | cut in | cut | engr sq in | engr |", "|---|---|---|---|---|---|---|"]
    L += [f"| {r['part']} | {r['material']} | ${r['mat']:.2f} | {r['cut_in']:.1f} | ${r['cut']:.2f} | "
          f"{r['eng_sqin']:.2f} | ${r['eng']:.2f} |" for r in rows]
    L += ["", f"Narrowest stroke {ms:.2f} mm, narrowest gap {mg:.2f} mm, tower web {mw:.2f} mm, plate web {mwp:.2f}; "
          f"billed engraving {eng:.2f} sq in.",
          f"Default: fab ${v:.2f}; batch 10 ${c10:.2f} -> **{(PRICE - c10) / PRICE * 100:.1f}%**; single ${c1:.2f}.",
          f"Long ({LONG}): {W:.0f} x {linfo['H']:.0f} mm, club caps {linfo['club_caps']}, fab ${vl:.2f}, "
          f"batch 10 ${cl:.2f} -> **{(PRICE - cl) / PRICE * 100:.1f}%**.",
          f"EXTRAS = {EXTRAS}."]
    pp = [addon_plate()]
    for n, pr in PLATE_PRICES.items():
        cb, vp = pack_cost(pp, n, pr, other_fab=10 * v)
        cs, _ = pack_cost(pp, n, pr)
        L.append(f"Add-on {n}-plate pack ${pr}: plate fab ${vp:.2f}; riding a batched order ${cb:.2f} -> "
                 f"**{(pr - cb) / pr * 100:.1f}%**; alone on its own Ponoko order ($50 floor) ${cs:.2f} -> "
                 f"{(pr - cs) / pr * 100:.1f}%.")
    prod.process_notes = "\n".join(L) + "\n"
    return prod


@product
def field_day_year_plate():
    pl = addon_plate()
    prod = Product(PLATE_SLUG, "Field Day Add-on Year Plate", PLATE_PRICES[1], "hobby",
                   f"Add-on year plate for the field-day perpetual plaque: walnut 3.2, {PW:.0f} x {PH:.0f} mm, "
                   f"year - class - points engraved in {PLATE_CAP} mm capitals, 2 brass escutcheon pins. "
                   f"Single ${PLATE_PRICES[1]}, 3-pack ${PLATE_PRICES[3]}, 5-pack ${PLATE_PRICES[5]}.",
                   [pl], camera="front_3q", stand="table", priority=1,
                   hardware=["2 brass escutcheon pins #18 x 3/16 in per plate", "Rigid card mailer"],
                   assembly=["Glue the plate in the next empty position (pin holes over its two dots) and tap "
                             "the two pins in."],
                   sample_text="2028 - 3A - 2,315 PTS",
                   personalization=f"One line per plate (year - class - points), fixed {PLATE_CAP} mm caps, up to "
                                   f"{PLATE_TXT_W:.0f} mm (about 21 characters).")
    prod._hw_cost = PLATE_HW
    prod.process_notes = ("Recurring add-on for `field-day-perpetual-plaque`. Rides the regular batched Ponoko "
                          "order (the $50 floor is carried by the other kits). See the plaque's BUILD_NOTES.\n")
    return prod
