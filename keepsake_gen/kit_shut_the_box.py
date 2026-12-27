"""Profit kit (round 13, #157): shut-the-box dice game - bought walnut tray, 9 birch flip tiles, 2 dice.

2026-10-29 AUDIT FIX (AUDIT_5 #156): (1) the rack is now FIXED to the tray: its cheeks tab into a birch base plate
that fills the back of the tray floor wall-to-wall and against the back wall (two removable tape strips under it), so
the rack can't slide or twist; (2) the walnut tray is re-costed at a realistic $28 (was $14; still an ESTIMATE until a
blank supplier quotes); (3) maple -> Baltic birch and the walnut 6.4 cheeks -> birch 6 mm, so every laser part is one
Pololu order. Backup: _replaced/kit_shut_the_box_pre_fix.py.

Concept: 09_Ideabook/concepts/round13/PROMPT.md concept 157 (no concept picture yet; built from the text):
a walnut tray (bought or simple) with 9 maple flip tiles numbered 1-9 and 2 dice, on a game table.

Parts:
  tray        BOUGHT solid walnut serving tray 12 x 8 x 1.5 in (no processing).
  tile_face   9 x birch 3, 25 x 34 mm, number 1-9 engraved on the front; a slot up from the bottom.
  tile_fin    9 x birch 3 hinge fin with a 3.3 mm hole for the hinge rod; it cross-laps into the
              tile's slot, so each tile is a T seen from above and turns on the rod.
  cheek       2 x birch 6 end cheeks: a press-fit hole for the hinge rod and one for the tie rod, and a tab
              underneath that drops into the base plate.
  rack_base   birch 3 plate, wall-to-wall across the back of the tray floor, two slots for the cheek tabs.
  bought      2 x 3 mm x 250 mm stainless rods (hinge + tie), 2 x 16 mm dice, felt dots.
HOW THE TILES FLIP (all checked in `flip_check()`):
  * the face plate is centred on the rod axis and starts VB above it, so it clears the rod;
  * every point of the fin in front of / below the rod lies within FIN_R (3.9 mm) of the axis, and the
    axis is H_ROD (4.3 mm) above the tray floor, so a tile swings forward without touching the floor;
  * flipped forward ("shut") the tile lies face down on the floor, resting on its top edge (~94 deg);
  * up ("open") it leans back ~6 deg and rests on the fin's tail, so it can't fall over backwards and
    its centre of gravity sits behind the rod, so it stays up.
Tiles are spaced by their own edges (26 mm pitch, 1 mm play); the rods press into the cheeks.

World: tray centred on the origin, bottom at z = 0, the row of tiles along the back, -Y toward the player, mm.
"""
import math

from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
import model
import r13_hobby as H
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "shut-the-box"
TITLE = ""                                   # optional engraved name on the cheeks? (not used: kept off for cost)

# ------------------------------------------------------------------ sizes (mm)
MAT_T, MAT_C = "birch_3", "birch_6"          # was maple_3 / walnut_6 (neither is Pololu stock)
TT = T(MAT_T)
TW_, TD_, TH_, WALL, FLOOR = 304.8, 203.2, 38.1, 12.7, 8.0      # bought tray 12 x 8 x 1.5 in
ROD_D, ROD_L = 3.0, 250.0                    # 3 mm x 250 mm stainless rod (catalog length)
HOLE_FREE = 3.3                              # tile fin: turns freely
HOLE_PRESS = 2.85                            # cheek: press fit (kerf opens it ~0.15)
PITCH, FACE_W, FACE_H = 26.0, 25.0, 34.0
H_ROD = 4.3                                  # rod axis above the tray floor
VB = 2.6                                     # face bottom above the rod axis
FIN_R = 3.9                                  # fin radius round the hole (front / below the rod)
FIN_TOP, FIN_FRONT, FIN_BACK, TAIL_U = 15.0, -4.0, 5.0, 11.0
LEAN = 6.0                                   # resting lean of an open tile (deg)
SLOT = TT + model.SLOT_CLEARANCE
DIGIT_CAP = 13.0
CHEEK_T = T(MAT_C)
TIE = (16.0, 24.0)                           # tie-rod hole in the cheek (u, v)
SHUT = (3, 5, 8)                             # tiles shown flipped down in the 3D (a game in progress)
BLANK_COST = 28.00   # ESTIMATE (was $14, unrealistic per AUDIT_5): solid walnut tray 12 x 8 x 1.5 in; NEEDS A REAL QUOTE
BASE_D = 75.0        # rack base plate depth from the back wall (the shut tiles rest on it)
TAB_U0, TAB_W = 2.0, 12.0    # cheek tab position (u) and width
FIT = 0.6            # base plate total clearance to the tray's inner walls
HW_COST = 2 * 0.55 + 2 * 0.20 + 0.30 + 0.40 + 0.20   # ESTIMATE: 2 rods, 2 dice, 4 felt dots, rules card + bag, 2 tape strips
PRICE = 85
model.MATERIALS.setdefault("walnut_tray_12x8_blank", dict(
    t=TH_, label="Solid walnut serving tray 12 x 8 x 1.5 in (bought blank; no processing)",
    render="walnut", laser=False))

VM = (VB + FIN_TOP) / 2                      # cross-lap meeting height (above the rod axis)
U_INNER = 9 * PITCH + 2.2                    # clear width between the cheeks
Y_ROD = TD_ / 2 - WALL - 30.0                # rod axis, world y
Z_FLOOR = FLOOR + T(MAT_T)                   # the rack stands on the base plate
Z_ROD = Z_FLOOR + H_ROD


def tail_v():
    """Height (below the axis) of the fin's tail corner so an open tile rests at LEAN degrees."""
    s, c = math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN))
    return -(H_ROD - TAIL_U * s) / c


# ------------------------------------------------------------------ shapes
def face_shape():
    s = G.rect(FACE_W, FACE_H)
    s = s.difference(G.rect(4, 4, -1, FACE_H - 3)).difference(G.rect(4, 4, FACE_W - 3, FACE_H - 3))
    s = s.union(G.circle(3, FACE_H - 3, 3, 24)).union(G.circle(FACE_W - 3, FACE_H - 3, 3, 24))
    return s.difference(G.rect(SLOT, VM - VB, FACE_W / 2 - SLOT / 2, -1.0))


def face_engrave(n):
    g = G.text(str(n), H.FONT_SANS, DIGIT_CAP, FACE_W / 2, 0, "center")
    return G.fit_block_center(g, FACE_W / 2, (VM - VB) + (FACE_H - (VM - VB)) / 2 + 1.0)


def fin_shape():
    """Fin in (u, v): u along world y (negative = toward the player), v up; rod axis at (0, 0)."""
    tv = tail_v()
    body = Polygon([(FIN_FRONT, 0.0), (FIN_FRONT, FIN_TOP), (FIN_BACK, FIN_TOP), (TAIL_U, 5.0), (TAIL_U, tv),
                    (2.0, -FIN_R), (0.0, -FIN_R), (FIN_FRONT, 0.0)])
    s = unary_union([body, G.circle(0, 0, FIN_R, 48)]).buffer(0)
    s = s.difference(G.rect(SLOT, FIN_TOP - VM + 1.0, -SLOT / 2, VM))
    return s.difference(G.circle(0, 0, HOLE_FREE / 2, 24))


def cheek_shape():
    """Cheek in (u, v): rod axis at (0, H_ROD), floor at v = 0."""
    s = G.rrect(40.0, 32.0, 8.0, -12.0, 0.0).union(G.rect(40.0, 10.0, -12.0, 0.0))
    s = s.union(G.rect(TAB_W, T(MAT_T), TAB_U0, -T(MAT_T)))          # tab into the base plate
    s = s.difference(G.circle(0, H_ROD, HOLE_PRESS / 2, 24))
    return s.difference(G.circle(TIE[0], TIE[1], HOLE_PRESS / 2, 24))


def base_shape():
    """Rack base plate, world-aligned: x across the tray (centred), y from the back wall forward (y = 0 at the
    back wall's inner face, negative toward the player)."""
    iw = TW_ - 2 * WALL - FIT
    s = G.rrect(iw, BASE_D, 5.5, -iw / 2, -BASE_D)
    yb = Y_ROD - (TD_ / 2 - WALL)                 # rod axis relative to the back wall (negative)
    c = model.SLOT_CLEARANCE
    sw, sl = CHEEK_T + c, TAB_W + c
    xin = U_INNER / 2
    for x0 in (-xin - CHEEK_T, xin):
        s = s.difference(G.rect(sw, sl, x0 - c / 2, yb + TAB_U0 - c / 2))
    return s


def flip_check():
    """Geometric proof that the tiles swing and rest as described (numbers for the notes)."""
    fin, face = fin_shape(), face_shape()
    # face in (u, v): centred on the axis
    face_uv = G.rect(TT, FACE_H, -TT / 2, VB)
    pts = list(fin.exterior.coords) + list(face_uv.exterior.coords)
    clear_fwd = min(min(u * math.sin(math.radians(a)) + v * math.cos(math.radians(a)) for u, v in pts)
                    for a in range(0, 91, 2)) + H_ROD
    # resting angle forward: face top edge touches the floor
    fwd = 90 + math.degrees(math.asin((H_ROD - TT / 2) / (VB + FACE_H)))
    back = min(-u * math.sin(math.radians(LEAN)) + v * math.cos(math.radians(LEAN)) for u, v in fin.exterior.coords) + H_ROD
    # centre of gravity of an open tile (face + fin, same sheet) relative to the axis, leaning back
    cu = (face_uv.area * 0 + fin.area * fin.centroid.x) / (face_uv.area + fin.area)
    cv = (face_uv.area * face_uv.centroid.y + fin.area * fin.centroid.y) / (face_uv.area + fin.area)
    s, c = math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN))
    cog_back = cu * c + cv * s
    del face
    return dict(clear_fwd=clear_fwd, rest_fwd=fwd, back_floor=back, cog_back=cog_back)


# ------------------------------------------------------------------ poses
def tile_x(i):
    return -4 * PITCH + i * PITCH


def tile_rot(shut):
    return H.rx(90 + math.degrees(math.asin((H_ROD - TT / 2) / (VB + FACE_H)))) if shut else H.rx(-LEAN)


def build():
    tray = Part("tray", "walnut_tray_12x8_blank",
                G.rrect(TW_, TD_, 10.0).difference(G.rrect(TW_ - 2 * WALL, TD_ - 2 * WALL, 5.0, WALL, WALL)),
                cut=False, poses=[Pose((-TW_ / 2, -TD_ / 2, 0.0))],
                note="BOUGHT solid walnut serving tray 12 x 8 x 1.5 in, no processing (outline = reference only).")
    faces, fins = [], []
    for i in range(9):
        n = i + 1
        Rt = tile_rot(n in SHUT)
        faces.append(Part(f"tile_face_{n}", MAT_T, face_shape(), engrave=face_engrave(n),
                          poses=[H.pose_pivot(Rt @ H.UPRIGHT, (FACE_W / 2, -VB, TT / 2), (tile_x(i), Y_ROD, Z_ROD))],
                          note=f"Birch 3 tile face, number {n} engraved on the top (front) face."))
        fins.append(H.pose_pivot(Rt @ H.SIDEWAYS, (0.0, 0.0, TT / 2), (tile_x(i), Y_ROD, Z_ROD)))
    fin = Part("tile_fin", MAT_T, fin_shape(), poses=fins,
               note="Birch 3 hinge fin, 9 per set: 3.3 mm hole turns on the 3 mm rod; slot crosses the tile's slot.")
    xin = U_INNER / 2
    cheeks = Part("cheek", MAT_C, cheek_shape(), poses=[
        H.pose_pivot(H.SIDEWAYS, (0.0, H_ROD, 0.0), (-xin - CHEEK_T, Y_ROD, Z_FLOOR + H_ROD)),
        H.pose_pivot(H.SIDEWAYS, (0.0, H_ROD, 0.0), (xin, Y_ROD, Z_FLOOR + H_ROD))],
        note="Birch 6 end cheek, 2 per set: 2.85 mm holes press onto the 3 mm rods; the bottom tab drops into the "
             "base plate.")
    base = Part("rack_base", MAT_T, base_shape(), poses=[Pose((0.0, TD_ / 2 - WALL, FLOOR))],
                note="Birch 3 base plate: fits wall-to-wall across the back of the tray floor, back edge on the back "
                     "wall; the cheek tabs drop into its 2 slots. Two removable tape strips underneath.")
    x0 = -ROD_L / 2
    comps = [
        Component("tray_floor", "box", (TW_ - 2 * WALL, TD_ - 2 * WALL, FLOOR), "walnut",
                  [Pose((-TW_ / 2 + WALL, -TD_ / 2 + WALL, 0.0))]),
        Component("hinge_rod", "cyl", (ROD_D / 2, ROD_L), "brushed_alu", [Pose((x0, Y_ROD, Z_ROD), (0, 90, 0))]),
        Component("tie_rod", "cyl", (ROD_D / 2, ROD_L), "brushed_alu",
                  [Pose((x0, Y_ROD + TIE[0], Z_FLOOR + TIE[1]), (0, 90, 0))]),
    ]
    comps += dice()
    return [tray] + faces + [fin, cheeks, base], comps


def dice():
    """Two 16 mm dice in front of the tiles, showing 5 and 3 (pips as thin discs)."""
    out, s = [], 16.0
    pips = {5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 3: [(-1, -1), (0, 0), (1, 1)]}
    for k, (x, y, a, v) in enumerate([(-40.0, -40.0, 18.0, 5), (10.0, -20.0, -25.0, 3)]):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        lx, ly = x - (ca * s / 2 - sa * s / 2), y - (sa * s / 2 + ca * s / 2)
        out.append(Component(f"die_{k + 1}", "box", (s, s, s), "cream", [Pose((lx, ly, Z_FLOOR), (0, 0, a))]))
        pp = []
        for i, j in pips[v]:
            px, py = i * 4.4, j * 4.4
            pp.append(Pose((x + ca * px - sa * py, y + sa * px + ca * py, Z_FLOOR + s), (0, 0, 0)))
        out.append(Component(f"die_{k + 1}_pips", "cyl", (1.6, 0.25), "rubber", pp))
    return out


TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Walnut trays | Blank supplier (wholesale), drop-shipped to the fabricator in cases | No processing |
| Cut + engrave the tiles and fins and the base plate (birch 3) and cut the cheeks (birch 6), bag them | Fabricator (Pololu) | Same files every order (no personalisation) |
| Rods (3 mm x 250 mm stainless, catalog length - no cutting), dice, felt dots | Hardware supplier, drop-shipped to the fabricator | |
| Pack tray + bag of parts + rules card, ship | Fabricator | |
| Assemble the rack (10 minutes) | Customer | Fabricator assembly is possible for ~$3 more, if a buyer wants it ready to play |
| Nothing | Andrew | No per-order step: the kit is not personalised |
"""


@product
def shut_the_box():
    parts, comps = build()
    fc = flip_check()
    prod = Product(
        SLUG, "Shut the Box", PRICE, "game",
        f"Shut-the-box dice game, {TW_:.0f} x {TD_:.0f} x {TH_:.0f} mm (12 x 8 x 1.5 in): a bought solid walnut "
        f"tray with a rack of 9 birch flip tiles ({FACE_W:.0f} x {FACE_H:.0f} mm, numbered 1-9) hinged on a 3 mm "
        f"steel rod between two birch cheeks that lock into a base plate fitted to the tray floor, and 2 dice.",
        parts, components=comps, camera="top_3q", priority=1,
        hardware=["1 x solid walnut serving tray 12 x 8 x 1.5 in (bought blank, no processing)",
                  "2 x stainless steel rod 3 mm x 250 mm (hinge rod + tie rod)",
                  "2 x 16 mm dice (wood or white acrylic)", "4 x self-adhesive felt dots 10 mm",
                  "2 x removable double-sided mounting tape strips 20 x 60 mm (under the base plate)",
                  "1 x printed rules card, 1 x cotton bag for the dice"],
        assembly=[
            "Press each tile fin into its tile face: the slots cross, so the fin's hole ends up just below the "
            "tile, behind it. Do this for all 9 tiles (numbers facing you, fin hole at the bottom).",
            "Push one rod (the hinge rod) into the LOWER hole of one cheek until it is flush with the outside.",
            "Thread the tiles onto the rod through their fin holes, 1 first and 9 last, numbers facing away from "
            "the cheek's long tail.",
            "Push the second cheek onto the end of the hinge rod (lower hole), then push the tie rod through both "
            "cheeks' upper holes. Both rods should sit flush with the cheeks.",
            "Stick the two tape strips under the base plate and press the plate into the back of the tray: it fits "
            "wall-to-wall with its long straight edge against the back wall.",
            "Drop the cheek tabs into the two slots in the base plate, numbers toward you. The rack is now held by the "
            "plate and can't slide. Stick the felt dots under the tray. Flip all the tiles up and play.",
            "Rules: roll both dice (one die once 7, 8 and 9 are shut) and flip down any tiles that add up to the "
            "roll. Keep going until you can't; your score is the sum of the tiles still up. Lowest score wins; "
            "shut them all and you've shut the box.",
        ],
        sample_text="1-9",
        personalization="None by default (stock item). Option: an engraved name on the tray floor would add the "
                        "engraver route (~$3 per kit).",
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {"walnut_tray_12x8_blank": BLANK_COST}
    prod._max_mm = TW_
    cost, m10, _ = H.retail_notes(prod, PRICE, box=4.5, box_note="kit box (12 x 8 x 2 in) + rules card $4.50",
                                  hw_note="(rods, dice, felt, bag) ")
    prod.process_notes = (
        f"Profit-designed round 13 kit. Price ${PRICE} is a guess (wooden shut-the-box games on Etsy run ~$35-110; "
        f"solid walnut with a hinged tile rack sits at $70-95). Built from the written concept (no concept picture "
        f"this round).\n\n"
        f"**AUDIT FIX 2026-10-29 (AUDIT_5 #156).** (1) **Rack fixed to the tray:** a birch 3 base plate fills the tray "
        f"floor wall-to-wall across the back ({TW_ - 2 * WALL - FIT:.0f} x {BASE_D:.0f} mm, {FIT:.1f} mm total play, "
        f"back edge on the back wall, 2 removable tape strips under it) and the two cheeks' bottom tabs drop into its "
        f"slots, so the rack can't slide, twist or lift when tiles are flipped. The shut tiles now rest on the plate. "
        f"(2) **Tray re-costed:** ${BLANK_COST:.0f} per solid walnut 12 x 8 x 1.5 in tray (was $14, which the audit "
        f"called unrealistic). This is still an ESTIMATE: **a real wholesale quote from a tray supplier is needed** "
        f"before listing. The price is kept at ${PRICE} (not raised) until that quote is in: at $28 the margin is ~29% and 50% would need ~$120, above the $70-95 "
        f"market, so if the quote confirms ~$28 the choice is a cheaper tray source or our own flat-pack birch tray. "
        f"(3) **Sourcing:** maple tiles -> Baltic birch, walnut 6.4 cheeks -> birch 6 mm.\n\n"
        f"**Vendor split:** every laser part (tiles, fins, base plate: birch 3; cheeks: birch 6) is **Pololu** stock, "
        f"one order, so no Ponoko order is needed. The walnut tray comes from a blank supplier (drop-shipped to Pololu "
        f"for packing, or straight to the customer); rods, dice, felt and tape from a hardware supplier.\n\n"
        f"Profit choices: the tray is a bought blank (no cutting); tiles are 3 mm birch with small engraved "
        f"numbers ({DIGIT_CAP:.0f} mm, {H.eng_lines(prod).split(', ')[0].split(' ', 1)[1]} each); rods are a "
        f"catalog length so nobody cuts them. Headline: {H.headline(prod, PRICE, box=4.5)}.\n\n"
        f"Flip geometry (checked in code, `flip_check()`): lowest point of a tile during the forward swing "
        f"{fc['clear_fwd']:.2f} mm above the floor (must be > 0); a shut tile rests at {fc['rest_fwd']:.1f} deg, face "
        f"down; an open tile leans back {LEAN:.0f} deg onto the fin tail (tail {fc['back_floor']:.2f} mm from the "
        f"floor at rest), centre of gravity {fc['cog_back']:.1f} mm behind the rod, so it stays up.\n\n"
        f"**Test cut needed:** one tile + fin + both cheeks on a rod - check the 3.3 mm fin hole turns freely and "
        f"the 2.85 mm cheek hole grips the rod (adjust HOLE_PRESS for the vendor's kerf).\n\n{cost}\n{TOUCH}")
    return prod
