"""Niche kit (2026-12, century farms / farm families): century farm heritage plaque (MODEL_QUEUE row 71).

Concept: 09_Ideabook/image_queue/out/concept/century-farm-heritage-plaque/main.png: a birch plaque (about
200 x 170 mm) with an arched top, concave notched shoulders and bottom corners, a curved walnut header band
engraved CENTURY FARM following the arch, a raised red acrylic gambrel barn (lean-to wings, a base strip, three
square window cut-outs) with birch double doors (frame + X bracing, red showing through), and the family name,
years and county engraved below ("Hartwell Family" / "1924 - 2024" / "Marshall Co., Iowa").

Distinct from family-sign / family-name-cutout / family-crest / house-sign-wood / ranch-brand-plaque (checked at
the top level of 05_3D_Models): none is a farm plaque with a raised barn and an arched walnut header.

Parts (4 laser parts, 3 materials, 1 vendor: Ponoko, one order):
  board   birch 3, 200 x 170, arched top, notched corners. Name / years / place engraved (per order).    (Ponoko)
  header  walnut 3.2, curved band ~186 x 56 bbox following the arch, CENTURY FARM engraved on an arc.    (Ponoko)
  barn    red cast acrylic 3, gambrel barn silhouette 112 x 62 with 3 window holes. Never changes.        (Ponoko)
  doors   birch 3, 42 x 29 double barn doors: frame, centre stile, X bracing; 8 triangle holes.           (Ponoko)
Bought: glue sachet, 4 felt dots, sawtooth hanger. The customer glues the header, barn and doors on.

Step 0 (BUILD_NOTES): the script name, the lower-case county line and the 19 mm header caps of the concept do
not pass the bold-engraving rules at an affordable size (Yellowtail script keeps 0.5 mm gaps even at 20 mm caps;
mixed-case Outfit needs >= 14 mm caps and is too wide for long names). All engraved lines are Outfit SemiBold
capitals (OFL), set glyph by glyph, emboldened to >= 2 mm strokes, letter gaps >= 1.5 mm (min_gap() as in
kit_drive_safe_keychain); the comma is a drawn bold comma so "CO., IOWA" stays legible.

World: board centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "century-farm-heritage-plaque"
HEADER = "CENTURY FARM"
HEADERS = ("CENTURY FARM", "HERITAGE FARM", "150 YEAR FARM", "200 YEAR FARM")   # title options (batch_49 notes)
NAME, YEARS, PLACE = "Hartwell Family", "1924 - 2024", "Marshall Co., Iowa"      # concept text

model.MATERIALS.setdefault("acrylic_red_3", dict(
    t=3.0, label='Cast acrylic, red 3 mm (Ponoko stock colour)', render="burgundy_photo", laser=True))
# costing.py has no coloured-acrylic rate: COSTING.md maps coloured cast acrylic 3 mm to $6/sq ft, $0.15/in (same
# setdefault as kit_callsign_desk_sign / kit_collar_pinning_rank_plaque; costing.py itself is not edited)
costing.RATES.setdefault("acrylic_red_3", ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm)",
                                           "https://www.ponoko.com/laser-cutting/acrylic"))

MB, MW, MR = "birch_3", "walnut_3", "acrylic_red_3"
tb, tw, tr = T(MB), T(MW), T(MR)
FONT = "clean_bold"             # Outfit SemiBold (OFL, bundled)

# ------------------------------------------------------------------ board (mm)
BW, BH = 200.0, 170.0           # concept ~200 x 170
RISE = 24.0                     # arch rise above the shoulders (shoulders at BH - RISE)
RN_TOP, RN_BOT = 12.0, 11.0     # concave notch radii: shoulders, bottom corners
ARCH_R = ((BW / 2) ** 2 + RISE ** 2) / (2 * RISE)
ARCH_C = (BW / 2, BH - ARCH_R)  # arch circle centre

# header band: concentric with the arch, LIP of birch showing outside it
LIP = 4.0
BAND_T = 30.0                   # radial thickness
BAND_X0 = 7.0                   # ends 7 mm in from the board sides
BAND_R = 2.0                    # corner rounding
H_CAP = 10.0                    # header caps
H_ARC_K = 1.35                  # header baseline radius / band-centre radius: a slightly flatter arc (less billed area)
H_TRACK = 1.4

# barn (red acrylic) + doors (birch), barn base centred on x = BW / 2
BARN_TOP_GAP = 3.0              # barn apex under the band's lowest point (centre)

# ------------------------------------------------------------------ engraved lines (all capitals)
N_CAP, N_MIN = 10.5, 10.0       # name: 10.5 mm caps, shrinks to 10 mm for long names, no further
Y_CAP = 11.0                    # years (the 4's counter needs 11 mm to open to 1.5 mm)
P_CAP, P_MIN = 10.0, 10.0       # place: 10 mm, no shrinking
TRACK = 0.9                     # letter spacing (mm)
KERN = 0.8                      # extra space between open-sided pairs (T-A, A-W, L-Y ...): >= 1.5 mm after bolding
RIGHT_OPEN, LEFT_OPEN = set("TFPLYVWAKX7'"), set("TYVWAJX'")
LINE_W = 192.0                  # max line width (4 mm side margins at the widest)
N_BASE, Y_BASE, P_BASE = 52.0, 33.5, 15.5   # baselines (cap centre kept when a line shrinks)
EDGE = 3.5                      # engraving stays 3.5 mm inside the board edge
CLEAR = 4.0                     # board engraving stays 4 mm clear of the barn
MIN_STROKE, MIN_GAP = 2.0, 1.5
BOLDS = tuple(round(0.05 * i, 2) for i in range(0, 15))
COMMA_EXTRA = 0.35              # the comma's tail is thin: drawn heavier than the other glyphs

PRICE = 69
# EXTRAS (ESTIMATES): wood-glue sachet 0.30, 4 felt dots 0.20, self-adhesive sawtooth hanger 0.15,
# flat kraft mailer ~240 x 210 with stiffener + printed placement card 1.90
HW_COST = 0.65
BOX = 1.90
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, 240 x 210 flat mailer + "
          "placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0               # Ponoko per-order floor
FAB_MAX = 0.5 * PRICE - (PRICE * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) - (HW_COST + BOX)


# ------------------------------------------------------------------ measuring (kit_drive_safe_keychain method)
def min_stroke(g, lo=0.5, hi=4.0):
    """Thinnest engraved stroke (mm): widest morphological opening that wipes out no stroke (a 2.0 mm bar
    reads 2.0)."""
    if g is None or g.is_empty:
        return 99.0
    for _ in range(18):
        w = (lo + hi) / 2
        o = g.buffer(-w / 2, quad_segs=8).buffer(w / 2, quad_segs=8)
        if g.difference(o).buffer(-0.35).area < 0.3:
            lo = w
        else:
            hi = w
    return lo


def min_web(shape):
    """Narrowest solid material (mm) in a cut part, same opening method."""
    return min_stroke(shape, 0.5, 10.0)


def _gap_fails(g, d, band=2.5):
    """True if some unengraved gap in g is narrower than d: a counter a d-wide disc cannot enter, or a slot /
    aperture round a glyph that an opening of width d removes as a band longer than `band` mm."""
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
    """Narrowest unengraved gap (mm): counters / slots inside each glyph and the clear distance between
    separate glyphs / lines (kit_drive_safe_keychain.min_gap)."""
    if g is None or g.is_empty:
        return 99.0
    lo, hi = 0.2, 4.0
    for _ in range(10):
        m = (lo + hi) / 2
        if _gap_fails(g, m):
            hi = m
        else:
            lo = m
    ps = G.polys(g)
    sp = min([a.distance(b) for i, a in enumerate(ps) for b in ps[i + 1:]] or [99.0])
    return min(lo, sp)


# ------------------------------------------------------------------ glyph layout
def _glyphs(s, cap, track):
    """[(ch, glyph geometry at its pen position, advance)] for a left-aligned line at baseline 0."""
    sc = cap / G._cap_height(FONT)
    out, x = [], 0.0
    for i, ch in enumerate(s):
        nxt = s[i + 1] if i + 1 < len(s) else ""
        g, adv = G._glyph_geom(FONT, ch)
        if ch == ",":
            g = _comma(cap)
            out.append((ch, affinity.translate(g, x, 0.0), adv * sc))
        elif not g.is_empty:
            out.append((ch, affinity.translate(affinity.scale(g, sc, sc, origin=(0, 0)), x, 0.0), adv * sc))
        x += adv * sc + track + _kern(ch, nxt)
    return out, x - track


def _kern(a, b):
    return KERN if (a in RIGHT_OPEN and b in LEFT_OPEN) else 0.0


def _comma(cap):
    """Drawn bold comma: a round head (diameter 0.3 cap, >= 2.8 mm) and a 2.2 mm wide round-ended tail running
    down-left below the baseline; starts at x = 0.08 cap (min_gap() checks it against a period before it)."""
    from shapely.geometry import LineString
    r = max(0.15 * cap, 1.4)
    cx, cy = 0.08 * cap + r, r
    head = Point(cx, cy).buffer(r, quad_segs=12)
    tail = LineString([(cx + 0.35 * r, cy), (cx - 0.55 * r, cy - 1.9 * r)]).buffer(1.1, quad_segs=8)
    return unary_union([head, tail]).buffer(0.3, join_style=1).buffer(-0.3, join_style=1)


def line_width(s, cap, track=TRACK):
    return _glyphs(s, cap, track)[1]


def _bold(pieces, b):
    """Embolden every glyph by b (the drawn comma is already heavy)."""
    return unary_union([g if ch == "," else (g.buffer(b, join_style=1) if b else g) for ch, g, _ in pieces])


def _bold_for(cap, track=TRACK):
    """Smallest emboldening giving >= 2 mm strokes, found on a reference string of every glyph shape we use."""
    return _BOLD_CACHE.setdefault((round(cap, 2), track), _find_bold(cap, track))


_BOLD_CACHE = {}


def _find_bold(cap, track):
    ref, _ = _glyphs("ABEGKMNRSWXYZ24578&-.", cap, track)
    for b in BOLDS:
        if min_stroke(_bold(ref, b)) >= MIN_STROKE:
            return b
    raise ValueError(f"strokes stay under {MIN_STROKE} mm at {cap:.1f} mm caps")


def flat_line(s, cap, cx, base, track=TRACK):
    """One centred line of bold capitals, baseline at `base`."""
    pieces, w = _glyphs(s, cap, track)
    g = _bold(pieces, _bold_for(cap, track))
    return affinity.translate(g, cx - w / 2, base)


_PEN = {}


def _glyphs_pen(s, cap, track):
    """Like _glyphs, but also remembers each glyph's pen x (for the arc layout)."""
    sc = cap / G._cap_height(FONT)
    out, x = [], 0.0
    for i, ch in enumerate(s):
        nxt = s[i + 1] if i + 1 < len(s) else ""
        g, adv = G._glyph_geom(FONT, ch)
        if not g.is_empty or ch == ",":
            gg = _comma(cap) if ch == "," else affinity.scale(g, sc, sc, origin=(0, 0))
            gg = affinity.translate(gg, x, 0.0)
            _PEN[id(gg)] = x
            out.append((ch, gg, adv * sc))
        x += adv * sc + track + _kern(ch, nxt)
    return out, x - track


# ------------------------------------------------------------------ outlines
def _arc_pts(cx, cy, r, a0, a1, n=96):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n))
            for i in range(n + 1)]


def board_shape():
    """Arched top (circle through both shoulders and the top centre), concave quarter-round notches at the
    shoulders and the bottom corners."""
    ys = BH - RISE
    a0 = math.atan2(ys - ARCH_C[1], BW - ARCH_C[0])
    a1 = math.atan2(ys - ARCH_C[1], 0.0 - ARCH_C[0])
    pts = [(0.0, 0.0), (BW, 0.0)] + _arc_pts(ARCH_C[0], ARCH_C[1], ARCH_R, a0, a1, 160)
    g = Polygon(pts).buffer(0)
    for c, r in (((0.0, ys), RN_TOP), ((BW, ys), RN_TOP), ((0.0, 0.0), RN_BOT), ((BW, 0.0), RN_BOT)):
        g = g.difference(Point(c).buffer(r, quad_segs=24))
    return g.simplify(0.02)


def band_radii():
    r_out = ARCH_R - LIP
    return r_out - BAND_T, r_out


def band_shape():
    """Walnut header: annulus between the arch (less the lip) and a concentric lower arc, ends at BAND_X0,
    kept LIP clear of the shoulder notches, corners rounded."""
    r_in, r_out = band_radii()
    ring = Point(ARCH_C).buffer(r_out, quad_segs=96).difference(Point(ARCH_C).buffer(r_in, quad_segs=96))
    g = ring.intersection(box(BAND_X0, 0.0, BW - BAND_X0, BH))
    ys = BH - RISE
    for c in ((0.0, ys), (BW, ys)):
        g = g.difference(Point(c).buffer(RN_TOP + LIP, quad_segs=24))
    g = g.buffer(-BAND_R, join_style=1).buffer(BAND_R, join_style=1)
    return max(G.polys(g), key=lambda q: q.area).simplify(0.02)


def band_low():
    """Lowest point of the band's lower edge (at the centre)."""
    return ARCH_C[1] + band_radii()[0]


# Barn silhouette (x centred, y up from the base strip), drawn from the rectified concept (barn 112 x 62).
BASE_HW, BASE_H = 56.0, 4.0
WALL_HW, EAVE_HW = 29.0, 32.5
EAVE_Y0, EAVE_Y1 = 35.0, 37.5          # main eave lip
BREAK = (22.5, 54.0)                   # gambrel break
APEX = 62.0
WING_HW, WING_LIP_HW = 47.5, 51.0
WING_Y0, WING_Y1, WING_TOP = 21.0, 24.0, 32.0
LOFT = (8.0, 8.0, 44.0)                # w, h, bottom
SIDE_WIN = (7.0, 8.0, 38.5, 11.0)      # w, h, centre |x|, bottom
DOOR_W, DOOR_H, DOOR_Y = 38.0, 26.0, 2.5
DOOR_F, DOOR_X = 2.6, 2.6              # door frame / brace widths


def barn_shape():
    half = [(BASE_HW, 0.0), (BASE_HW, BASE_H), (WING_HW, BASE_H), (WING_HW, WING_Y0), (WING_LIP_HW, WING_Y0),
            (WING_LIP_HW, WING_Y1), (WALL_HW, WING_TOP), (WALL_HW, EAVE_Y0), (EAVE_HW, EAVE_Y0),
            (EAVE_HW, EAVE_Y1), BREAK, (0.0, APEX)]
    pts = half + [(-x, y) for x, y in reversed(half[:-1])]
    g = Polygon(pts).buffer(0)
    lw, lh, lb = LOFT
    sw, sh, sx, sb = SIDE_WIN
    holes = [G.rect(lw, lh, -lw / 2, lb), G.rect(sw, sh, sx - sw / 2, sb), G.rect(sw, sh, -sx - sw / 2, sb)]
    g = g.difference(unary_union(holes))
    # notch under the main eave / above the wing roof: closed narrower than 2.4 mm (no slivers)
    g = g.buffer(1.2, join_style=2, mitre_limit=2.0).buffer(-1.2, join_style=2, mitre_limit=2.0)
    return g.simplify(0.02)


def doors_shape():
    """Birch double doors: outer frame, centre stile (both leaves' stiles), an X brace in each leaf."""
    W, H, F, X = DOOR_W, DOOR_H, DOOR_F, DOOR_X
    g = G.rect(W, H)
    holes = []
    lw = W / 2
    for x0 in (0.0, lw):
        ix0, ix1, iy0, iy1 = x0 + F, x0 + lw - F, F, H - F
        inner = box(ix0, iy0, ix1, iy1)
        braces = unary_union([G.line_rect(ix0, iy0, ix1, iy1, X), G.line_rect(ix0, iy1, ix1, iy0, X)])
        holes.append(inner.difference(braces))
    g = g.difference(unary_union(holes))
    return g.simplify(0.01)


# ------------------------------------------------------------------ text
def name_line(name=NAME):
    return " ".join((name or "").upper().split())


def place_line(place=PLACE):
    return " ".join((place or "").upper().split())


def years_line(years=YEARS):
    return " ".join((years or "").upper().split())


def _fit(s, cap, cmin, what):
    w = line_width(s, cap)
    c = cap * min(1.0, LINE_W / w)
    if c < cmin - 1e-6:
        raise ValueError(f"{what} '{s}' too long: {w:.0f} mm at {cap} mm caps; letters would be {c:.1f} mm "
                         f"(< {cmin} mm, gaps would close) -> NEEDS_REVIEW")
    return round(c - 0.005, 2) if c < cap else cap


def board_text(name=NAME, years=YEARS, place=PLACE):
    ln, ly, lp = name_line(name), years_line(years), place_line(place)
    if not ln or not ly or not lp:
        raise ValueError("family name, years and place are all required")
    cn = _fit(ln, N_CAP, N_MIN, "name line")
    cy = _fit(ly, Y_CAP, Y_CAP, "years line")
    cp = _fit(lp, P_CAP, P_MIN, "place line")
    cx = BW / 2
    g = unary_union([flat_line(ln, cn, cx, N_BASE + (N_CAP - cn) / 2),
                     flat_line(ly, cy, cx, Y_BASE),
                     flat_line(lp, cp, cx, P_BASE + (P_CAP - cp) / 2)])
    return g, (cn, cy, cp)


def header_text(header=HEADER):
    s = " ".join((header or HEADER).upper().split())
    if s not in HEADERS:
        raise ValueError(f"header must be one of {', '.join(HEADERS)}")
    r_in, r_out = band_radii()
    r_mid = r_in + (BAND_T - H_CAP) / 2 - 0.4
    r_base = r_mid * H_ARC_K
    ccy = ARCH_C[1] + r_mid - r_base          # same top point as the concentric baseline
    pieces, w = _glyphs_pen(s, H_CAP, H_TRACK)
    b = _bold_for(H_CAP, H_TRACK)
    out = []
    for ch, g, adv in pieces:
        pen = _PEN.pop(id(g))
        th = (pen + adv / 2 - w / 2) / r_base
        gg = g if ch == "," else g.buffer(b, join_style=1)
        gg = affinity.translate(gg, -(pen + adv / 2), 0.0)
        gg = affinity.rotate(gg, -math.degrees(th), origin=(0, 0))
        out.append(affinity.translate(gg, ARCH_C[0] + r_base * math.sin(th), ccy + r_base * math.cos(th)))
    return unary_union(out)


# ------------------------------------------------------------------ assembly
LEAN = 10.0


def layout():
    """Barn base z and x-left on the board (board coords, origin bottom-left)."""
    z0 = band_low() - BARN_TOP_GAP - APEX
    return BW / 2, z0


def build(name=NAME, years=YEARS, place=PLACE, header=HEADER):
    board, band, barn, doors = board_shape(), band_shape(), barn_shape(), doors_shape()
    eng, caps = board_text(name, years, place)
    heng = header_text(header)
    bx, bz = layout()
    barn_b = affinity.translate(barn, bx, bz)
    if not board.buffer(-EDGE).contains(eng):
        raise ValueError("engraving runs within 3.5 mm of the board edge")
    if barn_b.buffer(CLEAR).intersects(eng):
        raise ValueError("text runs into the barn")
    if not band.buffer(-2.5).contains(heng):
        raise ValueError("header text runs off the walnut band")
    parts = [board, band, barn, doors]
    rows = cost_rows([Part("board", MB, board, engrave=eng), Part("header", MW, band, engrave=heng),
                      Part("barn", MR, barn), Part("doors", MB, doors)])
    v = sum(r["mat"] + r["cut"] + r["eng"] for r in rows)
    if v > FAB_MAX + 1e-9:
        raise ValueError(f"parts cost ${v:.2f} > ${FAB_MAX:.2f} budget (50% margin at ${PRICE}) -> NEEDS_REVIEW")
    del parts
    x0 = -BW / 2
    hx0, hz0 = band.bounds[:2]
    rx0, rz0 = barn_b.bounds[:2]
    dx0 = bx - DOOR_W / 2
    dz0 = bz + DOOR_Y
    out = [
        Part("board", MB, board, engrave=eng, poses=[upright(x0, 0.0, 0.0)],
             note="Birch 3 board: family name, years and place engraved (per order)."),
        Part("header", MW, affinity.translate(band, -hx0, -hz0), engrave=affinity.translate(heng, -hx0, -hz0),
             poses=[upright(x0 + hx0, -tb, hz0)],
             note=f"Walnut 3.2 header band, title ({HEADER} default) engraved on the arc (per order). Glue along the arch, a {LIP:.0f} mm "
                  f"birch lip showing outside it."),
        Part("barn", MR, affinity.translate(barn_b, -rx0, -rz0), poses=[upright(x0 + rx0, -tb, rz0)],
             note="Red cast acrylic 3 mm barn, 3 window holes. Glue centred under the header (placement card)."),
        Part("doors", MB, doors, poses=[upright(x0 + dx0, -tb - tr, dz0)],
             note="Birch 3 double doors (frame + X braces), glue onto the barn, centred, bottom on the base strip."),
    ]
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                       [Pose((-20.0, 0.0, BH - 30.0))], note="included: self-adhesive sawtooth hanger")]
    return out, comps, dict(name=caps[0], years=caps[1], place=caps[2], fab=v)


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


def unit_cost(parts, n, price=PRICE, box_=BOX, hw=HW_COST):
    """Unit cost for an order of n kits, everything on one Ponoko order ($50 floor per order)."""
    v = sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))
    fab = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab + hw + box_ + fee, v


# longest accepted order of the brief's example: "POTTAWATTAMIE CO., IOWA" (227 mm) and "POTTAWATTAMIE CO., IA"
# (198 mm) overflow the 192 mm line and go to NEEDS_REVIEW; without the punctuation it fits (190 mm)
LONG = dict(name="Vanderhoeven Family", years="1924 - 2024", place="Pottawattamie Co IA")


@product
def century_farm_heritage_plaque():
    parts, comps, info = build()
    board, band, barn, doors = parts
    ms = min(min_stroke(board.engrave), min_stroke(band.engrave))
    mg = min(min_gap(board.engrave), min_gap(band.engrave))
    mw = min(min_web(barn.shape), min_web(doors.shape), min_web(band.shape))
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    assert mg >= MIN_GAP, f"inner gap {mg:.2f} mm < {MIN_GAP} mm"
    assert mw >= 2.0, f"web {mw:.2f} mm < 2 mm"
    prod = Product(
        SLUG, "Century Farm Heritage Plaque", PRICE, "home",
        f"Century farm keepsake plaque, {BW:.0f} x {BH:.0f} x {tb + tr + tb:.0f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): arched birch plaque with notched corners, a curved walnut header engraved "
        f"\"{HEADER}\", a raised red acrylic gambrel barn with birch X-braced doors, and \"{name_line()}\" / "
        f"\"{years_line()}\" / \"{place_line()}\" engraved below. Hangs on a wall or leans on a shelf.",
        parts, components=comps, camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (back corners, wall-safe)",
                  "Self-adhesive sawtooth hanger (wall display)",
                  "Printed placement card (generic) showing the header, barn and door positions full size"],
        assembly=[
            f"Lay the birch board face up. Dry-fit the walnut header along the arch: its top edge {LIP:.0f} mm "
            "inside the board edge all along, its ends level with each other.",
            "Spread a thin layer of glue on the back of the header 3 mm clear of its edges, press it in place and "
            "wipe off any squeeze-out with a damp cloth.",
            "Glue the birch doors onto the red barn: centred left to right, the door bottom 2.5 mm above the barn's "
            "bottom edge (on the base strip).",
            f"Glue the barn centred left to right, its roof peak {BARN_TOP_GAP:.0f} mm under the header (lay the "
            "placement card over the board to check). Use only a thin film of glue on the acrylic; wipe off any "
            "squeeze-out at once.",
            "Put a book on top for 1 hour. Wall: stick the sawtooth hanger centred on the back, about 30 mm below "
            "the top. Shelf: stick the felt dots on the back corners and lean it against the wall. Indoor use only.",
        ],
        sample_text=f"{HEADER} / {name_line()} / {years_line()} / {place_line()}",
        personalization=f"Family name line (e.g. HARTWELL FAMILY), years (e.g. 1924 - 2024) and place (e.g. "
                        f"MARSHALL CO., IOWA), all engraved in bold capitals. Name {N_CAP} mm caps, shrinking to "
                        f"{N_MIN:.0f} mm (about 19 characters); years {Y_CAP:.0f} mm; place {P_CAP} mm, shrinking to "
                        f"{P_MIN:.0f} mm (about 20 characters). Longer lines go to review (abbreviate the state, "
                        f"e.g. IA).",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    lp, _, linfo = build(**LONG)
    cl, vl = unit_cost(lp, 10)
    prod.process_notes = (
        f"Niche list: century-farm families (batch_49 Top 6 #1; Etsy farm 'Est.' signs $16-245). Price ${PRICE}.\n\n"
        f"Birch 3 board {BW:.0f} x {BH:.0f} mm; walnut 3.2 header ({HEADER}, {H_CAP} mm caps on the arc); red cast "
        f"acrylic barn {barn.shape.bounds[2]:.0f} x {barn.shape.bounds[3]:.0f} mm; birch doors {DOOR_W:.0f} x "
        f"{DOOR_H:.0f} mm. Engraving Outfit SemiBold capitals (OFL): name {info['name']} mm, years {info['years']} mm, "
        f"place {info['place']} mm. Narrowest engraved stroke {ms:.2f} mm, narrowest inner gap {mg:.2f} mm, "
        f"narrowest cut web {mw:.2f} mm. Billed engraving {eng:.2f} sq in.\n\n"
        f"## Cost (costing.py rates, Ponoko only + $50 floor)\n\n"
        f"Fab ${v:.2f}; unit cost batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; single unit "
        f"${c1:.2f}. Long ({name_line(LONG['name'])} / {place_line(LONG['place'])}): fab ${vl:.2f}, batch 10 "
        f"${cl:.2f}, {(PRICE - cl) / PRICE * 100:.1f}%. EXTRAS = {EXTRAS}.\n")
    return prod
