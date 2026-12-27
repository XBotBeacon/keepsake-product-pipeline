"""Advanced flat-pack kit: pendulum perpetual trophy ("OFFICE OLYMPICS").

Concept: 09_Ideabook/concepts/round4/22-pendulum.png (round4/PROMPT.md concept 22).

FIX 2026-10-29 (audit 1, kit #19: chunky flat slabs with no cornice detail; gold-mirror plates
engraved pale with near-invisible text). Added the cornice/arch layers (walnut frieze with a birch
bead under the top deck, walnut pilasters with capitals either side of the arch). Year plates are now
engraved birch (dark, legible text) instead of gold mirror acrylic. Maple -> birch everywhere.
Previous version: _replaced/kit_pendulum_trophy_pre_fix.py.

Build (bottom to top):
  plinth       5 glued layers (walnut 6 / walnut 6 / walnut 6 / birch 3 / walnut 6); the top layer
               has slots for the case tabs.
  case         open-front walnut clock case: front + back panel (arched window), two side walls
               whose tabs lock through slots in both panels, the plinth and the top deck, and a
               walnut sill deck under the window. A walnut 3 arch trim on the front gives the
               stepped inner arch of the concept. Two walnut 3 pilasters (with capitals) frame the
               arch and a walnut 3 frieze + birch bead form the cornice under the deck.
  crown        walnut top deck + two arched pediments (front one with a birch trim band).
  pendulum     one birch 6 piece (rod + 104 mm disc engraved OFFICE OLYMPICS) hanging on a 4 mm
               brass pin pressed through the front trim, both panels and 8 laser-cut spacer rings,
               so it swings freely between the panels.
  year plates  8 engraved birch 3 plates (4 columns x 2 rows) slide down open-top channels in a
               walnut spacer on the front of the lower case and are held by a walnut face frame
               with windows. Two plates stack in each channel; no glue, no pins.

Year plates are separate small part files (year_plate_*); a new one is sold every year.
Make next year's plate file with:
    python kit_pendulum_trophy.py 2026 "MARKETING"
which writes 06_Production_Files/pendulum-trophy/addon_year_plates/pendulum-trophy__year_plate_2026.(svg|dxf).

World axes: X right, -Y toward the viewer, Z up, mm. Plinth centred on the origin.
"""
import os
import sys

from shapely import affinity
from shapely.ops import unary_union

import geom as G
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "pendulum-trophy"
SC = SLOT_CLEARANCE
tW3, tW6, tM3, tM6 = T("walnut_3"), T("walnut_6"), T("birch_3"), T("birch_6")
PLATE_MAT = "birch_3"                 # engraved birch: dark, legible text (gold mirror engraved pale)
tP = T(PLATE_MAT)

# ------------------------------------------------------------------ key dimensions (mm)
PLINTH = [(250.0, 116.0, "walnut_6"), (250.0, 116.0, "walnut_6"), (240.0, 109.0, "walnut_6"),
          (233.0, 104.0, "birch_3"), (226.0, 100.0, "walnut_6")]     # bottom -> top
Z0 = sum(T(m) for _, _, m in PLINTH)      # plinth top

CW, CH = 200.0, 330.0          # case front/back panel width, height (above the plinth)
SILL = 105.0                   # sill-deck top = window bottom (above the plinth)
WIN_X, WIN_W, WIN_TOP, WIN_RISE = 32.0, 136.0, 296.0, 26.0   # arched window (panel coords)
WALL_IN = 10.0                 # side walls sit this far in from the panel edges
SPACERS_EACH_SIDE = ["walnut_6", "walnut_6", "walnut_6", "birch_3"]
PLAY = 1.0                     # total side play of the pendulum on the pin
D_IN = 2 * sum(T(m) for m in SPACERS_EACH_SIDE) + tM6 + PLAY     # inside depth between panels
CD = D_IN + 2 * tW6            # case depth
Y_FRONT = -CD / 2              # front face of the front panel
TAB_SIDE = 20.0                # side-wall tabs through the panels
TAB_SIDE_Z = (45.0, 175.0, 285.0)
TAB_V = 24.0                   # side-wall tabs into plinth / top deck
TAB_P = 20.0                   # panel tabs into plinth / top deck
TAB_P_X = (50.0, 150.0)        # panel coords
DECK_OVER = 6.0                # top deck overhang
PIN_Z = 316.0                  # pivot height (panel coords)
PIN_D = 4.0
PRESS_R, FREE_R = 1.95, 2.2    # 3.9 mm press-fit hole, 4.4 mm free-running hole

# crown
CROWN_W, CROWN_H, CROWN_RISE = 212.0, 50.0, 30.0
CROWN_TAB_X = 75.0
CROWN_INSET = 3.0              # crown face sits this far behind the deck front edge
CROWN_TRIM = 6.0

# cornice + pilasters (front layers)
FRIEZE_H = 24.0                # walnut 3 frieze under the deck, full panel width
BEAD_H, BEAD_OVER = 5.0, 3.0   # birch bead along the frieze bottom, overhangs each side
PIL_W = 20.0                   # pilaster width (walnut 3), sill -> frieze
CAP_W, CAP_H = 28.0, 8.0       # pilaster capital (walnut 3), under the bead

# pendulum
DISC_R = 52.0
DISC_CZ = SILL + 8.0 + DISC_R  # disc centre (panel coords), 8 mm above the sill
ROD_W = 14.0
BOSS_R = 10.0
RING_R = 7.0
DISC_TEXT = ("OFFICE", "OLYMPICS")

# year plates
PLATE_W, PLATE_H = 44.0, 42.0
PLATE_GAP = 8.0
PLATE_Z = 9.0                  # channel bottom (panel coords)
LIP = 3.5
PLATE_CLEAR = 0.6
BOARD_W = 212.0
YEAR_TEXT = {(0, 0): ("2023", "ACCOUNTING"), (0, 1): ("2024", "SALES"), (0, 2): ("2025", "IT")}
PLATE_FONT = "sans_bold"


# ------------------------------------------------------------------ helpers
def plate_cols():
    """x of each plate's left edge in board coordinates (board 0..BOARD_W)."""
    total = 4 * PLATE_W + 3 * PLATE_GAP
    x0 = (BOARD_W - total) / 2
    return [x0 + i * (PLATE_W + PLATE_GAP) for i in range(4)]


def year_plate(year=None, team=None):
    """One slide-in year plate: (outline, engraving). Blank if year is None."""
    shape = G.rrect(PLATE_W, PLATE_H, 1.0)
    if year is None:
        return shape, None
    cx = PLATE_W / 2
    vis = G.rrect(PLATE_W - 2 * LIP, PLATE_H - 2 * LIP, 1.2, LIP, LIP)
    border = vis.buffer(-1.4).difference(vis.buffer(-1.9))
    eng = unary_union([
        border,
        G.text(year, PLATE_FONT, 9.5, cx, PLATE_H / 2 + 0.6, "center", 0.4),
        G.text(team, PLATE_FONT, 4.4, cx, PLATE_H / 2 - 8.6, "center", 0.15,
               max_w=PLATE_W - 2 * LIP - 6),
    ])
    return shape, eng


def window():
    return G.arch_top(WIN_W, WIN_TOP - SILL, WIN_X, SILL, rise=WIN_RISE)


def panel_shape(front):
    """Front/back case panel (panel coords: x 0..CW, z 0..CH)."""
    s = unary_union([G.rect(CW, CH)]
                    + [G.rect(TAB_P, tW6 + 0.01, x - TAB_P / 2, -tW6) for x in TAB_P_X]
                    + [G.rect(TAB_P, tW6 + 0.01, x - TAB_P / 2, CH - 0.01) for x in TAB_P_X])
    cut = [window(), G.circle(CW / 2, PIN_Z, PRESS_R, 24)]
    for x in (WALL_IN, CW - WALL_IN - tW6):
        for z in TAB_SIDE_Z:
            cut.append(G.rect(tW6 + SC, TAB_SIDE + SC, x - SC / 2, z - (TAB_SIDE + SC) / 2))
    return s.difference(unary_union(cut))


def side_wall_shape():
    """Side wall (wall coords: x = depth from the front panel's inner face, z up)."""
    parts = [G.rect(D_IN, CH)]
    for z in TAB_SIDE_Z:
        parts.append(G.rect(tW6 + 0.01, TAB_SIDE, -tW6, z - TAB_SIDE / 2))
        parts.append(G.rect(tW6 + 0.01, TAB_SIDE, D_IN - 0.01, z - TAB_SIDE / 2))
    parts.append(G.rect(TAB_V, tW6 + 0.01, D_IN / 2 - TAB_V / 2, -tW6))
    parts.append(G.rect(TAB_V, tW6 + 0.01, D_IN / 2 - TAB_V / 2, CH - 0.01))
    s = unary_union(parts)
    sill_slot = G.rect(TAB_SIDE + SC, tW6 + SC, D_IN / 2 - (TAB_SIDE + SC) / 2, SILL - tW6 - SC / 2)
    return s.difference(sill_slot)


def case_slots(ox, oy, crown=False):
    """Slots (in a deck's local coords, where world (x, y) = (ox + u, oy + v)) for the side-wall
    and panel tabs, plus optionally the crown tabs."""
    s = []
    xl = -CW / 2
    for wx in (xl + WALL_IN, CW / 2 - WALL_IN - tW6):
        s.append(G.rect(tW6 + SC, TAB_V + SC, wx - ox - SC / 2, -TAB_V / 2 - oy - SC / 2))
    for x in TAB_P_X:
        for y0 in (Y_FRONT, CD / 2 - tW6):
            s.append(G.rect(TAB_P + SC, tW6 + SC, xl + x - TAB_P / 2 - ox - SC / 2, y0 - oy - SC / 2))
    if crown:
        dy = CD / 2 + DECK_OVER - CROWN_INSET
        for sx in (-1, 1):
            for y0 in (-dy, dy - tW6):
                s.append(G.rect(TAB_P + SC, tW6 + SC, sx * CROWN_TAB_X - TAB_P / 2 - ox - SC / 2,
                                y0 - oy - SC / 2))
    return unary_union(s)


def crown_shape():
    a = G.arch_top(CROWN_W, CROWN_H, -CROWN_W / 2, 0, rise=CROWN_RISE)
    tabs = [G.rect(TAB_P, tW6 + 0.01, sx * CROWN_TAB_X - TAB_P / 2, -tW6) for sx in (-1, 1)]
    return a, unary_union([a] + tabs)


def branches(R=38.0, a0=268.0, a1=200.0, leaves=6):
    """Two mirrored laurel branches curving up the lower sides of the disc (disc-centre coords)."""
    import math
    from shapely.geometry import LineString
    pts = [(R * math.cos(math.radians(a0 + (a1 - a0) * i / 40)),
            R * math.sin(math.radians(a0 + (a1 - a0) * i / 40))) for i in range(41)]
    stem = LineString(pts)
    out = [stem.buffer(0.7)]
    for i in range(leaves):
        t = (i + 0.7) / (leaves + 0.2)
        p = stem.interpolate(t, normalized=True)
        q = stem.interpolate(min(t + 0.02, 1), normalized=True)
        ang = math.degrees(math.atan2(q.y - p.y, q.x - p.x))
        size = 1.0 - 0.35 * t
        for k in (1, -1):
            leaf = G.ellipse(4.2 * size, 0, 4.2 * size, 1.7 * size)
            leaf = affinity.rotate(leaf, ang + k * 42, origin=(0, 0))
            out.append(affinity.translate(leaf, p.x, p.y))
    left = unary_union(out)
    return unary_union([left, affinity.scale(left, -1, 1, origin=(0, 0))])


def pendulum_shape():
    """Pendulum in pivot coords (pivot at 0, 0; hangs toward -y)."""
    L = PIN_Z - DISC_CZ
    s = unary_union([G.circle(0, 0, BOSS_R, 48), G.rect(ROD_W, L, -ROD_W / 2, -L),
                     G.circle(0, -L, DISC_R, 128)])
    s = s.buffer(2.0, quad_segs=8).buffer(-2.0, quad_segs=8)
    s = s.difference(G.circle(0, 0, FREE_R, 24))
    groove = G.line_rect(0, -BOSS_R - 14, 0, -L + DISC_R + 8, 1.4)
    rim = G.circle(0, -L, DISC_R - 4.0, 128).difference(G.circle(0, -L, DISC_R - 5.2, 128))
    words = unary_union([
        G.text(DISC_TEXT[0], "serif_bold", 10.5, 0, -L + 11.0, "center", 0.8),
        G.text(DISC_TEXT[1], "serif_bold", 10.5, 0, -L - 6.0, "center", 0.4, max_w=80),
    ])
    laurel = affinity.translate(branches(), 0, -L)
    laurel = laurel.intersection(G.circle(0, -L, DISC_R - 6.6, 128)).difference(words.buffer(1.4))
    eng = unary_union([groove, rim, words, laurel])
    return s, eng


# ------------------------------------------------------------------ product
FULFILMENT = """
## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut all walnut parts (walnut 6.4 and 3.2), left in the sheet on micro-tabs | Ponoko | Send the walnut `.svg` files. Laser edges are the finish: no sanding, stain or paint. |
| Cut + engrave the birch parts (birch 6 pendulum, birch 3 plinth strip, crown trim, cornice bead, spacer rings, year plates) | Pololu | Send the birch `.svg` files. No finish. |
| Pack the boards, plates, hardware bag and QR assembly card | Fabricator | Needs the hardware bag in stock (below). |
| Hardware: 1 x 4 mm brass rod cut to 73 mm (pivot pin), 4 felt pads, 15 ml wood glue | Hardware supplier (any 4 mm hobby brass rod, cut-to-length; e.g. K&S 8165 cut in half) | Stocked by the fabricator or drop-shipped as a pre-packed bag. |
| Personalised disc text and the 3 engraved year plates | Andrew -> fabricator | Edit DISC_TEXT / YEAR_TEXT in `kit_pendulum_trophy.py`, run `python run_kits.py pendulum-trophy`, email the new `pendulum.svg` and `year_plate_*.svg`. This is the only per-order touch. Idea to remove it: an order form that fills the text and runs the generator automatically. |
| Recurring add-on: one engraved year plate a year | Andrew -> fabricator, shipped in an envelope | `python kit_pendulum_trophy.py <year> "<TEAM>"`; batch a season's orders on one birch offcut. Same automation idea as above. |
| Assembly (glue the plinth, plate board, crown; tab the case together; pin the pendulum) | Customer | About 1.5 hours plus glue time. |
| First article / test cut | Andrew (once) | Check the 6.55 mm slots on the real 6.4 mm stock, the 3.9 mm press holes for the pin, the pendulum swing, and the plate slide (3 mm birch in a 3.2 mm channel). Afterwards nothing needs Andrew's hands. |
"""


@product
def pendulum_trophy():
    parts, comps = [], []

    # ---------------- plinth
    z = 0.0
    for i, (w, d, m) in enumerate(PLINTH):
        shape = G.rrect(w, d, 2.0)
        note = "Plinth layer; glue the five layers centred (wood glue, clamp flat 30 min)."
        if i == len(PLINTH) - 1:
            shape = shape.difference(case_slots(-w / 2, -d / 2))
            note = "Top plinth layer: the bottom tabs of the side walls and both panels drop into its 6 slots."
        parts.append(Part(f"plinth_{i + 1}", m, shape, poses=[flat(-w / 2, -d / 2, z)], note=note))
        z += T(m)

    # ---------------- case panels and walls
    xl = -CW / 2
    parts.append(Part("case_front_panel", "walnut_6", panel_shape(True),
                      poses=[upright(xl, Y_FRONT + tW6, Z0)],
                      note="Front of the clock case. Its lower part carries the year-plate board."))
    parts.append(Part("case_back_panel", "walnut_6", panel_shape(False),
                      poses=[upright(xl, CD / 2, Z0)],
                      note="Back of the clock case (same window, so the case is open front to back)."))
    sw = side_wall_shape()
    yin = Y_FRONT + tW6
    parts.append(Part("case_side_wall", "walnut_6", sw,
                      poses=[Pose((xl + WALL_IN, yin, Z0), (90, 0, 90)),
                             Pose((CW / 2 - WALL_IN - tW6, yin, Z0), (90, 0, 90))],
                      note="Left and right wall (same part). Tabs lock into both panels, the plinth and the top deck."))
    sill_w = CW - 2 * WALL_IN - 2 * tW6
    sill = unary_union([G.rect(sill_w, D_IN)] +
                       [G.rect(tW6 + 0.01, TAB_SIDE, -tW6, D_IN / 2 - TAB_SIDE / 2),
                        G.rect(tW6 + 0.01, TAB_SIDE, sill_w - 0.01, D_IN / 2 - TAB_SIDE / 2)])
    parts.append(Part("case_sill", "walnut_6", sill,
                      poses=[flat(xl + WALL_IN + tW6, yin, Z0 + SILL - tW6)],
                      note="Floor of the window; its end tabs sit in the side-wall slots."))

    # front arch trim (stepped inner arch)
    trim_h = CH - SILL
    win_big = window().buffer(6.0, join_style="round").intersection(G.rect(CW, CH + 50, 0, SILL))
    trim = G.rect(CW, trim_h, 0, SILL).difference(win_big).difference(G.circle(CW / 2, PIN_Z, PRESS_R, 24))
    trim = affinity.translate(trim, 0, -SILL)
    parts.append(Part("case_arch_trim", "walnut_3", trim, poses=[upright(xl, Y_FRONT, Z0 + SILL)],
                      note="Glue on the front panel above the plate board, edges flush; gives the stepped arch."))

    # ---------------- top deck + crown
    DW, DD = CW + 2 * DECK_OVER, CD + 2 * DECK_OVER
    deck = G.rrect(DW, DD, 1.5).difference(case_slots(-DW / 2, -DD / 2, crown=True))
    ZD = Z0 + CH
    parts.append(Part("crown_deck", "walnut_6", deck, poses=[flat(-DW / 2, -DD / 2, ZD)],
                      note="Top of the case: the top tabs of the walls, the panels and both pediments lock in its slots."))
    arch, arch_tabs = crown_shape()
    yc = CD / 2 + DECK_OVER - CROWN_INSET
    ZC = ZD + tW6
    parts.append(Part("crown_pediment", "walnut_6", arch_tabs,
                      poses=[Pose((0, -yc + tW6, ZC), (90, 0, 0)), Pose((0, yc, ZC), (90, 0, 0))],
                      note="Arched pediment, one at the front and one at the back of the deck (same part)."))
    band = arch.difference(affinity.translate(arch, 0, -CROWN_TRIM))
    band = max(G.polys(band), key=lambda p: p.area)
    parts.append(Part("crown_trim", "birch_3", band, poses=[Pose((0, -yc, ZC), (90, 0, 0))],
                      note="Birch band, glue along the curved top edge of the front pediment."))

    # ---------------- cornice + pilasters (layered front detail, glued on the arch trim)
    yf1, yf2 = Y_FRONT - tW3, Y_FRONT - tW3 - tW3       # back faces of layer 2 and layer 3
    zf = CH - FRIEZE_H
    frieze = G.rect(CW, FRIEZE_H).difference(G.circle(CW / 2, PIN_Z - zf, PRESS_R, 24))
    parts.append(Part("cornice_frieze", "walnut_3", frieze, poses=[upright(xl, yf1, Z0 + zf)],
                      note="Glue on the arch trim, top edge flush under the deck, ends flush. The brass "
                           "pivot pin passes through its hole."))
    bead = G.rrect(CW + 2 * BEAD_OVER, BEAD_H, 1.0)
    parts.append(Part("cornice_bead", "birch_3", bead, poses=[upright(xl - BEAD_OVER, yf2, Z0 + zf)],
                      note="Light bead line along the bottom edge of the frieze (overhangs 3 mm each end)."))
    pil = G.rect(PIL_W, zf - SILL)
    parts.append(Part("pilaster", "walnut_3", pil,
                      poses=[upright(xl, yf1, Z0 + SILL), upright(CW / 2 - PIL_W, yf1, Z0 + SILL)],
                      note="Two pilasters, glued on the arch trim along the outer edges from the plate board "
                           "up to the frieze; the trim shows as a 6 mm step inside them."))
    cap = G.rrect(CAP_W, CAP_H, 1.0)
    parts.append(Part("pilaster_capital", "walnut_3", cap,
                      poses=[upright(xl + PIL_W / 2 - CAP_W / 2, yf2, Z0 + zf - CAP_H),
                             upright(CW / 2 - PIL_W / 2 - CAP_W / 2, yf2, Z0 + zf - CAP_H)],
                      note="Capital block on top of each pilaster, tight under the frieze bead."))

    # ---------------- year-plate board (spacer with open-top channels + face frame)
    cols = plate_cols()
    chans, wins = [], []
    for x in cols:
        chans.append(G.rect(PLATE_W + PLATE_CLEAR, SILL - PLATE_Z + 1, x - PLATE_CLEAR / 2, PLATE_Z))
        for r in range(2):
            wins.append(G.rrect(PLATE_W - 2 * LIP, PLATE_H - 2 * LIP, 1.2, x + LIP, PLATE_Z + r * PLATE_H + LIP))
    spacer = G.rect(BOARD_W, SILL).difference(unary_union(chans))
    frame = G.rect(BOARD_W, SILL).difference(unary_union(wins))
    bx = -BOARD_W / 2
    parts.append(Part("plate_spacer", "walnut_3", spacer, poses=[upright(bx, Y_FRONT, Z0)],
                      note="Glue to the lower front panel, bottom on the plinth, top flush with the sill. "
                           "Its 4 open-top channels are the plate slots - keep glue out of them."))
    parts.append(Part("plate_face_frame", "walnut_3", frame, poses=[upright(bx, Y_FRONT - tW3, Z0)],
                      note="Glue on the spacer, edges aligned. The window lips hold the 8 year plates."))

    # ---------------- year plates (row 0 = top)
    plate_poses = {"blank": []}
    yp = Y_FRONT - 0.1
    for row in range(2):
        zp = Z0 + PLATE_Z + (1 - row) * PLATE_H
        for c, x in enumerate(cols):
            key = YEAR_TEXT.get((row, c))
            plate_poses.setdefault(key[0] if key else "blank", []).append(upright(bx + x, yp, zp))
    for (row, c), (yr, team) in sorted(YEAR_TEXT.items()):
        shape, eng = year_plate(yr, team)
        parts.append(Part(f"year_plate_{yr}", PLATE_MAT, shape, engrave=eng, poses=plate_poses[yr],
                          note=f"Slide-in year plate: {yr} {team}. Engrave the front face. No glue."))
    shape, _ = year_plate()
    parts.append(Part("year_plate_blank", PLATE_MAT, shape, poses=plate_poses["blank"],
                      note="Blank slide-in plate for future years (engrave later or swap for an add-on plate)."))

    # ---------------- pendulum + pivot
    pshape, peng = pendulum_shape()
    zpin = Z0 + PIN_Z
    parts.append(Part("pendulum", "birch_6", pshape, engrave=peng,
                      poses=[upright(0, tM6 / 2, zpin)],
                      note="Birch pendulum with the engraved OFFICE OLYMPICS disc; hangs on the brass pin "
                           "through its 4.4 mm hole and swings freely."))
    ring = G.circle(0, 0, RING_R, 48).difference(G.circle(0, 0, FREE_R, 24))
    # spacer stacks (y_back of each ring): front stack from the front panel inner face back,
    # back stack from the back panel inner face forward
    ring_poses = {"walnut_6": [], "birch_3": []}
    y = Y_FRONT + tW6
    for m in SPACERS_EACH_SIDE:                      # front stack, front panel -> pendulum
        y += T(m)
        ring_poses[m].append(Pose((0, y, zpin), (90, 0, 0)))
    y = CD / 2 - tW6
    for m in SPACERS_EACH_SIDE:                      # back stack, back panel -> pendulum
        ring_poses[m].append(Pose((0, y, zpin), (90, 0, 0)))
        y -= T(m)
    parts.append(Part("pivot_spacer", "walnut_6", ring, poses=ring_poses["walnut_6"],
                      note="Spacer rings on the pin, 3 each side of the pendulum (centre it between the panels)."))
    parts.append(Part("pivot_spacer_thin", "birch_3", ring, poses=ring_poses["birch_3"],
                      note="Thin spacer ring next to each face of the pendulum."))
    pin_len = 2 * tW3 + CD
    comps.append(Component("pivot_pin", "cyl", (PIN_D / 2, pin_len + 1.0), "brass",
                           [Pose((0, Y_FRONT - 2 * tW3 - 0.5, zpin), (-90, 0, 0))]))
    comps.append(Component("felt_pad", "cyl", (6.0, 1.5), "rubber",
                           [Pose((sx * 105, sy * 45, -1.5)) for sx in (-1, 1) for sy in (-1, 1)]))

    H = ZC + CROWN_H
    summary = (f"Pendulum perpetual trophy, {H:.0f} mm ({H / 25.4:.1f} in) tall, {PLINTH[0][0]:.0f} x "
               f"{PLINTH[0][1]:.0f} mm footprint. Open-front walnut clock case with a stepped arched window "
               f"framed by pilasters, a layered cornice with a birch bead and an arched pediment with birch "
               f"trim; a birch pendulum with a {2 * DISC_R:.0f} mm disc "
               f"engraved OFFICE OLYMPICS swings on a brass pin; below it 8 slide-in engraved birch "
               f"year plates (3 engraved: 2023 ACCOUNTING, 2024 SALES, 2025 IT; 5 blank) on a layered "
               f"walnut and birch plinth.")
    return Product(
        SLUG, "Pendulum Perpetual Trophy", 139, "award", summary, parts,
        components=comps, camera="front_3q", priority=1,
        hardware=[
            f"1 x brass rod 4 mm dia x {pin_len + 1:.0f} mm (pivot pin), pressed through the 3.9 mm holes in "
            f"the frieze, the front trim and both panels",
            "Wood glue (Titebond II), about 15 ml, for the plinth, plate board, arch trim, cornice and crown",
            "4 x 12 mm self-adhesive felt pads under the plinth",
            "RECURRING ADD-ON: one engraved birch year plate (file year_plate_<year>) each year, see Process notes",
        ],
        assembly=[
            "Lay out the parts by group: plinth, case, cornice, crown, pendulum, plate board.",
            "Plinth: glue plinth_1 to plinth_5 centred on each other in order (plinth_4 is the birch strip, "
            "plinth_5 has 6 slots). Clamp flat 30 minutes.",
            "Plate board: glue plate_spacer on the lower part of case_front_panel (the face without tab "
            "ends showing is fine either way), bottom edges flush and the spacer's top flush with the bottom "
            "of the window. Glue plate_face_frame on the spacer, edges aligned. Keep glue out of the 4 "
            "open-top channels. Glue case_arch_trim on the panel above it, edges flush. Cornice: glue "
            "cornice_frieze on the trim, top edge flush with the panel top and its hole over the pin hole; "
            "glue cornice_bead along the bottom edge of the frieze (3 mm overhang each end); glue the two "
            "pilasters on the outer edges of the trim between the plate board and the frieze, and a "
            "pilaster_capital on top of each, tight under the bead.",
            "Case: push the side-wall tabs into the slots of the front panel, slide the sill's end tabs into "
            "the side-wall slots, then press the back panel onto the other side-wall tabs. Stand the case "
            "in the plinth slots (a little glue in the slots makes it permanent).",
            "Pendulum: hold the pendulum inside the case so its hole lines up with the top holes. Push the "
            "brass pin through the frieze, the front trim and panel, then thread on a walnut ring, a walnut ring, a "
            "walnut ring and the thin birch ring, the pendulum, then the birch ring and three walnut rings, and press "
            "the pin into the back panel until flush. Give the disc a nudge: it should swing freely.",
            "Crown: press crown_deck onto the top tabs. Glue the birch crown_trim along the curved edge of one "
            "crown_pediment; push that pediment into the front deck slots and the plain one into the back slots.",
            "Year plates: drop a plate, text facing out, into each channel from the top (the slot behind the "
            "sill), then a second plate on top of it, so each column holds 2 plates. 2023, 2024 and 2025 "
            "go in the top row from the left. To change one, push the plate up with your thumb in the window "
            "and lift it out.",
            "Stick the 4 felt pads under the plinth.",
        ],
        sample_text="Disc: OFFICE OLYMPICS; plates 2023 ACCOUNTING, 2024 SALES, 2025 IT (5 blank)",
        personalization=("Disc: two lines of up to ~9 characters each. Year plates: year + winner "
                         "(up to ~12 characters), 8 slots."),
        process_notes=(
            "FIX 2026-10-29 (audit 1, #19, fidelity 3: chunky flat slabs with no cornice detail; gold-mirror "
            "plates engraved pale with near-invisible text). Changes: (1) cornice and arch layers on the front: a "
            "walnut 3 frieze under the deck with a birch bead line along its bottom, two walnut 3 pilasters with "
            "capitals framing the stepped arch (the arch trim now shows as a 6 mm step inside them); the brass "
            "pivot pin now also passes through the frieze, so its head shows as the brass knob of the concept. "
            "(2) Year plates are engraved birch 3 (dark brown, legible text) instead of gold mirror acrylic; the "
            "audit offered Rowmark gold/black or maple, but Rowmark is not in the sourcing table and Pololu has "
            "no maple. They lose the brass colour of the concept but now read. (3) Maple -> birch everywhere "
            "(pendulum birch 6, plinth strip, crown trim, thin spacer rings). No paint, stain or solvent. "
            "Materials: walnut 6.4 and 3.2 mm, birch 6 and 3 mm; no acrylic any more. Every part fits a "
            "305 x 508 mm sheet (largest: the case panels, 200 x 343 mm).\n\n"
            "VENDOR SPLIT: Ponoko cuts all the walnut parts (case, plinth, crown, arch trim, cornice frieze, "
            "pilasters, plate board, spacer rings), because Pololu has no walnut. Pololu cuts and engraves the "
            "birch parts: the pendulum disc, the year plates (the per-order files), the plinth strip, the crown "
            "trim, the cornice bead and the 2 thin rings. Dropping the gold mirror plates removed the third "
            "vendor/colour; an all-Ponoko order (Ponoko birch) is possible if one shipment matters more.\n\n"
            "Loses money at estimated rates; needs a real Ponoko/Pololu quote before repricing (50% would need $549). "
            "PRICE (cost pass 2026-10-29, costing.py rates, batch 10, Ponoko assumed at the Pololu rates, $8 "
            "hardware + box): the old build cost about $254 per kit at $139 (margin -83 %); the fixed build "
            "about $262 (+$13 cornice/pilasters, -$5 plates). 50 % margin would need $549; the price stays $139. "
            "FLAG FOR ANDREW: 50 % would be about 4x the current price. Cutting 6.4 mm stock ($0.25/in) is ~70 % of the cost "
            "(the two arched case panels alone ~$58); the rates are unverified, so get a real Ponoko quote "
            "before launch.\n\n"
            "RECURRING ADD-ON (sell one every year): the year plates are separate small files "
            "(year_plate_2023, year_plate_2024, year_plate_2025, year_plate_blank; 44 x 42 mm birch 3 mm, engraved). "
            "Next year's plate is made with `python kit_pendulum_trophy.py <year> \"<TEAM>\"` in "
            "08_Tools/keepsake_gen, which writes addon_year_plates/pendulum-trophy__year_plate_<year>.svg/.dxf in "
            "this folder. Suggested add-on price about $12-15 per plate, shipped flat in an envelope.\n\n"
            "Test cut first: the plates slide in 3.2 mm channels (3.0 mm birch, 0.6 mm side clearance); the "
            "tab slots are 6.55 mm for 6.4 mm ply; the pin holes are 3.9 mm (press) and 4.4 mm (pendulum and "
            "spacers, free running).\n"
            + FULFILMENT),
    )


# ------------------------------------------------------------------ add-on plate CLI
def write_addon_plate(year, team, out_dir=None):
    """Write one engraved year plate (DXF + SVG) for the recurring add-on."""
    from export import write_dxf, write_svg
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    out_dir = out_dir or os.path.join(root, "06_Production_Files", SLUG, "addon_year_plates")
    os.makedirs(out_dir, exist_ok=True)
    shape, eng = year_plate(str(year), team.upper())
    base = os.path.join(out_dir, f"{SLUG}__year_plate_{year}")
    write_dxf(base + ".dxf", shape, eng, None, [])
    write_svg(base + ".svg", shape, eng, None, [], (PLATE_W, PLATE_H),
              title=f"Pendulum trophy add-on year plate {year} {team.upper()} - birch ply 3 mm, engraved - qty 1")
    return base


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print('usage: python kit_pendulum_trophy.py <year> "<TEAM NAME>"')
        sys.exit(2)
    print("wrote", write_addon_plate(sys.argv[1], sys.argv[2]) + ".svg/.dxf")
