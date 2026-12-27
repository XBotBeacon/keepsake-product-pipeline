"""Advanced flat-pack kit: real-estate closing key holder (house roofline, mail shelf, 4 brass hooks).

Concept: 09_Ideabook/concepts/round7/61-closing-keys.png (round7/PROMPT.md concept 61).

A wall key holder shaped like a house: a walnut panel with a gable roof and a chimney, a maple roof /
chimney trim, a slot-together maple mail shelf and 4 bought-in brass peg hooks below it. The panel
front (top face) is engraved "THE JOHNSONS - EST. 2026 - 1428 DESERT ROSE LN" from three parameters:
FAMILY, EST and ADDRESS.

Front view coordinates: x = 0 on the centre line, z up from the bottom edge, mm. World axes: X right,
-Y toward the viewer (front), Z up. Wall plane at y = 0. Layers from the wall forward:

  rear strips  walnut 3.2: keyhole plate (wall side) + pocketed spacer at the top, two plain strips
               behind the hook row. They hold the panel 6.4 mm off the wall and give the hooks 12.8 mm of wood.
  panel        walnut 6.4: the house (body, gable, chimney), engraved on its front (top) face, with
               through-slots for the shelf tabs and pilot holes for the hooks.
  trim         maple 6.4: roofline band plus chimney outline, glued on the panel front.
  shelf        maple 6.4: front board, bottom and two ends, tab-and-slot, the tabs show on the front
               board and come through the panel flush with its back.

Batch (B2B: realtors order these for every closing):
    python kit_closing_key_holder.py --csv buyers.csv [--name june-closings]
writes one engraved-panel file (.svg + .dxf) per home into
06_Production_Files/closing-key-holder/batch/<name>/ plus a manifest. The other parts never change.
CSV columns: family, est, address (header names are case-insensitive; an optional order_id column is
used in the file names).
"""
import csv
import math
import os
import sys

from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

import geom as G
from builders import T
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "closing-key-holder"

# ------------------------------------------------------------------ personalisation (3 parameters)
FAMILY = "THE JOHNSONS"
EST = "2026"
ADDRESS = "1428 DESERT ROSE LN"
FONT = "serif_book"            # geom.FONTS key (Palatino-style book serif); never a font file directly
SMALL_CAP = 0.80               # small-cap height of the family line, relative to its initials

# ------------------------------------------------------------------ key dimensions (mm)
SHEET_W, SHEET_L, SHEET_MARGIN = 305.0, 508.0, 8.0
tW6, tW3, tM6 = T("walnut_6"), T("walnut_3"), T("maple_6")
C = SLOT_CLEARANCE

BODY_HW = 125.0                # half width of the house body (250 mm wide)
ROOF_HW = 155.0                # half width at the eaves (30 mm overhang each side)
Z_EAVE = 190.0                 # top edge of the roof at its overhang ends
Z_PEAK = 285.0                 # roof ridge
TRIM_W = 14.0                  # roof trim band width (perpendicular to the slope)
CHIM_X = (92.0, 120.0)         # chimney, right of centre
CHIM_TOP = 262.0
CHIM_TRIM = 6.0

HOOK_Z = 30.0
HOOK_XS = (-93.0, -31.0, 31.0, 93.0)
PILOT_R = 1.25                 # 2.5 mm pilot hole for the peg hook's wood-screw thread

SHELF_Z0 = 56.0                # bottom edge of the shelf front / ends
SHELF_H = 56.0                 # front board height
FLOOR_Z = 60.0                 # underside of the shelf bottom (4 mm above the front's lower edge)
SHELF_D = 32.0                 # inside depth, panel front face to the back of the front board
END_X = 112.0                  # outer face of each shelf end
END_TABS_Z = ((70.0, 82.0), (95.0, 107.0))
FLOOR_TAB_X = (-50.0, 50.0)
FLOOR_TAB_W = 30.0

RAIL_HW = 110.0
RAIL_TOP_Z = (150.0, 186.0)
RAIL_BOT_Z = (14.0, 46.0)
KH_Z, KH_X = 160.0, 80.0       # keyhole circle centre (narrow slot above it)

# depth stack (y of each layer's back face; thickness goes toward -Y)
Y_REAR1 = 0.0                  # keyhole plate / bottom strip 1 (against the wall)
Y_REAR2 = -tW3                 # spacer / bottom strip 2
Y_PANEL = -2 * tW3             # -6.4
Y_PF = Y_PANEL - tW6           # -12.8 panel front face
Y_FRONT_BACK = Y_PF - SHELF_D  # back face of the shelf front board


def fits_sheet(g):
    minx, miny, maxx, maxy = g.bounds
    a, b = sorted((maxx - minx, maxy - miny))
    return a <= SHEET_W - 2 * SHEET_MARGIN and b <= SHEET_L - 2 * SHEET_MARGIN


def roof_slope():
    return (Z_PEAK - Z_EAVE) / ROOF_HW


def roof_band_dz():
    return TRIM_W * math.hypot(1.0, roof_slope())     # vertical thickness of the sloped band


def roof_top_z(x):
    return Z_PEAK - roof_slope() * abs(x)


# ------------------------------------------------------------------ text
def small_caps(s, font, cap, ratio=SMALL_CAP, tracking=0.6):
    """Classic small caps: each word's first letter at full cap height, the rest at cap*ratio.
    Baseline y = 0, left-aligned at x = 0 (callers centre it)."""
    out, x, first = [], 0.0, True
    for ch in s:
        if ch == " ":
            x += G._glyph_geom(font, " ")[1] * cap / G._cap_height(font) * 0.9
            first = True
            continue
        c = cap if first else cap * ratio
        first = False
        g = G.text(ch, font, c, x, 0.0, "left")
        if not g.is_empty:
            out.append(g)
        x += G._glyph_geom(font, ch)[1] * c / G._cap_height(font) + tracking
    return unary_union(out)


def fit_line(g, cx, base_z, max_w):
    minx, _, maxx, _ = g.bounds
    w = maxx - minx
    k = min(1.0, max_w / w)
    g = affinity.scale(g, k, k, origin=(0, 0))
    minx, _, maxx, _ = g.bounds
    return affinity.translate(g, cx - (minx + maxx) / 2, base_z), k


def engraving(family, est, address):
    """Three-line engraving inside the gable / upper body. Returns (geometry, smallest fit factor)."""
    dz = roof_band_dz()
    fits = []
    # family line: small caps, as wide as the gable allows under the trim at its cap height
    name_base, name_cap = 197.0, 15.0
    top = name_base + name_cap
    gable_half = (Z_PEAK - dz - 7.0 - top) / roof_slope()
    name, k = fit_line(small_caps(family.upper(), FONT, name_cap), 0.0, name_base, min(2 * gable_half, 200.0))
    fits.append(k)
    # EST line with engraved rules either side (the concept's "-- EST. 2026 --")
    est_txt, k = fit_line(G.text(f"EST. {est}", FONT, 7.6, 0, 0, "left", 1.0), 0.0, 178.0, 120.0)
    fits.append(k)
    ex0, _, ex1, _ = est_txt.bounds
    rules = unary_union([G.line_rect(ex0 - 50.0, 181.8, ex0 - 7.0, 181.8, 0.9),
                         G.line_rect(ex1 + 7.0, 181.8, ex1 + 50.0, 181.8, 0.9)])
    addr, k = fit_line(G.text(address.upper(), FONT, 9.2, 0, 0, "left", 0.7), 0.0, 158.0, 2 * BODY_HW - 30.0)
    fits.append(k)
    return unary_union([name, est_txt, rules, addr]), min(fits)


# ------------------------------------------------------------------ the build
def build(family=FAMILY, est=EST, address=ADDRESS, slug=SLUG):
    dz = roof_band_dz()

    # ---- house outline (walnut panel)
    body = G.rect(2 * BODY_HW, Z_EAVE, -BODY_HW, 0.0)
    roof = Polygon([(-ROOF_HW, Z_EAVE - dz), (-ROOF_HW, Z_EAVE), (0.0, Z_PEAK), (ROOF_HW, Z_EAVE),
                    (ROOF_HW, Z_EAVE - dz)])
    chim = G.rect(CHIM_X[1] - CHIM_X[0], CHIM_TOP - 150.0, CHIM_X[0], 150.0)
    outline = unary_union([body, roof, chim]).buffer(0)

    # ---- trim (maple): roof band + chimney outline above the roof
    roof_band = Polygon([(-ROOF_HW, Z_EAVE), (0.0, Z_PEAK), (ROOF_HW, Z_EAVE), (ROOF_HW, Z_EAVE - dz),
                         (0.0, Z_PEAK - dz), (-ROOF_HW, Z_EAVE - dz)])
    roof_under = Polygon([(-ROOF_HW, Z_EAVE - dz), (0.0, Z_PEAK - dz), (ROOF_HW, Z_EAVE - dz), (ROOF_HW, 400),
                          (-ROOF_HW, 400)])            # everything above the lower edge of the roof band
    chim_band = chim.difference(G.rect(CHIM_X[1] - CHIM_X[0] - 2 * CHIM_TRIM, CHIM_TOP - CHIM_TRIM - 100.0,
                                       CHIM_X[0] + CHIM_TRIM, 100.0)).intersection(roof_under)
    trim = unary_union([roof_band, chim_band]).buffer(0)
    trim = max(G.polys(trim), key=lambda p: p.area)

    # ---- shelf geometry (front view x/z for the slots)
    end_xs = [(-END_X, -END_X + tM6), (END_X - tM6, END_X)]          # x span of each end
    end_slots = unary_union([G.rect(tM6 + C, (z1 - z0) + C, x0 - C / 2, z0 - C / 2)
                             for x0, _ in end_xs for z0, z1 in END_TABS_Z])
    floor_slots = unary_union([G.rect(FLOOR_TAB_W + C, tM6 + C, fx - (FLOOR_TAB_W + C) / 2, FLOOR_Z - C / 2)
                               for fx in FLOOR_TAB_X])
    hook_holes = unary_union([G.circle(x, HOOK_Z, PILOT_R, 16) for x in HOOK_XS])

    eng, fit = engraving(family, est, address)
    if not eng.within(outline.difference(trim).buffer(-2.0)):
        raise RuntimeError("engraving runs under the trim or off the panel; shorten the text")

    panel = outline.difference(unary_union([end_slots, floor_slots, hook_holes]))

    # shelf front board (front view, absolute x/z)
    front = G.rect(2 * BODY_HW, SHELF_H, -BODY_HW, SHELF_Z0).difference(unary_union([end_slots, floor_slots]))

    # shelf end profile: local x = distance forward of the panel front, local y = z
    end_body = G.rect(SHELF_D, SHELF_H, 0.0, SHELF_Z0)
    tabs_back = [G.rect(tW6, z1 - z0, -tW6, z0) for z0, z1 in END_TABS_Z]
    tabs_front = [G.rect(tM6, z1 - z0, SHELF_D, z0) for z0, z1 in END_TABS_Z]
    end_prof = unary_union([end_body] + tabs_back + tabs_front)

    # shelf bottom, flat: local x = world x, local y = world y (negative = forward)
    fx0, fx1 = -END_X + tM6 + 0.2, END_X - tM6 - 0.2
    floor_body = G.rect(fx1 - fx0, SHELF_D, fx0, Y_FRONT_BACK)
    floor_tabs = []
    for fx in FLOOR_TAB_X:
        floor_tabs.append(G.rect(FLOOR_TAB_W, tW6, fx - FLOOR_TAB_W / 2, Y_PF))               # into the panel
        floor_tabs.append(G.rect(FLOOR_TAB_W, tM6, fx - FLOOR_TAB_W / 2, Y_FRONT_BACK - tM6))  # into the front
    floor = unary_union([floor_body] + floor_tabs)

    # rear strips
    keyholes = unary_union([G.circle(s * KH_X, KH_Z, 5.0, 32).union(G.rrect(5.2, 16.0, 2.6, s * KH_X - 2.6, KH_Z))
                            for s in (-1, 1)])
    kh_pockets = unary_union([G.rrect(13.0, 30.0, 6.5, s * KH_X - 6.5, KH_Z - 7.0) for s in (-1, 1)])
    top_strip = G.rrect(2 * RAIL_HW, RAIL_TOP_Z[1] - RAIL_TOP_Z[0], 2.0, -RAIL_HW, RAIL_TOP_Z[0])
    bot_strip = G.rrect(2 * RAIL_HW, RAIL_BOT_Z[1] - RAIL_BOT_Z[0], 2.0, -RAIL_HW, RAIL_BOT_Z[0])

    up = lambda y_back: Pose((0.0, y_back, 0.0), (90, 0, 0))
    parts = [
        Part("house_panel", "walnut_6", panel, engrave=eng, poses=[up(Y_PANEL)],
             note="Walnut house panel, engraved on the front (top) face. The only part that changes per order."),
        Part("roof_trim", "maple_6", trim, poses=[up(Y_PF)],
             note="Maple roofline + chimney trim, glued on the panel front flush with its roof edge."),
        Part("shelf_front", "maple_6", front, poses=[up(Y_FRONT_BACK)],
             note="Mail shelf front; the end and bottom tabs show through its slots."),
        Part("shelf_end", "maple_6", end_prof,
             poses=[Pose((x1, Y_PF, 0.0), (90, 0, -90)) for _, x1 in end_xs],
             note="Shelf end (2): tabs front and back."),
        Part("shelf_bottom", "maple_6", floor, poses=[Pose((0.0, 0.0, FLOOR_Z))],
             note="Shelf bottom: 2 tabs into the panel, 2 into the front board."),
        Part("rear_keyhole_plate", "walnut_3", top_strip.difference(keyholes), poses=[up(Y_REAR1)],
             note="Wall-side strip with 2 keyhole hangers (round end down)."),
        Part("rear_spacer", "walnut_3", top_strip.difference(kh_pockets), poses=[up(Y_REAR2)],
             note="Spacer between the keyhole plate and the panel; its pockets give the screw heads room."),
        Part("rear_hook_strip", "walnut_3", bot_strip.difference(hook_holes), poses=[up(Y_REAR1), up(Y_REAR2)],
             note="2 stacked strips behind the hook row: hold the panel plumb, give the hooks 12.8 mm of wood."),
    ]
    for p in parts:
        if not fits_sheet(p.shape):
            raise RuntimeError(f"{p.name} does not fit the {SHEET_W:.0f} x {SHEET_L:.0f} mm sheet")

    # ---- bought-in hardware (3D components)
    comps = []
    a = math.radians(8.0)                          # pegs tilt up 8 degrees, like the concept
    fwd = (0.0, -math.cos(a), math.sin(a))
    rot = (90.0 - 8.0, 0.0, 0.0)
    comps.append(Component("brass_peg_rosette", "cyl", (6.5, 2.0), "brass",
                           [Pose((x, Y_PF, HOOK_Z), rot) for x in HOOK_XS]))
    L_peg = 22.0
    comps.append(Component("brass_peg_shank", "cyl", (4.2, L_peg), "brass",
                           [Pose((x, Y_PF + 2.0 * fwd[1], HOOK_Z + 2.0 * fwd[2]), rot) for x in HOOK_XS]))
    tip = 2.0 + L_peg
    comps.append(Component("brass_peg_cap", "cyl", (6.0, 3.0), "brass",
                           [Pose((x, Y_PF + tip * fwd[1], HOOK_Z + tip * fwd[2]), rot) for x in HOOK_XS]))
    comps.append(Component("wall_screw_head", "cyl", (4.2, 2.8), "brushed_alu",
                           [Pose((s * KH_X, Y_REAR2 - 0.4, KH_Z + 13.5), (-90, 0, 0)) for s in (-1, 1)]))

    # display props (NOT in the kit): two envelopes in the shelf, keys on hooks 1 and 3
    y_mail = Y_PF - 6.0
    comps.append(Component("prop_mail_1", "box", (150.0, 1.0, 74.0), "paper",
                           [Pose((-62.0, y_mail, FLOOR_Z + tM6))]))
    comps.append(Component("prop_mail_2", "box", (140.0, 1.0, 66.0), "paper",
                           [Pose((-48.0, y_mail - 4.0, FLOOR_Z + tM6))]))
    for i, x in ((0, HOOK_XS[0]), (1, HOOK_XS[2])):
        ry = Y_PF - 15.0
        rz = HOOK_Z + 2.0 - 11.0
        comps.append(Component(f"prop_keyring_{i + 1}", "torus", (11.0, 1.1), "brushed_alu",
                               [Pose((x, ry, rz), (90, 0, 0))]))
        if i == 0:
            comps.append(Component("prop_key_fob", "box", (22.0, 10.0, 46.0), "rubber",
                                   [Pose((x - 11.0, ry - 1.0, rz - 11.0 - 46.0), (0, 0, 6))]))
            comps.append(Component("prop_key_a", "box", (7.0, 2.0, 46.0), "brass",
                                   [Pose((x + 9.0, ry + 3.0, rz - 10.0 - 46.0), (0, 8, 0))]))
        else:
            for j, dx in enumerate((-6.0, 2.0)):
                comps.append(Component(f"prop_key_{i + 1}{j}", "box", (7.0, 2.0, 48.0), "brushed_alu",
                                       [Pose((x + dx, ry - j * 2.2, rz - 10.0 - 48.0), (0, -4 + 8 * j, 0))]))
                comps.append(Component(f"prop_keyhead_{i + 1}{j}", "cyl", (8.0, 2.0), "brushed_alu",
                                       [Pose((x + dx + 3.5, ry - j * 2.2 + 2.0, rz - 14.0), (90, 0, 0))]))

    W, H = 2 * ROOF_HW, Z_PEAK
    depth = -(Y_FRONT_BACK - tM6)
    summary = (f"Wall key holder shaped like a house, {W:.0f} W x {H:.0f} H x {depth:.0f} mm deep at the shelf "
               f"({W / 25.4:.1f} x {H / 25.4:.1f} x {depth / 25.4:.1f} in) plus 26 mm brass hooks. Walnut house panel "
               "with a gable roof and chimney, maple roofline trim, a tab-and-slot maple mail shelf and 4 solid-brass "
               f"peg hooks. Engraved \"{family.upper()} - EST. {est} - {address.upper()}\". Two hidden keyhole hangers.")

    hardware = [
        "4 x solid-brass straight peg hooks with wood-screw thread, about 25 mm projection, 8-12 mm diameter "
        "(catalog 'brass peg / pin hook' or 'brass coat peg, screw-in'); 1 spare in bulk orders",
        "2 x #8 x 1-1/4 in pan-head wood screws + 2 drywall anchors, for the keyhole hangers",
        "Wood glue (Titebond II), about 15 ml",
    ]
    asm = [
        "Unpack and lay out: the engraved walnut house panel, the maple roof trim, the 4 maple shelf parts "
        "(front, bottom, 2 ends) and 4 thin walnut strips (1 with keyholes, 1 with 2 pockets, 2 plain).",
        "Glue the maple roof trim on the front of the panel, its outer edge flush with the roof and chimney edge. "
        "Weight it flat for 30 minutes.",
        "Dry-fit the shelf first: push the 2 shelf ends and the shelf bottom into the panel slots from the front "
        "(their back tabs come out flush with the back of the panel), then press the front board over all the front "
        "tabs. When it all fits, take it apart, put a little glue on each tab and reassemble. Wipe off squeeze-out.",
        "Turn the holder face down on a towel. Glue the rear strips on the back: at the top, the spacer (2 pockets) "
        "on the panel, then the keyhole plate on it with the keyholes over the pockets, round ends DOWN. At the "
        "bottom, the 2 plain strips stacked, their 4 holes lined up with the hook holes (a toothpick through two "
        "holes keeps them aligned). Weight for 1 hour.",
        "Turn it face up and screw a brass peg hook into each of the 4 pilot holes by hand until its rosette sits "
        "on the walnut.",
        f"Hang it: drive 2 screws (with anchors in drywall) {2 * KH_X:.0f} mm apart and level, heads 3 mm out from "
        "the wall. Hook the keyholes over the screw heads and slide the holder down. Keys on the hooks, mail on the shelf.",
    ]

    notes = (
        "PRICE $59 retail is a guess for a personalised walnut/maple key holder with brass hooks. Bulk (B2B) "
        "guess: about $42 each at 10+, $36 at 50+. It needs a costing pass in costing.py / cost_model.xlsx.\n\n"
        "MATERIALS / SHEETS (305 x 508 mm): walnut ply 6.4 mm, 1 sheet per house (panel 310 x 285 mm; the "
        "offcut takes nothing useful at that size, so in bulk nest 1 panel per sheet); maple ply 6.4 mm, 1 sheet "
        "per kit (trim, shelf front, bottom, 2 ends); walnut ply 3.2 mm, about 1 sheet per 4 kits (4 strips "
        "220 x 36 / 220 x 32 mm each). Every part fits 305 x 508 mm with 8 mm margin.\n\n"
        "B2B / BULK ANGLE: this is a realtor closing gift. Agents and brokerages buy it by the dozen or by the "
        "quarter, one per closing, and the only thing that changes is the engraving on one part (the house "
        "panel): FAMILY, EST year and ADDRESS. Everything else (trim, shelf, strips, hardware bag, box) is identical "
        "and can be cut and packed in volume ahead of time. Sell it as a standing order: the realtor sends a buyer "
        "list after each month's closings, we send back proofs, the fabricator engraves the panels and ships. "
        "Optional upsell: the brokerage logo or the agent's name engraved on the hidden back of the panel (not on "
        "the front) as a small 'compliments of' line, and a gift box with a sleeve.\n\n"
        "CSV BATCH GENERATOR: `python kit_closing_key_holder.py --csv buyers.csv --name june-closings`. One buyer "
        "list goes in (columns family, est, address, optional order_id) and one file per home comes out: "
        "`batch/<name>/NNN_<family>-<house-no>__house_panel.svg` + `.dxf` (the engraved panel, ready for the "
        "fabricator), plus `batch_manifest.csv` listing each file, its text, and a warning when long text had to be "
        "shrunk, and the shared-part quantities (N x trim, shelf, strips) to cut from the standard files in this "
        "folder. Next step: the same command behind a web form or a Google Sheet so a realtor can paste their list.\n\n"
        "TEXT: three lines, all from `geom.FONTS['serif_book']`: the family name in small caps (big initials, as in "
        "the concept), 'EST. 2026' between two engraved rules (the concept's dashes), and the address. Each line "
        "auto-shrinks to fit the gable / body; names up to about 16 characters and addresses up to about 26 stay at "
        "full size. Engraved on the panel's front (top) face only.\n\n"
        "CONCEPT DIFFERENCES: the concept's decorative dark rectangles on the walnut edges and the roof trim are left "
        "out; the real tab ends on the shelf front (2 per end, 2 along the bottom) give the same look. The roof trim "
        "is flush with the walnut roof edge rather than slightly proud. Keys, fob and envelopes in the 3D model are "
        "display props, NOT part of the kit. Test cut first: the tab/slot fit in 6.4 mm maple (stock thickness "
        "varies) and how well the brass peg thread holds in 12.8 mm of ply.\n\n"
        "## Fulfilment / touch points\n\n"
        "| Step | Who | Notes |\n|---|---|---|\n"
        "| Cut + engrave the walnut 6.4 panel (per home), cut the maple 6.4 trim/shelf and walnut 3.2 strips | "
        "Fabricator (Pololu) | Send the `.svg` files. Engraving is the panel's front face only, no flipping. No "
        "stain or paint: the walnut / maple contrast is the stock. Mask the maple with transfer tape so it comes off "
        "clean. The non-personalised parts can be cut in bulk ahead of orders. |\n"
        "| Hardware bag: 4 brass peg hooks, 2 screws + anchors, glue | Hardware supplier / fabricator stock | All "
        "standard catalog items; the fabricator keeps pre-packed bags or a supplier drop-ships them. |\n"
        "| Pack: panel, trim, shelf parts, strips, hardware bag, QR assembly card in a flat box about 330 x 300 x 40 mm "
        "| Fabricator | For a realtor order, ship the whole batch in one carton to the realtor (they hand them over at "
        "closing). |\n"
        "| Personalised text, proof approval | Andrew -> realtor -> fabricator | `--csv` writes all the panel files "
        "and a manifest in one go; Andrew still checks spelling with the realtor. Idea to remove it: an order form "
        "where the realtor pastes the list, sees auto-made proofs (the proof PNG per row) and approves; the files "
        "then go straight to the fabricator. |\n"
        "| Assembly (glue trim, shelf, strips; screw in hooks; hang) | Customer (home buyer) | About 30 minutes plus "
        "glue time. Optional: Danish oil on the walnut, by the customer. Option for realtors who want it ready to "
        "hang: the fabricator assembles for a fee (their call, not Andrew's). |\n"
        "| First article / test cut | Andrew (once) | Check tab fit, hook hold and engraving legibility on walnut. "
        "After that only the per-batch proof needs him. |\n"
    )
    if fit < 0.999:
        notes += f"\nNOTE: the text was shrunk to {fit:.0%} to fit.\n"

    prod = Product(
        slug, "Closing Day Key Holder", 59, "home",
        summary, parts, components=comps, camera="wall", stand="wall", priority=1,
        hardware=hardware, assembly=asm,
        sample_text=f"{family.upper()} / EST. {est} / {address.upper()}",
        personalization="FAMILY (e.g. THE JOHNSONS), EST year, ADDRESS (street line). Bulk: one CSV row per home.",
        process_notes=notes,
    )
    prod._text_fit = fit
    return prod


@product
def closing_key_holder():
    return build()


# ------------------------------------------------------------------ CSV batch
def _tag(s):
    return "-".join("".join(c if c.isalnum() else " " for c in s.lower()).split())


def run_batch(csv_path, name=None):
    from export import _place, write_dxf, write_svg
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    name = name or _tag(os.path.splitext(os.path.basename(csv_path))[0])
    out = os.path.join(root, "06_Production_Files", SLUG, "batch", name)
    os.makedirs(out, exist_ok=True)
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]
    manifest = []
    for i, r in enumerate(rows, 1):
        fam, est, addr = r.get("family", ""), r.get("est", ""), r.get("address", "")
        if not (fam and est and addr):
            manifest.append({"row": i, "file": "", "family": fam, "est": est, "address": addr,
                             "text_scale": "", "status": "SKIPPED: family, est and address are all required"})
            continue
        try:
            prod = build(fam, est, addr)
        except RuntimeError as e:
            manifest.append({"row": i, "file": "", "family": fam, "est": est, "address": addr,
                             "text_scale": "", "status": f"ERROR: {e}"})
            continue
        panel = prod.parts[0]
        oid = _tag(r.get("order_id", "")) or f"{i:03d}"
        house_no = (addr.split() or [""])[0]
        base = f"{oid}_{_tag(fam)}-{_tag(house_no)}__house_panel"
        shape, eng, photo, opens, size = _place(panel)
        write_dxf(os.path.join(out, base + ".dxf"), shape, eng, photo, opens)
        write_svg(os.path.join(out, base + ".svg"), shape, eng, photo, opens, size,
                  title=f"Closing Day Key Holder - house_panel - {fam} / EST. {est} / {addr} - walnut 6.4 - qty 1")
        fit = prod._text_fit
        manifest.append({"row": i, "file": base + ".svg", "family": fam.upper(), "est": est, "address": addr.upper(),
                         "text_scale": f"{fit:.2f}",
                         "status": "OK" if fit >= 0.85 else "CHECK: long text shrunk, review the proof"})
    with open(os.path.join(out, "batch_manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["row", "file", "family", "est", "address", "text_scale", "status"])
        w.writeheader()
        w.writerows(manifest)
        n = sum(1 for m in manifest if m["file"])
        f.write(f"\n# shared parts for {n} kits (standard files in 06_Production_Files/{SLUG}/): "
                f"{n} x roof_trim, {n} x shelf_front, {n} x shelf_bottom, {2 * n} x shelf_end, "
                f"{n} x rear_keyhole_plate, {n} x rear_spacer, {2 * n} x rear_hook_strip; "
                f"{4 * n} brass peg hooks, {2 * n} screws + anchors\n")
    return out, manifest


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Closing key holder: one engraved panel file per home from a CSV")
    ap.add_argument("--csv", required=True, help="buyer list with columns family, est, address [, order_id]")
    ap.add_argument("--name", default=None, help="batch folder name (default: the CSV file name)")
    a = ap.parse_args()
    out, man = run_batch(a.csv, a.name)
    for m in man:
        print(f"{m['status'][:5]:6} {m['file'] or '-':60} {m['family']} / {m['address']}")
    print("->", out)
