"""Niche kit (2026-12, kids' fishing milestones: Father's Day / summer 2027): first fish record plaque.

Concept: 09_Ideabook/image_queue/out/concept/first-fish-record-plaque/main.png: a landscape birch board (about
350 x 200 mm) engraved "MY FIRST FISH" across the top, a raised walnut largemouth bass silhouette in the middle,
and "LIAM  AGE 5" / "LAKE HOPE  12 IN" engraved below.

Distinct from fishing-trophy (standing leaping-bass trophy with splash and lure) and fishing-lure-board (bought
walnut plaque with lure hooks): here the hero is a flat kids' first-catch record plaque, birch with a raised walnut
fish, personalised with the child's name, age, lake and fish length.

Parts (2 laser parts, 2 materials, 1 vendor: Ponoko, one order):
  board  birch 3, 220 x 125 mm, R8 corners. Headline + name/age line + place/length(/date) line engraved. (Ponoko)
  fish   walnut 3.2, ~160 x 55 mm largemouth bass, traced from the concept (perspective-corrected,
         colour-thresholded, potrace). Cut-through eye (gill slot optional, GILL flag). Glued on.      (Ponoko)
Bought: glue sachet, 4 felt dots, sawtooth hanger. Customer glues the fish on; nothing is assembled by us.

Step 0 simplifications (BUILD_NOTES): board 220 x 125 instead of ~350 x 200 (0.63 scale), headline 9.5 mm and
personal lines 10.3 mm caps (concept ~30 / 18 mm; under ~10 mm the 2 mm strokes close the A / E / 5 gaps), the
fish is a raised cut piece (no engraved fin rays, gill lines or scales), cut-through eye. Price $41 (not $39).

World: board centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import os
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
from trace_art import art  # noqa: E402

SLUG = "first-fish-record-plaque"
HEADLINE = "MY FIRST FISH"
NAME, AGE, PLACE, LENGTH, DATE = "LIAM", "5", "LAKE HOPE", "12 IN", ""     # concept text
SEP = "  "                      # double space between items on a line, like the concept

MB, MW = "birch_3", "walnut_3"
tb, tw = T(MB), T(MW)
FONT = "clean_bold"             # geom.FONTS: Outfit SemiBold (OFL), round heavy grotesque like the concept

# ------------------------------------------------------------------ dimensions (mm)
BW, BH, BR = 220.0, 125.0, 8.0  # concept ~350 x 200 (rectified); 0.63 scale for the Step 0 budget
HEAD_CAP, HEAD_TOP = 9.5, 10.0      # headline cap, gap from the board top to the cap top
L2_CAP, L2_W, L2_BASE = 10.3, 112.0, 26.3  # name + age line: cap, max width, baseline
L3_CAP, L3_W, L3_BASE = 10.3, 136.0, 11.0 # place + length (+ date) line
TRACK = 1.0                     # letter spacing (mm): keeps the gaps between letters >= 1.5 mm
MIN_CAP = 10.3                  # personal lines never shrink: under 10.3 mm the 2 mm strokes close 4 / 5 / A / E gaps
MIN_STROKE = 2.0
MIN_GAP = 1.5                   # inner gaps (counters, arm gaps, letter spacing) >= 1.5 mm
BOLDS = tuple(i * 0.01 for i in range(5, 61))

# fish (traced; px coordinates of the concept rectified to 350 x 200 mm at 6 px/mm)
ART = "first-fish-record-plaque/bass"
FISH_L = 160.0                  # nose to tail (concept 288 mm on 350; 0.56 x)
FISH_Y = 41.0                   # bottom of the fish on the board
FISH_DX = 0.0                   # fish centre offset from the board centre
PX_X0, PX_Y0, PX_W, PX_H = 178.0, 243.3, 1729.4, 599.7     # fish bbox in the rectified concept (px, rows down)
EYE_PX, EYE_D = (467.0, 433.0), 5.0
GILL = False                    # one cut-through gill line (the concept's outer gill arc)
GILL_PX = [(718, 400), (752, 445), (768, 495), (760, 545), (725, 600), (665, 650), (600, 682), (550, 695)]
GILL_W = 2.2
SMOOTH = 1.02                   # opening radius on the traced outline: webs and tips >= 2.04 mm

PRICE = 41
# EXTRAS (ESTIMATES): wood-glue sachet 0.30, 4 felt dots 0.20, sawtooth hanger 0.15, flat kraft mailer
# ~260 x 160 with stiffener + printed card 1.80
HW_COST = 0.65
BOX = 1.80
EXTRAS = (round(HW_COST + BOX, 2), "glue sachet, 4 felt dots, sawtooth hanger, 260 x 160 flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

PONOKO_MIN = 50.0               # Ponoko per-order floor (task rule 2026-12-15)


# ------------------------------------------------------------------ measuring
def min_stroke(geom, lo=0.5, hi=1.8):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses
    nothing but corner tips (< 0.6 mm^2 pieces). Same test as kit_dog_sport_title_board."""
    if geom is None or geom.is_empty:
        return 99.0

    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


def min_gap(geom, lo=0.3, hi=3.0):
    """Narrowest unengraved gap inside the lettering (mm): counters (A, O, P, R), the gaps between arms (E, F, S)
    and between letters. Same opening test as min_stroke, run on the un-engraved area around each line."""
    if geom is None or geom.is_empty:
        return 99.0
    around = unary_union([G.rect(q.bounds[2] - q.bounds[0] + 8, q.bounds[3] - q.bounds[1] + 8,
                                 q.bounds[0] - 4, q.bounds[1] - 4) for q in G.polys(geom.buffer(3.0))])
    return min_stroke(around.difference(geom), lo, hi)


def min_web(piece, lo=0.8, hi=3.0):
    """Narrowest material web / tip of a cut piece (opening test with 0.6 mm^2 corner allowance)."""
    return min_stroke(piece, lo, hi)


# ------------------------------------------------------------------ text
def fit_cap(s, cap, max_w):
    w = G.text_width(s, FONT, cap) + TRACK * max(len(s) - 1, 0)
    return cap * min(1.0, max_w / w) if w > 0 else cap


def _bold_line(s, cap, x, y):
    """One centred line, baseline at y, emboldened just enough for >= 2 mm strokes (inner gaps stay >= 1.5)."""
    g0 = G.text(s, FONT, cap, x=x, y=y, align="center", tracking=TRACK)
    for b in BOLDS:
        g = g0.buffer(b, join_style=1)
        if min_stroke(g) >= MIN_STROKE:
            if min_gap(g) < MIN_GAP:
                raise ValueError(f"line '{s}': inner gaps close up under {MIN_GAP} mm at {cap:.1f} mm caps")
            return g
    raise ValueError(f"line '{s}': strokes stay under {MIN_STROKE} mm")


def line2(name=NAME, age=AGE):
    s = (name or "").strip().upper()
    if age and str(age).strip():
        s += SEP + "AGE " + str(age).strip()
    return s


def line3(place=PLACE, length=LENGTH, date=DATE):
    return SEP.join(x.strip().upper() for x in (place, length, date) if x and x.strip())


def text_geom(name=NAME, age=AGE, place=PLACE, length=LENGTH, date=DATE):
    l2, l3 = line2(name, age), line3(place, length, date)
    if not l2 or not l3:
        raise ValueError("name and place/length lines are required")
    c2, c3 = fit_cap(l2, L2_CAP, L2_W), fit_cap(l3, L3_CAP, L3_W)
    for c, s in ((c2, l2), (c3, l3)):
        if c < MIN_CAP - 1e-6:
            raise ValueError(f"line '{s}' too long: letters would be {c:.1f} mm (< {MIN_CAP} mm)")
    cx = BW / 2
    out = [_bold_line(HEADLINE, HEAD_CAP, cx, BH - HEAD_TOP - HEAD_CAP),
           _bold_line(l2, c2, cx, L2_BASE),
           _bold_line(l3, c3, cx, L3_BASE)]
    return unary_union(out), (HEAD_CAP, c2, c3)


# ------------------------------------------------------------------ fish (traced from the concept)
def _px(x, row):
    """Concept px (rectified, rows down) -> fish mm, fish bbox centred on (0, 0) as art() returns it."""
    s = FISH_L / PX_W
    return (x - PX_X0 - PX_W / 2) * s, -(row - PX_Y0 - PX_H / 2) * s


def _smooth(p, step=0.3, win=1.2):
    """Moving-average the traced outline along its length: removes the pixel wobble without moving the shape."""
    ring = p.exterior
    n = int(ring.length / step)
    pts = [ring.interpolate(i * ring.length / n).coords[0] for i in range(n)]
    h = int(win / step) // 2
    out = []
    for i in range(n):
        wp = [pts[(i + j) % n] for j in range(-h, h + 1)]
        out.append((sum(q[0] for q in wp) / len(wp), sum(q[1] for q in wp) / len(wp)))
    return Polygon(out).buffer(0)


def fish_shape():
    """Walnut bass in board coords: traced outline, opened for >= 2 mm webs, eye hole + gill slot cut through."""
    g = art(ART, width=FISH_L, cx=0.0, cy=0.0, simplify=0.1)
    p = Polygon(max(G.polys(g), key=lambda q: q.area).exterior)
    p = _smooth(p)
    p = p.buffer(-SMOOTH, join_style=1).buffer(SMOOTH, join_style=1)
    p = max(G.polys(p), key=lambda q: q.area)
    holes = [G.circle(*_px(*EYE_PX), EYE_D / 2, 40)]
    if GILL:
        holes.append(LineString([_px(*q) for q in GILL_PX]).simplify(0.05).buffer(GILL_W / 2, cap_style=1,
                                                                                    resolution=8))
    p = p.difference(unary_union(holes)).simplify(0.05)
    x0, y0, x1, y1 = p.bounds
    return affinity.translate(p, BW / 2 + FISH_DX - (x0 + x1) / 2, FISH_Y - y0)


def board_shape():
    return G.rrect(BW, BH, BR)


# ------------------------------------------------------------------ assembly
LEAN = 10.0


def build(name=NAME, age=AGE, place=PLACE, length=LENGTH, date=DATE):
    board = board_shape()
    eng, caps = text_geom(name, age, place, length, date)
    fish = fish_shape()
    if not board.buffer(-8.0).contains(eng):
        raise ValueError("engraving runs within 8 mm of the board edge")
    if fish.buffer(4.0).intersects(eng):
        raise ValueError("text runs under the fish")
    if not board.buffer(-8.0).contains(fish):
        raise ValueError("fish too close to the board edge")
    x0 = -BW / 2
    fx0, fy0 = fish.bounds[:2]
    parts = [
        Part("board", MB, board, engrave=eng, poses=[upright(x0, 0.0, 0.0)],
             note="Birch 3 board: MY FIRST FISH, name + age, place + length (+ date) engraved (top face)."),
        Part("fish", MW, affinity.translate(fish, -fx0, -fy0), poses=[upright(x0 + fx0, -tb, fy0)],
             note="Walnut 3.2 largemouth bass, eye cut through. Glue to the board."),
    ]
    comps = [Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                       [Pose((-20.0, 0.0, BH - 24.0))], note="included: self-adhesive sawtooth hanger")]
    return parts, comps, caps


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


# longest order that still fits: both lines fill their boxes (worst billed engraving)
LONG = dict(name="OWEN", age="12", place="LAKE TAHOE", length="9 IN", date="")        # both boxes ~full
LONG_DATE = dict(name="LIAM", age="5", place="POND", length="9 IN", date="2027")


@product
def first_fish_record_plaque():
    parts, comps, caps = build()
    board, fish = parts
    ms, mg, mw = min_stroke(board.engrave), min_gap(board.engrave), min_web(fish.shape)
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    assert mg >= MIN_GAP, f"inner gap {mg:.2f} mm < {MIN_GAP} mm"
    assert mw >= 2.0, f"fish web {mw:.2f} mm < 2 mm"
    fw, fh = fish.shape.bounds[2], fish.shape.bounds[3]
    fx = fish.poses[0].loc[0] + BW / 2
    prod = Product(
        SLUG, "First Fish Record Plaque", PRICE, "kids",
        f"Kids' first-fish record plaque, {BW:.0f} x {BH:.0f} x {tb + tw:.1f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): birch board engraved \"{HEADLINE}\" above a raised walnut largemouth bass "
        f"({fw:.0f} mm), with \"{line2()}\" / \"{line3()}\" below. Leans on a shelf or hangs on a wall.",
        parts, components=comps, camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (back corners, wall-safe)",
                  "Self-adhesive sawtooth hanger (wall display)"],
        assembly=[
            f"Lay the birch board face up. Dry-fit the walnut bass between the headline and the name line: "
            f"nose {fx:.0f} mm in from the left edge, belly {FISH_Y:.0f} mm above the bottom edge (centred left "
            f"to right). Mark the nose and tail lightly in pencil.",
            "Spread a thin layer of glue on the back of the fish, 3 mm clear of the edges and the eye "
            "hole, press it in place and wipe off any squeeze-out with a damp cloth.",
            "Put a book on top for 1 hour.",
            "Wall: stick the sawtooth hanger centred on the back, about 24 mm below the top edge. Shelf: stick "
            "the felt dots on the back corners and lean it against the wall. Indoor use only.",
        ],
        sample_text=f"{HEADLINE} / {line2()} / {line3()}",
        personalization=f"Child's name, age (optional), lake or place, fish length (e.g. 12 IN, 30 CM, 2 LB), "
                        f"date (optional, short: e.g. 2027 or 6/2027). Name + age share one line (up to "
                        f"{L2_W:.0f} mm, about 12 characters), place + length + date the other (up to {L3_W:.0f} mm, "
                        f"about 16 characters). Letters are a fixed {MIN_CAP} mm (bold 2 mm strokes "
                        f"need it, no shrinking); longer orders go to review.",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(parts, 10, PRICE)
    c1, _ = unit_cost(parts, 1, PRICE)
    rows = cost_rows(parts)
    lp = build(**LONG)[0]
    cl, vl = unit_cost(lp, 10, PRICE)
    ld = build(**LONG_DATE)[0]
    cd, vd = unit_cost(ld, 10, PRICE)
    eng = sum(r["eng_sqin"] for r in rows)
    prod.process_notes = (
        f"Niche list: kids' first-fish keepsakes (build_priority_43, market $28-45 est.; comparable wood fish "
        f"plaques ~$15-40). Price ${PRICE}, an estimate. Season: Father's Day / summer 2027.\n\n"
        f"Birch 3 board {BW:.0f} x {BH:.0f} mm, headline {caps[0]:.1f} mm caps, name line {caps[1]:.1f} mm, "
        f"place line {caps[2]:.1f} mm (Outfit SemiBold, OFL). Raised walnut 3.2 bass {fw:.0f} x {fh:.0f} mm "
        f"traced from the approved concept (no Codex, no image API). Narrowest engraved stroke {ms:.2f} mm, "
        f"narrowest inner gap {mg:.2f} mm, narrowest fish web {mw:.2f} mm. Billed engraving {eng:.2f} sq in.\n\n"
        f"## Cost (costing.py rates, Ponoko only + $50 floor)\n\n"
        f"Fab ${v:.2f}; unit cost batch 10 ${c10:.2f}, margin **{(PRICE - c10) / PRICE * 100:.1f}%**; single unit "
        f"${c1:.2f}. Long text ({line2(LONG['name'], LONG['age'])} / {line3(LONG['place'], LONG['length'])}): "
        f"fab ${vl:.2f}, batch 10 ${cl:.2f}, {(PRICE - cl) / PRICE * 100:.1f}%. With date "
        f"({line3(LONG_DATE['place'], LONG_DATE['length'], LONG_DATE['date'])}): fab ${vd:.2f}, "
        f"{(PRICE - cd) / PRICE * 100:.1f}%. EXTRAS = {EXTRAS}.\n")
    return prod
