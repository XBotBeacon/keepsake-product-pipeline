"""Advanced flat-pack kit (B2B): gym / CrossFit PR (personal record) wall board.

Concept: 09_Ideabook/concepts/round7/62-pr-board.png (round7/PROMPT.md concept 62).

A walnut wall board with a layered barbell-and-plates header, an engraved maple title banner and
columns (BACK SQUAT / DEADLIFT / CLEAN by default) of slot-in engraved maple record plates. The gym
swaps plates as records fall: plates are the recurring add-on (see the CLI at the bottom).

The board is 607 mm wide, wider than one 305 x 508 mm sheet, so it is built in LAPPED SECTIONS
(front-view coordinates, x = 0 on the centre line):

  board       walnut 6.4, 3 sections with the seams down the middle of the two gaps between the
              columns (x = +-95.5). Every section is <= 208 x 360 mm.
  rear rails  walnut 3.2, two 480 mm rails glued across the back, bridging both seams (hidden
              splice plates). The two brass mounting screws go through the board and the rails.
  front laps  the banner backer, the barbell bar and the banner all cross both seams on the front,
              so each seam is lapped front and back.

Columns: each column is a channel. A walnut 3.2 U-shaped spacer (two side strips + a bottom stop)
is glued to the board, and two walnut 3.2 cap strips glued on the spacer overhang the channel by
6 mm each side. The plates (maple 3.2, 150 x 40 mm) and thin walnut separator bars stack inside
the channel from the bottom stop up; the column title plate is the top of the stack and is locked
by two brass escutcheon pins into the board. To swap a record: pull the two title pins, slide the
title and the plates up out of the open channel top, replace the plate, slide them back, re-pin.

Header: per side a walnut 6.4 silhouette (all plates + collar + sleeve, 4 mm reveal) carries maple
3.2 plates of falling height, the big plate shown as a disc in perspective (elliptical face with a
walnut centre), a collar and a bar sleeve. A maple bar runs between the two stacks above an
engraved maple banner on a walnut backer.

Record plates are separate small part files (plate_<name>_<weight>, plate_blank). Make new ones with
    python kit_pr_board.py "JAMES" 335 ["SOFIA" 245 ...]
which writes 06_Production_Files/pr-board/addon_record_plates/pr-board__plate_<name>_<weight>.svg/.dxf.

World axes: X right, -Y toward the viewer (front), Z up, mm. Wall plane at y = 0.
"""
import os
import re
import sys

from shapely import affinity
from shapely.ops import unary_union

import geom as G
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "pr-board"
tW6, tW3, tM3 = T("walnut_6"), T("walnut_3"), T("maple_3")

# ------------------------------------------------------------------ parameters (customer text)
HEADER_TEXT = "IRON DESERT GYM — RECORD BOARD"
COLUMN_TITLES = ["BACK SQUAT", "DEADLIFT", "CLEAN"]
RECORDS = [                                   # one list per column, top plate first
    [("JAMES", "315"), ("SOFIA", "225"), ("M. NGUYEN", "275")],
    [("JAMES", "405"), ("SOFIA", "315"), ("M. NGUYEN", "365")],
    [("JAMES", "225"), ("SOFIA", "155"), ("M. NGUYEN", "185")],
]
ROWS = 3                                      # plate slots per column
FONT = "sans"                                 # geom.FONTS key (bahnschrift: DIN-like gym lettering)

# ------------------------------------------------------------------ key dimensions (mm)
PLATE_W, PLATE_H = 150.0, 40.0                # record plate
PLATE_R = 2.0
CLEAR = 1.0                                   # total side play of a plate in its channel
CH_W = PLATE_W + CLEAR                        # channel width (151)
SPACER_W = 12.0                               # side strip of the U spacer
CAP_LAP = 6.0                                 # cap overhang over the channel
CAP_W = SPACER_W + CAP_LAP                    # 18: cap flush with the spacer's outer edge
STOP_H = 12.0                                 # bottom stop of the U spacer
SEP_H = 8.0                                   # walnut separator bar between plates
TITLE_H = 38.0                                # column title plate (same width as a record plate)
COL_W = CH_W + 2 * SPACER_W                   # 175 outer column width
COL_GAP = 16.0
BORDER_X = 25.0
COL_Z0 = 20.0                                 # bottom of the U spacer
STACK_H = ROWS * (PLATE_H + SEP_H) + TITLE_H  # plates + separators + title
COL_TOP = COL_Z0 + STOP_H + STACK_H           # 214
H_BOARD = 360.0
BOARD_R = 8.0

PIN_HOLE_PLATE = 0.8                          # 1.6 mm clearance hole (pin passes through)
PIN_HOLE_GRIP = 0.55                          # 1.1 mm grip hole (pin holds here)
TITLE_PIN_IN = 12.0                           # title pin centre from the channel edge
SCREW_R = 2.25                                # 4.5 mm clearance hole for a #8 screw
SCREWS = [(0.0, 340.0), (0.0, 10.0)]          # brass mounting screws (concept: top + bottom centre)

# header (right-hand side, mirrored for the left)
Z_BAR = 316.0
BAR_H = 14.0
DISC_C, DISC_RX, DISC_RY = 212.0, 20.0, 92.0  # big plate's elliptical face
DISC_HOLE_RX, DISC_HOLE_RY = 11.0, 76.0
HEAD_PLATES = [(244.0, 266.0, 150.0), (270.0, 288.0, 120.0), (292.0, 306.0, 92.0)]   # x0, x1, height
COLLAR = (310.0, 320.0, 40.0)
SLEEVE = (320.0, 346.0, 18.0)
REVEAL = 4.0
BANNER_W, BANNER_H, BANNER_Z = 360.0, 44.0, 252.0
BACKER_PAD = 4.0

# depth stack (y_back of each layer; thickness goes toward -Y)
Y_RAIL = 0.0
Y_BOARD = Y_RAIL - tW3           # -3.2
Y_FACE = Y_BOARD - tW6           # -9.6   front of the board
Y_L1 = Y_FACE - tW3              # -12.8  front of spacers / record plates
Y_L2 = Y_L1 - tW3                # -16.0  front of caps
Y_HEAD = Y_FACE - tW6            # -16.0  front of header silhouettes / banner backer
Y_HEAD2 = Y_HEAD - tM3           # -19.2  front of header maple

SHEET = (305.0, 508.0)


# ------------------------------------------------------------------ layout helpers
def n_cols():
    return len(COLUMN_TITLES)


def board_w():
    n = n_cols()
    return n * COL_W + (n - 1) * COL_GAP + 2 * BORDER_X


def col_x(c):
    """x of the left outer edge of column c."""
    n = n_cols()
    grid = n * COL_W + (n - 1) * COL_GAP
    return -grid / 2 + c * (COL_W + COL_GAP)


def seams():
    """Board seams: centre of each gap between columns."""
    return [col_x(c) + COL_W + COL_GAP / 2 for c in range(n_cols() - 1)]


def ch_x(c):
    """x of the left edge of column c's channel."""
    return col_x(c) + SPACER_W


def slot_z(r):
    """z bottom of record plate row r (0 = top row)."""
    return COL_Z0 + STOP_H + (ROWS - 1 - r) * (PLATE_H + SEP_H)


def sep_z(r):
    """z bottom of the separator above row r."""
    return slot_z(r) + PLATE_H


def title_z():
    return COL_Z0 + STOP_H + ROWS * (PLATE_H + SEP_H)


def title_pins(c):
    zc = title_z() + TITLE_H / 2
    return [(ch_x(c) + TITLE_PIN_IN, zc), (ch_x(c) + CH_W - TITLE_PIN_IN, zc)]


def cap_pins(c):
    """Decorative brass pins on the caps, level with each record plate (as in the concept)."""
    out = []
    for r in range(ROWS):
        zc = slot_z(r) + PLATE_H / 2
        out += [(ch_x(c) + CAP_LAP - CAP_W / 2, zc), (ch_x(c) + CH_W - CAP_LAP + CAP_W / 2, zc)]
    return out


def clip_x(g, x0, x1):
    return g.intersection(G.rect(x1 - x0, 2000, x0, -500))


def mirror(g):
    return affinity.scale(g, -1, 1, origin=(0, 0))


def holes(pts, r):
    return unary_union([G.circle(x, z, r, 20) for x, z in pts])


# ------------------------------------------------------------------ record plates
def safe(s):
    return re.sub(r"[^a-z0-9]+", "_", str(s).lower()).strip("_")


def plate_part_name(name, weight):
    return f"plate_{safe(name)}_{safe(weight)}"


def record_plate(name=None, weight=None):
    """One slot-in record plate in its own coordinates: (outline, engraving). Blank if name is None.
    About 6.5 mm at each end sits under the cap strips, so the art stays inside x = 10 .. 140."""
    shape = G.rrect(PLATE_W, PLATE_H, PLATE_R)
    if not name:
        return shape, None
    div_x = 102.0
    name_g = G.text(str(name).upper(), FONT, 9.5, 14.0, PLATE_H / 2 - 4.75, "left", 0.4, max_w=div_x - 14.0 - 6.0)
    wt_g = G.text(str(weight).upper(), FONT, 12.0, (div_x + PLATE_W - 9.0) / 2, PLATE_H / 2 - 6.0, "center", 0.5,
                  max_w=PLATE_W - 9.0 - div_x - 8.0)
    divider = G.rect(1.0, PLATE_H - 14.0, div_x - 0.5, 7.0)
    return shape, unary_union([name_g, wt_g, divider])


def title_plate(title):
    pins = [(TITLE_PIN_IN - CLEAR / 2, TITLE_H / 2), (PLATE_W - TITLE_PIN_IN + CLEAR / 2, TITLE_H / 2)]
    shape = G.rrect(PLATE_W, TITLE_H, PLATE_R).difference(holes(pins, PIN_HOLE_PLATE))
    eng = G.text(title.upper(), FONT, 12.5, PLATE_W / 2, TITLE_H / 2 - 6.25, "center", 0.6, max_w=PLATE_W - 2 * 22.0)
    return shape, eng


# ------------------------------------------------------------------ header geometry (right side)
def head_pieces_right():
    """Maple header pieces of the right-hand stack: [(name, geom, engrave)]."""
    zc = Z_BAR
    big_top = DISC_RY
    big = unary_union([G.ellipse(DISC_C, zc, DISC_RX, DISC_RY, 96),
                       G.rect(240.0 - DISC_C, 2 * big_top, DISC_C, zc - big_top)])
    big = unary_union([big, G.rrect(14.0, 2 * big_top, 6.0, 226.0, zc - big_top)])
    big = big.difference(G.ellipse(DISC_C, zc, DISC_HOLE_RX, DISC_HOLE_RY, 96))
    rim_line = G.ellipse(DISC_C, zc, DISC_RX - 2.5, DISC_RY - 2.5, 96).difference(
        G.ellipse(DISC_C, zc, DISC_RX - 3.7, DISC_RY - 3.7, 96))
    rim_line = rim_line.intersection(G.rect(40, 400, DISC_C, 0))      # right half: face/rim edge
    out = [("head_plate_big", big, rim_line)]
    for i, (x0, x1, h) in enumerate(HEAD_PLATES):
        out.append((f"head_plate_{i + 2}", G.rrect(x1 - x0, h, 4.0, x0, zc - h / 2), None))
    x0, x1, h = COLLAR
    out.append(("head_collar", G.rrect(x1 - x0, h, 2.0, x0, zc - h / 2), None))
    x0, x1, h = SLEEVE
    out.append(("head_sleeve", G.rrect(x1 - x0, h, 3.0, x0, zc - h / 2), None))
    return out


def head_base_right():
    allp = unary_union([g for _, g, _ in head_pieces_right()] + [G.ellipse(DISC_C, Z_BAR, DISC_RX, DISC_RY, 96)])
    return allp.buffer(REVEAL, 16).buffer(0)


# ------------------------------------------------------------------ product
FULFILMENT = """
## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave all parts: walnut 6.4 (board sections + header silhouettes + banner backer), walnut 3.2 (rails, spacers, caps, separators), maple 3.2 (header, bar, banner, titles, record plates). Parts left in the sheet on micro-tabs | Fabricator (Pololu) | Send the `.svg` files. Every part fits 305 x 508 mm (largest: board sections 208 x 360 mm, rails 480 x 40 mm). Ask for transfer-tape masking on the engraved maple so it comes off clean (no sanding by us). No stain or paint: the walnut / maple contrast is the stock itself. |
| Pack the sheets, hardware bag and QR assembly card | Fabricator | Flat box about 500 x 380 x 70 mm (no part is longer than 480 mm). |
| Hardware bag: 2 x #8 x 1-1/2 in brass round-head wood screws + 2 drywall anchors, 30 x #18 x 3/8 in brass escutcheon pins, 30 ml wood glue | Hardware supplier (standard catalog items) | Stocked by the fabricator or drop-shipped as a pre-packed bag. |
| Record plates for the order (names / weights) | Andrew -> fabricator | Edit RECORDS / COLUMN_TITLES / HEADER_TEXT and run `python run_kits.py pr-board`, or run `python kit_pr_board.py "NAME" WEIGHT ...` per plate, then email the `.svg` files. Idea to remove it: a B2B order form (or a shared sheet the gym fills in) that calls `write_addon_plate()` and emails the plate files to the fabricator automatically. |
| Recurring add-on plates (each new PR) | Andrew -> fabricator -> gym by mail | Same command; batch a week's plates from all gyms onto one maple sheet. Ships flat in an envelope. A subscription ("up to N plates a month") fits B2B well. |
| Assembly (glue the board sections, header and columns, load plates, hang) | Customer (gym) | About 2 hours plus glue time. Optional finish: a wipe of Danish oil by the customer. |
| First article / test cut | Andrew (once) | Check the slide fit of the plates in the 151 mm channels, the pin grip in the 1.1 mm holes, and the seam fit. Afterwards only the per-order plate files need Andrew. |
"""


@product
def pr_board():
    W = board_w()
    X0 = -W / 2
    up = lambda y_back: Pose((0.0, y_back, 0.0), (90, 0, 0))
    parts, comps = [], []

    # ---- board: 3 walnut 6.4 sections, seams in the gaps between the columns
    grip = holes([p for c in range(n_cols()) for p in title_pins(c) + cap_pins(c)], PIN_HOLE_GRIP)
    board = G.rrect(W, H_BOARD, BOARD_R, X0, 0).difference(grip).difference(holes(SCREWS, SCREW_R))
    cuts = [X0] + seams() + [-X0]
    names = ["board_left", "board_middle", "board_right"] if n_cols() == 3 else \
        [f"board_section_{i + 1}" for i in range(len(cuts) - 1)]
    for i, nm in enumerate(names):
        parts.append(Part(nm, "walnut_6", clip_x(board, cuts[i], cuts[i + 1]), poses=[up(Y_BOARD)],
                          note=f"Board section {i + 1} of {len(names)} (seams run down the gaps between the columns)."))

    # ---- rear splice rails (walnut 3.2)
    rails = [("rail_top", 316.0, 40.0), ("rail_bottom", 2.0, 36.0)]
    for nm, z, h in rails:
        g = G.rect(480.0, h, -240.0, z).difference(holes(SCREWS, SCREW_R))
        parts.append(Part(nm, "walnut_3", g, poses=[up(Y_RAIL)],
                          note="Rear splice rail glued across both board seams; the mounting screw passes through it."))

    # ---- columns
    spacer_local = unary_union([G.rect(SPACER_W, STOP_H + STACK_H, 0, 0),
                                G.rect(SPACER_W, STOP_H + STACK_H, COL_W - SPACER_W, 0),
                                G.rect(COL_W, STOP_H, 0, 0)])
    cap_local = G.rect(CAP_W, STACK_H, 0, 0)
    sp_poses, capL, capR, sep_poses, blank_poses = [], [], [], [], []
    for c in range(n_cols()):
        x = col_x(c)
        sp_poses.append(Pose((x, Y_FACE, COL_Z0), (90, 0, 0)))
        capL.append(Pose((ch_x(c) - CAP_W + CAP_LAP, Y_L1, COL_Z0 + STOP_H), (90, 0, 0)))
        capR.append(Pose((ch_x(c) + CH_W - CAP_LAP, Y_L1, COL_Z0 + STOP_H), (90, 0, 0)))
        for r in range(ROWS):
            sep_poses.append(Pose((ch_x(c) + CLEAR / 2, Y_FACE, sep_z(r)), (90, 0, 0)))
    # spacer has the grip holes for the decorative cap pins (pins pass the cap, hold in spacer + board)
    pin_off = CAP_LAP - CAP_W / 2                      # pin x relative to the channel edge (-3: outward)
    pz = [slot_z(r) + PLATE_H / 2 - COL_Z0 for r in range(ROWS)]
    sp_grip = holes([(SPACER_W + pin_off, z) for z in pz] + [(COL_W - SPACER_W - pin_off, z) for z in pz],
                    PIN_HOLE_GRIP)
    parts.append(Part("column_spacer_u", "walnut_3", spacer_local.difference(sp_grip), poses=sp_poses,
                      note="U-shaped channel spacer (2 side strips + bottom stop), one per column, glued to the board."))
    cap_holes = holes([(CAP_W / 2, z - STOP_H) for z in pz], PIN_HOLE_PLATE)
    parts.append(Part("column_cap", "walnut_3", cap_local.difference(cap_holes), poses=capL + capR,
                      note="Cap strip glued on each spacer side strip, overhanging the channel by 6 mm (2 per column)."))
    parts.append(Part("separator_bar", "walnut_3", G.rect(PLATE_W, SEP_H), poses=sep_poses,
                      note="Loose walnut spacer bar that slides in the channel above each record plate."))

    # title plates (one part per title: engraved text differs)
    for c, title in enumerate(COLUMN_TITLES):
        shp, eng = title_plate(title)
        parts.append(Part(f"title_{safe(title)}", "maple_3", shp, engrave=eng,
                          poses=[Pose((ch_x(c) + CLEAR / 2, Y_FACE, title_z()), (90, 0, 0))],
                          note=f"Column title {title}: top of the column stack, locked by 2 brass pins."))

    # record plates
    used = {}
    for c in range(n_cols()):
        recs = RECORDS[c] if c < len(RECORDS) else []
        for r in range(ROWS):
            pose = Pose((ch_x(c) + CLEAR / 2, Y_FACE, slot_z(r)), (90, 0, 0))
            if r < len(recs):
                nm, wt = recs[r]
                key = plate_part_name(nm, wt)
                if key in used:
                    used[key].poses.append(pose)
                    continue
                shp, eng = record_plate(nm, wt)
                used[key] = Part(key, "maple_3", shp, engrave=eng, poses=[pose],
                                 note=f"Record plate {nm} {wt} (column {COLUMN_TITLES[c]}). Add-on file: "
                                      "re-order with kit_pr_board.py.")
                parts.append(used[key])
            else:
                blank_poses.append(pose)
    if blank_poses:
        parts.append(Part("plate_blank", "maple_3", record_plate()[0], poses=blank_poses,
                          note="Blank plate filling an empty slot until a record plate replaces it."))

    # ---- header
    base_r = head_base_right()
    parts.append(Part("head_base_right", "walnut_6", base_r, poses=[up(Y_FACE)],
                      note="Walnut silhouette under the right plate stack (4 mm dark reveal)."))
    parts.append(Part("head_base_left", "walnut_6", mirror(base_r), poses=[up(Y_FACE)],
                      note="Walnut silhouette under the left plate stack."))
    for nm, g, eng in head_pieces_right():
        if eng is not None:      # asymmetric engraving: separate left and right parts
            parts.append(Part(nm + "_right", "maple_3", g, engrave=eng, poses=[up(Y_HEAD)],
                              note="Big plate drawn as a disc in perspective; walnut shows through its centre."))
            parts.append(Part(nm + "_left", "maple_3", mirror(g), engrave=mirror(eng), poses=[up(Y_HEAD)],
                              note="Big plate, left stack (mirror image of the right one)."))
        else:                    # symmetric piece: same file, qty 2
            b = g.bounds
            gl = affinity.translate(g, -b[0], 0)
            parts.append(Part(nm, "maple_3", gl,
                              poses=[Pose((b[0], Y_HEAD, 0.0), (90, 0, 0)), Pose((-b[2], Y_HEAD, 0.0), (90, 0, 0))],
                              note="Header piece, one per stack (2 needed)."))
    bar_x = base_r.bounds[0]
    parts.append(Part("barbell_bar", "maple_3", G.rrect(2 * bar_x, BAR_H, 2.0, -bar_x, Z_BAR - BAR_H / 2),
                      poses=[up(Y_FACE)],
                      note="Bar between the two stacks, glued on the board; it laps both board seams."))
    backer = G.rrect(BANNER_W + 2 * BACKER_PAD, BANNER_H + 2 * BACKER_PAD, 4.0,
                     -BANNER_W / 2 - BACKER_PAD, BANNER_Z - BACKER_PAD)
    parts.append(Part("banner_backer", "walnut_6", backer, poses=[up(Y_FACE)],
                      note="Walnut backer under the banner (4 mm reveal); laps both board seams."))
    ban = G.rrect(BANNER_W, BANNER_H, 3.0, -BANNER_W / 2, BANNER_Z)
    ban_eng = unary_union([
        G.text(HEADER_TEXT.upper(), FONT, 15.0, 0.0, BANNER_Z + BANNER_H / 2 - 7.5, "center", 0.6, max_w=BANNER_W - 28),
        G.border_line(BANNER_W, BANNER_H, 4.0, 0.8, -BANNER_W / 2, BANNER_Z, 2.0),
    ])
    parts.append(Part("banner", "maple_3", ban, engrave=ban_eng, poses=[up(Y_HEAD)],
                      note="Engraved title banner, glued centred on its backer."))

    # ---- sheet-limit check (the exporter does not check it)
    for p in parts:
        b = p.shape.bounds
        w, h = sorted((b[2] - b[0], b[3] - b[1]))
        if w > SHEET[0] or h > SHEET[1]:
            raise ValueError(f"{p.name} is {w:.0f} x {h:.0f} mm, over the {SHEET[0]:.0f} x {SHEET[1]:.0f} mm sheet")

    # ---- bought-in hardware (3D)
    all_title = [p for c in range(n_cols()) for p in title_pins(c)]
    all_cap = [p for c in range(n_cols()) for p in cap_pins(c)]
    comps += [
        Component("brass_pin_title", "cyl", (1.8, 1.2), "brass",
                  [Pose((x, Y_L1, z), (90, 0, 0)) for x, z in all_title]),
        Component("brass_pin_cap", "cyl", (1.8, 1.2), "brass",
                  [Pose((x, Y_L2, z), (90, 0, 0)) for x, z in all_cap]),
        Component("brass_screw_head", "cyl", (4.8, 2.6), "brass",
                  [Pose((x, Y_FACE, z), (90, 0, 0)) for x, z in SCREWS]),
    ]

    head_top = Z_BAR + base_r.bounds[3] - Z_BAR
    total_w = 2 * base_r.bounds[2]
    depth = -Y_HEAD2
    n_pieces = sum(p.qty for p in parts)
    n_plates = sum(min(len(RECORDS[c]) if c < len(RECORDS) else 0, ROWS) for c in range(n_cols()))
    summary = (f"Wall-hung gym PR / record board, {total_w:.0f} W x {head_top:.0f} H x {depth:.0f} mm deep "
               f"({total_w / 25.4:.1f} x {head_top / 25.4:.1f} x {depth / 25.4:.1f} in); board {W:.0f} x "
               f"{H_BOARD:.0f} mm in 3 lapped walnut sections. Layered walnut/maple barbell-and-plates header over an "
               f"engraved banner ({HEADER_TEXT}), and {n_cols()} columns ({' / '.join(COLUMN_TITLES)}) of "
               f"{ROWS} slot-in engraved maple record plates {PLATE_W:.0f} x {PLATE_H:.0f} mm each ({n_plates} "
               f"engraved), swappable as records change. Two brass screws hang it. {n_pieces} laser pieces.")
    return Product(
        SLUG, "Gym PR Record Board", 289, "award", summary, parts,
        components=comps, camera="wall", stand="wall", priority=1,
        hardware=[
            "2 x #8 x 1-1/2 in brass (or brass-plated) round-head wood screws + 2 drywall anchors (mount through the "
            "board, top and bottom centre)",
            f"30 x #18 x 3/8 in brass escutcheon pins (1.2 mm shank, ~3.5 mm head): {len(all_title)} lock the column "
            f"titles, {len(all_cap)} decorate the caps, rest spare",
            "Wood glue (Titebond II), about 30 ml",
            "Painter's tape (holds the board seams closed during the glue-up)",
            "RECURRING ADD-ON: engraved maple record plate (file plate_<name>_<weight>), see Process notes",
        ],
        assembly=[
            "Peel any masking from the maple. Lay out: 3 board sections, 2 rails, 3 U spacers, 6 caps, 9 walnut "
            "separator bars, the header pieces, banner, bar, 3 column titles and the record plates.",
            "Board: lay board_left, board_middle and board_right FACE DOWN on a flat table, push the two seams tight "
            "and tape them. Glue rail_top and rail_bottom across the back, centred left to right, lining up their "
            "screw holes with the board's screw holes (top and bottom centre). Weight flat for 1 hour.",
            "Turn the board face up. Glue the banner_backer centred under the top screw hole, its bottom edge 248 mm "
            "above the board's bottom edge; it laps both seams. Glue the barbell_bar above it (centred, 309 mm up).",
            "Header stacks: glue head_base_right and head_base_left on the board so their inner ends just touch the "
            "bar ends (they overhang the board's top and sides). Glue the maple pieces on each silhouette with an even "
            "4 mm walnut reveal: the big plate (disc face toward the centre), plates 2, 3, 4, the collar and the "
            "sleeve, each 4 mm from the last. Glue the engraved banner centred on its backer.",
            "Columns: glue a U spacer for each column on the board, open end up, its bottom 20 mm above the board's "
            "bottom edge and 16 mm between columns (they sit centred on the board, columns 175 mm wide). Use a record "
            "plate as a gauge: it must slide freely between the side strips. Glue a cap on each side strip, flush "
            "with its outer edge so it overhangs the channel by 6 mm and the pin holes line up. Let the glue set.",
            "Press a brass pin through each cap hole into the spacer (decorative rivets beside each plate).",
            "Load each column from the top: slide in a record plate (engraving facing out), then a walnut separator "
            "bar, repeat for all 3 plates, then the column title plate. Push a brass pin through each title hole "
            "into the board to lock the stack.",
            "Hang: drill and anchor two holes 330 mm apart, one exactly above the other (use the board as a "
            "template). Screw the brass round-head screws through the top and bottom centre holes, snug, not tight.",
            "New record: pull the two title pins with a fingernail or thin blade, slide the title and the plates up "
            "out of the channel, swap the plate, slide them back and re-pin.",
        ],
        sample_text=f"{HEADER_TEXT}; columns {', '.join(COLUMN_TITLES)}; plates " + "; ".join(
            f"{t}: " + ", ".join(f"{n} {w}" for n, w in RECORDS[i]) for i, t in enumerate(COLUMN_TITLES)),
        personalization=("Header text (up to ~32 characters), column titles (list, up to ~12 characters each; "
                         "the board grows by 191 mm per extra column), record plates: name (up to ~12 characters) "
                         "+ weight (up to 4 characters), 3 per column."),
        process_notes=(
            "Price $289 is a guess at B2B retail for a 28 x 16 in gym wall board with 9 engraved plates; it needs a "
            "costing pass in costing.py / cost_model.xlsx. Materials: walnut ply 6.4 mm (board sections, header "
            "silhouettes, banner backer: about 4 sheets), walnut ply 3.2 mm (rails, spacers, caps, separators: about "
            "2 sheets), maple ply 3.2 mm (header pieces, bar, banner, titles, plates: about 2 sheets). Every part fits "
            "305 x 508 mm (checked in the module).\n\n"
            "SECTIONS: the board is 607 mm wide, so it is 3 walnut sections with the seams down the centre of the "
            "16 mm gaps between the columns (where the walnut shows anyway). Each seam is lapped at the back by the "
            "two 480 mm rear rails and at the front by the banner backer and the bar, which cross both seams. The "
            "seams stay visible as hairlines below the banner, in the column gaps; both edges come from the same cut "
            "line, so they close tight.\n\n"
            "SLOT-IN PLATES: each column is a channel (walnut U spacer + two caps overhanging 6 mm). Record plates "
            "(150 x 40 mm, maple 3.2 mm) and loose walnut separators stack in it; the engraved column title on top is "
            "locked by 2 brass pins. Plates have no holes, so a new plate is a plain rectangle with engraving.\n\n"
            "RECURRING ADD-ON: make a record plate with `python kit_pr_board.py \"<NAME>\" <WEIGHT>` in "
            "08_Tools/keepsake_gen (several name/weight pairs per call are fine); it writes "
            "addon_record_plates/pr-board__plate_<name>_<weight>.svg/.dxf in this folder. Suggested add-on price: "
            "about $12 per plate, or a monthly plate subscription for gyms.\n\n"
            "Concept differences: the concept's caps are short segments per plate with big brass knobs; here they are "
            "one continuous cap per side with #18 escutcheon pins (3.5 mm heads) as the rivets. The concept's column "
            "titles are wider than the columns; here they slide into the channel like the plates. All engraving is on "
            "the top face. Test cut first: the plate slide fit in the 151 mm channel and the pin grip in 1.1 mm holes.\n"
            + FULFILMENT),
    )


# ------------------------------------------------------------------ add-on plate CLI
def write_addon_plate(name, weight, out_dir=None):
    """Write one engraved record plate (DXF + SVG) for the recurring add-on. Returns the file base path."""
    from export import validate_dxf, write_dxf, write_svg
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    out_dir = out_dir or os.path.join(root, "06_Production_Files", SLUG, "addon_record_plates")
    os.makedirs(out_dir, exist_ok=True)
    shape, eng = record_plate(name, weight)
    base = os.path.join(out_dir, f"{SLUG}__{plate_part_name(name, weight)}")
    write_dxf(base + ".dxf", shape, eng, None, [])
    write_svg(base + ".svg", shape, eng, None, [], (PLATE_W, PLATE_H),
              title=f"PR board add-on record plate {str(name).upper()} {weight} - maple ply 3.2 mm - qty 1")
    issues, _ = validate_dxf(base + ".dxf")
    if issues:
        raise RuntimeError(f"{base}.dxf: {issues}")
    return base


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or len(args) % 2:
        print('usage: python kit_pr_board.py "<NAME>" <WEIGHT> ["<NAME 2>" <WEIGHT 2> ...]')
        sys.exit(2)
    for nm, wt in zip(args[::2], args[1::2]):
        print("wrote", write_addon_plate(nm, wt) + ".svg/.dxf")
