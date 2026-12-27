"""Kit: Family name Advent calendar (concept round8 #65, `65-advent-calendar.png`).

A walnut house with 24 numbered birch drawers, a thick two-layer white acrylic snowy
roof and a birch roof sign engraved with the family name. Flat-pack, customer-assembled.

FIX 2026-10-29 (audit 2 #68: 154 pieces / ~2 h assembly, thin snow edge). Old module:
_replaced/kit_advent_calendar_pre_fix.py. Drawers are 2-piece slide-in trays (front + floor) instead
of 5-panel boxes, the hidden egg-crate grid is birch 3 mm, the feet are gone (felt pads on the base),
the roof is two full white layers with 16 mm scalloped barge boards, maple -> birch, one vendor
(Ponoko). 78 pieces, about 45 min.

  carcass  walnut 6.4 mm. Back wall (house outline with gable) finger-jointed to two side
           walls. Inside, an egg-crate grid: 7 identical horizontal plates (floor, 5 shelves,
           ceiling) cross-halved with 3 vertical dividers (plates slotted from the back,
           dividers from the front). Plate ends tab through the side walls (the visible tab
           ends on the sides, as in the concept), plate and divider backs tab through the back
           wall, and the walls' bottom tabs drop into a walnut base plate (felt pads underneath).
  fascia   walnut 3.2 mm house-shaped front frame with 24 drawer openings, an arched window
           and gable tabs. The customer glues it onto the grid's front edges (a stacked layer).
  drawers  24 slide-in trays (birch 3 mm): a numbered front (half-round finger pull in its top
           edge, two notches in its bottom edge) + one shared floor whose two tabs press into the
           notches. The cell (shelf, dividers, back wall) is the drawer's box.
  roof     layered: white acrylic structural panels (gable tabs pass through their slots,
           lift-off fit) under white acrylic snow layers with a scalloped drip edge, white
           scalloped barge boards on the front gable, a 2-layer walnut chimney with a white cap.
  front    birch sign "THE GARCIA FAMILY", 4 green acrylic trees, white opal window pane lit by a
           bought-in battery LED fairy-light string in the attic.

Drawer clearances (designed, per side): 0.75 mm left/right, 1.5 mm on top, 0.5 mm behind
the drawer when its front is flush with the fascia. Slots are +0.15 mm (SLOT_CLEARANCE);
roof slots get +0.3 mm more so the roof lifts off to reach the light switch.

Engraving is on the top face only (drawer fronts and sign, both facing the viewer).
Change FAMILY (or call advent_calendar(name=...)) and re-run.

World axes: X right, -Y toward the viewer, Z up (top of the base plate = 0).
"""
import math

from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import geom as G
from model import MATERIALS, SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

# ---------------------------------------------------------------- materials
# FIX 2026-10-29 (audit 2 #68): all-Ponoko sourcing. Two acrylic colours only (white + green, both Ponoko
# stock 3 mm); maple -> birch; hidden grid in birch 3 mm.
MATERIALS.setdefault("acrylic_snow_3", dict(
    t=3.0, label='Cast acrylic, white 3 mm (Ponoko stock colour; opal, lets the LED glow through)',
    render="cream", laser=True))
MATERIALS.setdefault("acrylic_green_3", dict(
    t=3.0, label='Cast acrylic, green 3 mm (Ponoko stock colour)', render="forest_photo", laser=True))

W6, W3, M3, G6 = "walnut_6", "walnut_3", "birch_3", "birch_3"
FROST, WHITE, GREEN = "acrylic_snow_3", "acrylic_snow_3", "acrylic_green_3"
T6, T3, TM = MATERIALS[W6]["t"], MATERIALS[W3]["t"], MATERIALS[M3]["t"]
TG = MATERIALS[G6]["t"]              # hidden egg-crate grid (plates + dividers), birch 3 mm
TR, TS = MATERIALS[FROST]["t"], MATERIALS[WHITE]["t"]
C = SLOT_CLEARANCE

FAMILY = "THE GARCIA FAMILY"

# ---------------------------------------------------------------- grid / carcass (mm)
COLS, ROWS = 4, 6
CW, CH, CD = 56.0, 44.0, 80.0        # clear drawer cell: width, height, depth
FZ = 10.0                            # floor plate bottom above the base
HEADER = 34.0                        # band above the ceiling plate (sign) up to the eaves
PITCH_DEG = 35.0
OV, OVY = 8.0, 8.0                   # roof overhang at the eaves / past the gables
DRIP = 7.0                           # snow layer reaches this far past the roof eave
LIFT = 0.3                           # extra roof-slot clearance (lift-off roof)
GTAB_W = 14.0

IW = COLS * CW + (COLS - 1) * TG     # interior width 243.2
W = IW + 2 * T6                      # carcass width 256
GRID_H = ROWS * CH + (ROWS - 1) * TG  # 296
Z_FLOOR_TOP = FZ + TG                # 16.4, bottom row running surface
Z_CEIL = Z_FLOOR_TOP + GRID_H        # 312.4, ceiling plate bottom
HW = Z_CEIL + TG + HEADER            # 352.8, eave height (side wall top)
P = math.radians(PITCH_DEG)
APEX = HW + W / 2 * math.tan(P)
YF = -(T3 + CD + T6) / 2 + T3        # front face of grid / sides (fascia behind it is in front)
YFF = YF - T3                        # fascia front face (= drawer fronts)
YB = YF + CD                         # back wall inner face
YBO = YB + T6                        # back wall outer face
SIDE_D = CD + T6                     # side wall depth (incl. the back finger joint)
DEPTH = YBO - YFF                    # 89.6

# drawers
DCL, DTOP, DBACK = 0.75, 1.5, 0.5    # side / top / back clearances
DW, DH = CW - 2 * DCL, CH - DTOP     # 54.5 x 42.5
DD = T3 + CD - DBACK                 # 82.7 deep, front flush with the fascia
PULL_R = 9.0

BASE_L, BASE_D = W + 24.0, DEPTH + 24.0


def plate_z(r):
    """Bottom z of horizontal plate r (0 = floor ... 6 = ceiling)."""
    return FZ + r * (CH + TG)


def cell_x(c):
    return -IW / 2 + c * (CW + TG)


def row_z(r_from_bottom):
    return Z_FLOOR_TOP + r_from_bottom * (CH + TG)


def divider_x(j):
    return -IW / 2 + (j + 1) * CW + j * TG


PLATE_TAB_Y = (20.0, 60.0)           # end tabs (into the sides), from the grid front
PLATE_TAB_W = 16.0
BACK_TAB_X = (cell_x(0) + CW / 2, cell_x(COLS - 1) + CW / 2)   # plate back tabs (world x)
DIV_TAB_ROWS = (1, 4)


def mortise(cx, cy, w, h):
    return box(cx - w / 2 - C / 2, cy - h / 2 - C / 2, cx + w / 2 + C / 2, cy + h / 2 + C / 2)


# ================================================================ carcass parts
def grid_plate():
    """Floor / shelf / ceiling (7 identical). Local x = world x + IW/2, y = world y - YF."""
    g = G.rect(IW, CD)
    tabs = []
    for ty in PLATE_TAB_Y:
        tabs += [G.rect(T6 + 0.01, PLATE_TAB_W, -T6, ty - PLATE_TAB_W / 2),
                 G.rect(T6 + 0.01, PLATE_TAB_W, IW - 0.01, ty - PLATE_TAB_W / 2)]
    for bx in BACK_TAB_X:
        tabs.append(G.rect(PLATE_TAB_W, T6 + 0.01, bx + IW / 2 - PLATE_TAB_W / 2, CD - 0.01))
    g = unary_union([g] + tabs)
    slots = [G.rect(TG + C, CD / 2 + 1, divider_x(j) + IW / 2 - C / 2, CD / 2) for j in range(COLS - 1)]
    return g.difference(unary_union(slots))


def divider():
    """Vertical divider (3 identical). Local x = world y - YF, local y = world z - FZ."""
    Hd = Z_CEIL + TG - FZ
    g = G.rect(CD, Hd)
    tabs = [G.rect(T6 + 0.01, 16.0, CD - 0.01, row_z(ROWS - 1 - r) + CH / 2 - 8 - FZ) for r in DIV_TAB_ROWS]
    g = unary_union([g] + tabs)
    slots = [G.rect(CD / 2 + 1, TG + C, -1, plate_z(r) - FZ - C / 2) for r in range(ROWS + 1)]
    return g.difference(unary_union(slots))


def side_wall():
    """Left/right side wall (identical). Local x = world y - YF (0 = front edge), y = world z."""
    edges = {"u0": None, "u1": False, "v0": None, "v1": None}
    corners = {("u0", "v0"): True, ("u0", "v1"): True, ("u1", "v0"): False, ("u1", "v1"): False}
    g = G.finger_panel(SIDE_D, HW, T6, edges, corners)
    g = unary_union([g] + [G.rect(20, T6 + 0.01, u - 10, -T6) for u in (20.0, 60.0)])
    m = [mortise(ty, plate_z(r) + TG / 2, PLATE_TAB_W, TG) for r in range(ROWS + 1) for ty in PLATE_TAB_Y]
    return g.difference(unary_union(m))


def gable_tabs(width, eave_z, apex_z, th):
    """One roof tab on each sloped gable edge (rising th above the roof underside)."""
    s_edge = (width / 2) / math.cos(P)
    st = s_edge * 0.45
    out = []
    for sgn in (1, -1):
        ex = width if sgn == 1 else 0.0
        d = (-math.cos(P) * sgn, math.sin(P))
        n = (math.sin(P) * sgn, math.cos(P))
        Pp = (ex + d[0] * st, eave_z + d[1] * st)
        a = (Pp[0] - d[0] * GTAB_W / 2 - n[0] * 0.5, Pp[1] - d[1] * GTAB_W / 2 - n[1] * 0.5)
        b = (Pp[0] + d[0] * GTAB_W / 2 - n[0] * 0.5, Pp[1] + d[1] * GTAB_W / 2 - n[1] * 0.5)
        c = (b[0] + n[0] * (th + 0.5), b[1] + n[1] * (th + 0.5))
        e = (a[0] + n[0] * (th + 0.5), a[1] + n[1] * (th + 0.5))
        out.append(Polygon([a, b, c, e]))
    return out, st


def house_outline():
    tri = Polygon([(0, HW - 0.01), (W, HW - 0.01), (W / 2, APEX)])
    return tri


def back_wall():
    """Local x = world x + W/2, local y = world z."""
    edges = {"u0": True, "u1": True, "v0": None, "v1": None}
    corners = {(a, b): True for a in ("u0", "u1") for b in ("v0", "v1")}
    g = G.finger_panel(W, HW, T6, edges, corners)
    tabs, _ = gable_tabs(W, HW, APEX, TR)
    bt = [G.rect(24, T6 + 0.01, x - 12, -T6) for x in (W / 2 - 64, W / 2 + 64)]
    g = unary_union([g, house_outline()] + tabs + bt)
    m = []
    for r in range(ROWS + 1):
        for bx in BACK_TAB_X:
            m.append(mortise(bx + W / 2, plate_z(r) + TG / 2, PLATE_TAB_W, TG))
    for j in range(COLS - 1):
        for r in DIV_TAB_ROWS:
            m.append(mortise(divider_x(j) + TG / 2 + W / 2, row_z(ROWS - 1 - r) + CH / 2, TG, 16.0))
    return g.difference(unary_union(m))


WIN_W, WIN_H, WIN_Z = 34.0, 46.0, HW + 16.0


def window_opening():
    x0 = W / 2 - WIN_W / 2
    o = G.arch_top(WIN_W, WIN_H, x0, WIN_Z, rise=WIN_W / 2)
    bars = unary_union([G.rect(3.0, WIN_H + 2, W / 2 - 1.5, WIN_Z - 1),
                        G.rect(WIN_W + 2, 3.0, x0 - 1, WIN_Z + WIN_H - WIN_W / 2 - 3.0)])
    return o.difference(bars)


def fascia():
    """Front frame. Local x = world x + W/2, local y = world z."""
    g = unary_union([G.rect(W, HW), house_outline()])
    tabs, _ = gable_tabs(W, HW, APEX, TR)
    bt = [G.rect(24, T6 + 0.01, x - 12, -T6) for x in (W / 2 - 64, W / 2 + 64)]
    g = unary_union([g] + tabs + bt)
    holes = [G.rect(CW, CH, cell_x(c) + W / 2, row_z(r)) for c in range(COLS) for r in range(ROWS)]
    return g.difference(unary_union(holes + [window_opening()]))


# ================================================================ roof
def roof_numbers():
    c, s = math.cos(P), math.sin(P)
    s_edge = (W / 2) / c
    SL = OV + s_edge
    SR = SL + TR / math.sin(2 * P)
    E_R = (W / 2 + OV * c, HW - OV * s)
    E_L = (-W / 2 - OV * c, HW - OV * s)
    nR, dR = (s, c), (-c, s)
    nL, dL = (-s, c), (c, s)
    A = (0.0, APEX)
    dot = lambda u, v: u[0] * v[0] + u[1] * v[1]
    O_L = (E_L[0] + TR * nL[0] - DRIP * dL[0], E_L[1] + TR * nL[1] - DRIP * dL[1])
    k = TR / math.sin(2 * P)
    Q1 = (A[0] + k * dR[0], A[1] + k * dR[1])
    SLs = dot((Q1[0] - O_L[0], Q1[1] - O_L[1]), dL)
    O_R = (E_R[0] + TR * nR[0] - DRIP * dR[0], E_R[1] + TR * nR[1] - DRIP * dR[1])
    se = (TR + TS - TR * math.cos(2 * P)) / math.sin(2 * P)
    X = (A[0] + TR * nR[0] + se * dR[0], A[1] + TR * nR[1] + se * dR[1])
    SRs = dot((X[0] - O_R[0], X[1] - O_R[1]), dR)
    return dict(SL=SL, SR=SR, E_R=E_R, E_L=E_L, O_L=O_L, O_R=O_R, SLs=SLs, SRs=SRs, s_edge=s_edge)


LR = DEPTH + 2 * OVY


def roof_panel(right):
    R = roof_numbers()
    S = R["SR"] if right else R["SL"]
    _, st = gable_tabs(W, HW, APEX, TR)
    v = OV + st
    cl = C + LIFT
    # u runs +Y (right panel) or -Y (left panel) from the panel's start edge
    walls = [(OVY, T3), (OVY + DEPTH - T6, T6)] if right else [(OVY, T6), (OVY + DEPTH - T3, T3)]
    slots = [box(u0 - cl / 2, v - GTAB_W / 2 - cl / 2, u0 + th + cl / 2, v + GTAB_W / 2 + cl / 2)
             for u0, th in walls]
    return G.rect(LR, S).difference(unary_union(slots))


def snow_panel(right):
    R = roof_numbers()
    S = R["SRs"] if right else R["SLs"]
    L = LR + 4.0
    body = G.rect(L, S - DRIP, 0, DRIP)
    drips = []
    pitch, r = 8.0, 4.2
    n = int(L // pitch)
    off = (L - n * pitch) / 2
    for i in range(n + 1):
        u = off + i * pitch
        low = (0.0, 2.2, 1.0)[i % 3]
        drips.append(unary_union([G.circle(u, low + r, r, 24),
                                  G.rect(2 * r, DRIP - low - r + 0.5, u - r, low + r)]))
    g = unary_union([body] + drips).intersection(G.rect(L, S))
    return g.buffer(0.3).buffer(-0.3)


def barge_board(right=True):
    """White scalloped edging under the front gable's sloped edge (fascia coords)."""
    s_edge = (W / 2) / math.cos(P)
    Lb = s_edge + OV - 1.0
    depth, r = 16.0, 5.5
    band = G.rect(Lb, depth - r, 0, -(depth - r))
    n = int(Lb // 11.0)
    sc = [G.circle(5.5 + 11.0 * i, -(depth - r), r, 24) for i in range(n)]
    g = unary_union([band] + sc).intersection(G.rect(Lb, depth + 1, 0, -depth - 0.5))
    g = affinity.translate(g, 0, -0.2)                 # 0.2 mm under the roof
    # rotate so +x runs down the right slope from the apex
    g = affinity.rotate(g, -PITCH_DEG, origin=(0, 0))
    g = affinity.translate(g, W / 2, APEX)
    g = g.intersection(G.rect(W, APEX + 5, W / 2, 0))
    g = g.buffer(0)
    if not right:
        g = affinity.scale(g, -1, 1, origin=(W / 2, 0))
    return g


def roof_top_z(x):
    """World z of the snow top surface at world x on the right slope."""
    return HW + (W / 2 - abs(x)) * math.tan(P) + (TR + TS) / math.cos(P)


CHIM_X0, CHIM_W, CHIM_ABOVE, CHIM_Y = 44.0, 24.0, 24.0, 6.0


def chimney_shape():
    x0, x1 = CHIM_X0, CHIM_X0 + CHIM_W
    ztop = roof_top_z(x0) + CHIM_ABOVE
    pts = [(x0, ztop), (x1, ztop)]
    for k in range(21):
        x = x1 - (x1 - x0) * k / 20
        pts.append((x, roof_top_z(x) - 0.05))
    return Polygon(pts), ztop


# ================================================================ decorations
def tree_shape(H, Wt):
    tiers = [(0.18, 1.00, 0.55), (0.40, 0.78, 0.78), (0.62, 0.52, 1.00)]
    trunk = G.rect(Wt * 0.22, H * 0.2, -Wt * 0.11, 0)
    g = unary_union([trunk] + [Polygon([(-w * Wt / 2, y0 * H), (w * Wt / 2, y0 * H), (0, y1 * H)])
                               for y0, w, y1 in tiers])
    g = g.buffer(0.4, quad_segs=4).buffer(-0.4, quad_segs=4)
    minx, miny = g.bounds[:2]
    return affinity.translate(g, -minx, -miny)


def sign_shape(name):
    w, h = 164.0, 26.0
    plate = G.rrect(w, h, h / 2)
    eng = G.text(name.upper(), "serif_book", 10.0, w / 2, h / 2 - 5.0, "center", tracking=0.9,
                 max_w=w - 30)
    eng = unary_union([eng, G.border_line(w, h, 2.2, 0.6, r=h / 2 - 2.2)])
    return plate, eng, w, h


# ================================================================ drawer part set (FIX: 2 pieces each)
# Was a 5-panel finger-jointed box (120 pieces, ~60 min). Now a slide-in tray: the numbered front and a
# floor whose two front tabs press into two notches in the front's bottom edge (a dot of glue). The cell
# itself (shelf below, dividers either side, back wall behind) is the drawer box.
FL_TAB_W, FL_TAB_X = 12.0, (10.0, DW - 22.0)
FL_W = DW - 2.0                       # floor 1 mm narrower each side than the front
FL_D = DD - TM                        # floor behind the front, to the back clearance


def drawer_front():
    g = G.rect(DW, DH).difference(G.circle(DW / 2, DH, PULL_R, 48))
    notches = [box(x - C / 2, -1, x + FL_TAB_W + C / 2, TM + C) for x in FL_TAB_X]
    return g.difference(unary_union(notches))


def drawer_floor():
    g = G.rect(FL_W, FL_D, 1.0, 0)            # local x = front x, y = depth behind the front's back face
    tabs = [G.rect(FL_TAB_W, TM + 0.01, x, -TM) for x in FL_TAB_X]
    g = unary_union([g] + tabs)
    return affinity.translate(g, 0, TM)       # y = 0 at the front face


def drawer_number(n):
    return G.text(str(n), "serif_book", 14.0, DW / 2, 11.0, "center", tracking=0.4)


def drawer_slots():
    """(number, x0, z0) for the 24 drawers, 1-4 across the top row."""
    out = []
    for k in range(COLS * ROWS):
        r_top, c = divmod(k, COLS)
        out.append((k + 1, cell_x(c) + DCL, row_z(ROWS - 1 - r_top)))
    return out


def drawer_parts():
    parts = []
    slots = drawer_slots()
    front = drawer_front()
    for n, x0, z0 in slots:
        parts.append(Part(f"drawer_front_{n:02d}", M3, front, engrave=drawer_number(n),
                          poses=[Pose((x0, YFF + TM, z0), (90, 0, 0))],
                          note=f"Drawer {n} front: number engraved on the top face, finger pull cut in the top edge, "
                               "two notches in the bottom edge take the floor tabs"))
    parts.append(Part("drawer_floor", M3, drawer_floor(),
                      poses=[Pose((x0, YFF, z0), (0, 0, 0)) for _, x0, z0 in slots],
                      note="Shared drawer floor (one per drawer): its two tabs press into the front's notches"))
    return parts


# ================================================================ product
PITCH = (
    "## The pitch\n\n"
    "**Twenty-four little doors to Christmas, with their name on the roof.** A walnut house with a snowy "
    "white roof, a glowing attic window and 24 birch drawers, each one numbered and big enough for a "
    "chocolate, a note or a tiny toy. The family name sits on the roof sign, so it is theirs from the first "
    "glance, and it comes out of the box every December for the next twenty years.\n\n"
    "- **The ritual, every day.** Kids open a drawer each morning from December 1st; parents refill it at "
    "night. It is the most-used decoration in the house for 24 days straight.\n"
    "- **Heirloom, not cardboard.** Real walnut and birch, laser-engraved numbers that never peel, and "
    "drawers designed to slide freely year after year. Nothing to throw away on December 25th.\n"
    "- **It glows.** A battery LED string in the attic lights the arched window and glows through the snowy roof, "
    "so it doubles as an evening night-light on the mantel.\n"
    "- **Built together.** It arrives as engraved flat boards; building the house and clicking the 24 "
    "drawers together is a relaxed family evening in late November (about 45 minutes, no tools).\n"
    "- **Personal in one line.** Any family name on the sign (\"THE GARCIA FAMILY\", \"THE KIMS\", "
    "\"GRANDMA'S HOUSE\").\n"
    "- **Gift timing.** Sells from October: the people buying it are planning ahead for December 1st, "
    "so it is the hero product for the Christmas pre-season and the ideal anchor for an email or ad push.\n\n")


def touch_points(sheets):
    return (
        "\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n"
        f"| Cut + engrave all parts ({sheets}); engraving on the top face only; parts left in the sheet on "
        "small tabs and packed flat | Fabricator (Ponoko, one order) | No sanding, staining or gluing by us. "
        "Only the sign changes per order; every other sheet is identical and can be cut in batches for stock |\n"
        "| Battery LED fairy-light string, 1 oz wood glue, 4 felt pads | Hardware supplier (catalog) | "
        "Pre-counted bag per kit |\n"
        "| Assembly (about 45 min: 24 two-piece drawers ~ 10 min, house ~ 25 min, 10 min glue time) | Customer | "
        "Printed card + QR to the Blender assembly video |\n"
        "| Per-order name: edit FAMILY, run `python run_kits.py advent-calendar`, proof and send the sign SVG | "
        "Andrew | Remove it with the shared order form: it writes the name, runs the generator and emails "
        "the sign SVG + proof PNG to the fabricator |\n"
        "| Pairing the hardware bag with the sheets | Andrew (until the fabricator stocks the bags) | Remove it: "
        "the supplier ships labelled bags to the fabricator in bulk, or straight to the customer |\n"
        "| First article / test cut (drawer floor tabs in the front notches, drawer slide fit, egg-crate slots, plate tabs in the sides, "
        "roof lift-off fit) | Andrew (once) | Fold into the batched tolerance-comb test order for all kits |\n\n"
        "No stain or paint by anyone. Optional (customer): rub paste wax on the drawer floors and the shelf "
        "tops for an even smoother slide.")


@product
def advent_calendar(name=FAMILY):
    parts, comps = [], []
    # ---- base (felt pads directly under it; the 4 glued feet were dropped in the FIX)
    cuts = []
    for x in (-W / 2 + T6 / 2, W / 2 - T6 / 2):                       # side wall tabs
        for u in (20.0, 60.0):
            cuts.append(mortise(x, YF + u, T6, 20.0))
    for x in (-64.0, 64.0):
        cuts.append(mortise(x, YB + T6 / 2, 24.0, T6))                 # back wall tabs
        cuts.append(mortise(x, YFF + T3 / 2, 24.0, T3))                # fascia tabs
    base = G.rrect(BASE_L, BASE_D, 5.0).difference(
        affinity.translate(unary_union(cuts), BASE_L / 2, BASE_D / 2))
    parts.append(Part("base", W6, base, poses=[Pose((-BASE_L / 2, -BASE_D / 2, -T6), (0, 0, 0))],
                      note="Walls, back and fascia drop their bottom tabs into it"))
    # ---- carcass
    parts.append(Part("back_wall", W6, back_wall(), poses=[Pose((-W / 2, YBO, 0), (90, 0, 0))],
                      note="House-shaped back; finger joints to the sides, mortises for the grid tabs"))
    parts.append(Part("side_wall", W6, side_wall(),
                      poses=[Pose((x, YF, 0), (90, 0, 90)) for x in (-W / 2, W / 2 - T6)],
                      note="Left and right identical; the 14 plate-tab ends show on each side"))
    parts.append(Part("grid_plate", G6, grid_plate(),
                      poses=[Pose((-IW / 2, YF, plate_z(r)), (0, 0, 0)) for r in range(ROWS + 1)],
                      note="Floor, 5 shelves and ceiling are the same part"))
    parts.append(Part("divider", G6, divider(),
                      poses=[Pose((divider_x(j), YF, FZ), (90, 0, 90)) for j in range(COLS - 1)],
                      note="Slides into the plates from the back (egg-crate)"))
    parts.append(Part("fascia", W3, fascia(), poses=[Pose((-W / 2, YF, 0), (90, 0, 0))],
                      note="Glued onto the grid front edges; 24 drawer openings + arched window"))
    # window pane behind the fascia
    wx0 = W / 2 - WIN_W / 2 - 5
    parts.append(Part("window_pane", FROST, G.rrect(WIN_W + 10, WIN_H + 10, 3.0),
                      poses=[Pose((-W / 2 + wx0, YF + TR, WIN_Z - 5), (90, 0, 0))],
                      note="White opal acrylic; glue behind the arched window (inside face of the fascia)"))
    # ---- roof
    R = roof_numbers()
    c, s = math.cos(P), math.sin(P)
    pd = PITCH_DEG
    parts.append(Part("roof_right", FROST, roof_panel(True),
                      poses=[Pose((R["E_R"][0], YFF - OVY, R["E_R"][1]), (pd, 0, 90))],
                      note="White acrylic snow base layer; laps over the left panel at the ridge; lifts off its gable tabs"))
    parts.append(Part("roof_left", FROST, roof_panel(False),
                      poses=[Pose((R["E_L"][0], YBO + OVY, R["E_L"][1]), (pd, 0, -90))],
                      note="White acrylic snow base layer; goes on first"))
    parts.append(Part("snow_right", WHITE, snow_panel(True),
                      poses=[Pose((R["O_R"][0], YFF - OVY - 2, R["O_R"][1]), (pd, 0, 90))],
                      note="Glue on the right roof panel, drips hanging over the eave"))
    parts.append(Part("snow_left", WHITE, snow_panel(False),
                      poses=[Pose((R["O_L"][0], YBO + OVY + 2, R["O_L"][1]), (pd, 0, -90))],
                      note="Glue on the left roof panel, drips hanging over the eave"))
    for right in (True, False):
        g = barge_board(right)
        minx, miny = g.bounds[:2]
        parts.append(Part(f"barge_{'right' if right else 'left'}", WHITE, affinity.translate(g, -minx, -miny),
                          poses=[Pose((-W / 2 + minx, YFF, miny), (90, 0, 0))],
                          note="Scalloped snow edging; glue on the fascia right under the roof edge"))
    chs, ztop = chimney_shape()
    minx, minz = chs.bounds[0], chs.bounds[1]
    parts.append(Part("chimney", W6, affinity.translate(chs, -minx, -minz),
                      poses=[Pose((minx, CHIM_Y + k * T6, minz), (90, 0, 0)) for k in (0, 1)],
                      note="Glue the two layers together, then onto the right snow layer"))
    cw = CHIM_W + 4
    parts.append(Part("chimney_cap", WHITE, G.rrect(cw, 2 * T6 + 4, 1.5),
                      poses=[Pose((CHIM_X0 - 2, CHIM_Y - T6 - 2, ztop), (0, 0, 0))],
                      note="Snow cap: glue on top of the chimney"))
    # ---- front decorations (on the fascia front face)
    plate, eng, sw, sh = sign_shape(name)
    parts.append(Part("roof_sign", M3, plate, engrave=eng,
                      poses=[Pose((-sw / 2, YFF, HW - sh / 2), (90, 0, 0))],
                      note="Family name engraved on the top face; glue centred on the fascia under the window"))
    tz = HW + sh / 2 + 1.5
    for key, H, Wt, xs in (("tree_large", 34.0, 22.0, (-31.0, 31.0)), ("tree_small", 22.0, 16.0, (-54.0, 54.0))):
        g = tree_shape(H, Wt)
        gw = g.bounds[2]
        parts.append(Part(key, GREEN, g, poses=[Pose((x - gw / 2, YFF, tz), (90, 0, 0)) for x in xs],
                          note="Glue on the fascia above the sign, either side of the window"))
    # ---- drawers
    parts += drawer_parts()
    # ---- components
    comps.append(Component("led_battery_box", "box", (62, 30, 18), "black_metal",
                           [Pose((-31, -15, Z_CEIL + TG))]))
    comps.append(Component("led_string_glow", "box", (WIN_W, 2, 30), "cream",
                           [Pose((-WIN_W / 2, YF + TR + 1, WIN_Z + 2))]))
    comps.append(Component("felt_pad", "cyl", (6.0, 1.5), "rubber",
                           [Pose((sx * (BASE_L / 2 - 15), sy * (BASE_D / 2 - 15), -T6 - 1.5))
                            for sx in (-1, 1) for sy in (-1, 1)]))

    ridge = R["O_R"][1] + R["SRs"] * s + TS * c          # right snow layer's top corner at the ridge
    height = max(ztop + TS, ridge) + T6
    width = max(BASE_L, 2 * (W / 2 + (OV + DRIP) * c + 4))
    sheets = ("walnut 6.4 mm x 2, walnut 3.2 mm x 1, birch 3 mm x 4, white acrylic 3 mm x 2, "
              "green acrylic 3 mm offcut (trees), all 12 x 20 in, all from Ponoko")
    n_pieces = sum(p.qty for p in parts)
    return Product(
        "advent-calendar", "Family Name Advent Calendar House", 189, "seasonal",
        f"Walnut house Advent calendar, about {width:.0f} x {BASE_D:.0f} x {height:.0f} mm "
        f"({width / 25.4:.1f} x {BASE_D / 25.4:.1f} x {height / 25.4:.1f} in) to the roof ridge. "
        f"24 numbered birch slide-in drawers ({DW:.1f} x {DD:.1f} x {DH:.1f} mm cells) in a slot-together grid "
        f"inside a walnut house; "
        f"thick two-layer white acrylic snowy roof, glowing attic window, birch roof sign "
        f"engraved \"{name}\". {n_pieces} flat pieces, customer-assembled.",
        parts, components=comps, priority=1, camera="front_3q", stand="table",
        hardware=[
            "1 x warm-white micro LED fairy-light string, about 2 m / 20 LEDs, 2 x AA battery box with "
            "6 h timer (sits in the attic; the window and the snowy roof glow)",
            "4 x self-adhesive felt pads, 12 mm round (under the base corners)",
            "Wood glue, 1 oz (fascia, drawer floors, roof layers, chimney, sign, trees, window pane)",
        ],
        assembly=[
            "Drawers first (24 times, same floor each time): stand a numbered front face down, finger pull "
            "away from you, put a dot of glue in each of the two notches in its bottom edge and press a drawer "
            "floor's two tabs into them so the floor stands square behind the front. Line them up to dry.",
            "Grid: lay the 7 identical walnut plates in a row, slots toward you. Slide each of the 3 dividers "
            "in from the back so its front-edge slots cross the plates' back-edge slots (egg-crate). Square it up: "
            "one plate is the floor, one the ceiling, five are shelves.",
            "Back: press the house-shaped back wall onto the tabs at the back of the plates and dividers "
            "(gable on top).",
            "Sides: push a side wall onto each end so the plate tabs pass through its 14 mortises and its back edge "
            "finger joints lock into the back wall. Tap home.",
            "Base: stick a felt pad under each corner of the base plate. "
            "Stand the carcass on the base so the side and back wall bottom tabs drop into their slots.",
            "Fascia: run a thin bead of wood glue along the front edges of the grid, plates and side walls, "
            "drop the fascia's bottom tabs into the front slots of the base and press it on (drawer openings "
            "line up with the cells). Glue the white window pane behind the arched window from inside. "
            "Wipe off any squeeze-out in the openings so the drawers slide. Leave 15 min.",
            "Front: glue the birch sign (THE family name) centred under the window, the two large trees beside the "
            "window and the two small trees outside them, and the white scalloped barge boards right under the "
            "two sloped edges of the front gable.",
            "Roof: glue each scalloped white snow layer onto its plain white roof panel (drips hanging past the lower edge, "
            "slots covered). Glue the two walnut chimney layers together and onto the right roof's snow near the "
            "back; glue the white cap on top.",
            "Light: switch the LED string's battery box on (timer mode) and lay it on the ceiling plate in the attic, "
            "with the LEDs gathered behind the window and spread under the roof.",
            "Lay the left roof on (gable tabs through its slots), then the right roof, which laps over the left at "
            "the ridge. The roof just lifts off to reach the battery box.",
            "Slide the drawers into their cells, 1-4 across the top row down to 21-24 at the bottom. Fill and enjoy.",
        ],
        sample_text=name,
        personalization="Family name on the roof sign (top face; shrinks to fit about 134 mm, about 20 "
                        "characters at full size)",
        process_notes=(
            PITCH +
            "## Production notes\n\n"
            "FIX 2026-10-29 (audit 2 #68, make risk High: 154 pieces, ~2 h of customer assembly, thin snow edge, "
            "maple + three acrylic types). Changes: (1) the 24 drawers are 2-piece slide-in trays (numbered front + "
            "one shared floor whose two tabs press into notches in the front's bottom edge) instead of 5-panel "
            "finger-jointed boxes: 120 drawer pieces -> 48; the cell itself (shelf, dividers, back wall) is the "
            "drawer's box, so nothing falls out sideways. (2) The 4 glued feet are gone (felt pads under the base). "
            f"Total {n_pieces} pieces (was 154), about 45 min of assembly (was ~2 h). (3) Snow: both roof layers are "
            "now white acrylic (6 mm of white at the gable edge instead of a 3 mm white skin on frosted) and the "
            "scalloped barge boards are 16 mm deep (were 9 mm), so the front reads as thick snow like the concept. "
            "(4) Maple -> birch 3 mm (drawers, sign); the hidden egg-crate grid (7 plates, 3 dividers) is birch 3 mm "
            "instead of walnut 6.4 (the fascia covers its front edges). From the front it looks the same as before "
            "except the thicker snow; the drawers are a touch paler (birch, not maple). "
            "Vendor split: everything goes to Ponoko in one order. Walnut (house shell, fascia, base, chimney) is "
            "not stocked at Pololu; birch ply and the two acrylic colours (white, green: both Ponoko 3 mm stock) "
            "are on the same Ponoko order, so there is one shipment and no colour vendor. No UV print needed. "
            "Nothing is painted, stained or solvent-glued by anyone. "
            "PRICE: kept at $189 (a guess; wooden drawer Advent calendars retail about $60-200). At the costing.py "
            "rates (unverified $0.15-0.25 per inch of cut + $1/sq in engraving, Ponoko assumed equal) the fix cut "
            "the fabrication estimate from about $545 to about $328 (+ $12 LED string/felt/glue/box + card fee = "
            "about $346, -83% margin; the old build was -198%). The cost is almost all cut length (24 drawer "
            "openings, 24 fronts, 24 floors, egg-crate slots), so 50% at these rates would need about $690, which "
            "would not sell. Get a real Ponoko quote (it prices by machine time, usually well below these per-inch "
            "estimates) before listing; if it comes in high, the next cut is a 16-drawer (4 x 4) version. "
            f"Sheets (12 x 20 in): {sheets}. Largest parts: back wall and fascia, "
            f"{W:.0f} x {APEX + T6 + TR:.0f} mm, inside the 305 x 508 mm sheet and Ponoko's 295 x 508 mm walnut. "
            "Drawer clearances: 0.75 mm each side, 1.5 mm on top, 0.5 mm behind; drawer front flush with the "
            "fascia. The egg-crate and tab slots are +0.15 mm; the roof slots +0.45 mm so it lifts off. "
            "All engraving is on the top face only (drawer fronts and the sign). The finger pulls are half-round "
            f"notches (R{PULL_R:.0f}) cut in each front's top edge. Needs a test cut: one drawer (floor tabs in the "
            "front notches, sliding in a cell), the egg-crate slots and the side mortises. The 3D render shows it unlit."
            + touch_points(sheets)),
    )
