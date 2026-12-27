"""Niche kit (2026-12-24, MODEL_QUEUE row 128): ski-rental HOW TALL height ruler, tier HERO-lean, HELD (lite and PREMIUM costed, not built).

Concept: 09_Ideabook/image_queue/out/concept/ski-rental-height-ruler/ (main held as hold_blender; the latest draft is
_rejected_1797992480_main.png): two walnut strips screwed flat to the wall one above the other, about 195 x 1000 mm,
HOW TALL engraved up the top-left, bold numerals 170 / 150 / 130 / 110 / 90 down the right with bar ticks, and a
layered relief down the left: a gold sun behind birch mountains, a raised birch kid skier crossing the strip joint,
and stepped birch / walnut snow swooshes below.

Relief art is TRACED from the concept's pixels (ski_rental_height_ruler_art.py), not drawn freehand.

What the concept can't do as drawn, and the buildable fix used here:
  * The concept's numerals are not a real scale (the gaps between 170..90 and the ticks are uneven). Here every
    graduation is computed: 1 cm scored ticks, 5 cm longer scored ticks, 10 cm engraved bars, numerals every 20 cm
    centred on their bar. 90 cm sits 125 mm above the bottom edge, 170 cm 125 + 800 mm up.
  * Text sizes: the concept's 43 mm HOW TALL and 30 mm numerals would cost ~$37 of raster engraving. Here HOW TALL
    is 22 mm caps and the numerals 16 mm caps (same hierarchy, same bold geometric sans: Outfit Bold); larger
    type is a raster-engraving cost ($1/sq in), see BUILD_NOTES.md.
  * The strips must register exactly for the scale to stay true across the joint: a hidden dovetail key (under the
    relief) locks the strips side to side, the butt edges set the height, and the skier is glued across the joint.
  * Screw positions moved off the tick column (concept screws sit where ticks must run).
  * The skier's pole is 3 mm wide (2 mm web minimum) and the skier floats on a hidden birch spacer (shadow gap).

World: strips' back on y = 0 (the wall), front toward -Y, x from 0 (left edge), z from 0 (bottom edge), mm.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shapely import affinity  # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import costing  # noqa: E402
import geom as G  # noqa: E402
import ski_rental_height_ruler_art as ART  # noqa: E402
from builders import T, upright  # noqa: E402
from model import SLOT_CLEARANCE, Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "ski-rental-height-ruler"
FONT = "outfit_bold"
G.FONTS.setdefault(FONT, os.path.join(G.LOCAL_FONT_DIR, "Outfit-Bold.ttf"))

MW, MB, MG = "walnut_3", "birch_3", "acrylic_gold_3"
TW, TB, TG = T(MW), T(MB), T(MG)

# ------------------------------------------------------------------ board + scale (mm)
W, H, JOINT = 150.0, 1000.0, 500.0
Z90, CM = 125.0, 10.0                     # 90 cm graduation height above the bottom edge; mm per cm
H_LO, H_HI = 90, 170                      # scale range, cm
BAR_X0, BAR_X1, BAR_T = W - 25.0, W - 6.0, 2.0      # 10 cm engraved bars
MID_X0, MINOR_X0, TICK_X1 = W - 18.0, W - 12.0, W - 6.0   # 5 cm and 1 cm scored ticks
NUM_CAP, NUM_RIGHT = 16.0, W - 31.0
MINOR_TICKS = False                       # 1 cm ticks (premium option)
HT, HT_CAP, HT_TOP, HT_X = "HOW TALL", 22.0, 966.0, 10.0
# swoosh layout (mm): the traced swooshes are stretched in height so the art runs the full strip (reviewer fix)
B1_Z = (290.0, None)        # top swoosh: keeps its top under the skis, runs down past 110 cm
B2_Z = (175.0, 372.0)       # middle swoosh closes the 100-120 cm gap
B3_Z = (0.0, 228.0)         # bottom swoosh from 100 cm to the floor
NUM_CLEAR = 5.0             # relief keeps this far from the numerals
SCREWS = {"upper": [(12.0, 986.0), (W - 12.0, 986.0), (W - 26.0, 513.0)],
          "lower": [(12.0, 487.0), (W - 26.0, 486.0), (12.0, 14.0), (W - 12.0, 14.0)]}
SCREW_HOLE, HEAD_R, HEAD_H = 4.6, 4.6, 2.6        # #8 pan head (8.4 mm head) on a 4.6 mm clearance hole
KEY_X, KEY_ROOT, KEY_TIP, KEY_D = 52.0, 10.0, 15.0, 9.0   # dovetail key: upper strip tab into lower strip socket

# art: panel px -> mm (concept panel 190 x 969 px)
A = W / 190.0                              # uniform art scale (concept panel was 190 px wide)
ZOFF = JOINT - (969.0 - 458.0) * A        # keeps the skier centred on the strip joint, as in the concept
SX = SZ = A
SUN_C, SUN_R = (41.0, 336.0), 38.0        # panel px, read off the concept

PRICE = 165
HW_COST = 1.35      # ESTIMATE: 7 black pan-head #8 x 1-1/4 screws + 7 anchors 0.95, glue sachet 0.40
BOX = 4.10          # ESTIMATE: rigid flat kraft mailer 540 x 230 x 30 + printed install / datum card
EXTRAS = (round(HW_COST + BOX, 2), "7 screws + anchors, glue sachet, 540x230 flat mailer + install card")
costing.EXTRAS.setdefault(SLUG, EXTRAS)


def P(pts):
    return [(x * A, (969.0 - y) * A + ZOFF) for x, y in pts]


def poly(pts):
    return Polygon(P(pts)).buffer(0)


def line(pts):
    return LineString(P(pts))


def inside_lines(lines, shape, inset=1.0, min_len=3.0):
    """clip score lines to a part (inset from its edge) and flatten to plain LineStrings."""
    out = []
    for ln in lines:
        g = ln.intersection(shape.buffer(-inset))
        for l in getattr(g, "geoms", [g]):
            if isinstance(l, LineString) and l.length >= min_len:
                out.append(l)
    return out


def zcm(h):
    return Z90 + (h - H_LO) * CM


# ------------------------------------------------------------------ scale
def graduations():
    """engraved bars (10 cm), scored ticks (1 cm / 5 cm), numerals (20 cm). Returns (engrave, [lines])."""
    eng, cuts = [], []
    for h in range(H_LO, H_HI + 1):
        z = zcm(h)
        if h % 10 == 0:
            eng.append(box(BAR_X0, z - BAR_T / 2, BAR_X1, z + BAR_T / 2))
            if (h - H_LO) % 20 == 0:
                num = G.text(str(h), FONT, NUM_CAP, NUM_RIGHT, 0, "right")
                b = num.bounds
                eng.append(affinity.translate(num, 0, z - (b[1] + b[3]) / 2))
        elif h % 5 == 0:
            cuts.append(LineString([(MID_X0, z), (TICK_X1, z)]))
        elif MINOR_TICKS:
            cuts.append(LineString([(MINOR_X0, z), (TICK_X1, z)]))
    return unary_union(eng), cuts


def how_tall():
    t = G.text(HT, FONT, HT_CAP, 0, 0, "left", tracking=1.2)
    t = affinity.rotate(t, 90, origin=(0, 0))           # reads bottom to top
    b = t.bounds
    return affinity.translate(t, HT_X - b[0], HT_TOP - b[3])


def screw_holes(which):
    return unary_union([G.circle(x, z, SCREW_HOLE / 2, 32) for x, z in SCREWS[which]])


def dovetail(clear=0.0):
    """tab hanging below the joint (upper strip), trapezoid wider at the tip."""
    r, t = KEY_ROOT / 2 + clear, KEY_TIP / 2 + clear
    return Polygon([(KEY_X - r, JOINT + 0.01), (KEY_X + r, JOINT + 0.01),
                    (KEY_X + t, JOINT - KEY_D - clear), (KEY_X - t, JOINT - KEY_D - clear)]).buffer(0.6).buffer(-0.6)


# ------------------------------------------------------------------ relief art (mm, board coords)
def sun_disc():
    c = Point(*P([SUN_C])[0]).buffer(SUN_R * A, 96)
    return c.intersection(box(0.8, 0, W, H))


def mountains():
    return Polygon(P(ART.MOUNTAINS)).buffer(0.6).buffer(-0.6).simplify(0.15)


def ridge_lines():
    return [line(p) for p in ([(75.5, 326), (70, 345), (66, 362), (70, 382)],
                              [(115, 351), (110, 366), (113, 386)],
                              [(42, 343), (38, 360), (31, 376)])]


def skis():
    """two skis with upturned tips (hand-drawn over the concept's skis), 5 mm wide."""
    out = []
    for (x0, y0), (x1, y1) in (((7.0, 525.0), (108.0, 493.0)), ((12.0, 546.5), (116.0, 504.5))):
        ln = LineString(P([(x0, y0), (x1, y1)]))
        ang = math.degrees(math.atan2(ln.coords[1][1] - ln.coords[0][1], ln.coords[1][0] - ln.coords[0][0]))
        tip = LineString([ln.coords[1], (ln.coords[1][0] + 7 * math.cos(math.radians(ang + 32)),
                                         ln.coords[1][1] + 7 * math.sin(math.radians(ang + 32)))])
        out.append(unary_union([ln.buffer(2.6, cap_style=1), tip.buffer(2.3, cap_style=1)]))
    return unary_union(out)


def pole():
    a, b = P([(96.0, 452.0)])[0], P([(14.0, 482.0)])[0]
    return unary_union([LineString([a, b]).buffer(1.5, cap_style=1), Point(b).buffer(3.2, 32)])


def skier():
    body = Polygon(P(ART.SKIER_BODY)).buffer(0)
    front = Polygon(P(ART.SKI_FRONT)).buffer(0)
    g = unary_union([body, front, skis(), pole()])
    return g.buffer(0.8).buffer(-0.8).simplify(0.12)


def skier_lines(sk):
    inner = sk.buffer(-1.0)
    out = []
    for pts in ART.SKIER_LINES:
        ln = LineString(P(pts)).intersection(inner)
        for l in getattr(ln, "geoms", [ln]):
            if isinstance(l, LineString) and l.length > 4.0:
                out.append(l)
    return out


HELMET_C, HELMET_R = (83.0, 393.0), 17.5      # panel px


def helmet(sk):
    """front layer: the helmet shell (skier silhouette inside the helmet circle, above the goggle strap)."""
    c = Point(*P([HELMET_C])[0]).buffer(HELMET_R * SX, 64)
    cap = c.intersection(box(0, P([(0, 397.5)])[0][1], W, H))
    return cap.intersection(sk.buffer(-0.4)).buffer(-0.3).buffer(0.3)


def goggles():
    return poly([(86, 396), (101, 396.5), (103, 401), (99, 405.5), (92, 405), (87, 402)]).buffer(0.4)


def slope_b1():
    return Polygon(P(ART.SLOPE_B1)).buffer(2.5).buffer(-2.5).simplify(0.15).intersection(box(0.6, 0, W, H))


def slope_b2():
    return Polygon(P(ART.SLOPE_B2)).buffer(0.6).buffer(-0.6).simplify(0.15)


def slope_b3():
    g = Polygon(P(ART.SLOPE_B3)).buffer(0.6).buffer(-0.6).simplify(0.15)
    return g.intersection(box(0, 0, W, H))


S_CURVE = [(140, 504), (133, 508), (120, 520), (100, 545), (85, 575), (70, 610), (62, 640), (60, 671), (67, 691),
           (83, 714), (110, 738), (133, 761), (147, 781), (153, 802), (151, 812), (124, 826), (95, 813),
           (60, 797), (25, 788), (0, 787)]


def s_hill(b1, b2):
    """walnut raised S-hill (concept's stepped walnut layer under the middle swoosh), cut around the B1 swoosh."""
    g = Polygon(P([(0, 470), (142, 470)] + S_CURVE + [(0, 787)]))
    g = unary_union([g, b2.buffer(-2.0)]).intersection(box(0, 0, W, JOINT - 0.4))
    return g.difference(b1.buffer(0.3)).buffer(-0.2).buffer(0.2)


def fit_z(z_bot, z_top, src):
    """affine map (shapely affine_transform params) that stretches src's z range onto [z_bot, z_top]."""
    b = src.bounds
    z_top = b[3] if z_top is None else z_top
    k = (z_top - z_bot) / (b[3] - b[1])
    return [1, 0, 0, k, 0, z_bot - k * b[1]]


def numeral_zone():
    eng, _ = graduations()
    nums = [g for g in getattr(eng, "geoms", [eng]) if g.bounds[0] < BAR_X0 - 1]
    return unary_union([box(*g.bounds) for g in nums]).buffer(NUM_CLEAR)


def swooshes():
    """(b1, b2, b3, stripe lines b1, stripe lines b3) after stretching, priority b1 > b3 > b2, 1.5 mm reveals."""
    b1s, b2s, b3s = slope_b1(), slope_b2(), slope_b3()
    m1, m2, m3 = fit_z(B1_Z[0], B1_Z[1], b1s), fit_z(*B2_Z, b2s), fit_z(*B3_Z, b3s)
    b1 = affinity.affine_transform(b1s, m1)
    b3 = affinity.affine_transform(b3s, m3).intersection(box(0.6, 0.6, W, H))
    b2 = affinity.affine_transform(b2s, m2).intersection(box(0.6, 0, W, H))
    nz = numeral_zone()
    b1, b3 = b1.difference(nz), b3.difference(nz).difference(b1.buffer(1.5))
    b2 = b2.difference(nz).difference(unary_union([b1, b3]).buffer(1.5))
    l1 = [affinity.affine_transform(l, m1) for l in b1_stripe()]
    l3 = [affinity.affine_transform(line([(1, 921), (30, 905), (60, 889), (90, 876), (123, 867)]), m3)]
    return b1, b2, b3, l1, l3


def b1_stripe():
    return [line([(2, 601), (30, 572), (60, 549), (92, 533)])]


def b3_stripe(b3):
    ln = line([(1, 921), (30, 905), (60, 889), (90, 876), (123, 867)]).intersection(b3.buffer(-1.0))
    return [l for l in getattr(ln, "geoms", [ln]) if isinstance(l, LineString) and l.length > 5]


def spacer(sk, l1):
    """hidden birch spacer under the skier wherever there is no first-layer part beneath it."""
    g = sk.buffer(-3.0).buffer(1.0).buffer(-1.0)
    g = g.difference(unary_union(l1).buffer(0.4))
    g = g.buffer(-1.1).buffer(1.1)
    keep = [p for p in getattr(g, "geoms", [g]) if p.area > 40]
    return unary_union(keep)


# ------------------------------------------------------------------ assembly
def build():
    eng, ticks = graduations()
    ht = how_tall()
    lo_box, up_box = box(0, 0, W, JOINT), box(0, JOINT, W, H)
    lower = lo_box.difference(dovetail(SLOT_CLEARANCE / 2)).difference(screw_holes("lower"))
    upper = unary_union([up_box, dovetail()]).difference(screw_holes("upper"))
    eng_lo = eng.intersection(lo_box.buffer(-1))
    eng_up = unary_union([eng.intersection(up_box.buffer(-1)), ht])
    tk_lo = [t for t in ticks if t.coords[0][1] < JOINT]
    tk_up = [t for t in ticks if t.coords[0][1] > JOINT]

    sun, mt = sun_disc(), mountains()
    b1, b2, b3, l1, l3 = swooshes()
    sun = sun.difference(mt.buffer(0.3))
    sh = Polygon()
    sk = skier()
    hl = helmet(sk)
    sp = spacer(sk, [sun, mt, b1, b2, b3])

    keep_off = unary_union([G.circle(x, z, HEAD_R + 2.6, 48) for w in SCREWS for x, z in SCREWS[w]])
    sun, mt, b1, b2, b3, sh, sk, hl, sp = (g.difference(keep_off).buffer(-1.05).buffer(1.05) for g in (sun, mt, b1, b2, b3, sh, sk, hl, sp))
    y1, y2, y3 = -TW, -TW - TB, -TW - 2 * TB          # back face of layer 1, 2, 3
    parts = [
        Part("strip_lower", MW, lower, engrave=eng_lo, open_cuts=tk_lo, poses=[upright(0, 0.0, 0)],
             note="Walnut 3.2 lower strip, 150 x 500: graduations 90-127 cm (scored 5 cm ticks, engraved 10 cm "
                  "bars, 90 / 110 numerals), dovetail socket at the top edge, 4 screw holes."),
        Part("strip_upper", MW, upper, engrave=eng_up, open_cuts=tk_up, poses=[upright(0, 0.0, 0)],
             note="Walnut 3.2 upper strip, 150 x 500 (+9 mm dovetail key below): graduations 128-170 cm, 130 / 150 / "
                  "170 numerals, HOW TALL up the left, 3 screw holes."),
        Part("sun", MG, sun, poses=[upright(0, y1, 0)],
             note="Gold mirror acrylic sun (the one light-catching accent), its lower edge follows the mountains."),
        Part("mountains", MB, mt, open_cuts=inside_lines(ridge_lines(), mt),
             poses=[upright(0, y1, 0)], note="Birch 3 mountain range, three scored ridge lines."),
        Part("skier_spacer", MB, sp, poses=[upright(0, y1, 0)],
             note="Hidden birch 3 spacer: floats the skier 3 mm off the strip (shadow gap)."),
        Part("swoosh_top", MB, b1, open_cuts=inside_lines(l1, b1), poses=[upright(0, y1, 0)],
             note="Birch 3 top snow swoosh under the skis, one scored stripe."),
        Part("swoosh_low", MB, b3, open_cuts=inside_lines(l3, b3), poses=[upright(0, y1, 0)],
             note="Birch 3 bottom snow swoosh (100 cm to the floor), scored band line."),
        Part("swoosh_mid", MB, b2, poses=[upright(0, y1, 0)],
             note="Birch 3 middle snow swoosh (closes the 100-120 cm band), 1.5 mm walnut reveals to its neighbours."),
        Part("skier", MB, sk, engrave=goggles().intersection(sk.buffer(-0.6)), open_cuts=inside_lines(skier_lines(sk), sk),
             poses=[upright(0, y2, 0)],
             note="Birch 3 kid skier (traced from the concept), scored line art; glued across the strip joint."),
    ]
    heads = [Pose((x, -HEAD_H * 0.0, z), (90, 0, 0)) for which in SCREWS for x, z in SCREWS[which]]
    comps = [Component("screw_head_black", "cyl", (HEAD_R, HEAD_H), "black_metal", heads)]
    return parts, comps


def checks():
    """clearances that keep the scale usable and the relief off the screws."""
    parts, _ = build()
    by = {p.name: p for p in parts}
    relief = unary_union([p.shape for p in parts if not p.name.startswith("strip")])
    out = {}
    out["screw_clear_mm"] = {f"{x:.0f},{z:.0f}": round(relief.distance(Point(x, z)) - HEAD_R, 1)
                             for w in SCREWS for x, z in SCREWS[w]}
    num = unary_union([G.text(str(h), FONT, NUM_CAP, NUM_RIGHT, 0, "right") for h in (130,)])
    out["relief_right_mm"] = round(relief.bounds[2], 1)
    out["parts"] = {p.name: [round(v, 1) for v in p.shape.bounds] for p in parts}
    return out


NOTES = """Niche list: ski and snowboard rental shops, kids' HOW TALL wall ruler at the rental counter (typical $79 single,
estimate). MODEL_QUEUE row 128. Tier: HERO (the lite, the niche's plain two-strip ruler, is costed in BUILD_NOTES.md and
not built).

**Vendor split.** All on one Ponoko order (walnut strips + walnut hill, birch relief, gold mirror sun); costing.py
routes walnut and gold mirror at its Pololu-route proxy rates (ESTIMATE). Birch could go to Pololu but a second vendor
adds a minimum, so it stays on the one order.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut + engrave + score both strips, cut the relief parts, pack flat | Fabricator (Ponoko) | Off the laser finished; no stain, no paint. Same files every order (no personalisation) |
| 7 screws + anchors, glue sachet, printed install card | Hardware supplier, drop-shipped to the fabricator | Stock catalog items |
| Glue the relief (placement card), hang with the 90 bar on a 900 mm level line | Customer / shop (~20 min + 1 h glue) | Install card explains the 900 mm datum |
| Andrew | none | |
"""


@product
def ski_rental_height_ruler():
    parts, comps = build()
    prod = Product(
        SLUG, "Ski Rental HOW TALL Height Ruler", PRICE, "business",
        f"Kids' height ruler for a ski / snowboard rental counter, {W:.0f} x {H:.0f} mm ({W / 25.4:.1f} x "
        f"{H / 25.4:.1f} in), about 9 mm deep at the skier: two walnut strips screwed flat to the wall, a true metric "
        "scale from 90 to 170 cm (5 cm scored ticks, 10 cm engraved bars, numerals every 20 cm), HOW TALL up the "
        "side, and a layered relief of a gold sun, birch mountains, a raised kid skier and stepped snow swooshes.",
        parts, components=comps, camera="front_3q", stand="wall", priority=1,
        hardware=["7 black pan-head #8 x 1-1/4 in screws + 7 wall anchors",
                  "Wood glue sachet (~5 ml)", "Printed install card (900 mm datum + relief placement)"],
        assembly=[
            "Lay both strips face up on the floor, upper above lower, and push the upper strip's dovetail key into "
            "the lower strip's socket so the butt edges touch along their whole width.",
            "Glue the first layer on the strips, using the full-size placement card: the gold sun and the "
            "mountains at the top of the art column, the walnut S-hill and the top swoosh just below the joint, "
            "the bottom swoosh at the foot, and the small hidden spacer where the card shows it.",
            "Glue the middle swoosh on the walnut S-hill, then the skier across the joint: skis on the top swoosh, "
            "body on the spacer. Glue the helmet shell on the skier's head. Weigh it down for 1 hour.",
            "Hang it: draw a level pencil line exactly 900 mm above the floor where kids will stand. Hold the "
            "ruler so the centre of the 90 bar sits on the line, check it is plumb, mark and drill the 7 holes, "
            "fit the anchors and drive the screws snug (not tight).",
            "Check: the 170 bar centre must be 1700 mm above the floor (tape measure). Read a child's height at "
            "the centre of the nearest tick, level with the top of the head.",
        ],
        sample_text="HOW TALL / 90 / 110 / 130 / 150 / 170",
        personalization="None (same files every order; no shop or resort names).",
    )
    prod.process_notes = NOTES + "\n" + TOUCH
    return prod


if __name__ == "__main__":
    import json
    print(json.dumps(checks(), indent=1))
