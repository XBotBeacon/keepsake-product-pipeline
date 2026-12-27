"""Advanced flat-pack kit: cross-slotted walnut chess king on a layered checkerboard base.

Concept: 09_Ideabook/concepts/round6/41-chess-king.png (round6/PROMPT.md concept #41).

The piece
---------
Two identical walnut 6.4 mm silhouettes cross-lap at 90 degrees (profile A slot from
below, profile B slot from above), so the king reads as a solid turned piece from any
angle. Only profile A carries the cross finial. Horizontal birch / walnut collars are
split into two identical D-shaped halves that slide in from the sides into narrow
"bands" of the silhouette and butt against profile B, so every collar is a real ring
round the piece without needing to thread over the crown. Four foot tenons (two per
profile) go through a 3-disc foot stack and the board into the riser top.

The piece silhouette lives in a profile function (`king_profile`). A queen or a knight
can be swapped in by writing another function that returns the same dict and passing
it to `piece_parts` (see PIECE_PROFILES).

The base (pre-2026-10-29 design notes; the lattice is now a flush UV-printed birch panel, see process_notes)
-------------------------------------------------------------
* Inlay = 64 loose 20 mm tiles (or 48 + a centre block) the customer must sort and glue,
  and a pocket whose fit depends on kerf accumulating over 8 tiles per row. Slow to pack,
  easy to lose a tile, and a test cut per material batch.
* Cut grid = ONE maple 3.2 mm lattice with the 32 dark squares cut out, glued on ONE walnut
  3.2 mm floor. The walnut shows through as the dark squares (3.2 mm recessed, which also
  gives the "layered" look of the concept). No sorting, self-aligning by the outer edge and
  the tenon slots, no kerf build-up. A cut-out checkerboard would leave zero-width corners
  between diagonal squares, so each dark square has 2 mm corner chamfers leaving a 2.8 mm
  maple bridge (passes the 2 mm minimum-web rule). Engraving the dark squares instead was
  rejected: a raster engrave on maple is brown/smoky, not walnut, and costs laser time.

World: x to the right, -Y faces the camera, z up, riser bottom at z = 0.
"""
import math

from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Part, Pose, Product
from products import product
import model
import fixkit_post

SLUG = "chess-king"
# AUDIT FIX 2026-10-29: the board is ONE birch panel UV-printed with the 8 x 8 checker (flush, no loose
# or raised tiles) on the walnut floor; the king is 15 % bigger; maple -> birch.
UVB = "birch_3_uv"
model.MATERIALS.setdefault(UVB, dict(
    t=3.0, label='Baltic birch ply 3 mm, UV colour printed (Pololu)', render="birch", laser=True))
KING_SCALE = 1.15
INK_DARK, INK_LIGHT = (74, 42, 24), (226, 196, 150)    # walnut brown / birch tone

PLATE_TEXT = "CITY SCHOLASTIC CHESS — 1ST BOARD 2026"

tW6, tM6, tW3, tM3 = T("walnut_6"), T("birch_6"), T("walnut_3"), T("birch_3")
SLOT6 = tW6 + SLOT_CLEARANCE            # slot for a 6.4 mm profile
TENON_W, TENON_X = 10.0, 31.0           # foot tenons: width, centre distance from the axis

# ------------------------------------------------------------------ base stack
RISER = 196.0                           # riser square (4 x walnut 6.4)
RISER_WALL = 20.0
ACCENT = 186.0                          # thin birch accent line under the board
BOARD = 178.0                           # checkerboard (printed birch panel on walnut floor)
SQ = 20.0                               # chess square, 8 x 8 = 160 mm field
CHAMFER = 2.0                           # corner chamfer of the dark squares -> 2.8 mm bridges
Z_RISER_TOP = 4 * tW6                   # 25.6
Z_ACCENT = Z_RISER_TOP
Z_FLOOR = Z_ACCENT + tM3
Z_LATTICE = Z_FLOOR + tW3
Z_BOARD_TOP = Z_LATTICE + tM3           # 35.2

FOOT = [("foot_lower", "walnut_6", 62.0), ("foot_middle", "birch_6", 58.0), ("foot_upper", "walnut_6", 54.0)]
Z_PIECE = Z_BOARD_TOP + sum(T(m) for _, m, _ in FOOT)   # profile bottom (54.4)
TENON_LEN = Z_PIECE - Z_RISER_TOP + tW6 - 0.6          # ends 0.6 mm above the riser-top underside


# ------------------------------------------------------------------ piece profiles
def _chaikin(pts, n=2):
    for _ in range(n):
        new = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            new += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        new.append(pts[-1])
        pts = new
    return pts


def turned_silhouette(hr):
    """Symmetric 'turned' outline from (h, r) points, bottom (h=0) to top. x = +-r, y = h."""
    right = _chaikin([(r, h) for h, r in hr])
    left = [(-x, y) for x, y in reversed(right)]
    return Polygon(right + left).buffer(0)


def king_profile():
    """King silhouette. Returns the piece-spec dict used by piece_parts():
      body    - outline shared by both profiles, profile coords (x across, y = height above foot)
      finial  - extra outline on profile A only (the cross), may overlap the body
      collars - (name, material, h_bottom, R, core): split-disc collars; the silhouette is cut
                down to +-core over the collar thickness so the halves can slide in
      meet    - cross-lap height: A slotted from 0 up to meet, B from meet up to its top
    Sized from the concept: ~218 mm piece on a ~19 mm foot stack."""
    hr = [(0, 45.0), (5, 45.0), (7, 43.0), (11, 41.5), (16, 38.5), (21, 35.5), (26, 33.5), (28.5, 33.0),
          (32.5, 29.5), (40, 26.5), (55, 22.5), (70, 19.5), (85, 17.8), (98, 17.3), (107, 18.5),
          (113, 21.0), (116, 23.0), (126, 22.0), (130, 19.5), (138, 19.8), (147, 21.8), (156, 25.0),
          (163, 27.8), (168, 29.5), (170, 29.5)]
    S = KING_SCALE
    hr = [(h * S, r * S) for h, r in hr]
    body = turned_silhouette(hr)
    cap_top = 170.0 + tM6 + SLOT_CLEARANCE
    stem = G.rect(14.0, 220.0 - 168.0, -7.0, 168.0)
    step = G.rrect(23.0, 4.6, 1.0, -11.5, cap_top)
    shaft = G.rect(13.0, 218.0 - cap_top, -6.5, cap_top)
    bar = Polygon([(-7, 191.0), (-16, 190.0), (-21.5, 187.5), (-21.5, 206.5), (-16, 204.0), (-7, 203.0),
                   (7, 203.0), (16, 204.0), (21.5, 206.5), (21.5, 187.5), (16, 190.0), (7, 191.0)])
    top = Polygon([(-6.5, 212.0), (-9.0, 219.5), (9.0, 219.5), (6.5, 212.0)])
    finial = unary_union([stem.intersection(box(-7, 168, 7, cap_top + 0.5)), step, shaft, bar, top])
    finial = finial.buffer(0.8, join_style="round").buffer(-0.8, join_style="round")
    finial = affinity.scale(finial, S, S, origin=(0, 0))
    collars = [
        ("collar_base", "birch_3", 28.5 * S, 37.0 * S, 30.0 * S),
        ("collar_waist", "birch_6", 116.0 * S, 31.0 * S, 22.0 * S),
        ("collar_neck", "walnut_3", 116.0 * S + tM6 + SLOT_CLEARANCE, 27.5 * S, 22.0 * S),
        ("crown_cap", "birch_6", 170.0 * S, 31.5 * S, 7.0),
    ]
    return dict(name="king", body=body, finial=finial, collars=collars, meet=85.0 * S, body_top=170.0 * S)


PIECE_PROFILES = {"king": king_profile}   # add "queen": queen_profile, "knight": ... later


# ------------------------------------------------------------------ piece parts
def _tenons():
    return unary_union([G.rect(TENON_W, TENON_LEN + 0.5, s * TENON_X - TENON_W / 2, -TENON_LEN)
                        for s in (-1, 1)])


def _bands(collars):
    out = []
    for _, mat, h0, _, core in collars:
        top = h0 + T(mat) + SLOT_CLEARANCE
        out += [box(-200, h0, -core, top), box(core, h0, 200, top)]
    return unary_union(out)


def tenon_slots():
    """Slots (world XY, centred on the piece axis) for the 4 foot tenons."""
    w, d = TENON_W + SLOT_CLEARANCE, SLOT6
    g = []
    for s in (-1, 1):
        g.append(G.rect(w, d, s * TENON_X - w / 2, -d / 2))      # profile A (XZ plane)
        g.append(G.rect(d, w, -d / 2, s * TENON_X - w / 2))      # profile B (YZ plane)
    return unary_union(g)


def piece_parts(spec, z0=Z_PIECE):
    """Two cross-lapped profiles + split collars for any piece spec (see king_profile)."""
    body, bands = spec["body"], _bands(spec["collars"])
    top_h = max(spec["finial"].bounds[3], spec["body_top"]) if spec["finial"] else spec["body_top"]
    a = unary_union([body, spec["finial"], _tenons()]) if spec["finial"] else body.union(_tenons())
    a = a.difference(bands).difference(G.rect(SLOT6, spec["meet"] + 1, -SLOT6 / 2, -1))
    b = body.union(_tenons()).difference(bands)
    b = b.difference(G.rect(SLOT6, spec["body_top"] - spec["meet"] + 1, -SLOT6 / 2, spec["meet"]))
    nm = spec["name"]
    parts = [
        Part(f"{nm}_profile_A", "walnut_6", a, poses=[upright(0, tW6 / 2, z0)],
             note=f"Front {nm} profile with the finial. Slot from BELOW; drop it onto profile B."),
        Part(f"{nm}_profile_B", "walnut_6", b, poses=[Pose((-tW6 / 2, 0, z0), (90, 0, 90))],
             note=f"Side {nm} profile. Slot from ABOVE; it stands in the foot first."),
    ]
    for name, mat, h0, R, core in spec["collars"]:
        half = G.circle(0, 0, R, 96).intersection(box(tW6 / 2, -R - 1, R + 1, R + 1))
        half = half.difference(G.rect(core + 0.25 - tW6 / 2 + 1, SLOT6, tW6 / 2 - 1, -SLOT6 / 2))
        parts.append(Part(f"{nm}_{name}", mat, half,
                          poses=[flat(0, 0, z0 + h0), Pose((0, 0, z0 + h0), (0, 0, 180))],
                          note=f"Collar half (2 identical). Slide in from the side into the narrow band "
                               f"{h0:.0f} mm above the foot, straight edge against profile B. Glue."))
    return parts, top_h


def foot_parts():
    parts, z = [], Z_BOARD_TOP
    slots = tenon_slots()
    for name, mat, R in FOOT:
        parts.append(Part(name, mat, G.circle(0, 0, R, 120).difference(slots), poses=[flat(0, 0, z)],
                          note="Foot disc; drops over the four tenons. Glue the stack."))
        z += T(mat)
    return parts


# ------------------------------------------------------------------ board + riser
def lattice():
    """Maple layer = the 8 x 8 field only (edge dark squares are notches), dark squares cut out (chamfered corners -> 2.8 mm bridges)."""
    holes = []
    k = SQ - CHAMFER
    for i in range(8):
        for j in range(8):
            if (i + j) % 2:          # a1 (front-left) is dark
                continue
            cx, cy = -80 + SQ * (i + 0.5), -80 + SQ * (j + 0.5)
            sq = G.rect(SQ, SQ, cx - SQ / 2, cy - SQ / 2)
            dia = Polygon([(cx + k, cy), (cx, cy + k), (cx - k, cy), (cx, cy - k)])
            holes.append(sq.intersection(dia))
    plate = G.rect(8 * SQ, 8 * SQ, -4 * SQ, -4 * SQ)      # field only: the walnut floor frames it
    g = plate.difference(unary_union(holes + [tenon_slots()]))
    return max(G.polys(g), key=lambda q: q.area)   # drop the 2 chamfer slivers at the dark corners


def checker_board():
    """One flush birch panel (160 mm field), UV-printed: 32 walnut-brown squares, light squares birch tone."""
    slots = tenon_slots()
    panel = G.rect(8 * SQ, 8 * SQ, -4 * SQ, -4 * SQ)
    dark = unary_union([G.rect(SQ, SQ, -80 + SQ * i, -80 + SQ * j)
                        for i in range(8) for j in range(8) if (i + j) % 2 == 0])   # a1 (front-left) dark
    shape = panel.difference(slots)
    fixkit_post.uv_print(SLUG, "board_checker", shape, [(panel, INK_LIGHT), (dark, INK_DARK)], bg=INK_LIGHT)
    return Part("board_checker", UVB, shape, photo=shape.buffer(-0.01), poses=[flat(0, 0, Z_LATTICE)],
                note="Birch checker panel, UV-printed with the 8 x 8 board (uv_print/board_checker_600dpi.png, one "
                     "fixed layout). Flush squares, one piece. Centre it on the walnut floor with the tenon slots "
                     "lined up (a 9 mm walnut border shows all round) and glue flat.")


def base_parts():
    fixkit_post.reset(SLUG)
    board = checker_board()
    slots = tenon_slots()
    outer = G.rrect(RISER, RISER, 3.0, -RISER / 2, -RISER / 2)
    inner = G.rrect(RISER - 2 * RISER_WALL, RISER - 2 * RISER_WALL, 4.0,
                    -RISER / 2 + RISER_WALL, -RISER / 2 + RISER_WALL)
    pw, ph = 178.0, 16.0
    peng = G.text(PLATE_TEXT, "serif", 6.2, pw / 2, ph / 2 - 3.1, "center", 0.25, pw - 12)
    return [
        Part("riser_bottom", "walnut_6", outer, poses=[flat(0, 0, 0)],
             note="Riser floor (solid). Felt pads go underneath."),
        Part("riser_frame", "walnut_6", outer.difference(inner), poses=[flat(0, 0, tW6), flat(0, 0, 2 * tW6)],
             note="Two hollow riser layers (same part). Nest the foot discs and collars in the drop-out."),
        Part("riser_top", "walnut_6", outer.difference(slots), poses=[flat(0, 0, 3 * tW6)],
             note="Top riser layer; the four tenons go through it into the hollow below."),
        Part("board_accent", "birch_3", G.rrect(ACCENT, ACCENT, 2.0, -ACCENT / 2, -ACCENT / 2).difference(slots),
             poses=[flat(0, 0, Z_ACCENT)], note="Thin birch accent line between riser and board."),
        Part("board_floor", "walnut_3", G.rrect(BOARD, BOARD, 2.0, -BOARD / 2, -BOARD / 2).difference(slots),
             poses=[flat(0, 0, Z_FLOOR)], note="Walnut floor: frames the checker panel with a 9 mm walnut border."),
        board,
        Part("name_plate", "birch_3", G.rrect(pw, ph, 1.0), engrave=peng,
             poses=[upright(-pw / 2, -RISER / 2, (Z_RISER_TOP - ph) / 2)],
             note="Engraved on its top face; glue centred on the front of the riser."),
    ]


FULFILMENT = """
## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| UV-print + cut the birch checker panel (one fixed layout), cut + engrave the birch accent, plate, collars and foot disc | Pololu | Birch and UV print are Pololu stock. Only the name plate is engraved, on its top face. |
| Cut the walnut riser, floor, profiles, foot discs and neck collar | Ponoko | Pololu has no walnut. Laser edges are the finish: no sanding, stain or paint by anyone. Nest the foot discs and collar halves in the riser-frame drop-outs. |
| Pack sheets + glue bag + QR assembly card | Fabricator | Pack the checker panel face-to-face with card. |
| Hardware: 20 ml wood glue, 4 felt pads | Hardware supplier | Catalog items; the fabricator can stock them. No screws, dowels or brass. |
| Personalised plate text | Andrew -> fabricator | Edit PLATE_TEXT at the top of `kit_chess_king.py`, run `python run_kits.py chess-king`, send the one changed SVG (name_plate). Only per-order touch; remove it with an order form that writes the text and runs the generator. |
| Gluing the board/riser stack and collars | Customer | About 45 min plus clamp time; everything self-aligns on the four tenons. |
| First article / test cut | Andrew (once) | Check the 6.55 mm cross-lap and tenon slots on real 6.4 mm walnut ply, the collar bands (6.15 mm for birch 6 / 3.35 mm) and the print registration of the checker panel. Afterwards no hands-on step remains. |
"""


@product
def chess_king():
    spec = PIECE_PROFILES["king"]()
    piece, top_h = piece_parts(spec)
    parts = piece + foot_parts() + base_parts()
    total_h = Z_PIECE + top_h
    pieces = sum(p.qty for p in parts)
    summary = (f"Chess king trophy, {RISER:.0f} x {RISER:.0f} mm footprint, {total_h:.0f} mm tall. Two cross-lapped "
               f"walnut king profiles ({top_h:.0f} mm, cross finial) with split birch/walnut collars on a 3-disc "
               f"foot, standing on a layered checkerboard base: a flush 8 x 8 checker panel (birch, UV-printed "
               f"walnut-brown squares) on a walnut floor (160 mm field of 20 mm squares in a {BOARD:.0f} mm walnut "
               f"border), birch accent line and a 4-layer walnut riser with a birch plate "
               f"engraved {PLATE_TEXT}. {len(parts)} distinct parts, {pieces} pieces.")
    return Product(
        "chess-king", "Chess King Trophy (Scholastic Chess)", 115, "award", summary, parts,
        camera="front_3q", priority=1,
        hardware=[
            "Wood glue (Titebond II), about 20 ml, for the base layers, foot stack and collars",
            "4 x 10 mm self-adhesive felt pads under the base",
        ],
        assembly=[
            "Riser: glue riser_bottom, the two hollow riser_frame layers and riser_top (slots up) into a block. "
            "Line up the edges; weight it flat for 30 min.",
            "Board: glue board_accent (birch, slightly smaller) centred on the riser top, then the walnut "
            "board_floor, then the printed board_checker panel on top. Line up the four tenon slots in all layers by "
            "pushing a scrap strip through them while the glue sets. Keep the full dark square at the "
            "front-left corner (as on a real board).",
            "Glue the engraved name plate centred on the front of the riser.",
            "Piece: stand profile B (slot at the TOP) upright. Lower profile A (slot at the BOTTOM, with the "
            "cross) onto it so the two slots interlock and the bottoms are flush. It should be a snug push fit.",
            "Push the cross-lapped piece's four tenons through foot_upper, foot_middle and foot_lower "
            "(small to large, so the foot steps out at the bottom). Glue between the discs.",
            "Collars: each collar is two identical halves. Slide one half in from each side into the narrow band "
            "in profile A until its straight edge touches profile B, and glue. Order, bottom to top: birch "
            "collar_base (thin), birch collar_waist (thick) with walnut collar_neck on top of it, then the birch "
            "crown_cap on top of the crown, under the cross.",
            "Put a little glue in the tenon slots of the board and push the king's tenons home so the foot sits "
            "flat on the board. Stick the 4 felt pads under the base.",
        ],
        sample_text=f"Plate: {PLATE_TEXT}",
        personalization="Front plate: event / board / year, one line up to ~40 characters.",
        process_notes=(
            "AUDIT FIX 2026-10-29 (audit 2 #39): the board was a maple lattice over walnut that read as loose "
            "raised tiles; it is now ONE flush birch 3 mm panel UV-printed with the 8 x 8 checker (walnut-brown dark "
            "squares, birch-tone light squares; one fixed layout, $50 setup once), on the walnut floor. The king is "
            "15 % bigger (KING_SCALE) and the foot discs grow with it. Maple -> birch everywhere (collars, accent, "
            "plate, foot_middle). Vendor split: Pololu cuts and UV-prints the birch parts (birch + UV print are "
            "Pololu stock); Ponoko cuts the walnut 6.4 / 3.2 parts (Pololu has no walnut). No acrylic, no paint, "
            "stain or solvent work. Price $115 is a retail guess. "
            "Every part fits the 305 x 508 mm sheet (largest: riser layers 196 x 196 mm; profiles about 104 x "
            "290 mm). Sheets: walnut 6.4 x 3, walnut 3.2 x 1, birch 3 x 1 (checker panel + accent + plate + "
            "collar_base), birch 6 offcut (foot_middle, collar_waist, crown_cap).\n\n"
            "Piece construction: two cross-lapped walnut silhouettes (6.55 mm slots for 6.4 mm walnut ply) read as a "
            "turned piece from every angle; collars are split into 2 halves that slide into bands of the "
            "silhouette, so no part has to thread over the crown. The silhouette is in king_profile(); a queen "
            "or knight is a new function returning the same dict, registered in PIECE_PROFILES.\n\n"
            "Engraving is on the top face of one part only (the plate). Font: Georgia (geom.py 'serif').\n\n"
            "Differences from the concept: the checker is UV-printed (flush) rather than wood inlay; the plate is glued on the riser front rather than set between walnut end caps; "
            "the profiles are plain walnut (the concept shows some faces in maple tone, which is just the light). "
            "Test cut first (see touch points).\n" + FULFILMENT),
    )
