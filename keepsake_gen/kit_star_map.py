"""Round-9 profit kit 79: engraved star map disc on a slotted walnut stand ("THE NIGHT WE MET").

Concept: 09_Ideabook/concepts/round9/79-star-map.png (round9/PROMPT.md concept 79).

ONE laser part: a 240 mm walnut 6.4 mm disc (a single circular cut, 30 in) engraved on its front face
with a star field, constellation lines, a thin border ring and the date line on an arc. It stands in a
BOUGHT pre-slotted solid walnut base (1/4 in slot), so the customer just drops it in.

Sky: procedural and seeded from the date text (repeatable per order): a Milky-Way band of faint stars,
scattered brighter stars, four-point sparkles on the brightest, and about 20 well-known constellation figures
(26 figures: Big Dipper, Little Dipper, Cassiopeia, Orion, Cygnus, Leo, Lyra, Scorpius, Gemini, Pegasus,
Bootes, Taurus, Cepheus, Draco, Andromeda, Perseus, Auriga, Canis Major, Virgo, Hercules, Aquila, Sagittarius,
Corona Borealis, Aries, Libra, Pisces; about 20 fit) placed without overlap.
Audit FIX 2026-10-30 (AUDIT_3 #79): the sky was sparse (~6-8 figures); now ~20 constellations and ~1,900 stars. A true sky
for the customer's date and place can be swapped in per order: build(stars=[(x, y, mag)...],
lines=[((x1, y1), (x2, y2))...]) with x, y in -1..1 of the chart circle.

Profit lever: engraving is billed at COSTING.md's $1/sq in capped at 6x the inked area, so the sky is
tiny dots and 0.3 mm lines (no filled areas).
"""
import math
import random

from shapely import affinity
from shapely.geometry import LineString, Point
from shapely.ops import unary_union

import geom as G
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "star-map"

# ------------------------------------------------------------------ personalisation
DATE_TEXT = "THE NIGHT WE MET — 06.14.2019"
FONT = "serif"

# ------------------------------------------------------------------ sizes (mm)
D = 240.0
R = D / 2
MAT = "walnut_6"
RING_R, RING_W = 97.0, 0.5           # border ring round the chart
CHART_R = 93.0                       # stars inside this radius
TEXT_R, TEXT_CAP = 106.5, 5.2        # baseline radius of the date arc (bottom), cap height
LINE_W = 0.3
# bought base: solid walnut 8 x 3 x 1-1/2 in, pre-slotted 1/4 in (same stock as guitar-trophy-lite)
BASE_L, BASE_W, BASE_H, SLOT_W, SLOT_D = 203.0, 76.0, 38.0, 6.6, 10.0
BASE_COST = 10.0                     # ESTIMATE (LITE_VARIANTS.md bought-blank price)
HW_COST = BASE_COST + 0.30           # base + 4 felt dots

CONSTELLATIONS = {   # star points (arbitrary units) and the lines between them (index pairs)
    "big_dipper": ([(0, 0), (10, 2), (19, 1), (27, -2), (30, -10), (39, -12), (41, -3)],
                   [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)]),
    "cassiopeia": ([(0, 0), (8, -7), (15, -1), (23, -8), (31, -2)], [(0, 1), (1, 2), (2, 3), (3, 4)]),
    "orion": ([(-6, 14), (14, 15), (0, 0), (5, 1), (10, 2), (-5, -14), (15, -12), (4, 21)],
              [(0, 2), (1, 4), (2, 3), (3, 4), (2, 5), (4, 6), (0, 7), (1, 7)]),
    "cygnus": ([(0, 0), (0, 18), (0, -15), (-14, 4), (14, -2), (-20, 8), (21, -5)],
               [(0, 1), (0, 2), (0, 3), (0, 4), (3, 5), (4, 6)]),
    "leo": ([(0, 0), (8, 3), (16, 2), (22, 8), (20, 15), (14, 17), (35, 0), (30, 10)],
            [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (2, 6), (6, 7), (7, 3)]),
    "lyra": ([(-3, 6), (0, 0), (4, -5), (9, -4), (6, 1)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 1)]),
    "scorpius": ([(3, 6), (6, 3), (0, 0), (4, -4), (6, -10), (5, -16), (1, -21), (-4, -23), (-9, -21),
                  (-10, -17)], [(0, 2), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9)]),
    "gemini": ([(0, 0), (4, -10), (6, -22), (8, 1), (12, -9), (15, -20)],
               [(0, 1), (1, 2), (3, 4), (4, 5), (0, 3)]),
    "pegasus": ([(0, 0), (16, 1), (17, -14), (1, -15), (-10, -20), (-18, -18), (30, 6), (40, 3)],
                [(0, 1), (1, 2), (2, 3), (3, 0), (3, 4), (4, 5), (1, 6), (6, 7)]),
    "bootes": ([(0, 0), (-5, 9), (-3, 19), (3, 24), (8, 18), (6, 8)],
               [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]),
    "taurus": ([(0, 0), (-4, 4), (-12, 12), (-2, 7), (-6, 16), (8, -6)],
               [(0, 1), (1, 2), (0, 3), (3, 4), (0, 5)]),
    "cepheus": ([(0, 0), (12, 0), (14, 11), (6, 18), (-1, 11)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (4, 2)]),
    "draco": ([(0, 0), (6, 4), (13, 3), (18, 9), (16, 17), (22, 24), (30, 22), (34, 15), (31, 11), (35, 8)],
              [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 7)]),
    # audit FIX 2026-10-30: more figures, so ~20 fit and the sky reads full like the concept
    "ursa_minor": ([(0, 0), (6, -3), (11, -7), (15, -12), (22, -11), (21, -17), (14, -18)],
                   [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)]),
    "andromeda": ([(0, 0), (9, 2), (18, 5), (27, 9), (12, -5), (21, -8), (9, 9)],
                  [(0, 1), (1, 2), (2, 3), (1, 4), (4, 5), (1, 6)]),
    "perseus": ([(0, 0), (4, 7), (2, 15), (-4, 21), (8, -6), (13, -13), (-5, -4), (-10, -9)],
                [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (0, 6), (6, 7)]),
    "auriga": ([(0, 0), (10, 4), (15, -6), (8, -14), (-2, -10)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]),
    "canis_major": ([(0, 0), (3, 6), (-3, 9), (2, -8), (-4, -14), (6, -16), (9, -10), (-8, -20)],
                    [(0, 1), (1, 2), (0, 3), (3, 4), (3, 6), (6, 5), (4, 7)]),
    "virgo": ([(0, 0), (9, 3), (18, 1), (24, -6), (12, 12), (4, -10), (-6, -14), (28, 6)],
              [(0, 1), (1, 2), (2, 3), (1, 4), (0, 5), (5, 6), (2, 7)]),
    "hercules": ([(0, 0), (10, 0), (11, 10), (1, 9), (-6, 17), (18, 18), (-5, -9), (15, -10)],
                 [(0, 1), (1, 2), (2, 3), (3, 0), (3, 4), (2, 5), (0, 6), (1, 7)]),
    "aquila": ([(0, 0), (5, 3), (-5, -3), (14, -6), (-12, 8), (2, -14)],
               [(0, 1), (0, 2), (1, 3), (2, 4), (0, 5)]),
    "sagittarius": ([(0, 0), (9, 1), (10, 9), (2, 9), (-2, 15), (16, 4), (18, -4), (-6, 4), (5, -7)],
                    [(0, 1), (1, 2), (2, 3), (3, 0), (3, 4), (2, 5), (1, 6), (0, 7), (1, 8)]),
    "corona_borealis": ([(0, 0), (4, -4), (9, -6), (14, -5), (18, -2), (20, 3)],
                        [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]),
    "aries": ([(0, 0), (8, 3), (13, 2), (15, -1)], [(0, 1), (1, 2), (2, 3)]),
    "libra": ([(0, 0), (10, 4), (16, -5), (6, -9), (-2, -14), (18, -15)],
              [(0, 1), (1, 2), (2, 3), (3, 0), (3, 4), (2, 5)]),
    "pisces": ([(0, 0), (8, -3), (16, -5), (24, -4), (31, 0), (36, 5), (34, 11), (29, 9), (-6, 5), (-9, 13),
                (-6, 20), (-1, 17)],
               [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 4), (0, 8), (8, 9), (9, 10),
                (10, 11), (11, 9)]),
}


def arc_text(s, font, cap, r_base, center_deg=270.0, tracking=0.6):
    """Text along the bottom of a circle, reading left to right, tops toward the centre."""
    widths = []
    glyphs = []
    for ch in s:
        g = G.text(ch, font, cap, 0, 0, "left")
        adv = G.text_width("|" + ch + "|", font, cap) - G.text_width("||", font, cap)   # true advance (spaces too)
        widths.append(adv + tracking)
        glyphs.append(g)
    total = sum(widths)
    r_mid = r_base - cap / 2
    a = math.radians(center_deg) - (total / r_mid) / 2      # start angle (left end), increases to the right
    out = []
    for ch, g, w in zip(s, glyphs, widths):
        ac = a + (w / 2) / r_mid
        if not g.is_empty:
            gg = affinity.translate(g, -w / 2 + tracking / 2, -r_base)          # baseline on the circle bottom
            out.append(affinity.rotate(gg, math.degrees(ac) - 270.0, origin=(0, 0)))
        a += w / r_mid
    return unary_union(out)


def _span(pts):
    return max(math.dist(a, b) for a in pts for b in pts)


def procedural_sky(seed):
    """Stars [(x, y, mag)] in -1..1 and constellation lines [((x1, y1), (x2, y2))]."""
    rnd = random.Random(seed)
    stars, lines, placed = [], [], []
    tilt = rnd.uniform(0, math.pi)
    for name, (pts, segs) in sorted(CONSTELLATIONS.items(), key=lambda kv: rnd.random()):
        for _ in range(900):
            sc = rnd.uniform(0.0085, 0.0115) * (30.0 / max(30.0, _span(pts))) ** 0.5
            rot = rnd.uniform(0, 2 * math.pi)
            cx, cy = rnd.uniform(-0.75, 0.75), rnd.uniform(-0.75, 0.75)
            q = []
            mx = sum(p[0] for p in pts) / len(pts)
            my = sum(p[1] for p in pts) / len(pts)
            for x, y in pts:
                x, y = (x - mx) * sc, (y - my) * sc
                q.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
            hull = Point(cx, cy).buffer(max(math.dist((cx, cy), p) for p in q) + 0.012)
            if all(math.hypot(*p) < 0.92 for p in q) and not any(hull.intersects(h) for h in placed):
                placed.append(hull)
                stars += [(x, y, rnd.choice([1, 1, 2, 2, 3])) for x, y in q]
                lines += [(q[i], q[j]) for i, j in segs]
                break
    # Milky-Way band: faint stars concentrated along a tilted curve, plus a uniform scatter
    for _ in range(820):
        t = rnd.uniform(-1, 1)
        off = rnd.gauss(0, 0.13)
        x = t * math.cos(tilt) - (off + 0.18 * t * t) * math.sin(tilt)
        y = t * math.sin(tilt) + (off + 0.18 * t * t) * math.cos(tilt)
        if math.hypot(x, y) < 0.97:
            stars.append((x, y, rnd.choice([5, 5, 5, 4])))
    while len(stars) < 1900:
        x, y = rnd.uniform(-1, 1), rnd.uniform(-1, 1)
        if math.hypot(x, y) < 0.97:
            stars.append((x, y, rnd.choices([1, 2, 3, 4, 5], [0.3, 2, 5, 10, 16])[0]))
    return stars, lines


def build(date_text=DATE_TEXT, stars=None, lines=None):
    if stars is None:
        stars, lines = procedural_sky(sum(ord(c) * (i + 1) for i, c in enumerate(date_text)))
    cx = cy = R
    dots, sparkle = [], []
    radius = {1: 1.15, 2: 0.8, 3: 0.55, 4: 0.38, 5: 0.28}
    for x, y, m in stars:
        px, py = cx + x * CHART_R, cy + y * CHART_R
        dots.append(G.circle(px, py, radius[m], 6 if m >= 4 else 10))
        if m == 1:
            sparkle.append(G.star(px, py, 2.6, 0.45, n=4, rot=90))
    star_g = unary_union(dots + sparkle)
    segs = [LineString([(cx + a[0] * CHART_R, cy + a[1] * CHART_R), (cx + b[0] * CHART_R, cy + b[1] * CHART_R)])
            for a, b in (lines or [])]
    line_g = unary_union([s.buffer(LINE_W / 2, cap_style="flat") for s in segs])
    line_g = line_g.difference(star_g.buffer(0.9))           # small gap where a line meets a star
    ring = G.circle(cx, cy, RING_R + RING_W / 2, 180).difference(G.circle(cx, cy, RING_R - RING_W / 2, 180))
    txt = affinity.translate(arc_text(date_text, FONT, TEXT_CAP, TEXT_R), cx, cy)
    chart = G.circle(cx, cy, CHART_R + 1.0, 120)
    eng = unary_union([star_g.intersection(chart), line_g.intersection(chart), ring, txt]).buffer(0)
    return dict(disc=G.circle(cx, cy, R, 180), eng=eng)


@product
def star_map():
    g = build()
    t = T(MAT)
    z_seat = BASE_H - SLOT_D
    parts = [
        Part("star_disc", MAT, g["disc"], engrave=g["eng"], poses=[upright(-R, t / 2, z_seat)],
             note="Walnut disc, star map + date engraved on the top (front) face. Stands in the bought base slot."),
    ]
    cheek = (BASE_W - SLOT_W) / 2
    comps = [
        Component("walnut_base_body", "box", (BASE_L, BASE_W, z_seat), "walnut",
                  [Pose((-BASE_L / 2, -BASE_W / 2, 0.0))]),
        Component("walnut_base_front_cheek", "box", (BASE_L, cheek, SLOT_D), "walnut",
                  [Pose((-BASE_L / 2, -BASE_W / 2, z_seat))]),
        Component("walnut_base_back_cheek", "box", (BASE_L, cheek, SLOT_D), "walnut",
                  [Pose((-BASE_L / 2, SLOT_W / 2, z_seat))]),
    ]
    summary = (f"Engraved star map on a stand, {BASE_L:.0f} x {BASE_W:.0f} x {z_seat + D:.0f} mm overall: a "
               f"{D:.0f} mm walnut disc with a star field, constellations and \"{DATE_TEXT}\", standing in a "
               "bought slotted solid walnut base.")
    prod = Product(
        SLUG, "Engraved Star Map Disc", 99, "decor", summary, parts, components=comps,
        camera="front_3q", stand="table", priority=1,
        hardware=[
            "1 x solid walnut base 8 x 3 x 1-1/2 in, pre-slotted for a 1/4 in upright (slot about 3/8 in deep); "
            "trophy-shop / wholesale stock, not engraved",
            "4 x self-adhesive felt dots 10 mm for the base",
        ],
        assembly=[
            "Stick the 4 felt dots under the corners of the walnut base.",
            "Wipe the disc and the slot with a dry cloth.",
            "Stand the disc in the slot with the date at the bottom, centred left to right. It is a snug fit: "
            "rock it gently in, do not force it. It needs no glue (so it can be taken out to dust).",
        ],
        sample_text=DATE_TEXT,
        personalization="Date line (words + date). The sky is seeded from the date; a true sky for the date and "
                        "place can be passed in per order (build(stars=..., lines=...)).",
        process_notes=(
            "Price $99 is a guess (engraved wooden star maps retail about $69-129). One 6.4 mm walnut part with a "
            "single circular cut (about 30 in). The stand is a bought pre-slotted walnut base (ESTIMATE $10, the "
            "LITE_VARIANTS.md price for this stock), so no stand parts are cut. Test the 6.4 mm disc in the "
            "base's 1/4 in slot: walnut ply often runs 6.0-6.4 mm and slots 6.35-6.6 mm; if loose, add a felt "
            "strip in the slot. The procedural sky is decorative, not astronomically exact; a real sky for the "
            "customer's date and city (e.g. from a planetarium export) can replace it per order.\n\n"
            "Cost ESTIMATE (COSTING.md method, batch of 10): walnut cut + material $14.55 + engraving $15.85 + slotted base $10 (guess) + felt $0.30 + kit box $4 + card fee $3.17 = $47.87 per unit; at $99 that is a 51.6% margin (was 57.3%).\n\nAUDIT FIX 2026-10-30 (AUDIT_3 #79): the sky is densified to ~20 constellations (26 figures in the table) and ~1,900 stars with a fuller Milky-Way band, so it no longer looks empty. The bought slotted base is NOT yet verified: order one 8 x 3 x 1-1/2 in pre-slotted walnut base and test the disc fit before listing.\n\nVendor split: the 6.4 mm walnut disc is cut and engraved by Ponoko (solid walnut 6.4 mm; Pololu has no walnut; the 240 mm disc is well inside 295 x 508 mm). The slotted walnut base and felt dots come from a blank/hardware supplier and ship with the disc. No Pololu part.\n\n## Fulfilment / touch points\n\n| Step | Who |\n|---|---|\n"
            "| Cut and engrave the disc (1 walnut 6.4 mm sheet type), pack flat | Fabricator (e.g. Pololu) |\n"
            "| Slotted walnut base + felt dots | Hardware / blank supplier, drop-shipped to the fabricator |\n"
            "| Per-order date text (and optional real sky): edit DATE_TEXT, run the generator, send the SVG | "
            "Andrew (about 3 min per order) |\n"
            "| Felt dots on, disc into the slot | Customer (1 minute) |\n\n"
            "Still needs Andrew's hands: the per-order date edit. Remove it with a web order form that writes "
            "DATE_TEXT and runs `python run_kits.py star-map`. No finishing by us."),
    )
    prod._hw_cost = HW_COST
    prod._blank_cost = {}
    return prod
