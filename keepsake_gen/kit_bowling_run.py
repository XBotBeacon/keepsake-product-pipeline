"""Advanced flat-pack kit: bowling ball-run perpetual trophy ("STRIKE FORCE BOWLING LEAGUE").

Concept: 09_Ideabook/concepts/round3/20-bowling-run.png (round3/PROMPT.md concept 20).

FIX 2026-10-29 (audit 1 #29: track read as stair brackets, blank icon plates, 119 pieces). The
stop posts are now clear acrylic (they live only in the clear spacer and guard layers), so each run
reads as a slim sloped birch rail inside a clear chute; the 8 blank plates are engraved icon plates;
the 20-piece slot-in plate holders are gone (plates pin straight onto the panel), so 99 pieces.
Maple -> birch. Old module: _replaced/kit_bowling_run_pre_fix.py.

A walnut back panel stands in a finger-jointed walnut tray. A zig-zag track of layered rails is
glued to the panel; a bought-in 19 mm (3/4") hardwood ball really rolls down it:
  - every rail run is a 5-layer stack (from the panel out): birch back rail, clear acrylic spacer 6
    (with the clear stop post), clear spacer 3, birch front rail, clear acrylic guard. The ball rides on
    the inner corners of the two birch rails (9.0 mm apart) with clear walls to the panel and the guard.
  - runs slope at 7 deg (brief: at least 4-5 deg). At each turn the run ends 26 mm short of a stop post
    (part of the next run's layers) and the ball drops 28 mm onto the run below, which starts under it.
  - 9 identical full runs (odd runs are the same parts flipped over) + 1 short last run that drops the
    ball onto the centre line of a sloped (4 deg) birch lane in the tray, where it rolls into
    10 cross-lap birch bowling pins.
  - 10 birch plates beside the turns (5 per side), each held by 2 brass escutcheon pins: 2 engraved
    YEAR PLATES and 8 engraved bowling ICON plates (strike ball, pin fan, pin burst, pin rack). Each
    season a new year plate replaces an icon plate (recurring add-on). Next season's plate:
        python kit_bowling_run.py 2026 "TEAM NAME"
  - birch crest overlay engraved STRIKE FORCE / BOWLING LEAGUE.

World axes: X right, -Y toward the viewer, Z up, mm. Panel front face at y = 0, centred on x = 0.
"""
import math
import os
import sys

from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import geom as G
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "bowling-run"
PRICE = 179        # old price kept (2026-10-29 policy: loses money at estimated rates); see process_notes
SC = SLOT_CLEARANCE
tW6, tW3, tM6, tM3, tA3 = T("walnut_6"), T("walnut_3"), T("birch_6"), T("birch_3"), T("acrylic_clear_3")
tC6 = T("acrylic_clear_6")

# ------------------------------------------------------------------ key dimensions (mm)
PW, PH = 380.0, 590.0          # back panel body (without tabs)
Z0 = tW6                       # panel bottom edge sits on the tray bottom
SLOPE = 7.0                    # track slope, degrees
TAN = math.tan(math.radians(SLOPE))
XL, XR = -74.0, 74.0           # stop-post faces (left / right)
POST_W = 12.0
GAP = 26.0                     # rail end -> next stop post (ball falls through it)
DROP = 28.0                    # rail-top drop at each turn
RAIL_H = 9.0                   # rail band height
SPACER_DROP = 3.0              # spacer top below the rail top (ball dips 1.3 mm between rails)
GUARD_UP = 12.0                # guard top above the rail top
POST_UP = 49.0                 # post top above the rail top at the post
N_RUNS = 10
LAST_END = 13.0                # last run's rails end at x = +13 -> ball drops at x ~ 0
FINAL_DROP = 32.0              # last rail top above the lane
BALL_R = 9.525                 # 3/4" ball

# layer stack (y of the back face, material) - panel front face at y = 0
LAYERS = [("back_rail", "birch_6", 0.0),
          ("spacer", "acrylic_clear_6", -tM6),
          ("spacer_thin", "acrylic_clear_3", -tM6 - tC6),
          ("front_rail", "birch_6", -tM6 - tC6 - tA3)]
Y_GUARD = -tM6 - tC6 - tA3 - tM6            # -21.0
BALL_Y = -tM6 - (tC6 + tA3) / 2             # channel centre, -10.5

# tray / lane
T_OY = -175.0                  # tray front face
T_BACK = tW6 + 12.0            # tray back edge (behind the panel)
LT = PW + 2 * tW6              # tray outer width (panel side tabs pass through the side walls)
DT = T_BACK - T_OY
HF, HS = 40.0, 140.0           # tray front height, side height at the back
LANE_A = 4.0                   # lane slope, degrees
LANE_YF, LANE_YB = -150.0, -1.0
LANE_ZF = tW6 + 8.0            # lane underside at its front edge
LANE_HALF = 110.0              # lane floor half width
WALL_X = 100.0                 # inner face of the acrylic lane walls
WALL_UP = 18.0
STRINGER_X = 60.0
BRACE_X, BRACE_D, BRACE_H = 130.0, 85.0, 135.0   # rear stabiliser braces
BRACE_TABS = ((45.0, 65.0), (100.0, 120.0))
PIN_H, PIN_SPACING = 38.0, 27.0
HEAD_PIN_Y = -55.0

# back-panel split (so every part fits 305 x 508 mm): seam height, dovetail keys, rear splice plate
PANEL_SEAM = 292.0             # lower half 0..302 (with keys), upper half 292..596.4
KEY_X = (-120.0, -40.0, 40.0, 120.0)
KEY_NECK, KEY_W, KEY_D = 14.0, 20.0, 10.0
SPLICE_W, SPLICE_H = 300.0, 80.0

# plates
PLATE_W, PLATE_H = 84.0, 44.0
HOLD_W, HOLD_H = 98.0, 50.0
SIDE = (HOLD_W - PLATE_W - 0.6) / 2         # holder side wall (6.7)
CH_BOT = 2.5                                # channel bottom
LIP = 3.2                                   # plate border inset (was the holder lip)
PLATE_PIN_X = 2.9                           # escutcheon-pin hole centre from each plate end
PIN_R = 0.75                                # 1.5 mm pilot for brass escutcheon pins
YEAR_TEXT = {0: ("2024", "ALLEY CATS"), 1: ("2025", "SPLIT HAPPENS")}
FONT = "sans_bold"
CREST_LINES = ("STRIKE FORCE", "BOWLING LEAGUE")

# ------------------------------------------------------------------ heights
CA, SA = math.cos(math.radians(LANE_A)), math.sin(math.radians(LANE_A))
TANA = SA / CA


def lane_under(y):
    return LANE_ZF + (y - LANE_YF) * TANA


def lane_top(y):
    return lane_under(y) + tM6 / CA


LAST_TOP_END = lane_top(LANE_YB) + FINAL_DROP
S_LAST = LAST_TOP_END + (XR - LAST_END) * TAN            # run 9 rail top at its post
RUN_LEN = (XR - GAP) - XL                                 # 122 mm of rail per full run
RUN_STEP = RUN_LEN * TAN + DROP
S = [S_LAST + DROP + RUN_LEN * TAN + (N_RUNS - 2 - k) * RUN_STEP for k in range(N_RUNS - 1)] + [S_LAST]


# ------------------------------------------------------------------ helpers
def rotm(rx, ry, rz):
    rx, ry, rz = (math.radians(a) for a in (rx, ry, rz))
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    Rx = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]
    Ry = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]
    Rz = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]
    return mul(Rz, mul(Ry, Rx))


def mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def apply(R, v):
    return tuple(sum(R[i][k] * v[k] for k in range(3)) for i in range(3))


def euler(R):
    ry = math.asin(max(-1.0, min(1.0, -R[2][0])))
    rx = math.atan2(R[2][1], R[2][2])
    rz = math.atan2(R[1][0], R[0][0])
    return tuple(math.degrees(a) for a in (rx, ry, rz))


def tilted_pose(base, loc0, rot0):
    """Pose of a part whose pose (loc0, rot0) is given relative to `base` on the lane, then the
    whole lot tilted with the lane (about X)."""
    Rt = rotm(LANE_A, 0, 0)
    off = apply(Rt, loc0)
    return Pose(tuple(b + o for b, o in zip(base, off)), euler(mul(Rt, rotm(*rot0))))


def band(zt, x0, x1, lo, hi):
    return Polygon([(x0, zt(x0) + lo), (x1, zt(x1) + lo), (x1, zt(x1) + hi), (x0, zt(x0) + hi)])


def run_shapes(s_top, rail_len, guard_end):
    """Canonical L->R run with its stop post on the left (post face at XL), world (x, z) coords.
    Returns {layer: shape} for the 4 wood layers + 'guard', and the pin-hole points."""
    zt = lambda x: s_top - (x - XL) * TAN
    xe = XL + rail_len
    post = G.rrect(POST_W, RAIL_H + POST_UP, 2.0, XL - POST_W, s_top - RAIL_H)
    post = unary_union([post, G.rect(POST_W, 4, XL - POST_W, s_top - RAIL_H)])
    x0 = XL - POST_W
    pins = [(x, zt(x) - 5.5) for x in (XL + 22.0, xe - 18.0)]
    rail_band = band(zt, x0, xe, -RAIL_H, 0)
    rail = unary_union([rail_band, post])          # footprint (glue guide)
    spacer = unary_union([band(zt, x0, xe, -RAIL_H, -SPACER_DROP), post])
    guard = unary_union([band(zt, x0, guard_end, -RAIL_H, GUARD_UP), post])
    small = unary_union([G.circle(x, z, 0.5, 12) for x, z in pins])
    big = unary_union([G.circle(x, z, PIN_R, 16) for x, z in pins])
    # FIX: the birch rails are plain sloped bands; the stop post exists only in the clear spacer and
    # guard layers, so the turn reads as a clear chute end, not a wooden stair bracket.
    return ({"back_rail": rail_band.difference(small), "spacer": spacer.difference(small),
             "spacer_thin": spacer.difference(small), "front_rail": rail_band.difference(small),
             "guard": guard.difference(big)}, pins, rail)


def mirror(g):
    return affinity.scale(g, -1, 1, origin=(0, 0))


def pin_profile(slot_from_top):
    """Half of a cross-lap bowling pin, centred on x = 0, base at y = 0."""
    prof = [(0.00, 0.130), (0.06, 0.165), (0.16, 0.195), (0.28, 0.200), (0.40, 0.188), (0.50, 0.160),
            (0.58, 0.130), (0.64, 0.120), (0.70, 0.124), (0.78, 0.140), (0.86, 0.142), (0.93, 0.120),
            (0.98, 0.070), (1.00, 0.0)]
    right = [(r * PIN_H, h * PIN_H) for h, r in prof]
    pts = right + [(-x, y) for x, y in reversed(right)][1:-1]
    shape = Polygon(pts).buffer(0)
    sw = tM3 + SC
    slot = G.rect(sw, PIN_H / 2 + 1, -sw / 2, PIN_H / 2) if slot_from_top else G.rect(sw, PIN_H / 2 + 1, -sw / 2, -1)
    shape = shape.difference(slot)
    stripes = unary_union([G.rect(40, 1.1, -20, PIN_H * 0.655), G.rect(40, 1.1, -20, PIN_H * 0.715)])
    return shape, stripes.intersection(shape.buffer(-0.3))


def ball_icon(cx, cy, r):
    holes = [G.circle(cx - r * 0.18, cy + r * 0.42, r * 0.13), G.circle(cx + r * 0.18, cy + r * 0.42, r * 0.13),
             G.circle(cx + r * 0.02, cy + r * 0.08, r * 0.15)]
    return G.circle(cx, cy, r, 48).difference(unary_union(holes))


def pin_icon(cx, by, h, angle=0.0):
    prof = [(0.00, 0.13), (0.16, 0.195), (0.28, 0.2), (0.5, 0.16), (0.62, 0.11), (0.7, 0.115),
            (0.84, 0.14), (0.95, 0.11), (1.0, 0.0)]
    right = [(r * h, y * h) for y, r in prof]
    p = Polygon(right + [(-x, y) for x, y in reversed(right)][1:-1]).buffer(0)
    p = affinity.rotate(p, angle, origin=(0, 0))
    return affinity.translate(p, cx, by)


def plate_outline():
    holes = unary_union([G.circle(PLATE_PIN_X, PLATE_H / 2, PIN_R, 16),
                         G.circle(PLATE_W - PLATE_PIN_X, PLATE_H / 2, PIN_R, 16)])
    return G.rrect(PLATE_W, PLATE_H, 2.0).difference(holes)


def plate_border():
    vis = G.rrect(PLATE_W - 2 * LIP, PLATE_H - 2 * LIP, 2.0, LIP, LIP)
    return vis.buffer(-1.4).difference(vis.buffer(-2.0))


def speed_lines(x1, cy, n=3, length=20.0, gap=4.2):
    """Tapered motion streaks ending at x1 (filled wedges, >= 2 mm at the thick end)."""
    out = []
    for i in range(n):
        y = cy + (i - (n - 1) / 2) * gap
        L = length * (1.0 - 0.18 * abs(i - (n - 1) / 2))
        out.append(Polygon([(x1 - L, y), (x1, y - 1.1), (x1, y + 1.1)]))
    return unary_union(out)


def icon_art(kind):
    """Bowling icon centred on the plate (own geometry, no font glyphs)."""
    cx, cy = PLATE_W / 2, PLATE_H / 2
    if kind == "strike":          # ball with speed streaks
        g = unary_union([ball_icon(cx + 9, cy, 11.0), speed_lines(cx - 4.5, cy, 3, 22.0, 5.2)])
    elif kind == "fan":           # three pins fanned out
        g = unary_union([pin_icon(cx + dx, cy - 13.5, 27.0, ang) for dx, ang in ((-9, 22), (0, 0), (9, -22))])
    elif kind == "burst":         # head pin flying, two pins tumbling, rays
        g = unary_union([pin_icon(cx, cy - 14.0, 26.0, 0), pin_icon(cx - 13, cy - 12.0, 20.0, 48),
                         pin_icon(cx + 13, cy - 12.0, 20.0, -48)]
                        + [G.line_rect(cx + 14 * math.cos(a), cy + 4 + 14 * math.sin(a),
                                       cx + 19 * math.cos(a), cy + 4 + 19 * math.sin(a), 2.0)
                           for a in (math.radians(d) for d in (55, 75, 105, 125))])
    else:                         # "rack": back row of pins + ball rolling in
        g = unary_union([pin_icon(cx - 6 + dx, cy - 12.5, 24.0) for dx in (-12, -4, 4, 12)]
                        + [ball_icon(cx + 22, cy - 6.0, 6.5)])
    return g


ICONS = ("strike", "fan", "burst", "rack")


def icon_plate(kind):
    eng = unary_union([plate_border(), icon_art(kind)]).intersection(plate_outline().buffer(-0.2))
    return plate_outline(), eng


def year_plate(year=None, team=None):
    shape = plate_outline()
    if year is None:
        return shape, None
    border = plate_border()
    cx = PLATE_W / 2
    eng = unary_union([
        border,
        G.text(year, FONT, 10.0, cx + 7, PLATE_H / 2 + 1.5, "center", 0.6),
        G.text(team, FONT, 4.6, cx + 7, PLATE_H / 2 - 9.5, "center", 0.3, max_w=PLATE_W - 2 * LIP - 26),
        ball_icon(15.5, PLATE_H / 2 - 1.0, 7.0),
    ])
    return shape, eng


def holder_shapes():
    spacer = G.rect(HOLD_W, HOLD_H).difference(G.rect(PLATE_W + 0.6, HOLD_H, SIDE, CH_BOT))
    holes = unary_union([G.circle(SIDE / 2, HOLD_H / 2, PIN_R, 16), G.circle(HOLD_W - SIDE / 2, HOLD_H / 2, PIN_R, 16)])
    win = G.rrect(PLATE_W + 0.6 - 2 * LIP, HOLD_H - 6.5 - CH_BOT - LIP, 2.5, SIDE + LIP, CH_BOT + LIP)
    frame = G.rrect(HOLD_W, HOLD_H, 2.5).difference(win)
    return spacer.difference(holes), frame.difference(holes)


def plate_pos(i):
    """Lower-left corner (world x, z) of plate i (centred where the old holder sat)."""
    hx, hz = holder_xz(i)
    return hx + (HOLD_W - PLATE_W) / 2, hz + (HOLD_H - PLATE_H) / 2


def holder_xz(i):
    """Lower-left corner (world x, z) of plate holder i (beside the post of run i)."""
    left = i % 2 == 0
    x = -PW / 2 + 4.0 if left else PW / 2 - 4.0 - HOLD_W
    return x, S[i] - 7.0


# ------------------------------------------------------------------ tray
def tray_parts():
    t = tW6
    ox, oy = -LT / 2, T_OY
    # bottom
    bot = G.finger_panel(LT, DT, t, {"v0": True, "u0": True, "u1": True, "v1": None},
                         {(u, v): True for u in ("u0", "u1") for v in ("v0", "v1")})
    bot = affinity.translate(bot, ox, oy)
    slots = [G.rect(40 + SC, t + SC, cx - (40 + SC) / 2, -SC / 2) for cx in (-130.0, 0.0, 130.0)]
    for sx in (-1, 1):
        xs = sx * STRINGER_X - t / 2 - SC / 2
        for y in (-125.0, -30.0):
            slots.append(G.rect(t + SC, 20 + SC, xs, y - (20 + SC) / 2))
    bot = bot.difference(unary_union(slots))
    # front
    fr = G.finger_panel(LT, HF, t, {"v0": False, "u0": True, "u1": True, "v1": None},
                        {("u0", "v0"): False, ("u1", "v0"): False, ("u0", "v1"): True, ("u1", "v1"): True})
    fr = affinity.translate(fr, ox, 0)
    # side (local u = world y, v = world z)
    sd = G.finger_panel(DT, HF, t, {"v0": False, "u0": False, "u1": None, "v1": None},
                        {("u0", "v0"): False, ("u0", "v1"): False, ("u1", "v0"): False, ("u1", "v1"): True})
    sd = affinity.translate(sd, oy, 0)
    uf = DT - 32.0
    pts = [(oy + t, HF - 0.01)]
    for i in range(41):
        u = uf * i / 40
        pts.append((oy + max(u, t), HF + (HS - HF) * (u / uf) ** 2.4))
    pts += [(T_BACK, HS), (T_BACK, HF - 0.01)]
    upper = Polygon(pts).buffer(0)
    upper = upper.buffer(-3, quad_segs=8).buffer(3, quad_segs=8)
    upper = unary_union([upper, G.rect(DT - t, 4, oy + t, HF - 2)]).intersection(box(oy + t, HF - 2, T_BACK, HS))
    sd = unary_union([sd, upper])
    sslots = [G.rect(t + SC, z1 - z0 + SC, -SC / 2, z0 - SC / 2) for z0, z1 in ((30.0, 60.0), (85.0, 125.0))]
    sd = sd.difference(unary_union(sslots))
    return [
        Part("tray_bottom", "walnut_6", bot, poses=[flat(0, 0, 0)],
             note="Tray floor. The panel's 3 bottom tabs and the 2 lane stringers drop into its slots."),
        Part("tray_front", "walnut_6", fr, poses=[upright(0, oy + t, 0)],
             note="Low front wall; fingers interlock with the floor and both sides."),
        Part("tray_side", "walnut_6", sd, poses=[Pose((ox, 0, 0), (90, 0, 90)), Pose((LT / 2 - t, 0, 0), (90, 0, 90))],
             note="Left and right side (same part). The curved tall end braces the back panel; its 2 slots take "
                  "the panel's side tabs."),
    ]


def panel_part(guides):
    body = unary_union([G.rect(PW, PH - 40, -PW / 2, Z0),
                        G.arch_top(PW - 40, 90, -PW / 2 + 20, Z0 + PH - 90, rise=34)])
    body = body.buffer(-2, quad_segs=6).buffer(2, quad_segs=6)
    tabs = [G.rect(40, Z0 + 0.01, cx - 20, 0) for cx in (-130.0, 0.0, 130.0)]
    for z0, z1 in ((30.0, 60.0), (85.0, 125.0)):
        tabs += [G.rect(tW6 + 0.01, z1 - z0, -PW / 2 - tW6, z0), G.rect(tW6 + 0.01, z1 - z0, PW / 2 - 0.01, z0)]
    shape = unary_union([body] + tabs)
    holes = []
    for i in range(N_RUNS):
        qx, qz = plate_pos(i)
        holes += [G.circle(qx + PLATE_PIN_X, qz + PLATE_H / 2, 0.5, 12),
                  G.circle(qx + PLATE_W - PLATE_PIN_X, qz + PLATE_H / 2, 0.5, 12)]
    for sx in (-1, 1):
        holes += [G.rect(tW6 + SC, z1 - z0 + SC, sx * BRACE_X - (tW6 + SC) / 2, z0 - SC / 2) for z0, z1 in BRACE_TABS]
    shape = shape.difference(unary_union(holes))
    # Glue guides: 3 mm corner dots inside each rail stack / plate footprint (hidden once glued).
    # FIX 2026-10-29: dots instead of full hairline outlines, which were ~$28 of raster engraving.
    dots = []
    for g in guides:
        inner = g.buffer(-3.5)
        if inner.is_empty:
            continue
        for q in getattr(inner, "geoms", [inner]):
            for c in list(q.simplify(1.0).exterior.coords)[:-1]:
                dots.append(G.circle(c[0], c[1], 1.5, 12))
    eng = unary_union(dots).intersection(shape)
    # The one-piece panel (392.8 x 596.4) does not fit Pololu's 305 x 508 mm sheet: split it into a lower
    # and an upper half (each ~393 x 302) with 4 glued dovetail keys in the seam, lapped from behind by
    # a walnut splice plate; the rail stacks, post and plate holder glued across the seam add strength.
    keys = unary_union([Polygon([(kx - KEY_NECK / 2, PANEL_SEAM - 0.01), (kx + KEY_NECK / 2, PANEL_SEAM - 0.01),
                                 (kx + KEY_W / 2, PANEL_SEAM + KEY_D), (kx - KEY_W / 2, PANEL_SEAM + KEY_D)])
                        for kx in KEY_X])
    big = 1000.0
    lower = unary_union([shape.intersection(box(-big, -big, big, PANEL_SEAM)), keys]).buffer(0)
    upper = shape.intersection(box(-big, PANEL_SEAM, big, big)).difference(
        keys.buffer(0.05, join_style="mitre")).buffer(0)
    note = ("The small engraved corner dots are glue guides for every rail stack and plate; they end up hidden. "
            "The panel is made of 2 halves (seam at z = %.0f mm) joined by 4 dovetail keys and the rear splice "
            "plate." % PANEL_SEAM)
    splice = G.rrect(SPLICE_W, SPLICE_H, 3.0, -SPLICE_W / 2, PANEL_SEAM - SPLICE_H / 2)
    return [
        Part("back_panel_lower", "walnut_6", lower, engrave=eng.intersection(lower), poses=[upright(0, tW6, 0)],
             note="Walnut back panel, LOWER half (dovetail keys on its top edge). " + note),
        Part("back_panel_upper", "walnut_6", upper, engrave=eng.intersection(upper), poses=[upright(0, tW6, 0)],
             note="Walnut back panel, UPPER half (dovetail sockets on its bottom edge). " + note),
        Part("back_splice_plate", "walnut_3", splice, poses=[upright(0, tW6 + tW3, 0)],
             note="Rear splice plate: glued across the panel seam on the BACK (half-lap by lamination)."),
    ]


def crest_part():
    w, h, x0, z0 = 324.0, 78.0, -162.0, S[0] + POST_UP + 5.0
    shape = G.arch_top(w, h, x0, z0, rise=30).buffer(-1.5, quad_segs=6).buffer(1.5, quad_segs=6)
    cx = 0.0
    border = shape.buffer(-3.0).difference(shape.buffer(-3.7))
    l1 = G.text(CREST_LINES[0], "serif_bold", 16.0, cx, z0 + 38.0, "center", 0.8, w - 60)
    l2 = G.text(CREST_LINES[1], "serif_bold", 8.0, cx, z0 + 22.0, "center", 1.6, w - 120)
    w2 = l2.bounds[2] - l2.bounds[0]
    yr = z0 + 26.0
    rules = unary_union([G.line_rect(-w2 / 2 - 34, yr, -w2 / 2 - 6, yr, 0.8),
                         G.line_rect(w2 / 2 + 6, yr, w2 / 2 + 34, yr, 0.8)])
    ball = ball_icon(-w2 / 2 - 46, yr, 8.5)
    pins = unary_union([pin_icon(w2 / 2 + 46 + dx, z0 + 14.5, 23, ang) for dx, ang in ((-7, 18), (0, 0), (7, -18))])
    dots = unary_union([G.circle(cx + dx, z0 + 9.0, 1.3, 16) for dx in (-24, -12, 0, 12, 24)])
    eng = unary_union([border, l1, l2, rules, ball, pins, dots]).intersection(shape.buffer(-0.2))
    return Part("crest_plate", "birch_3", shape, engrave=eng, poses=[upright(0, 0.0, 0)],
                note="Birch crest overlay; glue centred on the panel top (even walnut margin). Engraved "
                     "STRIKE FORCE / BOWLING LEAGUE.")


def brace_part():
    """Rear stabiliser (local u = world y, v = world z): stands behind the panel, steps over the tray floor,
    2 tabs through the panel."""
    yb = tW6
    pts = [(T_BACK, 0.0), (yb + BRACE_D, 0.0), (yb + BRACE_D, 8.0), (yb + 6, BRACE_H), (yb, BRACE_H),
           (yb, Z0), (T_BACK, Z0)]
    g = Polygon(pts).buffer(-3, quad_segs=6).buffer(3, quad_segs=6)
    g = unary_union([g, G.rect(4, BRACE_H - Z0 - 4, yb, Z0)])
    g = unary_union([g] + [G.rect(tW6 + 0.01, z1 - z0, 0.0, z0) for z0, z1 in BRACE_TABS])
    return Part("rear_brace", "walnut_6", g,
                poses=[Pose((sx * BRACE_X - tW6 / 2, 0, 0), (90, 0, 90)) for sx in (-1, 1)],
                note="Rear stabiliser (2, same part): its 2 tabs push through the panel slots from behind; the foot "
                     "steps over the tray floor and stands on the table, so the tall panel cannot tip backwards.")


# ------------------------------------------------------------------ lane
def lane_parts():
    t = tW6
    L = (LANE_YB - LANE_YF) / CA
    tab_s = (60.0, 135.0)
    wall_s = (25.0, 75.0, 125.0)
    TW = 14.0

    def s_of(y):          # lane-local s of a point on the TOP surface at world y
        return (y - LANE_YF + t * SA) / CA

    floor = G.rect(2 * LANE_HALF, L, -LANE_HALF, 0)
    slots = []
    for sx in (-1, 1):
        xs = sx * STRINGER_X - t / 2 - SC / 2
        slots += [G.rect(t + SC, TW + SC + 0.6, xs, s - (TW + SC + 0.6) / 2) for s in tab_s]
        xw = WALL_X if sx > 0 else -WALL_X - tA3
        slots += [G.rect(tA3 + SC, TW + SC, xw - SC / 2, s - (TW + SC) / 2) for s in wall_s]
    floor = floor.difference(unary_union(slots))
    # engraving: pin spots, arrows, approach dots, foul line
    spots = pin_spots()
    eng = [G.ring(G.circle(px, s_of(py), 6.0, 32), G.circle(px, s_of(py), 5.2, 32)) for px, py in spots]
    sa = s_of(-30.0)
    for dx in (-24, -12, 0, 12, 24):
        eng.append(Polygon([(dx - 2.6, sa - 3), (dx + 2.6, sa - 3), (dx, sa + 5)]))
    for dx in (-30, -15, 0, 15, 30):
        eng.append(G.circle(dx, s_of(-20.0), 1.0, 12))
    eng.append(G.rect(2 * (WALL_X - 3), 0.8, -(WALL_X - 3), s_of(-40.0)))
    for sx in (-1, 1):
        eng.append(G.line_rect(sx * (WALL_X - 3), 8, sx * (WALL_X - 3), L - 8, 0.6))
    eng = unary_union(eng)
    floor_p = Part("lane_floor", "birch_6", floor, engrave=eng,
                   poses=[Pose((0, LANE_YF, LANE_ZF), (LANE_A, 0, 0))],
                   note="Birch lane, sloping 4 deg toward the front. Sits on the 2 stringer tabs; the acrylic walls "
                        "plug into its outer slots. Engraved pin spots show where to set up the 10 pins.")

    # stringers: local u = world y, v = world z; top edge = lane underside
    n = (-SA, CA)
    yb0, yb1 = LANE_YF + 3.0, -4.0
    body = Polygon([(yb0, Z0 - 0.01), (yb1, Z0 - 0.01), (yb1, lane_under(yb1)), (yb0, lane_under(yb0))])
    tabs = [G.rect(20, Z0 + 0.01, y - 10, 0) for y in (-125.0, -30.0)]

    def ptop(s, off=0.0):
        return (LANE_YF + s * CA + n[0] * off, LANE_ZF + s * SA + n[1] * off)

    for s in tab_s:
        a, b = ptop(s - TW / 2, -0.05), ptop(s + TW / 2, -0.05)
        c, d = ptop(s + TW / 2, t), ptop(s - TW / 2, t)
        tabs.append(Polygon([a, b, c, d]))
    stringer = unary_union([body] + tabs)
    str_p = Part("lane_stringer", "walnut_6", stringer,
                 poses=[Pose((sx * STRINGER_X - t / 2, 0, 0), (90, 0, 90)) for sx in (-1, 1)],
                 note="Lane support (2, same part). Bottom tabs into the tray floor, angled top tabs into the lane.")

    # lane walls (acrylic), standing on the lane top surface
    def ptop2(s, off):
        return (LANE_YF + s * CA + n[0] * (t + off), LANE_ZF + s * SA + n[1] * (t + off))

    s0, s1 = 3.0, L - 2.0
    wall = Polygon([ptop2(s0, 0), ptop2(s1, 0), ptop2(s1, WALL_UP), ptop2(s0 + 14, WALL_UP), ptop2(s0, 8)])
    wtabs = [Polygon([ptop2(s - TW / 2, 0.05), ptop2(s + TW / 2, 0.05), ptop2(s + TW / 2, -t), ptop2(s - TW / 2, -t)])
             for s in wall_s]
    wall = unary_union([wall] + wtabs).buffer(0)
    wall_p = Part("lane_wall", "acrylic_clear_3", wall,
                  poses=[Pose((WALL_X, 0, 0), (90, 0, 90)), Pose((-WALL_X - tA3, 0, 0), (90, 0, 90))],
                  note="Clear gutter walls (2, same part); peel the film, push the 3 tabs into the lane slots.")
    return [floor_p, str_p, wall_p]


def pin_spots():
    dy = PIN_SPACING * math.sqrt(3) / 2
    out = []
    for row in range(4):
        for k in range(row + 1):
            out.append(((k - row / 2) * PIN_SPACING, HEAD_PIN_Y - row * dy))
    return out


def pin_parts():
    a, ea = pin_profile(True)
    b, eb = pin_profile(False)
    pa, pb = [], []
    for px, py in pin_spots():
        base = (px, py, lane_top(py))
        pa.append(tilted_pose(base, (0, tM3 / 2, 0), (90, 0, 0)))
        pb.append(tilted_pose(base, (tM3 / 2, 0, 0), (90, 0, -90)))
    return [Part("pin_half_a", "birch_3", a, engrave=ea, poses=pa,
                 note="Bowling pin half with the slot from the top (10). Slide it down over a pin_half_b."),
            Part("pin_half_b", "birch_3", b, engrave=eb, poses=pb,
                 note="Bowling pin half with the slot from the bottom (10). The two halves make a cross-shaped "
                      "free-standing pin, 38 mm tall; no glue so knocked pins survive.")]


# ------------------------------------------------------------------ product
FULFILMENT = """

## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave the birch and clear acrylic parts (birch 6 and 3, clear acrylic 6 and 3: rails, chute spacers, guards, lane, pins, plates, crest), parts left in the sheet on micro-tabs | Pololu | Send the `.svg` files. Engraving is on the top face of every part (no mirrored files). No sanding, stain or finish; acrylic film stays on. |
| Cut the walnut parts (solid walnut 6.4 and 3.2: back panel halves + splice plate, tray, rear braces, lane stringers) | Ponoko | Every part fits a 305 x 508 mm (12 x 20 in) sheet: the back panel is cut as 2 halves (~393 x 302 mm each) plus a rear splice plate. |
| Pack the boards, hardware bag and QR assembly card | Pololu (receives the Ponoko walnut) or Andrew | Flat box about 620 x 420 x 60 mm. |
| Hardware bag: 2 x 3/4" (19 mm) hardwood balls (1 spare), 20 x brass escutcheon pins #18 x 1/2", 20 x #18 x 3/8", 6 x 12 mm felt pads, 30 ml wood glue | Hardware supplier (drop-ship) or stocked by the fabricator | All catalog items (craft-supply wooden balls, Hillman/Everbilt brass escutcheon pins, felt pads). |
| Engrave the 2 personalised year plates (2 small files) | Andrew -> fabricator | Run `python kit_bowling_run.py <year> "<TEAM>"` for each plate and email the SVGs with the order. |
| Assemble: tray, panel, 10 rail stacks, holders, crest, lane, pins | Customer | About 3 hours plus glue time. Rail stacks must be glued on the engraved guides so the 7 deg slopes and drops are right. |
| Recurring add-on: one engraved year plate each season | Andrew -> Pololu -> customer | 84 x 44 mm birch 3 mm with its 2 pin holes; ships flat in an envelope with 2 escutcheon pins. Batch the season's orders onto one offcut. |
| First article / test cut | Andrew (once) | Build one kit: check the ball runs top to bottom through the clear chutes, the tray finger joints, the lane stringer tabs and the pin cross-laps. |

Still needs Andrew's hands: (1) the per-order plate text (idea: an order form that writes year + team straight into the add-on script and emails the plate SVG to the fabricator; the kit itself is identical for every order); (2) the one-time first article (idea: make it the fabricator's first paid order, together with the tolerance comb).
"""


@product
def bowling_run():
    parts, comps, guides = [], [], []
    canon, pin_pts, fp = run_shapes(S[0], RUN_LEN, XR)
    last, last_pins, fp_last = run_shapes(S_LAST, XR - LAST_END, XL + XR - LAST_END)
    last = {k: mirror(v) for k, v in last.items()}
    fp_last = mirror(fp_last)
    last_pins = [(-x, z) for x, z in last_pins]
    brass = []
    for k in range(N_RUNS - 1):
        dz = S[k] - S[0]
        g = affinity.translate(fp, 0, dz)
        guides.append(g if k % 2 == 0 else mirror(g))
        for x, z in pin_pts:
            brass.append(Pose(((x if k % 2 == 0 else -x), Y_GUARD - tA3, z + dz), (90, 0, 0)))
    guides.append(fp_last)
    for x, z in last_pins:
        brass.append(Pose((x, Y_GUARD - tA3, z), (90, 0, 0)))

    def run_poses(t, y_back):
        out = []
        for k in range(N_RUNS - 1):
            dz = S[k] - S[0]
            out.append(upright(0, y_back, dz) if k % 2 == 0 else Pose((0, y_back - t, dz), (90, 0, 180)))
        return out

    for name, mat, yb in LAYERS + [("guard", "acrylic_clear_3", Y_GUARD)]:
        t = T(mat)
        parts.append(Part(f"run_{name}", mat, canon[name], poses=run_poses(t, yb),
                          note=f"Track layer '{name}' of the 9 full runs (same part; runs 2, 4, 6, 8 use it flipped over)."))
    for name, mat, yb in LAYERS + [("guard", "acrylic_clear_3", Y_GUARD)]:
        parts.append(Part(f"last_run_{name}", mat, last[name], poses=[upright(0, yb, 0)],
                          note=f"Track layer '{name}' of the short last run (drops the ball onto the lane)."))
    # exit stop post above the lane
    ex = G.rrect(POST_W, LAST_TOP_END + 21.0 - (lane_top(LANE_YB) + 1.3), 2.0, -LAST_END - POST_W,
                 lane_top(LANE_YB) + 1.3)
    guides.append(ex)
    parts.append(Part("exit_post", "acrylic_clear_6", ex,
                      poses=[upright(0, LAYERS[0][2], 0), upright(0, LAYERS[1][2], 0), upright(0, LAYERS[3][2], 0)],
                      note="Exit stop post (3 clear 6 mm layers): stops the ball over the lane centre line."))
    parts.append(Part("exit_post_thin", "acrylic_clear_3", ex, poses=[upright(0, LAYERS[2][2], 0)],
                      note="Exit post: the 3 mm clear layer."))

    # plates: pinned straight onto the panel (FIX: no holders)
    plate_xz = [plate_pos(i) for i in range(N_RUNS)]
    pp = {}
    icon_i = 0
    for i, (qx, qz) in enumerate(plate_xz):
        guides.append(G.rect(PLATE_W, PLATE_H, qx, qz))
        for px in (qx + PLATE_PIN_X, qx + PLATE_W - PLATE_PIN_X):
            brass.append(Pose((px, -tM3, qz + PLATE_H / 2), (90, 0, 0)))
        key = YEAR_TEXT.get(i)
        if key:
            k = key[0]
        else:
            k = ICONS[icon_i % len(ICONS)]
            icon_i += 1
        pp.setdefault(k, []).append(upright(qx, 0.0, qz))
    for i, (yr, team) in sorted(YEAR_TEXT.items()):
        shape, eng = year_plate(yr, team)
        parts.append(Part(f"year_plate_{yr}", "birch_3", shape, engrave=eng, poses=pp[yr],
                          note=f"Year plate {yr} {team}; 2 brass escutcheon pins into the panel pilots."))
    for kind in ICONS:
        shape, eng = icon_plate(kind)
        parts.append(Part(f"icon_plate_{kind}", "birch_3", shape, engrave=eng, poses=pp[kind],
                          note=f"Engraved bowling icon plate '{kind}' ({len(pp[kind])}); 2 brass escutcheon pins. "
                               "Each new season a year plate replaces one icon plate."))

    parts.append(crest_part())
    parts += panel_part(guides)
    parts += tray_parts()
    parts.append(brace_part())
    parts += lane_parts()
    parts += pin_parts()

    # bought-in items
    xb = XL + BALL_R + 0.6
    comps.append(Component("wood_ball_19mm", "torus", (0.3, BALL_R), "walnut",
                           [Pose((xb, BALL_Y, S[0] - (xb - XL) * TAN + 8.2 + BALL_R - 9.5), (0, 0, 0))]))
    comps.append(Component("brass_escutcheon_pin", "cyl", (1.5, 0.9), "brass", brass))
    comps.append(Component("felt_pad", "cyl", (6.0, 1.5), "rubber",
                           [Pose((sx * (LT / 2 - 16), y, -1.5)) for sx in (-1, 1) for y in (T_OY + 16, T_BACK - 16)]
                           + [Pose((sx * BRACE_X, tW6 + BRACE_D - 10, -1.5)) for sx in (-1, 1)]))

    H = Z0 + PH
    DEPTH = tW6 + BRACE_D - T_OY
    summary = (f"Bowling ball-run perpetual trophy, {H:.0f} mm ({H / 25.4:.1f} in) tall, {LT:.0f} x {DEPTH:.0f} mm "
               f"({LT / 25.4:.1f} x {DEPTH / 25.4:.1f} in) footprint including the 2 rear braces. A 19 mm wooden ball rolls down a 10-run zig-zag "
               f"track of birch rails in clear acrylic chutes (7 deg slopes, 28 mm drops at the clear stop "
               f"posts), past 10 engraved birch plates (2 year plates: 2024 ALLEY CATS, 2025 SPLIT HAPPENS; 8 "
               f"bowling icon plates), and onto a sloped birch lane in the walnut tray where it hits 10 cross-lap "
               f"birch pins. Birch crest engraved STRIKE FORCE / BOWLING LEAGUE. {sum(p.qty for p in parts)} pieces.")
    n_pins = len(brass)
    return Product(
        SLUG, "Bowling Ball-Run Perpetual Trophy", PRICE, "award", summary, parts,
        components=comps, camera="front_3q", priority=1,
        hardware=[
            "2 x 3/4\" (19 mm) solid hardwood ball, walnut or natural birch (1 spare) - craft-supply catalog item",
            f"{n_pins // 2} x brass escutcheon pin #18 x 1/2\" (1.2 mm shank): 2 per track guard, through the "
            "acrylic into the 1.0 mm pilot holes of the rail stack",
            f"{n_pins // 2} x brass escutcheon pin #18 x 3/8\": 2 per plate, into the panel's 1.0 mm pilots",
            "Wood glue (Titebond II), about 30 ml: rail stacks, crest plate; medium CA gel 5 g (clear spacers)",
            "6 x 12 mm self-adhesive felt pads (4 under the tray, 1 under each rear brace foot)",
            "RECURRING ADD-ON: one engraved birch year plate (84 x 44 x 3 mm, file year_plate_<year>) per season",
        ],
        assembly=[
            "Peel the film from all clear acrylic parts (guards, chute spacers, exit post, lane walls). Sort the parts: "
            "tray, panel, track (run_* x9 of each layer, last_run_*, exit_post*), plates, crest, lane, pins.",
            "Tray: stand the two tray_side walls and the tray_front on the tray_bottom and tap the finger joints together "
            "(a little glue in the joints makes it permanent).",
            "Lane: push the 2 lane_stringer bottom tabs into the slots in the tray floor (angled tabs up, tall end at the "
            "back). Press the lane_floor onto their top tabs, engraved side up, pin spots toward the front. Push the "
            "two clear lane_wall parts into the outer lane slots.",
            "Back panel: lay back_panel_lower and back_panel_upper face down on a flat table, glue the 4 dovetail "
            "keys into their sockets (faces flush), then glue the back_splice_plate across the seam on the back, "
            "centred. Weight it flat for 1 hour.",
            "Turn the back panel face up. Glue each rail stack on its engraved guide outline, layer by "
            "layer: run_back_rail (wood glue), run_spacer and run_spacer_thin (clear, small dots of CA gel), "
            "run_front_rail (CA gel dots). Runs 1, 3, 5, 7, 9 (from the top) "
            "slope down to the right; runs 2, 4, 6, 8 are the same parts flipped over and slope down to the left. "
            "The stop post is always at the high end. Push a pin or toothpick through the two small holes to line "
            "the layers up.",
            "Glue the short last run (last_run_* layers) on the bottom-right guide and the exit post (exit_post, "
            "exit_post, exit_post_thin, exit_post; CA gel dots) on the small guide left of it.",
            "Put a run_guard (acrylic) on the front of every run and the last_run_guard on the last run; fix each with 2 "
            "brass 1/2\" pins through its holes into the rails. Let the glue set 1 hour.",
            "Plates: set each birch plate on one of the 10 rectangle guides beside the turns and tap 2 brass 3/8\" "
            "pins through its end holes into the panel pilots (no glue, so plates can be swapped). Year plates "
            "2024 and 2025 go at the top left and top right; the 8 icon plates fill the rest.",
            "Glue the birch crest_plate on the panel top with an even walnut margin.",
            "Stand the panel in the tray: its 3 bottom tabs drop into the floor slots at the back while its side tabs "
            "slide into the slots of the tall side walls. From behind, push the 2 rear_brace tabs through the panel slots "
            "(foot toward the back, glue optional). Stick the felt pads under the tray and the brace feet.",
            "Pins: slide each pin_half_a (slot at the top) down over a pin_half_b (slot at the bottom) to make a "
            "cross-shaped pin. Stand the 10 pins on the engraved spots, head pin nearest the panel.",
            "Each new season: pull the 2 pins of the next icon plate, pin the new year plate in its place.",
            "Play: set the ball against the top-left stop post and let go. It zig-zags down the 10 runs, drops onto the "
            "lane and rolls into the pins. Re-rack the pins on their spots.",
        ],
        sample_text="STRIKE FORCE / BOWLING LEAGUE; plates 2024 ALLEY CATS, 2025 SPLIT HAPPENS",
        personalization=("Crest: league name (2 lines, about 14 + 18 characters). Year plates: year + champion team "
                         "(up to about 14 characters), 10 slots."),
        process_notes=(
            "FIX 2026-10-29 (audit 1 #29: track read as stair brackets; icon plates blank; tiny lane; 119 pieces). "
            "Track: the stop posts are now only in the clear acrylic layers (clear 6 + 3 mm chute spacers and the "
            "guard), and the birch rails are plain sloped bands, so every run reads as an angled clear chute with "
            "a light rail instead of a wooden stair bracket. Plates: the 8 blank plates are engraved bowling icon "
            "plates (strike ball with streaks, pin fan, pin burst, pin rack: own geometry, no font glyphs), and "
            "the plates pin straight onto the panel with 2 escutcheon pins each; the 20 holder pieces (U spacer + "
            "window frame) are gone. Pieces 119 -> 99. The hidden glue-guide outlines on the back panel are now small corner dots (about $21 less raster engraving). Maple -> birch (rails, lane, pins, plates, crest). No "
            "oil or stain step. The lane size is unchanged (a bigger lane means a deeper tray; left for a rebuild).\n\n"
            "Vendor split: Pololu cuts and engraves everything in birch and clear acrylic (rails, chute spacers, "
            "guards, exit post, lane, lane walls, pins, plates, crest), its stock materials. Ponoko cuts the solid "
            "walnut (back panel halves, splice plate, tray, rear braces, lane stringers), which Pololu does not "
            "stock. Hardware drop-ships. The add-on year plates are a Pololu birch offcut job.\n\n"
            "Loses money at estimated rates; needs a real Ponoko/Pololu quote before repricing (50% would need $989). "
            "PRICE (costing.py rates, batch 10, Ponoko assumed equal to the Pololu rates, $10 hardware/box): old "
            "build about $572 at $179 (margin -219 %). New build about $463 per kit + card fee (cutting is ~60 % of it: 99 pieces, 6.4 mm walnut). 50 % margin would need $989 (about 5.5x); the price stays $179. "
            "FLAG for Andrew: far above the $179 guess; the walnut back panel + tray alone are about $150 of "
            "6.4 mm cutting and engraving at the unverified rates. Get a real Ponoko + Pololu quote; a smaller retail SKU "
            "(fewer runs, birch panel) is the obvious next step.\n\n"
            "Every part fits Pololu's 305 x 508 mm (12 x 20 in) sheet: the back panel "
            "(392.8 x 596.4 mm overall) is cut as a lower and an upper half, about 393 x 302 mm each, joined by 4 "
            "glued dovetail keys and lapped from behind by a 300 x 80 mm walnut 3.2 splice plate (the rail stacks, "
            "a stop post and a plate holder glued across the seam stiffen it further). Ball-run geometry: rails 9.0 mm apart (ball rides on the 2 inner birch "
            "corners), clear chute walls each side, 7 deg slope, 26 mm gap to each stop post, "
            "28 mm drop, 4.5 mm head-room under the run above. Uses a 3/4\" ball; a 5/8\" or 1\" ball will NOT work.\n\n"
            "RECURRING ADD-ON (sell one every season): the year plates are separate small files (year_plate_2024, "
            "year_plate_2025; 84 x 44 mm birch 3 mm, 2 pin holes); each new one replaces an icon plate. Next season's plate: "
            "`python kit_bowling_run.py <year> \"<TEAM NAME>\"` in 08_Tools/keepsake_gen writes "
            "addon_year_plates/bowling-run__year_plate_<year>.svg/.dxf in this folder. Suggested add-on price about "
            "$12-15 per plate, shipped flat in an envelope.\n\n"
            "Test first: run the ball down two glued runs before the first sale to confirm the drops." + FULFILMENT),
    )


# ------------------------------------------------------------------ add-on plate CLI
def write_addon_plate(year, team, out_dir=None):
    from export import write_dxf, write_svg
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    out_dir = out_dir or os.path.join(root, "06_Production_Files", SLUG, "addon_year_plates")
    os.makedirs(out_dir, exist_ok=True)
    shape, eng = year_plate(str(year), team.upper())
    base = os.path.join(out_dir, f"{SLUG}__year_plate_{year}")
    write_dxf(base + ".dxf", shape, eng, None, [])
    write_svg(base + ".svg", shape, eng, None, [], (PLATE_W, PLATE_H),
              title=f"Bowling run add-on year plate {year} {team.upper()} - birch ply 3 mm - qty 1")
    return base


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print('usage: python kit_bowling_run.py <year> "<TEAM NAME>"')
        sys.exit(2)
    print("wrote", write_addon_plate(sys.argv[1], sys.argv[2]) + ".svg/.dxf")
