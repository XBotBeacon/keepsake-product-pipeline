"""Niche kit (2026-12-24, MODEL_QUEUE row 127): team step-challenge route peg board, tier PLAQUE made rich.

Concept: 09_Ideabook/image_queue/out/concept/step-challenge-route-peg-board/ (main held as hold_blender; the last
draft is _rejected_1797988944_main.png): a pale birch board 450 x 300 mm, STEP CHALLENGE engraved along the top,
a snake route of ~40 dash slots in three rows joined by two rounded U-turns, START top-left, FINISH bottom-right,
six colour acrylic team flags numbered 1-6 standing in slots.

What the concept can't do as drawn, and the buildable fix used here:
  * The flags face the viewer, yet stand in slots that run along the route. A flat laser part can't do both. Fix:
    each flag is two flat parts, a birch STEM (horizontal plate: a 6 mm tenon into the slot, a 9 mm shoulder that
    stops on the face, a 3 mm front tenon) and the FLAG face, slotted onto the stem tip so it floats 9 mm in front
    of the board, parallel to it and readable, with its own shadow on the board.
  * Six acrylic colours break the 3-colour rule. Fix: all six flags are cut from ONE white acrylic sheet and UV
    colour printed (Pololu), the numeral left unprinted so it reads white, never engraved on coloured acrylic.
  * A 3 mm slot can't hold a wall-hung flag. Fix: the board is two laminated birch layers with matching slots, so
    every stem sits in 6 mm of laminated stock (ART rule 12).
  * Rich-plaque bar (focal 3D element, mirror accent, >= 4 layers): a gold mirror trophy stands on a stepped walnut
    podium and arch at the finish (back, face, arch, podium + trophy = 4 layers), replacing the plain FINISH corner.
  * Typography: the concept's rounded bold sans becomes Fraunces Medium (brand serif, niche brief rule 4).

World: board back on y = 0 (the wall), front toward -Y, x from 0 (left edge), z from 0 (bottom edge), mm.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
from builders import T, upright  # noqa: E402
from model import SLOT_CLEARANCE, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "step-challenge-route-peg-board"
FONT = "display_medium9"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Fraunces-Medium-Opsz9.ttf"))

MB, MW, MG, MA = "birch_3", "walnut_3", "acrylic_gold_3", "acrylic_white_3"
TB, TW, TG, TA = T(MB), T(MW), T(MG), T(MA)

# ------------------------------------------------------------------ board + route (board coords, mm)
W, H, R_CORNER = 440.0, 290.0, 10.0
TITLE, TITLE_CAP, TITLE_Y = "STEP CHALLENGE", 13.5, 244.0
SMALL_CAP = 9.5
LINE2_X, LINE2_Y, LINE2_W = 180.0, 28.0, 200.0   # optional season line: bottom-left, under row 3
ROW_Y = (198.0, 135.0, 72.0)              # rows 1-3 (route centre line)
X_R, X_L = 364.0, 78.0                    # U-turn centres (right joins rows 1-2, left joins rows 2-3)
X_START, X_END = 112.0, 310.0             # first slot centre on row 1, last slot centre on row 3
N_SLOTS = 38
SLOT_L, SLOT_W = 9.0, TB + SLOT_CLEARANCE          # dash slot, long axis along the route

# stems / flags
STEM_SHOULDER, STEM_TENON = 14.0, SLOT_L - 0.1      # shoulder stops on the face; tenon fills the 10 mm slot
STANDOFF = 9.0                                      # flag face floats this far in front of the board face
FLAG_TENON = 8.0                                    # front tenon through the flag's slot
TEAM = [("red", (0.70, 0.04, 0.04)), ("orange", (0.90, 0.33, 0.02)), ("yellow", (0.93, 0.70, 0.05)),
        ("green", (0.05, 0.45, 0.16)), ("blue", (0.04, 0.20, 0.62)), ("purple", (0.38, 0.10, 0.55))]
FLAG_AT = (3, 9, 17, 22, 29, 34)                   # slot index each team flag sits on in the 3D model
NUM_CAP = 10.0

# finish focal: walnut arch + birch podium + gold mirror trophy
ARCH_W, ARCH_H, ARCH_X, ARCH_Y = 72.0, 84.0, 330.0, 44.0
POD_W, POD_H = 60.0, 16.0
CUP_H = 56.0

PRICE = 149
HW_COST = 0.80      # ESTIMATE: 2 pan-head #8 screws + 2 wall anchors 0.40, glue sachet 0.40
BOX = 4.20          # ESTIMATE: flat kraft mailer 480 x 330 x 40 with card insert + printed card
EXTRAS = (round(HW_COST + BOX, 2), "2 screws + anchors, glue sachet, flat mailer 480x330 + card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)

DENY = re.compile(r"\b(UNIVERSITY|COLLEGE|STATE|INSTITUTE|ACADEMY|SCHOOL|U OF|INC|LLC|LTD|CORP|CORPORATION|"
                  r"COMPANY|CO|GROUP|BANK|HOSPITAL|HEALTH|FITBIT|STRAVA|GARMIN|APPLE|NIKE)\b")


# ------------------------------------------------------------------ route
def route_line():
    """Centre line START -> FINISH: row 1 right, U-turn down, row 2 left, U-turn down, row 3 right."""
    pts = [(X_START, ROW_Y[0]), (X_R, ROW_Y[0])]
    r1 = (ROW_Y[0] - ROW_Y[1]) / 2
    c1 = ROW_Y[0] - r1
    pts += [(X_R + r1 * math.sin(a), c1 + r1 * math.cos(a)) for a in [math.pi * k / 24 for k in range(1, 24)]]
    pts += [(X_R, ROW_Y[1]), (X_L, ROW_Y[1])]
    r2 = (ROW_Y[1] - ROW_Y[2]) / 2
    c2 = ROW_Y[1] - r2
    pts += [(X_L - r2 * math.sin(a), c2 + r2 * math.cos(a)) for a in [math.pi * k / 24 for k in range(1, 24)]]
    pts += [(X_L, ROW_Y[2]), (X_END, ROW_Y[2])]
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


def keyholes():
    out = []
    for x in (105.0, 335.0):
        y = 256.0
        out.append(unary_union([G.circle(x, y, 4.6, 32), G.rrect(4.4, 11.0, 2.2, x - 2.2, y)]))
    return unary_union(out)


# ------------------------------------------------------------------ lettering (engraved birch face)
def face_text():
    t = G.text(TITLE, FONT, TITLE_CAP, W / 2, TITLE_Y, "center", tracking=1.0)
    x0 = X_START - SLOT_L / 2 - 8.0
    start = G.text("START", FONT, SMALL_CAP, x0, ROW_Y[0] - SMALL_CAP / 2, "right", tracking=0.3)
    fin = G.text("FINISH", FONT, SMALL_CAP, ARCH_X + ARCH_W / 2, ARCH_Y - 16.0, "center", tracking=0.4)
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


def podium_shape():
    """Three-step winners' podium silhouette (2nd | 1st | 3rd), lower-left at (0, 0)."""
    w3 = POD_W / 3
    g = unary_union([G.rrect(w3 + 0.6, POD_H * 0.66, 1.0, 0, 0), G.rrect(w3 + 0.6, POD_H, 1.0, w3 - 0.3, 0),
                     G.rrect(w3, POD_H * 0.36, 1.0, 2 * w3, 0)])
    return g.buffer(0.4).buffer(-0.4)


def cup_shape(h=CUP_H):
    """Trophy cup, bottom centre at (0, 0): base, stem, knot, bowl, two loop handles."""
    s = h / 52.0
    base = G.rrect(26 * s, 5 * s, 1.0 * s, -13 * s, 0)
    plinth = G.rrect(18 * s, 4 * s, 0.8 * s, -9 * s, 4.5 * s)
    stem = Polygon([(-2.6 * s, 8 * s), (2.6 * s, 8 * s), (2.0 * s, 17 * s), (-2.0 * s, 17 * s)])
    knot = G.ellipse(0, 18 * s, 5.0 * s, 2.4 * s)
    bowl_pts = [(-15 * s, 50 * s)] + [(-15 * s * math.cos(a), 50 * s - 30 * s * math.sin(a))
                                       for a in [math.pi / 2 * k / 20 for k in range(21)]]
    bowl_l = Polygon([(0, 50 * s)] + bowl_pts[1:] + [(0, 20 * s)])
    bowl = unary_union([bowl_l, affinity.scale(bowl_l, -1, 1, origin=(0, 0))]).buffer(0)
    rim = G.rrect(33 * s, 3.2 * s, 1.0 * s, -16.5 * s, 48.8 * s)
    handles = []
    for sx in (-1, 1):
        ring = G.ring(G.ellipse(sx * 16.5 * s, 38 * s, 7.5 * s, 8.5 * s), G.ellipse(sx * 16.5 * s, 38 * s, 4.6 * s, 5.4 * s))
        handles.append(ring.difference(G.rect(14 * s, 30 * s, -7 * s if sx > 0 else -7 * s, 22 * s)))
    cup = unary_union([base, plinth, stem, knot, bowl, rim] + handles).buffer(0.3).buffer(-0.3)
    return cup


# ------------------------------------------------------------------ team flag + stem
def flag_outline():
    """Flag face, slot centre at (0, 0): a base block with the stem slot, a pole, a square flag to the right."""
    base = G.rrect(16.0, 10.0, 1.6, -8.0, -5.0)
    pole = G.rrect(4.6, 30.0, 1.2, -7.6, 3.0)
    flag = G.rrect(23.0, 18.0, 2.0, -3.4, 14.5)
    g = unary_union([base, pole, flag]).buffer(0.8).buffer(-0.8)
    hole = G.rrect(FLAG_TENON + SLOT_CLEARANCE, TB + SLOT_CLEARANCE, 0.4, -(FLAG_TENON + SLOT_CLEARANCE) / 2,
                   -(TB + SLOT_CLEARANCE) / 2)
    return g.difference(hole)


def flag_numeral(n):
    g = G.text(str(n), FONT, NUM_CAP, 8.1, 23.5 - NUM_CAP / 2, "center")
    return g


def flag_print(n):
    """UV-print area: the whole flag face except the numeral (left white) and a 0.6 mm unprinted edge."""
    return flag_outline().buffer(-0.6).difference(flag_numeral(n).buffer(0.35))


def stem_shape():
    """Stem, flat: u along the slot (centred), v from the front tip (0) to the back of the board (FLAG+STANDOFF+6)."""
    v_flag, v_off = TA, TA + STANDOFF
    v_end = v_off + 2 * TB
    front = G.rect(FLAG_TENON, v_flag + 0.4, -FLAG_TENON / 2, 0)
    shoulder = G.rrect(STEM_SHOULDER, STANDOFF, 1.0, -STEM_SHOULDER / 2, v_flag)
    tenon = G.rrect(STEM_TENON, 2 * TB, 0.5, -STEM_TENON / 2, v_off - 0.2)
    g = unary_union([front, shoulder, tenon]).buffer(0)
    return affinity.translate(g, STEM_SHOULDER / 2, 0), v_end


# ------------------------------------------------------------------ assembly
def build(line2=""):
    line2 = check_line2(line2)
    face_eng = unary_union([face_text()] + ([G.text(line2, FONT, SMALL_CAP, LINE2_X, LINE2_Y, "center",
                                                     tracking=0.6, max_w=LINE2_W)] if line2 else []))
    board = G.rrect(W, H, R_CORNER)
    sl = slots()
    y_face = -TB                           # back of the face layer
    y_front = -2 * TB                      # front face of the board
    parts = [
        Part("back", MB, board.difference(sl).difference(keyholes()), poses=[upright(0, 0.0, 0)],
             note="Birch 3 back layer: same 38 route slots as the face (so every stem sits in 6 mm of ply) + 2 "
                  "keyholes for the wall screws. Glue face to back with the slots aligned (use 3 stems as pins)."),
        Part("face", MB, board.difference(sl), engrave=face_eng, poses=[upright(0, y_face, 0)],
             note="Birch 3 face: 38 route slots, STEP CHALLENGE / START / FINISH engraved solid (dark)."),
        Part("finish_arch", MW, arch_shape(), poses=[upright(ARCH_X, y_front, ARCH_Y)],
             note="Walnut 3.2 arch behind the trophy. Glue to the face over the FINISH line."),
    ]
    pod_x = ARCH_X + (ARCH_W - POD_W) / 2
    pod_y = ARCH_Y + 9.0
    parts.append(Part("podium", MB, podium_shape(), poses=[upright(pod_x, y_front - TW, pod_y)],
                      note="Birch 3 winners' podium (pale on the walnut arch), glued on the arch."))
    cup = cup_shape()
    cb = cup.bounds
    parts.append(Part("trophy", MG, affinity.translate(cup, -cb[0], -cb[1]),
                      poses=[upright(ARCH_X + ARCH_W / 2 + cb[0], y_front - TW, pod_y + POD_H)],
                      note="Gold mirror acrylic trophy (the one light-catching accent). Glue on the arch, "
                           "standing on the podium's tall middle step."))
    # stems + flags at their default slots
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
    # stem shape is drawn with v = 0 at the flag tip: flip so v runs from the board back (y=0) forward
    st_w = affinity.scale(st, 1, -1, origin=(0, 0))
    st_w = affinity.translate(st_w, 0, v_end)
    parts.append(Part("stem", MB, st_w, poses=stem_poses,
                      note="Birch 3 flag stem x6: back tenon into a route slot (6 mm), shoulder stops on the face, "
                           "front tenon carries the flag 9 mm off the board."))
    parts += flags
    return parts


def route_check():
    sp = slot_points()
    gaps = [math.hypot(sp[i + 1][0] - sp[i][0], sp[i + 1][1] - sp[i][1]) for i in range(len(sp) - 1)]
    return min(gaps), max(gaps)


NOTES = """Niche list: workplace step challenges, team route peg board for the break room (typical price $119 single, $339 3-pack; estimates). MODEL_QUEUE row 127. Tier: PLAQUE / SHADOWBOX made rich.

**Design.** Two laminated birch layers (450 x 300 mm, 6 mm) carry a snake route of {n} dash slots from START to FINISH (three rows, two rounded U-turns, pitch {p:.1f} mm). Six team flags (UV-printed white acrylic, numerals 1-6 left white) float 9 mm in front of the board on birch stems that plug into the slots, so each flag casts its own shadow and teams move their flag along the route each week. The finish is the focal 3D element: a walnut arch, a birch winners' podium and a gold mirror trophy (4 layers deep). STEP CHALLENGE / START / FINISH are engraved in Fraunces Medium. Optional season / goal line along the bottom edge under row 3 (generic text only: an employer, school or brand name goes to NEEDS_REVIEW).

**Changes from the concept (kit wins where the drawing can't be built).** Flags that face the viewer from a slot along the route are impossible as one flat part: here a stem + flag pair. Six acrylic colours exceed the 3-colour rule: one UV-printed white acrylic sheet instead (edges read white, not translucent). Slots are cut through both layers so every stem has 6 mm of grip (ART rule 12). The rounded bold sans becomes the brand serif. The plain FINISH corner becomes the walnut + gold trophy focal (rich-plaque bar). Hung flat on the wall on two keyholes (niche spec), not leaning on a desk.

**Vendor split.** Pololu: birch back, face and stems, white acrylic flags + UV print (one Pololu order). Ponoko: walnut arch and the gold mirror trophy (small, 1 sheet each). costing.py routes walnut and gold mirror at its Pololu-route rates (ESTIMATE); a Ponoko-only small order adds a vendor minimum that a batch of 10 absorbs.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> `personalize.py --csv` (optional season line) -> files | Store automation | Only the face layer changes per order; line2 deny-list sends company / school / brand names to NEEDS_REVIEW |
| Cut + engrave back, face, stems; cut + UV print the 6 flags; pack flat | Fabricator (Pololu) | Comes off the laser finished; no stain, no paint. UV layout is fixed (same 6 flags every order) |
| Cut walnut arch and gold mirror trophy | Fabricator (Ponoko), shipped to Pololu or packed by Pololu's kitting | Or drop-ship to the customer in the same box if Pololu won't kit |
| Screws, anchors, glue sachet | Hardware supplier, drop-shipped to the fabricator | Stock catalog items |
| Glue face to back (stems as alignment pins), glue arch, podium, trophy; hang on 2 screws | Customer (~15 min + 1 h glue) | Paper drilling template printed on the box insert |
| Andrew | none | |
"""


@product
def step_challenge_route_peg_board():
    parts = build()
    lo, hi = route_check()
    prod = Product(
        SLUG, "Step Challenge Route Peg Board", PRICE, "corporate",
        f"Team step-challenge route board, {W:.0f} x {H:.0f} mm ({W / 25.4:.1f} x {H / 25.4:.1f} in), about 28 mm "
        f"deep at the flags: two-layer birch board with a {N_SLOTS}-slot snake route from START to FINISH, six "
        "numbered UV-printed team flags on plug-in stems that move along the route, and a walnut arch and birch podium with a gold "
        "mirror trophy at the finish. Hangs flat on the wall on two keyholes.",
        parts, camera="front_3q", stand="wall", priority=1,
        hardware=["2 pan-head #8 x 1-1/4 in screws + 2 wall anchors (keyholes)",
                  "Wood glue sachet (~3 ml)"],
        assembly=[
            "Lay the back layer face down on the table, keyholes at the top. Spread a thin coat of glue on it, away "
            "from the slots and keyholes.",
            "Lay the face layer on top (engraving up). Push three stems through matching slots at the left, middle "
            "and right so the two layers line up, weigh it down with books for 1 hour, then pull the stems out.",
            "Glue the walnut arch on the face over the word FINISH (its bottom edge sits 6 mm above the word), the "
            "podium on the arch with its bottom edge 9 mm up, and the gold trophy standing on the tall middle step.",
            "Slide each flag onto the front tenon of a stem (number facing you), then plug the stem into the START "
            "slot.",
            "Hang it: mark the two keyhole centres from the printed template (230 mm apart), drive the screws into "
            "the anchors leaving 4 mm proud, and hook the board on.",
            "Each week, move every team's flag one slot per goal step (e.g. one slot = 25,000 team steps).",
        ],
        sample_text="STEP CHALLENGE / START / FINISH / flags 1-6",
        personalization="Optional season / goal line under the title (up to 22 characters, generic text only).",
    )
    prod.process_notes = NOTES.format(n=N_SLOTS, p=(lo + hi) / 2) + "\n" + TOUCH
    return prod


if __name__ == "__main__":
    print(route_check())
