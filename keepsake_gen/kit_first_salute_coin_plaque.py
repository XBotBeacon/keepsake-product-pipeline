"""Niche kit (2026-12, ROTC/OCS commissioning gifts): first-salute silver-dollar plaque.

Concept: 09_Ideabook/image_queue/out/concept/first-salute-coin-plaque/main.png: a landscape walnut backer with
rounded corners, a birch top layer, a real silver dollar on the left under a round clear acrylic cover held by
three silver screws, and three lines of bold engraved text with two rules between them on the right.

Distinct from service-plaque (flag relief + medal window) and service-anniversary-plaque (acrylic panel on
standoffs): this one holds the customer's own coin, the "first salute" dollar tradition.

Parts (3 laser materials, 4 parts, no joints, 1 acrylic colour = clear):
  backer   walnut 6.4, 184 x 102 mm, R11 corners, 3 pilot holes for the cover screws. Plain.
  face     birch 3, 170 x 88 mm, R6 corners: the 38.6 mm coin pocket (through-cut; the walnut is its floor),
           3 pilot holes, the three engraved lines + 2 rules.
  cover    clear cast acrylic 3, 52 mm disc, 3 x 2.4 mm screw holes.
  insert   birch 3 ring, ~38.4 OD / 27.0 ID: the pocket's own drop-out disc with a 27 mm circle cut in it (one
           extra cut line on the face file, no extra material); drops back into the pocket for a 26.5 mm dollar.
The coin is the customer's own (Morgan / Peace dollar 38.1 mm, 2.4 mm thick): not in the BOM.

Coin choice: the pocket is sized for the classic 38.1 mm silver dollar (Morgan/Peace, also the 40.6 mm American
Silver Eagle does NOT fit). Modern 26.5 mm dollar coins (Sacagawea / Presidential / SBA-size) use the included
insert ring. A 1 mm foam dot behind the coin takes up the pocket's spare depth.

World: backer centred on x = 0, back face at y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import fixkit_post  # noqa: E402
import geom as G  # noqa: E402
import r12_corp as R  # noqa: E402
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "first-salute-coin-plaque"
LINES = ["2ND LT. MAYA TORRES", "COMMISSIONED 5.14.2027", "FIRST SALUTE: SFC R. DIAZ"]

MB, MF, MC, MI = "walnut_6", "birch_3", "acrylic_clear_3", "birch_3"
tb, tf, tc = T(MB), T(MF), T(MC)
# Outfit Black: a static wght-900 instance of the bundled OFL Outfit-VF (fontTools instancer), registered
# as a FONTS key so the FONTS-table rule holds. Condensed per line + emboldened below (concept = bold condensed).
_FONT_FILE = os.path.join(HERE, "art", SLUG, "Outfit-Black-900.ttf")
if not os.path.exists(_FONT_FILE):
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    os.makedirs(os.path.dirname(_FONT_FILE), exist_ok=True)
    instancer.instantiateVariableFont(TTFont(os.path.join(HERE, "fonts", "Outfit-VF.ttf")), {"wght": 900}).save(_FONT_FILE)
G.FONTS.setdefault("outfit_black", _FONT_FILE)
FONT = "outfit_black"

# ------------------------------------------------------------------ dimensions (mm)
BW, BH, BR = 184.0, 98.0, 11.0       # walnut backer (concept proportions ~1.8:1; widened from 160 x 88 so every
                                     # engraved stroke is >= 2 mm: 25-character lines need a ~102 mm column)
FM = 7.0                             # walnut margin around the birch face
FW, FH, FR = BW - 2 * FM, BH - 2 * FM, 6.0
CX, CY = 40.0, BH / 2                # coin centre, backer coords
POCKET_R = 38.6 / 2                  # Morgan / Peace dollar 38.1 mm + 0.25 mm clearance a side
COIN_R, COIN_T = 38.1 / 2, 2.4
DISC_R = 26.0                        # acrylic cover
SCREW_PCD = 22.5                     # screw circle radius (outside the pocket, inside the disc)
SCREW_ANG = (90.0, 210.0, 330.0)     # top, lower-left, lower-right like the concept
HOLE_ACR, HOLE_PILOT = 2.4, 1.5      # #2 screw: clearance in acrylic, pilot in wood
INS_ID = 27.0                        # insert ring bore for 26.5 mm modern dollars
TX0, TX1 = 70.0, 172.0               # text column, backer coords
CAPS = (10.5, 8.6, 8.2)
BOLD = 0.5                           # outward offset on the condensed letters (heavier strokes)
GAP = 0.4                            # net gap between neighbouring bolded letters
RULE_W = 2.4
GAP_R = 3.4                          # cap/baseline <-> rule (2.9 mm clear birch after BOLD)
MIN_STROKE = 2.0

PRICE = 55
HW_COST = 1.25      # ESTIMATE: 3 x #2 x 3/8 in pan-head stainless screws 0.15, clear acrylic plate stand 0.60,
                    # self-adhesive sawtooth hanger 0.15, glue sachet 0.30, 1 mm foam dot 0.05
BOX = 1.75          # ESTIMATE: flat kraft mailer 200 x 120 + printed card
EXTRAS = (round(HW_COST + BOX, 2), "3 screws, plate stand, sawtooth hanger, glue sachet, foam dot, flat mailer + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


# ------------------------------------------------------------------ shapes
def _screw_pts(r=SCREW_PCD):
    return [(CX + r * math.cos(math.radians(a)), CY + r * math.sin(math.radians(a))) for a in SCREW_ANG]


def _line(s, cap, x0, x1, base):
    """Bold condensed line justified to x0..x1 (backer coords). Returns (geom, x-scale)."""
    sc = cap / G._cap_height(FONT)
    gl = []
    for ch in s:
        g, adv = G._glyph_geom(FONT, ch)
        gl.append((None if g.is_empty else affinity.scale(g, sc, sc, origin=(0, 0)), adv * sc))
    geff = GAP + 2 * BOLD                         # advance-box gap so bolded letters keep GAP between them
    k = ((x1 - x0) - 2 * BOLD - (len(s) - 1) * geff) / sum(a for _, a in gl)
    x, out = x0 + BOLD, []
    for g, a in gl:
        if g is not None:
            out.append(affinity.translate(affinity.scale(g, k, 1.0, origin=(0, 0)), x, base))
        x += a * k + geff
    return unary_union(out).buffer(BOLD, join_style="mitre", mitre_limit=2.0), k


def text_block(lines=LINES):
    """Three lines + two rules, vertically centred on the face. Backer coords."""
    gap_r = GAP_R
    h = sum(CAPS) + 2 * (2 * gap_r + RULE_W)
    top = CY + h / 2
    out, ks, y = [], [], top
    for i, (s, cap) in enumerate(zip(lines, CAPS)):
        y -= cap
        g, k = _line(s.upper(), cap, TX0, TX1, y)
        out.append(g)
        ks.append(k)
        if i < 2:
            y -= gap_r + RULE_W
            out.append(G.rect(TX1 - TX0, RULE_W, TX0, y))
            y -= gap_r
    return unary_union(out), ks


def min_stroke(geom, lo=0.5, hi=1.6):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses
    nothing but corner tips (< 0.6 mm^2 pieces)."""
    def thin(r):
        op = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(op)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


def backer_shape():
    holes = [G.circle(x, y, HOLE_PILOT / 2, 16) for x, y in _screw_pts()]
    return G.rrect(BW, BH, BR).difference(unary_union(holes))


def face_part(lines=LINES):
    cut = [G.circle(CX, CY, POCKET_R, 96)] + [G.circle(x, y, HOLE_PILOT / 2, 16) for x, y in _screw_pts()]
    shape = G.rrect(FW, FH, FR, FM, FM).difference(unary_union(cut))
    # the pocket's drop-out disc becomes the modern-dollar insert ring: one extra 27 mm circle cut inside it
    ins = G.circle(CX - FM, CY - FM, INS_ID / 2, 96).exterior
    txt, ks = text_block(lines)
    eng = txt.intersection(shape)   # no engraved ring round the cover: it would merge with the text block's
                                    # billing box (+$3-8); the acrylic disc edge draws the circle instead
    # part-local coords (origin at the face's lower-left)
    return affinity.translate(shape, -FM, -FM), affinity.translate(eng, -FM, -FM), ks, ins


def cover_shape():
    holes = [G.circle(x - CX + DISC_R, y - CY + DISC_R, HOLE_ACR / 2, 16) for x, y in _screw_pts()]
    return G.circle(DISC_R, DISC_R, DISC_R, 128).difference(unary_union(holes))


# ------------------------------------------------------------------ assembly
LEAN = 12.0       # display lean on the plate stand


def _unlean(p):
    """World point after the root's lean (Rx(-LEAN) about the origin) -> root-local point."""
    a = math.radians(LEAN)
    x, y, z = p
    return (x, y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a))


def build(lines=LINES):
    xl = -BW / 2
    y_face = -tb                    # birch back face
    y_disc = -tb - tf               # acrylic back face
    fs, fe, ks, ins = face_part(lines)
    parts = [
        Part("backer", MB, backer_shape(), poses=[upright(xl, 0.0, 0.0)],
             note="Walnut 6.4 backer, plain; 3 x 1.5 mm pilot holes for the cover screws."),
        Part("face", MF, fs, engrave=fe, poses=[upright(xl + FM, y_face, FM)], open_cuts=[ins],
             note="Birch 3 face: coin pocket (through), engraved text and rules. Glue to the backer. The pocket's "
                  "drop-out disc has a 27 mm hole cut in it: keep it, it is the modern-dollar insert ring."),
        Part("cover", MC, cover_shape(), poses=[upright(xl + CX - DISC_R, y_disc, CY - DISC_R)],
             note="Clear cast acrylic 3 cover disc, 3 x 2.4 mm screw holes. Peel the film before fitting."),
    ]
    comps = [
        Component("silver_dollar", "cyl", (COIN_R, COIN_T), "brushed_alu",
                  [Pose((xl + CX, -tb, CY), (90, 0, 0))],
                  note="customer's own, not included: 38.1 mm silver dollar"),
        Component("cover_screw", "cyl", (2.0, 1.3), "brushed_alu",
                  [Pose((xl + x, y_disc - tc, y), (90, 0, 0)) for x, y in _screw_pts()],
                  note="included: #2 x 3/8 in pan-head stainless"),
        Component("sawtooth_hanger", "box", (40.0, 1.0, 8.0), "brushed_alu",
                  [Pose((-20.0, 0.0, BH - 22.0))], note="included: self-adhesive sawtooth hanger"),
    ]
    # clear acrylic plate stand (included): a front lip under the plaque and a back leg, placed in world
    # coordinates after the lean and converted back into the root frame
    a = math.radians(LEAN)
    lip_w = 70.0
    comps.append(Component("stand_lip", "box", (lip_w, 14.0, 2.0), "acrylic_clear",
                           [Pose(_unlean((-lip_w / 2, -14.0 - 1.0, -2.0)), (LEAN, 0, 0))],
                           note="included: clear acrylic plate stand"))
    # back leg: from the desk 45 mm behind the plaque bottom up to the plaque back at 55 mm height
    top = (0.0, 55 * math.sin(a), 55 * math.cos(a))
    foot = (0.0, 55 * math.sin(a) + 45.0, -2.0)
    dy, dz = top[1] - foot[1], top[2] - foot[2]
    L = math.hypot(dy, dz)
    ang = math.degrees(math.atan2(dz, dy))          # angle of the leg above the +Y axis, pointing back->front
    # box local +Y runs along the leg; rotate +Y to the direction (dy, dz): Rx(theta) with theta = ang
    comps.append(Component("stand_leg", "box", (24.0, L, 2.0), "acrylic_clear",
                           [Pose(_unlean((-12.0, foot[1], foot[2])), (ang + LEAN, 0, 0))],
                           note="included: clear acrylic plate stand"))
    return parts, comps, min(ks)


NOTES = """Niche list: ROTC / OCS commissioning gifts (peaks May and December, low competition; typical Keepsake price $35-55, estimate). Built from the 2026-12 concept image. Price ${price} is an estimate.

**Design.** A walnut 6.4 backer ({bw:.0f} x {bh:.0f} mm, R{br:.0f}) carries a birch 3 face ({fw:.0f} x {fh:.0f} mm). The face has a through-cut 38.6 mm coin pocket (the walnut is its floor), so a real silver dollar sits flush under a 52 mm clear acrylic cover held by three #2 pan-head screws. The text column ({tw:.0f} mm wide) is engraved in Outfit Black (OFL; static wght-900 instance of the bundled variable font) condensed to fit each line to the column (x-scale {k:.2f}) and emboldened {bold} mm with a {gap} mm net gap between letters, with {rw} mm rules between the lines. Measured narrowest engraved stroke: **{ms:.2f} mm** (morphological opening test, `min_stroke()`); caps {caps} mm. Clear birch between each line and its rule: {gr} mm. The concept's thin ring round the cover is not engraved: on the costing method it merges with the text block's billing box (+$3 or more); the cover disc's edge draws the circle. No insignia, seals or branch emblems.

**Coin choice.** Pocket = 38.1 mm Morgan / Peace silver dollar (2.4 mm thick) + 0.25 mm clearance a side. The kit includes a birch insert ring (~38.4 OD / 27.0 ID; it is the pocket's own drop-out disc with a 27 mm circle cut in it, so it costs one extra cut line and no material) for modern 26.5 mm dollar coins (Sacagawea, Presidential, SBA). A 40.6 mm Silver Eagle does not fit (a 41.2 mm pocket variant is a one-constant change, POCKET_R). The coin is the customer's own and is not in the BOM.

**Size.** The task spec says 120 x 160 mm; the concept is ~1.8:1. A 160 x 88 build left 1.7-1.8 mm stems (25-character lines in a 79 mm column), so the plaque is widened to {bw:.0f} x {bh:.0f} mm (still ~1.8:1) to give a {tw:.0f} mm text column with every stroke >= 2 mm.

**Profit choices.** 3 laser parts (+ the insert from the pocket offcut), no joints. Walnut only where it shows (backer); the face is birch with all engraving on it. The screws thread into laser-cut pilot holes, no hardware inserts. Bought clear plate stand for the desk, adhesive sawtooth for the wall.

**Vendor split.** Walnut backer: Ponoko (Pololu has no walnut). Birch face (with the insert in its offcut) and clear acrylic cover: Pololu (both are Pololu stock), or the whole kit at Ponoko as one order if Andrew prefers one shipment. costing.py prices all parts at its Pololu-route rates (walnut is an ESTIMATE).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> three text lines -> regenerate the `face` file -> send to the fabricator | **Store automation (not built yet; Andrew today)** | Only the birch face changes per order; each line is auto-fitted to the column. Backer and cover never change |
| Cut walnut backer; cut + engrave birch face (keep the pocket drop-out = insert ring); cut clear cover; pack flat | Fabricator (Ponoko walnut, Pololu birch + acrylic, or all Ponoko) | Comes off the laser finished: no stain, paint or sanding |
| Screws, plate stand, sawtooth hanger, glue sachet, foam dot | Hardware supplier, drop-shipped to the fabricator | Stock catalogue items |
| Glue face to backer; place the coin (or insert ring + modern coin); screw the cover on | Customer (~10 min + 1 h glue) | The coin is the customer's own |
| Remaining Andrew touch | Per-order file generation | Remove by wiring the order form to the generator |
"""


@product
def first_salute_coin_plaque():
    fixkit_post.reset(SLUG)
    parts, comps, k = build()
    prod = Product(
        SLUG, "First Salute Silver Dollar Plaque", PRICE, "military",
        f"Commissioning first-salute coin plaque, {BW:.0f} x {BH:.0f} x {tb + tf + tc:.0f} mm ({BW / 25.4:.1f} x "
        f"{BH / 25.4:.1f} in): walnut backer, birch face with a recessed silver-dollar pocket under a clear acrylic "
        f"cover, engraved \"{LINES[0]}\" / \"{LINES[1]}\" / \"{LINES[2]}\". Stands on the included plate stand or "
        f"hangs on the wall.",
        parts, components=comps, camera="front_3q", stand="table", lean=LEAN, priority=1,
        hardware=["3 x #2 x 3/8 in pan-head stainless screws (cover)",
                  "Clear acrylic plate stand, 3 in (desk display)",
                  "Self-adhesive sawtooth hanger (wall display)",
                  "Wood glue sachet (~3 ml)",
                  "1 mm adhesive foam dot (behind the coin)",
                  "NOT included: the silver dollar (customer's own)"],
        assembly=[
            "Peel the protective film off the acrylic cover disc.",
            "Spread a thin layer of glue on the back of the birch face (keep 5 mm clear of the coin hole) and lay it "
            "on the walnut backer with an even walnut border all round; the three small pilot holes line up. "
            "Weigh it down for 1 hour.",
            "Stick the foam dot on the walnut in the middle of the coin hole.",
            "Silver dollar (Morgan / Peace, 38.1 mm): press it into the hole, face out. Modern dollar coin (26.5 mm): "
            "drop the birch insert ring into the hole first, then the coin.",
            "Lay the clear disc over the coin, holes over the pilot holes, and drive the three screws until snug. "
            "Do not overtighten (acrylic can crack).",
            "Desk: stand it on the clear plate stand. Wall: stick the sawtooth hanger centred on the back, 20 mm "
            "below the top edge.",
        ],
        sample_text=" / ".join(LINES),
        personalization="Three lines: rank + name (e.g. 2ND LT. MAYA TORRES), commissioning date "
                        "(COMMISSIONED 5.14.2027), first-salute giver (FIRST SALUTE: SFC R. DIAZ). Up to ~26 "
                        "characters a line; each line is fitted to the column. No unit insignia or seals.",
    )
    prod._hw_cost = HW_COST
    prod._text_fit = k
    ms = min_stroke(text_block()[0])
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    c = R.cost_per_unit(prod, 10, PRICE, box=BOX)
    prod.process_notes = (NOTES.format(price=PRICE, bw=BW, bh=BH, br=BR, fw=FW, fh=FH, tw=TX1 - TX0, k=k, bold=BOLD, gap=GAP, rw=RULE_W, ms=ms, caps="/".join(f"{c:g}" for c in CAPS), gr=GAP_R - BOLD)
                          + f"\n## Cost (costing.py method, batch of 10)\n\nUnit cost ${c:.2f}, margin "
                            f"**{(PRICE - c) / PRICE * 100:.1f}%** at ${PRICE}. EXTRAS = {EXTRAS}.\n\n" + TOUCH)
    return prod
