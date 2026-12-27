"""Advanced flat-pack kit: "HALL OF FAME" wall frame with 12 slot-in maple name plates.

Concept: 09_Ideabook/concepts/round4/25-hall-of-fame.png (round4/PROMPT.md concept 25).

The frame is 606 mm wide, wider than one 305 x 508 mm sheet, so the board is built in SECTIONS
that lap over each other (all coordinates in the board's front view, x = 0 on the centre line):

  front face  walnut 6.4, 3 sections: left (-303..-137), middle (-137..137, carries the crest hump),
              right (137..303). Its two seams run down the centre of the 1st and 3rd vertical webs
              between the windows (each side of a seam keeps a 9 mm web).
  back panel  walnut 6.4, 2 halves split at x = 0, i.e. down the centre web. The back halves span
              the front seams and the front middle section spans the back seam: a staggered
              (half-lap) lamination, so no seam goes right through the board.
  rear rails  walnut 3.2, two 480 mm rails glued across the back, crossing all three seams
              (hidden splines / splice plates). The top rail carries the two keyhole hangers;
              the back panel has a screw-head pocket behind each keyhole.
  plates      maple 3.2, 107 x 48 mm, sit in the 6.4 mm deep window pockets on the back panel and are
              held by two brass escutcheon pins each (pins push through the plate into the back
              panel and pull out again with a fingernail), so a plate can be swapped any time.
  crest       walnut 6.4 base (stepped deco plate + 5-ray sunburst), maple 3.2 stepped trim, maple 3.2
              banner engraved HALL OF FAME, maple ray overlays, maple speed-line combs each side,
              walnut pilasters at both ends. Two laser-cut walnut locator keys register the crest base
              on the front face.

Name plates are separate small part files (plate_<name>_<year>, plate_blank). Make a new plate with
    python kit_hall_of_fame.py "TAYLOR BROOKS" 2027 ["NAME 2" YEAR2 ...]
which writes 06_Production_Files/hall-of-fame/addon_name_plates/hall-of-fame__plate_<name>_<year>.svg/.dxf.

World axes: X right, -Y toward the viewer (front), Z up, mm. Wall plane at y = 0.
"""
import os
import re
import sys

from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "hall-of-fame"
tW6, tW3, tM3 = T("walnut_6"), T("walnut_3"), T("maple_3")

# ------------------------------------------------------------------ key dimensions (mm)
COLS, ROWS = 4, 3
WIN_W, WIN_H, WIN_R = 119.0, 60.0, 8.0     # plate pocket (window in the front face)
WEB = 18.0                                  # web between windows
BORDER_X, BORDER_BOT = 38.0, 34.0
GRID_W = COLS * WIN_W + (COLS - 1) * WEB    # 530
W = GRID_W + 2 * BORDER_X                   # 606 overall board width
X0 = -W / 2
H0 = 340.0                                  # board top at the shoulders
HUMP_TOP, HUMP_HALF, COVE = 380.0, 137.0, 40.0   # centre hump (front middle section only)

PLATE_W, PLATE_H, PLATE_CORNER = 107.0, 48.0, 4.0
PIN_IN = 5.5                                # pin hole centre from the plate end
PIN_HOLE_PLATE = 0.8                        # 1.6 mm clearance hole in the plate
PIN_HOLE_PANEL = 0.55                       # 1.1 mm grip hole in the back panel / crest base
FONT_NAME = "serif_book_bold"

NAMES = [("AVERY LANE", "2022"), ("MORGAN REED", "2023"), ("CASEY BROOKS", "2024"),
         ("RILEY HART", "2025"), ("JORDAN VALE", "2026")]   # filled left to right, top row first

# depth stack (y_back of each layer; thickness goes toward -Y)
Y_RAIL = 0.0
Y_BACK = Y_RAIL - tW3            # -3.2
Y_FRONT = Y_BACK - tW6           # -9.6  (pocket floor = front of the back panel)
Y_FACE = Y_FRONT - tW6           # -16.0 (front of the board)
Y_TRIM = Y_FACE - tW6            # -22.4
Y_BANNER = Y_TRIM - tM3          # -25.6

# crest (front-view coordinates)
BANNER_W, BANNER_H, BANNER_Z = 340.0, 64.0, 266.0
FAN_O = (0.0, 350.0)
RAYS = [(0.0, 24.0, 122.0), (24.0, 20.0, 110.0), (-24.0, 20.0, 110.0), (48.0, 18.0, 94.0), (-48.0, 18.0, 94.0)]
KEY = 3.2 + 0.15                             # square locator-key hole
KEY_POS = [(-120.0, 290.0), (120.0, 290.0)]
KEYHOLES_X = (-150.0, 150.0)
KH_Z = 300.0                                 # keyhole circle centre
RAIL_TOP = (-240.0, 286.0, 480.0, 48.0)
RAIL_BOT = (-240.0, 12.0, 480.0, 36.0)
PILASTER_W, PILASTER_TOP = 22.0, 356.0


# ------------------------------------------------------------------ helpers
def concave_rect(w, h, r, x=0.0, y=0.0):
    """Rectangle with quarter-circle notches at the corners (classic plate shape)."""
    g = G.rect(w, h).difference(unary_union([G.circle(cx, cy, r, 24) for cx in (0, w) for cy in (0, h)]))
    return affinity.translate(g, x, y)


def windows():
    """[(x_left, z_bottom, row_from_top, col)] of the 12 plate windows."""
    out = []
    for r in range(ROWS):
        z = BORDER_BOT + (ROWS - 1 - r) * (WIN_H + WEB)
        for c in range(COLS):
            out.append((-GRID_W / 2 + c * (WIN_W + WEB), z, r, c))
    return out


def web_centre(i):
    """x of the centre of vertical web i (0 = between columns 0 and 1)."""
    return -GRID_W / 2 + (i + 1) * WIN_W + i * WEB + WEB / 2


SEAM_F = (web_centre(0), web_centre(2))    # -137, +137: front-face seams
SEAM_B = web_centre(1)                     # 0: back-panel seam


def board_outline():
    """Full board front view: 606 x 340 with a cove-shouldered hump in the middle."""
    import math
    body = G.rrect(W, H0, 3.0, X0, 0)
    # hump: flat top at HUMP_TOP for |x| <= HUMP_HALF - COVE, coves down to H0 at |x| = HUMP_HALF
    left = []
    for k in range(25):                       # left cove: centre (-HUMP_HALF, HUMP_TOP)
        a = math.radians(-90 + 90 * k / 24)
        left.append((-HUMP_HALF + COVE * math.cos(a), HUMP_TOP + COVE * math.sin(a)))
    right = [(-x, y) for x, y in reversed(left)]
    hump = Polygon([(-HUMP_HALF, H0 - 1)] + left + right + [(HUMP_HALF, H0 - 1)])
    return body.union(hump.buffer(0))


def window_shapes():
    return unary_union([G.rrect(WIN_W, WIN_H, WIN_R, x, z) for x, z, _, _ in windows()])


def pin_points():
    """(x, z) of the two plate pins in every window."""
    out = []
    for x, z, _, _ in windows():
        cx, cz = x + WIN_W / 2, z + WIN_H / 2
        for s in (-1, 1):
            out.append((cx + s * (PLATE_W / 2 - PIN_IN), cz))
    return out


def keyhole():
    return unary_union([G.circle(x, KH_Z, 5.0, 32).union(G.rrect(5.2, 18.6, 2.6, x - 2.6, KH_Z))
                        for x in KEYHOLES_X])


def keyhole_pocket():
    return unary_union([G.rrect(13.0, 31.0, 6.5, x - 6.5, KH_Z - 7.0) for x in KEYHOLES_X])


def key_holes():
    return unary_union([G.rect(KEY, KEY, x - KEY / 2, z - KEY / 2) for x, z in KEY_POS])


def clip_x(g, x0, x1):
    return g.intersection(G.rect(x1 - x0, 1000, x0, -100))


# ------------------------------------------------------------------ name plates
def name_plate(name=None, year=None):
    """One slot-in name plate in its own coordinates: (outline, engraving). Blank if name is None."""
    holes = unary_union([G.circle(x, PLATE_H / 2, PIN_HOLE_PLATE, 24) for x in (PIN_IN, PLATE_W - PIN_IN)])
    shape = concave_rect(PLATE_W, PLATE_H, PLATE_CORNER).difference(holes)
    if not name:
        return shape, None
    cx = PLATE_W / 2
    eng = unary_union([
        G.text(name.upper(), FONT_NAME, 6.2, cx, 27.5, "center", 0.35, max_w=PLATE_W - 2 * PIN_IN - 14),
        G.text(str(year), FONT_NAME, 6.2, cx, 13.0, "center", 0.35, max_w=PLATE_W - 2 * PIN_IN - 14),
    ])
    return shape, eng


def plate_part_name(name, year):
    return "plate_" + re.sub(r"[^a-z0-9]+", "_", f"{name} {year}".lower()).strip("_")


# ------------------------------------------------------------------ crest geometry
def ray(theta, w, L, tip=0.0):
    import math
    a = math.radians(theta)
    d = (math.sin(a), math.cos(a))
    n = (math.cos(a), -math.sin(a))
    ox, oz = FAN_O
    p = [(ox + n[0] * w / 2, oz + n[1] * w / 2), (ox + n[0] * w / 2 + d[0] * L, oz + n[1] * w / 2 + d[1] * L)]
    if tip:
        p.append((ox + d[0] * (L + tip), oz + d[1] * (L + tip)))
    p += [(ox - n[0] * w / 2 + d[0] * L, oz - n[1] * w / 2 + d[1] * L), (ox - n[0] * w / 2, oz - n[1] * w / 2)]
    return Polygon(p)


def crest_rays():
    return [ray(th, w, L, tip=14.0 if th == 0 else 0.0) for th, w, L in RAYS]


def crest_steps():
    return unary_union([G.rect(370, 80, -185, 258), G.rect(300, 15, -150, 337), G.rect(220, 15, -110, 351)])


def crest_trim():
    return unary_union([G.rect(356, 72, -178, 262), G.rect(286, 13, -143, 333), G.rect(206, 13, -103, 345)])


def banner():
    return concave_rect(BANNER_W, BANNER_H, 9.0, -BANNER_W / 2, BANNER_Z)


BANNER_PINS = [(-157.0, BANNER_Z + BANNER_H / 2), (157.0, BANNER_Z + BANNER_H / 2)]
FAN_PIN = (0.0, 372.0)


def ray_overlay(th, w, L, tip):
    g = ray(th, w, L, tip).buffer(-2.5, join_style="mitre").difference(crest_trim().buffer(1.0))
    return max(G.polys(g), key=lambda p: p.area)


def speed_comb(side=-1):
    """Three deco speed lines joined by a short upright at the crest end (one part per side)."""
    x_in = 187.0                      # 2 mm off the crest base edge
    bars = [(312.0, 88.0), (296.0, 70.0), (280.0, 52.0)]
    g = [G.rect(6.0, 38.0, x_in, 280.0)] + [G.rect(L, 6.0, x_in, z) for z, L in bars]
    g = unary_union(g)
    return g if side > 0 else affinity.scale(g, -1, 1, origin=(0, 0))


# ------------------------------------------------------------------ product
FULFILMENT = """
## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave all parts: walnut 6.4 (6 sheets), walnut 3.2 (1 sheet), maple 3.2 (1 sheet), parts left in the sheet on micro-tabs | Fabricator (Pololu) | Send the `.svg` files. Every part fits 305 x 508 mm (largest: back halves 303 x 380 mm). Ask the fabricator to mask the maple with transfer tape before engraving so the banner and plates come off clean (no sanding by us). No stain or paint: the walnut / maple contrast is the stock itself. |
| Pack the boards, the hardware bag and the QR assembly card | Fabricator | Flat box about 620 x 400 x 60 mm (the board ships in sections, so no part is longer than 480 mm). |
| Hardware bag: 30 x #18 x 3/8 in brass escutcheon pins, 2 x #8 x 1-1/4 in pan-head screws + 2 drywall anchors, 30 ml wood glue | Hardware supplier (any hardware catalog: escutcheon pins are a standard brass item) | Stocked by the fabricator or drop-shipped as a pre-packed bag. |
| Personalised plates (names / years) | Andrew -> fabricator | Run `python kit_hall_of_fame.py "NAME" YEAR` per plate (or edit NAMES and re-run run_kits) and email the plate `.svg`. Idea to remove it: an order-form field that calls `write_addon_plate()` and emails the file to the fabricator automatically. |
| Recurring add-on plates (one per new inductee) | Andrew -> fabricator -> customer by mail | Same command; batch a week's plates onto one maple offcut. Ships flat in an envelope with 2 spare pins. |
| Assembly (glue the sections and the crest, press in pins, hang) | Customer | About 1.5 hours plus glue time. Optional finish: a wipe of Danish oil by the customer. |
| First article / test cut | Andrew (once) | Check the pin grip in the 1.1 mm holes, the 3.35 mm locator-key fit and how tight the front seams close. Afterwards nothing needs Andrew's hands except the per-order plate file. |
"""


@product
def hall_of_fame():
    board = board_outline()
    wins = window_shapes()
    pins = pin_points()
    pin_holes_panel = unary_union([G.circle(x, z, PIN_HOLE_PANEL, 16) for x, z in pins])
    s0, s1 = SEAM_F
    up = lambda y_back: Pose((0.0, y_back, 0.0), (90, 0, 0))

    # ---- board: front face (3 sections) and back panel (2 halves)
    face = board.difference(wins).difference(key_holes())
    parts = [
        Part("front_left", "walnut_6", clip_x(face, X0, s0), poses=[up(Y_FRONT)],
             note="Front face, left section. Seam on the centre of the 1st vertical web."),
        Part("front_middle", "walnut_6", clip_x(face, s0, s1), poses=[up(Y_FRONT)],
             note="Front face, middle section with the crest hump and 2 square locator-key holes."),
        Part("front_right", "walnut_6", clip_x(face, s1, -X0), poses=[up(Y_FRONT)],
             note="Front face, right section."),
    ]
    back = board.difference(pin_holes_panel).difference(keyhole_pocket())
    parts += [
        Part("back_left", "walnut_6", clip_x(back, X0, SEAM_B), poses=[up(Y_BACK)],
             note="Back panel, left half: pocket floors with 1.1 mm pin holes, screw-head pocket behind the keyhole."),
        Part("back_right", "walnut_6", clip_x(back, SEAM_B, -X0), poses=[up(Y_BACK)],
             note="Back panel, right half."),
    ]
    rail_top = G.rect(RAIL_TOP[2], RAIL_TOP[3], RAIL_TOP[0], RAIL_TOP[1]).difference(keyhole())
    rail_bot = G.rect(RAIL_BOT[2], RAIL_BOT[3], RAIL_BOT[0], RAIL_BOT[1])
    parts += [
        Part("rail_top_keyhole", "walnut_3", rail_top, poses=[up(Y_RAIL)],
             note="Rear splice rail across all 3 seams; 2 keyhole hangers (round end down)."),
        Part("rail_bottom", "walnut_3", rail_bot, poses=[up(Y_RAIL)],
             note="Rear splice rail across all 3 seams; keeps the frame plumb on the wall."),
    ]
    pil = G.rect(PILASTER_W, PILASTER_TOP)
    parts.append(Part("pilaster", "walnut_6", pil,
                      poses=[Pose((X0, Y_FACE, 0), (90, 0, 0)), Pose((-X0 - PILASTER_W, Y_FACE, 0), (90, 0, 0))],
                      note="End pilaster, 2 needed: flush with the board's side and bottom, 16 mm above its top."))

    # ---- crest
    base = unary_union([crest_steps()] + crest_rays()).buffer(0)
    base = base.difference(key_holes()).difference(
        unary_union([G.circle(x, z, PIN_HOLE_PANEL, 16) for x, z in BANNER_PINS + [FAN_PIN]]))
    parts.append(Part("crest_base", "walnut_6", base, poses=[up(Y_FACE)],
                      note="Stepped deco plate + 5-ray sunburst. Two locator keys register it on the front face."))
    trim = crest_trim().difference(unary_union([G.circle(x, z, PIN_HOLE_PLATE, 16) for x, z in BANNER_PINS]))
    parts.append(Part("crest_trim", "maple_3", trim, poses=[up(Y_TRIM)],
                      note="Maple stepped trim, glued centred on the crest base (7 mm walnut reveal at the sides)."))
    b = banner().difference(unary_union([G.circle(x, z, PIN_HOLE_PLATE, 16) for x, z in BANNER_PINS]))
    b_eng = unary_union([
        G.text("HALL OF FAME", "serif_bold", 30.0, 0.0, BANNER_Z + 17.0, "center", 1.2, max_w=282.0),
        concave_rect(BANNER_W - 10, BANNER_H - 10, 7.0, -BANNER_W / 2 + 5, BANNER_Z + 5).difference(
            concave_rect(BANNER_W - 12.4, BANNER_H - 12.4, 8.2, -BANNER_W / 2 + 6.2, BANNER_Z + 6.2)),
    ])
    parts.append(Part("banner", "maple_3", b, engrave=b_eng, poses=[up(Y_BANNER)],
                      note="Engraved banner, glued on the trim with an even 4 mm maple reveal."))
    th, w, L = RAYS[0]
    ctr = ray_overlay(th, w, L, 14.0).difference(G.circle(*FAN_PIN, PIN_HOLE_PLATE, 16))
    parts.append(Part("ray_centre", "maple_3", ctr, poses=[up(Y_TRIM)],
                      note="Maple overlay on the centre ray (2.5 mm walnut reveal)."))
    th, w, L = RAYS[3]
    parts.append(Part("ray_outer_right", "maple_3", ray_overlay(th, w, L, 0.0), poses=[up(Y_TRIM)],
                      note="Maple overlay on the right outer ray."))
    parts.append(Part("ray_outer_left", "maple_3", ray_overlay(-th, w, L, 0.0), poses=[up(Y_TRIM)],
                      note="Maple overlay on the left outer ray."))
    parts.append(Part("speed_lines_right", "maple_3", speed_comb(1), poses=[up(Y_FACE)],
                      note="Deco speed lines, right of the crest; upright 2 mm off the crest base edge."))
    parts.append(Part("speed_lines_left", "maple_3", speed_comb(-1), poses=[up(Y_FACE)],
                      note="Deco speed lines, left of the crest."))
    parts.append(Part("locator_key", "walnut_3", G.rect(12.0, 3.2),
                      poses=[Pose((x + 1.6, Y_FRONT, z - 1.6), (90, 0, -90)) for x, z in KEY_POS],
                      note="3.2 x 3.2 x 12 mm square key (2 needed): registers the crest base on the front face."))

    # ---- name plates (separate small files: the recurring add-on)
    slots = windows()
    for i, (nm, yr) in enumerate(NAMES):
        x, z, _, _ = slots[i]
        shp, eng = name_plate(nm, yr)
        parts.append(Part(plate_part_name(nm, yr), "maple_3", shp, engrave=eng,
                          poses=[Pose((x + (WIN_W - PLATE_W) / 2, Y_FRONT, z + (WIN_H - PLATE_H) / 2), (90, 0, 0))],
                          note=f"Name plate {nm} {yr}. Add-on file: re-order with kit_hall_of_fame.py."))
    shp, _ = name_plate()
    parts.append(Part("plate_blank", "maple_3", shp,
                      poses=[Pose((x + (WIN_W - PLATE_W) / 2, Y_FRONT, z + (WIN_H - PLATE_H) / 2), (90, 0, 0))
                             for x, z, _, _ in slots[len(NAMES):]],
                      note="Blank plate holding the empty slots until a new name plate replaces it."))

    # ---- bought-in hardware (3D)
    y_plate_front = Y_FRONT - tM3
    comps = [
        Component("brass_pin_plate", "cyl", (1.8, 1.2), "brass",
                  [Pose((x, y_plate_front, z), (90, 0, 0)) for x, z in pins]),
        Component("brass_pin_crest", "cyl", (1.8, 1.2), "brass",
                  [Pose((x, Y_BANNER - tM3, z), (90, 0, 0)) for x, z in BANNER_PINS]
                  + [Pose((FAN_PIN[0], Y_TRIM - tM3, FAN_PIN[1]), (90, 0, 0))]),
        Component("wall_screw_head", "cyl", (4.2, 2.8), "brushed_alu",
                  [Pose((x, Y_BACK - 2.9, KH_Z + 16.0), (-90, 0, 0)) for x in KEYHOLES_X]),
        Component("wall_screw_shank", "cyl", (2.1, tW3), "brushed_alu",
                  [Pose((x, Y_BACK, KH_Z + 16.0), (-90, 0, 0)) for x in KEYHOLES_X]),
    ]

    top = max(base.bounds[3], board.bounds[3])
    depth = -(Y_BANNER - tM3)
    n_pieces = sum(p.qty for p in parts)
    summary = (f"Wall-hung HALL OF FAME frame, {W:.0f} W x {top:.0f} H x {depth:.0f} mm deep "
               f"({W / 25.4:.1f} x {top / 25.4:.1f} x {depth / 25.4:.1f} in). Walnut board built from 5 lapped "
               f"sections (3 front, 2 back) and 2 rear splice rails, with an art-deco crest (walnut sunburst, maple "
               f"stepped trim, engraved maple banner, speed lines, end pilasters) and a 4 x 3 grid of window pockets "
               f"holding 12 slot-in maple name plates {PLATE_W:.0f} x {PLATE_H:.0f} mm on brass pins (5 engraved, 7 "
               f"blank). Two keyhole hangers on the back. {n_pieces} laser pieces.")
    return Product(
        SLUG, "Hall of Fame Wall Frame", 219, "award", summary, parts,
        components=comps, camera="wall", stand="wall", priority=1,
        hardware=[
            "30 x #18 x 3/8 in brass escutcheon pins (1.2 mm shank, about 3.5 mm round head): 24 hold the plates, "
            "3 decorate the crest, 3 spare",
            "2 x #8 x 1-1/4 in pan-head wood screws + 2 drywall anchors, for the keyhole hangers (heads 3 mm proud of the wall)",
            "Wood glue (Titebond II), about 30 ml",
            "Painter's tape (holds the front seams closed during the glue-up)",
            "RECURRING ADD-ON: engraved maple name plate (file plate_<name>_<year>), see Process notes",
        ],
        assembly=[
            "Peel any masking from the maple parts. Lay out the boards: front_left / front_middle / front_right "
            "(windows), back_left / back_right (small pin holes), the two rails, crest parts and plates.",
            "Board, front: lay the three front sections FACE UP on a flat table and push the seams tight (they run "
            "down the middle of the 1st and 3rd vertical bars between the windows). Run painter's tape along both "
            "seams, then turn the whole face over, face down.",
            "Board, back: spread a thin layer of glue on the back of the front sections, keeping 10 mm away from the "
            "window edges so nothing squeezes into the pockets. Lay back_left and back_right on top, outer edges flush "
            "with the front, their seam on the centre bar (the screw-head pockets go at the top). The back halves "
            "bridge the front seams and the middle front section bridges the back seam. Weight it flat for 1 hour.",
            "Rails: glue rail_top_keyhole (round ends of the keyholes DOWN, centred over the screw-head pockets) and "
            "rail_bottom across the back, centred left to right. They splice all three seams. Weight for 30 minutes, "
            "then remove the tape from the front.",
            "Pilasters: glue one pilaster on each end of the front, flush with the side and bottom edges.",
            "Crest: push the two walnut locator keys into the square holes in the front face, then press crest_base "
            "onto them and glue it. Glue crest_trim (maple) centred on it, then the engraved banner centred on the "
            "trim, then the three maple ray overlays on the centre and outer rays. Glue the speed-line combs left and "
            "right, upright 2 mm from the crest base and the bottom line level with the banner's lower edge.",
            "Press a brass pin through each banner end and through the centre-ray overlay (tap gently with a small hammer).",
            "Plates: set each plate in its pocket, engraving up and reading level, and push a brass pin through each "
            "end hole into the back panel. Put the 5 engraved plates in order from the top left, and blank plates in "
            "the other slots. To change a plate later, lift the pins out with a fingernail or a thin blade.",
            "Hang: drive the two screws (with anchors in drywall) 300 mm apart and level, leaving the heads 3 mm out "
            "from the wall. Hook the keyholes over them and slide the frame down.",
        ],
        sample_text="HALL OF FAME; plates AVERY LANE 2022, MORGAN REED 2023, CASEY BROOKS 2024, RILEY HART 2025, "
                    "JORDAN VALE 2026",
        personalization=("Banner title (up to ~14 characters, e.g. a team or club name instead of HALL OF FAME). "
                         "Plates: name (up to ~16 characters) + year, 12 slots."),
        process_notes=(
            "Price $219 is a guess at retail for a 24 x 19 in wall frame kit with 5 engraved plates; it needs a "
            "costing pass in costing.py / cost_model.xlsx. Materials: walnut ply 6.4 mm (6 sheets, mostly the five "
            "board sections and the crest base), walnut ply 3.2 mm (1 sheet: rails + locator keys), maple ply 3.2 mm "
            "(1 sheet: banner, trim, overlays, speed lines and all 12 plates). Every part fits 305 x 508 mm.\n\n"
            "SECTIONS: the board is 606 mm wide, so it is made of 5 lapped sections. Front face: 3 sections with the "
            "seams on the centre of the 1st and 3rd vertical webs (a 9 mm web on each side of the seam). Back panel: "
            "2 halves with the seam on the centre web. The layers are staggered, so every seam is backed by a whole "
            "section of the other layer (a half-lap made by lamination), and the two 3.2 mm rear rails glued across "
            "the back act as hidden splines over all three seams. The crest base also bridges both front seams. The "
            "front seams stay visible as hairlines on the two webs: both edges come from the same cut line, so they "
            "close tight. If Andrew wants them invisible, the alternative is a 3 mm walnut face veneer over the whole "
            "front, but that adds 2 sheets.\n\n"
            "RECURRING ADD-ON: the name plates are separate small files (plate_<name>_<year>, plate_blank; 107 x 48 mm, "
            "maple 3.2 mm, two 1.6 mm pin holes). Make a new plate with "
            "`python kit_hall_of_fame.py \"<NAME>\" <YEAR>` in 08_Tools/keepsake_gen (several name/year pairs in one "
            "call are fine); it writes addon_name_plates/hall-of-fame__plate_<name>_<year>.svg/.dxf in this folder. "
            "Suggested add-on price: about $15 per plate shipped flat with 2 spare pins.\n\n"
            "Concept differences: the concept shows 7 empty walnut pockets; this kit fills them with blank maple "
            "plates as asked (leave the blanks out of the pack to match the photo exactly). The concept's pins are "
            "bigger (about 6 mm heads); #18 escutcheon pins have 3.5 mm heads. Test cut first: pin grip in the "
            "1.1 mm holes (6.4 mm walnut), the 3.35 mm locator-key holes and the front seam fit.\n"
            + FULFILMENT),
    )


# ------------------------------------------------------------------ add-on plate CLI
def write_addon_plate(name, year, out_dir=None):
    """Write one engraved name plate (DXF + SVG) for the recurring add-on. Returns the file base path."""
    from export import validate_dxf, write_dxf, write_svg
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    out_dir = out_dir or os.path.join(root, "06_Production_Files", SLUG, "addon_name_plates")
    os.makedirs(out_dir, exist_ok=True)
    shape, eng = name_plate(name, year)
    base = os.path.join(out_dir, f"{SLUG}__{plate_part_name(name, year)}")
    write_dxf(base + ".dxf", shape, eng, None, [])
    write_svg(base + ".svg", shape, eng, None, [], (PLATE_W, PLATE_H),
              title=f"Hall of Fame add-on name plate {name.upper()} {year} - maple ply 3.2 mm - qty 1")
    issues, _ = validate_dxf(base + ".dxf")
    if issues:
        raise RuntimeError(f"{base}.dxf: {issues}")
    return base


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or len(args) % 2:
        print('usage: python kit_hall_of_fame.py "<NAME>" <YEAR> ["<NAME 2>" <YEAR 2> ...]')
        sys.exit(2)
    for nm, yr in zip(args[::2], args[1::2]):
        print("wrote", write_addon_plate(nm, yr) + ".svg/.dxf")
