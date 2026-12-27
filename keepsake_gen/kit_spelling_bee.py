"""Advanced flat-pack kit: spelling-bee book stack trophy.

Concept: 09_Ideabook/concepts/round6/42-spelling-bee.png (round6/PROMPT.md concept 42).

A layered walnut plinth with a gold mirror-acrylic front plate carries a stack of three
"books". Each book is a walnut cover, four birch page rings and a second walnut cover; an
upright spine panel (walnut / maple / walnut) is engraved with bands and a leafy vine, and its
four tabs drop into open notches in the covers' front edges (the tab ends show as the small
squares at the spine ends in the picture). On the top book sits a walnut rail: a row of maple
letter tiles stands in slots (one tile per letter of WORD, rail length follows the word) behind
a walnut "comb" whose posts stand between the tiles; the comb's two tabs pin the rail to the top
cover. A small layered bee (walnut core, maple face, striped walnut overlay, clear acrylic wings)
stands on two leg tabs at the right end of the rail.

All engraving is on the TOP face of each sheet (upright parts face their top face forward), so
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
WORD = "CHAMPION"
PLATE_TEXT = "REGIONAL SPELLING BEE 2026"
FONT = "serif_bold"            # Georgia Bold, one of the fonts geom.py ships with

SHEET = (305.0, 508.0)          # Pololu's largest sheet, 12 x 20 in

tW3, tW6, tM3, tM6 = T("walnut_3"), T("walnut_6"), T("maple_3"), T("maple_6")
tP, tA, tG = T("birch_6"), T("acrylic_clear_3"), T("acrylic_gold_3")

# ------------------------------------------------------------------ key dimensions (mm)
# books
BL, BD = 250.0, 150.0           # cover size (x along the spine, y front -> back)
N_PAGES = 4                     # birch page rings per book
HP = N_PAGES * tP               # page block height (24.0)
BH = HP + 2 * tW3               # one book (30.4)
PAGE_INSET = 4.0                # covers overhang the page block at the ends and back
RING_WALL = 20.0
SP_TAB_W, SP_TAB_IN = 12.0, 8.0  # spine tabs: width, distance from spine end
BOOK_OFFSETS = [(0.0, 0.0), (-5.0, 3.0), (4.0, -2.0)]   # (dx, dy) bottom -> top, as stacked
SPINE_MATS = ["walnut_6", "maple_6", "walnut_6"]

# plinth
LP, DP = 280.0, 180.0
PLATE_W, PLATE_H = 240.0, 19.0
POCKET = 2.2                    # plate sits 2.2 mm into the plinth, 0.8 mm proud
PIN_IN = 7.0                    # escutcheon pin centre from the plate ends
PIN_HOLE = 1.8                  # #16 escutcheon pin shank (1.6 mm)
Z_CAP = 4 * tW6                 # top of the walnut plinth layers (25.6)
Z_BOOKS = Z_CAP + tM3           # plinth top (28.8)
BOOK_Y0 = -DP / 2 + 15.0        # front edge of the bottom book

# rail + tiles
TILE_GAP = 2.5
TILE_PITCH_MAX = 22.0
TILE_VIS_H = 34.0               # tile height above the rail
TILE_TAB_W = 12.0
RAIL_END = 8.0                  # rail length past the first / last tile gap
RAIL_D = 24.0
RAIL_Y_FRONT = 9.0              # rail front edge behind the top book's front edge
COMB_Y = 3.5                    # comb slot front edge (rail-local y)
TILE_Y = COMB_Y + tW6 + SC + 3.0  # tile slot front edge (rail-local y)
POST_W, POST_H = 6.0, 11.0       # comb posts: width, height above the rail
COMB_TAB_W = 14.0

# bee (core local frame: x right, z up, origin = where the feet meet the cover)
BEE_LEFT = 37.0                 # antenna ball tip to the left of the bee origin
BEE_LEG_R = 9.6                 # right edge of the rear leg tab
BEE_FEET = (-16.0, 8.0)         # leg-tab centres
BEE_GAP = 1.2                   # clearance between the rail end and the antenna tip


def _check_sheet(parts):
    for p in parts:
        minx, miny, maxx, maxy = p.shape.bounds
        w, h = sorted((maxx - minx, maxy - miny))
        if w > SHEET[0] or h > SHEET[1]:
            raise ValueError(f"{p.name} is {maxx - minx:.0f} x {maxy - miny:.0f} mm, larger than the "
                             f"{SHEET[0]:.0f} x {SHEET[1]:.0f} mm sheet")


def _band(x0, x1, y, w):
    return G.line_rect(x0, y, x1, y, w)


def _diamond(cx, cy, rx, ry):
    return Polygon([(cx - rx, cy), (cx, cy + ry), (cx + rx, cy), (cx, cy - ry)])


def _star4(cx, cy, rx, ry, k=0.22):
    ix, iy = rx * k, ry * k
    return Polygon([(cx - rx, cy), (cx - ix, cy + iy), (cx, cy + ry), (cx + ix, cy + iy),
                    (cx + rx, cy), (cx + ix, cy - iy), (cx, cy - ry), (cx - ix, cy - iy)])


# ------------------------------------------------------------------ art
def spine_art(x0, x1, y0, y1):
    """Engraved spine decoration in the body band x0..x1, y0..y1:
    three bars near each end and a leafy vine with a four-point star in the middle."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    h = y1 - y0
    out = []
    for side in (-1, 1):
        end = x0 if side < 0 else x1
        for k, off in enumerate((24.0, 28.0, 32.0)):
            x = end - side * off
            w = 1.1 if k != 1 else 0.7
            out.append(G.rect(w, h - 4.0, x - w / 2, y0 + 2.0))
        # vine from the star to near the bars
        a, b = cx + side * 11.0, end - side * 44.0
        out.append(G.line_rect(min(a, b), cy, max(a, b), cy, 0.8))
        out.append(_diamond(b + side * 2.6, cy, 3.0, 2.4))
        for j in range(3):
            px = b - side * (5.0 + 8.0 * j)
            for s in (1, -1):
                ang = (180.0 if side > 0 else 0.0) + s * 38.0
                leaf = affinity.translate(G.ellipse(0, 0, 3.2, 1.25), 3.0, 0)
                leaf = affinity.rotate(leaf, ang, origin=(0, 0))
                out.append(affinity.translate(leaf, px, cy))
    out.append(_star4(cx, cy, 8.0, h * 0.40))
    return unary_union(out).buffer(0)


def tile_letter(ch, w, cx, base_y):
    cap = min(16.0, w * 0.82)
    g = G.text(ch, FONT, cap, 0, 0, "center")
    return G.fit_block_center(g, cx, base_y + TILE_VIS_H * 0.57) if not g.is_empty else None


# ------------------------------------------------------------------ plinth
def plinth_parts():
    outer = G.rrect(LP, DP, 4.0, -LP / 2, -DP / 2)
    hollow = G.rrect(LP - 48, DP - 48, 6.0, -LP / 2 + 24, -DP / 2 + 24)
    pocket = G.rect(PLATE_W + 0.4, POCKET + 2.0, -PLATE_W / 2 - 0.2, -DP / 2 - 2.0)
    ring = outer.difference(hollow).difference(pocket)
    px = PLATE_W / 2 - PIN_IN
    pins = unary_union([G.rect(2.4, 8.0, sx * px - 1.2, -DP / 2 + POCKET - 0.01) for sx in (-1, 1)])
    cap_eng = G.border_line(LP, DP, 4.5, 1.0, -LP / 2, -DP / 2, r=2.0)
    return [
        Part("plinth_bottom", "walnut_6", outer, poses=[Pose((0, 0, 0))],
             note="Solid bottom layer of the plinth."),
        Part("plinth_ring", "walnut_6", ring, poses=[Pose((0, 0, tW6)), Pose((0, 0, 3 * tW6))],
             note="2 identical hollow layers; the front notch is the plate pocket."),
        Part("plinth_ring_pins", "walnut_6", ring.difference(pins), poses=[Pose((0, 0, 2 * tW6))],
             note="Middle hollow layer: same as plinth_ring plus two small channels for the plate pins."),
        Part("plinth_cap", "maple_3", outer, engrave=cap_eng, poses=[Pose((0, 0, Z_CAP))],
             note="Maple top of the plinth; the engraved line frames the book stack."),
    ]


def plate_part(text):
    shape = G.rrect(PLATE_W, PLATE_H, 1.5, -PLATE_W / 2, 0)
    holes = unary_union([G.circle(sx * (PLATE_W / 2 - PIN_IN), PLATE_H / 2, PIN_HOLE / 2, 24)
                         for sx in (-1, 1)])
    cap = 8.2
    txt = G.text(text, FONT, cap, 0, 0, "center", tracking=0.5, max_w=PLATE_W - 2 * PIN_IN - 22)
    txt = G.fit_block_center(txt, 0, PLATE_H / 2)
    border = G.border_line(PLATE_W, PLATE_H, 2.4, 0.6, -PLATE_W / 2, 0, r=1.0)
    eng = unary_union([txt, border])
    return Part("front_plate", "acrylic_gold_3", shape.difference(holes), engrave=eng,
                engrave_render="eng_black",
                poses=[upright(0, -DP / 2 + POCKET, tW6 + 0.1)],
                note="Gold mirror acrylic. Engrave the FRONT (unmirrored) face through the masking and leave "
                     "the masking on, so the customer can fill the letters black before peeling it.")


# ------------------------------------------------------------------ books
def book_frames():
    out = []
    for k, (dx, dy) in enumerate(BOOK_OFFSETS):
        out.append(dict(k=k, bx=dx, by=BOOK_Y0 + dy, zb=Z_BOOKS + k * BH, mat=SPINE_MATS[k]))
    return out


def cover_shape(bx, by):
    body = unary_union([G.rrect(BL, BD, 4.0, bx - BL / 2, by), G.rect(BL, 12.0, bx - BL / 2, by)])
    notches = unary_union([G.rect(SP_TAB_W + SC, tW6 + SC + 1.0,
                                  x - (SP_TAB_W + SC) / 2, by - 1.0)
                           for x in spine_tab_xs(bx)])
    return body.difference(notches)


def spine_tab_xs(bx):
    c = BL / 2 - SP_TAB_IN - SP_TAB_W / 2
    return (bx - c, bx + c)


def page_ring(bx, by):
    x0, x1 = bx - BL / 2 + PAGE_INSET, bx + BL / 2 - PAGE_INSET
    y0, y1 = by + tW6, by + BD - PAGE_INSET
    o = G.rect(x1 - x0, y1 - y0, x0, y0)
    i = G.rrect(x1 - x0 - 2 * RING_WALL, y1 - y0 - 2 * RING_WALL, 5.0, x0 + RING_WALL, y0 + RING_WALL)
    return o.difference(i)


def spine_shape(bx):
    body = G.rect(BL, HP, bx - BL / 2, tW3)
    tabs = unary_union([G.rect(SP_TAB_W, BH, x - SP_TAB_W / 2, 0) for x in spine_tab_xs(bx)])
    return unary_union([body, tabs])


def book_parts(top_cover_slots):
    fr = book_frames()
    # Covers / rings / spines are the same shape for every book; their 2D shapes are drawn at
    # the bottom book's position and the poses shift them.
    f0 = fr[0]
    cover = cover_shape(f0["bx"], f0["by"])
    ring = page_ring(f0["bx"], f0["by"])
    sp = spine_shape(f0["bx"])
    art = spine_art(f0["bx"] - BL / 2, f0["bx"] + BL / 2, tW3, tW3 + HP)
    cover_poses, ring_poses = [], []
    spine_poses = {"walnut_6": [], "maple_6": []}
    top = fr[-1]
    for f in fr:
        dx, dy = f["bx"] - f0["bx"], f["by"] - f0["by"]
        cover_poses.append(Pose((dx, dy, f["zb"])))
        if f is not top:
            cover_poses.append(Pose((dx, dy, f["zb"] + tW3 + HP)))
        for j in range(N_PAGES):
            ring_poses.append(Pose((dx, dy, f["zb"] + tW3 + j * tP)))
        spine_poses[f["mat"]].append(upright(dx, f["by"] + tW6, f["zb"]))
    dx, dy = top["bx"] - f0["bx"], top["by"] - f0["by"]
    top_cover = cover.difference(affinity.translate(top_cover_slots, -dx, -dy))
    parts = [
        Part("book_cover", "walnut_3", cover, poses=cover_poses,
             note="Book covers (5 of the 6). The open notches at the front take the spine tabs."),
        Part("book_top_cover", "walnut_3", top_cover,
             poses=[Pose((dx, dy, top["zb"] + tW3 + HP))],
             note="Top cover of the top book: also has the slots for the rail comb tabs and the bee's feet."),
        Part("book_page_ring", "birch_6", ring, poses=ring_poses,
             note="Page block layers (4 per book). Birch ply edges read as the page edges."),
        Part("book_spine_walnut", "walnut_6", sp, engrave=art, engrave_render="eng_gold",
             poses=spine_poses["walnut_6"],
             note="Spine of the bottom and top books. Engrave through the masking and leave it on "
                  "(the customer gold-fills the engraving)."),
        Part("book_spine_maple", "maple_6", sp, engrave=art, poses=spine_poses["maple_6"],
             note="Spine of the middle book (engraving left natural brown)."),
    ]
    return parts, top


# ------------------------------------------------------------------ rail, comb, tiles
def rail_layout(word, top):
    n = len(word)
    max_span = BL - 7.0                              # rail start margin 5 + 2 past the bee foot
    max_rail = max_span - BEE_GAP - BEE_LEFT - BEE_LEG_R
    pitch = min(TILE_PITCH_MAX, (max_rail - 2 * RAIL_END) / n)
    tile_w = pitch - TILE_GAP
    if tile_w < 12.0:
        raise ValueError(f"word {word!r} is too long for the rail ({n} letters; max about 12)")
    rail_len = n * pitch + 2 * RAIL_END
    span = rail_len + BEE_GAP + BEE_LEFT + BEE_LEG_R
    x0 = top["bx"] - BL / 2 + 5.0 + (max_span - span) / 2
    y0 = top["by"] + RAIL_Y_FRONT
    z0 = top["zb"] + BH
    return dict(n=n, pitch=pitch, tile_w=tile_w, L=rail_len, x0=x0, y0=y0, z0=z0,
                bee_x=x0 + rail_len + BEE_GAP + BEE_LEFT)


def rail_parts(word, R):
    x0, y0, z0, L, pitch = R["x0"], R["y0"], R["z0"], R["L"], R["pitch"]
    outline = G.rrect(L, RAIL_D, 3.0, x0, y0)
    comb_tab_x = [x0 + L * 0.25, x0 + L * 0.75]
    cy0, cy1 = y0 + COMB_Y, y0 + COMB_Y + tW6 + SC
    tab_slots = unary_union([G.rect(COMB_TAB_W + SC, cy1 - cy0, x - (COMB_TAB_W + SC) / 2, cy0)
                             for x in comb_tab_x])
    comb_slot = G.rect(L - 7.0, cy1 - cy0, x0 + 3.5, cy0)
    tile_cx = [x0 + RAIL_END + pitch * (i + 0.5) for i in range(R["n"])]
    ty0 = y0 + TILE_Y
    tile_slots = unary_union([G.rect(TILE_TAB_W + SC, tM6 + SC, x - (TILE_TAB_W + SC) / 2, ty0)
                              for x in tile_cx])
    parts = [
        Part("rail_base", "walnut_6", outline.difference(tab_slots), poses=[Pose((0, 0, z0))],
             note="Bottom layer of the letter rail; glue to the top book."),
        Part("rail_top", "walnut_6", outline.difference(unary_union([comb_slot, tile_slots])),
             poses=[Pose((0, 0, z0 + tW6))],
             note=f"Slotted top layer of the rail: one slot per letter ({R['n']}) plus the long comb slot."),
    ]
    # comb: upright, local y = z - (z0 + tW6)
    bar = G.rect(L - 7.0 - SC, tW6, x0 + 3.5 + SC / 2, 0)
    posts = []
    for i in range(R["n"] + 1):
        px = x0 + RAIL_END + pitch * i
        posts.append(G.rect(POST_W, tW6 + POST_H - POST_W / 2, px - POST_W / 2, 0))
        posts.append(G.circle(px, tW6 + POST_H - POST_W / 2, POST_W / 2, 24))
    tabs = [G.rect(COMB_TAB_W, tW6 + tW3 + 0.5, x - COMB_TAB_W / 2, -(tW6 + tW3)) for x in comb_tab_x]
    comb = unary_union([bar] + posts + tabs)
    parts.append(Part("rail_comb", "walnut_6", comb,
                      poses=[upright(0, cy1 - SC / 2, z0 + tW6)],
                      note="Comb along the front of the tiles; its posts stand between the letters and its two "
                           "tabs go through the rail base into the top cover."))
    # tiles: upright, local y = z - (z0 + tW6)
    tw = R["tile_w"]
    for i, (ch, cx) in enumerate(zip(word, tile_cx)):
        body = unary_union([G.rrect(tw, TILE_VIS_H, 3.0, cx - tw / 2, tW6),
                            G.rect(tw, 6.0, cx - tw / 2, tW6)])
        shape = unary_union([body, G.rect(TILE_TAB_W, tW6 + 0.5, cx - TILE_TAB_W / 2, 0)])
        eng = tile_letter(ch, tw - 3.0, cx, tW6) if ch.strip() else None
        parts.append(Part(f"tile_{i + 1:02d}_{ch if ch.isalnum() else 'blank'}", "maple_6", shape, engrave=eng,
                          poses=[upright(0, ty0 + SC / 2 + tM6, z0 + tW6)],
                          note=f"Letter tile {i + 1} of {R['n']}: '{ch}'. Dry-fit (removable)."))
    slots_in_cover = tab_slots
    return parts, slots_in_cover


# ------------------------------------------------------------------ bee
def bee_shapes():
    head = G.circle(-21.0, 32.0, 10.5, 48)
    thorax = G.circle(-5.0, 25.0, 11.0, 48)
    ab_c, ab_rx, ab_ry, ab_a = (17.0, 22.5), 21.0, 15.0, -20.0
    abdomen = G.ellipse(ab_c[0], ab_c[1], ab_rx, ab_ry, 64, ab_a)
    tip = (ab_c[0] + ab_rx * math.cos(math.radians(ab_a)), ab_c[1] + ab_rx * math.sin(math.radians(ab_a)))
    ux, uy = math.cos(math.radians(ab_a)), math.sin(math.radians(ab_a))
    stinger = Polygon([(tip[0] - 4 * ux - 2.6 * uy, tip[1] - 4 * uy + 2.6 * ux),
                       (tip[0] + 5.5 * ux, tip[1] + 5.5 * uy),
                       (tip[0] - 4 * ux + 2.6 * uy, tip[1] - 4 * uy - 2.6 * ux)])

    def leg(pts):
        return LineString(pts).buffer(1.6, cap_style="flat", join_style="round")
    fx1, fx3 = BEE_FEET
    legs = [leg([(-9, 17), (-14, 8), (fx1, 4), (fx1, 0)]),
            leg([(-1, 15), (-3, 7), (-4, 3), (-4, 0)]),
            leg([(6, 12), (10, 7), (fx3, 4), (fx3, 0)])]
    tabs = [G.rect(3.2, tW3 + 1.0, fx - 1.6, -tW3) for fx in BEE_FEET]

    def antenna(pts):
        return unary_union([LineString(pts).buffer(1.3, join_style="round"), G.circle(*pts[-1], 2.8, 24)])
    ants = [antenna([(-24, 40), (-28, 50), (-34, 55)]),
            antenna([(-17, 41.5), (-18, 52), (-22.5, 59)])]
    core = unary_union([head, thorax, abdomen, stinger] + legs + tabs + ants)
    core = core.buffer(0.4, join_style="round").buffer(-0.4, join_style="round")

    front = unary_union([head, thorax, abdomen])
    eye = G.circle(-24.5, 35.0, 3.0, 32).difference(G.circle(-25.5, 36.1, 1.0, 16))
    smile = LineString([(-29.0, 28.0), (-26.8, 26.2), (-23.8, 26.0)]).buffer(0.55, join_style="round")
    face_eng = unary_union([eye, smile])

    # walnut overlay on thorax + abdomen with three stripe windows (maple shows through)
    inner = abdomen.buffer(-2.4)
    wins = []
    for u0, u1 in ((-11.5, -6.0), (-2.0, 3.5), (7.5, 12.5)):
        band = G.rect(u1 - u0, 60, ab_c[0] + u0, ab_c[1] - 30)
        band = affinity.rotate(band, ab_a, origin=ab_c)
        wins.append(band.intersection(inner))
    overlay = unary_union([thorax, abdomen]).difference(unary_union(wins))

    # wings (clear acrylic, glued behind the core at the thorax)
    root = G.circle(-3.0, 33.0, 7.0, 32)
    w_up = (10.0, 55.0, 27.0, 13.0, 62.0)
    w_lo = (22.0, 45.0, 22.0, 10.5, 28.0)
    wings_list = [G.ellipse(cx, cy, rx, ry, 64, a) for cx, cy, rx, ry, a in (w_up, w_lo)]
    wings = unary_union([root] + wings_list)
    veins = []
    for (cx, cy, rx, ry, a), wg in zip((w_up, w_lo), wings_list):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        lines = [LineString([(cx - 0.85 * rx * ca, cy - 0.85 * rx * sa),
                             (cx + 0.75 * rx * ca, cy + 0.75 * rx * sa)]).buffer(0.35)]
        for t, s in ((0.05, 1), (0.05, -1), (0.35, 1), (0.35, -1)):
            m = (cx + t * rx * ca, cy + t * rx * sa)
            b = math.radians(a + s * 32)
            e = (m[0] + 0.55 * rx * math.cos(b), m[1] + 0.55 * rx * math.sin(b))
            lines.append(LineString([m, e]).buffer(0.3))
        veins.append(unary_union(lines).intersection(wg.buffer(-1.4)))
        veins.append(wg.exterior.buffer(0.3).intersection(wg.buffer(-0.6)))
    vein_eng = unary_union(veins).difference(root.buffer(1.0)).intersection(wings.buffer(-0.6))
    return dict(core=core, front=front, face_eng=face_eng, overlay=overlay, wings=wings, veins=vein_eng)


def bee_parts(R):
    S = bee_shapes()
    bx, z0 = R["bee_x"], R["z0"]
    yb = R["y0"] + 21.0                           # back face of the bee core
    tr = lambda g: affinity.translate(g, bx, 0)
    parts = [
        Part("bee_wings", "acrylic_clear_3", tr(S["wings"]), engrave=tr(S["veins"]),
             poses=[upright(0, yb + tA, z0)],
             note="Clear acrylic wings, glued behind the bee's thorax. Veins frost-engraved; peel both films."),
        Part("bee_core", "walnut_6", tr(S["core"]), poses=[upright(0, yb, z0)],
             note="Bee body, legs and antennae. The two leg tabs go into the top cover."),
        Part("bee_face", "maple_3", tr(S["front"]), engrave=tr(S["face_eng"]),
             poses=[upright(0, yb - tW6, z0)],
             note="Maple layer: the face, and the stripes that show through the overlay."),
        Part("bee_stripes", "walnut_3", tr(S["overlay"]), poses=[upright(0, yb - tW6 - tM3, z0)],
             note="Walnut overlay on the thorax and abdomen with three stripe windows."),
    ]
    feet = unary_union([G.rect(3.2 + SC, tW6 + SC, bx + fx - (3.2 + SC) / 2, yb - tW6 - SC / 2)
                        for fx in BEE_FEET])
    return parts, feet


# ------------------------------------------------------------------ product
def build(word=WORD, plate_text=PLATE_TEXT):
    word = word.upper()
    top = book_frames()[-1]
    R = rail_layout(word, top)
    rparts, rail_slots = rail_parts(word, R)
    bparts, feet_slots = bee_parts(R)
    books, _ = book_parts(unary_union([rail_slots, feet_slots]))
    parts = plinth_parts() + [plate_part(plate_text)] + books + rparts + bparts
    _check_sheet(parts)

    comps = []
    px = PLATE_W / 2 - PIN_IN
    zc = tW6 + 0.1 + PLATE_H / 2
    for sx in (-1, 1):
        comps.append(Component(f"plate_pin_shank_{'L' if sx < 0 else 'R'}", "cyl", (0.8, 11.0), "brass",
                               [Pose((sx * px, -DP / 2 + POCKET + 8.0, zc), (90, 0, 0))]))
        comps.append(Component(f"plate_pin_head_{'L' if sx < 0 else 'R'}", "cyl", (1.9, 1.0), "brass",
                               [Pose((sx * px, -DP / 2 + POCKET - tG, zc), (90, 0, 0))]))
    for sx in (-1, 1):
        for sy in (-1, 1):
            comps.append(Component("bumper_foot", "cyl", (5.0, 2.0), "rubber",
                                   [Pose((sx * (LP / 2 - 14), sy * (DP / 2 - 14), -2.0))]))

    tile_top = R["z0"] + tW6 + TILE_VIS_H + tW6
    S = bee_shapes()
    bee_top = R["z0"] + max(S["wings"].bounds[3], S["core"].bounds[3])
    total_h = max(tile_top, bee_top)
    width = max(LP / 2, R["bee_x"] + S["core"].bounds[2]) + LP / 2
    n_tiles = len(word)
    pieces = sum(p.qty for p in parts)
    summary = (f"Spelling-bee book-stack trophy, about {width:.0f} mm wide x {DP:.0f} mm deep x {total_h:.0f} mm "
               f"tall. A layered walnut plinth with a gold mirror-acrylic plate (\"{plate_text}\") carries three "
               f"layered walnut-and-birch books with engraved walnut / maple / walnut spines. On top, {n_tiles} "
               f"removable maple letter tiles spelling \"{word}\" stand in a walnut rail, and a layered walnut "
               f"and maple bee with clear acrylic wings stands at the end of the word. {pieces} laser pieces.")
    hardware = [
        "2 x solid brass escutcheon pins, #16 x 1/2 in (1.6 mm shank, round head): decorative plate pins",
        "4 x clear self-adhesive bumper feet, 10 mm dia x 2-3 mm (3M Bumpon SJ5302 or similar)",
        "Wood glue (Titebond II), 1 small bottle: plinth, books, rail",
        "Medium CA glue, 5 g: acrylic plate, wings and the bee layers",
        "Gold fill for the walnut spines: 1 tube Rub 'n Buff 'Gold Leaf' (or a gold paint marker), 2 cotton swabs",
        "Black fill for the plate letters: 1 black paint marker (fine tip) or Rub 'n Buff 'Ebony'",
    ]
    assembly = [
        "Lay out the parts by the proof sheet. Leave the paper masking on the two walnut spines and the "
        "gold plate for now. Peel the film from both faces of the clear wings.",
        "Optional fills (10 min): rub gold into the engraved lines of the two walnut spines and black into "
        "the plate letters with a swab or marker, through the masking. Let it dry 15 minutes, then peel the "
        "masking and wipe off stray fill with a dry cloth.",
        "Plinth: glue plinth_ring onto plinth_bottom, then plinth_ring_pins (the one with the two small channels), "
        "then the second plinth_ring, all edges flush. The front notches line up to form the plate pocket. Glue "
        "the maple cap on top (engraved line up). Clamp or weight it for 30 minutes.",
        "Plate: put two dots of CA glue in the pocket and press the plate in (text up the right way, flush with "
        "the pocket ends). Push the two brass escutcheon pins through the plate holes into the channels behind "
        "(a drop of CA on each). Stick the 4 bumper feet under the plinth.",
        "Books (do all three the same way): glue 4 birch page rings onto a cover, flush at the back and inset 4 mm at "
        "the ends and back, with the front edge 6.4 mm behind the cover's front edge (put the spine in its "
        "notches as a guide). Glue the spine's back face to the page block front with its bottom tabs in the "
        "cover's notches, then glue the second cover on top so the top tabs sit in its notches. Use the "
        "slotted book_top_cover for the top book. Bottom book: walnut spine; middle: maple spine; top: walnut spine.",
        "Stack the books on the plinth (wood glue between them): bottom book centred with its spine 15 mm "
        "behind the plinth front, the middle book shifted about 5 mm left and the top book about 4 mm right "
        "for the casual 'stacked' look (or square them up if you prefer).",
        "Rail: push the comb's two long tabs through the slots of rail_base and glue rail_top on rail_base so the "
        "comb bar drops into the long front slot. Then press the comb tabs into the two slots near the front of "
        "the top cover and glue the rail base down.",
        "Bee: glue the maple face layer on the front of the walnut core (outlines aligned), then the striped "
        "walnut overlay on the thorax and abdomen. CA-glue the clear wings behind the thorax. Press the two leg "
        "tabs into the slots at the right end of the rail (a drop of glue).",
        f"Stand the letter tiles in the rail slots to spell {word}. Leave them dry so they can be lifted out "
        "and rearranged.",
    ]
    process = (
        "Price $149 is a guess at retail for a ~280 mm walnut, maple and acrylic trophy kit with about "
        f"{pieces} pieces; it needs a costing pass. "
        f"WORD is a parameter: build(word=..., plate_text=...) in kit_spelling_bee.py (module constants WORD, "
        f"PLATE_TEXT). One tile is generated per letter and the rail, comb and slots follow the word; tiles are "
        f"{R['tile_w']:.1f} mm wide on a {R['pitch']:.1f} mm pitch for '{word}'. Up to 8 letters keep the full "
        "tile size; longer words shrink the tiles down to 12 mm (about 12 letters), beyond that build() raises an "
        "error. The bee always stands just past the last tile. "
        "FONT: Georgia Bold (geom.py 'serif_bold') for the tiles and the plate; no Rockwell/Arial. "
        "ENGRAVING is on the TOP face of every sheet only (upright parts face their top face forward), so "
        "there are no mirrored or two-sided files. "
        "FINISHES: the walnut spines (gold) and the plate (black) are mask-and-fill: the fabricator engraves "
        "through the paper masking and leaves it on; the customer fills and peels (recipe in the assembly). "
        "Without fill, the spine lines read dark brown and the plate letters frosted on gold (still legible). "
        "PAGES are Baltic birch 6 mm (cheaper than maple and its ply edges read as page edges; switch to maple_6 "
        "in book_parts if Andrew prefers). The page layers are rings, so their centres (about 200 x 100 mm) "
        "are free for nesting the tiles, rail and bee parts. "
        "PLATE: gold mirror acrylic sits in a 2.2 mm pocket formed by the three plinth rings and is held by CA "
        "plus two brass escutcheon pins that go into channels in the middle ring. The concept's brass plate is "
        "replaced by gold mirror acrylic so it comes off the laser with the rest. "
        "Sheets (305 x 508 mm max; largest part is the plinth layer 280 x 180 mm): walnut 6 mm x 2 (4 plinth layers, "
        "2 spines, rail, comb, bee core nest in the ring centres), walnut 3 mm x 2 (6 covers + bee overlay), "
        "birch 6 mm x 4 (12 page rings, 3 per sheet), maple 3 mm x 1 (plinth cap, bee face), maple 6 mm x 1 "
        "(middle spine and the tiles; a part sheet), gold mirror acrylic 3 mm x 1 (part sheet / offcut), clear "
        "acrylic 3 mm x 1 (offcut, wings only). NEEDS A TEST CUT: tile slot fit (6.4 mm maple ply varies; tiles "
        "should lift out easily), the comb fit through two layers, and the bee's 3.2 mm leg tabs."
        "\n\n## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut + engrave all sheets, leave the masking ON the walnut spines and the plate, pack the sheets flat "
        "with a printed assembly sheet / QR | Fabricator (e.g. Pololu) | Every part comes off the laser finished: "
        "no sanding, staining or gluing by us. Personalization is only the tile files, rail/comb/top cover and the "
        "plate (all regenerated by one command) |\n"
        "| Escutcheon pins, bumper feet, wood glue, CA, gold and black fill | Hardware supplier (e.g. Amazon / "
        "McMaster) | Pre-counted bag drop-shipped to the fabricator or straight to the customer |\n"
        "| Gold / black fill (10 min, optional) | Customer | Recipe in the assembly steps |\n"
        "| Gluing plinth, books, rail and bee (about 1 h + drying) | Customer | Video via QR |\n"
        "| Order intake: set WORD / PLATE_TEXT, run `python run_kits.py spelling-bee`, send the changed SVGs | "
        "Andrew | Remove it with a web form that writes the two strings, runs the generator and emails the files to "
        "the fabricator |\n"
        "| First-batch test cut (tile slots, comb, bee tabs, fill) | Andrew (once) | Ask Pololu for one sample "
        "before listing |\n"
        "| Bagging hardware with the sheets | Andrew (only if the fabricator will not stock bags) | Ask the "
        "fabricator to stock pre-counted bags, or ship the bag separately from the supplier |\n"
    )
    return Product(
        "spelling-bee", "Spelling Bee Book Stack Trophy", 149, "award", summary, parts,
        components=comps, hardware=hardware, assembly=assembly,
        sample_text=f"{word} / {plate_text}",
        personalization="Tile word (up to about 12 letters; 8 at full size) and plate text "
                        "(event / place / year, about 30 characters).",
        camera="front_3q", stand="table", priority=1, process_notes=process,
    )


@product
def spelling_bee():
    return build(WORD, PLATE_TEXT)
