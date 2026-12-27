"""Niche kit (2027-04, civic / municipal): key to the city display plaque (MODEL_QUEUE row 93, build_priority_70 rank 10).

Concept: 09_Ideabook/image_queue/out/concept/key-to-city-display-plaque/main.png: a rounded walnut plaque with a large
ornate gold mirror acrylic key laid across the top and, engraved below in bold capitals, KEY TO THE CITY /
PRESENTED TO / MARIA LOPEZ / 2027. Propped on a desk.

The key is a GENERIC ornate skeleton key drawn here from circles and rectangles: a lobed bow (three big lobes, each
with a heart cut-out pointing to the centre, a small fourth heart toward the shank, four small balls with round
holes, a quatrefoil flower cut in the middle), double collars at both ends of a long shank and a castle-notched bit. No city seal, crest, arms or logo.

Parts (3 laser parts, 4 pieces, 2 materials, 1 vendor: Ponoko, one order):
  back  walnut 3.2, 300 x 190, R25 corners. Title / PRESENTED TO / name / date engraved below the key (+ optional
        city line under the title).                                                                      (Ponoko)
  key   gold mirror acrylic 3 (acrylic_gold_3), 252 x 70 ornate key, glued on the front.                (Ponoko)
  foot  walnut 3.2 x 2, slot-in desk feet: the plaque's bottom edge drops into an angled slot and leans
        back 12 deg. Pull them off to hang it.                                                           (Ponoko)
Bought: glue sachet, 4 felt dots (under the feet), self-adhesive sawtooth hanger, printed placement card.
Display: DESK by default (two slot-in walnut feet, concept); WALL optional (self-adhesive sawtooth hanger centred on
the back, 20 mm below the top edge).

Lettering engine (glyph / run / flat_line / fit) copied from award_plaque_common.py via
kit_fencing_rating_letter_plaque.py (not imported); min_gap / min_stroke / min_web from kit_drive_safe_keychain.py.

World: plaque centred on x = 0; it stands in the feet leaning back LEAN deg, its rear-bottom edge at y = 0,
z = SLOT_Z; front toward -Y, desk at z = 0, mm.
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
from builders import T  # noqa: E402
from kit_drive_safe_keychain import min_gap, min_stroke, min_web  # noqa: E402,F401  (personalize hooks use these)
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "key-to-city-display-plaque"
TITLES = ("KEY TO THE CITY", "KEY TO THE TOWN", "KEY TO THE COUNTY")
TITLE, NAME, DATE, CITY = "KEY TO THE CITY", "Maria Lopez", "2027", ""          # concept text
PRESENTED = "PRESENTED TO"
LONG = dict(title="KEY TO THE COUNTY", name="Alexandra Okonkwo-Villanueva", date="May 2027",
            city="City of Rancho Santa Margarita")
LONG_SPEC = dict(title="KEY TO THE CITY", name="Alexandra Okonkwo-Villanueva", date="May 2027", city="")
PRICE = 119
MEDIAN, CEILING = 138.0, 208.0

MB, MK = "walnut_3", "acrylic_gold_3"      # both have costing.py rates (Pololu-route proxy for Ponoko)
tb, tk = T(MB), T(MK)

FONT = "clean_bold"                 # Outfit SemiBold, the award_plaque_common lettering

# ------------------------------------------------------------------ dimensions (mm)
BW, BH, BR = 300.0, 190.0, 25.0
EDGE = 12.0                         # engraving keeps this far inside the board edge
CLEAR = 6.0                         # engraving keeps this far from the key
KEY_X, KEY_Z = 53.0, 144.0          # bow centre on the board (board lower-left = 0, 0)
HANGER_DROP = 20.0

LEAN = 12.0                         # deg the plaque leans back in the feet
SLOT_Z = 6.0                        # plaque bottom edge height in the feet
SLOT_CLR = 0.15                     # slot clearance each side (3.2 walnut -> 3.5 slot)
FOOT_X = 105.0                      # foot centre lines at x = +-FOOT_X

MIN_STROKE, MIN_GAP, MIN_WEB, MIN_TEXT = 2.0, 1.5, 2.0, 6.0
STROKE_TARGET = 2.03
BOLDS = tuple(round(0.05 * i, 2) for i in range(0, 13))
GAP = 1.7
WORD = 0.28
RIGHT_OPEN, LEFT_OPEN = set("TFPLYVWAKX7'"), set("TYVWAJX'")
COND_SX = 0.8
SX_FIX = {"A": 1.0, "M": 0.88, "W": 0.88, "8": 0.88, "&": 1.0, "4": 1.1}
CAP_STEP = 0.25
TEXT_W = BW - 2 * EDGE

# line layouts: key, nominal cap, min cap, baseline at nominal cap, fit modes
LAYOUT4 = [("title", 18.0, 12.0, 78.0, ("wide", "cond")),
           ("presented", 10.0, 10.0, 63.0, ("wide",)),
           ("name", 23.0, 10.0, 35.0, ("wide", "cond")),
           ("date", 15.0, 10.0, 14.0, ("wide", "cond"))]
LAYOUT5 = [("title", 15.0, 12.0, 85.0, ("wide", "cond")),
           ("city", 10.0, 10.0, 70.0, ("wide", "cond")),
           ("presented", 10.0, 10.0, 55.0, ("wide",)),
           ("name", 18.0, 10.0, 32.0, ("wide", "cond")),
           ("date", 13.0, 10.0, 14.0, ("wide", "cond"))]

HW_COST = 0.65      # ESTIMATE: glue sachet 0.30, 4 felt dots 0.20, sawtooth hanger 0.15
BOX = 2.70          # ESTIMATE: 340 x 240 flat kraft mailer + stiffener 2.40, printed placement card 0.30
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, 340 x 240 flat mailer + "
          "placement card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0


# ------------------------------------------------------------------ lettering (copied from award_plaque_common.py)
def norm(s):
    return " ".join((s or "").upper().replace("’", "'").split())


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
        if min_stroke(gb) >= STROKE_TARGET:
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


def flat_line(s, cap, mode, cx, base):
    pieces, w = run(s, cap, mode)
    return affinity.translate(unary_union([g for _, g, _ in pieces]), cx - w / 2, base)


def candidates(cap, cmin, modes):
    out = [(cap, m) for m in modes]
    c = cap - CAP_STEP
    while c >= cmin - 1e-6:
        out.append((round(c, 2), modes[-1]))
        c -= CAP_STEP
    return out


def fit_line(key, s, cap, cmin, width, modes):
    for c, m in candidates(cap, cmin, modes):
        if line_width(s, c, m) <= width + 1e-6:
            return c, m
    raise ValueError(f"{key} '{s}' too long for the {width:.0f} mm line at >= {cmin:g} mm caps -> NEEDS_REVIEW")


# ------------------------------------------------------------------ shapes
def back_shape():
    return G.rrect(BW, BH, BR)


def _closing(g, r):
    return g.buffer(r, quad_segs=12).buffer(-r, quad_segs=12)


def _opening(g, r):
    return g.buffer(-r, quad_segs=12).buffer(r, quad_segs=12)


def _heart_hole(cx, cy, size, tip_deg):
    """Heart-shaped cut-out centred on (cx, cy), its tip pointing toward tip_deg."""
    h = G.heart(0.0, 0.0, size)                       # tip points -y
    return affinity.translate(affinity.rotate(h, tip_deg + 90.0, origin=(0, 0)), cx, cy)


@lru_cache(maxsize=None)
def key_shape():
    """Generic ornate skeleton key, bow centre at (0, 0), shank along +x. 252 x 70 mm."""
    lobes = [(0.0, 20.0, 270.0), (0.0, -20.0, 90.0), (-20.0, 0.0, 0.0)]       # (x, y, heart tip toward centre)
    balls = [(27.0 * math.cos(math.radians(a)), 27.0 * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]
    bow = unary_union([G.circle(0, 0, 21.0, 96)] + [G.circle(x, y, 15.0, 96) for x, y, _ in lobes]
                      + [G.circle(x, y, 7.0, 64) for x, y in balls] + [box(14.0, -8.0, 34.0, 8.0)])
    tip = 217.0
    shank = G.rrect(tip - 30.0, 11.0, 3.0, 30.0, -5.5)
    collars = [G.rrect(4.5, 19.0, 1.5, x, -9.5) for x in (36.0, 43.0, tip - 74.0, tip - 67.0)]
    bit = box(tip - 50.0, -36.0, tip - 4.0, 0.0)
    bit = bit.difference(box(tip - 41.0, -37.0, tip - 33.0, -25.0))           # castle notches
    bit = bit.difference(box(tip - 25.0, -37.0, tip - 17.0, -21.0))
    bit = bit.difference(box(tip - 10.0, -37.0, tip - 3.0, -29.0))           # stepped corner
    body = unary_union([bow, shank, bit] + collars)
    body = _closing(body, 1.5)
    holes = [_heart_hole(x, y, 16.0, f) for x, y, f in lobes]
    holes.append(_heart_hole(15.0, 0.0, 9.0, 180.0))                        # small heart toward the shank
    holes += [G.circle(x, y, 2.5, 48) for x, y in balls]
    holes.append(unary_union([G.circle(3.8 * math.cos(math.radians(a)), 3.8 * math.sin(math.radians(a)), 3.2, 48)
                              for a in (0, 90, 180, 270)] + [G.circle(0, 0, 3.0, 48)]))
    k = body.difference(unary_union(holes)).simplify(0.02)
    x0, y0 = k.bounds[:2]
    return affinity.translate(k, -x0, -y0), (-x0, -y0)           # shape at origin, bow centre in key coords


def key_on_board():
    k, (bx, by) = key_shape()
    return affinity.translate(k, KEY_X - bx, KEY_Z - by)


def board_text(title, name, date, city=""):
    title, city = norm(title), norm(city)
    if title not in TITLES:
        raise ValueError(f"title must be one of {', '.join(TITLES)}")
    vals = dict(title=title, presented=PRESENTED, name=norm(name), date=norm(date), city=city)
    layout = LAYOUT5 if city else LAYOUT4
    geo, caps = [], {}
    for key, cap, cmin, base, modes in layout:
        s = vals[key]
        if not s:
            raise ValueError(f"{key} is required")
        c, m = fit_line(key, s, cap, cmin, TEXT_W, modes)
        geo.append(flat_line(s, c, m, BW / 2, base + (cap - c) / 2))
        caps[key] = (c, m)
    return unary_union(geo), caps, vals


@lru_cache(maxsize=None)
def foot_shape():
    """Slot-in desk foot (side profile, local x = depth from the front, local y = height). The plaque's bottom edge
    drops into the angled slot; returns (shape, y offset of the plaque's rear-bottom edge in local x)."""
    s, c = math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN))

    def board_local(w0, w1, v0, v1):      # rectangle in plaque coords (w = thickness toward front, v = up the plaque)
        pts = [(w0, v0), (w1, v0), (w1, v1), (w0, v1)]
        return Polygon([(-w * c + v * s, SLOT_Z + w * s + v * c) for w, v in pts])   # world (Y, Z)

    t = tb
    base = box(-24.0, 0.0, 52.0, 9.0)
    lip = board_local(t + SLOT_CLR, t + SLOT_CLR + 7.0, -10.0, 11.0)
    rear = board_local(-SLOT_CLR - 7.0, -SLOT_CLR, -10.0, 34.0)
    under = board_local(-SLOT_CLR - 7.0, t + SLOT_CLR + 7.0, -10.0, 0.5)
    f = unary_union([base, lip, rear, under]).intersection(box(-60, 0, 80, 80))
    f = _opening(_closing(f, 6.0), 1.5)
    slot = board_local(-SLOT_CLR, t + SLOT_CLR, 0.0, 60.0)
    f = f.difference(slot).simplify(0.02)
    x0 = f.bounds[0]
    return affinity.translate(f, -x0, 0.0), -x0


# ------------------------------------------------------------------ build
def parts_for(title=TITLE, name=NAME, date=DATE, city=CITY):
    board = back_shape()
    key = key_on_board()
    eng, caps, vals = board_text(title, name, date, city)
    if not board.buffer(-EDGE + 1e-6).contains(eng):
        raise ValueError(f"engraving runs within {EDGE:g} mm of the board edge")
    if key.buffer(CLEAR).intersects(eng):
        raise ValueError("text runs into the key")
    if not board.buffer(-8.0).contains(key):
        raise ValueError("key runs off the board")
    ms, mg, mw = min_stroke(eng), min_gap(eng), min_web(key)
    mc = min(c for c, _ in caps.values())
    if ms < MIN_STROKE:
        raise ValueError(f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm")
    if mg < MIN_GAP:
        raise ValueError(f"engraved gap {mg:.2f} mm < {MIN_GAP} mm")
    if mw < MIN_WEB:
        raise ValueError(f"key web {mw:.2f} mm < {MIN_WEB} mm")
    if mc < MIN_TEXT - 1e-6:
        raise ValueError(f"text {mc:.1f} mm < {MIN_TEXT} mm")
    return board, key, eng, caps, vals, dict(stroke=ms, gap=mg, web=mw, text=mc)


def _lean_pose(x_left, u, v, w):
    """Pose of a part lying on the plaque at plaque coords (u, v) on the face at depth w (0 = rear face)."""
    a = math.radians(90.0 - LEAN)
    return Pose((x_left + u, v * math.cos(a) - w * math.sin(a), SLOT_Z + v * math.sin(a) + w * math.cos(a)),
                (90.0 - LEAN, 0.0, 0.0))


def build(title=TITLE, name=NAME, date=DATE, city=CITY):
    """Personalised parts (back, key, foot) + components + info. Raises ValueError -> NEEDS_REVIEW."""
    board, key, eng, caps, vals, meas = parts_for(title, name, date, city)
    x0 = -BW / 2
    kx0, kz0 = key.bounds[:2]
    fs, fy = foot_shape()
    parts = [
        Part("back", MB, board, engrave=eng, poses=[_lean_pose(x0, 0.0, 0.0, 0.0)],
             note=f"Walnut 3.2 back, {BW:.0f} x {BH:.0f}, R{BR:.0f} corners: title, PRESENTED TO, name and date "
                  f"engraved below the key (per order)."),
        Part("key", MK, affinity.translate(key, -kx0, -kz0), poses=[_lean_pose(x0 + kx0, 0.0, kz0, tb)],
             note=f"Gold mirror acrylic 3: generic ornate key, {key.bounds[2] - kx0:.0f} x {key.bounds[3] - kz0:.0f} "
                  f"mm. Glue on with its bow centre {KEY_X:.0f} mm from the left edge and {BH - KEY_Z:.0f} mm below "
                  f"the top edge (placement card)."),
        Part("foot", MB, fs, poses=[Pose((xc + tb / 2, -fy, 0.0), (90.0, 0.0, 90.0)) for xc in (-FOOT_X, FOOT_X)],
             note=f"Walnut 3.2 slot-in desk foot x 2: the plaque's bottom edge drops into the slot, "
                  f"{FOOT_X:.0f} mm either side of centre, and leans back {LEAN:.0f} deg."),
    ]
    hz = BH - HANGER_DROP - 4.0
    hp = _lean_pose(-20.0, 0.0, hz, -1.0)
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                       [Pose(hp.loc, (-LEAN, 0.0, 0.0))], note="included: self-adhesive sawtooth hanger (wall)")]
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


NOTES = """Niche list: civic / municipal awards (build_priority_70 rank 10, BUILD, $119 at ~62.5%, build by Apr 2027). Market: rosewood plaques with brass keys $68-208 (median ~${median:.0f}, ceiling ${ceil:.0f}). Price ${price}.

**Design.** A walnut 3.2 back ({bw:.0f} x {bh:.0f} mm, R{br:.0f}) carries a raised gold mirror acrylic key ({kw:.0f} x {kh:.0f} mm) across the top: a generic ornate skeleton key (lobed bow with four heart cut-outs, four small pierced balls and a quatrefoil centre; double collars; castle-notched bit). No seal, crest or logo. Below it, engraved in Outfit SemiBold capitals (award-plaque engine, per-glyph bolding to >= 2 mm strokes): the title ({tcap}), PRESENTED TO (10 mm), the name ({ncap}) and the date ({dcap}). An optional city line (10 mm, e.g. CITY OF SPRINGFIELD) goes under the title; the other lines then step down (title 15, name 18, date 13 mm). Nothing is engraved under 10 mm (10 mm is the smallest size at which every glyph keeps >= 1.5 mm counters).

**Display.** Desk (default, as the concept): two slot-in walnut feet; the plaque's bottom edge drops into their {slot:.1f} mm angled slots, {fx:.0f} mm either side of centre, and leans back {lean:.0f} deg (felt dots under the feet). Wall: pull the feet off; self-adhesive sawtooth hanger centred on the back, {hd:.0f} mm below the top edge (single 3.2 mm board: no keyhole).

**Vendor.** Ponoko only, one order (walnut back + 2 feet, gold mirror key), vendors {{"*": "Ponoko"}}. Costed at costing.py's Pololu-route rates as the Ponoko proxy (walnut_3 $8/sq ft, acrylic_gold_3 $9/sq ft, $0.15/in cut, $1/sq in engraving), feet counted x 2.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> title, name, date, optional city -> `personalize.py --csv` writes the back file (key and feet are standard files) and the packing slip | Store automation | Anything that fails the fit / stroke / gap / web / cost checks goes to NEEDS_REVIEW.csv |
| Cut + engrave walnut back, cut 2 walnut feet and the gold mirror key | Ponoko (one order) | Finished off the laser |
| Glue sachet, felt dots, sawtooth hanger, mailer, placement card | Hardware supplier, drop-shipped | Stock items; the card is generic (key outline position) |
| Glue the key on, stick felt dots / hanger, slot the feet on | Customer (~5 min + 1 h glue) | |
| Andrew touch | None in the routine flow | |
"""


@product
def key_to_city_display_plaque():
    parts, comps, info = build()
    back, key, foot = parts
    assert info["stroke"] >= MIN_STROKE and info["gap"] >= MIN_GAP and info["web"] >= MIN_WEB
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    lp, _, linfo = build(**LONG_SPEC)
    cl10, vl = unit_cost(lp, 10)
    l5, _, l5info = build(**LONG)
    c510, v5 = unit_cost(l5, 10)
    vals = info["vals"]
    caps = info["caps"]
    kw_, kh_ = key.shape.bounds[2], key.shape.bounds[3]
    prod = Product(
        SLUG, "Key to the City Display Plaque", PRICE, "corporate",
        f"Key to the city presentation plaque, {BW:.0f} x {BH:.0f} x {tb + tk:.1f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): rounded walnut back with a large raised gold mirror acrylic ornate key across the top "
        f"and \"{vals['title']}\" / \"{vals['presented']}\" / \"{vals['name']}\" / \"{vals['date']}\" engraved below. "
        f"Stands on a desk in two slot-in walnut feet or hangs on the wall.",
        parts, components=comps, camera="front_3q", stand="table", lean=0.0, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (under the feet)",
                  "Self-adhesive sawtooth hanger (wall display)",
                  "Printed placement card (generic): key outline in position, full size"],
        assembly=[
            "Peel the protective film off the back of the gold key only (keep the front film on until the end).",
            "Lay the walnut back face up and lay the placement card on it, edges together. Spread a thin film of "
            "glue on the back of the key, 3 mm in from its edges, slide the card out and press the key in place "
            f"(bow centre {KEY_X:.0f} mm in from the left edge, {BH - KEY_Z:.0f} mm down from the top). Put a "
            "book on it for 1 hour, then peel the front film off the gold.",
            "Desk: stick two felt dots under each foot, stand the feet up and drop the plaque's bottom edge into "
            f"their slots, {FOOT_X:.0f} mm either side of the centre; it leans back {LEAN:.0f} deg.",
            f"Wall: leave the feet off and stick the sawtooth hanger centred on the back, {HANGER_DROP:.0f} mm below "
            "the top edge. Indoor use only.",
        ],
        sample_text=f"{vals['title']} / {vals['presented']} / {vals['name']} / {vals['date']}",
        personalization="Title (KEY TO THE CITY, KEY TO THE TOWN or KEY TO THE COUNTY), name, date or year, "
                        "optional city line (e.g. CITY OF SPRINGFIELD); PRESENTED TO is fixed. Bold capitals; "
                        "the name is 23 mm caps, condensing / shrinking to 10 mm for long names.",
    )
    prod._hw_cost = HW_COST
    rows = cost_rows(parts)
    eng = sum(r["eng_sqin"] for r in rows)
    eng_l = sum(r["eng_sqin"] for r in cost_rows(lp))
    eng_5 = sum(r["eng_sqin"] for r in cost_rows(l5))

    def cs(k, cc=caps):
        return f"{cc[k][0]:g} mm {cc[k][1]}"
    tab = "\n".join(f"| {r['part']} | {r['qty']} | {r['material']} | ${r['mat']:.2f} | {r['cut_in']:.0f} in "
                    f"${r['cut']:.2f} | {r['eng_sqin']:.2f} sq in ${r['eng']:.2f} |" for r in rows)
    prod.process_notes = (
        NOTES.format(median=MEDIAN, ceil=CEILING, price=PRICE, bw=BW, bh=BH, br=BR, kw=kw_, kh=kh_,
                     tcap=cs("title"), ncap=cs("name"), dcap=cs("date"), slot=tb + 2 * SLOT_CLR, fx=FOOT_X,
                     lean=LEAN, hd=HANGER_DROP)
        + "\n## Parts cost (default)\n\n| Part | Qty | Material | Material | Cut | Engrave |\n|---|---|---|---|---|---|\n"
        + tab
        + f"\n\n## Cost (costing.py rates x quantity, Ponoko + $50 floor)\n\nDefault ({vals['title']} / "
          f"{vals['name']} / {vals['date']}): fab ${v:.2f}, unit batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%**; single unit ${c1:.2f} ({(PRICE - c1) / PRICE * 100:.1f}%). "
          f"Long (KEY TO THE CITY / ALEXANDRA OKONKWO-VILLANUEVA ({cs('name', linfo['caps'])}) / MAY 2027): fab "
          f"${vl:.2f}, unit ${cl10:.2f}, margin **{(PRICE - cl10) / PRICE * 100:.1f}%**. Long + city line "
          f"(KEY TO THE COUNTY / CITY OF RANCHO SANTA MARGARITA / same name and date): fab ${v5:.2f}, unit "
          f"${c510:.2f}, margin **{(PRICE - c510) / PRICE * 100:.1f}%**. Floor at batch 10: ${v * 10:.0f} / "
          f"${vl * 10:.0f} of parts per order vs $50 (not binding). Engraved {eng:.2f} sq in (long {eng_l:.2f}, "
          f"long + city {eng_5:.2f}). EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod


if __name__ == "__main__":
    k, bc = key_shape()
    print("key", [round(x, 1) for x in k.bounds], "bow", bc, "web", round(min_web(k), 2),
          "cut mm", round(k.boundary.length))
    fs, fy = foot_shape()
    print("foot", [round(x, 1) for x in fs.bounds], "web", round(min_web(fs), 2))
    print("fab_max", round(fab_max(), 2))
    for case in (dict(), LONG_SPEC, LONG, dict(title="KEY TO THE TOWN", name="Jo Li", date="2027")):
        p, _, info = build(**case)
        c10, v = unit_cost(p, 10)
        print(case or "default", {k: round(x, 2) for k, x in info.items() if k in ("stroke", "gap", "web", "text")},
              info["caps"])
        for r in cost_rows(p):
            print("   ", r["part"], r["qty"], f"mat {r['mat']:.2f} cut {r['cut_in']:.1f} in ${r['cut']:.2f} eng "
                  f"{r['eng_sqin']:.2f} sqin ${r['eng']:.2f}")
        print(f"   fab ${v:.2f}  unit10 ${c10:.2f}  margin {(PRICE - c10) / PRICE * 100:.1f}%  floor binding: "
              f"{v * 10 < PONOKO_MIN}")
