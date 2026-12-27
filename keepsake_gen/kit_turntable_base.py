"""Advanced flat-pack kit: motorised turntable display base ("CHAMPION · 2026 · CHAMPION · 2026").

Concept: 09_Ideabook/concepts/round4/21-turntable-base.png (round4/PROMPT.md concept 21).

A round 8 in (203 mm) walnut-and-maple display base, about 2 in tall, that slowly turns any
Keepsake trophy. Sold as an add-on for every trophy. A simple layered acrylic star trophy is
included in this kit's files as the display sample on top.

Build (world Z up, -Y toward the viewer, mm, everything centred on the origin):

  TUB (glued by the customer)       base disc (walnut 6) with a motor window,
                                    2 maple 6 rings + 1 walnut 6 ring (cable notch at the back)
  LID (glued by the customer)       deck (walnut 6) carrying the motor underneath and the
                                    lazy-susan bearing on top, walnut 6 ring around the bearing,
                                    maple 3 top ring engraved with the CHAMPION · 2026 text
                                    (flat top face - a curved edge cannot be laser engraved).
                                    The lid is held to the tub by 4 screws from underneath, so
                                    the motor stays serviceable.
  PLATTER (rotates)                 walnut 3 floor disc with a walnut 3 bearing locator and a
                                    walnut 6 drive hub (D-hole on the motor shaft) glued under it,
                                    walnut 6 top ring with a rectangular well, and a removable
                                    walnut 6 insert. The insert is the "universal" interface:
                                    the star insert has a pocket for the star's foot; a blank
                                    insert is included for any free-standing trophy.
  STAR TROPHY (sample)              clear 6 mm acrylic star with a stem, walnut 3 star and maple
                                    3 star layered on its face, standing in a 2-layer walnut foot
                                    that keys into the insert.

Bought-in: JGY-370 6 V 2 rpm worm gearmotor (runs ~1.7 rpm on USB 5 V), 4 in square
lazy-susan bearing (5/16 in high), USB-A to 5.5x2.1 mm DC cable with inline switch,
5.5x2.1 mm female DC screw-terminal adapter, screws, bumper feet.
"""
import math

from shapely import affinity
from shapely.geometry import box
from shapely.ops import transform, unary_union

import geom as G
from builders import T, flat, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "turntable-base"

tW6, tM6, tW3, tM3, tC6 = T("walnut_6"), T("maple_6"), T("walnut_3"), T("maple_3"), T("acrylic_clear_6")

# ------------------------------------------------------------------ key dimensions
R_OUT = 101.5            # 8 in overall diameter
R_CAV = 80.0             # cavity / bearing-well inner radius of the rings
R_TOPRING_IN = 84.0      # engraved top ring inner radius (platter turns inside it)
R_PLATTER = 82.5         # rotating platter radius (1.5 mm air gap to the top ring)
R_LOCATOR = 77.0         # bearing locator under the platter floor

BEARING_SQ = 101.6       # 4 in square lazy-susan bearing
BEARING_H = 8.0          # 5/16 in (7.9 mm) + 0.1 running clearance
LOCATOR_OPEN = BEARING_SQ + 0.6

HUB_R = 12.0             # drive hub (fits inside the bearing's centre hole)
SHAFT_D, SHAFT_FLAT = 6.0, 5.5   # JGY-370 output: 6 mm D-shaft, 5.5 mm across the flat
SHAFT_LEN = 14.0         # shaft length above the gearbox face

# gearmotor (JGY-370), modelled in its own frame with the output shaft at (0, 0)
GBX_L, GBX_W, GBX_H = 46.0, 32.0, 22.0     # gearbox x (long), y, z (below the deck)
GBX_X0 = -32.0                              # gearbox spans x = -32 .. +14 from the shaft
MOT_R, MOT_L = 12.2, 31.0                   # 370 can motor, axis along -x off the gearbox end
MOT_ZC = -12.5                              # motor axis below the gearbox face

INSERT_W, INSERT_D, INSERT_R = 120.0, 80.0, 10.0   # well in the platter top
INSERT_CLR = 0.25                                  # per side
FINGER_HOLE = (46.0, 0.0, 7.0)                     # x, y, r of the lift hole in the inserts

SCREW_R, SCREW_ANG = 92.0, (45, 135, 225, 315)     # lid screws (from underneath)
CABLE_W = 5.0                                      # cable notch in the top tub ring (back, +Y)

# star trophy
STAR_RO, STAR_RI = 70.0, 31.5
STEM_W = 14.0
FOOT_KEY = (60.0, 20.0, 4.0)       # w, d, r - drops into the insert pocket
FOOT = (84.0, 30.0, 6.0)           # w, d, r - sits on top of the insert
STAR_LIFT = 4.0                    # leg tips above the foot

# ------------------------------------------------------------------ z stack
Z_BASE = 0.0
Z_TUB = [Z_BASE + tW6, Z_BASE + tW6 + tM6, Z_BASE + tW6 + 2 * tM6]    # maple, maple, walnut
Z_DECK = Z_TUB[2] + tW6                       # deck bottom (gearbox face)
Z_DECK_TOP = Z_DECK + tW6
Z_RING_A = Z_DECK_TOP
Z_RING_B = Z_RING_A + tW6                     # engraved top ring
Z_TOP_RING_TOP = Z_RING_B + tM3
Z_FLOOR = Z_DECK_TOP + BEARING_H              # platter floor bottom
Z_PTOP = Z_FLOOR + tW3                        # platter top ring / inserts bottom
Z_PLATTER_TOP = Z_PTOP + tW6
Z_FOOT = Z_PLATTER_TOP
Z_FOOT_TOP = Z_FOOT + tW6
Z_STAR_C = Z_FOOT_TOP + STAR_LIFT + STAR_RO * math.cos(math.radians(36))   # star centre

TEXT_WORDS = ["CHAMPION", "2026", "CHAMPION", "2026"]
TEXT = " · ".join(TEXT_WORDS)
TEXT_ROT = -28.0    # first CHAMPION centred toward the front-left viewing angle (cable stays at the back)                 # "CHAMPION · 2026 · CHAMPION · 2026"


# ------------------------------------------------------------------ helpers
def disc(r, res=192):
    return G.circle(0, 0, r, res)


def annulus(ro, ri, res=192):
    return disc(ro, res).difference(disc(ri, res))


def screw_xy():
    return [(SCREW_R * math.cos(math.radians(a)), SCREW_R * math.sin(math.radians(a))) for a in SCREW_ANG]


def screw_holes(d):
    return unary_union([G.circle(x, y, d / 2, 32) for x, y in screw_xy()])


def arc_text(s, font, cap, r_base, ang_c, tracking=0.0):
    """Text on a flat ring, read from outside: baseline on radius r_base, letter tops pointing to
    the centre, running counter-clockwise, centred on angle ang_c (deg). Each vertex is warped so
    the letters follow the curve."""
    flat_txt = G.text(s, font, cap, 0, 0, "center", tracking).segmentize(0.4)
    a0 = math.radians(ang_c)

    def warp(x, y, z=None):
        import numpy as np
        th = a0 + np.asarray(x) / r_base
        rr = r_base - np.asarray(y)
        return rr * np.cos(th), rr * np.sin(th)
    # local x -> CCW tangent, local y -> inward: at the front (270 deg) x points to +X,
    # y points to +Y (away from the viewer), so the text reads upright from the front.
    return transform(warp, flat_txt).buffer(0)


# ------------------------------------------------------------------ tub
def motor_window():
    """Window in the base disc under the gearbox and motor can (they dip into it)."""
    x0 = GBX_X0 - MOT_L - 3.0
    x1 = GBX_X0 + GBX_L + 3.0
    return G.rrect(x1 - x0, GBX_W + 6.0, 5.0, x0, -(GBX_W + 6.0) / 2)


def tub_parts():
    base = disc(R_OUT).difference(unary_union([motor_window(), screw_holes(10.0)]))
    ring = annulus(R_OUT, R_CAV).difference(screw_holes(4.2))
    notch = G.rect(CABLE_W + SLOT_CLEARANCE, 30.0, -(CABLE_W + SLOT_CLEARANCE) / 2, R_CAV - 5)
    ring_top = ring.difference(notch)
    return [
        Part("base_disc", "walnut_6", base, poses=[flat(0, 0, Z_BASE)],
             note="Bottom of the tub. The 84 x 38 mm window lets the motor sit low; the 10 mm holes "
                  "let the 4 lid screws' heads through to bear on the first ring."),
        Part("tub_ring_maple", "maple_6", ring, poses=[flat(0, 0, Z_TUB[0]), flat(0, 0, Z_TUB[1])],
             note="2 identical maple rings: the wide light band on the side."),
        Part("tub_ring_walnut", "walnut_6", ring_top, poses=[flat(0, 0, Z_TUB[2])],
             note="Top ring of the tub; the 5 mm notch at the back is the USB cable exit."),
    ]


# ------------------------------------------------------------------ lid
def deck_shape():
    shaft_hole = G.circle(0, 0, 6.0, 48)                       # 12 mm: shaft + gearbox boss
    slots = unary_union([G.rrect(16.0, 3.4, 1.7, -24.0, y - 1.7) for y in (-11.0, 11.0)])
    return disc(R_OUT).difference(unary_union([shaft_hole, slots, screw_holes(2.4)]))


def deck_engrave():
    """Bearing placement square (top face), plus a FRONT tick at the cable-free side."""
    h = BEARING_SQ / 2
    sq = box(-h - 0.6, -h - 0.6, h + 0.6, h + 0.6).difference(box(-h, -h, h, h))
    tick = G.line_rect(0, -R_CAV + 2, 0, -R_CAV + 10, 1.0)
    return unary_union([sq, tick])


def top_ring_engrave():
    cap, rb = 10.0, 98.6
    words = [arc_text(w, "sans", cap, rb, a + TEXT_ROT, tracking=2.4)
             for w, a in zip(TEXT_WORDS, (270, 0, 90, 180))]
    # the "·" separators: the font's middle dot is too small to read at this size, so each one is
    # an engraved 2.6 mm round dot at mid cap height
    rd = rb - cap / 2
    dots = [G.circle(rd * math.cos(math.radians(a)), rd * math.sin(math.radians(a)), 1.3, 32)
            for a in (315 + TEXT_ROT, 45 + TEXT_ROT, 135 + TEXT_ROT, 225 + TEXT_ROT)]
    rules = [annulus(100.9, 100.4), annulus(86.5, 86.0)]
    return unary_union(words + dots + rules)


def lid_parts():
    ring_a = annulus(R_OUT, R_CAV).difference(screw_holes(2.4))
    ring_b = annulus(R_OUT, R_TOPRING_IN)
    return [
        Part("deck", "walnut_6", deck_shape(), engrave=deck_engrave(), poses=[flat(0, 0, Z_DECK)],
             note="Motor hangs under it (2 M3 screws in the slots), bearing screws on top inside the "
                  "engraved square. 2.4 mm pilot holes take the 4 lid screws."),
        Part("bearing_ring", "walnut_6", ring_a, poses=[flat(0, 0, Z_RING_A)],
             note="Walnut ring around the bearing; glue to the deck."),
        Part("top_ring_engraved", "maple_3", ring_b, engrave=top_ring_engrave(),
             poses=[flat(0, 0, Z_RING_B)],
             note="Flat top ring engraved CHAMPION · 2026 · CHAMPION · 2026 (top face). Glue on the "
                  "walnut bearing ring, outer edges flush; the text reads from the outside."),
    ]


# ------------------------------------------------------------------ platter
def d_hole():
    r = SHAFT_D / 2 + 0.05
    flat_x = SHAFT_FLAT - SHAFT_D / 2 + 0.05
    return G.circle(0, 0, r, 48).intersection(box(-r - 1, -r - 1, flat_x, r + 1))


def well():
    return G.rrect(INSERT_W, INSERT_D, INSERT_R, -INSERT_W / 2, -INSERT_D / 2)


def insert_shape():
    w, d = INSERT_W - 2 * INSERT_CLR, INSERT_D - 2 * INSERT_CLR
    s = G.rrect(w, d, INSERT_R - INSERT_CLR, -w / 2, -d / 2)
    fx, fy, fr = FINGER_HOLE
    return s.difference(G.circle(fx, fy, fr, 48))


def foot_key_pocket():
    w, d, r = FOOT_KEY
    c = SLOT_CLEARANCE
    return G.rrect(w + c, d + c, r, -(w + c) / 2, -(d + c) / 2)


def platter_parts():
    h = LOCATOR_OPEN / 2
    locator = disc(R_LOCATOR).difference(box(-h, -h, h, h))
    hub = G.circle(0, 0, HUB_R, 64).difference(d_hole())
    floor = disc(R_PLATTER)
    top = disc(R_PLATTER).difference(well())
    ins_star = insert_shape().difference(foot_key_pocket())
    ins_blank = insert_shape()
    return [
        Part("platter_hub", "walnut_6", hub, poses=[flat(0, 0, Z_FLOOR - tW6)],
             note="Drive hub: the D-hole pushes onto the motor's 6 mm D-shaft. Glue to the centre "
                  "of the platter floor's underside."),
        Part("platter_locator", "walnut_3", locator, poses=[flat(0, 0, Z_FLOOR - tW3)],
             note="Bearing locator: its square opening drops over the bearing's top plate, so the "
                  "platter self-centres and lifts off without tools. Glue under the floor."),
        Part("platter_floor", "walnut_3", floor, poses=[flat(0, 0, Z_FLOOR)],
             note="Platter floor; the inserts rest on it."),
        Part("platter_top", "walnut_6", top, poses=[flat(0, 0, Z_PTOP)],
             note="Platter top ring with the 120 x 80 mm insert well; glue onto the floor."),
        Part("insert_star", "walnut_6", ins_star, poses=[flat(0, 0, Z_PTOP)],
             note="Removable insert for the star trophy: the foot key drops into its pocket. "
                  "Lift out with a fingertip in the round hole."),
        Part("insert_blank", "walnut_6", ins_blank, poses=[], count=1,
             note="Removable blank insert for any free-standing trophy (stick a non-slip pad on it). "
                  "New pocket inserts for other trophies = this outline minus that trophy's foot."),
    ]


# ------------------------------------------------------------------ star trophy
def rounded(geom, r):
    return geom.buffer(-r, quad_segs=8).buffer(r, quad_segs=8)


def star_parts():
    # trophy frame: x across, y up; origin at the star centre
    star_c = rounded(G.star(0, 0, STAR_RO, STAR_RI), 2.0)
    stem_bot = -(Z_STAR_C - Z_FLOOR - tW3)        # stem stands on the platter floor
    stem = G.rect(STEM_W, -stem_bot, -STEM_W / 2, stem_bot)
    clear = unary_union([star_c, stem])
    walnut = rounded(G.star(0, 0, STAR_RO - 12.0, (STAR_RO - 12.0) * 0.45), 1.5)
    maple = rounded(G.star(0, 0, STAR_RO - 26.0, (STAR_RO - 26.0) * 0.45), 1.2)

    def pose_of(shape, y_back):
        minx, miny = shape.bounds[0], shape.bounds[1]
        return affinity.translate(shape, -minx, -miny), upright(minx, y_back, Z_STAR_C + miny)

    parts = []
    for name, mat, shp, yb, note in [
        ("star_clear", "acrylic_clear_6", clear, tC6 / 2,
         "Clear acrylic star with its stem; peel the film. The stem goes through the foot."),
        ("star_walnut", "walnut_3", walnut, -tC6 / 2,
         "Walnut star layer: glue centred on the front of the clear star (thin CA or clear tape)."),
        ("star_maple", "maple_3", maple, -tC6 / 2 - tW3,
         "Maple star layer: glue centred on the walnut star."),
    ]:
        s, p = pose_of(shp, yb)
        parts.append(Part(name, mat, s, poses=[p], note=note))

    slot = G.rect(STEM_W + SLOT_CLEARANCE, tC6 + SLOT_CLEARANCE,
                  -(STEM_W + SLOT_CLEARANCE) / 2, -(tC6 + SLOT_CLEARANCE) / 2)
    kw, kd, kr = FOOT_KEY
    fw, fd, fr = FOOT
    key = G.rrect(kw, kd, kr, -kw / 2, -kd / 2).difference(slot)
    foot = G.rrect(fw, fd, fr, -fw / 2, -fd / 2).difference(slot)
    parts += [
        Part("star_foot_key", "walnut_6", key, poses=[flat(0, 0, Z_PTOP)],
             note="Lower foot layer: keys into the star insert's pocket so the trophy turns with it."),
        Part("star_foot", "walnut_6", foot, poses=[flat(0, 0, Z_FOOT)],
             note="Upper foot layer: glue on the foot key, slots lined up."),
    ]
    return parts


# ------------------------------------------------------------------ hardware (3D only)
def components():
    gbx_z = Z_DECK - GBX_H
    mot_x0 = GBX_X0 - MOT_L
    comps = [
        Component("gearmotor_gearbox", "box", (GBX_L, GBX_W, GBX_H), "black_metal",
                  [Pose((GBX_X0, -GBX_W / 2, gbx_z))]),
        Component("gearmotor_can", "cyl", (MOT_R, MOT_L), "brushed_alu",
                  [Pose((mot_x0, 0, Z_DECK + MOT_ZC), (0, 90, 0))]),
        Component("motor_shaft", "cyl", (SHAFT_D / 2, SHAFT_LEN), "brushed_alu",
                  [Pose((0, 0, Z_DECK))]),
        # lazy-susan bearing: fixed lower plate, rotating upper plate, ball race between
        Component("bearing_lower_plate", "box", (BEARING_SQ, BEARING_SQ, 1.0), "brushed_alu",
                  [Pose((-BEARING_SQ / 2, -BEARING_SQ / 2, Z_DECK_TOP))]),
        Component("bearing_race", "torus", (40.0, 3.0), "brushed_alu",
                  [Pose((0, 0, Z_DECK_TOP + 4.0))]),
        Component("bearing_upper_plate", "box", (BEARING_SQ, BEARING_SQ, 1.0), "brushed_alu",
                  [Pose((-BEARING_SQ / 2, -BEARING_SQ / 2, Z_FLOOR - 1.1), (0, 0, 0))]),
        Component("dc_adapter", "box", (14.0, 30.0, 11.0), "black_metal",
                  [Pose((-7.0, 45.0, Z_TUB[0] + 0.2))]),
        Component("usb_cable", "cyl", (2.0, 90.0), "rubber",
                  [Pose((0, R_CAV - 2.0, Z_TUB[2] + 2.6), (-90, 0, 0))]),
        Component("bumper_foot", "cyl", (6.35, 3.5), "rubber",
                  [Pose((80 * math.cos(math.radians(a)), 80 * math.sin(math.radians(a)), -3.5))
                   for a in (0, 90, 180, 270)]),
        Component("lid_screw_head", "cyl", (3.5, 2.4), "brushed_alu",
                  [Pose((x, y, Z_TUB[0] - 2.4)) for x, y in screw_xy()]),
    ]
    return comps


# ------------------------------------------------------------------ cost (rough, for the README)
RATE_SQFT = {"walnut_6": 10.0, "maple_6": 10.0, "walnut_3": 8.0, "maple_3": 8.0, "acrylic_clear_6": 10.0}


@product
def turntable_base():
    base_parts = tub_parts() + lid_parts() + platter_parts()
    parts = base_parts + star_parts()
    H_base = Z_PLATTER_TOP
    star_top = Z_STAR_C + STAR_RO
    summary = (f"Motorised turntable display base, {2 * R_OUT:.0f} mm (8 in) round x {H_base:.0f} mm "
               f"({H_base / 25.4:.2f} in) tall; {star_top:.0f} mm ({star_top / 25.4:.1f} in) tall with the "
               f"sample star trophy on it. Stacked walnut and maple rings (walnut / maple band / walnut, "
               f"with a thin maple top ring engraved CHAMPION · 2026 · CHAMPION · 2026 on its flat top "
               f"face). A {2 * R_PLATTER:.0f} mm walnut platter on a 4 in lazy-susan bearing turns at "
               f"about 1.7 rpm, driven by a USB-powered worm gearmotor hidden inside; a removable "
               f"120 x 80 mm insert in the platter holds the trophy. Includes a layered clear-acrylic, "
               f"walnut and maple star trophy as the display sample.")
    return Product(
        SLUG, "Turntable Display Base (motorised, CHAMPION ring)", 25, "award", summary, parts,
        components=components(), camera="front_3q", priority=1,
        hardware=[
            "1 x JGY-370 worm-gear DC gearmotor, 6 V, 2 rpm, 6 mm D-shaft, with ~15 cm wire leads "
            "(catalog part from many motor suppliers; runs ~1.7 rpm on USB 5 V, self-locking, near silent)",
            "2 x M3 x 6 mm pan-head machine screws (motor to deck; often supplied with the motor)",
            "1 x 4 in (100 mm) square ball-bearing lazy-susan turntable, 5/16 in (8 mm) high, "
            "with a centre hole of 25 mm or more (standard hardware-store / McMaster-Carr item)",
            "4 x #6 x 1/4 in pan-head wood screws (bearing lower plate to deck)",
            "4 x #6 x 1-1/4 in pan-head wood screws (lid to tub, from underneath)",
            "1 x USB-A to 5.5 x 2.1 mm DC barrel cable with inline on/off switch, 1-1.5 m",
            "1 x 5.5 x 2.1 mm female DC jack to 2-screw-terminal adapter (no soldering)",
            "4 x self-adhesive rubber bumper feet, 12.7 mm dia x 3.5 mm",
            "1 x non-slip silicone pad, ~70 x 50 mm (for the blank insert)",
            "Wood glue (Titebond II), small bottle; thin CA glue 5 g (star layers to acrylic)",
            "Customer supplies: any USB phone charger (5 V, 0.5 A is plenty)",
        ],
        assembly=[
            "Peel the masking film off the clear acrylic star.",
            "Tub: glue the 2 maple rings on the walnut base disc, then the walnut ring with the cable "
            "notch on top. Push 4 of the 1-1/4 in screws (or 4 mm dowels/pencils) through the 4 small "
            "holes while gluing so the rings line up, then remove them. Clamp or weight for 30 minutes.",
            "Lid: glue the walnut bearing ring on the engraved deck (engraved square facing up), then the "
            "engraved maple top ring on it, text up, outer edges flush. Line up the 4 pilot holes in the "
            "deck and bearing ring. Weight for 30 minutes.",
            "Motor: turn the lid over. Push the motor's shaft up through the deck's centre hole and fix the "
            "gearbox with 2 M3 screws through the slots, motor can lying toward the long window side "
            "(it will sit over the window in the base).",
            "Bearing: turn the lid right side up. Centre the lazy-susan bearing in the engraved square and "
            "screw its lower plate to the deck with 4 #6 x 1/4 in screws (reach them through the access "
            "hole in the bearing's top plate).",
            "Wiring: screw the motor's 2 leads into the DC adapter's terminals (either way round; swapping "
            "them reverses the direction). Lay the USB cable in the notch at the back of the tub, plug its "
            "barrel into the adapter, and tuck the adapter inside the tub.",
            "Close: set the lid on the tub (motor over the base window, front tick away from the cable) and "
            "fix it from underneath with 4 #6 x 1-1/4 in screws through the base holes. Stick on the 4 "
            "bumper feet.",
            "Platter: glue the platter top ring on the platter floor, edges flush. On the underside glue the "
            "square-opening locator centred, then the small round drive hub in the exact centre (flat side "
            "of the D-hole in any direction). Let it dry 30 minutes.",
            "Drop the platter on: turn it until the hub's D-hole slips over the motor shaft and the locator "
            "drops over the bearing's top plate. It should sit flat and spin freely by hand.",
            "Star trophy: glue the walnut star centred on the clear star's front, then the maple star on the "
            "walnut star (thin CA or wood glue). Glue the foot key under the foot, slots lined up, and "
            "push the clear star's stem through both.",
            "Drop the star insert into the platter well, set the star's foot key into the insert's pocket, "
            "plug the USB cable into a charger and switch on. For any other trophy use the blank insert "
            "with the non-slip pad.",
        ],
        sample_text=TEXT,
        personalization="Top ring: up to 4 words/years around the ring (2 short words repeated works best, "
                        "e.g. CHAMPION · 2026), max ~12 characters per word. Optional: the inserts can be "
                        "engraved with a name. Pocket inserts can be generated for any Keepsake trophy foot.",
        process_notes=(
            "POSITIONING: sold as an add-on for every Keepsake trophy, +$15-25. The $25 catalog price is a "
            "guess and is LIKELY BELOW COST as drawn: rough estimate ~$45-60 in laser parts (about 2.4 sq ft "
            "of 1/4 in hardwood ply plus 1.2 sq ft of 1/8 in at ~$8-10/sq ft, plus ~9 m of cut) and ~$12-15 "
            "of hardware (gearmotor ~$8, bearing ~$3, cable/adapter ~$3). To hit +$15-25 Andrew should "
            "decide between: (a) a slimmer base - birch ply core rings with only the walnut base, maple "
            "band ring and engraved top ring in hardwood (saves ~40%); (b) sell it at ~$59-69 as an add-on; "
            "or (c) a non-motorised lazy-susan version (no motor/cable/hub) for the +$15-25 tier and the "
            "motorised one as premium. The star trophy files are a display sample only, priced with its "
            "own trophy, not with the base.\n\n"
            "MOTOR CHOICE: true synchronous turntable motors (TYC-50 / 49TYZ, 1-5 rpm) need AC mains or "
            "12-24 V AC, not USB. The standard catalog choice for a USB 5 V slow turntable is a JGY-370 "
            "worm gearmotor (6 V 2 rpm version, about 1.7 rpm on 5 V, ~60 mA, self-locking so the trophy "
            "cannot be pushed round). The lazy-susan bearing carries the trophy's weight; the motor only "
            "supplies torque through a laser-cut D-hole hub, so no coupling or set screw is needed.\n\n"
            "ENGRAVING: the concept shows the text on the curved side band. A curved edge cannot be laser "
            "engraved, so it is on the flat top face of a thin maple ring around the platter, set around "
            "the circle (letter tops toward the centre, reading from outside), with an engraved rule inside "
            "and outside. CHAMPION faces the front, the 2026s sit left and right, the second CHAMPION at the "
            "back; the 4 separators complete the loop.\n\n"
            "NEEDS A TEST CUT / FIRST-ARTICLE CHECK: (1) the D-hole hub fit on the motor shaft (kerf "
            "dependent; it should push on snug); (2) the motor mounting slots - they cover the usual "
            "JGY-370 face-hole positions, but check against the supplier's drawing before ordering in bulk; "
            "(3) the bearing locator opening (4 in bearings vary 100-102 mm square; opening is 102.2 mm); "
            "(4) the bearing's centre hole must be >= 25 mm for the 24 mm hub. Insert-to-well clearance is "
            "0.25 mm per side.\n\n"
            "DIFFERENCES FROM THE CONCEPT: engraving moved to the flat top ring (above); the concept's "
            "brass side studs and copper-look metal platter are not reproduced (walnut platter instead); "
            "the star is a 3-layer stack (clear acrylic / walnut / maple) without the concept's front clear "
            "layer and brass standoffs, standing in a 2-layer walnut foot.\n\n"
            "## Fulfilment / touch points\n\n"
            "| Step | Who |\n|---|---|\n"
            "| Cut + engrave all sheets (walnut 6.4 x 2, maple 6.4 x 1, walnut 3.2 x 1, maple 3.2 x 1, "
            "clear acrylic 6 small piece), leave film on the acrylic, bag the parts with a printed parts "
            "list | Fabricator (e.g. Pololu) |\n"
            "| Gearmotor, bearing, USB cable, DC adapter, screws, feet, pad, glue - one hardware bag per kit | "
            "Hardware supplier (motor/electronics distributor + fastener supplier), drop-shipped to the "
            "fabricator for packing, or direct to the customer |\n"
            "| Personalised top-ring text (if not CHAMPION · 2026): edit TEXT_WORDS, re-run "
            "`python run_kits.py turntable-base`, send the top_ring_engraved SVG | Andrew (~2 min/order) |\n"
            "| All gluing, motor/bearing fitting, wiring (screw terminals, no soldering), assembly | Customer |\n\n"
            "Still needs Andrew's hands: (1) per-order ring text - remove with a web form that writes the "
            "words and runs the generator; (2) pairing the hardware bag with the parts - remove by having "
            "the hardware supplier ship kitted bags in bulk to the fabricator; (3) first-article check of "
            "the motor/bearing fit (once per supplier batch). No staining, sanding, painting or gluing is "
            "done by us; all wood comes off the laser finished (an optional customer wipe of Danish oil "
            "deepens the walnut)."),
    )
