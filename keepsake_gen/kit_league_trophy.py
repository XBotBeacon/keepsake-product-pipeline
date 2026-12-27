"""Advanced flat-pack kit: fantasy-football perpetual trophy ("SUNDAY FUNDAY FANTASY FOOTBALL").

Concept: 09_Ideabook/concepts/round2/06-league-trophy.png (round2/PROMPT.md concept 06).
The concept's league name is a trademark, so the front plate reads SUNDAY FUNDAY FANTASY FOOTBALL.

Build (bottom to top):
  plinth      3 glued layers (walnut 6 / maple 3 / walnut 6)
  tier 1-3    finger-jointed walnut wall rings (no glue needed at the corners), capped by a
              maple 3 mm deck; wall tabs lock through slots in the decks above and below.
              Each tier's front carries a walnut spacer "comb" + walnut face frame with 4
              windows: the 12 maple YEAR PLATES drop into the comb's channels from above
              and are held by the frame lip, so a plate slides in / out at any time.
  middle box  same ring construction, maple front plate engraved with the league name
  pedestal    3 glued layers; two slots take the crest tabs
  crest       sandwich: walnut 6 spine (ball + stems + two upright arms) / clear acrylic 3
              halo / walnut 3 back skin, with a layered football on the front (maple rim,
              walnut ball with engraved seam, maple stripes and cut-out maple laces) and
              maple-edged walnut overlays on both arms.

Year plates are separate small part files (year_plate_*); a new one is sold every season.
Make next year's plate file with:
    python kit_league_trophy.py 2026 "TEAM NAME"
which writes 06_Production_Files/league-trophy/addon_year_plates/league-trophy__year_plate_2026.(svg|dxf).

World axes: X right, -Y toward the viewer, Z up, mm. Base centred on the origin.
"""
import math
import os
import sys

from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "league-trophy"
tW3, tW6, tM3, tA3 = T("walnut_3"), T("walnut_6"), T("maple_3"), T("acrylic_clear_3")
SC = SLOT_CLEARANCE

# ------------------------------------------------------------------ key dimensions (mm)
TIERS = [(300.0, 140.0), (280.0, 120.0), (260.0, 100.0)]   # tier outer width x depth, bottom up
TIER_H = 44.0                       # wall height of a plate tier
MID_W, MID_D, MID_H = 220.0, 80.0, 56.0
OVERHANG = 3.0                      # decks overhang the walls at the sides and back
TAB_W = 24.0                        # wall tabs into the decks
PLINTH = [(344.0, 180.0, "walnut_6"), (332.0, 172.0, "maple_3"), (324.0, 164.0, "walnut_6")]
PEDESTAL = [(200.0, 72.0, "walnut_6"), (186.0, 64.0, "maple_3"), (172.0, 56.0, "walnut_6")]

PLATE_W, PLATE_H = 54.0, 30.0       # year plate
PLATE_GAP = 8.0
PLATE_Z = 8.0                       # plate bottom above the tier base
LIP = 3.0                           # face-frame lip over the plate edge
PLATE_CLEAR = 0.6                   # channel width = plate + this
PLATE_CORNER = 3.5                  # concave corner radius
PIN_R = 0.75                        # 1.5 mm pilot hole for the brass dome pins

YEAR_TEXT = {(0, 0): ("2024", "THE GRIDIRON GOATS"),
             (0, 1): ("2025", "TOUCHDOWN TACOS")}     # (row from top, column) -> engraving
FRONT_LINES = ("SUNDAY FUNDAY", "FANTASY FOOTBALL")
FONT = "sans_bold"

# crest
BALL_L, BALL_W, TILT = 168.0, 100.0, 27.0
BALL_C = (0.0, 135.0)               # ball centre, crest coordinates (x, z above the pedestal)
CREST_TAB_X, CREST_TAB_W = 44.0, 16.0


# ------------------------------------------------------------------ helpers
def concave_rect(w, h, r, x=0.0, y=0.0):
    """Rectangle with quarter-circle notches at the corners (classic trophy-plate shape)."""
    g = G.rect(w, h)
    g = g.difference(unary_union([G.circle(cx, cy, r, 24) for cx in (0, w) for cy in (0, h)]))
    return affinity.translate(g, x, y)


def plate_cols(width):
    """x of each plate's left edge (4 plates centred on a front of `width`, x0 = left of front)."""
    total = 4 * PLATE_W + 3 * PLATE_GAP
    x0 = (width - total) / 2
    return [x0 + i * (PLATE_W + PLATE_GAP) for i in range(4)]


def year_plate(year=None, team=None):
    """One slide-in year plate: (outline, engraving). Blank if year is None."""
    shape = concave_rect(PLATE_W, PLATE_H, PLATE_CORNER)
    if year is None:
        return shape, None
    vis = concave_rect(PLATE_W - 2 * LIP, PLATE_H - 2 * LIP, PLATE_CORNER, LIP, LIP)
    border = vis.buffer(-1.0).difference(vis.buffer(-1.6))
    cx = PLATE_W / 2
    eng = unary_union([
        border,
        G.text(year, FONT, 5.0, cx, PLATE_H / 2 + 1.6, "center", 0.3),
        G.text(team, FONT, 3.3, cx, PLATE_H / 2 - 5.6, "center", 0.15, max_w=PLATE_W - 2 * LIP - 6),
    ])
    return shape, eng


def ring_walls(L, D, H, name, tab_bot, tab_top):
    """Finger-jointed 4-wall ring, outer L x D, height H. Front/back own the corners.
    Tabs on the bottom (length tab_bot) and top (tab_top) lock into deck slots.
    Returns (front_back_shape, side_shape)."""
    t = tW6

    def tabs(A, xs):
        out = []
        for x in xs:
            if tab_bot:
                out.append(G.rect(TAB_W, tab_bot + 0.01, x - TAB_W / 2, -tab_bot))
            if tab_top:
                out.append(G.rect(TAB_W, tab_top + 0.01, x - TAB_W / 2, H - 0.01))
        return out

    fb = G.finger_panel(L, H, t, {"u0": True, "u1": True, "v0": None, "v1": None},
                        {(u, v): True for u in ("u0", "u1") for v in ("v0", "v1")})
    sd = G.finger_panel(D, H, t, {"u0": False, "u1": False, "v0": None, "v1": None},
                        {(u, v): False for u in ("u0", "u1") for v in ("v0", "v1")})
    fb = unary_union([fb] + tabs(L, (L * 0.25, L * 0.75)))
    sd = unary_union([sd] + tabs(D, (D / 2,)))
    return fb, sd


def wall_slots(L, D, ox=0.0, oy=0.0):
    """Deck slots (in deck-local coords where the ring's lower-left outer corner is (ox, oy))
    matching ring_walls tabs."""
    t = tW6
    s = []
    for x in (L * 0.25, L * 0.75):
        for y in (0.0, D - t):
            s.append(G.rect(TAB_W + SC, t + SC, ox + x - (TAB_W + SC) / 2, oy + y - SC / 2))
    for x in (0.0, L - t):
        s.append(G.rect(t + SC, TAB_W + SC, ox + x - SC / 2, oy + D / 2 - (TAB_W + SC) / 2))
    return s


def ring_parts(L, D, H, z, name, tab_bot, tab_top, note):
    fb, sd = ring_walls(L, D, H, name, tab_bot, tab_top)
    ox, oy, t = -L / 2, -D / 2, tW6
    return [
        Part(f"{name}_wall_front_back", "walnut_6", fb,
             poses=[Pose((ox, oy + t, z), (90, 0, 0)), Pose((ox, oy + D, z), (90, 0, 0))],
             note=note + " Front and back wall are the same part."),
        Part(f"{name}_wall_side", "walnut_6", sd,
             poses=[Pose((ox, oy, z), (90, 0, 90)), Pose((ox + L - t, oy, z), (90, 0, 90))],
             note="Left and right wall (same part); fingers interlock with the front and back."),
    ]


def deck(L, D, z, name, slot_sets, mat="maple_3", front_flush=True, note=""):
    """Deck over a ring L x D. Overhangs OVERHANG at the sides and back; flush at the front
    (the plate spacer + face frame cover the front edge). slot_sets: list of (L, D) rings
    (centred) whose tabs pass through."""
    x0, y0 = -L / 2 - OVERHANG, -D / 2 - (0 if front_flush else OVERHANG)
    w, d = L + 2 * OVERHANG, D + OVERHANG + (0 if front_flush else OVERHANG)
    shape = G.rect(w, d)
    slots = []
    for (Lr, Dr) in slot_sets:
        slots += wall_slots(Lr, Dr, -Lr / 2 - x0, -Dr / 2 - y0)
    shape = shape.difference(unary_union(slots).buffer(0))
    return Part(name, mat, shape, poses=[flat(x0, y0, z)], note=note)


# ------------------------------------------------------------------ crest geometry
def football(L=BALL_L, W=BALL_W):
    """Pointed-oval football (vesica with rounded tips), centred on the origin, long axis on x."""
    R = ((L / 2) ** 2 + (W / 2) ** 2) / W
    off = R - W / 2
    lens = G.circle(0, -off, R, 180).intersection(G.circle(0, off, R, 180))
    return lens.buffer(-5, quad_segs=16).buffer(5, quad_segs=16)


def to_crest(g):
    return affinity.translate(affinity.rotate(g, TILT, origin=(0, 0)), *BALL_C)


BALL = to_crest(football())


def arm_shape():
    """Right-hand upright arm (crest coords); the left arm is the same part flipped."""
    pts = [(55.2, -2), (59, 25), (72, 60), (88, 98), (99, 134), (103, 170)]
    band = LineString(pts).buffer(8.5, cap_style="flat", quad_segs=12)
    band = band.intersection(box(-300, 0, 300, 300))
    # slanted tip
    tip = Polygon([(60, 150), (160, 178), (160, 300), (60, 300)])
    band = band.difference(tip).buffer(1.2, quad_segs=6).buffer(-1.2, quad_segs=6)
    return band.intersection(box(-300, 0, 300, 300))


ARM_R = arm_shape()
ARM_L = affinity.scale(ARM_R, -1, 1, origin=(0, 0))


def stems():
    return unary_union([LineString([(sx * 24, -1), (sx * 34, 105)]).buffer(8.0, cap_style="flat")
                        for sx in (-1, 1)]).intersection(box(-300, 0, 300, 300))


def crest_body(with_tabs):
    bar = G.rect(2 * 63, 9, -63, 0)
    g = unary_union([BALL, ARM_R, ARM_L, stems(), bar])
    g = g.buffer(1.5, quad_segs=8).buffer(-1.5, quad_segs=8).intersection(box(-300, 0, 300, 400))
    if with_tabs:
        tl = PEDESTAL[2][2]
        depth = T(PEDESTAL[2][2]) + T(PEDESTAL[1][2])
        g = unary_union([g] + [G.rect(CREST_TAB_W, depth + 0.01, sx * CREST_TAB_X - CREST_TAB_W / 2, -depth)
                               for sx in (-1, 1)])
    return g


def halo():
    g = unary_union([BALL, ARM_R, ARM_L, stems(), G.rect(2 * 63, 9, -63, 0)]).buffer(6.0, quad_segs=12)
    g = g.buffer(-4, quad_segs=8).buffer(4, quad_segs=8)
    g = g.intersection(box(-300, 0, 300, 400))
    depth = T(PEDESTAL[2][2]) + T(PEDESTAL[1][2])
    g = unary_union([g] + [G.rect(CREST_TAB_W, depth + 0.01, sx * CREST_TAB_X - CREST_TAB_W / 2, -depth)
                           for sx in (-1, 1)])
    return g


def laces():
    """Seam bar + 7 cross laces, one connected maple piece (ball frame, then tilted)."""
    bars = [G.rrect(76, 4.0, 1.5, -38, -2.0)]
    for i in range(7):
        x = -30 + i * 10
        bars.append(G.rrect(4.2, 19, 1.6, x - 2.1, -9.5))
    return to_crest(unary_union(bars))


def stripe_local():
    """One end stripe in ball coordinates about the ball centre (for the + end), clipped to the
    walnut ball face. The - end stripe is the same part turned 180 degrees in its plane."""
    inner = football().buffer(-4.0)
    cx = BALL_L / 2 + 22
    band = G.circle(cx, 0, 62, 120).difference(G.circle(cx, 0, 53, 120))
    band = band.intersection(inner.buffer(-1.2))
    band = band.buffer(-0.6).buffer(0.6)
    return affinity.rotate(band, TILT, origin=(0, 0))


# ------------------------------------------------------------------ product
FULFILMENT_TOUCH = '\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Cut + engrave all parts (walnut 3.2 / 6.4, maple 3.2, clear acrylic 3); pack flat | Fabricator (e.g. Pololu) | Every part fits a 305 x 508 mm sheet |\n| Escutcheon pins, wood glue, CA gel, felt pads | Hardware supplier (catalog) | The 1.5 mm x 6 mm pin is not a standard size: switch to #16 (1.6 mm) x 3/8 in brass escutcheon pins and match the holes |\n| Assembly (about 2 h + glue time) | Customer | Printed assembly card / QR video in the box |\n| Per-order text: edit the personalised text, run `python run_kits.py league-trophy`, proof and send the changed SVG(s) | Andrew | Remove it with the shared order form: it writes the text fields, runs the generator and emails the changed SVG + proof PNG to the fabricator; Andrew only answers yes/no on the proof (or the customer approves it) |\n| Recurring year plate each season (`python kit_league_trophy.py <year> "<TEAM>"`) | Andrew -> fabricator -> customer | Same order form; batch the week\'s plates onto one offcut and let the fabricator post them flat in an envelope |\n| Pairing the hardware bag with the fabricator\'s boards | Andrew (only while the fabricator does not stock the bags) | Remove it: the supplier ships pre-counted bags, labelled by kit SKU, to the fabricator in bulk, or ships the bag straight to the customer |\n| First article / test cut (plate slide in the channel, pin holes) | Andrew (once) | Fold it into the single batched test-cut order (tolerance combs + coupons for every kit), record the fits in one place and re-run the kit |\n\nNo stain or paint by us. Optional finish (customer): one wipe of Danish oil or paste wax.'


@product
def league_trophy():
    parts, comps = [], []
    # ---------------- plinth
    z = 0.0
    zs_plinth = []
    for i, (w, d, m) in enumerate(PLINTH):
        zs_plinth.append(z)
        z += T(m)
    Z_T1 = z
    L1, D1 = TIERS[0]
    for i, (w, d, m) in enumerate(PLINTH):
        shape = G.rrect(w, d, 2.0)
        note = "Plinth layer, glue the three layers centred (wood glue, clamp flat)."
        if i == 2:
            slots = wall_slots(L1, D1, w / 2 - L1 / 2, d / 2 - D1 / 2)
            shape = shape.difference(unary_union(slots))
            note = "Top plinth layer: the bottom tabs of tier 1 drop into its 8 slots."
        parts.append(Part(f"plinth_{i + 1}", m, shape, poses=[flat(-w / 2, -d / 2, zs_plinth[i])], note=note))

    # ---------------- plate tiers
    z = Z_T1
    tier_z = []
    pins = []
    for k, (L, D) in enumerate(TIERS):
        tier_z.append(z)
        tab_bot = T(PLINTH[2][2]) if k == 0 else tM3
        parts += ring_parts(L, D, TIER_H, z, f"tier{k + 1}", tab_bot, tM3,
                            f"Tier {k + 1} wall ring (from the bottom).")
        nxt = TIERS[k + 1] if k + 1 < len(TIERS) else (MID_W, MID_D)
        parts.append(deck(L, D, z + TIER_H, f"tier{k + 1}_deck", [(L, D), nxt],
                          note=f"Caps tier {k + 1}; tier {k + 1} tabs and the next ring's tabs lock in its slots."))
        # front: spacer comb + face frame, both (L + 2*OVERHANG) wide, flush with the deck top
        FW, FH = L + 2 * OVERHANG, TIER_H + tM3
        cols = plate_cols(FW)
        chans, wins, holes = [], [], []
        for x in cols:
            chans.append(G.rect(PLATE_W + PLATE_CLEAR, FH - PLATE_Z + 1,
                                x - PLATE_CLEAR / 2, PLATE_Z))
            wins.append(concave_rect(PLATE_W - 2 * LIP, PLATE_H - 2 * LIP, PLATE_CORNER, x + LIP, PLATE_Z + LIP))
        pin_xs = [cols[0] - PLATE_GAP / 2] + [x + PLATE_W + PLATE_GAP / 2 for x in cols]
        pz = PLATE_Z + PLATE_H / 2
        holes = [G.circle(px, pz, PIN_R, 16) for px in pin_xs]
        spacer = G.rect(FW, FH).difference(unary_union(chans + holes))
        frame = G.rect(FW, FH).difference(unary_union(wins + holes))
        yf = -D / 2
        parts.append(Part(f"tier{k + 1}_plate_spacer", "walnut_3", spacer,
                          poses=[upright(-FW / 2, yf, z)],
                          note="Glue to the front wall (bottom on the deck below, top flush with this tier's deck). "
                               "Its 4 open-top channels are the year-plate slots - keep glue out of them."))
        parts.append(Part(f"tier{k + 1}_face_frame", "walnut_3", frame,
                          poses=[upright(-FW / 2, yf - tW3, z)],
                          note="Glue on the spacer, edges aligned. The window lips hold the year plates."))
        for px in pin_xs:
            pins.append(Pose((px - FW / 2, yf - 2 * tW3, z + pz), (90, 0, 0)))
        z += TIER_H + tM3

    # ---------------- year plates (12 slots, row 0 = top tier)
    plate_poses = {"blank": []}
    for row in range(3):
        k = 2 - row
        L, D = TIERS[k]
        FW = L + 2 * OVERHANG
        for c, x in enumerate(plate_cols(FW)):
            pose = upright(x - FW / 2, -D / 2, tier_z[k] + PLATE_Z)
            key = YEAR_TEXT.get((row, c))
            plate_poses.setdefault(key[0] if key else "blank", []).append(pose)
    for (row, c), (yr, team) in sorted(YEAR_TEXT.items()):
        shape, eng = year_plate(yr, team)
        parts.append(Part(f"year_plate_{yr}", "maple_3", shape, engrave=eng, poses=plate_poses[yr],
                          note=f"Slide-in year plate: {yr} {team}. Drops into a channel from above; no glue."))
    shape, _ = year_plate()
    parts.append(Part("year_plate_blank", "maple_3", shape, poses=plate_poses["blank"],
                      note="Blank slide-in plate (future seasons). Engrave later or swap for an engraved "
                           "add-on plate; no glue."))

    # ---------------- middle box with the league plate
    Z_M = z
    parts += ring_parts(MID_W, MID_D, MID_H, Z_M, "mid", tM3, tM3, "Middle (name-plate) box wall ring.")
    parts.append(deck(MID_W, MID_D, Z_M + MID_H, "mid_deck", [(MID_W, MID_D)], front_flush=False,
                      note="Caps the name-plate box."))
    PW, PH = 172.0, 42.0
    vis = concave_rect(PW, PH, 5.0)
    f_eng = unary_union([
        vis.buffer(-3.0).difference(vis.buffer(-3.8)),
        G.text(FRONT_LINES[0], FONT, 8.6, PW / 2, PH / 2 + 3.6, "center", 0.6, PW - 24),
        G.text(FRONT_LINES[1], FONT, 8.6, PW / 2, PH / 2 - 12.2, "center", 0.6, PW - 24),
    ])
    corner_pins = [(9.0, 8.0), (PW - 9.0, 8.0), (9.0, PH - 8.0), (PW - 9.0, PH - 8.0)]
    fp = vis.difference(unary_union([G.circle(x, y, PIN_R, 16) for x, y in corner_pins]))
    fp_z = Z_M + (MID_H - PH) / 2
    parts.append(Part("league_plate", "maple_3", fp, engrave=f_eng,
                      poses=[upright(-PW / 2, -MID_D / 2, fp_z)],
                      note="Glue centred on the front of the middle box; press a brass pin into each corner hole."))
    for x, y in corner_pins:
        pins.append(Pose((x - PW / 2, -MID_D / 2 - tM3, fp_z + y), (90, 0, 0)))
    z = Z_M + MID_H + tM3

    # ---------------- pedestal
    yb = 6.3                                 # back face of the crest sandwich
    sand_y0, sand_y1 = yb - (tW6 + tA3 + tW3), yb
    for i, (w, d, m) in enumerate(PEDESTAL):
        shape = G.rrect(w, d, 2.0)
        if i >= 1:
            slots = [G.rect(CREST_TAB_W + SC, sand_y1 - sand_y0 + SC,
                            w / 2 + sx * CREST_TAB_X - (CREST_TAB_W + SC) / 2, d / 2 + sand_y0 - SC / 2)
                     for sx in (-1, 1)]
            shape = shape.difference(unary_union(slots))
        parts.append(Part(f"pedestal_{i + 1}", m, shape, poses=[flat(-w / 2, -d / 2, z)],
                          note="Pedestal layer; glue the three layers centred on the box deck."
                               + (" The crest tabs pass through its 2 slots." if i else "")))
        z += T(m)
    ZC = z

    # ---------------- crest (sandwich + front layers)
    y = yb
    parts.append(Part("crest_back_skin", "walnut_3", crest_body(True), poses=[upright(0, y, ZC)],
                      note="Rear layer of the crest sandwich (glue to the acrylic halo)."))
    y -= tW3
    parts.append(Part("crest_halo", "acrylic_clear_3", halo(), poses=[upright(0, y, ZC)],
                      note="Clear acrylic halo between the walnut layers; peel the film first."))
    y -= tA3
    parts.append(Part("crest_spine", "walnut_6", crest_body(True), poses=[upright(0, y, ZC)],
                      note="Main crest: ball, two stems and both upright arms in one piece."))
    y -= tW6
    y_front = y
    parts.append(Part("ball_rim", "maple_3", BALL, poses=[upright(0, y, ZC)],
                      note="Maple football; shows as the light rim."))
    seam = to_crest(G.line_rect(-BALL_L / 2 + 22, 0, BALL_L / 2 - 22, 0, 1.2))
    inner = BALL.buffer(-4.0)
    parts.append(Part("ball_face", "walnut_3", inner, engrave=seam.intersection(inner.buffer(-0.5)),
                      poses=[upright(0, y - tM3, ZC)],
                      note="Walnut ball face, glue centred on the maple rim (4 mm rim all round)."))
    st = stripe_local()
    bx, bz = BALL_C
    parts.append(Part("ball_stripe", "maple_3", st,
                      poses=[Pose((bx, y - tM3 - tW3, ZC + bz), (90, 0, 0)),
                             Pose((bx, y - tM3 - tW3, ZC + bz), (90, 180, 0))],
                      note="Two stripes (same part), one at each end of the ball."))
    parts.append(Part("ball_laces", "maple_3", laces(), poses=[upright(0, y - tM3 - tW3, ZC)],
                      note="Cut-out laces, glue centred on the engraved seam."))
    arm_m = ARM_R
    arm_w = ARM_R.buffer(-2.8, quad_segs=8).difference(BALL.buffer(1.0))
    arm_w = max(G.polys(arm_w), key=lambda p: p.area)
    parts.append(Part("arm_edge", "maple_3", arm_m,
                      poses=[upright(0, y_front, ZC), Pose((0, y_front - tM3, ZC), (90, 0, 180))],
                      note="Maple arm overlay, one on each arm (flip one over)."))
    parts.append(Part("arm_face", "walnut_3", arm_w,
                      poses=[upright(0, y_front - tM3, ZC), Pose((0, y_front - tM3 - tW3, ZC), (90, 0, 180))],
                      note="Walnut arm face, glued on the maple overlay leaving a 2.8 mm maple edge (flip one over)."))

    comps.append(Component("brass_dome_pin", "cyl", (1.8, 1.0), "brass", pins))
    comps.append(Component("felt_pad", "cyl", (6.0, 1.5), "rubber",
                           [Pose((sx * 150, sy * 70, -1.5)) for sx in (-1, 1) for sy in (-1, 1)]))

    H = ZC + max(b.bounds[3] for b in (BALL, ARM_R))
    summary = (f"Fantasy-football perpetual trophy, {H:.0f} mm ({H / 25.4:.1f} in) tall on a "
               f"{PLINTH[0][0]:.0f} x {PLINTH[0][1]:.0f} mm walnut plinth. Layered football crest (maple rim, walnut "
               f"ball, maple stripes and cut-out laces, clear acrylic halo) between two upright walnut arms; "
               f"three-tier finger-jointed walnut base with 12 slide-in maple year plates (2 engraved: 2024 THE "
               f"GRIDIRON GOATS, 2025 TOUCHDOWN TACOS; 10 blank) and a maple league plate reading "
               f"SUNDAY FUNDAY / FANTASY FOOTBALL.")
    n_pins = len(pins)
    return Product(
        SLUG, "Fantasy Football Perpetual Trophy", 149, "award", summary, parts,
        components=comps, camera="front_3q", priority=1,
        hardware=[
            f"{n_pins} x brass dome-head escutcheon pin, 1.5 mm shank x 6 mm, about 3.5 mm head "
            f"(press into the 1.5 mm holes in the face frames and league plate)",
            "Wood glue (Titebond II), about 25 ml, for the plinth, pedestal, decks, plate spacers / frames and the crest layers",
            "Clear CA gel (2 g) for the acrylic halo to walnut joints",
            "4 x 12 mm self-adhesive felt pads under the plinth",
            "RECURRING ADD-ON: one engraved maple year plate (file year_plate_<year>) each season, see Process notes",
        ],
        assembly=[
            "Peel the masking film from the acrylic halo. Lay out the parts by group: plinth, tier 1-3, middle box, pedestal, crest.",
            "Plinth: glue plinth_1 (walnut), plinth_2 (maple) and plinth_3 (walnut, with 8 slots) centred on each other. "
            "Clamp flat for 30 minutes.",
            "Tier 1 ring: interlock the fingers of the two tier1 front/back walls with the two tier1 side walls to make a "
            "rectangle (tabs pointing up and down). Tap it into the slots of plinth_3. A little glue in the fingers and "
            "slots makes it permanent.",
            "Press tier1_deck (maple) onto the ring's top tabs, flush at the front and overhanging 3 mm at the sides and back.",
            "Glue tier1_plate_spacer to the front of the ring: its bottom sits on the plinth and its top is flush with the "
            "deck. Then glue tier1_face_frame on the spacer, edges aligned. Keep glue out of the 4 open-top channels.",
            "Repeat steps 3-5 for tier 2 and tier 3, each ring standing in the slots of the deck below it.",
            "Middle box: build the mid ring the same way on top of tier3_deck, press on mid_deck, and glue the maple "
            "league plate centred on the front. Press the 4 brass pins into its corner holes.",
            "Press a brass dome pin into each small hole between the face-frame windows (15 pins).",
            "Pedestal: glue pedestal_1, pedestal_2 (maple) and pedestal_3 centred on mid_deck, slots lined up front to back.",
            "Crest sandwich: glue the clear acrylic halo between crest_spine (front) and crest_back_skin (back) with CA "
            "gel, tabs aligned. Glue ball_rim (maple) on the ball of the spine, ball_face (walnut) centred on it, the two "
            "maple stripes at the ends and the laces on the seam.",
            "Arms: glue an arm_edge (maple) on each arm of the spine (flip one over for the left arm), then an arm_face "
            "(walnut) on each, leaving an even maple edge.",
            "Push the crest tabs into the pedestal slots (glue optional, so the crest can come off for shipping).",
            "Year plates: drop each maple plate into a channel from the top of its tier, text facing out, until it rests "
            "on the channel bottom. To change one, press your thumb on the plate face in the window and slide it up and out.",
        ],
        sample_text="SUNDAY FUNDAY / FANTASY FOOTBALL; plates 2024 THE GRIDIRON GOATS, 2025 TOUCHDOWN TACOS",
        personalization=("League plate: league name (2 lines, up to ~16 characters each). Year plates: year + "
                         "champion team (up to ~20 characters), 12 slots."),
        process_notes=(
            "Price $149 is a guess at retail for a 17 in perpetual trophy kit; it needs a costing pass in costing.py / "
            "cost_model.xlsx. The concept's league name is a trademark and is not used; the plate reads SUNDAY FUNDAY "
            "FANTASY FOOTBALL. Materials: walnut ply 3 mm and 6 mm, maple ply 3 mm, clear cast acrylic 3 mm; every part "
            "fits a 600 x 400 mm sheet (largest: plinth_1 344 x 180 mm).\n\n"
            "RECURRING ADD-ON (sell one every season): the year plates are separate small files "
            "(year_plate_2024, year_plate_2025, year_plate_blank; 54 x 30 mm maple 3 mm). Next season's plate is made "
            "with `python kit_league_trophy.py <year> \"<TEAM NAME>\"` in 08_Tools/keepsake_gen, which writes "
            "addon_year_plates/league-trophy__year_plate_<year>.svg/.dxf in this folder. Several plates nest on one "
            "small offcut, so batch the season's orders. Suggested add-on price: about $12-15 per plate, shipped flat in "
            "an envelope (no hardware needed).\n\n"
            "Test cut first: the plates slide in a channel exactly one sheet thick (3.2 mm walnut spacer, 3.2 mm maple "
            "plate). Cut one tier's spacer + frame and two plates and check the slide: if tight, sand the back of the "
            "plate; if loose, a strip of tape on the back. The plates must not be glued. Also check the 1.5 mm pin "
            "holes against the actual pins."
            + FULFILMENT_TOUCH),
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
              title=f"League trophy add-on year plate {year} {team.upper()} - maple ply 3.2 mm - qty 1")
    return base


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print('usage: python kit_league_trophy.py <year> "<TEAM NAME>"')
        sys.exit(2)
    print("wrote", write_addon_plate(sys.argv[1], sys.argv[2]) + ".svg/.dxf")
