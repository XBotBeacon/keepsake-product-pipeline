"""Round-10 niche kit 100: walnut "NOW PLAYING" record-sleeve stand.

2026-10-29 AUDIT FIX (AUDIT_3 #100): (1) the brackets no longer show through the ledge front: the ledge is now an
UNSLOTTED walnut 6.4 face (taller, 46 mm, with a lip that stands 27 mm above the sleeve channel) and the brackets
cross-lap into two small walnut 3.2 blocks that the customer glues to the back of the face (stacked layers);
(2) bolder text: 12 mm bold caps with 2 mm strokes (was 9.5 mm). Walnut from Ponoko. Price kept at $49.
Backup: _replaced/kit_vinyl_now_playing_pre_fix.py.

Concept: 09_Ideabook/concepts/round10/100-vinyl-now-playing.png (round10/PROMPT.md concept 100).

Flat walnut parts (face 6.4 mm, blocks and brackets 3.2 mm), cross-lapped; only the blocks are glued:
  ledge      the long front face (330 x 46 mm, inside Ponoko's 295 x 508 walnut limit), engraved "NOW PLAYING"
             on the front face; NO slots, so nothing shows from the front.
  block x2   small walnut 3.2 blocks glued to the back of the face, each with a slot from its bottom edge.
  bracket x2 side profiles that stand behind the ledge: a slot from the top locks onto the ledge, a
             channel behind it takes the bottom edge of the sleeve, and an edge leaning back LEAN_DEG
             supports the sleeve. They sit inside the sleeve width, so the sleeve hides them.
Holds one standard 12-3/8 in (314 mm) LP sleeve (the customer's own record; not supplied).

World: ledge centred on x = 0, its back face at y = 0 (front toward -Y), bottom at z = 0, mm.
"""
import math

from shapely.geometry import Polygon

import geom as G
from builders import T, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "vinyl-now-playing"

# ------------------------------------------------------------------ personalisation
WORDS = "NOW PLAYING"
FONT = "sans_bold"

# ------------------------------------------------------------------ sizes (mm)
SLEEVE = 314.3                    # 12-3/8 in LP jacket
SLEEVE_T = 3.5                    # jacket + record
MAT = "walnut_6"                  # ledge
MAT_B = "walnut_3"                # brackets + blocks (hidden behind the face / sleeve; 3.2 mm keeps the cut cheap)
t, tb = T(MAT), T(MAT_B)
L, H = 330.0, 38.0                # H = lap height of the blocks / brackets
HF = 46.0                         # ledge face height (was 38): taller, with a lip above the channel
BLK_W = 36.0                      # glued block width
LAP = H / 2                       # cross-lap depth (each part slotted half way)
BR_X = 118.0                      # bracket centre lines at x = +/- BR_X (inside the sleeve width)
TOOTH = 4.0                       # bracket wood behind the ledge slot (holds the lap)
FLOOR = LAP                       # channel floor height (sleeve bottom edge rests here)
CH_W = SLEEVE_T + 1.0             # channel width at the floor
LEAN_DEG = 12.0
POST_H = 84.0                     # height of the lean-back support
POST_TOP = 5.0                    # flat on top of the post
D = 90.0                          # bracket depth, ledge front face to back toe
TEXT_CAP = 12.0                   # was 9.5 (audit: bolder text; 14 cost ~$1 more engraving)
HW_COST = 0.55                    # ESTIMATE: 4 clear bumper dots $0.10, bag + card $0.30, glue 2 ml $0.15


def ledge_shape():
    """Unslotted front face (AUDIT_3 #100: the old slotted ledge showed the brackets from the front)."""
    return G.rrect(L, HF, 3.0).union(G.rect(L, HF / 2))       # square bottom corners


def block_shape():
    sw = tb + SLOT_CLEARANCE
    return G.rect(BLK_W, H).difference(G.rect(sw, LAP, BLK_W / 2 - sw / 2, -0.01))


def ledge_engrave(words=WORDS):
    import r13_home as H13
    g, _ = H13.bold_text(words, FONT, TEXT_CAP, L / 2, 0.0, max_w=L - 40, tracking=2.0)
    return G.fit_block_center(g, L / 2, HF * 0.55)


def bracket_shape():
    """Profile in (u = world y from the ledge FACE's front, v = z). The bracket starts at the face's back (u = t)
    and laps into a glued block (u = t .. t + tb)."""
    u_slot0, u_slot1 = t - SLOT_CLEARANCE / 2, t + tb + SLOT_CLEARANCE / 2
    u_ch0 = u_slot1 + TOOTH                     # channel front wall
    u_inc0 = u_ch0 + CH_W                       # foot of the lean-back edge
    k = math.tan(math.radians(LEAN_DEG))
    u_inc1 = u_inc0 + (POST_H - FLOOR) * k
    pts = [(t, 0), (D, 0), (D, 5.0), (u_inc1 + POST_TOP, POST_H), (u_inc1, POST_H), (u_inc0, FLOOR),
           (u_ch0, FLOOR), (u_ch0, H), (t, H)]
    prof = Polygon(pts)
    prof = prof.buffer(-2.0, join_style="round").buffer(2.0, join_style="round")   # soften outer corners
    slot = G.rect(u_slot1 - u_slot0, H - LAP + 0.01, u_slot0, LAP)
    return prof.difference(slot), (u_inc0, k)


PROCESS_NOTES = """Round-10 profit kit. Price $49 is a guess ("now playing" record stands retail about $25-55; walnut and engraved at the top).

**AUDIT FIX 2026-10-29 (AUDIT_3 #100).** The concept has a thick walnut ledge with a lip and bold lettering; the build was a thin strip whose two cross-lap slots showed the brackets through its front. (1) The ledge is now an UNSLOTTED walnut 6.4 face, 46 mm tall (was 38), standing 27 mm above the sleeve channel as a lip. The brackets lap into two small walnut 3.2 blocks that the customer glues to the back of the face (stacked layers), so nothing shows from the front. (2) Text 12 mm bold caps (was 9.5 mm), buffered to 2 mm strokes. Price kept at **$49** (the audit: top of the market). **Margin is below 50% (see below):** the second walnut face and the bigger engraving cost ~$4; 50% would need ~$54, above the market, so the price is NOT raised. Levers for Andrew: a real Ponoko quote (per-part pricing may beat the costing.py rate), or the face in walnut 3.2 (one thickness, ~53% at $49, but a thinner-looking ledge).

**Vendor split:** all parts are walnut (face 6.4; blocks and brackets 3.2) from **Ponoko** (solid walnut; Pololu has none): one vendor, two thicknesses. Bumper dots and glue drop-ship or are fabricator stock.

Cost ESTIMATE (COSTING.md method, batch of 10): {cost}

The record is the customer's own. Test cut: the 3.35 mm block and bracket slots (snug, no glue in the lap); check the 4.5 mm channel takes a gatefold sleeve (raise CH_W if not).

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut and engrave the 5 parts (walnut 6.4 + walnut 3.2), pack flat with the dot bag | Fabricator (Ponoko) | No finishing: raw walnut |
| Bumper dots, glue (pre-counted bag) | Hardware supplier, drop-shipped | Or the fabricator stocks them |
| Personalised words (optional): edit WORDS, run `python run_kits.py vinyl-now-playing`, send the ledge SVG | Andrew (about 3 min) | Plain 'NOW PLAYING' stock needs no step |
| Glue the blocks, slot the brackets on, add dots, stand a record in it | Customer (5 minutes + 30 min glue) | |
"""


@product
def vinyl_now_playing(words=WORDS):
    bshape, (u_inc0, k) = bracket_shape()
    y_front = -(t + tb)                           # ledge face front; blocks behind it up to y = 0
    ledge = Part("ledge", MAT, ledge_shape(), engrave=ledge_engrave(words), poses=[upright(-L / 2, -tb, 0.0)],
                 note=f"Front face, \"{words}\" engraved on the top (front) face. No slots: the brackets lap "
                      "into the glued blocks behind it.")
    blocks = Part("block", MAT_B, block_shape(),
                  poses=[upright(sx * BR_X - BLK_W / 2, 0.0, 0.0) for sx in (-1, 1)],
                  note="Bracket block (make 2): glue flat to the BACK of the face, slot down, centred on the "
                       "pencil marks 118 mm either side of the middle.")
    brackets = Part("bracket", MAT_B, bshape,
                    poses=[Pose((sx * BR_X - tb / 2, y_front, 0.0), (90, 0, 90)) for sx in (-1, 1)],
                    note="Side bracket (make 2). Slot from the top locks onto the ledge; the channel holds the "
                         "sleeve and the sloped edge leans it back 12 degrees.")
    # sleeve (customer's record) leaning on the brackets
    a = -LEAN_DEG
    y_back_bottom = y_front + u_inc0                     # sleeve back face meets the lean-back edge here
    sleeve_y0 = y_back_bottom - SLEEVE_T
    ca, sa = math.cos(math.radians(LEAN_DEG)), math.sin(math.radians(LEAN_DEG))

    def on_face(x, h, off=0.0):
        """Point on the sleeve's front face, h mm up its height."""
        return (x, sleeve_y0 + h * sa - off, FLOOR + h * ca)
    comps = [
        Component("lp_sleeve_customer", "box", (SLEEVE, SLEEVE_T, SLEEVE), "cream",
                  [Pose((-SLEEVE / 2, sleeve_y0, FLOOR), (a, 0, 0))]),
        Component("sleeve_art_block", "box", (150.0, 0.4, 190.0), "rust_photo",
                  [Pose(on_face(-40.0, 95.0, 0.4), (a, 0, 0))]),
        Component("sleeve_art_band", "box", (34.0, 0.4, SLEEVE - 30.0), "rust_photo",
                  [Pose(on_face(-112.0, 15.0, 0.4), (a, 0, 0))]),
        Component("bumper_dots", "cyl", (4.0, 1.0), "rubber",
                  [Pose((sx * BR_X, y_front + v, -1.0)) for sx in (-1, 1) for v in (2.0, D - 8.0)]),
    ]
    summary = (f"\"Now playing\" record stand, {L:.0f} x {D:.0f} x {POST_H:.0f} mm "
               f"({L / 25.4:.1f} x {D / 25.4:.1f} x {POST_H / 25.4:.1f} in; {FLOOR + SLEEVE:.0f} mm tall "
               f"with a sleeve): a tall walnut front ledge engraved \"{words}\" and two slotted side brackets that hold "
               "one 12-3/8 in LP sleeve leaning back 12 degrees.")
    prod = Product(
        SLUG, "Now Playing Record Stand", 49, "decor", summary, [ledge, blocks, brackets], components=comps,
        camera="front_3q", stand="table", priority=1,
        hardware=["4 x clear self-adhesive bumper dots 8 mm (under the brackets)", "Wood glue 2 ml (blocks)"],
        assembly=[
            "Lay the long front face engraved side down. Glue the two small blocks to its back, bottom edges "
            "flush with the face's bottom edge and slots opening downward, centred 118 mm either side of the middle "
            "(the card has a full-size guide). Press for 30 minutes.",
            "Hold a bracket upright with its sloped edge toward the back and its short nose toward the front. "
            "Slide its top slot down over one block's slot until the bottom edges are level. Repeat "
            "with the second bracket. The slots lock together; no glue is needed.",
            "Stand it up, engraved side facing you, and stick a bumper dot under each end of each bracket.",
            "Stand the record you are playing in the channel behind the rail and let it lean back on the "
            "brackets.",
        ],
        sample_text=words,
        personalization="Rail words (WORDS): 'NOW PLAYING' by default; a name ('NOW PLAYING AT THE "
                        "MILLERS'') fits up to ~22 characters (shrinks to fit).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = L
    import r12_corp as R
    c10 = R.cost_per_unit(prod, 10, prod.price, 4.0)
    c1 = R.cost_per_unit(prod, 1, prod.price, 4.0)
    prod.process_notes = PROCESS_NOTES.format(cost=(
        f"laser ${sum(R.breakdown(prod).values()):.2f} (face 6.4 + blocks and brackets 3.2, engraving the words) "
        f"+ dots, glue, card ${HW_COST:.2f} + kit box $4 + card fee = **${c10:.2f} per kit, "
        f"{(prod.price - c10) / prod.price * 100:.1f}% margin at ${prod.price}** (qty 1: "
        f"{(prod.price - c1) / prod.price * 100:.0f}%, two walnut thicknesses: batch the orders)."))
    return prod
