"""Round-10 niche kit 101: zodiac constellation disc on a slim walnut stand ("LEO — JULY 23 – AUGUST 22").

Concept: 09_Ideabook/concepts/round10/101-zodiac-constellation.png (round10/PROMPT.md concept 101).

Two flat walnut 6.4 parts, no glue:
  disc   192 mm walnut disc with a flat foot and one wide tab, engraved on the top (front) face with the
         sign's constellation (lines + eight-point stars), a sprinkle of small background stars, the
         sign name and its dates.
  stand  slim walnut bar with one slot; the disc's tab pushes into it and the disc's flat foot bears on
         the bar along 86 mm, which keeps it upright.

All 12 signs live in the ZODIAC table below (name, dates, star points, lines). SIGN picks one.
World: disc centred on x = 0, stand on the floor, disc front face toward -Y, mm.
"""
import math
import random

from shapely.geometry import LineString
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import SLOT_CLEARANCE, Component, Part, Pose, Product
from products import product

SLUG = "zodiac-constellation"

# ------------------------------------------------------------------ personalisation
SIGN = "leo"
FONT = "serif"

# ------------------------------------------------------------------ constellation table
# name, dates, stars [(x, y) in arbitrary sky units, y up, as seen on a star chart], lines [(i, j)],
# bright = indices drawn as the larger eight-point stars (the rest are smaller).
ZODIAC = {
    "aries": dict(name="ARIES", dates="MARCH 21 – APRIL 19",
                  stars=[(30, 12), (12, 2), (-4, -4), (-8, -9)], lines=[(0, 1), (1, 2), (2, 3)], bright=[1, 2]),
    "taurus": dict(name="TAURUS", dates="APRIL 20 – MAY 20",
                   stars=[(0, 0), (9, 5), (24, 17), (6, 9), (17, 28), (-10, -6), (-20, -12), (14, 7)],
                   lines=[(0, 1), (1, 7), (7, 2), (0, 3), (3, 4), (0, 5), (5, 6)], bright=[1, 2, 4, 6]),
    "gemini": dict(name="GEMINI", dates="MAY 21 – JUNE 20",
                   stars=[(0, 32), (9, 30), (-3, 19), (9, 17), (-6, 7), (11, 5), (-9, -5), (15, -6), (-16, 3),
                          (20, 1)],
                   lines=[(0, 2), (2, 4), (4, 6), (1, 3), (3, 5), (5, 7), (4, 8), (5, 9), (2, 3)],
                   bright=[0, 1, 6, 7]),
    "cancer": dict(name="CANCER", dates="JUNE 21 – JULY 22",
                   stars=[(0, 0), (1, 12), (3, 26), (-10, -11), (9, -14)],
                   lines=[(0, 1), (1, 2), (0, 3), (0, 4)], bright=[0, 3, 4]),
    "leo": dict(name="LEO", dates="JULY 23 – AUGUST 22",
                stars=[(30, 0), (31, 8), (28, 15), (30, 22), (36, 25), (41, 20), (6, 14), (-10, 4), (7, 4),
                       (17, 12)],
                lines=[(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (2, 9), (9, 6), (6, 7), (7, 8), (8, 0)],
                bright=[0, 2, 5, 6, 7, 8]),
    "virgo": dict(name="VIRGO", dates="AUGUST 23 – SEPTEMBER 22",
                  stars=[(0, 0), (-3, 11), (-11, 16), (-6, 25), (-3, 35), (-21, 14), (-32, 11), (9, 12), (17, 19),
                         (14, 3)],
                  lines=[(0, 1), (1, 2), (2, 5), (5, 6), (2, 3), (3, 4), (1, 7), (7, 8), (0, 9)],
                  bright=[0, 2, 4, 6]),
    "libra": dict(name="LIBRA", dates="SEPTEMBER 23 – OCTOBER 22",
                  stars=[(0, 0), (7, 13), (16, 7), (1, -12), (17, -8), (25, 1)],
                  lines=[(0, 1), (1, 2), (2, 0), (0, 3), (2, 4), (2, 5)], bright=[0, 1, 2]),
    "scorpio": dict(name="SCORPIO", dates="OCTOBER 23 – NOVEMBER 21",
                    stars=[(12, 15), (15, 8), (14, 1), (6, 5), (0, 0), (-3, -6), (-4, -14), (-3, -21), (-6, -28),
                           (-13, -30), (-19, -27), (-18, -21)],
                    lines=[(0, 3), (1, 3), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10),
                           (10, 11)],
                    bright=[1, 4, 9, 11]),
    "sagittarius": dict(name="SAGITTARIUS", dates="NOVEMBER 22 – DECEMBER 21",
                        stars=[(0, 0), (11, -2), (13, 7), (5, 9), (-2, 6), (-9, 11), (-10, 0), (6, 16), (19, 10)],
                        lines=[(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (3, 7), (7, 2), (2, 8), (1, 8), (4, 5),
                               (5, 6), (6, 0)],
                        bright=[0, 1, 2, 3, 6]),
    "capricorn": dict(name="CAPRICORN", dates="DECEMBER 22 – JANUARY 19",
                      stars=[(0, 0), (4, -5), (13, -15), (21, -13), (29, -5), (32, 2), (20, -2), (10, -1)],
                      lines=[(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 0)], bright=[0, 2, 5]),
    "aquarius": dict(name="AQUARIUS", dates="JANUARY 20 – FEBRUARY 18",
                     stars=[(0, 0), (7, 5), (13, 3), (19, 9), (15, 15), (25, 13), (21, -5), (11, -13), (4, -20)],
                     lines=[(0, 1), (1, 2), (2, 3), (3, 4), (3, 5), (2, 6), (6, 7), (7, 8)], bright=[2, 3, 6]),
    "pisces": dict(name="PISCES", dates="FEBRUARY 19 – MARCH 20",
                   stars=[(0, 0), (-9, 9), (-17, 19), (-22, 29), (-26, 35), (-21, 39), (-17, 34), (12, 4), (25, 7),
                          (37, 9), (43, 5), (47, 10), (43, 15), (38, 13)],
                   lines=[(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3), (0, 7), (7, 8), (8, 9),
                          (9, 10), (10, 11), (11, 12), (12, 13), (13, 9)],
                   bright=[0, 4, 9, 11]),
}

# ------------------------------------------------------------------ sizes (mm)
MAT = "walnut_6"
t = T(MAT)
R = 96.0                           # disc radius
CHORD = 10.0                       # flat foot: the circle is cut 10 mm above its lowest point
TAB_W, TAB_D = 56.0, t             # tab pushes through the stand slot (flush with the stand underside)
ART_CX, ART_CY, ART_W, ART_H = 0.0, 26.0, 124.0, 80.0   # constellation box (disc-centre coords)
LINE_W = 0.45
NAME_CAP, NAME_Y = 12.0, -40.0
DATE_CAP, DATE_Y = 5.0, -54.0
BASE_L, BASE_W, BASE_R = 156.0, 40.0, 3.0
N_BG = 30                          # small background stars
HW_COST = 0.30                     # ESTIMATE: 4 felt dots + bag


def star8(cx, cy, r):
    """Eight-point star: a long 4-point star with a shorter one rotated 45 degrees."""
    return unary_union([G.star(cx, cy, r, r * 0.22, n=4, rot=90),
                        G.star(cx, cy, r * 0.55, r * 0.14, n=4, rot=45)])


def constellation(sign):
    z = ZODIAC[sign]
    xs, ys = zip(*z["stars"])
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    sc = min(ART_W / max(w, 1e-6), ART_H / max(h, 1e-6))
    mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    pts = [(ART_CX + (x - mx) * sc, ART_CY + (y - my) * sc) for x, y in z["stars"]]
    stars = [star8(x, y, 4.2 if i in z["bright"] else 2.7) for i, (x, y) in enumerate(pts)]
    star_g = unary_union(stars)
    lines = unary_union([LineString([pts[i], pts[j]]).buffer(LINE_W / 2, cap_style="flat") for i, j in z["lines"]])
    lines = lines.difference(unary_union([G.circle(x, y, 2.4, 16) for x, y in pts]))   # small gap at each star
    return unary_union([star_g, lines]), pts


def background(pts, seed):
    rnd = random.Random(seed)
    keep_out = unary_union([G.circle(x, y, 8.0, 12) for x, y in pts]
                           + [G.rect(120, 32, -60, NAME_Y - 22)])
    out, placed = [], []
    tries = 0
    while len(out) < N_BG and tries < 5000:
        tries += 1
        a, r = rnd.uniform(0, 2 * math.pi), R * 0.88 * math.sqrt(rnd.random())
        x, y = r * math.cos(a), r * math.sin(a)
        if y < -R + CHORD + 14 or keep_out.contains(G.circle(x, y, 0.1, 4)):
            continue
        if any(math.dist((x, y), q) < 9.0 for q in placed):
            continue
        placed.append((x, y))
        out.append(G.circle(x, y, rnd.choice([0.45, 0.6, 0.6, 0.8]), 8))
    return unary_union(out)


def disc_parts(sign=SIGN):
    z = ZODIAC[sign]
    circle = G.circle(0, 0, R, 180)
    foot_y = -R + CHORD
    disc = circle.intersection(G.rect(2 * R, 2 * R, -R, foot_y))
    disc = disc.union(G.rect(TAB_W, TAB_D + 0.5, -TAB_W / 2, foot_y - TAB_D))
    art, pts = constellation(sign)
    bg = background(pts, sum(ord(c) for c in sign) * 7)
    name = G.text(z["name"] + " —", FONT, NAME_CAP, 0, NAME_Y, "center", 1.0, max_w=96)
    dates = G.text(z["dates"], FONT, DATE_CAP, 0, DATE_Y, "center", 0.8, max_w=112)
    eng = unary_union([art, bg, name, dates])
    return disc, eng, foot_y - TAB_D


def stand_shape():
    bar = G.rrect(BASE_L, BASE_W, BASE_R)
    sw, sh = TAB_W + SLOT_CLEARANCE, t + SLOT_CLEARANCE
    return bar.difference(G.rect(sw, sh, BASE_L / 2 - sw / 2, BASE_W / 2 - sh / 2))


PROCESS_NOTES = (
    "Round-10 profit kit. Price $59 is a guess (wooden zodiac / constellation decor retails about $35-70). Cost ESTIMATE (COSTING.md method, batch of 10, Leo): laser $20.55 (disc 24 in + stand 20 in of 6.4 walnut; engraving 4.2 sq in) + felt $0.30 + kit box $4 + card fee $2.01 = $26.86 per kit, **55% margin** (qty 1: 47%). All 12 signs cost out at 52-55% (Sagittarius lowest: long name and dates). Profit levers: one sheet type, a 2-part laser stand instead of a bought block, fine-line constellation, small text.\n\nDIFFERS FROM THE CONCEPT: the picture's base looks like a solid block; here it is a slim 6.4 mm walnut bar with one slot, and the disc has a flat foot that bears on it (a bought pre-slotted walnut base, ~$10, would match the picture more closely but costs ~$4 more per kit). The constellation figures are recognisable stick figures, not star-chart exact. Test cut: tab-in-slot fit (6.4 in 6.55 mm); if the disc rocks, add a drop of glue or a felt strip in the slot.\n\n## Fulfilment / touch points\n\n| Step | Who | Notes |\n|---|---|---|\n| Cut and engrave disc + stand (1 sheet type: walnut 6.4), pack flat | Fabricator (e.g. Pololu) | No finishing: raw walnut |\n| Felt dots | Hardware supplier, drop-shipped to the fabricator | |\n| Per-order sign: set SIGN, run `python run_kits.py zodiac-constellation`, send the disc SVG | Andrew (about 2 min) | Better: export all 12 disc SVGs once and keep them at the fabricator, so an order is just 'Leo x 1' with no step for Andrew |\n| Felt dots on, push the disc into the stand | Customer (1 minute) | |\n")


def build_product(sign=SIGN, slug=SLUG):
    z = ZODIAC[sign]
    disc, eng, y_bottom = disc_parts(sign)
    # disc local coords: centre (0, 0), tab bottom at y_bottom -> shift so the tab bottom is at local y = 0
    from shapely import affinity
    disc = affinity.translate(disc, R, -y_bottom)
    eng = affinity.translate(eng, R, -y_bottom)
    parts = [
        Part("constellation_disc", MAT, disc, engrave=eng, poses=[upright(-R, t / 2, 0.0)],
             note=f"Walnut disc: {z['name']} constellation, stars and dates engraved on the top (front) face. "
                  "The tab at the bottom pushes into the stand."),
        Part("stand", MAT, stand_shape(), poses=[Pose((-BASE_L / 2, -BASE_W / 2, 0.0))],
             note="Slim stand bar with one slot for the disc tab. Not engraved."),
    ]
    comps = [Component("felt_dots", "cyl", (4.0, 1.0), "rubber",
                       [Pose((sx * (BASE_L / 2 - 12), sy * (BASE_W / 2 - 9), -1.0)) for sx in (-1, 1)
                        for sy in (-1, 1)])]
    total_h = t + 2 * R - CHORD
    summary = (f"Zodiac constellation disc, {BASE_L:.0f} x {BASE_W:.0f} x {total_h:.0f} mm "
               f"({BASE_L / 25.4:.1f} x {BASE_W / 25.4:.1f} x {total_h / 25.4:.1f} in): a {2 * R:.0f} mm walnut "
               f"disc engraved with the {z['name']} constellation and \"{z['name']} — {z['dates']}\", standing "
               "in a slim slotted walnut stand.")
    prod = Product(
        slug, "Zodiac Constellation Disc", 59, "decor", summary, parts, components=comps,
        camera="front_3q", stand="table", priority=1,
        hardware=["4 x self-adhesive felt dots 8 mm (under the stand)"],
        assembly=[
            "Stick a felt dot under each corner of the stand bar.",
            "Hold the disc upright, engraved side toward you, and push its bottom tab straight down into the "
            "slot in the stand until the disc's flat foot sits on the bar. It is a snug fit; rock it gently, "
            "do not force it. No glue is needed (a drop of wood glue in the slot makes it permanent).",
        ],
        sample_text=f"{z['name']} — {z['dates']}",
        personalization="SIGN = one of the 12 keys in ZODIAC (aries ... pisces); the name, dates and "
                        "constellation all come from the table.",
        process_notes=PROCESS_NOTES,
    )
    prod._hw_cost = HW_COST
    prod._max_mm = 2 * R
    return prod


@product
def zodiac_constellation():
    return build_product()
