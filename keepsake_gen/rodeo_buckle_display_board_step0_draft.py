"""Niche kit (2026-12-24, MODEL_QUEUE row 129): rodeo buckle display board, tier PLAQUE made rich.

Concept: 09_Ideabook/image_queue/out/concept/rodeo-buckle-display-board/main.png (+ in-use.png): a walnut board
about 400 x 300 mm with an engraved twisted-rope border, the rider's name CASSIDY REYES across the top in slanted
bold caps, and four pale birch buckle plates (scalloped cartouche outline, a long horizontal slot, four corner
screws) each with an engraved event tag tucked under it: BARRELS / BREAKAWAY / GOATS / POLES.

Buckles are the customer's own trophy buckles: the board holds them and never includes them.

Layer stack (wall at y = 0, front toward -Y), 4 cut planes:
  1. walnut board 3.2 (rope border + name engraved, 2 corner screw holes, a hook pocket behind each slot)
  2. birch LOWER plate 3.0: plate + tag outline offset 2.5 mm (reads as the stepped reveal / second layer),
     window behind the slot (hook pocket)
  3. birch UPPER plate 3.0: the scalloped plate + a band behind the tag, buckle slot, 4 screw holes
  4. birch TAG 3.0: in front of the plate's bottom edge, event name engraved
The buckle's hook drops through the 62 x 6.5 mm slot into a 9.2 mm deep pocket (layers 1-2 windows).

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

SLUG = "rodeo-buckle-display-board"
FONT_NAME = "rbd_outfit_bold"
FONT_TAG = "rbd_outfit_bold"
G.FONTS.setdefault(FONT_NAME, os.path.join(G.LOCAL_FONT_DIR, "Outfit-Bold.ttf"))

MW, MB = "walnut_3", "birch_3"
TW, TB = T(MW), T(MB)

# ------------------------------------------------------------------ board
W, H, R_CORNER = 400.0, 294.0, 14.0          # walnut: largest Ponoko part 295 x 508
ROPE_IN, ROPE_W = 6.5, 6.5                   # rope band from 6.5 to 13 mm in from the edge
ROPE_PITCH = 6.6

NAME = "CASSIDY REYES"
NAME_CAP, NAME_Y, NAME_SLANT, NAME_TRACK = 25.0, 241.0, 11.0, 1.2
NAME_MAXW = 300.0

# holders: two columns x two rows (plate centre x, plate centre z)
PLATE_W, PLATE_H = 142.0, 82.0
COL_X = (W / 2 - 88.0, W / 2 + 88.0)
ROW_Z = (192.0, 82.0)
TAG_W, TAG_H = 118.0, 21.0
TAG_DROP = 50.0                               # tag centre this far below the plate centre
REVEAL = 2.5                                  # lower layer outset
SLOT_W, SLOT_H = 62.0, 6.5
SLOT_DZ = 6.0                                 # slot centre above plate centre
POCKET_W, POCKET_H = 72.0, 20.0               # hook pocket (lower plate + walnut) behind the slot
TAG_CAP = 9.5
EVENTS = ["BARRELS", "BREAKAWAY", "GOATS", "POLES"]
SCREW_D_UP, SCREW_D_LO = 2.4, 1.5
HANG_D = 4.6

PRICE = 189
HW_COST = 1.60    # ESTIMATE: 16 nickel #2 x 1/4 in pan-head screws 0.80, 2 #8 screws + anchors 0.40, felt dots 0.20, glue 0.20
BOX = 4.80        # ESTIMATE: flat kraft mailer 430 x 320 x 40 + card insert
EXTRAS = (round(HW_COST + BOX, 2), "16 nickel #2 screws, 2 wall screws + anchors, 4 felt dots, glue, mailer 430x320 + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

DENY = re.compile(r"\b(UNIVERSITY|COLLEGE|STATE|INSTITUTE|ACADEMY|SCHOOL|U OF|NHSRA|NIRA|PRCA|WPRA|IPRA|NFR|"
                  r"ASSOCIATION|ASSN|INC|LLC|CORP|COMPANY|RODEO CO|WRANGLER|ARIAT|RESISTOL|MONTANA SILVERSMITHS)\b")


# ------------------------------------------------------------------ shapes
def plate_shape(cx=0.0, cy=0.0):
    """Scalloped cartouche: shallow arched top/bottom, round corner ears, concave notches, bulged sides."""
    a, b = PLATE_W / 2, PLATE_H / 2
    core = G.rrect(2 * a - 14, 2 * b - 10, 10.0, -a + 7, -b + 5)
    arch_t = G.ellipse(0, b - 9, a - 22, 9.0, 72)
    arch_b = G.ellipse(0, -b + 9, a - 22, 9.0, 72)
    side = [G.ellipse(sx * (a - 10), 0, 10.0, b - 20, 48) for sx in (-1, 1)]
    ears = [G.circle(sx * (a - 9.5), sy * (b - 9.5), 9.5, 48) for sx in (-1, 1) for sy in (-1, 1)]
    g = unary_union([core, arch_t, arch_b] + side + ears)
    notches = [G.circle(sx * (a + 1.2), sy * (b - 23.0), 4.6, 32) for sx in (-1, 1) for sy in (-1, 1)]
    notches += [G.circle(sx * (a - 23.0), sy * (b + 1.6), 4.6, 32) for sx in (-1, 1) for sy in (-1, 1)]
    g = g.difference(unary_union(notches))
    g = g.buffer(1.2, resolution=12).buffer(-2.4, resolution=12).buffer(1.2, resolution=12)
    return affinity.translate(g, cx, cy)


def tag_shape(cx=0.0, cy=0.0):
    """Plank tag with concave-notched corners and rounded bracket ends."""
    a, b = TAG_W / 2, TAG_H / 2
    core = G.rect(2 * a - 8, 2 * b, -a + 4, -b)
    ends = [G.ellipse(sx * (a - 5), 0, 5.0, b - 3.0, 32) for sx in (-1, 1)]
    g = unary_union([core] + ends)
    notches = [G.circle(sx * (a - 4), sy * b, 3.4, 32) for sx in (-1, 1) for sy in (-1, 1)]
    g = g.difference(unary_union(notches))
    g = g.buffer(0.8, resolution=8).buffer(-1.6, resolution=8).buffer(0.8, resolution=8)
    return affinity.translate(g, cx, cy)


def screw_pts(cx, cy):
    a, b = PLATE_W / 2, PLATE_H / 2
    return [(cx + sx * (a - 9.5), cy + sy * (b - 9.5)) for sx in (-1, 1) for sy in (-1, 1)]


def slot_shape(cx, cy):
    return G.rrect(SLOT_W, SLOT_H, SLOT_H / 2 - 0.01, cx - SLOT_W / 2, cy + SLOT_DZ - SLOT_H / 2)


def pocket_shape(cx, cy):
    return G.rrect(POCKET_W, POCKET_H, 4.0, cx - POCKET_W / 2, cy + SLOT_DZ - POCKET_H / 2 - 3.0)


# ------------------------------------------------------------------ rope border (engraved)
def rope_path():
    inset = ROPE_IN + ROPE_W / 2
    r = max(R_CORNER - inset, 0) + 9.0
    return G.rrect(W - 2 * inset, H - 2 * inset, r, inset, inset, res=24).exterior


def rope_engrave():
    """Twisted rope: a slanted, S-curved groove every ROPE_PITCH mm across the band, plus thin edge grooves at
    the strand ends (the groove ends widen into small wedges like the concept's twisted strand outlines)."""
    ring = Polygon(rope_path()).buffer(ROPE_W / 2, join_style="round").difference(
        Polygon(rope_path()).buffer(-ROPE_W / 2, join_style="round"))
    path = LineString(rope_path().coords)
    L = path.length
    n = int(L // ROPE_PITCH)
    hw = ROPE_W / 2
    out = []
    # skip one strand where each straight side meets a corner arc, so each side and each corner is its own
    # engraving block (costing bills each block's bounding box; one merged ring is billed as the whole board)
    seg_ends = []
    acc = 0.0
    cs = list(rope_path().coords)
    for (x0, y0), (x1, y1) in zip(cs, cs[1:]):
        d = math.hypot(x1 - x0, y1 - y0)
        if d > 30.0:
            seg_ends += [acc, acc + d]
        acc += d
    for i in range(n):
        s = L * i / n
        if any(abs(s - e) < ROPE_PITCH * 0.5 for e in seg_ends):
            continue
        p = path.interpolate(s)
        q0, q1 = path.interpolate(max(s - 0.5, 0)), path.interpolate(min(s + 0.5, L))
        tx, ty = q1.x - q0.x, q1.y - q0.y
        tl = math.hypot(tx, ty) or 1.0
        tx, ty = tx / tl, ty / tl
        nx, ny = -ty, tx
        pts = []
        for k in range(13):
            v = -hw - 0.6 + (2 * hw + 1.2) * k / 12
            u = 0.55 * v + 1.0 * math.sin(math.pi * (v + hw) / (2 * hw))   # slant + S bow
            pts.append((p.x + tx * u + nx * v, p.y + ty * u + ny * v))
        stroke = LineString(pts)
        out.append(unary_union([stroke.buffer(0.95, cap_style=2),
                                G.circle(*pts[0], 1.3, 16), G.circle(*pts[-1], 1.3, 16)]))
    return unary_union(out).intersection(ring.buffer(-0.2))


def name_engrave():
    g = G.text(NAME, FONT_NAME, NAME_CAP, W / 2, NAME_Y, "center", tracking=NAME_TRACK, max_w=NAME_MAXW)
    return affinity.skew(g, xs=NAME_SLANT, origin=(W / 2, NAME_Y))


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
    out = []
    for r, cz in enumerate(ROW_Z):
        for c, cx in enumerate(COL_X):
            out.append((r * 2 + c, cx, cz))
    return out


def build(name=NAME, events=EVENTS):
    global NAME
    name = check_text(name, 16, "name")
    events = [check_text(e, 10, f"event {i + 1}") for i, e in enumerate(events)]
    board = G.rrect(W, H, R_CORNER, res=16)
    hang = unary_union([G.circle(12.0, H - 12.0, HANG_D / 2, 24), G.circle(W - 12.0, H - 12.0, HANG_D / 2, 24)])
    pockets = unary_union([pocket_shape(cx, cz) for _, cx, cz in holders()])
    old = NAME
    NAME = name
    eng = unary_union([rope_engrave(), name_engrave()])
    NAME = old
    parts = [Part("board", MW, board.difference(hang).difference(pockets), engrave=eng,
                  poses=[upright(0, 0.0, 0)],
                  note="Walnut 3.2 board: twisted-rope border + rider name engraved dark, 2 hanging holes in the "
                       "top corners, 4 hook pockets (hidden behind the plates).")]
    y_lo, y_up, y_tag = -TW, -TW - TB, -TW - 2 * TB
    for k, cx, cz in holders():
        tz = cz - TAG_DROP
        pl = plate_shape(cx, cz)
        tg = tag_shape(cx, tz)
        screws = unary_union([G.circle(x, z, SCREW_D_UP / 2, 16) for x, z in screw_pts(cx, cz)])
        pilots = unary_union([G.circle(x, z, SCREW_D_LO / 2, 16) for x, z in screw_pts(cx, cz)])
        upper = unary_union([pl, tg]).buffer(0.01).difference(slot_shape(cx, cz)).difference(screws)
        lower = unary_union([pl, tg]).buffer(REVEAL, resolution=16).difference(pocket_shape(cx, cz)).difference(pilots)
        bx = lower.bounds
        parts.append(Part(f"lower_{k + 1}", MB, affinity.translate(lower, -bx[0], -bx[1]),
                          poses=[upright(bx[0], y_lo, bx[1])],
                          note="Birch 3 lower layer: plate + tag outline 2.5 mm proud (the stepped reveal), hook "
                               "pocket window, 4 screw pilots."))
        bu = upper.bounds
        parts.append(Part(f"plate_{k + 1}", MB, affinity.translate(upper, -bu[0], -bu[1]),
                          poses=[upright(bu[0], y_up, bu[1])],
                          note="Birch 3 buckle plate: scalloped cartouche + band behind the tag, 62 x 6.5 mm buckle "
                               "slot, 4 screw holes."))
        ev = G.text(events[k], FONT_TAG, TAG_CAP, cx, tz - TAG_CAP / 2, "center", tracking=0.5, max_w=TAG_W - 22)
        bt = tg.bounds
        parts.append(Part(f"tag_{k + 1}", MB, affinity.translate(tg, -bt[0], -bt[1]),
                          engrave=affinity.translate(ev, -bt[0], -bt[1]),
                          poses=[upright(bt[0], y_tag, bt[1])],
                          note=f"Birch 3 event tag, '{events[k]}' engraved dark."))
    return parts


def components():
    comps = []
    y_head = -TW - 2 * TB
    for k, cx, cz in holders():
        for x, z in screw_pts(cx, cz):
            comps.append(Component(f"screw_{k + 1}", "cyl", (2.1, 1.3), "brushed_alu",
                                   [Pose((x, y_head, z), (90, 0, 0))]))
    for x in (12.0, W - 12.0):
        comps.append(Component("wall_screw", "cyl", (4.0, 1.8), "brushed_alu", [Pose((x, -TW, H - 12.0), (90, 0, 0))]))
    return comps


NOTES = """Niche list: rodeo competitors, buckle and award displays (NICHE_MARKET_LIST.md, row "Rodeo competitors (buckle and award displays)": buyer band US$40-120; Etsy wood buckle cases ~$49-189). MODEL_QUEUE row 129. Tier: PLAQUE / SHADOWBOX made rich.

**Design.** A walnut board (400 x 294 mm) with an engraved twisted-rope border and the rider's name in slanted bold caps; four birch buckle holders, each a scalloped cartouche plate on a 2.5 mm-proud lower layer (stepped reveal), an event tag standing in front of the plate's bottom edge (4 cut planes), and four nickel pan-head screws at the plate's corner ears. Each plate has a 62 x 6.5 mm slot over a 9 mm deep hidden pocket: the customer's trophy buckle hangs by its own hook/tongue. Sized for trophy buckles up to 3.5 x 4.5 in (89 x 114 mm); a 4 x 5 in buckle overhangs the plate by about 10 mm top and bottom. Buckles are NOT included (customer's own).

**Vendor split.** Ponoko: the walnut board (hardwood). Pololu: the 12 birch parts. costing.py routes walnut at its Pololu-route rate (ESTIMATE).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> `personalize.py --csv` (name + 4 event tags) -> files | Store automation | Only the board engraving and the 4 tags change per order; deny-list sends association / school / brand names to NEEDS_REVIEW |
| Cut + engrave walnut board | Fabricator (Ponoko) | Off the laser finished; no stain, no paint |
| Cut 8 plate layers, cut + engrave 4 tags; pack flat with the board | Fabricator (Pololu kitting) | Or Ponoko cuts the birch too (one vendor) |
| Screws, wall anchors, felt dots, glue sachet | Hardware supplier, drop-shipped to the fabricator | Stock catalog items |
| Glue each lower layer, plate and tag; drive 4 screws per plate; hang on 2 screws | Customer (~20 min + 1 h glue) | Paper template on the box insert |
| Andrew | none | Test-fit the slot with 3 real trophy buckles once (first article) |
"""


@product
def rodeo_buckle_display_board():
    parts = build()
    prod = Product(
        SLUG, "Rodeo Buckle Display Board", PRICE, "sports",
        f"Rodeo buckle display board, {W:.0f} x {H:.0f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in), 12 mm deep at the "
        "tags: walnut board with an engraved rope border and the rider's name, four layered birch buckle plates "
        "with event tags, each holding one trophy buckle (customer's own, not included) by its hook in a slot. "
        "Hangs flat on the wall on two screws.",
        parts, components=components(), camera="front_3q", stand="wall", priority=1,
        hardware=["16 nickel-plated #2 x 1/4 in pan-head wood screws (plate corners)",
                  "2 nickel #8 x 1-1/4 in pan-head screws + 2 wall anchors (hanging)",
                  "4 clear felt bumper dots (back, bottom corners)",
                  "Wood glue sachet (~3 ml)"],
        assembly=[
            "Lay the walnut board face up. Each lower layer goes over one hook pocket: line its window up with the "
            "pocket in the board, glue it down (thin coat, keep glue 5 mm from the window).",
            "Glue each buckle plate on its lower layer so the 2.5 mm reveal is even all round, slot over the window.",
            "Glue each event tag on the band at the bottom of its plate. Weigh everything down with books for 1 hour.",
            "Drive a screw into each of the 4 corner holes of every plate (they bite into the pilot holes below).",
            "Stick the felt dots on the back at the bottom corners. Hang the board on 2 screws through the top "
            "corner holes (376 mm apart; anchors in drywall).",
            "Hang each buckle: tip it forward, push its hook (tongue) into the slot, let it drop into the pocket "
            "and rest flat on the plate. Buckles are your own; not included.",
        ],
        sample_text="CASSIDY REYES / BARRELS / BREAKAWAY / GOATS / POLES",
        personalization="Rider name (up to 16 characters) and 4 event tags (up to 10 characters each).",
    )
    prod.process_notes = NOTES + "\n" + TOUCH
    return prod
