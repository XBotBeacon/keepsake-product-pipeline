"""Price-policy-B (simplified) version of the held rodeo-buckle-display-board (MODEL_QUEUE row 129):
rodeo buckle display board B, "CASSIDY REYES" / BARRELS / BREAKAWAY / GOATS.

Design: 09_Ideabook/reshoot_b/RESHOOT_B_rodeo-buckle-display-board.md. Look target: the held concept
09_Ideabook/image_queue/out/concept/rodeo-buckle-display-board/main.png (+ in-use.png) as changed by the B brief:
  - 3 buckle holders in one row (held: 4 in a 2 x 2 grid), plate 116 x 88, simpler outline (4 notches, not 8);
  - the twisted-rope band on the top and bottom edges only, 4.5 mm wide (held: 6.5 mm on all 4 sides);
  - the rider's name at 16 mm slanted bold caps (held 25 mm);
  - all 4 cut planes kept: walnut board -> birch reveal -> scalloped birch plate with buckle slot -> birch tag.
  - board 420 x 240 (B brief 420 x 270): one row of holders leaves 47 mm of empty walnut above and below at 270,
    so the board is 30 mm shorter to keep the concept's even margins (and ~$1.2 cheaper).
The held kit's Step-0 draft (rodeo_buckle_display_board_step0_draft.py) is never imported or edited: what this kit
needs is copied here.

Engraving choice per element (scratchpad engraving_study.md, rules 7 / 14 / 15 / 21):
  - rope bands: FILLED dark raster (slanted S-curved twist grooves, 1.1 mm). Scored single lines (rules 7 / 21
    allow them) were built first and cost $7.98 vs ~$10.8 filled, but a 0.5 mm score reads as faint hatching next to
    the concept's dark carved rope (trial render). With the rope already cut to the top and bottom edges, the filled
    rope costs only ~$2.8 more and keeps 53%+ at $179, so filled wins (fidelity, rule 15 dark charred engraving).
  - rider's name: FILLED dark raster. At 16 mm caps the bold letters' outlines (score) cost more than the filled
    box, and filled keeps the concept's heavy slanted caps (rule 14) and the dark charred read (rule 15).
  - event tags: FILLED dark raster at 9.5 mm caps (cheaper than outlines at this size; rules 14 / 15).

Buckles are the customer's own trophy buckles: 3D display props only (rule 13), never in the kit or the BOM.

Layer stack (wall at y = 0, front toward -Y), 4 cut planes:
  L0 walnut board 3.2   y  0.0 .. -3.2   420 x 240, rope bands + name engraved, 3 hook pockets, 2 hang holes
  L1 birch reveal 3.0   y -3.2 .. -6.2   plate + tag outline offset 2.5 mm, hook-pocket window, 4 screw pilots
  L2 birch plate  3.0   y -6.2 .. -9.2   scalloped cartouche + band behind the tag, buckle slot, 4 screw holes
  L3 birch tag    3.0   y -9.2 .. -12.2  plank tag in front of the plate's bottom edge, event engraved
The buckle's hook drops through the 62 x 6.5 mm slot into a 9.2 mm deep pocket (L1 + L0 windows) and catches
behind the plate under the slot.

World: board back on y = 0 (the wall), x from 0 (left edge), z from 0 (bottom edge), mm.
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

ROOT_RAW = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
ROOT = os.path.normcase(os.path.abspath(ROOT_RAW))
SLUG = "rodeo-buckle-display-board-b"
PROD_DIR = os.path.join(ROOT_RAW, "06_Production_Files", SLUG)
MODEL_DIR = os.path.join(ROOT_RAW, "05_3D_Models", SLUG)
for _d in (PROD_DIR, MODEL_DIR):
    assert os.path.normcase(os.path.abspath(_d)).startswith(ROOT + os.sep), f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_d}"

FONT = "rbdb_outfit_bold"      # Outfit Bold (OFL, bundled in fonts/): the concept's heavy geometric caps (rule 14)
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Outfit-Bold.ttf"))

MW, MB = "walnut_3", "birch_3"
TW, TB = T(MW), T(MB)

# ------------------------------------------------------------------ board
W, H, R_CORNER = 420.0, 240.0, 14.0
ROPE_IN, ROPE_W = 6.0, 4.5             # rope band from 6.0 to 10.5 mm in from the top and bottom edges
ROPE_X0 = 22.0                         # band ends (clear of the corner radius); whipped ends at both
ROPE_PITCH, ROPE_GROOVE = 4.3, 1.1

NAME = "CASSIDY REYES"
NAME_CAP, NAME_BASE, NAME_SLANT, NAME_TRACK, NAME_MAXW = 16.0, 182.0, 11.0, 0.9, 300.0
MIN_CAP = 9.5
MIN_STEM, MIN_GAP = 1.7, 0.7

# holders: one row of 3
PLATE_W, PLATE_H = 116.0, 88.0
PITCH = 131.0
COL_X = (W / 2 - PITCH, W / 2, W / 2 + PITCH)
PLATE_Z = 104.5
TAG_W, TAG_H, TAG_DROP = 108.0, 21.0, 51.0
TAG_TRACK, TAG_MAXW = 0.3, 108.0 - 18.0
REVEAL = 2.5
EAR_IN, EAR_DOWN = 9.5, 13.0        # corner ears sit 3.5 mm below the arch top (concept: the arch crowns the plate)
SLOT_W, SLOT_H, SLOT_DZ = 62.0, 6.5, 8.0
POCKET_W, POCKET_H = 70.0, 20.0
TAG_CAP = 9.5
EVENTS = ["BARRELS", "BREAKAWAY", "GOATS"]
SCREW_D_UP, SCREW_D_LO = 2.4, 1.5
HANG_D, HANG_IN, HANG_DOWN = 4.6, 12.0, 24.0

PRICE = 179
HW_COST = 1.40    # ESTIMATE: 12 nickel #2 x 1/4 in pan-head screws 0.60, 2 #8 screws + anchors 0.40,
#                   4 felt dots 0.20, glue sachet 0.20
BOX = 4.80        # ESTIMATE: flat kraft mailer 450 x 270 x 40 + card insert with a 1:1 placement template
EXTRAS = (round(HW_COST + BOX, 2),
          "12 nickel #2 screws, 2 wall screws + anchors, 4 felt dots, glue, mailer 450x270 + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
BAND = (40.0, 120.0)   # 09_Ideabook/NICHE_MARKET_LIST.md row "Rodeo competitors (buckle and award displays)"

DENY = re.compile(r"\b(UNIVERSITY|COLLEGE|STATE|INSTITUTE|ACADEMY|SCHOOL|U OF|NHSRA|NIRA|PRCA|WPRA|IPRA|NFR|NBHA|"
                  r"AQHA|ASSOCIATION|ASSN|INC|LLC|CORP|COMPANY|RODEO CO|WRANGLER|ARIAT|RESISTOL|CINCH|"
                  r"SILVERSMITHS|COWBOY CHRISTMAS)\b")


# ------------------------------------------------------------------ measuring
def min_stroke(geom, lo=0.3, hi=2.4):
    """Narrowest stroke (mm): largest 2r such that an opening with radius r loses nothing but corner tips."""
    if geom is None or geom.is_empty:
        return 99.0

    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


def min_gap(geom):
    b = geom.bounds
    box = G.rect(b[2] - b[0] + 2, b[3] - b[1] + 2, b[0] - 1, b[1] - 1)
    return min_stroke(box.difference(geom), 0.1, 2.0)


# ------------------------------------------------------------------ shapes
def plate_shape(cx=0.0, cy=0.0):
    """Scalloped western cartouche (B: simpler, 4 notches): shallow arched top and bottom, round corner ears,
    one concave notch between each ear and the arch, sides bulging out under the ears."""
    a, b = PLATE_W / 2, PLATE_H / 2
    core = G.rrect(2 * a - 14, 2 * b - 10, 10.0, -a + 7, -b + 5)
    arch_t = G.ellipse(0, b - 9, a - 24, 9.0, 72)
    arch_b = G.ellipse(0, -b + 9, a - 24, 9.0, 72)
    side = [G.ellipse(sx * (a - 10), 0, 10.0, b - 21, 48) for sx in (-1, 1)]
    ears = [G.circle(sx * (a - EAR_IN), sy * (b - EAR_DOWN), 9.5, 48) for sx in (-1, 1) for sy in (-1, 1)]
    g = unary_union([core, arch_t, arch_b] + side + ears)
    notches = [G.circle(sx * (a - 22.5), sy * (b - 1.8), 3.6, 32) for sx in (-1, 1) for sy in (-1, 1)]
    g = g.difference(unary_union(notches))
    g = g.buffer(1.2, quad_segs=12).buffer(-2.4, quad_segs=12).buffer(1.2, quad_segs=12)
    return affinity.translate(g, cx, cy)


def tag_shape(cx=0.0, cy=0.0):
    """Plank tag with concave-notched corners and rounded bracket ends."""
    a, b = TAG_W / 2, TAG_H / 2
    core = G.rect(2 * a - 8, 2 * b, -a + 4, -b)
    ends = [G.ellipse(sx * (a - 5), 0, 5.0, b - 3.0, 32) for sx in (-1, 1)]
    g = unary_union([core] + ends)
    notches = [G.circle(sx * (a - 4), sy * b, 3.4, 32) for sx in (-1, 1) for sy in (-1, 1)]
    g = g.difference(unary_union(notches))
    g = g.buffer(0.8, quad_segs=8).buffer(-1.6, quad_segs=8).buffer(0.8, quad_segs=8)
    return affinity.translate(g, cx, cy)


def screw_pts(cx, cy):
    a, b = PLATE_W / 2, PLATE_H / 2
    return [(cx + sx * (a - EAR_IN), cy + sy * (b - EAR_DOWN)) for sx in (-1, 1) for sy in (-1, 1)]


def slot_shape(cx, cy):
    return G.rrect(SLOT_W, SLOT_H, SLOT_H / 2 - 0.01, cx - SLOT_W / 2, cy + SLOT_DZ - SLOT_H / 2)


def pocket_shape(cx, cy):
    return G.rrect(POCKET_W, POCKET_H, 4.0, cx - POCKET_W / 2, cy + SLOT_DZ - POCKET_H / 2 - 4.0)


# ------------------------------------------------------------------ rope bands (fill-engraved)
def rope_band(zc):
    """One twisted-rope band centred on z = zc: a slanted, S-bowed groove (ROPE_GROOVE wide, round ends) between
    each pair of strands, so the walnut strands between the dark grooves read as a twisted rope; whipped ends (3
    short bars) at both ends. Fill-engraved."""
    hw = ROPE_W / 2
    out = []
    x0, x1 = ROPE_X0 + 4.0, W - ROPE_X0 - 4.0
    n = int((x1 - x0) // ROPE_PITCH)
    pitch = (x1 - x0) / n
    for i in range(n + 1):
        xs = x0 + i * pitch - 1.6
        pts = []
        for k in range(13):
            t = k / 12
            v = -hw + 0.5 + (2 * hw - 1.0) * t
            u = 0.80 * (v + hw) + 0.6 * math.sin(math.pi * t)      # slant + S bow
            pts.append((xs + u, zc + v))
        out.append(LineString(pts).buffer(ROPE_GROOVE / 2, quad_segs=8))
    for xe in (ROPE_X0, ROPE_X0 + 1.9, W - ROPE_X0 - 1.9, W - ROPE_X0):
        out.append(G.rrect(1.1, ROPE_W + 0.6, 0.5, xe - 0.55, zc - hw - 0.3))
    return unary_union(out)


def rope_all():
    return unary_union([rope_band(ROPE_IN + ROPE_W / 2), rope_band(H - ROPE_IN - ROPE_W / 2)])


# ------------------------------------------------------------------ text
def name_engrave(name=NAME):
    w = G.text_width(name, FONT, NAME_CAP) + NAME_TRACK * (len(name) - 1)
    cap = NAME_CAP * min(1.0, NAME_MAXW / max(w, 1e-6))
    g = G.text(name, FONT, NAME_CAP, W / 2, NAME_BASE, "center", tracking=NAME_TRACK, max_w=NAME_MAXW)
    return affinity.skew(g, xs=NAME_SLANT, origin=(W / 2, NAME_BASE)), cap


def event_engrave(ev, cx, tz):
    w = G.text_width(ev, FONT, TAG_CAP) + TAG_TRACK * (len(ev) - 1)
    cap = TAG_CAP * min(1.0, TAG_MAXW / max(w, 1e-6))
    g = G.text(ev, FONT, TAG_CAP, cx, tz - cap / 2, "center", tracking=TAG_TRACK, max_w=TAG_MAXW)
    return g, cap


def check_text(s, maxlen, what):
    s = (s or "").strip().upper()
    if not s:
        raise ValueError(f"{what}: empty")
    if len(s) > maxlen:
        raise ValueError(f"{what}: at most {maxlen} characters")
    if not re.fullmatch(r"[A-Z0-9 .&'\-]+", s):
        raise ValueError(f"{what}: letters, digits, space . & ' - only")
    if DENY.search(s):
        raise ValueError(f"{what} looks like an association / school / brand name: NEEDS_REVIEW")
    return s


# ------------------------------------------------------------------ assembly
def holders():
    return [(k, cx, PLATE_Z) for k, cx in enumerate(COL_X)]


def build(name=NAME, events=EVENTS):
    """All laser parts (board + tags personalised). Raises ValueError when a layout rule fails (-> NEEDS_REVIEW)."""
    name = check_text(name, 16, "name")
    events = list(events)
    if len(events) != 3:
        raise ValueError("exactly 3 event tags")
    events = [check_text(e, 10, f"event {i + 1}") for i, e in enumerate(events)]
    board = G.rrect(W, H, R_CORNER, res=16)
    hang = unary_union([G.circle(HANG_IN, H - HANG_DOWN, HANG_D / 2, 24),
                        G.circle(W - HANG_IN, H - HANG_DOWN, HANG_D / 2, 24)])
    pockets = unary_union([pocket_shape(cx, cz) for _, cx, cz in holders()])
    nm, cap = name_engrave(name)
    if cap < MIN_CAP - 1e-6:
        raise ValueError(f"name too long: caps would be {cap:.1f} mm (< {MIN_CAP})")
    reveal_top = max(unary_union([plate_shape(cx, cz), tag_shape(cx, cz - TAG_DROP)]).buffer(REVEAL).bounds[3]
                     for _, cx, cz in holders())
    if nm.bounds[1] < reveal_top + 12.0:
        raise ValueError("name runs into the buckle plates")
    if nm.bounds[3] > H - ROPE_IN - ROPE_W - 12.0:
        raise ValueError("name runs into the top rope band")
    parts = [Part("board", MW, board.difference(hang).difference(pockets), engrave=unary_union([nm, rope_all()]),
                  poses=[upright(0, 0.0, 0)],
                  note="Walnut 3.2 board: rider name and twisted-rope bands (top and bottom edges) fill-engraved "
                       "dark; 2 hanging holes; 3 hook pockets (hidden behind the plates).")]
    build.name_geom = nm
    y_lo, y_up, y_tag = -TW, -TW - TB, -TW - 2 * TB
    caps = [cap]
    for k, cx, cz in holders():
        tz = cz - TAG_DROP
        pl = plate_shape(cx, cz)
        tg = tag_shape(cx, tz)
        screws = unary_union([G.circle(x, z, SCREW_D_UP / 2, 16) for x, z in screw_pts(cx, cz)])
        pilots = unary_union([G.circle(x, z, SCREW_D_LO / 2, 16) for x, z in screw_pts(cx, cz)])
        body = unary_union([pl, tg]).buffer(0.01)
        body = Polygon(max(G.polys(body), key=lambda q: q.area).exterior)   # no slivers where tag meets notches
        upper = body.difference(slot_shape(cx, cz)).difference(screws)
        lower = body.buffer(REVEAL, quad_segs=16)
        lower = Polygon(lower.exterior).difference(pocket_shape(cx, cz)).difference(pilots)
        bx = lower.bounds
        parts.append(Part(f"reveal_{k + 1}", MB, affinity.translate(lower, -bx[0], -bx[1]),
                          poses=[upright(bx[0], y_lo, bx[1])],
                          note="Birch 3 reveal layer: plate + tag outline 2.5 mm proud (the stepped reveal), "
                               "hook-pocket window, 4 screw pilots."))
        bu = upper.bounds
        parts.append(Part(f"plate_{k + 1}", MB, affinity.translate(upper, -bu[0], -bu[1]),
                          poses=[upright(bu[0], y_up, bu[1])],
                          note="Birch 3 buckle plate: scalloped cartouche + band behind the tag, 62 x 6.5 mm buckle "
                               "slot, 4 screw holes."))
        ev, ev_cap = event_engrave(events[k], cx, tz)
        caps.append(ev_cap)
        if ev_cap < MIN_CAP - 1e-6:
            raise ValueError(f"event {k + 1} too long: caps would be {ev_cap:.1f} mm (< {MIN_CAP})")
        if not tg.buffer(-2.5).contains(ev):
            raise ValueError(f"event {k + 1} runs within 2.5 mm of the tag edge")
        bt = tg.bounds
        parts.append(Part(f"tag_{k + 1}", MB, affinity.translate(tg, -bt[0], -bt[1]),
                          engrave=affinity.translate(ev, -bt[0], -bt[1]),
                          poses=[upright(bt[0], y_tag, bt[1])],
                          note=f"Birch 3 event tag, '{events[k]}' fill-engraved dark."))
    build.caps = caps
    return parts


def components():
    comps = []
    y_head = -TW - 2 * TB
    for k, cx, cz in holders():
        for x, z in screw_pts(cx, cz):
            comps.append(Component(f"screw_{k + 1}", "cyl", (2.1, 1.3), "brushed_alu",
                                   [Pose((x, y_head, z), (90, 0, 0))], note="included: nickel #2 pan-head screw"))
    return comps


# ------------------------------------------------------------------ cost (costing.py method, mirrored per part)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        mat = (maxx - minx) / 25.4 * (maxy - miny) / 25.4 / 144 * costing.WASTE * sqft
        outline_in = p.shape.boundary.length / 25.4
        score_in = 0.0
        eng_sqin = costing.engrave_sqin(p.engrave)
        q = p.qty
        rows.append(dict(part=p.name, material=p.material, qty=q, mat=mat * q, cut_in=outline_in * q,
                         score_in=score_in * q, cut=(outline_in + score_in) * cut_rate * q, eng_sqin=eng_sqin * q,
                         eng=eng_sqin * costing.ENGRAVE_PER_SQIN * q, sqin=(maxx - minx) * (maxy - miny) / 645.16 * q))
    return rows


def unit_cost(parts, price=PRICE, n=10):
    fab = sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    mats = {p.material for p in parts}
    floor = costing.ROUTE_MIN["Pololu"] + costing.ROUTE_MIN_EXTRA_MAT["Pololu"] * (len(mats) - 1)
    return max(fab * n, floor) / n + EXTRAS[0] + fee, fab


NOTES = """Price-policy-B version of the held rodeo-buckle-display-board (MODEL_QUEUE row 129). Band US$40-120
(09_Ideabook/NICHE_MARKET_LIST.md, row "Rodeo competitors (buckle and award displays)"; Etsy wood buckle cases
~US$49-189). Price ${price} = {mult:.2f}x the band top (B target, 09_Ideabook/reshoot_b/RESHOOT_B_rodeo-buckle-display-board.md).
Prices are estimates at costing.py rates (engraving $1/sq in of each block's box: quote pending, rule 42).

**Design.** Walnut 3.2 board {W:.0f} x {H:.0f} mm; the rider's name in {cap:.0f} mm slanted Outfit Bold caps, fill-engraved;
a twisted-rope band (4.5 mm) fill-engraved along the top and bottom edges; one row of three buckle holders, each a birch
reveal layer (2.5 mm proud) under a scalloped birch cartouche plate ({pw:.0f} x {ph:.0f} mm) with a 62 x 6.5 mm buckle
slot and 4 nickel screws at its corner ears, and an event tag ({tw:.0f} x {th:.0f} mm, {tc} mm caps) in front of the
plate's bottom edge: 4 cut planes, 12.2 mm deep at the tags. Each slot sits over a 9.2 mm deep hidden pocket: the
customer's trophy buckle hangs by its own hook. Fits trophy buckles up to about 4.5 x 3.5 in (114 x 89 mm).
Buckles are NOT included (customer's own). Measured engraving: name stem {s0:.2f} mm, tags {st} mm (floor {ms});
gaps {g} mm (floor {mg}).

**Rope = filled engraving.** Scored single lines were tried first ($7.98 vs $10.8 filled) and read as faint hatching
next to the concept's dark carved rope; filled keeps the look for ~$2.8.

**Vendor split.** One laser order: walnut 3.2 (board) + birch 3 (9 parts). costing.py routes both via Pololu;
if Pololu cannot take walnut, Ponoko cuts all of it (one order).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> name + 3 event tags -> `personalize.py --csv` writes the board (name + rope), 3 tags, packing slip | Store automation | Only the board's name and the 3 tags change per order. Association, school, sponsor or brand names (deny-list) and names that would drop under 9.5 mm caps go to NEEDS_REVIEW.csv |
| Cut + engrave the walnut board; cut 3 reveals + 3 plates; cut + engrave 3 tags; pack flat | Fabricator (one laser order) | Off the laser finished: no stain, no paint |
| 12 nickel screws, 2 wall screws + anchors, felt dots, glue sachet, mailer + card | Hardware supplier, drop-shipped to the fabricator | Stock catalogue items |
| Glue reveals, plates and tags; drive 4 screws per plate; hang on 2 screws | Customer (~15 min + 1 h glue) | The card has a 1:1 placement template |
| Remaining Andrew touch | None in the routine flow | First article: test-fit the slot with 3 real trophy buckles once |
"""


@product
def rodeo_buckle_display_board_b():
    parts = build()
    caps = build.caps
    rows = cost_rows(parts)
    c10, fab = unit_cost(parts)
    c1u, _ = unit_cost(parts, n=1)
    m10 = (PRICE - c10) / PRICE * 100
    m1 = (PRICE - c1u) / PRICE * 100
    board = parts[0]
    tags = [p for p in parts if p.name.startswith("tag_")]
    s_tags = ", ".join(f"{min_stroke(p.engrave):.2f}" for p in tags)
    gaps = ", ".join(f"{min_gap(g):.2f}" for g in [build.name_geom] + [p.engrave for p in tags])
    table = "\n".join(f"| {r['part']} | {r['material']} | {r['qty']} | {r['sqin']:.1f} | {r['cut_in']:.1f} | "
                      f"{r['eng_sqin']:.2f} | ${r['mat'] + r['cut'] + r['eng']:.2f} |"
                      for r in rows)
    prod = Product(
        SLUG, "Rodeo Buckle Display Board (3 buckles)", PRICE, "sports",
        f"Rodeo buckle display board, {W:.0f} x {H:.0f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in), 12 mm deep at the "
        f"tags: walnut board with an engraved twisted-rope band along the top and bottom edges and the rider's name "
        f"(\"{NAME}\"), three layered birch buckle plates with event tags (\"{' / '.join(EVENTS)}\"), each holding "
        f"one trophy buckle (customer's own, not included) by its hook in a slot. Hangs flat on the wall on two "
        f"screws.",
        parts, components=components(), camera="front_3q", stand="wall", priority=1,
        hardware=["12 nickel-plated #2 x 1/4 in pan-head wood screws (plate corners)",
                  "2 nickel #8 x 1-1/4 in pan-head screws + 2 wall anchors (hanging)",
                  "4 clear felt bumper dots (back, bottom corners)",
                  "Wood glue sachet (~3 ml)",
                  "Printed card: 1:1 placement template + assembly steps"],
        assembly=[
            "Lay the walnut board face up. Lay the card's template over it and mark the 3 holder positions. Each "
            "reveal layer goes over one hook pocket: line its window up with the pocket in the board and glue it "
            "down (thin coat, keep glue 5 mm from the window).",
            "Glue each buckle plate on its reveal so the 2.5 mm reveal is even all round, slot over the window.",
            "Glue each event tag on the band at the bottom of its plate. Weigh everything down with books for 1 hour.",
            "Drive a screw into each of the 4 corner holes of every plate (they bite into the pilot holes below).",
            "Stick the felt dots on the back at the bottom corners. Hang the board on 2 screws through the holes near "
            f"the top corners ({W - 2 * HANG_IN:.0f} mm apart; anchors in drywall), or stand it on a shelf.",
            "Hang each buckle: tip it forward, push its hook into the slot, let it drop into the pocket and rest flat "
            "on the plate. Buckles are your own; not included.",
        ],
        sample_text=f"{NAME} / {' / '.join(EVENTS)}",
        personalization="Rider name (up to 16 characters, 16 mm caps, shrinks to fit 300 mm, never under 9.5 mm) "
                        "and 3 event tags (up to 10 characters each, 9.5 mm caps). No association, school, sponsor "
                        "or brand names.",
    )
    prod._hw_cost = HW_COST
    prod.process_notes = (
        NOTES.format(price=PRICE, mult=PRICE / BAND[1], W=W, H=H, cap=caps[0], pw=PLATE_W, ph=PLATE_H, tw=TAG_W,
                     th=TAG_H, tc=TAG_CAP, s0=min_stroke(build.name_geom), st=s_tags, ms=MIN_STEM, g=gaps, mg=MIN_GAP)
        + "\n## Cost (costing.py rates)\n\n"
          "| Part | Material | Qty | Sheet sq in | Cut in | Engrave sq in | $ |\n"
          "|---|---|---|---|---|---|---|\n" + table
        + f"\n\nFabrication ${fab:.2f}/unit + EXTRAS ${EXTRAS[0]:.2f} + card "
          f"fee. Batch 10: unit ${c10:.2f}, margin **{m10:.1f}%** at ${PRICE}. Batch 3 and single unit (route "
          f"minimum ${costing.ROUTE_MIN['Pololu'] + costing.ROUTE_MIN_EXTRA_MAT['Pololu']:.0f} is below one unit's "
          f"fab): ${c1u:.2f}, {m1:.1f}%. EXTRAS = {EXTRAS}.\n\n"
        + TOUCH)
    return prod
