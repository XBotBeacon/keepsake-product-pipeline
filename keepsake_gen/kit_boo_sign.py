"""Retail kit (round 14, #184): Halloween "BOO" sign, cut-out walnut letters with a ghost as the second O.

2026-10-29 AUDIT FIX (AUDIT_5 #181): (1) the ghost's waving arm stuck out at eye level like a beak, so the second O
read as a bird / penguin head. The ghost is now drawn here (ghost()): its arm starts low on the body side and is
raised almost upright with a round mitten hand, clearly below and away from the face, and the hem trails out into
a curled wisp tail on the right. (2) Size decided: it stays a SHELF / MANTEL / STEP sign (~11 in) for indoor or
covered use; the porch-stake size failed the margin. No finish step for the customer (no solvent work).
Walnut 3.2 from Ponoko. Backup: _replaced/kit_boo_sign_pre_fix.py.

Concept: 09_Ideabook/concepts/round14/PROMPT.md concept 184: a Halloween porch sign: cut-out walnut letters
"BOO" with a ghost as the second O, on a stake or a small foot, on a porch with pumpkins.

Two distinct laser parts (3 pieces), walnut 3.2, no glue:
  word   "B", "O" and a ghost (the second O) as ONE connected cut-out piece: the letters overlap each other
         by 10+ mm (no thin bridges), the ghost's eyes and "O" mouth are cut through, and the counters of B
         and O are simply holes (the letters are the material, so nothing drops out). Two slots up from the
         bottom edge (under the B and under the ghost's middle hem lobe) take the feet.
  foot   x2 low arched cross-lap feet (r11_life.foot_shape), front to back.
Letters: bold sans (geom FONTS `sans_bold`, buffered 2 mm for a chunkier Halloween look), 150 mm caps; the ghost
is our own geometry (domed head, waving arms, wavy hem). No engraving at all: the outline is the art.

World: sign standing on the porch floor (z = 0), front toward -Y, mm.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import geom as G
import r11_life as L
import r13_home as H
import r14_office as O
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "boo-sign"
MAT = "walnut_3"
t = T(MAT)
CAP = 94.0                     # was 100 (keeps 50% with the new arm + tail)
FAT = 1.6                      # outward buffer on the letters (chunkier strokes)
GHOST_H = 121.0                # was 128
OVERLAP = 14.0                 # B-to-O overlap
GHOST_BITE = 10.0              # how far the ghost's flank overlaps the O
FOOT_L, FOOT_H = 84.0, 26.0
PRICE = 42
BOX = 4.0                      # kit box + printed card (parts under 450 mm)
HW_COST = 0.0


def _left_at(g, x):
    return affinity.translate(g, x - g.bounds[0], -g.bounds[1])


def ghost(cx, base_y, h, wave=3):
    """Ghost silhouette (AUDIT_5 #181 redraw of r14_office.ghost): domed head, body widening to a wavy hem whose
    right end trails into a curled wisp tail, and ONE waving arm on the right that starts low on the body side and
    rises almost upright to a round mitten hand (well below and outside the face, so it never reads as a beak).
    Eyes and an 'O' mouth are holes."""
    w = h * 0.72
    r = w / 2
    head_cy = base_y + h - r
    pts = []
    for i in range(41):
        a = math.pi - math.pi * i / 40
        pts.append((cx + r * math.cos(a), head_cy + r * math.sin(a)))
    pts += [(cx + r * 1.04, head_cy - h * 0.20), (cx + r * 1.12, base_y + h * 0.16)]
    lob = 2 * r * 1.12 / wave
    x_r = cx + r * 1.12
    for k in range(wave):
        xa = x_r - k * lob
        for j in range(1, 13):
            u = j / 12
            pts.append((xa - lob * u, base_y + (h * 0.10) * (1 - math.sin(math.pi * u))))
    pts += [(cx - r * 1.12, base_y + h * 0.16), (cx - r * 1.04, head_cy - h * 0.20)]
    body = Polygon(pts).buffer(0)
    # wisp tail: the hem's right corner sweeps out and curls up
    tail = H.stroke([(cx + r * 0.95, base_y + h * 0.10), (cx + r * 1.25, base_y + h * 0.05),
                     (cx + r * 1.50, base_y + h * 0.09), (cx + r * 1.62, base_y + h * 0.19)], h * 0.085, smooth=True)
    tail = unary_union([tail, G.circle(cx + r * 1.62, base_y + h * 0.19, h * 0.05, 32)])
    # waving arm: from the body side at ~40% height, rising steeply out to a round mitten
    sx, sy = cx + r * 0.92, base_y + h * 0.40
    hx, hy = cx + r * 1.42, base_y + h * 0.66
    arm = LineString([(sx, sy), (hx, hy)]).buffer(h * 0.06, cap_style=1)
    mitten = G.ellipse(hx + h * 0.005, hy + h * 0.035, h * 0.075, h * 0.085, 40)
    thumb = G.ellipse(hx - h * 0.07, hy + h * 0.045, h * 0.032, h * 0.042, 32, 25)    # mitten thumb
    g = unary_union([body, tail, arm, mitten, thumb]).buffer(1.5, quad_segs=6).buffer(-1.5, quad_segs=6)
    er = h * 0.065
    eyes = [G.ellipse(cx + dx, head_cy + h * 0.02, er, er * 1.45, 32) for dx in (-r * 0.38, r * 0.38)]
    mouth = G.ellipse(cx, head_cy - h * 0.22, er * 1.05, er * 1.5, 32)
    return g.difference(unary_union(eyes + [mouth]))


def word():
    """(shape, foot slot x positions, ghost geometry) with the whole piece's lower-left at (0, 0)."""
    b = G.text("B", O.FONT_HEAD, CAP, 0, 0, "left").buffer(FAT, quad_segs=6)
    o = G.text("O", O.FONT_HEAD, CAP, 0, 0, "left").buffer(FAT, quad_segs=6)
    b = _left_at(b, 0.0)
    o = _left_at(o, b.bounds[2] - OVERLAP)
    # ghost body centred so its left flank overlaps the O's right side by GHOST_BITE mm (one right arm waves)
    r = GHOST_H * 0.72 / 2
    gcx = o.bounds[2] + r * 1.04 - GHOST_BITE
    gh = ghost(gcx, 0.0, GHOST_H, wave=3)
    g = unary_union([b, o, gh]).buffer(0)
    # soften the inside corners where letters meet (no hairline notches)
    g = g.buffer(2.0, quad_segs=6).buffer(-2.0, quad_segs=6)
    g = affinity.translate(g, -g.bounds[0], -g.bounds[1])
    # foot slots: under the B's stem and under the ghost's lowest hem point
    xb = b.bounds[0] + 22.0
    xg = gcx                                      # middle hem lobe's lowest point
    slots = [L.panel_slot(x, FOOT_H, t) for x in (xb, xg)]
    g = g.difference(unary_union(slots))
    return g, (xb, xg)


def foot():
    return L.foot_shape(FOOT_L, FOOT_H, t)


@product
def boo_sign():
    g, (xb, xg) = word()
    W, Hh = g.bounds[2], g.bounds[3]
    x0 = -W / 2
    n = O.islands(g)
    assert n == 1, f"BOO word must be one piece, got {n}"
    w = Part("word", MAT, g, poses=[upright(x0, t / 2, 0.0)],
             note="Walnut 3.2 cut-out B, O and ghost as ONE connected piece (letters overlap 10+ mm); ghost eyes and "
                  "mouth cut through; two foot slots up from the bottom edge. No engraving.")
    f = Part("foot", MAT, foot(), poses=[L.foot_pose(x0 + x, FOOT_L, t) for x in (xb, xg)],
             note="Walnut 3.2 arched foot x2, slot down from the top centre (cross-laps onto the word's slots).")
    # porch: boards + pumpkins (render only)
    boards = Component("porch_board", "box", (W + 230, 118.0, 22.0), "oak_photo",
                       [Pose((-W / 2 - 115, -150.0 + 120.0 * k, -22.0)) for k in range(3)])
    props = (O.pumpkin("pumpkin_big", W / 2 + 105, 105.0, 68.0, 84.0)
             + O.pumpkin("pumpkin_small", -W / 2 - 50, -10.0, 46.0, 58.0)
             + O.pumpkin("pumpkin_tiny", W / 2 + 40, -75.0, 30.0, 38.0))
    prod = Product(
        SLUG, "BOO Halloween Sign", PRICE, "seasonal",
        f"Halloween sign, {W:.0f} x {Hh:.0f} mm ({W / 25.4:.1f} x {Hh / 25.4:.1f} in) on two {FOOT_L:.0f} mm feet: "
        "cut-out walnut letters \"BOO\" with a waving ghost as the second O, one connected piece. For a shelf, "
        "mantel or covered step (indoor walnut).",
        [w, f], components=[boards] + props, camera="front_3q", stand="table", priority=1,
        hardware=[],
        assembly=[
            "Lay the BOO piece face down. Find the two slots in its bottom edge (under the B and under the ghost).",
            "Push a foot's top slot onto each slot so the foot runs front to back and its flat bottom is level with "
            "the bottom of the letters.",
            "Stand it on a shelf, mantel, table or a covered porch step. It is raw walnut: keep it out of rain "
            "and sprinklers (no finish needed indoors).",
        ],
        sample_text="BOO (cut out; the second O is a ghost)",
        personalization="None (stock seasonal item). The same build takes other short words later (e.g. EEK).",
    )
    prod._hw_cost = HW_COST
    notes, m10, _ = H.profit_notes(prod, PRICE, "wooden BOO / Halloween shelf and porch signs sell for about "
                                   "$25-55 on Etsy; this is an 11 in walnut cut-out", box=BOX)
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod


NOTES_HEAD = """**AUDIT FIX 2026-10-29 (AUDIT_5 #181).** (1) **Ghost:** the old ghost's single arm stuck out at eye level and tilted up, so in silhouette it was a beak and the second O read as a bird or penguin. The ghost is now drawn in this module: the arm leaves the body side low (40% of the height), rises steeply to a round mitten hand that sits outside the body and below the eyes, and the hem's right corner trails into a curled wisp tail, the classic cartoon-ghost cues. (2) **Porch vs shelf, decided: shelf.** It stays the ~11 in shelf / mantel / step piece on two feet. The porch-stake size (17 in, 150 mm caps) needs ~$64 for 50%, above what BOO signs sell for, and raw 3.2 mm walnut does not belong outdoors; the customer finish recipe (wipe-on polyurethane) is removed (no solvent work by the customer). Listing copy should say "shelf / mantel / covered step", not "porch stake".

**Vendor split:** both parts (word + 2 feet) are walnut 3.2, cut at **Ponoko** (solid walnut; Pololu has no walnut): one vendor, no hardware.

Profit-first build: no engraving at all (the cut outline is the whole design) and one material (walnut 3.2, one order minimum). Cut length is the main cost, so the sign is sized for a step, porch table or mantel (about 11 x 5 in, 128 mm tall) rather than a 2 ft yard sign. At 150 mm caps (17 in wide) the cut length rises to ~116 in and 50% would need about $64, above what buyers pay for a BOO sign, so the larger size is not offered.

One connected piece: B overlaps O and O overlaps the ghost by 10+ mm (checked in code: the word is exactly one polygon). The counters of B and O and the ghost's eyes and mouth are holes in the letters, so no part of the word can fall out. Foot slots follow the r11_life cross-lap pattern.

"On a stake or a small foot": feet were chosen (shelf, mantel, table or covered step). No stake version: walnut in soil would rot and delaminate.

Indoors / covered only (raw walnut, no finish). Test cut for Andrew: check the 3.2 mm sign stands steady on the two feet in a breeze; if not, cut the feet from walnut 6.4 (second material, about +$15 per order minimum).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut the word + 2 feet (walnut 3.2), pack flat in the kit box | Fabricator (Ponoko) | No engraving, no finish |
| Nothing per order | Andrew | Stock item: no personalisation, so no files per order |
| Slot on the feet | Customer | |
"""
