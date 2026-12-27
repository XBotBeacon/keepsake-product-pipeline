"""Niche kit (2026-12-24, MODEL_QUEUE row 30, cologne and men's fragrance collectors): two-tier cologne organiser.

Concept: 09_Ideabook/image_queue/out/concept/cologne-valet-organizer/main.png (+ in-use.png), backlog rows
cn-cologne-valet-organizer-main / -inuse: "a low walnut tray with a raised birch rear step, round and square
cutouts that hold cologne bottles upright, the front edge engraved in bold capitals", "JAMES  EST. 1990",
about 280 x 140 x 70 mm. The concept shows 6 bottles: back row round / square / round in the birch step, front row
square / round / square in the walnut tray's deck.

Distinct from perfume-tier-stand (open three-step riser, bottles stand on flat treads, no tray, no cut-outs): this
is a walled walnut tray with a cut-out deck, plus a closed birch box step with cut-out pockets.

Build (functional bar, all 3 mm stock, butt-glued and self-locating, no slots on any show face):
  floor        birch 3, inside the walnut walls, on the desk.
  front        walnut 3.2 wall, engraved "JAMES  EST. 1990" (Outfit Bold, bold capitals as the concept).
  side x2      walnut 3.2 walls, between the front wall and the back panel.
  back         birch 3 panel, full width and full height (tray back + step back).
  deck         walnut 3.2, three cut-outs (square / round / square), on 2 ribs; bottles drop into 21 mm pockets
               and stand on the floor.
  rib x2       birch 3 under the deck, standing on the floor between the cut-outs.
  step_front   birch 3, the step's front face (stands on the floor; its lower part is hidden under the deck).
  step_end x2  birch 3, the step's ends (inside the walnut walls; shows above the rim, set in as the concept).
  step_shelf   birch 3 solid pocket floor under the step top.
  step_top     birch 3, three cut-outs (round / square / round); glued on the shelf = 3 mm pockets and a 6 mm
               two-ply laminated top edge.
World: X right, -Y toward the viewer, Z up, mm, centred on x = 0, front at y = -D/2, bottom at z = 0.
"""
import os as _os

from shapely.ops import unary_union

import geom as G
from builders import T, flat, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "cologne-valet-organizer"

# OUTPUT PATHS guard (kit_brief_1224): run_kits writes this kit's files only into these two folders
ROOT = r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"
_KROOT = _os.path.normcase(_os.path.abspath(ROOT))
for _out_dir in (_os.path.join(ROOT, "06_Production_Files", SLUG), _os.path.join(ROOT, "05_3D_Models", SLUG)):
    assert _os.path.normcase(_os.path.abspath(_out_dir)).startswith(_KROOT + _os.sep), \
        f"OUTPUT OUTSIDE KEEPSAKE ROOT: {_out_dir}"

# ------------------------------------------------------------------ personalisation
NAME, YEAR = "JAMES", "1990"
G.FONTS.setdefault("clean_heavy", _os.path.join(G.LOCAL_FONT_DIR, "Outfit-Bold.ttf"))   # bundled OFL font
FONT = "clean_heavy"
CAP = 16.0
CAP_MIN = 9.5
TRACK = 0.8
GAP = "  "                       # the concept's double space between the name and EST.

# ------------------------------------------------------------------ sizes (mm)
W, D, H = 280.0, 140.0, 70.0     # outer width, depth, height (step top)
HR = 32.0                        # walnut rim height
DECK_TOP = 24.0                  # deck top surface (8 mm below the rim)
R_DEPTH = 70.0                   # step depth, front face to the back panel's outer face
CORNER_R = 2.0                   # softened outer corners on the walls (laser-cut radius on the visible ends)
W3, B3 = "walnut_3", "birch_3"
tw, tb = T(W3), T(B3)
XI = W / 2 - tw                  # inner face of the walnut side walls
Y_FRONT_IN = -D / 2 + tw         # inner face of the front wall
Y_BACK_IN = D / 2 - tb           # front face of the back panel
Y_STEP = D / 2 - R_DEPTH         # step front face
Z_TOP = H - 2 * tb               # underside of the shelf + top laminate
PITCH = 90.0
ROUND_D = 56.0                   # round cut-outs: bottles up to ~55 mm across
SQ_W, SQ_D, SQ_R = 66.0, 46.0, 6.0   # rectangular cut-outs: flacons up to ~65 x 45 mm
RIB_X = 45.0
HW_COST, BOX_COST = 0.85, 2.65   # ESTIMATES: glue sachet + 4 felt dots; 300 x 170 x 90 kraft kit box + card
EXTRAS = (HW_COST + BOX_COST, "wood-glue sachet, 4 felt dots, 300 x 170 x 90 kraft kit box + stiffener + "
                              "assembly card (bottles and watch not included)")
PRICE = 125.0


def _hole(kind, cx, cy):
    if kind == "round":
        return G.circle(cx, cy, ROUND_D / 2, res=96)
    return G.rrect(SQ_W, SQ_D, SQ_R, cx - SQ_W / 2, cy - SQ_D / 2)


FRONT_ROW = ("square", "round", "square")
BACK_ROW = ("round", "square", "round")


# ------------------------------------------------------------------ part shapes (each in its own 2D frame)
def front_shape():
    return G.rect(W, HR)                                    # u = x + W/2, v = z


def side_shape():
    return G.rect(Y_BACK_IN - (-D / 2 + tw), HR)          # u = y from the front wall's inner face


def back_shape():
    return G.rect(W, H)


def floor_shape():
    return G.rect(2 * XI, Y_BACK_IN - Y_FRONT_IN, -XI, Y_FRONT_IN)     # world xy


def deck_shape():
    d = Y_STEP - Y_FRONT_IN
    body = G.rect(2 * XI, d, -XI, Y_FRONT_IN)
    cy = Y_FRONT_IN + d / 2
    holes = unary_union([_hole(k, (i - 1) * PITCH, cy) for i, k in enumerate(FRONT_ROW)])
    return body.difference(holes)


def rib_shape():
    return G.rect(Y_STEP - Y_FRONT_IN, DECK_TOP - tw)           # u = y from the front wall, v = z (stands on the table)


def step_front_shape():
    return G.rect(2 * XI, Z_TOP)                             # stands on the table, under the shelf


def step_end_shape():
    return G.rect(Y_BACK_IN - (Y_STEP + tb), Z_TOP)         # between the step front and the back panel


def shelf_shape():
    return G.rect(2 * XI, Y_BACK_IN - Y_STEP, -XI, Y_STEP)


def top_shape():
    body = shelf_shape()
    cy = (Y_STEP + Y_BACK_IN) / 2
    holes = unary_union([_hole(k, (i - 1) * PITCH, cy) for i, k in enumerate(BACK_ROW)])
    return body.difference(holes)


def name_line(name=NAME, year=YEAR):
    return f"{name.upper()}{GAP}EST. {year}"


def name_art(name=NAME, year=YEAR, cap=CAP):
    """Engraving on the front wall (frame: u along the width, v up), centred, margins >= 8 mm."""
    s = name_line(name, year)
    max_w = W - 2 * 22.0
    txt = G.text(s, FONT, cap, 0, 0, "center", tracking=TRACK, max_w=max_w)
    return G.fit_block_center(txt, W / 2, HR / 2 + 0.3)


# ------------------------------------------------------------------ customer's own bottles (3D only)
def bottles():
    """(kind, cx, cy, z0, w, d, h, liquid, cap) generic unbranded bottles, sizes read off the concept."""
    fy = (Y_FRONT_IN + Y_STEP) / 2
    by = (Y_STEP + Y_BACK_IN) / 2
    zf, zb = 0.0, H - tb
    return [
        ("round", -PITCH, by, zb, 53, 53, 78, "straw", "gunmetal"),
        ("square", 0, by, zb, 64, 40, 70, "smoke", "black"),
        ("round", PITCH, by, zb, 53, 53, 76, "ice", "chrome"),
        ("square", -PITCH, fy, zf, 60, 42, 70, "amber", "black"),
        ("round", 0, fy, zf, 54, 54, 62, "navy", "chrome"),
        ("square", PITCH, fy, zf, 62, 42, 70, "clear", "black_round"),
    ]


def components():
    out = []
    for i, (kind, cx, cy, z0, w, d, h, liq, cap) in enumerate(bottles(), 1):
        tag = f"bottle{i}_{kind}_{liq}_{cap}_customers_own"
        if kind == "square":
            out.append(Component(tag + "_glass", "box", (w, d, h), "glass", [Pose((cx - w / 2, cy - d / 2, z0))]))
        else:
            out.append(Component(tag + "_glass", "cyl", (w / 2, h), "glass", [Pose((cx, cy, z0))]))
    return out


# ------------------------------------------------------------------ product
def build(name=NAME, year=YEAR):
    parts = [
        Part("front", W3, front_shape(), engrave=name_art(name, year), poses=[upright(-W / 2, -D / 2 + tw, 0)],
             note=f"Walnut front wall, engraved \"{name_line(name, year)}\" facing out."),
        Part("side", W3, side_shape(),
             poses=[Pose((-W / 2, Y_FRONT_IN, 0), (90, 0, 90)), Pose((XI, Y_FRONT_IN, 0), (90, 0, 90))],
             note="2 walnut side walls, between the front wall and the back panel."),
        Part("back", B3, back_shape(), poses=[upright(-W / 2, D / 2, 0)],
             note="Birch back panel, full width and height: the tray back and the step back."),
        Part("rib", B3, rib_shape(),
             poses=[Pose((x - tb / 2, Y_FRONT_IN, 0), (90, 0, 90)) for x in (-RIB_X, RIB_X)],
             note="2 birch ribs under the deck, between the cut-outs."),
        Part("deck", W3, deck_shape(), poses=[flat(0, 0, DECK_TOP - tw)],
             note="Walnut deck with 3 cut-outs (square / round / square); bottles stand on the floor below."),
        Part("step_front", B3, step_front_shape(), poses=[upright(-XI, Y_STEP + tb, 0)],
             note="Birch step front, stands on the floor behind the deck."),
        Part("step_end", B3, step_end_shape(),
             poses=[Pose((-XI, Y_STEP + tb, 0), (90, 0, 90)), Pose((XI - tb, Y_STEP + tb, 0), (90, 0, 90))],
             note="2 birch step ends, against the walnut side walls."),
        Part("step_shelf", B3, shelf_shape(), poses=[flat(0, 0, Z_TOP)],
             note="Solid birch shelf: the floor of the step's 3 pockets."),
        Part("step_top", B3, top_shape(), poses=[flat(0, 0, Z_TOP + tb)],
             note="Birch step top with 3 cut-outs (round / square / round), glued on the shelf."),
    ]
    summary = (f"Two-tier cologne organiser, {W:.0f} mm wide x {D:.0f} mm deep x {H:.0f} mm tall "
               f"({W / 25.4:.1f} x {D / 25.4:.1f} x {H / 25.4:.1f} in). A {HR:.0f} mm walnut tray with a cut-out "
               f"walnut deck (3 pockets) and a raised birch rear step (3 pockets): 6 bottles, round up to "
               f"{ROUND_D - 1:.0f} mm across or rectangular up to {SQ_W - 1:.0f} x {SQ_D - 1:.0f} mm. Front engraved "
               f"\"{name_line(name, year)}\" in {CAP:.0f} mm bold capitals. Bottles not included.")
    return Product(
        SLUG, "Personalised Cologne Organiser (Two-Tier)", PRICE, "home", summary, parts,
        components=components(), camera="front_3q", priority=1,
        hardware=[
            "Wood glue (PVA, e.g. Titebond II), 1 x 10 ml sachet",
            "4 x clear self-adhesive felt/bumper dots 10 mm (under the floor corners)",
            "Cologne bottles, watch: customer's own, NOT included (display props in the photos)",
        ],
        assembly=[
            "Lay out the parts. Walnut: the engraved front wall, 2 side walls, the deck with 3 cut-outs. Birch: "
            "the floor, the tall back panel, 2 small ribs, the step front, 2 step ends, the plain shelf and the "
            "step top with 3 cut-outs. Dry-fit everything first.",
            "Walls: lay the floor on the table. Glue the back panel against the floor's back edge (standing on the "
            "table), then the two walnut side walls against the floor's side edges and the back panel, then the "
            "engraved front wall across the floor's front edge and the side walls' front ends. Every wall stands "
            "on the table; check the corners are square and the top edges level.",
            "Step: glue the step front upright on the floor, 75 mm in from the inside of the front wall (the deck "
            "fits exactly between them), then the 2 step ends between the step front and the back panel, tight "
            "against the walnut side walls.",
            "Deck: glue the 2 ribs upright on the floor, 45 mm each side of the centre line, from the front wall "
            "back to the step front. Run glue along their top edges and lay the deck on them, between the walls "
            "and the step front: its top sits 8 mm below the rim.",
            "Top: glue the plain shelf on top of the step front and step ends, against the back panel, then glue "
            "the step top (with cut-outs) on the shelf, edges flush. Weigh it down with books for 1 hour (full "
            "strength after 24 hours). Stick the 4 felt dots under the floor corners.",
        ],
        sample_text=name_line(name, year),
        personalization="Name (up to 9 letters) and year on the front wall: \"NAME  EST. YEAR\" in bold capitals "
                        "(shrinks to fit, never below 9.5 mm).",
        process_notes=(
            "Price is set at Step 0 from the costing.py estimate (functional bar, niche band US$40-85, ceiling "
            "1.5x band top = $127). Vendor split: one vendor (Pololu) for walnut and birch so the kit ships once; "
            "if Pololu cannot source the walnut, the 4 walnut parts go to Ponoko (solid walnut 3.2 mm; largest "
            "part 280 x 72 mm, inside Ponoko's 295 x 508). Engraving: the front line only, same vendor. No stain, "
            "paint or oil: walnut and birch ship raw off the laser. Bottles and watch are display props, customer's "
            "own, not in the BOM. Butt-glued, self-locating parts (no slots or tabs on show faces); NEEDS A TEST "
            "CUT for the cut-out sizes against a few real 50-100 ml bottles.\n\n"
            "## Fulfilment / touch points\n\n"
            "| Step | Who |\n|---|---|\n"
            "| Cut + engrave 13 pieces, bag with the glue sachet, felt dots and assembly card, box | Pololu "
            "(hardware stocked at the fabricator in bulk) |\n"
            "| Personalisation: order CSV -> `python personalize.py --csv` writes the engraved front wall | "
            "automatic (personalize.py; failures go to NEEDS_REVIEW.csv) |\n"
            "| Gluing and assembly | Customer |\n\n"
            "Still needs Andrew's hands: none per order once the fabricator stocks the glue, dots and boxes."),
    )


@product
def cologne_valet_organizer():
    return build()
