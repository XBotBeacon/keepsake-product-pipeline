"""Niche kit (2026-12, spring graduations / salon stations): salon licence station frame (MODEL_QUEUE row 75).

Concept: 09_Ideabook/image_queue/out/concept/salon-licence-station-frame/main.png: a portrait birch back with
rounded corners, "LICENSED STYLIST" / "Jasmine Reed" engraved across the top, a clear acrylic window over the
licence held by four round birch pegs at its corners, and an easel leg behind (countertop station display).

Distinct from pet-tag-frame (walnut pocket frame, tag on a brass pin), jersey-frame (box frame, UV-printed
jersey) and dog-memorial-collar-frame (walnut window over birch, collar on a dowel peg), checked at the top level
of 05_3D_Models: none holds a paper document behind clear acrylic, and none is swappable.

Parts (all on ONE Ponoko order, 2 materials, 14 pieces, no finger joints):
  back    birch 3, 146 x 199, R6 corners. Title + name engraved (per order); 4 cut 1.5 mm locator holes under
          the spacer discs.
  window  clear cast acrylic 3, 109 x 159, R4 corners, 4 round edge notches (5.8 mm) for the peg pins.
  pegs    birch 3 discs, 3 per peg x 4 pegs: CAP (11 mm, shows on the front), PIN (5 mm, sits in the acrylic's
          edge notch), SPACER (8 mm, holds the acrylic 3 mm off the back = the licence slot). The top pegs clamp
          the side edges near the top, the bottom pegs clamp the bottom edge under the card: a 4 x 6 in card
          slides down between the top pins and rests on the bottom spacers. Glued once by the customer; the licence
          is swapped by sliding it out of the top: no tools, nothing to unscrew or pull off.
Mounting: 2 pairs of removable picture-hanging strips (station wall, laminate station panel, tile): no drilling in a
rented booth, and a through-keyhole would show in a single-layer back. No easel leg (budget, see BUILD_NOTES).

Engraving: Outfit SemiBold capitals (OFL), glyph by glyph, emboldened to >= 2 mm strokes, letter gaps and counters
>= 1.5 mm (min_gap() method of kit_drive_safe_keychain). The concept's script name and mixed case do not pass the
bold-engraving rules at an affordable size (same finding as century-farm-heritage-plaque), so ALL CAPS.

World: back centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import math
import os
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

SLUG = "salon-licence-station-frame"
TITLE = "LICENSED STYLIST"
TITLES = ("LICENSED STYLIST", "LICENSED BARBER", "ESTHETICIAN", "NAIL TECHNICIAN", "COSMETOLOGIST")
NAME = "Jasmine Reed"

# acrylic_clear_3 exists in costing.RATES (Pololu route, used as the Ponoko proxy); setdefault only in case
costing.RATES.setdefault("acrylic_clear_3", ("Pololu", 5.0, 0.15, "VERIFIED (both rates)", costing.RATES["birch_3"][4]))

MB, MA = "birch_3", "acrylic_clear_3"
tb, ta = T(MB), T(MA)
FONT = "clean_bold"             # Outfit SemiBold (OFL, bundled)

# ------------------------------------------------------------------ card / window (mm)
CARD_W, CARD_H = 101.6, 152.4   # 4 x 6 in: the largest document the window takes (portrait)
PIN_D, CAP_D, SPACER_D = 5.0, 11.0, 8.0
HOLE_D = 5.8                    # acrylic edge notches: loose round the 5 mm pin (+-0.4 mm placing slack)
LOC_D = 1.5                     # cut locator hole at each spacer centre (hidden once glued; cheaper than an engraved dot)
CARD_SIDE = 1.2                 # clearance each side between the card and the top pins
# Pegs clamp the acrylic's EDGES (no holes: cheaper to cut): the top pegs sit on the side edges PEG_IN below the
# top corners, the bottom pegs on the bottom edge PEG_IN in from the corners, each pin in a round edge notch with
# its cap and spacer overlapping the acrylic. The bottom pegs are under the card, so it rests on their spacers.
PEG_IN = 10.0
AW = CARD_W + 2 * CARD_SIDE + PIN_D             # acrylic width: the card just passes between the top pins
A_TOP_SLACK = 2.5               # acrylic runs 2.5 mm above the top of a 4 x 6 card
AH = SPACER_D / 2 + CARD_H + A_TOP_SLACK       # acrylic height
AR = 4.0                        # acrylic corner radius

# ------------------------------------------------------------------ back + header
BOT = 3.5                       # birch border under the acrylic
EDGE = 3.5                      # engraving stays this far inside the back's edge
T_CAP = 10.0                    # title caps (fixed; E / S counters need 10 mm to stay >= 1.5 mm open)
N_CAP, N_MIN = 10.5, 10.0       # name caps, shrinks to 10 mm for long names, no further
TRACK = 0.3                     # tight base track; _layout() pushes close pairs to GAP_SET
GAP_SET = 1.6                   # letter-to-letter clearance after emboldening (>= 1.5 rule + 0.1)
GAP_TOP, GAP_MID, GAP_WIN = 5.5, 5.0, 5.5     # top margin, between the lines, name to the acrylic
MIN_STROKE, MIN_GAP = 2.0, 1.5
BOLDS = tuple(round(0.025 * i, 3) for i in range(0, 29))
BR = 6.0                        # back corner radius


def _title_w_max():
    return max(line_width(t, T_CAP) for t in TITLES)


# back width: the widest title (real inked width) fits with EDGE margins
def back_size():
    lw = _title_w_max()
    bw = math.ceil(lw + 2 * EDGE)
    bh = BOT + AH + GAP_WIN + N_CAP + GAP_MID + T_CAP + GAP_TOP
    return float(bw), round(bh, 1)


PRICE = 44
# EXTRAS (ESTIMATES): wood-glue sachet 0.30, 2 pairs removable picture-hanging strips 0.70, 4 x 6 in white card
# backer (for wallet-size licences + 2 x 2 photo) 0.05, flat 9 x 12 in mailer + printed card 1.75
HW_COST = 0.30 + 0.70 + 0.05
BOX = 1.75
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 2 pairs picture-hanging strips, 4x6 white backer card, "
          "flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0               # Ponoko per-order floor
FAB_MAX = 0.5 * PRICE - (PRICE * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]) - (HW_COST + BOX)


# ------------------------------------------------------------------ measuring (kit_drive_safe_keychain method)
def min_stroke(g, lo=0.5, hi=4.0):
    """Thinnest engraved stroke (mm): widest morphological opening that wipes out no stroke."""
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
    """Narrowest solid material (mm) in a cut part."""
    return min_stroke(shape, 0.5, 10.0)


def _gap_fails(g, d, band=2.5):
    """kit_drive_safe_keychain._gap_fails: a counter a d-wide disc cannot enter, or a slot / aperture an opening
    of width d removes as a band longer than `band` mm."""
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
    """kit_drive_safe_keychain.min_gap: narrowest unengraved gap (counters / slots inside each letter, and the
    clear distance between separate letters / lines / dots)."""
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


# ------------------------------------------------------------------ lettering (century-farm engine)
def _raw(s, cap):
    """[(glyph scaled to cap, advance)] for each character (empty glyph for a space)."""
    sc = cap / G._cap_height(FONT)
    out = []
    for ch in s:
        g, adv = G._glyph_geom(FONT, ch)
        out.append((affinity.scale(g, sc, sc, origin=(0, 0)) if not g.is_empty else None, adv * sc))
    return out


_LAYOUT = {}


def _layout(s, cap, track=TRACK):
    """Emboldened glyphs set left to right at a tight track; any pair that comes closer than GAP_SET (diagonal
    pairs such as RA, AV, LT) is pushed apart until it is GAP_SET clear, so every letter gap is >= 1.5 mm
    whatever the name. Returns (geometry at baseline 0, total width)."""
    key = (s, round(cap, 3), track)
    if key in _LAYOUT:
        return _LAYOUT[key]
    placed, x = [], 0.0
    for ch, (g, adv) in zip(s, _raw(s, cap)):
        if g is None:
            x += adv + track
            continue
        b = _bold_for(cap, ch)
        gb = g.buffer(b, join_style=1) if b else g
        shift = 0.0
        for _ in range(40):
            cand = affinity.translate(gb, x + shift, 0.0)
            d = min([cand.distance(q) for q in placed[-2:]] or [99.0])
            if d >= GAP_SET:
                break
            shift += max(GAP_SET - d, 0.02)
        placed.append(cand)
        x += shift + adv + track
    g = unary_union(placed) if placed else Polygon()
    if g.is_empty:
        out = (g, 0.0)
    else:
        minx, _, maxx, _ = g.bounds
        out = (affinity.translate(g, -minx, 0.0), maxx - minx)
    _LAYOUT[key] = out
    return out


def line_width(s, cap, track=TRACK):
    return _layout(s, cap, track)[1]


_BOLD = {}


def _bold_for(cap, ch):
    """Smallest emboldening (0.025 mm steps) that gives this glyph >= 2 mm strokes at this cap height. Per glyph,
    so letters that are already heavy enough (A, R ...) keep their counters open."""
    k = (round(cap, 3), ch)
    if k not in _BOLD:
        g = _raw(ch, cap)[0][0]
        for b in BOLDS:
            if min_stroke(g.buffer(b, join_style=1) if b else g) >= MIN_STROKE + 0.05:   # 0.05 measuring margin
                _BOLD[k] = b
                break
        else:
            raise ValueError(f"strokes of '{ch}' stay under {MIN_STROKE} mm at {cap:.1f} mm caps")
    return _BOLD[k]


def flat_line(s, cap, cx, base):
    g, w = _layout(s, cap)
    return affinity.translate(g, cx - w / 2, base)


def name_line(name=NAME):
    return " ".join((name or "").upper().split())


def title_line(title=TITLE):
    s = " ".join((title or TITLE).upper().split())
    if s not in TITLES:
        raise ValueError(f"title must be one of {', '.join(TITLES)}")
    return s


# ------------------------------------------------------------------ outlines (back coords: origin bottom-left)
def _xy():
    bw, bh = back_size()
    ax0, ay0 = (bw - AW) / 2, BOT
    return bw, bh, ax0, ay0


def peg_centres():
    """Back coords: bottom pegs on the acrylic's bottom edge, top pegs on its side edges (see PEG_IN)."""
    bw, bh, ax0, ay0 = _xy()
    return [(ax0 + PEG_IN, ay0), (ax0 + AW - PEG_IN, ay0), (ax0, ay0 + AH - PEG_IN), (ax0 + AW, ay0 + AH - PEG_IN)]


def back_shape():
    bw, bh = back_size()
    locs = unary_union([G.circle(x, y, LOC_D / 2, 16) for x, y in peg_centres()])
    return G.rrect(bw, bh, BR, res=16).difference(locs)


def window_shape():
    """Acrylic in its own coords (origin bottom-left)."""
    bw, bh, ax0, ay0 = _xy()
    g = G.rrect(AW, AH, AR, res=12)
    notches = [G.circle(x - ax0, y - ay0, HOLE_D / 2, 32) for x, y in peg_centres()]
    g = g.difference(unary_union(notches))
    return g.buffer(0.6, join_style=1).buffer(-0.6, join_style=1).buffer(-0.6, join_style=1).buffer(0.6, join_style=1)


def disc(d):
    return G.circle(d / 2, d / 2, d / 2, 48)


def back_engrave(name=NAME, title=TITLE):
    bw, bh, ax0, ay0 = _xy()
    lt, ln = title_line(title), name_line(name)
    if not ln:
        raise ValueError("name is required")
    line_max = bw - 2 * EDGE - 0.4
    w = line_width(ln, N_CAP)
    cn = N_CAP
    # shrink in 0.05 mm steps (widths are not proportional: the gap push and the emboldening do not scale)
    while line_width(ln, cn) > line_max:
        cn = round(cn - 0.05, 2)
        if cn < N_MIN - 1e-6:
            raise ValueError(f"name '{ln}' too long: {w:.0f} mm at {N_CAP} mm caps, over {line_max:.0f} mm even at "
                             f"{N_MIN} mm (smaller letters would close the gaps) -> NEEDS_REVIEW")
    n_base = ay0 + AH + GAP_WIN + (N_CAP - cn) / 2
    t_base = ay0 + AH + GAP_WIN + N_CAP + GAP_MID
    text = unary_union([flat_line(lt, T_CAP, bw / 2, t_base), flat_line(ln, cn, bw / 2, n_base)])
    return text, cn


# ------------------------------------------------------------------ cost (costing.py rates, Ponoko + floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        sqin = (maxx - minx) * (maxy - miny) / 645.16
        n = p.qty
        mat = n * sqin / 144 * costing.WASTE * sqft
        cut_in = n * p.shape.boundary.length / 25.4
        eng_sqin = n * costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, qty=n, mat=mat, cut_in=cut_in, cut=cut_in * cut_rate,
                         eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN, sqin=sqin))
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
LEAN = 0.0


def build(name=NAME, title=TITLE):
    bw, bh, ax0, ay0 = _xy()
    text, cn = back_engrave(name, title)
    back, win = back_shape(), window_shape()
    eng = text
    if not back.buffer(-EDGE).contains(text):
        raise ValueError("engraving runs within 3.5 mm of the back's edge -> NEEDS_REVIEW")
    if text.distance(affinity.translate(G.rrect(AW, AH, AR), ax0, ay0)) < 4.0:
        raise ValueError("name runs into the window -> NEEDS_REVIEW")
    pcs = peg_centres()
    yb = pcs[0][1]
    card_x0 = bw / 2 - CARD_W / 2
    # card fit: passes between the top pins, rests on both bottom spacers, stays under the acrylic
    assert pcs[3][0] - pcs[2][0] - PIN_D >= CARD_W + 2 * CARD_SIDE - 1e-6
    assert pcs[0][0] >= card_x0 + 3.0 and pcs[1][0] <= card_x0 + CARD_W - 3.0
    assert yb + SPACER_D / 2 + CARD_H <= ay0 + AH - 1.0
    x0 = -bw / 2
    # 3D stack (front = -Y; upright() puts the thickness toward -Y from y_back):
    # back [0, -3], spacers [-3, -6] = the licence slot, acrylic [-6, -9] with the pins in its edge notches, caps [-9, -12]
    parts = [
        Part("back", MB, back, engrave=eng, poses=[upright(x0, 0.0, 0.0)],
             note="Birch 3 back: title + name engraved (per order); 4 small 1.5 mm locator holes mark the spacer discs."),
        Part("window", MA, win, poses=[upright(x0 + ax0, -2 * tb, ay0)],
             note="Clear cast acrylic 3 window, 4 round edge notches for the peg pins. Peel both protective films before assembly."),
        Part("peg_spacer", MB, disc(SPACER_D),
             poses=[upright(x0 + x - SPACER_D / 2, -tb, y - SPACER_D / 2) for x, y in pcs],
             note="4 spacer discs (8 mm): glued over the locator holes; hold the acrylic 3 mm off the back (licence slot)."),
        Part("peg_pin", MB, disc(PIN_D),
             poses=[upright(x0 + x - PIN_D / 2, -2 * tb, y - PIN_D / 2) for x, y in pcs],
             note="4 pin discs (5 mm): in the acrylic's edge notches, glued to the spacers."),
        Part("peg_cap", MB, disc(CAP_D),
             poses=[upright(x0 + x - CAP_D / 2, -2 * tb - ta, y - CAP_D / 2) for x, y in pcs],
             note="4 cap discs (11 mm): glued on the pins in front of the acrylic (the round pegs of the concept)."),
    ]
    v = fab_unit(parts)
    if v > FAB_MAX + 1e-9:
        raise ValueError(f"parts cost ${v:.2f} > ${FAB_MAX:.2f} budget (50% margin at ${PRICE}) -> NEEDS_REVIEW")
    return parts, dict(name_cap=cn, card_x0=card_x0, card_z0=yb + SPACER_D / 2, fab=v)


# long-name case: the longest name that still fits at the 10 mm floor (checked in the build notes)
LONG = dict(name="Jordan Wells", title="LICENSED STYLIST")


@product
def salon_licence_station_frame():
    parts, info = build()
    back, win, spc, pin, cap = parts
    bw, bh = back_size()
    text, _ = back_engrave()
    ms = min_stroke(text)
    mg = min_gap(text)
    mw = min_web(win.shape)
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    assert mg >= MIN_GAP, f"inner gap {mg:.2f} mm < {MIN_GAP} mm"
    assert mw >= 2.0, f"web {mw:.2f} mm < 2 mm"
    v = fab_unit(parts)
    if v > FAB_MAX + 1e-9:
        raise ValueError(f"parts cost ${v:.2f} > ${FAB_MAX:.2f} budget (50% margin at ${PRICE}) -> NEEDS_REVIEW")
    x0 = -bw / 2
    comps = [
        Component("licence_card_customer", "photo", (CARD_W, CARD_H), "paper",
                  [Pose((x0 + info["card_x0"], -tb - 1.2, info["card_z0"]), (90, 0, 0))],
                  note="customer's licence on the included 4 x 6 in backer card (render stand-in)"),
        Component("hanging_strips", "box", (16.0, 1.6, 45.0), "cream",
                  [Pose((x, 1.6, bh - 60.0)) for x in (-bw / 2 + 14.0, bw / 2 - 30.0)],
                  note="included: 2 pairs removable picture-hanging strips"),
    ]
    prod = Product(
        SLUG, "Salon Licence Station Frame", PRICE, "office",
        f"Salon station licence frame, {bw:.0f} x {bh:.0f} x {2 * tb + ta + tb:.0f} mm ({bw / 25.4:.1f} x "
        f"{bh / 25.4:.1f} in): a birch back engraved \"{title_line()}\" / \"{name_line()}\" over a clear acrylic "
        f"window held by four round birch pegs. Holds a licence up to 4 x 6 in, slid in from the top (no tools). "
        f"Hangs on a station wall or mirror panel with removable strips.",
        parts, components=comps, camera="front_3q", stand="table", lean=8.0, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "2 pairs removable picture-hanging strips (medium)",
                  "4 x 6 in white card backer (wallet-size licence + 2 x 2 photo can be taped on it)"],
        assembly=[
            "Peel both protective films off the clear acrylic.",
            "Glue one 8 mm spacer disc centred over each of the 4 small locator holes on the front of the birch back.",
            "Lay the acrylic on the spacers so each round notch in its edges sits over a spacer. Drop a 5 mm pin "
            "disc into each notch, glue it to the spacer under it, then glue an 11 mm cap disc on top of each pin "
            "(keep glue off the acrylic). Weight with a book for 30 minutes.",
            "Slide the licence (or the backer card with the licence and photo taped on) down between the acrylic "
            "and the birch from the top until it rests on the two bottom pegs. To swap it, slide it back out.",
            "Press the hanging strips together in pairs, stick them on the back near the top corners and press "
            "the frame onto a clean, dry wall or station panel for 30 seconds. Indoor use only.",
        ],
        sample_text=f"{title_line()} / {name_line()}",
        personalization=f"Title (LICENSED STYLIST, LICENSED BARBER, ESTHETICIAN, NAIL TECHNICIAN or COSMETOLOGIST) "
                        f"and the name, engraved in bold capitals: title {T_CAP:.0f} mm, name {N_CAP} mm shrinking "
                        f"to {N_MIN:.0f} mm (about 16 characters). Longer names go to review (use an initial).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = bh
    c10, _ = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    eng = sum(r["eng_sqin"] for r in cost_rows(parts))
    lp, linfo = build(**LONG)
    cl, vl = unit_cost(lp, 10)
    prod.process_notes = (
        f"Niche list: salon / barber station licence display (build_priority_61 #4). Price ${PRICE}.\n\n"
        f"Birch 3 back {bw:.0f} x {bh:.0f} mm; clear acrylic window {AW:.1f} x {AH:.1f} mm (holds up to 4 x 6 in); "
        f"12 birch peg discs. Title {T_CAP} mm, name {info['name_cap']} mm caps (Outfit SemiBold). Narrowest stroke "
        f"{ms:.2f} mm, narrowest gap {mg:.2f} mm, narrowest web {mw:.2f} mm. Billed engraving {eng:.2f} sq in.\n\n"
        f"## Cost (costing.py rates, Ponoko only + $50 floor)\n\nFab ${v:.2f}; batch 10 ${c10:.2f}, margin "
        f"**{(PRICE - c10) / PRICE * 100:.1f}%**; single ${c1:.2f}. Long ({name_line(LONG['name'])} / "
        f"{LONG['title']}): fab ${vl:.2f}, batch 10 ${cl:.2f}, {(PRICE - cl) / PRICE * 100:.1f}%. "
        f"EXTRAS = {EXTRAS}.\n")
    return prod
