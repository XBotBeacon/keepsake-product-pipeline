"""Niche kit (2026-12, dog-sport competitors: agility titles and ribbons): dog sport title brag board.

Concept: 09_Ideabook/image_queue/out/concept/dog-sport-title-board/main.png: a landscape birch board (about
300 x 200 mm) engraved with the dog's name and breed ("JUNO" / "BORDER COLLIE") beside a leaping border collie
clearing an agility bar jump; a row of title slots below (one walnut title tile "NOVICE AGILITY 2026" pushed in,
the rest empty, waiting for more titles); a walnut ribbon bar with pegs along the bottom edge.

Distinct from grandparents-brag-board, pr-board, medal-hanger and race-medal-bib-pr-hanger (photo / PR /
medal displays, no slot-in tiles) and chess-rating-ladder (rating tabs on a ladder): here the hero is a dog-sport
title row with push-in walnut title tiles plus ribbon pegs.

Parts (4 laser parts, 2 materials, 1 vendor: Ponoko):
  board     birch 3, 240 x 160 mm, R8 corners. Name + breed engraved; 4 title windows with thumb notches; 4 peg
            holes.                                                                                     (Ponoko)
  dog_jump  walnut 3.2, one piece: leaping collie + bar jump (2 uprights, plain bar), traced from the
            concept (perspective-corrected, colour-thresholded, potrace). Glued on the board.         (Ponoko)
  tile      walnut 3.2, 48 x 31 mm title tile, title (1-2 lines) + year engraved; pushes into a window. (Ponoko)
  rail      walnut 3.2, 220 x 12 mm ribbon bar; 4 peg holes.                                       (Ponoko)
Bought: 4 birch axle pegs (ribbon pegs), a self-adhesive felt strip that closes the back of the title windows,
glue, felt dots, a sawtooth hanger. Customer assembles; nothing is assembled by us.

Step 0 simplifications (BUILD_NOTES): the dog + jump is a raised walnut cut piece instead of engraving (half the
billed cost), text is ~50% of the concept's size, 4 equal title slots instead of 1 wide + 4 narrow, the window
backing is a bought felt strip instead of a second birch layer, board 240 x 160 instead of 300 x 200,
4 ribbon pegs instead of 6, plain jump bar (no cut-through stripes).

World: board centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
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
from trace_art import art  # noqa: E402

SLUG = "dog-sport-title-board"
NAME, BREED = "JUNO", "BORDER COLLIE"
TITLE1, TITLE2, YEAR = "NOVICE", "AGILITY", "2026"      # concept tile: "NOVICE AGILITY 2026"

MB, MW = "birch_3", "walnut_3"
tb, tw = T(MB), T(MW)
FONT = "clean_bold"     # geom.FONTS key: Outfit SemiBold (OFL), a round heavy grotesque like the concept

# ------------------------------------------------------------------ dimensions (mm)
BW, BH, BR = 240.0, 160.0, 8.0  # concept "about 300 x 200"; 0.8 scale to fit the Step 0 budget
S = BW / 300.0                  # concept frame (300 x 200, rectified) -> board

# name + breed block (left), concept caps 50 / 17 mm; reduced to keep the billed engraving inside budget
NAME_CAP, NAME_W = 20.0, 100.0  # cap, max width (long names shrink, never under 6 mm)
BREED_CAP, BREED_W = 8.0, 100.0
TEXT_X = 13.0                   # left margin of the text block (concept 15.5 mm on 300)
TEXT_GAP = 7.0                  # name baseline -> breed cap top
MIN_CAP = 6.0
MIN_STROKE = 2.0
BOLDS = (0.30, 0.40, 0.50, 0.60, 0.70, 0.80)

# dog + jump (concept: x 170-286, y 11-102 mm from the top-left of the 300 x 200 frame)
ART = "dog-sport-title-board/dog_jump"
ART_W = 117.5                   # traced group width at concept scale
ART_S = 0.72                    # piece scale vs the concept's 300 mm frame (S = 0.80 would be full size)
ART_RIGHT, ART_TOP = 229.0, 151.0   # right edge / top of the piece on the board
BAR_T = 6.0                     # jump bar thickness (rebuilt straight between the poles)
STRIPES = False                 # 3 cut-through bar stripes (+$0.43 cut; off to hold the margin)
STRIPE_L, STRIPE_H = 9.0, 3.2   # with STRIPES the bar is 7.6 mm so the webs stay 2.2 mm
SMOOTH = 1.02                   # opening radius on the traced outline: webs and tips >= 2.04 mm

# title slots (concept row y 115-155 from the top, 1 wide filled + 4 narrow; here 4 equal)
N_SLOTS = 4
SLOT_W, SLOT_H, SLOT_R = 48.0, 31.0, 2.0
ROW_X0, ROW_X1 = 10.0, 230.0
ROW_Y = 36.0                    # bottom of the windows
NOTCH_W, NOTCH_H = 10.0, 3.0    # thumb notch under each window (pry a tile out)
TILE_FIT = 0.05                 # tile drawn 0.05 mm bigger per side than its window: snug push fit after kerf
TILE_CAP = 6.0                  # tile text cap
TILE_TXT_W = 40.0               # max line width on the tile
TILE_GAP = 2.4                  # between tile lines

# ribbon rail (concept y 167-185 from the top, pegs hang to 194)
RAIL_X0, RAIL_X1, RAIL_H, RAIL_Y = 10.0, 230.0, 12.0, 13.0     # RAIL_Y = bottom edge of the rail
N_PEGS, PEG_D = 4, 5.6          # 7/32 in axle-peg shaft holes; 4 pegs ~55 mm apart suit 60-80 mm rosettes
PEG_HEAD_R, PEG_HEAD_H, PEG_LEN = 5.2, 4.8, 27.0

PRICE = 62
# EXTRAS (ESTIMATES): wood-glue sachet 0.30, 4 felt dots 0.20, sawtooth hanger 0.15, 4 birch axle pegs
# 7/32 x 1-1/16 in 0.32, self-adhesive beige felt strip 40 x 230 mm 0.30, flat mailer ~280 x 200 + card 2.00
HW_COST = 1.27
BOX = 2.00
EXTRAS = (round(HW_COST + BOX, 2),
          "glue sachet, 4 felt dots, sawtooth hanger, 4 birch axle pegs, felt strip, 280 x 200 mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

PONOKO_MIN = 50.0      # Ponoko per-order floor (task rule 2026-12-15)
PONOKO = ("walnut", "birch")   # Ponoko-only: Pololu closed to new laser projects through the end of 2026


# ------------------------------------------------------------------ helpers
def min_stroke(geom, lo=0.5, hi=1.8):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses
    nothing but corner tips (< 0.6 mm^2 pieces). Same test as kit_academy_class_plaque."""
    if geom is None or geom.is_empty:
        return 99.0

    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


def fit_cap(s, cap, max_w):
    """Shrink-to-fit cap height (same rule as personalize.effective_cap with fit = shrink)."""
    w = G.text_width(s, FONT, cap)
    return cap * min(1.0, max_w / w) if w > 0 else cap


def _bold_line(s, cap, x, y, align):
    """One line, baseline at y, emboldened just enough for >= 2 mm strokes."""
    g0 = G.text(s, FONT, cap, x=x, y=y, align=align)
    for b in BOLDS:
        g = g0.buffer(b, join_style=1)
        if min_stroke(g) >= MIN_STROKE + 0.03:
            return g
    raise ValueError(f"line '{s}': strokes stay under {MIN_STROKE} mm")


# ------------------------------------------------------------------ board
def windows():
    """Title windows (with thumb notches) in board coords, left to right."""
    gap = (ROW_X1 - ROW_X0 - N_SLOTS * SLOT_W) / (N_SLOTS - 1)
    out = []
    for i in range(N_SLOTS):
        x = ROW_X0 + i * (SLOT_W + gap)
        w = G.rrect(SLOT_W, SLOT_H, SLOT_R, x, ROW_Y)
        n = G.rect(NOTCH_W, NOTCH_H + 0.5, x + (SLOT_W - NOTCH_W) / 2, ROW_Y - NOTCH_H)
        out.append(unary_union([w, n]).buffer(0.4, join_style=1).buffer(-0.4, join_style=1))
    return out


def window_xy(i):
    gap = (ROW_X1 - ROW_X0 - N_SLOTS * SLOT_W) / (N_SLOTS - 1)
    return ROW_X0 + i * (SLOT_W + gap), ROW_Y


def peg_x():
    """Peg centres along the rail (board coords)."""
    span = RAIL_X1 - RAIL_X0 - 2 * 22.0
    return [RAIL_X0 + 22.0 + i * span / (N_PEGS - 1) for i in range(N_PEGS)]


def rail_cy():
    return RAIL_Y + RAIL_H / 2


def board_shape():
    b = G.rrect(BW, BH, BR)
    holes = [G.circle(x, rail_cy(), PEG_D / 2, 32) for x in peg_x()]
    return b.difference(unary_union(windows() + holes))


def text_geom(name=NAME, breed=BREED):
    """Name + breed, left-aligned, block centred on the dog piece's height band."""
    name, breed = (name or "").upper(), (breed or "").upper()
    nc = fit_cap(name, NAME_CAP, NAME_W)
    bc = fit_cap(breed, BREED_CAP, BREED_W) if breed else 0.0
    for c, s in ((nc, name), (bc, breed)):
        if s and c < MIN_CAP - 1e-6:
            raise ValueError(f"line '{s}' too long: letters would be {c:.1f} mm (< {MIN_CAP} mm)")
    block = nc + (TEXT_GAP + bc if breed else 0.0)
    top = BH - 26.0 - max(0.0, (NAME_CAP + TEXT_GAP + BREED_CAP - block) / 2)
    out = [_bold_line(name, nc, TEXT_X, top - nc, "left")]
    if breed:
        out.append(_bold_line(breed, bc, TEXT_X, top - nc - TEXT_GAP - bc, "left"))
    return unary_union(out), (nc, bc)


# ------------------------------------------------------------------ dog + jump (traced)
def _smooth(p, step=0.3, win=1.2):
    """Moving-average the traced outline along its length: removes the pixel wobble without moving the pose."""
    ring = p.exterior
    n = int(ring.length / step)
    pts = [ring.interpolate(i * ring.length / n).coords[0] for i in range(n)]
    h = int(win / step) // 2
    out = []
    for i in range(n):
        wp = [pts[(i + j) % n] for j in range(-h, h + 1)]
        out.append((sum(q[0] for q in wp) / len(wp), sum(q[1] for q in wp) / len(wp)))
    return Polygon(out).buffer(0)


def dog_jump():
    """One walnut piece in board coords: collie + 2 uprights + a rebuilt, thickened striped bar."""
    g = art(ART, width=ART_W * ART_S, cx=0.0, cy=0.0, simplify=0.1)
    ps = sorted(G.polys(g), key=lambda p: -p.area)
    dog = ps[0]
    rest = ps[1:]
    bar = max(rest, key=lambda p: len(p.interiors) * 1000 + (p.bounds[2] - p.bounds[0]) / (p.bounds[3] - p.bounds[1]))
    ups = sorted([p for p in rest if p is not bar], key=lambda p: p.bounds[0])
    lu, ru = ups
    # bar centre line from its minimum rotated rectangle, extended to the two pole centres
    c = list(bar.minimum_rotated_rectangle.exterior.coords)[:4]
    e = sorted([((c[i][0] + c[(i + 1) % 4][0]) / 2, (c[i][1] + c[(i + 1) % 4][1]) / 2,
                 LineString([c[i], c[(i + 1) % 4]]).length) for i in range(4)], key=lambda q: q[2])[:2]
    (ax, ay, _), (bx, by, _) = sorted(e, key=lambda q: q[0])
    k = (by - ay) / (bx - ax)

    def pole_x(u):          # x of the pole's centre: middle of the upright's upper half
        x0, y0, x1, y1 = u.bounds
        top = u.intersection(G.rect(x1 - x0 + 2, (y1 - y0) / 2, x0 - 1, (y0 + y1) / 2))
        return top.centroid.x
    lx, rx = pole_x(lu), pole_x(ru)
    line = LineString([(lx, ay + k * (lx - ax)), (rx, ay + k * (rx - ax))])
    bar2 = line.buffer((7.6 if STRIPES else BAR_T) / 2, cap_style=2)
    # stripes: centred on the traced stripe holes, along the bar
    stripes = []
    import math
    ang = math.degrees(math.atan(k))
    for h in (bar.interiors if STRIPES else []):
        cx, cy = Polygon(h).centroid.coords[0]
        cy = ay + k * (cx - ax)
        r = G.rect(STRIPE_L, STRIPE_H, cx - STRIPE_L / 2, cy - STRIPE_H / 2)
        stripes.append(affinity.rotate(r, ang, origin=(cx, cy)))
    sm = [_smooth(G.drop_small_holes(p, 20.0)) for p in (dog, lu, ru)] + [bar2]
    piece = unary_union(sm)
    # bridge the near-touches only (dog paws -> bar / left pole): keep the closing's added bits that join two
    # different pieces, so the mouth and fur notches elsewhere stay open
    added = piece.buffer(1.4, join_style=1).buffer(-1.4, join_style=1).difference(piece)
    bridges = [q for q in G.polys(added) if q.area > 0.05 and sum(q.distance(p) < 0.02 for p in sm) >= 2]
    piece = unary_union([piece] + [q.buffer(0.05) for q in bridges])
    piece = piece.buffer(-SMOOTH, join_style=1).buffer(SMOOTH, join_style=1)      # no web / tip under 2 mm
    piece = max(G.polys(piece), key=lambda q: q.area)
    if stripes:
        piece = piece.difference(unary_union(stripes))
        piece = max(G.polys(piece), key=lambda q: q.area)
    x0, y0, x1, y1 = piece.bounds
    return affinity.translate(piece, ART_RIGHT - x1, ART_TOP - y1).simplify(0.05)


# ------------------------------------------------------------------ tile
def tile_lines(title1, title2, year):
    return [s.upper() for s in (title1, title2, year) if s and s.strip()]


def tile_shape():
    w = G.rrect(SLOT_W + 2 * TILE_FIT, SLOT_H + 2 * TILE_FIT, SLOT_R + TILE_FIT)
    return w


def tile_engrave(title1=TITLE1, title2=TITLE2, year=YEAR):
    lines = tile_lines(title1, title2, year)
    if not lines:
        raise ValueError("title tile needs at least one line")
    cap = min(fit_cap(s, TILE_CAP, TILE_TXT_W) for s in lines)
    if cap < MIN_CAP - 1e-6:
        raise ValueError(f"tile line too long: letters would be {cap:.1f} mm (< {MIN_CAP} mm)")
    n = len(lines)
    block = n * cap + (n - 1) * TILE_GAP
    if block > SLOT_H - 6.0:
        raise ValueError("tile text block too tall")
    cx = (SLOT_W + 2 * TILE_FIT) / 2
    top = (SLOT_H + 2 * TILE_FIT) / 2 + block / 2
    out = [_bold_line(s, cap, cx, top - cap - i * (cap + TILE_GAP), "center") for i, s in enumerate(lines)]
    return unary_union(out)


# ------------------------------------------------------------------ rail
def rail_shape():
    r = G.rrect(RAIL_X1 - RAIL_X0, RAIL_H, RAIL_H / 2 - 0.01)
    holes = [G.circle(x - RAIL_X0, RAIL_H / 2, PEG_D / 2, 32) for x in peg_x()]
    return r.difference(unary_union(holes))


# ------------------------------------------------------------------ assembly
LEAN = 10.0


def build(name=NAME, breed=BREED, title1=TITLE1, title2=TITLE2, year=YEAR):
    board = board_shape()
    eng, caps = text_geom(name, breed)
    dj = dog_jump()
    tile_eng = tile_engrave(title1, title2, year)
    if not board.buffer(-8.0).contains(eng):
        raise ValueError("engraving runs within 8 mm of the board edge")
    if dj.buffer(4.0).intersects(eng):
        raise ValueError("name / breed runs under the dog")
    if not board.buffer(-5.0).contains(dj):
        raise ValueError("dog piece overhangs the board")
    win = unary_union(windows())
    if dj.buffer(4.0).intersects(win) or eng.buffer(4.0).intersects(win):
        raise ValueError("dog or text runs into the title windows")
    x0 = -BW / 2
    tx, ty = window_xy(0)
    parts = [
        Part("board", MB, board, engrave=eng, poses=[upright(x0, 0.0, 0.0)],
             note="Birch 3 board: name + breed engraved (top face), 4 title windows, 4 peg holes."),
        Part("dog_jump", MW, affinity.translate(dj, -dj.bounds[0], -dj.bounds[1]),
             poses=[upright(x0 + dj.bounds[0], -tb, dj.bounds[1])],
             note="Walnut 3.2 leaping collie + bar jump, one piece. Glue to the board."),
        Part("tile", MW, tile_shape(), engrave=tile_eng,
             poses=[upright(x0 + tx - TILE_FIT, 0.0, ty - TILE_FIT)],
             note="Walnut 3.2 title tile, title + year engraved. Pushes into a title window."),
        Part("rail", MW, rail_shape(), poses=[upright(x0 + RAIL_X0, -tb, RAIL_Y)],
             note="Walnut 3.2 ribbon bar. Glue to the board, holes over the board's peg holes."),
    ]
    comps = []
    rw = ROW_X1 - ROW_X0 + 8.0
    comps.append(Component("felt_strip", "box", (rw, 1.2, SLOT_H + 10.0), "pine",
                           [Pose((x0 + ROW_X0 - 4.0, 0.0, ROW_Y - 6.0))],
                           note="included: self-adhesive beige felt strip, closes the back of the title windows"))
    for i, x in enumerate(peg_x()):
        comps.append(Component(f"peg_shaft_{i}", "cyl", (PEG_D / 2 - 0.05, PEG_LEN - PEG_HEAD_H), "birch",
                               [Pose((x0 + x, 0.0, rail_cy()), (90, 0, 0))], note="included: birch axle peg"))
        comps.append(Component(f"peg_head_{i}", "cyl", (PEG_HEAD_R, PEG_HEAD_H), "birch",
                               [Pose((x0 + x, -(PEG_LEN - PEG_HEAD_H), rail_cy()), (90, 0, 0))],
                               note="included: birch axle peg head"))
    comps.append(Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                           [Pose((-20.0, 0.0, BH - 28.0))], note="included: self-adhesive sawtooth hanger"))
    return parts, comps, caps


# ------------------------------------------------------------------ cost (costing.py method, Ponoko route + floor)
def _route(mat):
    return "Ponoko" if mat.startswith(PONOKO) else costing.RATES[mat][0]


def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        mat = (maxx - minx) / 25.4 * (maxy - miny) / 25.4 / 144 * costing.WASTE * sqft
        cut_in = (p.shape.boundary.length + sum(ln.length for ln in p.open_cuts)) / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, route=_route(p.material), mat=mat, cut_in=cut_in,
                         cut=cut_in * cut_rate, eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN,
                         sqin=(maxx - minx) * (maxy - miny) / 645.16))
    return rows


def unit_cost(parts, n, price, box_=BOX, hw=HW_COST):
    """Unit cost for an order of n kits: Ponoko floor $50 per order."""
    by = {}
    for r in cost_rows(parts):
        by[r["route"]] = by.get(r["route"], 0.0) + r["mat"] + r["cut"] + r["eng"]
    mins = {"Pololu": costing.ROUTE_MIN["Pololu"], "Ponoko": PONOKO_MIN}
    fab = sum(max(v * n, mins.get(rt, 0.0)) for rt, v in by.items()) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab + hw + box_ + fee, by


NOTES = """Niche list: dog-sport competitors, agility first (title and ribbon displays; trials run year-round, new titles all season, Christmas and "titled" milestones). Comparables: ribbon hangers and brag boards US$30-70 (build_priority_43: median used **$50**, ceiling +25% = $62.50). Price ${price} (+{over:.0f}%), an estimate.

**Design.** Birch 3 board {bw:.0f} x {bh:.0f} mm (R8 corners): name + breed engraved on the left; a raised walnut 3.2 leaping border collie clearing a bar jump ({dw:.0f} x {dh:.0f} mm, one piece) traced from the approved concept itself (perspective-corrected, colour-thresholded, potrace; no Codex, no image API); a row of {ns} title windows ({sw:.0f} x {sh:.0f} mm, thumb notch under each) closed at the back by a self-adhesive felt strip; one walnut title tile pushed into the first window; a walnut ribbon bar with 4 birch axle pegs for ribbons. Text: Outfit SemiBold (geom.FONTS "clean_bold", OFL), caps {caps} mm (tile {tcap:.1f} mm), emboldened until every stroke is >= 2 mm. Measured narrowest engraved stroke: board **{ms:.2f} mm**, tile **{mst:.2f} mm** (`min_stroke()`, morphological opening test).

**Vendor split.** Ponoko only, one order and one shipment: birch board, walnut dog/jump, tile and rail (Pololu is closed to new laser projects through the end of 2026). Birch and engraving are costed at costing.py's Pololu-route rates as a stand-in for Ponoko's (not verified); walnut at costing.py's walnut_3 ESTIMATE rate. Ponoko parts cost ${pon:.2f} a unit, far above the $5 a unit at which the $50 floor binds at batch 10 (a single unit carries the whole $50).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> name, breed, title lines, year -> `personalize.py --csv` writes the personalised board + tile files and the packing slip | Store automation (`personalize.py`) | Only the board and tile change per order; the dog/jump and rail never change. Long lines shrink to fit; under 6 mm letters or a stroke under 2 mm goes to NEEDS_REVIEW.csv |
| Cut + engrave the birch board and walnut tile; cut the walnut dog/jump and rail | Fabricator: Ponoko (one order) | Off the laser finished; no stain, no paint. Pololu closed to new laser work through 2026 |
| Axle pegs, felt strip, glue sachet, felt dots, sawtooth hanger, mailer + card | Hardware supplier, drop-shipped to the packer (or Ponoko packs) | Stock catalogue items; the felt strip must be bought pre-cut (40 x 230 mm) |
| Glue the dog/jump and rail, push in the pegs, stick the felt strip, push in the tile | Customer (~10 min + 1 h glue) | Placement guide in the assembly steps |
| Remaining Andrew touch | None in the routine flow (one vendor, drop-shipped hardware) | Hardware must reach the packer: have Ponoko pack it, or ship hardware separately to the customer |
"""


@product
def dog_sport_title_board():
    parts, comps, caps = build()
    board, dj, tile, rail = parts
    ms, mst = min_stroke(board.engrave), min_stroke(tile.engrave)
    assert ms >= MIN_STROKE and mst >= MIN_STROKE, f"engraved stroke {ms:.2f} / {mst:.2f} mm < {MIN_STROKE} mm"
    dx = dj.poses[0].loc[0] + BW / 2
    dz = dj.poses[0].loc[2]
    dw, dh = dj.shape.bounds[2], dj.shape.bounds[3]
    tcap = min(fit_cap(s, TILE_CAP, TILE_TXT_W) for s in tile_lines(TITLE1, TITLE2, YEAR))
    prod = Product(
        SLUG, "Dog Sport Title Board", PRICE, "pet",
        f"Dog-sport title brag board, {BW:.0f} x {BH:.0f} x {tb + tw:.1f} mm ({BW / 25.4:.1f} x {BH / 25.4:.1f} in) "
        f"plus 22 mm ribbon pegs: birch board engraved \"{NAME}\" / \"{BREED}\" beside a raised walnut collie "
        f"clearing an agility jump, {N_SLOTS} title slots with one walnut title tile (\"{TITLE1} {TITLE2} {YEAR}\") "
        f"pushed in and three waiting for more, and a walnut ribbon bar with 4 pegs. Hangs on the wall or leans "
        f"on a shelf.",
        parts, components=comps, camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["4 birch toy axle pegs, 7/32 in shaft x 1-1/16 in (ribbon pegs)",
                  "Self-adhesive beige felt strip, 40 x 230 mm, pre-cut (backs the title windows)",
                  "Wood glue sachet (~3 ml)",
                  "4 clear felt bumper dots (back corners, wall-safe)",
                  "Self-adhesive sawtooth hanger (wall display)"],
        assembly=[
            "Lay the birch board face down. Peel the felt strip and stick it across the back of the row of four "
            "title windows, so every window has a felt floor. Turn the board face up.",
            f"Dry-fit the walnut dog-and-jump piece at the top right: its right edge {BW - dx - dw:.0f} mm in from "
            f"the right edge of the board, its top {BH - dz - dh:.0f} mm below the top edge. Mark the two jump "
            f"feet lightly in pencil, glue the piece (thin layer, 3 mm clear of the edges) and press it in place.",
            "Glue the walnut ribbon bar along the bottom, lining up its four peg holes over the board's four peg "
            "holes. Push a toothpick through each hole to keep them "
            "lined up while the glue sets; wipe off squeeze-out; leave 1 hour under a book.",
            "Put a drop of glue on the shaft of each axle peg and push it through the bar and board until the "
            "shaft end is flush with the back.",
            "Push the engraved title tile into the first window (thumb notch at the bottom). New titles: order "
            "another tile and push it into the next empty window; lift a tile out with a fingernail in the notch.",
            "Wall: stick the sawtooth hanger centred on the back, about 28 mm below the top edge. Shelf: stick "
            "the felt dots on the back near the bottom and lean it against the wall. Hang ribbons on the pegs.",
        ],
        sample_text=f"{NAME} / {BREED} / tile: {TITLE1} {TITLE2} {YEAR}",
        personalization="Dog's name (shrinks to fit 100 mm), breed, title tile: up to two title lines "
                        "(e.g. NOVICE / AGILITY, MACH / 2, RALLY / NOVICE) and the year. No club, registry or "
                        "organisation logos.",
    )
    prod._hw_cost = HW_COST
    c10, by = unit_cost(parts, 10, PRICE)
    c1, _ = unit_cost(parts, 1, PRICE)
    prod.process_notes = (
        NOTES.format(price=PRICE, over=(PRICE / 50.0 - 1) * 100, bw=BW, bh=BH, dw=dw, dh=dh, ns=N_SLOTS,
                     sw=SLOT_W, sh=SLOT_H, caps="/".join(f"{c:.1f}" for c in caps), tcap=tcap, ms=ms, mst=mst,
                     pon=by.get("Ponoko", 0.0))
        + f"\n## Cost (costing.py rates, Ponoko route + $50 floor)\n\nUnit cost batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE}; single unit ${c1:.2f}. EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod
