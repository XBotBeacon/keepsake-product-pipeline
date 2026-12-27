"""Niche kit (2026-12, batch 23, fire officer promotion / collar pinning): collar-pinning rank plaque.

Concept: 09_Ideabook/image_queue/out/concept/collar-pinning-rank-plaque/main.png: a tall walnut backer with rounded
corners, a red acrylic GENERIC cross-shaped header (fat-armed cross with four diagonal slits and a wide middle band;
no department patch, no helmet, ladder, hydrant or trademarked insignia) engraved with the officer's name, a rule
and a "pinned by" line, and below it three birch rank tiles that hang one under the other on small rings that pass
through slots in the walnut.

Distinct from fire-shield / fire-shield-lite (helmet-front shield with crossed axes, rocker banner, big number,
retirement): this is a promotion piece, text-led, whose personalised part is a ladder of 1-4 hanging rank tiles.

Parts (3 laser materials, 1 acrylic colour = red, no joints):
  backer   walnut 3.2, 200 x 280 mm, R10 corners: 2 anchor-hole pairs + 2 ring slots per tile link.   (Ponoko)
  header   red cast acrylic 3, 160 x 132 mm cross, engraved name / rule / pinned-by line (frosts pale).  (Ponoko)
  tile_N   birch 3, 1-4 rank tiles (142 x 36 mm, or 142 x 26 mm when there are 4), engraved rank + year,
           4.5 mm ring holes (the last tile has top holes only).                                        (Ponoko)
Hardware: 8 black split rings 15 mm (2 per tile used), glue sachet, 4 x 6 mm clear bumpers, sawtooth hanger.

World: backer centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import fixkit_post  # noqa: E402
import geom as G  # noqa: E402
import model  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "collar-pinning-rank-plaque"
NAME = "CAPT. DANIEL REYES"
PINNED = "PINNED BY AVA & LEO"
RANKS = ["FIREFIGHTER 2014", "LIEUTENANT 2021", "CAPTAIN 2027"]

model.MATERIALS.setdefault("acrylic_red_3", dict(
    t=3.0, label='Cast acrylic, red 3 mm (Ponoko stock colour)', render="burgundy_photo", laser=True))
# costing.py has no coloured-acrylic rate: COSTING.md maps coloured cast acrylic 3 mm to $6/sq ft, $0.15/in
costing.RATES.setdefault("acrylic_red_3", ("Ponoko", 6.0, 0.15, "ESTIMATE (COSTING.md coloured cast acrylic 3 mm)",
                                           "https://www.ponoko.com/laser-cutting/acrylic"))

MB, MH, MT = "walnut_3", "acrylic_red_3", "birch_3"
tb, th, tt = T(MB), T(MH), T(MT)
FONT = "sans"          # geom.FONTS key (Bahnschrift, DIN-style grotesque): condensed + emboldened below

# ------------------------------------------------------------------ dimensions (mm)
BW, BH, BR = 200.0, 280.0, 10.0       # walnut backer
HW, HH = 160.0, 132.0                 # header cross bounding box (concept: ~82% of the backer width)
H_TOP = 272.0                         # header top edge on the backer
HCZ = H_TOP - HH / 2                  # header centre height on the backer

TW, TR = 142.0, 4.0                   # tile width, corner radius
TH_BY_N = {1: 36.0, 2: 36.0, 3: 36.0, 4: 26.0}
CAP_BY_N = {1: 9.5, 2: 9.5, 3: 9.5, 4: 9.0}
HOLE_R = 2.25                         # 4.5 mm ring holes
HOLE_IN = 4.75                        # hole centre from the tile's top / bottom edge (2.5 mm web)
HOLE_DX = 9.0                         # hole centre from the tile's end
RING_OD, RING_WIRE = 15.0, 1.2        # bought split ring
RING_RM = (RING_OD - RING_WIRE) / 2   # mean radius 6.9
LINK = 2 * RING_RM + 2 * HOLE_R - RING_WIRE   # hole-to-hole drop through one ring (17.1)
GAP = LINK - 2 * HOLE_IN              # air between hanging tiles (7.6)
ANCHOR_Z = 140.0                      # top ring centre height on the backer
ANCHOR_DZ = 5.9                       # backer anchor holes at ANCHOR_Z +/- this (ring wraps the bridge)
SLOT_W, SLOT_H = 4.5, 17.0            # backer slot behind each link ring (its back half passes through)
BOTTOM_CLEAR = 8.0                    # lowest tile edge at least this far above the backer bottom

# text
K = 0.78               # glyph x-scale (condensed, like the concept's lettering)
K_MIN = 0.70           # tightest condensing allowed (below it stems drop under 2 mm): the order goes to review
LGAP = 0.9             # extra space between glyph advance boxes (mm, before emboldening)
BOLD = 0.6             # outward offset on the letters (round joins)
NAME_CAP, NAME_Y = 10.5, 7.5          # header coords (origin at the header centre)
PIN_CAP, PIN_Y = 8.0, -21.0
RULE_Y, RULE_W, RULE_T = -7.5, 104.0, 2.5
HEAD_COL = 138.0                      # header text column (the band is 160 wide; 11 mm clear each side)
TILE_COL = TW - 2 * (HOLE_DX + HOLE_R + 3.5)   # tile text column between the ring holes (126.5)
MIN_STROKE = 2.0

PRICE = 89
PRICE_4 = 98            # 4-tile option (+$9)
HW_COST = 1.05         # ESTIMATE: 8 black split rings 15 mm 0.40, glue sachet 0.30, 4 bumpers 0.20, sawtooth 0.15
BOX = 2.10             # ESTIMATE: flat kraft mailer 330 x 240 + printed card
EXTRAS = (round(HW_COST + BOX, 2), "8 split rings 15 mm, glue sachet, 4 bumper dots, sawtooth hanger, flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

PONOKO_MIN = 50.0      # Ponoko per-order floor (task rule 2026-12-15)
PONOKO = ("walnut", "acrylic_red", "birch")   # Ponoko-only: Pololu closed to new laser work through 2026
MEDIAN = 79.0


# ------------------------------------------------------------------ header cross
def _arc(p0, p1, sag, n=16):
    """Arc from p0 to p1 bulging by `sag` to the left of p0->p1 (negative = to the right)."""
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    out = []
    for i in range(n + 1):
        t = i / n
        s = 4 * sag * t * (1 - t)
        out.append((x0 + dx * t + nx * s, y0 + dy * t + ny * s))
    return out


def header_shape():
    """Generic fat-armed cross with a wide middle band, header coords (origin at the centre, 160 x 132).
    Right half traced by eye from the concept crop, mirrored; four diagonal slits are cut in afterwards."""
    h = HH / 2
    top = _arc((0.0, h), (43.0, h - 9.0), 1.5)                          # gently arched top arm end
    shoulder_t = [(46.0, h - 17.0), (52.0, h - 20.0)]                   # top slit sits here
    band = _arc((52.0, h - 20.0), (80.0, 12.0), -6.0) + _arc((80.0, 12.0), (80.0, -12.0), -2.5)[1:] \
        + _arc((80.0, -12.0), (54.0, -h + 24.0), -6.0)[1:]
    shoulder_b = [(47.0, -h + 18.0), (42.0, -h + 9.0)]
    bottom = _arc((42.0, -h + 9.0), (0.0, -h), -1.5)
    right = top + shoulder_t + band + shoulder_b + bottom
    left = [(-x, y) for x, y in reversed(right)][1:-1]
    poly = Polygon(right + left).buffer(0)
    poly = poly.buffer(-1.5, join_style=1).buffer(1.5, join_style=1)     # no needle points
    slits = []
    for sx in (1, -1):
        for sy in (1, -1):
            # slot from just outside the shoulder toward the centre, 4 mm wide, rounded inner end
            mouth = (sx * 52.0, sy * (h - 13.0))
            inner = (sx * 36.0, sy * (h - 29.0))
            slits.append(LineString([mouth, inner]).buffer(2.0, cap_style=1))
    poly = poly.difference(unary_union(slits))
    poly = poly.buffer(0.8, join_style=1).buffer(-0.8, join_style=1)     # soften the inside corners
    return poly.simplify(0.02)


# ------------------------------------------------------------------ text
def _line(s, cap, max_w, bold=BOLD):
    """Bold condensed line centred on x = 0 with baseline 0. Returns (geom, x-scale)."""
    sc = cap / G._cap_height(FONT)
    gl = [G._glyph_geom(FONT, ch) for ch in s]
    nat = sum(a for _, a in gl) * sc
    span = (len(s) - 1) * LGAP + 2 * bold
    k = min(K, (max_w - span) / nat)
    if k < K_MIN:
        raise ValueError(f"line '{s}' too long: would need x-scale {k:.2f} < {K_MIN}")
    x, out = 0.0, []
    for g, a in gl:
        if not g.is_empty:
            out.append(affinity.translate(affinity.scale(g, sc * k, sc, origin=(0, 0)), x, 0.0))
        x += a * sc * k + LGAP
    g = unary_union(out).buffer(bold, join_style=1)
    cx = (g.bounds[0] + g.bounds[2]) / 2
    return affinity.translate(g, -cx, 0.0), k


def header_text(name=NAME, pinned=PINNED):
    """Engraving in header coords + the tightest x-scale used."""
    a, k1 = _line(name.upper(), NAME_CAP, HEAD_COL)
    b, k2 = _line(pinned.upper(), PIN_CAP, HEAD_COL - 12.0)
    a = affinity.translate(a, 0.0, NAME_Y - NAME_CAP / 2)
    b = affinity.translate(b, 0.0, PIN_Y - PIN_CAP / 2)
    rule = G.rect(RULE_W, RULE_T, -RULE_W / 2, RULE_Y - RULE_T / 2)
    return unary_union([a, b, rule]), min(k1, k2)


def min_stroke(geom, lo=0.5, hi=1.6):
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


# ------------------------------------------------------------------ tiles + ring geometry
def tile_layout(n):
    """Tile height, cap, and per tile: (bottom z on the backer, top-hole centre z, bottom-hole centre z or None)."""
    if not 1 <= n <= 4:
        raise ValueError(f"{n} rank tiles: 1 to 4 allowed")
    th = TH_BY_N[n]
    h1 = ANCHOR_Z - RING_RM - HOLE_R + RING_WIRE / 2          # tile 1 top-hole centre (hangs on the ring)
    out = []
    for i in range(n):
        top_hole = h1 - i * (th - 2 * HOLE_IN + LINK)
        top = top_hole + HOLE_IN
        bot = top - th
        out.append((bot, top_hole, (bot + HOLE_IN) if i < n - 1 else None))
    if out[-1][0] < BOTTOM_CLEAR - 1e-6:
        raise ValueError(f"{n} tiles run off the backer")
    return th, CAP_BY_N[n], out


def tile_shape(th, last):
    s = G.rrect(TW, th, TR)
    holes = []
    for x in (HOLE_DX, TW - HOLE_DX):
        holes.append(G.circle(x, th - HOLE_IN, HOLE_R))
        if not last:
            holes.append(G.circle(x, HOLE_IN, HOLE_R))
    return s.difference(unary_union(holes))


def tile_text(rank, th, cap):
    g, k = _line(rank.upper(), cap, TILE_COL)
    return affinity.translate(g, TW / 2, th / 2 - cap / 2), k


def ring_centres(n):
    """Ring centre (x, z) on the backer for every ring, and which are anchors (wrap the backer bridge)."""
    th, _, lay = tile_layout(n)
    xs = (-TW / 2 + HOLE_DX, TW / 2 - HOLE_DX)
    out = [(x, ANCHOR_Z, True) for x in xs]
    for i in range(n - 1):
        zc = (lay[i][2] + lay[i + 1][1]) / 2
        out += [(x, zc, False) for x in xs]
    return out


def backer_shape(n):
    s = G.rrect(BW, BH, BR, -BW / 2, 0.0)
    cuts = []
    for x, z, anchor in ring_centres(n):
        if anchor:
            cuts += [G.circle(x, z + ANCHOR_DZ, HOLE_R), G.circle(x, z - ANCHOR_DZ, HOLE_R)]
        else:
            cuts.append(G.rrect(SLOT_W, SLOT_H, SLOT_W / 2 - 0.01, x - SLOT_W / 2, z - SLOT_H / 2))
    return s.difference(unary_union(cuts))


# ------------------------------------------------------------------ build
LEAN = 9.0        # leans back against the wall on a shelf, like the concept


def build(name=NAME, pinned=PINNED, ranks=RANKS):
    """All parts for one order. ranks: 1-4 'RANK YEAR' strings, earliest first (top tile)."""
    ranks = [r for r in (ranks or []) if r and r.strip()]
    n = len(ranks)
    th, cap, lay = tile_layout(n)
    hs = header_shape()
    he, kh = header_text(name, pinned)
    if not hs.buffer(-2.0).contains(he):
        raise ValueError("header engraving runs into the cross outline or a slit")
    ms = min_stroke(he)
    if ms < MIN_STROKE:
        raise ValueError(f"header engraved stroke {ms:.2f} mm < {MIN_STROKE} mm")
    xl = -BW / 2
    parts = [
        Part("backer", MB, affinity.translate(backer_shape(n), BW / 2, 0.0), poses=[upright(xl, 0.0, 0.0)],
             note=f"Walnut 3.2 backer, plain, rounded corners; ring holes / slots for {n} tile(s)."),
        Part("header", MH, affinity.translate(hs, HW / 2, HH / 2), engrave=affinity.translate(he, HW / 2, HH / 2),
             poses=[upright(-HW / 2, -tb, HCZ - HH / 2)], engrave_render="eng_frost",
             note="Red cast acrylic 3: name, rule and pinned-by line engraved (frosts pale). Glue to the backer."),
    ]
    ks = [kh]
    for i, (rank, (bot, _, _)) in enumerate(zip(ranks, lay)):
        last = i == n - 1
        eng, k = tile_text(rank, th, cap)
        ks.append(k)
        shp = tile_shape(th, last)
        if not shp.buffer(-1.0).contains(eng):
            raise ValueError(f"tile {i + 1} engraving runs into a ring hole or the edge")
        ms_t = min_stroke(eng)
        if ms_t < MIN_STROKE:
            raise ValueError(f"tile {i + 1} engraved stroke {ms_t:.2f} mm < {MIN_STROKE} mm")
        parts.append(Part(f"tile_{i + 1}", MT, shp, engrave=eng, poses=[upright(-TW / 2, -tb, bot)],
                          note=f"Birch 3 rank tile {i + 1} of {n}: '{rank.upper()}' engraved. Hangs on 2 rings."))
    comps = []
    rings = ring_centres(n)
    comps.append(Component("split_rings", "torus", (RING_RM, RING_WIRE / 2 + 0.25), "black_metal",
                           [Pose((x, -tb - tt / 2, z), (0, 90, 0)) for x, z, _ in rings],
                           note=f"included: {len(rings)} of the 8 black split rings 15 mm"))
    comps.append(Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                           [Pose((-20.0, 0.0, BH - 24.0))], note="included: self-adhesive sawtooth hanger"))
    return parts, comps, min(ks)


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
    """Unit cost for an order of n kits: Pololu min $25, Ponoko floor $50 per order."""
    by = {}
    for r in cost_rows(parts):
        by[r["route"]] = by.get(r["route"], 0.0) + r["mat"] + r["cut"] + r["eng"]
    mins = {"Pololu": costing.ROUTE_MIN["Pololu"], "Ponoko": PONOKO_MIN}
    fab = sum(max(v * n, mins.get(rt, 0.0)) for rt, v in by.items()) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab + hw + box_ + fee, by


NOTES = """Niche list: fire chief and fire officer retirement / promotion (batch 23). Comparables: Zazzle thin-red-line wood plaque ~$32, DIY Awards fire chief plaques, custom shadow boxes $89-149; niche typical $60-150. Median used for a promotion / pinning plaque: **${median:.0f}** (ceiling ${ceil:.2f}); price ${price} (+{over:.0f}%), an estimate.

**Design.** A walnut 3.2 backer ({bw:.0f} x {bh:.0f} mm, R{br:.0f}) carries a red cast-acrylic generic cross ({hw:.0f} x {hh:.0f} mm: fat arms, four diagonal slits, wide middle band; no patch, helmet, tools or department name) engraved with the name, a {rw:.0f} mm rule and the pinned-by line, and 1-4 birch rank tiles ({tw:.0f} x 36 mm, 26 mm when there are 4) that hang one under the other on 15 mm black split rings. The top rings wrap a walnut bridge between two 4.5 mm holes; each link ring's back half passes through a {sw} x {sh:.0f} mm slot in the walnut so the tiles hang flat. Text is Bahnschrift (geom.FONTS "sans") condensed to x {k:.2f} and emboldened {bold} mm; caps {caps}. Measured narrowest engraved stroke: **{ms:.2f} mm** (`min_stroke()`). The engraving on red cast acrylic frosts pale pink-white (the concept shows dark letters).

**Vendor split.** Ponoko only, one order and one shipment: walnut backer, red acrylic header and birch 3 tiles (Pololu is closed to new laser projects through the end of 2026). Birch and engraving are costed at costing.py's Pololu-route rates as an ESTIMATE of Ponoko's (Ponoko's own birch / engraving prices are not verified). Ponoko parts cost ${pon:.2f} a unit, far above the $5 a unit at which the $50 floor binds at batch 10. When Pololu reopens, the tiles can move back to Pololu (verified birch rates) with no file change.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> name, pinned-by line, 1-4 ranks -> `personalize.py --csv` writes the backer (ring holes / slots for that tile count), the header and the tile files + packing slip | Store automation (`personalize.py`) | Long lines are condensed to fit; anything below the stroke / fit checks goes to NEEDS_REVIEW.csv |
| Cut walnut backer; cut + engrave red acrylic header and birch rank tiles | Fabricator: Ponoko (one order) | Per-order files, off the laser finished; Pololu closed to new laser work through 2026 |
| 8 split rings, glue sachet, bumper dots, sawtooth hanger, mailer + card | Hardware supplier, drop-shipped to the packer | Stock catalogue items |
| Peel film, glue the header, thread the rings, stick on bumpers / hanger | Customer (~15 min + 1 h glue) | |
| Remaining Andrew touch | None in the routine flow (one vendor, drop-shipped hardware) | Hardware must reach the packer: have Ponoko pack it, or ship hardware separately to the customer |
"""


@product
def collar_pinning_rank_plaque():
    fixkit_post.reset(SLUG)
    fixkit_post.tints(SLUG, {MH: ((0.42, 0.01, 0.012), 0.1, 0.5)})   # gloss red cast acrylic
    parts, comps, k = build()
    n = len(RANKS)
    _, cap, _ = tile_layout(n)
    prod = Product(
        SLUG, "Collar Pinning Rank Plaque", PRICE, "service",
        f"Fire officer promotion plaque, {BW:.0f} x {BH:.0f} x {tb + max(th, tt):.1f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in) plus the rings: walnut backer, red acrylic generic cross header engraved "
        f"\"{NAME}\" / \"{PINNED}\", and {n} birch rank tiles \"" + "\" / \"".join(RANKS) + "\" hanging on "
        f"black split rings. Leans on a shelf or hangs on the wall.",
        parts, components=comps, camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["8 black split rings, 15 mm (2 per tile; spares included)",
                  "Wood glue sachet (~3 ml)",
                  "4 clear bumper dots, 6 mm (back corners; clear the ring loops, wall-safe)",
                  "Self-adhesive sawtooth hanger (wall display)"],
        assembly=[
            "Peel the protective film off both faces of the red header.",
            "Lay the walnut backer face up. Glue the header with a thin layer (keep 3 mm clear of the edges and the "
            "slits), its top 8 mm below the backer's top edge and centred. Put a book on it for 1 hour.",
            "Top tile: open a split ring with a thumbnail, feed it in through the lower of the two small holes at "
            "one side, out through the upper one, then through the tile's top hole on that side. Wind it round "
            "until it closes. Repeat on the other side.",
            "Each next tile: thread a ring through the bottom hole of the tile above, through the slot in the "
            "walnut behind it and through the top hole of the next tile; repeat on the other side. The last tile "
            "has no bottom holes.",
            "Wall: stick the sawtooth hanger centred on the back, 20 mm below the top edge. Shelf or wall: stick "
            "the bumper dots on the back corners and lean it against the wall.",
        ],
        sample_text=f"{NAME} / {PINNED} / " + " / ".join(RANKS),
        personalization="Name line (CAPT. DANIEL REYES), pinned-by line (PINNED BY AVA & LEO) and 1-4 rank "
                        "tiles, each 'RANK YEAR', earliest first. Lines are condensed to fit; no department "
                        "patches, seals or agency names.",
    )
    prod._hw_cost = HW_COST
    prod._text_fit = k
    he, _ = header_text()
    ms = min([min_stroke(he)] + [min_stroke(p.engrave) for p in parts if p.name.startswith("tile_")])
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    c10, by = unit_cost(parts, 10, PRICE)
    c1, _ = unit_cost(parts, 1, PRICE)
    p4, _, _ = build(ranks=RANKS + ["BATTALION CHIEF 2031"])
    c4, _ = unit_cost(p4, 10, PRICE_4)
    prod.process_notes = (
        NOTES.format(median=MEDIAN, ceil=MEDIAN * 1.25, price=PRICE, over=(PRICE / MEDIAN - 1) * 100, bw=BW, bh=BH,
                     br=BR, hw=HW, hh=HH, rw=RULE_W, tw=TW, sw=SLOT_W, sh=SLOT_H, k=k, bold=BOLD,
                     caps=f"{NAME_CAP:g} / {PIN_CAP:g} mm header, {cap:g} mm tiles", ms=ms,
                     pon=by.get("Ponoko", 0.0))
        + f"\n## Cost (costing.py rates, Ponoko route + $50 floor)\n\nUnit cost batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE} (3 tiles); single unit ${c1:.2f}. 4-tile option at "
          f"${PRICE_4}: ${c4:.2f}, margin {(PRICE_4 - c4) / PRICE_4 * 100:.1f}%. EXTRAS = {EXTRAS}.\n\n" + TOUCH)
    return prod
