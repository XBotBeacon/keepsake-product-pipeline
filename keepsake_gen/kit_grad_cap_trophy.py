"""Advanced flat-pack kit: graduation mortarboard trophy.

Concept: 09_Ideabook/concepts/round7/53-grad-cap.png (round7/PROMPT.md concept 53).

A layered walnut plinth with a gold mirror-acrylic plate carries two layered "books" (the
book-stack approach of kit_spelling_bee.py: covers + birch page rings + an upright spine whose
tabs drop into open notches in the covers). Here the page edges face the front and the spine is
the left end of each book. On the top book sits a layered mortarboard: a flared skull cap of
eight stacked rings (maple / 6 x walnut / maple, each a little larger than the one below) and a
three-layer board (maple / walnut / maple frame + walnut inset). A gold mirror-acrylic cord runs
from a brass Chicago-screw button at the centre of the board to the front edge, where the gold
acrylic tassel hangs on a 1/8 in brass pin that is sandwiched in a channel in the board's middle
layer. A maple diploma scroll with a gold acrylic seal stands in two slots on the plinth's top
tier in front of the books.

All engraving is on the TOP face of each sheet (upright parts face their top face outward), so
there are no mirrored files.

World: x right, y back (front faces -Y), z up, plinth centred on the origin.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import SLOT_CLEARANCE as SC
from model import Component, Part, Pose, Product
from products import product

# ------------------------------------------------------------------ parameters
PLATE_TEXT = "CLASS OF 2026 — VALEDICTORIAN"
FONT = "serif_bold"            # geom.FONTS key (Georgia Bold); never a direct font file

SHEET = (305.0, 508.0)          # Pololu's largest sheet, 12 x 20 in

tW3, tW6, tM3, tM6 = T("walnut_3"), T("walnut_6"), T("maple_3"), T("maple_6")
tB3, tG = T("birch_3"), T("acrylic_gold_3")

# ------------------------------------------------------------------ key dimensions (mm)
# plinth
LP, DP = 240.0, 175.0
TIER_IN = 6.0                   # top tier inset from the plinth edge
PLATE_W, PLATE_H = 210.0, 19.0
POCKET = 2.2                    # plate sits 2.2 mm into the plinth rings, 0.8 mm proud
PIN_IN = 7.0
PIN_HOLE = 1.8                  # #16 escutcheon pin (1.6 mm shank)
Z_LID = 4 * tW6                 # top of the walnut ring stack (25.6)
Z_TIER = Z_LID + tW3            # top of the full-size walnut lid (28.8)
Z_BOOKS = Z_TIER + tW6          # top of the tier (35.2)

# books
BL, BD = 200.0, 125.0           # cover size (x along the book, y front -> back)
N_PAGES = 8                     # birch 3 mm page rings per book
HP = N_PAGES * tB3              # page block (24.0)
BH = HP + 2 * tW3               # one book (30.4)
PAGE_STEP = 0.8                 # every other page ring is this much smaller, so page lines show
PAGE_IN = 3.0                   # page block recess at the front, back and right end
RING_WALL = 18.0
SP_TAB_W, SP_TAB_IN = 12.0, 12.0
BOOK_Y0 = -65.0                 # front edge of the bottom book
BOOKS = [  # (dx, dy, cover material, spine material)
    (0.0, 0.0, "maple_3", "walnut_6"),
    (-6.0, 4.0, "walnut_3", "maple_6"),
]

# mortarboard
CAP_LAYERS = ["maple_3"] + ["walnut_6"] * 8 + ["maple_3"]
CAP_BOT = (100.0, 86.0)         # bottom ring outer size
CAP_TOP = (126.0, 110.0)        # top ring outer size
CAP_R = 9.0
CAP_HOLE = (70.0, 58.0)         # common inner hole of every ring
BOARD = 186.0
FRAME_W = 10.0                  # maple frame around the walnut inset on top of the board
SCREW_HOLE = 5.3                # Chicago screw post, 5 mm
POST_HEAD_HOLE = 11.0
ROD_D = 3.175                   # 1/8 in brass rod (tassel pin)
ROD_L = 45.0
ROD_OUT = 7.0                   # how far the pin sticks out of the board's front edge
ROD_DX = 72.0                   # pin / cord end, right of the board centre
CORD_W = 6.0

# tassel (upright, local: x right, y up, origin = pin-hole centre)
TAS_HOLE = 3.5
TAS_LEN = 92.0

# scroll (upright, local: x right, y up, origin = left end on the tier top)
SC_LEN, SC_DIA = 120.0, 28.0
SC_X0 = -78.0
SC_TABS = (30.0, 90.0)
SC_TAB_W = 12.0


def _check_sheet(parts):
    for p in parts:
        minx, miny, maxx, maxy = p.shape.bounds
        w, h = sorted((maxx - minx, maxy - miny))
        if w > SHEET[0] or h > SHEET[1]:
            raise ValueError(f"{p.name} is {maxx - minx:.0f} x {maxy - miny:.0f} mm, larger than the "
                             f"{SHEET[0]:.0f} x {SHEET[1]:.0f} mm sheet")


def _diamond(cx, cy, rx, ry):
    return Polygon([(cx - rx, cy), (cx, cy + ry), (cx + rx, cy), (cx, cy - ry)])


def _spiral(cx, cy, r0, r1, turns, w):
    pts = []
    n = int(turns * 72)
    for i in range(n + 1):
        a = 2 * math.pi * turns * i / n
        r = r0 + (r1 - r0) * i / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return LineString(pts).buffer(w / 2, cap_style="round", join_style="round")


# ------------------------------------------------------------------ plinth
def plinth_parts(scroll_slots):
    outer = G.rrect(LP, DP, 4.0, -LP / 2, -DP / 2)
    hollow = G.rrect(LP - 48, DP - 48, 6.0, -LP / 2 + 24, -DP / 2 + 24)
    pocket = G.rect(PLATE_W + 0.4, POCKET + 2.0, -PLATE_W / 2 - 0.2, -DP / 2 - 2.0)
    ring = outer.difference(hollow).difference(pocket)
    px = PLATE_W / 2 - PIN_IN
    pins = unary_union([G.rect(2.4, 8.0, sx * px - 1.2, -DP / 2 + POCKET - 0.01) for sx in (-1, 1)])
    tier = G.rrect(LP - 2 * TIER_IN, DP - 2 * TIER_IN, 3.0, -LP / 2 + TIER_IN, -DP / 2 + TIER_IN)
    return [
        Part("plinth_bottom", "walnut_6", outer, poses=[Pose((0, 0, 0))],
             note="Solid bottom layer of the plinth."),
        Part("plinth_ring", "walnut_6", ring, poses=[Pose((0, 0, tW6)), Pose((0, 0, 3 * tW6))],
             note="2 identical hollow layers; the front notch is the plate pocket."),
        Part("plinth_ring_pins", "walnut_6", ring.difference(pins), poses=[Pose((0, 0, 2 * tW6))],
             note="Middle hollow layer: plinth_ring plus two small channels for the plate pins."),
        Part("plinth_lid", "walnut_3", outer, poses=[Pose((0, 0, Z_LID))],
             note="Full-size walnut lid over the rings; closes the top of the plate pocket."),
        Part("plinth_tier", "walnut_6", tier.difference(scroll_slots), poses=[Pose((0, 0, Z_TIER))],
             note="Raised top tier (6 mm inset). The two front slots take the diploma scroll tabs."),
    ]


def plate_part(text):
    shape = G.rrect(PLATE_W, PLATE_H, 1.5, -PLATE_W / 2, 0)
    holes = unary_union([G.circle(sx * (PLATE_W / 2 - PIN_IN), PLATE_H / 2, PIN_HOLE / 2, 24)
                         for sx in (-1, 1)])
    txt = G.text(text, FONT, 8.0, 0, 0, "center", tracking=0.4, max_w=PLATE_W - 2 * PIN_IN - 14)
    txt = G.fit_block_center(txt, 0, PLATE_H / 2)
    border = G.border_line(PLATE_W, PLATE_H, 2.4, 0.6, -PLATE_W / 2, 0, r=1.0)
    return Part("front_plate", "acrylic_gold_3", shape.difference(holes), engrave=unary_union([txt, border]),
                engrave_render="eng_black",
                poses=[upright(0, -DP / 2 + POCKET, tW6 + 0.1)],
                note="Gold mirror acrylic. Engrave the FRONT (unmirrored) face through the masking and leave "
                     "the masking on, so the customer can fill the letters black before peeling it.")


# ------------------------------------------------------------------ books
def book_frames():
    return [dict(k=k, bx=dx, by=BOOK_Y0 + dy, zb=Z_BOOKS + k * BH, cover=cm, spine=sm)
            for k, (dx, dy, cm, sm) in enumerate(BOOKS)]


def spine_tab_ys(by):
    c = BD / 2 - SP_TAB_IN - SP_TAB_W / 2
    return (by + BD / 2 - c, by + BD / 2 + c)


def cover_shape(bx, by):
    x0 = bx - BL / 2
    body = unary_union([G.rrect(BL, BD, 5.0, x0, by), G.rect(12.0, BD, x0, by)])  # square left end
    notches = unary_union([G.rect(tW6 + SC + 1.0, SP_TAB_W + SC, x0 - 1.0, y - (SP_TAB_W + SC) / 2)
                           for y in spine_tab_ys(by)])
    return body.difference(notches)


def page_ring(bx, by, step=0.0):
    x0, x1 = bx - BL / 2 + tW6, bx + BL / 2 - PAGE_IN - step
    y0, y1 = by + PAGE_IN + step, by + BD - PAGE_IN - step
    o = G.rect(x1 - x0, y1 - y0, x0, y0)
    i = G.rrect(x1 - x0 - 2 * RING_WALL, y1 - y0 - 2 * RING_WALL, 5.0, x0 + RING_WALL, y0 + RING_WALL)
    return o.difference(i)


def spine_shape():
    """Spine in its own upright frame: local x runs from the BACK of the book (0) to the front (BD),
    local y = height above the bottom of the book."""
    body = G.rect(BD, HP, 0, tW3)
    c = BD / 2 - SP_TAB_IN - SP_TAB_W / 2
    tabs = unary_union([G.rect(SP_TAB_W, BH, BD / 2 + s * c - SP_TAB_W / 2, 0) for s in (-1, 1)])
    return unary_union([body, tabs])


def spine_art():
    y0, y1 = tW3, tW3 + HP
    cy = (y0 + y1) / 2
    out = []
    for end in (0.0, BD):
        s = 1 if end == 0 else -1
        for off, w in ((24.0, 1.1), (27.5, 0.7), (31.0, 1.1)):
            x = end + s * off
            out.append(G.rect(w, HP - 4.0, x - w / 2, y0 + 2.0))
    out.append(_diamond(BD / 2, cy, 7.0, 5.5).difference(_diamond(BD / 2, cy, 4.6, 3.2)))
    out.append(_diamond(BD / 2, cy, 2.2, 1.6))
    for s in (-1, 1):
        out.append(G.line_rect(BD / 2 + s * 9.0, cy, BD / 2 + s * 30.0, cy, 0.8))
        out.append(G.circle(BD / 2 + s * 32.0, cy, 1.4, 16))
    return unary_union(out).buffer(0)


def book_parts(cap_outline):
    fr = book_frames()
    f0 = fr[0]
    ring = page_ring(f0["bx"], f0["by"])
    ring_b = page_ring(f0["bx"], f0["by"], PAGE_STEP)
    cover = cover_shape(f0["bx"], f0["by"])
    sp, art = spine_shape(), spine_art()
    top = fr[-1]
    covers = {}
    ring_poses, ring_b_poses, spines = [], [], {}
    for f in fr:
        dx, dy = f["bx"] - f0["bx"], f["by"] - f0["by"]
        covers.setdefault(f["cover"], []).append(Pose((dx, dy, f["zb"])))
        if f is not top:
            covers[f["cover"]].append(Pose((dx, dy, f["zb"] + tW3 + HP)))
        for j in range(N_PAGES):
            (ring_poses if j % 2 == 0 else ring_b_poses).append(Pose((dx, dy, f["zb"] + tW3 + j * tB3)))
        # upright, then turned so the top face looks out of the LEFT end (-X); local x -> -Y
        spines.setdefault(f["spine"], []).append(
            Pose((f["bx"] - BL / 2 + tW6, f["by"] + BD, f["zb"]), (90, 0, -90)))
    dx, dy = top["bx"] - f0["bx"], top["by"] - f0["by"]
    outline = affinity.translate(cap_outline, -dx, -dy)
    guide = outline.buffer(-1.0).exterior.buffer(0.3)          # hidden under the cap once glued
    parts = []
    for mat, poses in covers.items():
        nm = "book_cover_" + mat.split("_")[0]
        parts.append(Part(nm, mat, cover, poses=poses,
                          note="Book cover. The two open notches at the left end take the spine tabs."))
    parts += [
        Part("book_top_cover", top["cover"], cover, engrave=guide,
             poses=[Pose((dx, dy, top["zb"] + tW3 + HP))],
             note="Top cover of the top book; the faint engraved outline shows where the cap is glued."),
        Part("book_page_ring", "birch_3", ring, poses=ring_poses,
             note=f"Page layers, full size ({N_PAGES // 2} per book, alternating with book_page_ring_step)."),
        Part("book_page_ring_step", "birch_3", ring_b, poses=ring_b_poses,
             note=f"Page layers {PAGE_STEP} mm smaller at the front, back and right ({N_PAGES // 2} per book); "
                  "alternating them makes the page lines show."),
    ]
    for mat, poses in spines.items():
        parts.append(Part("book_spine_" + mat.split("_")[0], mat, sp, engrave=art, poses=poses,
                          note="Book spine (left end). Its four tabs drop into the cover notches."))
    return parts, top


# ------------------------------------------------------------------ mortarboard
def cap_frame(top):
    cx, cy = top["bx"], top["by"] + BD / 2
    z0 = top["zb"] + BH
    return cx, cy, z0


def cap_ring_outline(i, cx, cy):
    k = i / (len(CAP_LAYERS) - 1)
    w = CAP_BOT[0] + (CAP_TOP[0] - CAP_BOT[0]) * k
    d = CAP_BOT[1] + (CAP_TOP[1] - CAP_BOT[1]) * k
    return G.rrect(w, d, CAP_R, cx - w / 2, cy - d / 2)


def cap_parts(cx, cy, z0):
    hole = G.rrect(CAP_HOLE[0], CAP_HOLE[1], 6.0, cx - CAP_HOLE[0] / 2, cy - CAP_HOLE[1] / 2)
    parts, z = [], z0
    for i, mat in enumerate(CAP_LAYERS):
        o = cap_ring_outline(i, cx, cy)
        w = o.bounds[2] - o.bounds[0]
        nm = f"cap_ring_{i + 1}"
        parts.append(Part(nm, mat, o.difference(hole), poses=[Pose((0, 0, z))],
                          note=f"Skull-cap layer {i + 1} of {len(CAP_LAYERS)} from the bottom ({w:.0f} mm wide). "
                               "Every ring is a little larger than the one below, so the stack flares."))
        z += T(mat)
    plug = G.rrect(CAP_HOLE[0] - 0.6, CAP_HOLE[1] - 0.6, 5.7, cx - CAP_HOLE[0] / 2 + 0.3,
                   cy - CAP_HOLE[1] / 2 + 0.3).difference(G.circle(cx, cy, POST_HEAD_HOLE / 2, 32))
    parts.append(Part("board_plug", "walnut_6", plug, poses=[Pose((0, 0, z - tW6))],
                      note="Glued centred under the board; drops into the top of the cap rings to locate the "
                           "board. Cut from the centre of a cap ring."))
    return parts, z


def board_parts(cx, cy, zb):
    h = BOARD / 2
    sq = G.rrect(BOARD, BOARD, 2.0, cx - h, cy - h)
    screw = G.circle(cx, cy, SCREW_HOLE / 2, 32)
    rod_x = cx + ROD_DX
    front = cy - h
    channel = G.rect(ROD_D + SC, ROD_L - ROD_OUT + 1.0, rod_x - (ROD_D + SC) / 2, front - 1.0)
    frame_in = G.rrect(BOARD - 2 * FRAME_W, BOARD - 2 * FRAME_W, 1.0, cx - h + FRAME_W, cy - h + FRAME_W)
    inset = G.rrect(BOARD - 2 * FRAME_W - 0.4, BOARD - 2 * FRAME_W - 0.4, 0.8,
                    cx - h + FRAME_W + 0.2, cy - h + FRAME_W + 0.2)
    inset_eng = G.border_line(BOARD - 2 * FRAME_W - 0.4, BOARD - 2 * FRAME_W - 0.4, 4.0, 0.6,
                              cx - h + FRAME_W + 0.2, cy - h + FRAME_W + 0.2, r=1.0)
    z1, z2 = zb + tM3, zb + tM3 + tW3
    return [
        Part("board_bottom", "maple_3", sq.difference(screw),
             poses=[Pose((0, 0, zb))],
             note="Bottom layer of the mortarboard. The Chicago-screw post head bears on its underside (inside the plug hole)."),
        Part("board_core", "walnut_3", sq.difference(screw).difference(channel), poses=[Pose((0, 0, z1))],
             note="Walnut middle layer. The channel at the front holds the 1/8 in brass tassel pin."),
        Part("board_frame", "maple_3", sq.difference(frame_in), poses=[Pose((0, 0, z2))],
             note="Maple frame on top of the board."),
        Part("board_inset", "walnut_3", inset.difference(screw), engrave=inset_eng, poses=[Pose((0, 0, z2))],
             note="Walnut panel that fills the maple frame (engraved inset line)."),
    ], z2 + tW3, rod_x, front


def cord_part(cx, cy, z_top, rod_x, front):
    pts = [(cx, cy), (rod_x, front + 4.0)]
    strip = LineString([(cx, cy), (rod_x, front)]).buffer(CORD_W / 2, cap_style="flat")
    knob = G.circle(cx, cy, 8.0, 48)
    shape = unary_union([strip, knob]).intersection(
        G.rect(BOARD, BOARD, cx - BOARD / 2, cy - BOARD / 2)).difference(G.circle(cx, cy, SCREW_HOLE / 2, 32))
    # rope twist: short diagonal grooves along the cord
    L = math.dist(*pts) + 4.0
    ux, uy = (rod_x - cx) / L, (front - cy) / L
    nx, ny = -uy, ux
    grooves = []
    s = 13.0
    while s < L - 3.0:
        px, py = cx + ux * s, cy + uy * s
        a = (px - nx * 2.2 - ux * 1.6, py - ny * 2.2 - uy * 1.6)
        b = (px + nx * 2.2 + ux * 1.6, py + ny * 2.2 + uy * 1.6)
        grooves.append(LineString([a, b]).buffer(0.35))
        s += 4.0
    ring = G.circle(cx, cy, 6.6, 48).difference(G.circle(cx, cy, 6.0, 48))
    eng = unary_union(grooves + [ring]).intersection(shape.buffer(-0.6))
    return Part("tassel_cord", "acrylic_gold_3", shape, engrave=eng, engrave_render="eng_gold",
                poses=[Pose((0, 0, z_top))],
                note="Gold mirror-acrylic cord: lies on the board from the centre button to the front edge, "
                     "above the tassel pin. Clamped by the Chicago screw.")


def tassel_shapes():
    loop = G.circle(0, 0, 5.0, 48)
    neck = G.rect(3.4, 6.0, -1.7, -9.0)
    ball = G.circle(0, -13.0, 6.5, 48)
    collar = G.rrect(13.0, 5.0, 1.2, -6.5, -23.5)
    skirt = Polygon([(-6.0, -19.5), (6.0, -19.5), (12.5, -33.0), (-12.5, -33.0)])
    n, sw, gap = 7, 2.7, 1.2
    width = n * sw + (n - 1) * gap
    strands = []
    for i in range(n):
        x0 = -width / 2 + i * (sw + gap)
        ln = TAS_LEN - 33.0 - (0.0, 2.0, 0.5, 3.0, 1.0, 2.5, 0.0)[i]
        strands.append(G.rrect(sw, ln + 2.0, sw / 2 - 0.01, x0, -33.0 - ln))
    band = G.rect(width, 4.0, -width / 2, -36.0)
    shape = unary_union([loop, neck, ball, collar, skirt, band] + strands).buffer(0.3).buffer(-0.3)
    shape = shape.difference(G.circle(0, 0, TAS_HOLE / 2, 32))
    eng = unary_union([
        G.line_rect(-5.4, -21.0, 5.4, -21.0, 0.6),
        G.circle(-2.0, -11.0, 1.6, 24),                       # highlight on the ball
        G.line_rect(-10.0, -31.0, 10.0, -31.0, 0.6),
    ]).intersection(shape.buffer(-0.5))
    return shape, eng


def tassel_part(rod_x, front, z_rod):
    shape, eng = tassel_shapes()
    # the hole hangs on the pin: hole top touches the pin top
    hole_c = z_rod - (TAS_HOLE - ROD_D) / 2
    y_back = front - 1.0
    return Part("tassel", "acrylic_gold_3", affinity.translate(shape, rod_x, 0),
                engrave=affinity.translate(eng, rod_x, 0), engrave_render="eng_gold",
                poses=[upright(0, y_back, hole_c)],
                note="Gold mirror-acrylic tassel; hangs freely on the brass pin at the front of the board.")


# ------------------------------------------------------------------ diploma scroll
def scroll_shapes():
    r_l, r_r = SC_DIA / 2 + 1.0, SC_DIA / 2
    body = unary_union([G.rect(SC_LEN - r_l - r_r, SC_DIA - 2.0, r_l, 1.0),
                        G.circle(r_l, r_l, r_l, 64), G.circle(SC_LEN - r_r, r_r, r_r, 64)])
    tabs = unary_union([G.rect(SC_TAB_W, tW6 + 1.0, x - SC_TAB_W / 2, -tW6) for x in SC_TABS])
    shape = unary_union([body, tabs]).buffer(0.4).buffer(-0.4)
    lines = unary_union([G.line_rect(r_l + 6.0, y, SC_LEN - r_r - 4.0, y, 0.5) for y in (6.0, 21.0)])
    end_disc = G.circle(r_l, r_l, r_l - 0.6, 64)
    spiral = _spiral(r_l, r_l, 1.4, r_l - 3.2, 2.6, 1.1)
    edge = end_disc.exterior.buffer(0.35).intersection(end_disc.buffer(-0.5))
    seal_c = (SC_LEN - 30.0, SC_DIA / 2)
    return dict(shape=shape, lines=lines, disc=end_disc, disc_eng=unary_union([spiral, edge]),
                seal_c=seal_c, r_l=r_l)


def seal_shape(cx, cy):
    disc = G.circle(cx, cy, 10.5, 64)
    tails = []
    for s in (-1, 1):
        x_top, x_bot = cx + s * 2.5, cx + s * 9.0
        tail = Polygon([(x_top - 3.2, cy), (x_top + 3.2, cy), (x_bot + 3.4, 0.0), (x_bot, 3.0), (x_bot - 3.4, 0.0)])
        tails.append(tail)
    shape = unary_union([disc] + tails).buffer(0.3).buffer(-0.3)
    ring = G.circle(cx, cy, 8.4, 64).difference(G.circle(cx, cy, 7.7, 64))
    star = G.star(cx, cy, 5.2, 2.2, 5)
    return shape, unary_union([ring, star])


def scroll_parts(y_back):
    S = scroll_shapes()
    tr = lambda g: affinity.translate(g, SC_X0, 0)
    seal, seal_eng = seal_shape(*S["seal_c"])
    parts = [
        Part("scroll_body", "maple_6", tr(S["shape"]), engrave=tr(S["lines"]),
             poses=[upright(0, y_back, Z_BOOKS)],
             note="Maple diploma scroll; its two tabs stand in the slots of the plinth tier."),
        Part("scroll_end", "maple_3", tr(S["disc"]), engrave=tr(S["disc_eng"]),
             poses=[upright(0, y_back - tM6, Z_BOOKS)],
             note="Rolled end of the scroll (engraved spiral); glue on the left end of the scroll body."),
        Part("scroll_seal", "acrylic_gold_3", tr(seal), engrave=tr(seal_eng), engrave_render="eng_gold",
             poses=[upright(0, y_back - tM6, Z_BOOKS)],
             note="Gold mirror-acrylic seal and ribbon; glue on the front of the scroll."),
    ]
    slots = unary_union([G.rect(SC_TAB_W + SC, tM6 + SC, SC_X0 + x - (SC_TAB_W + SC) / 2, y_back - tM6 - SC / 2)
                         for x in SC_TABS])
    return parts, slots


# ------------------------------------------------------------------ product
def build(plate_text=PLATE_TEXT):
    fr = book_frames()
    top = fr[-1]
    cx, cy, zc = cap_frame(top)
    cparts, z_board = cap_parts(cx, cy, zc)
    bparts, z_top, rod_x, front = board_parts(cx, cy, z_board)
    z_rod = z_board + tM3 + tW3 / 2
    cord = cord_part(cx, cy, z_top, rod_x, front)
    tassel = tassel_part(rod_x, front, z_rod)
    sparts, slots = scroll_parts(BOOK_Y0 - 0.3)
    books, _ = book_parts(cap_ring_outline(0, cx, cy))
    parts = plinth_parts(slots) + [plate_part(plate_text)] + books + cparts + bparts + [cord, tassel] + sparts
    _check_sheet(parts)

    comps = []
    px = PLATE_W / 2 - PIN_IN
    zp = tW6 + 0.1 + PLATE_H / 2
    for sx in (-1, 1):
        comps.append(Component(f"plate_pin_shank_{'L' if sx < 0 else 'R'}", "cyl", (0.8, 11.0), "brass",
                               [Pose((sx * px, -DP / 2 + POCKET + 8.0, zp), (90, 0, 0))]))
        comps.append(Component(f"plate_pin_head_{'L' if sx < 0 else 'R'}", "cyl", (1.9, 1.0), "brass",
                               [Pose((sx * px, -DP / 2 + POCKET - tG, zp), (90, 0, 0))]))
    for sx in (-1, 1):
        for sy in (-1, 1):
            comps.append(Component("bumper_foot", "cyl", (5.0, 2.0), "rubber",
                                   [Pose((sx * (LP / 2 - 14), sy * (DP / 2 - 14), -2.0))]))
    # tassel pin: 1/8 in brass rod in the board_core channel, sticking out of the front edge
    comps.append(Component("tassel_pin", "cyl", (ROD_D / 2, ROD_L), "brass",
                           [Pose((rod_x, front + ROD_L - ROD_OUT, z_rod), (90, 0, 0))]))
    # Chicago screw: post head under the board (inside the plug hole), screw head = the button
    comps.append(Component("chicago_post_head", "cyl", (4.5, 1.2), "brass",
                           [Pose((cx, cy, z_board - 1.2))]))
    comps.append(Component("chicago_post", "cyl", (2.5, 12.0), "brass", [Pose((cx, cy, z_board))]))
    comps.append(Component("chicago_button", "cyl", (5.0, 1.6), "brass", [Pose((cx, cy, z_top + tG))]))
    comps.append(Component("chicago_button_dome", "cyl", (3.6, 1.2), "brass", [Pose((cx, cy, z_top + tG + 1.6))]))

    height = z_top + tG + 2.8
    pieces = sum(p.qty for p in parts)
    summary = (f"Graduation mortarboard trophy, about {LP:.0f} mm wide x {DP:.0f} mm deep x {height:.0f} mm tall. "
               f"A layered walnut plinth with a gold mirror-acrylic plate (\"{plate_text}\") carries two layered "
               "books (maple and walnut covers, birch page layers, engraved spines). On top sits a layered "
               "mortarboard: a flared ten-layer walnut and maple skull cap under a 186 mm maple-and-walnut "
               "board, with a gold acrylic cord from a brass button to a gold acrylic tassel hanging on a brass "
               f"pin. A maple diploma scroll with a gold seal stands in front of the books. {pieces} laser pieces.")
    hardware = [
        "1 x solid brass Chicago screw (binding post), 5 mm post x 12 mm, ~10 mm flat head: the board's centre button",
        "1 x brass rod 1/8 in (3.2 mm) x 45 mm (cut from a 12 in K&S brass rod, or a 3 x 45 mm brass dowel pin): "
        "tassel pin",
        "2 x solid brass escutcheon pins, #16 x 1/2 in (1.6 mm shank, round head): decorative plate pins",
        "4 x clear self-adhesive bumper feet, 10 mm dia x 2-3 mm (3M Bumpon SJ5302 or similar)",
        "Wood glue (Titebond II), 1 small bottle: plinth, books, cap and board layers",
        "Medium CA glue, 5 g: plate, tassel pin, scroll end and seal",
        "Black fill for the plate letters: 1 black paint marker (fine tip) or Rub 'n Buff 'Ebony' (optional)",
    ]
    assembly = [
        "Lay out the parts by the proof sheet. Leave the paper masking on the gold plate for now; peel the "
        "film from the gold cord, tassel and seal.",
        "Optional (5 min): fill the plate letters with the black marker through the masking, let it dry "
        "15 minutes, then peel the masking.",
        "Plinth: glue plinth_ring onto plinth_bottom, then plinth_ring_pins (the one with the two small "
        "channels), then the second plinth_ring, all edges flush; the front notches form the plate pocket. "
        "Glue the full-size walnut plinth_lid on top, then the smaller plinth_tier centred on it (6 mm "
        "border all round, the two slots at the front). Clamp or weight for 30 minutes.",
        "Plate: two dots of CA in the pocket, press the plate in (text the right way up). Push the two "
        "escutcheon pins through the plate holes into the channels behind (a drop of CA each). Stick the "
        "4 bumper feet under the plinth.",
        "Books (both the same way): put the spine's bottom tabs in the left-end notches of a cover, engraved "
        "face out. Glue 8 birch page rings onto the cover against the spine, 3 mm in from the front, back "
        "and right edges, alternating full-size and _step rings (start with a full-size one). Glue the second cover on top so the spine's top tabs sit in its notches. Bottom "
        "book: maple covers + walnut spine. Top book: walnut cover, maple spine, and book_top_cover (the one "
        "with the engraved outline) on top.",
        "Stack the books on the tier with wood glue: bottom book with its spine on the left, its front edge "
        "flush with the back of the two tier slots and centred left-right; top book about 6 mm further left "
        "and 4 mm further back.",
        "Skull cap: glue cap_ring_1 (maple) inside the engraved outline on the top book, then cap_ring_2 to "
        "cap_ring_9 (walnut, each one larger) and cap_ring_10 (maple), centred, so the cap flares upward.",
        "Board: glue board_core (walnut, with the front channel) on board_bottom (maple), edges flush. Push the "
        "brass rod into the channel so 7 mm sticks out of the front edge (a drop of CA). Glue the maple "
        "board_frame on top and the walnut board_inset inside it. Glue board_plug centred under the board "
        "(its 11 mm hole goes round the centre hole).",
        "Button: push the Chicago-screw post up through the board from below, lay the gold cord on top "
        "(round end over the hole, the strip pointing at the pin), and screw the button into the post finger-tight.",
        "Set the board on the cap so the plug drops into the top ring and the pin points to the front "
        "(glue it, or leave it dry to keep the board removable). Hang the tassel on the pin.",
        "Diploma: CA-glue the spiral end disc on the left end of the scroll and the gold seal on the right "
        "part, then press the scroll's two tabs into the tier slots in front of the books (a drop of glue).",
    ]
    process = (
        "Price $139 is a guess at retail for a ~240 mm walnut, maple and gold-acrylic trophy kit with about "
        f"{pieces} pieces; it needs a costing pass. "
        "PLATE_TEXT is a parameter: build(plate_text=...) in kit_grad_cap_trophy.py (module constant PLATE_TEXT); "
        "the text shrinks to fit the plate (about 34 characters at a readable size). Only front_plate changes per order. "
        "FONT: Georgia Bold through geom.py's FONTS key 'serif_bold'; the seal star, spiral, spine ornaments "
        "and tassel are drawn geometry, not glyphs. "
        "ENGRAVING is on the TOP face of every sheet only (upright parts face their top face outward), so "
        "there are no mirrored or two-sided files. "
        "FINISHES: none needed off the laser. The plate letters read frosted on gold; black fill through the "
        "masking is an optional customer step. The concept's brass plate is replaced by gold mirror acrylic, and "
        "the concept's brass tassel by gold mirror acrylic, so everything comes off the laser. "
        "BOOKS reuse kit_spelling_bee.py's cover / page ring / tabbed spine approach, turned so the page edges "
        "face the front (as in the picture) and the spine is the left end. Pages are 3 mm birch for finer page "
        "lines. "
        "Sheets (305 x 508 mm max; largest parts are the plinth layers, 240 x 175 mm): walnut 6 mm x 3 "
        "(5 plinth layers; 8 cap rings, spine and plug nest in the plinth-ring centres), walnut 3 mm x 2 (plinth lid, 2 "
        "covers, board core and inset), maple 3 mm x 2 (2 covers, 2 cap trims, board bottom and frame, scroll "
        "end), maple 6 mm x 1 part sheet (spine, scroll), birch 3 mm x 4 (16 page rings, 4 per sheet; centres "
        "free), gold mirror acrylic 3 mm x 1 part sheet (plate, cord, tassel, seal). "
        "NEEDS A TEST CUT: the tassel strands (2.7 mm acrylic fingers with 1.2 mm gaps), the 1/8 in rod fit in "
        "the 3.2 mm walnut channel, and the Chicago-screw clamp (cord + two 3.2 mm layers on a 12 mm post)."
        "\n\n## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut + engrave all sheets, leave the masking on the gold plate, pack the sheets flat with a printed "
        "assembly sheet / QR | Fabricator (e.g. Pololu) | Every part comes off the laser finished: no sanding, "
        "staining, painting or gluing by us. Parts stay tabbed in the sheets |\n"
        "| Chicago screw, 1/8 in brass rod (pre-cut 45 mm), escutcheon pins, bumper feet, wood glue, CA, "
        "black marker | Hardware supplier (e.g. Amazon / McMaster) | Pre-counted bag drop-shipped to the "
        "fabricator or straight to the customer. Ask for pre-cut rod or 3 x 45 mm brass dowel pins so nobody "
        "cuts rod |\n"
        "| Optional black fill of the plate letters (5 min) | Customer | Recipe in the assembly steps |\n"
        "| Gluing plinth, books, cap and board (about 1 h + drying) | Customer | Video via QR |\n"
        "| Order intake: set PLATE_TEXT, run `python run_kits.py grad-cap-trophy`, send the front_plate SVG | "
        "Andrew | Remove it with a web form that writes the plate text, runs the generator and emails the file "
        "to the fabricator; the rest of the kit is the same for every order and can be cut in batches |\n"
        "| First-batch test cut (tassel strands, rod channel, Chicago-screw clamp) | Andrew (once) | Ask Pololu "
        "for one sample before listing |\n"
        "| Bagging hardware with the sheets | Andrew (only if the fabricator will not stock bags) | Ask the "
        "fabricator to stock pre-counted bags, or ship the bag separately from the supplier |\n"
    )
    return Product(
        "grad-cap-trophy", "Graduation Mortarboard Trophy", 139, "award", summary, parts,
        components=comps, hardware=hardware, assembly=assembly,
        sample_text=plate_text,
        personalization="Plate text (class year / honour / name, about 34 characters).",
        camera="front_3q", stand="table", priority=1, process_notes=process,
    )


@product
def grad_cap_trophy():
    return build(PLATE_TEXT)
