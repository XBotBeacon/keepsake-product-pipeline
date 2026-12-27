"""Price-policy-B kit (2026-12-24): step-challenge-route-peg-board-b, the simplified $179 version of the held kit
step-challenge-route-peg-board (MODEL_QUEUE row 127; the held kit and its module are untouched).

B brief: 09_Ideabook/reshoot_b/RESHOOT_B_step-challenge-route-peg-board.md
  * 380 x 250 mm (held 440 x 290), ONE birch 3 back (held: back + engraved face) carrying STEP CHALLENGE / START /
    FINISH engraved, 36 route slots (B brief keyholes replaced by adhesive hanging strips: they would show on a single-layer face).
  * The route is a RAISED WALNUT 3.2 RIBBON (three rows + two rounded U-turns) glued on the back, replacing the
    held birch face layer. Slots are cut through ribbon + back, so every stem sits in 6.2 mm of laminated stock
    (ART rule 12).
  * Six UV-printed white acrylic team flags on birch stems (numerals left white), floating in front of the ribbon.
  * Finish focal: walnut arch, stepped birch podium, gold mirror trophy (slightly smaller than the held kit).
  * Not included: the overseer's walnut back-edge frame (~$30 of cut at these rates).

Generator code is copied/adapted from kit_step_challenge_route_peg_board.py (read only, not imported, so this kit
never registers the held product).

World: board back on y = 0 (the wall), front toward -Y, x from 0 (left edge), z from 0 (bottom edge), mm.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "step-challenge-route-peg-board-b"
ROOT = os.path.normcase(os.path.abspath(r"C:\Users\you\OneDrive\Desktop\Keepsake Brand"))
# Concept type is a heavy bold sans in caps (ART rule 14: the concept's font class beats the Fraunces default).
# Bundled OFL Outfit Bold; no thickening.
FONT = "outfit_bold"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Outfit-Bold.ttf"))

MB, MW, MG, MA = "birch_3", "walnut_3", "acrylic_gold_3", "acrylic_white_3"
TB, TW, TG, TA = T(MB), T(MW), T(MG), T(MA)

# ------------------------------------------------------------------ board + route (board coords, mm)
W, H, R_CORNER = 380.0, 250.0, 9.0
TITLE, TITLE_CAP, TITLE_Y = "STEP CHALLENGE", 17.0, 212.0   # ~62% of the board width
SMALL_CAP = 9.5
LINE2_X, LINE2_Y, LINE2_W = 150.0, 22.0, 190.0   # optional season line: bottom-left, under row 3
ROW_Y = (166.0, 114.0, 62.0)             # rows 1-3 (route centre line); U-turn radius 26
X_R, X_L = 318.0, 62.0                   # U-turn centres (right joins rows 1-2, left joins rows 2-3)
X_START, X_END = 96.0, 262.0             # first slot centre on row 1, last slot centre on row 3
N_SLOTS = 36
SLOT_L, SLOT_W = 7.0, TB + SLOT_CLEARANCE          # dash slot, long axis along the route
RIB_W = 16.0                             # walnut ribbon width
RIB_TAIL = 7.0                           # ribbon runs this far past the first / last slot centre (+ round cap)

# stems / flags
STEM_SHOULDER, STEM_TENON = 17.0, SLOT_L - 0.1   # shoulder wider than the flag foot: visible
GRIP = TB + TW                           # back + ribbon = 6.2 mm of laminated stock round every stem
STANDOFF = 11.0                          # flag back floats this far in front of the ribbon face
FLAG_TENON = 8.0
TIP = 1.0                                # stem tip proud of the flag face (reads as a peg)
TEAM = [("red", (0.70, 0.04, 0.04)), ("orange", (0.90, 0.33, 0.02)), ("yellow", (0.93, 0.70, 0.05)),
        ("green", (0.05, 0.45, 0.16)), ("blue", (0.04, 0.20, 0.62)), ("purple", (0.38, 0.10, 0.55))]
FLAG_AT = (3, 9, 15, 21, 26, 32)         # slot index each team flag sits on in the 3D model (straight runs)
NUM_CAP = 10.0

# finish focal: walnut arch + birch podium + gold mirror trophy (held 72 x 84 / 60 / 56 -> slightly smaller)
ARCH_W, ARCH_H, ARCH_X, ARCH_Y = 60.0, 66.0, 288.0, 34.0
POD_W, POD_H = 50.0, 16.0
CUP_H = 42.0

PRICE = 179
HW_COST = 1.90      # ESTIMATE: 2 pairs medium picture-hanging adhesive strips (bulk) 1.50, glue sachet 0.40
BOX = 4.20          # ESTIMATE: flat kraft mailer 420 x 290 x 40 with card insert + printed card
EXTRAS = (round(HW_COST + BOX, 2), "2 pairs picture-hanging strips, glue sachet, flat mailer 420x290 + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

DENY = re.compile(r"\b(UNIVERSITY|COLLEGE|STATE|INSTITUTE|ACADEMY|SCHOOL|U OF|INC|LLC|LTD|CORP|CORPORATION|"
                  r"COMPANY|CO|GROUP|BANK|HOSPITAL|HEALTH|FITBIT|STRAVA|GARMIN|APPLE|NIKE)\b")


# ------------------------------------------------------------------ route
def route_line(tail=0.0):
    """Centre line START -> FINISH: row 1 right, U-turn down, row 2 left, U-turn down, row 3 right."""
    pts = [(X_START - tail, ROW_Y[0]), (X_R, ROW_Y[0])]
    r1 = (ROW_Y[0] - ROW_Y[1]) / 2
    c1 = ROW_Y[0] - r1
    pts += [(X_R + r1 * math.sin(a), c1 + r1 * math.cos(a)) for a in [math.pi * k / 32 for k in range(1, 32)]]
    pts += [(X_R, ROW_Y[1]), (X_L, ROW_Y[1])]
    r2 = (ROW_Y[1] - ROW_Y[2]) / 2
    c2 = ROW_Y[1] - r2
    pts += [(X_L - r2 * math.sin(a), c2 + r2 * math.cos(a)) for a in [math.pi * k / 32 for k in range(1, 32)]]
    pts += [(X_L, ROW_Y[2]), (X_END + tail, ROW_Y[2])]
    return LineString(pts)


def slot_points():
    """[(x, y, angle_deg)] of every slot centre, evenly spaced along the route, angle = tangent."""
    ln = route_line()
    L = ln.length
    out = []
    for i in range(N_SLOTS):
        s = L * i / (N_SLOTS - 1)
        p = ln.interpolate(s)
        a, b = ln.interpolate(max(0.0, s - 0.5)), ln.interpolate(min(L, s + 0.5))
        ang = math.degrees(math.atan2(b.y - a.y, b.x - a.x))
        out.append((p.x, p.y, ang))
    return out


def slots():
    out = []
    for x, y, a in slot_points():
        s = G.rrect(SLOT_L, SLOT_W, 0.6, x - SLOT_L / 2, y - SLOT_W / 2)
        out.append(affinity.rotate(s, a, origin=(x, y)))
    return unary_union(out)


def ribbon_shape():
    """Walnut route ribbon: the route centre line buffered to RIB_W with round ends, slots cut through."""
    rib = route_line(RIB_TAIL).buffer(RIB_W / 2, quad_segs=24)
    return rib.difference(slots())


# ------------------------------------------------------------------ lettering (engraved birch back)
def face_text():
    t = G.text(TITLE, FONT, TITLE_CAP, W / 2, TITLE_Y, "center", tracking=2.1)
    x0 = X_START - RIB_TAIL - RIB_W / 2 - 6.0
    start = G.text("START", FONT, SMALL_CAP, x0, ROW_Y[0] - SMALL_CAP / 2, "right", tracking=0.3)
    fin = G.text("FINISH", FONT, SMALL_CAP, ARCH_X + ARCH_W / 2, ARCH_Y - 15.0, "center", tracking=0.4)
    return unary_union([t, start, fin])


def check_line2(line2):
    s = (line2 or "").strip().upper()
    if not s:
        return ""
    if len(s) > 22:
        raise ValueError("line2: at most 22 characters")
    if not re.fullmatch(r"[A-Z0-9 ,.&'\-/]+", s):
        raise ValueError("line2: letters, digits and , . & ' - / only")
    if DENY.search(s):
        raise ValueError("line2 looks like an institution / employer / brand name: NEEDS_REVIEW")
    return s


# ------------------------------------------------------------------ focal: arch, podium, trophy
def arch_shape():
    return G.arch_top(ARCH_W, ARCH_H, 0, 0, rise=ARCH_W / 2)


POD_STEPS = (0.55, 1.0, 0.30)            # 2nd | 1st | 3rd heights as a fraction of POD_H


def podium_layers():
    """Three stacked birch layers, lower-left at (0, 0), back to front: the full 2-1-3 silhouette, then the
    2nd + 1st steps, then the 1st step alone. Each step is its own layer, so it stands proud of the one behind
    and casts its own shadow."""
    w3 = POD_W / 3
    h2, h1, h3 = (POD_H * k for k in POD_STEPS)
    second = G.rrect(w3 + 0.6, h2, 1.2, 0, 0)
    first = G.rrect(w3 + 0.6, h1, 1.2, w3 - 0.3, 0)
    third = G.rrect(w3, h3, 1.2, 2 * w3, 0)
    clean = lambda g: g.buffer(0.4).buffer(-0.4)  # noqa: E731
    return [clean(unary_union([second, first, third])), clean(unary_union([second, first])), clean(first)]


def cup_shape(h=CUP_H):
    """Trophy cup, bottom centre at (0, 0): base, stem, knot, bowl, two loop handles (2 mm+ webs at 44 mm)."""
    s = h / 52.0
    base = G.rrect(26 * s, 5 * s, 1.0 * s, -13 * s, 0)
    plinth = G.rrect(18 * s, 4 * s, 0.8 * s, -9 * s, 4.5 * s)
    stem = Polygon([(-2.8 * s, 8 * s), (2.8 * s, 8 * s), (2.2 * s, 17 * s), (-2.2 * s, 17 * s)])
    knot = G.ellipse(0, 18 * s, 5.0 * s, 2.4 * s)
    bowl_pts = [(-15 * s, 50 * s)] + [(-15 * s * math.cos(a), 50 * s - 30 * s * math.sin(a))
                                       for a in [math.pi / 2 * k / 20 for k in range(21)]]
    bowl_l = Polygon([(0, 50 * s)] + bowl_pts[1:] + [(0, 20 * s)])
    bowl = unary_union([bowl_l, affinity.scale(bowl_l, -1, 1, origin=(0, 0))]).buffer(0)
    rim = G.rrect(33 * s, 3.2 * s, 1.0 * s, -16.5 * s, 48.8 * s)
    handles = []
    for sx in (-1, 1):
        ring = G.ring(G.ellipse(sx * 16.5 * s, 38 * s, 7.8 * s, 8.8 * s),
                      G.ellipse(sx * 16.5 * s, 38 * s, 4.6 * s, 5.4 * s))
        handles.append(ring.difference(G.rect(14 * s, 30 * s, -7 * s, 22 * s)))
    return unary_union([base, plinth, stem, knot, bowl, rim] + handles).buffer(0.3).buffer(-0.3)


# ------------------------------------------------------------------ team flag + stem
def flag_outline():
    """Flag face, slot centre at (0, 0): a base block with the stem slot, a pole, a square flag to the right."""
    # no window: the foot has an open notch in its bottom edge that sits down over the stem's front tenon, so
    # the flag rests on the stem and the birch tenon end fills the notch flush (plainly plugged in)
    nb = -(TB + SLOT_CLEARANCE) / 2
    base = G.rrect(13.0, 6.2, 1.4, -6.5, nb)          # small foot cap: 2.4 mm lips either side of the notch
    pole = G.rrect(4.6, 32.0, 1.2, -2.3, nb + 4.0)     # pole centred over the slot, as in the concept
    flag = G.rrect(23.0, 18.0, 2.0, -2.3, nb + 19.5)
    g = unary_union([base, pole, flag]).buffer(0.8).buffer(-0.8)
    notch = G.rect(FLAG_TENON + SLOT_CLEARANCE, TB + SLOT_CLEARANCE + 1.0, -(FLAG_TENON + SLOT_CLEARANCE) / 2,
                   nb - 1.0)
    return g.difference(notch)


def flag_numeral(n):
    return G.text(str(n), FONT, NUM_CAP, 9.6, -(TB + SLOT_CLEARANCE) / 2 + 28.5 - NUM_CAP / 2, "center")


def flag_print(n):
    """UV-print area: the whole flag face except the numeral (left white) and a 0.6 mm unprinted edge."""
    return flag_outline().buffer(-0.6).difference(flag_numeral(n).buffer(0.35))


def stem_shape():
    """Stem, flat: u along the slot (centred), v from the front tip (0) to the back of the board."""
    v_flag, v_off = TA + TIP, TA + TIP + STANDOFF        # the tip stands TIP proud of the flag face
    v_end = v_off + GRIP
    front = G.rrect(FLAG_TENON, v_flag + 0.4, 0.6, -FLAG_TENON / 2, 0)
    shoulder = G.rrect(STEM_SHOULDER, STANDOFF, 1.0, -STEM_SHOULDER / 2, v_flag)
    tenon = G.rrect(STEM_TENON, GRIP, 0.5, -STEM_TENON / 2, v_off - 0.2)
    g = unary_union([front, shoulder, tenon]).buffer(0)
    return affinity.translate(g, STEM_SHOULDER / 2, 0), v_end


# ------------------------------------------------------------------ assembly
def build(line2=""):
    line2 = check_line2(line2)
    eng = unary_union([face_text()] + ([G.text(line2, FONT, SMALL_CAP, LINE2_X, LINE2_Y, "center",
                                                tracking=0.6, max_w=LINE2_W)] if line2 else []))
    board = G.rrect(W, H, R_CORNER)
    y_rib = -TB                              # back face of the ribbon (= front face of the board)
    y_front = -TB - TW                       # front face of the ribbon
    rib = ribbon_shape()
    parts = [
        Part("back", MB, board.difference(slots()), engrave=eng, poses=[upright(0, 0.0, 0)],
             note="Birch 3 board: 36 route slots, STEP CHALLENGE / START / FINISH engraved solid (dark)."),
        Part("route_ribbon", MW, rib, poses=[upright(0, y_rib, 0)],
             note="Walnut 3.2 raised route ribbon (3 rows + 2 U-turns), 36 slots matching the board. Glue on the "
                  "board with the slots aligned (use 3 stems as pins): every stem then sits in 6.2 mm of stock."),
        Part("finish_arch", MW, arch_shape(), poses=[upright(ARCH_X, y_rib, ARCH_Y)],
             note="Walnut 3.2 arch behind the trophy, glued on the board above the word FINISH."),
    ]
    pod_x = ARCH_X + (ARCH_W - POD_W) / 2
    pod_y = ARCH_Y + 5.0
    for k, (lay, what) in enumerate(zip(podium_layers(), ("2nd + 1st + 3rd", "2nd + 1st", "1st"))):
        parts.append(Part(f"podium_{k + 1}", MB, lay, poses=[upright(pod_x, y_front - k * TB, pod_y)],
                          note=f"Birch 3 podium layer {k + 1} of 3 ({what} steps). Glue layer 1 on the arch, then "
                               "2 and 3 on top, left and bottom edges flush: each step stands 3 mm prouder."))
    cup = cup_shape()
    cb = cup.bounds
    cup0 = affinity.translate(cup, -cb[0], -cb[1])
    # hidden birch spacer behind the cup bowl, so the trophy stands in the middle podium plane (the front
    # 1st-place layer lips 3 mm in front of its base)
    sp_g = max(G.polys(cup0.buffer(-2.5)), key=lambda q: q.area)
    sp_g = sp_g.buffer(0.5).buffer(-0.5)
    cup_x = ARCH_X + ARCH_W / 2 + cb[0]
    parts.append(Part("trophy_spacer", MB, sp_g,
                      poses=[upright(cup_x, y_front, pod_y + POD_H)],
                      note="Birch 3 spacer, hidden behind the trophy bowl: glue on the arch so the trophy sits "
                           "in the middle podium plane."))
    parts.append(Part("trophy", MG, cup0,
                      poses=[upright(cup_x, y_front - TB, pod_y + POD_H)],
                      note="Gold mirror acrylic trophy (the one light-catching accent). Glue on the spacers, "
                           "standing on the podium's 1st-place step."))
    sp = slot_points()
    st, v_end = stem_shape()
    stem_poses, flags = [], []
    for k, (team, _) in enumerate(TEAM):
        x, y, a = sp[FLAG_AT[k]]
        stem_poses.append(Pose((x - STEM_SHOULDER / 2, -v_end, y - TB / 2), (0, 0, 0)))
        flags.append(Part(f"flag_{k + 1}_{team}", MA, flag_outline(), photo=flag_print(k + 1),
                          poses=[upright(x, y_front - STANDOFF, y)],
                          note=f"Team {k + 1} flag, white cast acrylic 3 mm, UV colour printed {team} on the front, "
                               f"numeral {k + 1} left unprinted (white). Slides onto a stem."))
    # the pose maps shape v straight to world y from -v_end: v = 0 (flag tip) lands in the flag plane and the
    # back tenon (v_end - GRIP .. v_end) in the slot. (The held module also flipped v, which put its back tenon
    # at the flag and the shoulder through the board.)
    st_w = st
    parts.append(Part("stem", MB, st_w, poses=stem_poses,
                      note=f"Birch 3 flag stem x6: back tenon into a route slot ({GRIP:.1f} mm grip), shoulder stops "
                           f"on the ribbon, front tenon carries the flag {STANDOFF:.0f} mm off the ribbon."))
    parts += flags
    return parts


def route_check():
    sp = slot_points()
    gaps = [math.hypot(sp[i + 1][0] - sp[i][0], sp[i + 1][1] - sp[i][1]) for i in range(len(sp) - 1)]
    straight = [i for i, (_, _, a) in enumerate(sp) if abs(a) < 0.5 or abs(abs(a) - 180) < 0.5]
    return min(gaps), max(gaps), straight


NOTES = """Niche list: workplace step challenges, team route peg board for the break room (typical price $119 single, $339 3-pack; estimates). Price-policy-B version of the held kit step-challenge-route-peg-board (MODEL_QUEUE row 127); B brief 09_Ideabook/reshoot_b/RESHOOT_B_step-challenge-route-peg-board.md. Price $179 is an ESTIMATE at costing.py rates (quote pending).

**Design.** One birch 3 board (380 x 250 mm) with a raised walnut route ribbon glued on it: three rows joined by two rounded U-turns from START to FINISH, {n} dash slots (pitch {p:.1f} mm) cut through ribbon and board, so every stem sits in 6.2 mm of laminated stock. Six team flags (UV-printed white acrylic, numerals 1-6 left white) float {so:.0f} mm in front of the ribbon on birch stems: the flag's pole sits centred over its slot, its small foot cap drops over the stem's front tenon, and the stem tip stands 1 mm proud so each flag reads as plugged in. Teams move their flag along the route each week. The finish is the focal 3D element: a walnut arch, a 3-layer stepped birch winners' podium (each step its own layer, 3 / 6 / 9 mm proud) and a gold mirror trophy on a hidden birch spacer. STEP CHALLENGE (17 mm caps, ~62% of the board width) / START / FINISH (9.5 mm caps) are engraved in Outfit Bold, the concept's heavy sans (ART rule 14: the concept's font class beats the Fraunces default). Optional season / goal line along the bottom edge (generic text only: an employer, school or brand name goes to NEEDS_REVIEW).

**Changes from the held kit (B brief).** 440 x 290 -> 380 x 250; the engraved birch face layer is replaced by the raised walnut route ribbon (the depth the held review missed); 38 -> 36 slots, 9 -> 7 mm dash slots (cut-length budget for 52% at batch 3); arch and trophy slightly smaller; podium as 3 stacked step layers. Lost: the 6 mm two-layer board edge (the glued ribbon stiffens the 3 mm board; warp is a test-cut item). Keyholes in a single 3 mm board would show on the face and the screw head would need a pocket in the ribbon, so the board hangs on 2 pairs of adhesive picture-hanging strips instead (no holes in an office wall). Not included: the overseer's walnut back-edge frame (~$30 of cut).

**Vendor split.** Pololu: birch board and stems, white acrylic flags + UV print (one Pololu order). Ponoko: walnut ribbon (324 x 120 mm, inside the 295 x 508 walnut limit), walnut arch and the gold mirror trophy. costing.py routes walnut and gold mirror at its Pololu-route rates (ESTIMATE).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> `personalize.py --csv` (optional season line) -> files | Store automation | Only the board's engraving changes per order; line2 deny-list sends company / school / brand names to NEEDS_REVIEW |
| Cut + engrave the board, cut stems; cut + UV print the 6 flags; pack flat | Fabricator (Pololu) | Comes off the laser finished; no stain, no paint. UV layout is fixed (same 6 flags every order) |
| Cut walnut ribbon and arch, gold mirror trophy | Fabricator (Ponoko), shipped to Pololu or packed by Pololu's kitting | Or drop-ship to the customer in the same box if Pololu won't kit |
| Picture-hanging strips, glue sachet | Hardware supplier, drop-shipped to the fabricator | Stock catalog items |
| Glue ribbon to board (stems as alignment pins), glue arch, podium, trophy; hang on 2 strip pairs | Customer (~15 min + 1 h glue) | Hanging steps printed on the box insert |
| Andrew | none | |
"""


@product
def step_challenge_route_peg_board_b():
    parts = build()
    lo, hi, _ = route_check()
    prod = Product(
        SLUG, "Step Challenge Route Board (walnut route)", PRICE, "corporate",
        f"Team step-challenge route board, {W:.0f} x {H:.0f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in), about "
        f"{TB + TW + STANDOFF + TA:.0f} mm deep at the flags: a birch board with a raised walnut route ribbon "
        f"({N_SLOTS} slots, three rows and two U-turns from START to FINISH), six numbered UV-printed team flags on "
        "plug-in stems that move along the route, and a walnut arch and birch podium with a gold mirror trophy at "
        "the finish. Hangs flat on the wall on adhesive picture-hanging strips, or stands on a desk against the wall.",
        parts, camera="front_3q", stand="wall", priority=1,
        hardware=["2 pairs medium picture-hanging adhesive strips (about 1.4 kg rating; the board weighs about 0.3 kg)",
                  "Wood glue sachet (~3 ml)"],
        assembly=[
            "Lay the birch board flat, engraving up. Spread a thin line of glue on the back of the walnut route "
            "ribbon, keeping clear of the slots.",
            "Lay the ribbon on the board, START end at the top left. Push three stems through matching slots at "
            "the start, the middle and the finish so the slots line up, weigh it down with books for 1 hour, then "
            "pull the stems out.",
            "Glue the walnut arch on the board over the word FINISH (its bottom edge sits 5 mm above the word), "
            "the podium on the arch with its bottom edge 5 mm up, and the gold trophy standing on the tall middle "
            "step.",
            "Slide each flag onto the front tenon of a stem (number facing you), then plug the stem into the START "
            "slot.",
            "Hang it: press the two strip pairs on the back of the board near the top corners (clear of the "
            "slots), then press the board on the wall for 30 seconds. Or stand it on a desk against the wall.",
            "Each week, move every team's flag one slot per goal step (e.g. one slot = 25,000 team steps).",
        ],
        sample_text="STEP CHALLENGE / START / FINISH / flags 1-6",
        personalization="Optional season / goal line along the bottom edge (up to 22 characters, generic text only).",
    )
    prod.process_notes = NOTES.format(n=N_SLOTS, p=(lo + hi) / 2, so=STANDOFF) + "\n" + TOUCH
    return prod


if __name__ == "__main__":
    print(route_check())
