"""Kit: desk-size mechanical flip scoreboard (concept round4 #24).

FIX 2026-10-29 (audit 1, kit #22: open A-frame, cards dangle low under a big empty void, reads as a
rack). Cards are taller (100 mm) and fill the window, the header drops ~33 mm (rod-to-header gap 105
-> 56 mm, just the room a card needs to fold over the ring), and the crest is now a proud top panel
(walnut 6 crest backer + birch crest plate) standing above the header. Maple -> birch (Pololu).
Previous version: _replaced/kit_flip_scoreboard_pre_fix.py.

Layout (world mm, X right, -Y toward the viewer, Z up):
  - 2-layer walnut base (lower solid + upper with mortises; the customer glues them).
  - 2 tapered walnut side posts and 1 walnut centre divider stand in the base mortises.
  - A walnut header board (tabs into the posts, bottom notch over the divider) carries the
    walnut crest backer + birch crest plate ("THANKSGIVING TURKEY BOWL") standing above it and the
    HOME / AWAY birch plates.
  - One 6 mm brass rod runs through both posts and the divider at card height.
  - 4 digit stacks (2 per side), each 10 birch cards 0-9. Each card has 2 slotted holes;
    2 hinged brass book rings (1-1/2 in) per stack pass through the card holes and loop
    loosely around the rod. The cards stand on the base; to change a digit, lift the front
    card, let it fold flat over the top of its rings, swing the rings back over the rod and let
    the card drop behind the stack.
  - The header sits ~56 mm above the rod: the clear space a card needs to fold over the 38 mm
    rings. Nothing is placed behind the stacks for the same reason.
"""
import math

from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import model
from builders import flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "flip-scoreboard"

# The 40 digit cards are birch UV colour printed at Pololu (identical in every kit, so one print
# layout serves a whole batch); the personalised crest and plates stay laser-engraved.
model.MATERIALS.setdefault("birch_3_uv", dict(
    t=3.0, label='Baltic birch ply 3 mm, UV colour printed (Pololu)', render="birch", laser=True))
CARD_MAT = "birch_3_uv"
CARD_PRINT = "dark walnut brown, approx. #4A2A17 (matches the engraved crest)"


class _PrintedCards(Product):
    """The cards carry their UV print art in Part.photo (PHOTO_AREA layer in the production files).
    In the 3D model the print is drawn like the engraving (same dark brown), not as a photo."""

    def to_json(self):
        d = super().to_json()
        for p, pj in zip(self.parts, d["parts"]):
            if p.material == CARD_MAT and pj.get("photo"):
                pj["engrave"], pj["photo"] = pj["photo"], None
        return d

# Rockwell (slab serif) matches the concept's lettering; registered here, not in geom.py
G.FONTS.setdefault("slab_xb", "ROCKEB.TTF")
G.FONTS.setdefault("slab_b", "ROCKB.TTF")

# ---------------------------------------------------------------- customer text
CREST_TEXT = "THANKSGIVING TURKEY BOWL"
HOME_TEXT, AWAY_TEXT = "HOME", "AWAY"
SCORE = ("21", "17")             # pose shown in the 3D model (HOME, AWAY)

# ---------------------------------------------------------------- materials / sizes
WAL, MAP = "walnut_6", "birch_3"
TW, TM = 6.4, 3.0
C = SLOT_CLEARANCE

BASE_L, BASE_D = 400.0, 130.0
Z_B = 2 * TW                     # top of the base = where the cards stand
CARD_W, CARD_H, CARD_R = 70.0, 100.0, 5.0
SLOT_W, SLOT_Y0, SLOT_Y1 = 5.5, CARD_H - 17.0, CARD_H - 3.5   # card hole (oblong), card coords
SLOT_X = (17.5, CARD_W - 17.5)
CARD_PITCH = TM + 0.1            # cards in a stack (front-to-back spacing)
ROD_D, ROD_Z = 6.0, Z_B + CARD_H + 6.0
ROD_HOLE = 6.3
RING_R, RING_WIRE = 20.5, 1.5    # 1-1/2 in book ring: 38 mm inside, 3 mm wire (centreline radius 20.5)

WIN_MARGIN, STACK_GAP = 12.0, 10.0
WIN_W = 2 * WIN_MARGIN + 2 * CARD_W + STACK_GAP            # 174 per side
X_IN = TW / 2                                               # divider half thickness
X_POST = X_IN + WIN_W                                       # inner face of each side post
X_OUT = X_POST + TW

# header / plates (world Z)
Z_HDR = ROD_Z + 56.0             # header bottom: room for a card to fold over its 38 mm rings
Z_HDR_TOP = Z_HDR + 52.0
PLATE_W, PLATE_H, Z_PLATE = 120.0, 22.0, Z_HDR + 6.0
CREST_W, CREST_H, CREST_BUMP, Z_CREST = 296.0, 26.0, 20.0, Z_HDR + 33.0
CREST_RIM = 5.0                  # walnut rim of the crest backer around the birch crest plate
Z_POST_TOP = Z_HDR + 55.0
POST_D0, POST_D1 = 110.0, 42.0   # side post depth at bottom / top
DIV_D = 50.0
DIV_TAB_H = 15.0


def stacks():
    """(x_left, side, index) for the 4 stacks, left to right."""
    out = []
    for side, sgn in (("home", -1), ("away", 1)):
        xs = [X_IN + WIN_MARGIN, X_IN + WIN_MARGIN + CARD_W + STACK_GAP]
        if sgn < 0:
            xs = [-(x + CARD_W) for x in reversed(xs)]
        for i, x in enumerate(xs):
            out.append((x, side, i))
    return out


def stack_digits():
    h, a = SCORE
    return [h[0], h[1], a[0], a[1]]


# ---------------------------------------------------------------- parts
def card_part(d):
    shape = G.rrect(CARD_W, CARD_H, CARD_R)
    slots = unary_union([G.rrect(SLOT_W, SLOT_Y1 - SLOT_Y0, SLOT_W / 2 - 0.01, x - SLOT_W / 2, SLOT_Y0)
                         for x in SLOT_X])
    shape = shape.difference(slots)
    num = G.text(str(d), "slab_xb", 60.0, 0, 0, "center")
    num = G.fit_block_center(num, CARD_W / 2, (SLOT_Y0 - 3) / 2 + 1.0)
    poses = []
    for (x, side, i), shown in zip(stacks(), stack_digits()):
        order = [(int(shown) + k) % 10 for k in range(10)]   # front -> back
        k = order.index(d)
        y_front = -(10 * CARD_PITCH - 0.1) / 2 + k * CARD_PITCH
        poses.append(upright(x, y_front + TM, Z_B))
    return Part(f"card_{d}", CARD_MAT, shape, photo=num, poses=poses,
                note=f"Digit UV printed on the front face only ({CARD_PRINT}); 4 per kit (one per stack)")


def base_parts():
    outline = G.rrect(BASE_L, BASE_D, 4.0)
    ox, oy = -BASE_L / 2, -BASE_D / 2
    mort = []
    for xc in (-(X_POST + TW / 2), X_POST + TW / 2, 0.0):
        for yc in post_tab_ys() if xc else div_tab_ys():
            mort.append(G.rect(TW + C, 20.0 + C, xc - ox - (TW + C) / 2, yc - oy - (20.0 + C) / 2))
    lower = Part("base_lower", WAL, outline, poses=[flat(ox, oy, 0)],
                 note="Solid bottom layer; glue the upper layer on it. Felt pads underneath")
    upper = Part("base_upper", WAL, outline.difference(unary_union(mort)), poses=[flat(ox, oy, TW)],
                 note="6 mortises for the post and divider tabs (blind once glued on the lower layer)")
    return [lower, upper]


def post_tab_ys():
    return (-POST_D0 / 2 + 22.0, POST_D0 / 2 - 22.0)


def div_tab_ys():
    return (-DIV_D / 2 + 13.0, DIV_D / 2 - 13.0)


def side_post():
    """YZ-plane plate. Local x = world y + POST_D0/2, local y = world z - TW (tab bottoms)."""
    h = Z_POST_TOP - TW
    a = TW                                   # body starts above the tabs
    body = Polygon([(0, a), (POST_D0, a), (POST_D0 / 2 + POST_D1 / 2, h), (POST_D0 / 2 - POST_D1 / 2, h)])
    body = body.buffer(-3, join_style="round").buffer(3, join_style="round")
    tabs = [G.rect(20.0, TW + 1.0, yc + POST_D0 / 2 - 10.0, 0) for yc in post_tab_ys()]
    shape = unary_union([body] + tabs)
    rod = G.circle(POST_D0 / 2, ROD_Z - TW, ROD_HOLE / 2)
    morts = [G.rect(TW + C, zh + C, POST_D0 / 2 - (TW + C) / 2, z0 - TW - C / 2)
             for z0, zh in header_tab_spans()]
    shape = shape.difference(unary_union([rod] + morts))
    poses = [Pose((-X_OUT, -POST_D0 / 2, TW), (90, 0, 90)), Pose((X_POST, -POST_D0 / 2, TW), (90, 0, 90))]
    return Part("side_post", WAL, shape, poses=poses,
                note="2 identical. Tabs into the base, mortises take the header tabs, 6.3 mm rod hole")


def header_tab_spans():
    return [(Z_HDR + 8.0, 18.0), (Z_HDR + 40.0, 18.0)]


def divider():
    h_body = Z_HDR - Z_B
    body = G.rrect(DIV_D, h_body + 3.0, 2.0, 0, TW)
    body = body.intersection(G.rect(DIV_D, h_body, 0, TW))
    tabs = [G.rect(20.0, TW + 1.0, yc + DIV_D / 2 - 10.0, 0) for yc in div_tab_ys()]
    top = G.rect(TW, DIV_TAB_H, DIV_D / 2 - TW / 2, TW + h_body - 0.5)
    shape = unary_union([body, top] + tabs)
    shape = shape.difference(G.circle(DIV_D / 2, ROD_Z - TW, ROD_HOLE / 2))
    return Part("centre_divider", WAL, shape, poses=[Pose((-X_IN, -DIV_D / 2, TW), (90, 0, 90))],
                note="Tabs into the base; the top tab drops into the header's bottom notch")


def crest_outline():
    """Crest plate, local coords (lower-left 0,0)."""
    band = G.rrect(CREST_W, CREST_H, 4.0)
    bump_w = 120.0
    bump = G.arch_top(bump_w, CREST_H + CREST_BUMP, CREST_W / 2 - bump_w / 2, 0, rise=CREST_BUMP + 6)
    g = unary_union([band, bump])
    return g.buffer(6, join_style="round").buffer(-12, join_style="round").buffer(6, join_style="round")


def crest_part(text):
    out = crest_outline()
    border = out.buffer(-3.0).difference(out.buffer(-3.9))
    words = G.text(text, "slab_xb", 11.0, CREST_W / 2, 7.5, "center", tracking=0.4, max_w=CREST_W - 26)
    return Part("crest_plate", MAP, out, engrave=unary_union([border, words]),
                poses=[upright(-CREST_W / 2, -TW / 2 - TW, Z_CREST)],
                note="Glued centred on the walnut crest backer. Crest text is the customer's event name")


def crest_backer():
    """Walnut top crest panel: the crest outline + a 5 mm rim, glued on the header front so it
    stands proud above the header top (the concept's raised crest)."""
    out = crest_outline().buffer(CREST_RIM, join_style="round")
    return Part("crest_backer", WAL, out,
                poses=[upright(-CREST_W / 2, -TW / 2, Z_CREST)],
                note="Top crest panel. Glue its lower half on the header front (bottom edge 5 mm above the "
                     "HOME / AWAY plates); the arched top stands above the header")


def plate_part(name, text, cx):
    out = G.rrect(PLATE_W, PLATE_H, 4.0)
    border = G.border_line(PLATE_W, PLATE_H, 2.5, 0.8, r=2.5)
    rivets = unary_union([G.circle(x, PLATE_H / 2, 2.0) for x in (9.0, PLATE_W - 9.0)])
    words = G.text(text, "slab_xb", 10.0, PLATE_W / 2, PLATE_H / 2 - 5.0, "center", tracking=1.0,
                   max_w=PLATE_W - 34)
    return Part(name, MAP, out, engrave=unary_union([border, rivets, words]),
                poses=[upright(cx - PLATE_W / 2, -TW / 2, Z_PLATE)],
                note="Glued on the header front above its side")


def header_part():
    W = 2 * X_POST
    body = G.rect(W, Z_HDR_TOP - Z_HDR)
    tabs = [G.rect(W + 2 * TW, zh, -TW, z0 - Z_HDR) for z0, zh in header_tab_spans()]
    shape = unary_union([body] + tabs)
    notch = G.rect(TW + C, DIV_TAB_H, X_POST - (TW + C) / 2, -0.01)
    shape = shape.difference(notch)
    return Part("header_board", WAL, shape, poses=[upright(-X_POST, TW / 2, Z_HDR)],
                note="Tabs pass through the side-post mortises; bottom notch sits on the divider")


def components():
    comps = []
    rod_len = 2 * (X_OUT + 5.0)
    comps.append(Component("brass_rod_6mm", "cyl", (ROD_D / 2, rod_len), "brass",
                           [Pose((-rod_len / 2, 0, ROD_Z), (0, 90, 0))]))
    comps.append(Component("brass_rod_end_cap", "cyl", (5.0, 7.0), "brass",
                           [Pose((-X_OUT - 7.0, 0, ROD_Z), (0, 90, 0)), Pose((X_OUT, 0, ROD_Z), (0, 90, 0))]))
    rings = []
    for x, side, i in stacks():
        for sx in SLOT_X:
            rings.append(Pose((x + sx, 0, ROD_Z), (0, 90, 0)))
    comps.append(Component("brass_book_ring_38mm", "torus", (RING_R, RING_WIRE), "brass", rings))
    return comps


PRICE = 119


def build(crest_text=CREST_TEXT, home=HOME_TEXT, away=AWAY_TEXT):
    cx = X_IN + WIN_W / 2
    parts = base_parts() + [side_post(), divider(), header_part(), crest_backer(),
                            crest_part(crest_text),
                            plate_part("plate_home", home, -cx), plate_part("plate_away", away, cx)]
    parts += [card_part(d) for d in range(10)]
    top = Z_CREST + CREST_H + CREST_BUMP + CREST_RIM
    W_all = BASE_L
    summary = (f"Desk flip scoreboard, {W_all:.0f} x {BASE_D:.0f} x {top:.0f} mm "
               f"({W_all / 25.4:.1f} x {BASE_D / 25.4:.1f} x {top / 25.4:.1f} in). Walnut frame (2-layer base, "
               f"tapered side posts, centre divider, header with a raised walnut crest panel) with a birch crest engraved "
               f"\"{crest_text}\" and birch {home} / {away} plates. Each side has 2 stacks of 10 birch flip "
               f"cards (0-9, {CARD_W:.0f} x {CARD_H:.0f} mm) on brass book rings looped around a 6 mm brass rod; "
               f"flip a card over the rod to change the score. Shown at {SCORE[0]} - {SCORE[1]}.")
    rod_len = 2 * (X_OUT + 5.0)
    hardware = [
        f"1 x brass round rod 6 mm dia x {rod_len:.0f} mm (cut to length by the metal supplier)",
        "2 x push-on dome caps (starlock cap) for 6 mm shaft, brass finish - rod ends",
        "8 x hinged book rings 1-1/2 in (38 mm), brass finish (2 per digit stack)",
        "Wood glue (Titebond II), 1 small bottle - base layers, joints, birch plates",
        "4 x self-adhesive felt pads 12 mm (under the base)",
    ]
    assembly = [
        "Sort the parts: 7 walnut frame parts (2 base layers, 2 side posts, centre divider, header, crest "
        "panel), 3 birch plates (crest, HOME, AWAY) and 40 birch cards (four each of 0-9).",
        "Glue the upper base layer (the one with 6 slots) onto the solid lower layer, edges flush. "
        "Weigh it down flat for 1 hour. Stick the 4 felt pads underneath.",
        "Glue the birch crest plate centred on the walnut crest panel (even 5 mm walnut rim all round). Glue the "
        "HOME plate on the left and AWAY on the right of the header front, 6 mm above its bottom edge. Then glue "
        "the crest panel's lower half on the header front, centred, its bottom edge just above the plates: "
        "the arched top stands above the header. Weigh down 30 minutes.",
        "Push the two side posts' tabs into the outer base slots (narrow ends up, rod holes level) and the "
        "centre divider's tabs into the middle slots. A drop of glue in each slot.",
        "Slide the header's end tabs into the mortises of both posts from above while its bottom notch drops "
        "over the divider's top tab. Glue the joints and check the frame is square.",
        "Slide the brass rod through the left post, the divider and the right post so equal ends stick out. "
        "Press a dome cap onto each end.",
        "Make a stack: put ten cards (0-9) face forward in order 0 at the front. Open two book rings, pass each "
        "through the matching hole of all ten cards and around the brass rod, and snap them shut. Repeat for "
        "the other 3 stacks.",
        "To change a digit, lift the front card's bottom edge forward and up so it folds flat over the top of "
        "its rings, push the rings back over the rod and let the card drop behind its stack.",
    ]
    fulfil = (
        "\n\n## Fulfilment / touch points\n\n"
        "| Step | Who |\n|---|---|\n"
        "| Cut 2 sheets walnut 6.4 mm (frame + crest backer) | Ponoko |\n"
        "| Cut + UV print 2 sheets birch 3 mm (40 cards, batch layout); cut + engrave the birch crest and "
        "plates; bag per kit with a printed parts sheet and assembly card | Pololu |\n"
        "| Brass rod cut to length, 2 dome caps, 8 book rings, glue, felt pads | Hardware supplier (e.g. "
        "McMaster-Carr / Online Metals for the rod, office-supply wholesaler for book rings), drop-shipped to "
        "the fabricator or packed in the kit box |\n"
        "| Crest text per order: change `CREST_TEXT`, run `python run_kits.py flip-scoreboard`, send "
        "`flip-scoreboard__crest_plate.svg` | Andrew (2 minutes per order) |\n"
        "| Gluing base layers, plates and frame joints; threading the rings | Customer |\n\n"
        "Still needs Andrew's hands: (1) the per-order crest text - remove it with a web form that writes the "
        "text and runs the generator; (2) matching the brass hardware with the fabricator's bagged parts - "
        "remove it by having the supplier ship rods/rings in bulk to the fabricator (one 1 m rod makes 2 kits; "
        "or switch to a stock 12 in rod per side with a 2-rod design). No sanding, staining or painting by us; "
        "walnut and birch come off the laser finished.")
    return _PrintedCards(
        SLUG, "Flip Scoreboard (Turkey Bowl)", PRICE, "award", summary, parts,
        components=components(), camera="front_3q", priority=1,
        hardware=hardware, assembly=assembly,
        sample_text=f"{crest_text} / {home} / {away} / cards 0-9 x 4",
        personalization="Crest text (event name, one line up to ~30 characters); optional team names instead "
                        "of HOME / AWAY (up to ~6 characters each).",
        process_notes=(
            "FIX 2026-10-29 (audit 1, #22, fidelity 3: open A-frame with the cards dangling low under a big "
            "empty void, read as a rack). Changes: cards 66 x 84 -> 70 x 100 mm with bigger digits so they fill "
            "the window; the header dropped so the rod-to-header gap is 56 mm instead of 105 mm (just the room a "
            "card needs to fold flat over its 38 mm rings when it is flipped); a proud top crest panel (walnut 6 "
            "backer with a 5 mm rim, birch crest plate on it) now stands above a plain rectangular header, as in "
            "the concept. Maple -> birch everywhere (Pololu has no maple). The 40 digit cards are now UV printed "
            "(dark walnut-brown digits) instead of raster-engraved: they look the same, are identical in every "
            "kit (one print layout per batch, $50 setup) and the engraving was the largest cost line. No paint, "
            "stain or solvent anywhere. "
            "MECHANISM: a flat card cannot hang directly on a rod parallel to its face, so each card has 2 oblong "
            "holes (5.5 x 13.5 mm) and two 38 mm book rings per stack go through the holes and loop loosely "
            "around the rod; the cards stand on the base. To flip, the front card is lifted so it folds flat over "
            "the top of its rings, the rings are pushed back over the rod and the card drops behind the stack. "
            "NEEDS A TEST CUT: the flip motion with the 56 mm header gap, the 3.5 mm web above the card holes in "
            "3 mm birch, and the 6.55 mm slots/mortises in the walnut. Fonts: Rockwell Extra Bold (licence swap "
            "pending, as for every kit). "
            "VENDOR SPLIT: Ponoko cuts the 7 walnut 6.4 parts (base layers, side posts, divider, header, crest "
            "backer; 2 sheets) because Pololu has no walnut. Pololu cuts the birch 3: the 40 UV-printed cards "
            "(2 sheets, batch print) and the engraved crest + HOME/AWAY plates (the only per-order file). Two "
            "shipments per kit; an all-Ponoko route (Ponoko birch, engraved digits) is possible but costs "
            "~$200 more per kit in engraving. "
            "Loses money at estimated rates; needs a real Ponoko/Pololu quote before repricing (50% would need $539). "
            "PRICE (cost pass 2026-10-29, costing.py rates, batch 10, Ponoko assumed at the Pololu rates, $11 "
            "hardware + box): the old build cost about $392 per kit at $119 (margin -230 %). After the fix it costs "
            "about $256 (the UV cards save ~$230 of engraving; bigger cards and the crest panel add ~$60). 50 % "
            "margin would need $539; the price stays $119. FLAG FOR ANDREW: that is 4.5x the current price; the cost is "
            "dominated by 40 cut cards (~$94 of cutting) and the per-order crest engraving (~$35), at unverified "
            "rates. Get a real Pololu/Ponoko quote, or sell a cheaper SKU (2 stacks per side of 0-9 is the "
            "minimum for 2-digit scores)." + fulfil),
    )


@product
def flip_scoreboard():
    return build()
