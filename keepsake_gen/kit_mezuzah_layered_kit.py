"""Niche kit (2026-12, Jewish home: mezuzah cases; evergreen, peaks at housewarmings and Hanukkah).

Concept: 09_Ideabook/image_queue/out/concept/mezuzah-layered-kit/main.png (+ in-use.png on a door frame): a slim
layered wooden mezuzah case about 130 x 35 mm. A walnut back carries a birch front layer with a cut-out
pomegranate-and-vine pattern (two pomegranates with crowns, a vine with leaves, the walnut showing through the
openings), a vertical slot near each end, and "THE COHENS" engraved on a solid birch band at the lower centre of the
front (the concept prompt said "no lettering on the case", but the image puts the family name there; we follow the
image). Mounted at a slant on the door frame.

The case holds a standard 10-12 cm scroll (klaf). The scroll is NOT included: it is a religious item the customer
buys from a certified scribe / Judaica shop. No Hebrew letters and no shin are engraved (they need cultural review;
optional upgrade for Andrew to commission).

Parts (4 laser parts, 3 materials, 1 vendor: Ponoko, one order):
  front   birch 3, 126 x 30 mm: pierced pomegranate-and-vine panel, end slots, family name engraved.
  plate   walnut 3.2, 132 x 36 mm: the dark backdrop seen through the openings and the walnut rim.
  body6   walnut 6.4, 132 x 31 mm frame: scroll channel 125 x 17 mm.
  body3   walnut 3.2, 132 x 31 mm frame: same channel. Channel depth 9.6 mm, open at the back (the door frame
          closes it, like most open-back mezuzah cases).
Customer glues front -> plate -> body6 -> body3, puts the scroll in the channel and sticks the case to the door
frame with the two foam strips. Nothing is assembled by us.

World: case centred on x = 0, door-frame (back) face at y = 0, front toward -Y, bottom edge at z = 0, mm.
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
from builders import T, upright  # noqa: E402
from model import Component, Part, Pose, Product  # noqa: E402
from products import product  # noqa: E402

SLUG = "mezuzah-layered-kit"
NAME = "THE COHENS"            # concept text (placeholder family name)

MF, MP, M6, M3 = "birch_3", "walnut_3", "walnut_6", "walnut_3"
tf, tp, t6, t3 = T(MF), T(MP), T(M6), T(M3)
FONT = "clean_bold"            # Outfit SemiBold (OFL): round bold geometric sans like the concept

# ------------------------------------------------------------------ dimensions (mm)
FW, FH, FR = 127.0, 32.0, 2.5           # birch front, corner radius
PW, PH, PR = 133.0, 38.0, 3.0           # walnut plate (3 mm walnut rim round the front)
BW, BH = 133.0, 33.0                    # body frames, inset 2.5 mm top and bottom behind the plate
CH_L, CH_W = 125.0, 17.0                # scroll channel: 12 cm klaf + sleeve needs >= 122 mm
BORDER = 2.8                            # birch frame round the window
END = 13.0                              # end bands carrying the slots
SLOT_W, SLOT_H, SLOT_X = 2.4, 19.0, 6.0
WIN = (END, BORDER, FW - END, FH - BORDER)       # pierced window x0, y0, x1, y1
# family-name band (solid birch, lower centre; joins the bottom border)
BAND = (34.5, BORDER, 101.5, 13.2)
CAP = 7.4                               # concept caps ~0.2 x front height
TEXT_W = 63.0                           # max text width; longer names shrink (never below 6 mm)
TEXT_CY = 7.5
MIN_CAP, MIN_STROKE, MIN_WEB = 6.0, 2.0, 2.0
BOLDS = (0.30, 0.38, 0.46, 0.54, 0.62, 0.70)

PRICE = 49
HW_COST = 0.60          # ESTIMATE: wood-glue sachet 0.30, 2 double-sided foam mounting strips 0.30
BOX = 1.15              # ESTIMATE: kraft gift box ~150 x 50 x 30 mm 1.00 + printed card 0.15
EXTRAS = (round(HW_COST + BOX, 2),
          "wood-glue sachet, 2 double-sided foam mounting strips, kraft gift box 150 x 50 x 30 + card "
          "(scroll not included)")
costing.EXTRAS.setdefault(SLUG, EXTRAS)
PONOKO_MIN = 50.0       # Ponoko per-order floor (task rule 2026-12-15)


# ------------------------------------------------------------------ curve helpers
def _catmull(pts, n=12):
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                                    + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    out.append(pts[-1])
    return out


def leaf(base, ang, length, width, bend=0.0, gap=1.4):
    """Pointed ovate leaf on a short stalk. The stalk starts at `base` (on the vine centre line); the blade starts
    `gap` mm out along `ang` and runs `length` mm to a sharp tip (widest at ~40%), curved by `bend` * length."""
    n = 32
    up, lo = [], []
    for i in range(n + 1):
        t = i / n
        hw = width / 2 * (math.sin(math.pi * t ** 0.85) ** 0.7)
        c = bend * length * math.sin(math.pi * t)
        up.append((gap + t * length, c + hw))
        lo.append((gap + t * length, c - hw))
    blade = Polygon(up + lo[::-1]).buffer(0)
    stalk = LineString([(0.0, 0.0), (gap + 0.3 * length, bend * length * 0.8)]).buffer(1.1, cap_style=1)
    g = unary_union([blade, stalk])
    g = affinity.rotate(g, ang, origin=(0, 0))
    return affinity.translate(g, base[0], base[1])


def stem(pts, w, n=10):
    return LineString(_catmull(pts, n)).buffer(w / 2, cap_style=1, join_style=1)


def pomegranate(cx, cy, r, tilt=0.0, n=4):
    """Round fruit with a crown (calyx) of `n` short pointed sepals fanned across the top, tilted `tilt` degrees
    (positive = leaning left). Top of the crown ~ cy + r + 3.9 mm."""
    body = Point(cx, cy).buffer(r, 72)
    yb = cy + r + 0.2                        # crown root, just above the body
    neck = box(cx - 1.6, cy + 0.6 * r, cx + 1.6, yb + 0.6)
    sep = []
    for i in range(n):
        f = (i - (n - 1) / 2) / ((n - 1) / 2)           # -1 .. 1
        a = math.radians(90 - 58 * f)                    # fan: outer sepals lean out 58 deg
        x0 = cx + 1.6 * f
        L = 3.7 - 0.5 * abs(f)
        tipx, tipy = x0 + L * math.cos(a), yb + L * math.sin(a)
        px, py = -math.sin(a), math.cos(a)
        hw = 1.15
        sep.append(Polygon([(x0 + px * hw, yb + py * hw), (tipx, tipy), (x0 - px * hw, yb - py * hw)]))
    g = unary_union([body, neck] + sep)
    return affinity.rotate(g, tilt, origin=(cx, cy))


# ------------------------------------------------------------------ the pattern (hand-drawn from the concept)
POMS = [(40.0, 19.2, 4.7, -10.0), (80.5, 19.3, 4.6, -4.0)]   # cx, cy, r, tilt (crowns lean right like the concept)
# one flowing vine, lower-left corner -> pom 1 -> arc over -> pom 2 -> upper-right corner (the fruits sit on it)
VINES = [
    ([(13.0, 3.6), (17.0, 6.6), (21.5, 10.0), (26.0, 13.4), (30.5, 16.4), (35.5, 18.8)], 2.6),
    ([(43.8, 20.6), (48.0, 23.0), (53.0, 24.3), (57.5, 23.4), (62.0, 21.0), (66.5, 18.8), (71.0, 17.8),
      (75.5, 18.4)], 2.4),
    ([(85.0, 21.0), (89.5, 21.6), (94.0, 22.4), (99.0, 23.6), (104.0, 25.0), (109.0, 26.6), (114.0, 28.6)], 2.3),
]
# leaves: base (on the vine), angle, length, width, bend
LEAVES = [
    ((19.3, 8.3), 100.0, 10.5, 4.6, -0.05),     # left: up off the rising stem
    ((24.5, 12.3), -35.0, 8.0, 3.8, 0.05),      # left: down-right into the lower corner
    ((28.8, 15.3), 108.0, 8.5, 4.2, 0.05),      # left: up, beside pom 1
    ((51.5, 24.0), -115.0, 6.5, 3.6, -0.05),    # crest of the arc: hanging down-left
    ((63.5, 20.3), 62.0, 7.2, 3.8, 0.05),       # centre: up toward pom 2
    ((93.0, 22.2), -40.0, 9.0, 4.0, -0.05),     # right: down-right
    ((107.0, 26.0), -55.0, 8.0, 3.8, 0.05),     # right: down-right toward the corner
]


def motif():
    """Birch positive shapes inside the window (vine, leaves, pomegranates, name band)."""
    g = [stem(pts, w) for pts, w in VINES]
    g += [leaf(b, a, L, w, bd) for b, a, L, w, bd in LEAVES]
    g += [pomegranate(*p) for p in POMS]
    g.append(box(*BAND))
    return unary_union(g)


TIP_R = 0.5          # birch tips (leaf points, sepals) rounded to r 0.5 mm so they do not char
GAP_MIN = 1.2        # narrowest opening kept (narrower slivers of gap are filled with birch)


def openings():
    """Cut-outs of the front: the window minus the motif. Gaps under GAP_MIN are filled, birch tips are rounded
    to TIP_R, slivers dropped; necks / webs are >= 2 mm (export.min_web). Returns (openings, end slots)."""
    win = box(*WIN)
    op = win.difference(motif().buffer(0))
    op = op.buffer(-GAP_MIN / 2, join_style=1).buffer(GAP_MIN / 2, join_style=1)
    op = unary_union([q for q in G.polys(op) if q.area > 3.0])
    solid = box(0, 0, FW, FH).difference(op)
    solid = solid.buffer(-TIP_R, join_style=1).buffer(TIP_R, join_style=1)
    op = box(*WIN).intersection(box(0, 0, FW, FH).difference(solid))
    op = unary_union([q for q in G.polys(op) if q.area > 3.0])
    slots = [stem([(x, (FH - SLOT_H) / 2 + SLOT_W / 2), (x, (FH + SLOT_H) / 2 - SLOT_W / 2)], SLOT_W)
             for x in (SLOT_X, FW - SLOT_X)]
    return op.simplify(0.03), unary_union(slots)


def front_shape():
    op, slots = openings()
    return G.rrect(FW, FH, FR).difference(op).difference(slots).buffer(0)


# ------------------------------------------------------------------ text
def min_stroke(geom, lo=0.5, hi=2.6):
    """Narrowest engraved stroke (mm): largest 2r such that a morphological opening with radius r loses nothing
    but corner tips (< 0.6 mm^2 pieces). Same test as kit_k9_retirement_plaque."""
    if geom is None or geom.is_empty:
        return 99.0

    def thin(r):
        o = geom.buffer(-r).buffer(r, join_style="mitre", mitre_limit=2.0).buffer(0.02)
        return any(q.area > 0.6 for q in G.polys(geom.difference(o)))
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if thin(m) else (m, hi)
    return 2 * lo


def fit_cap(s, cap=CAP, max_w=TEXT_W):
    w = G.text_width(s, FONT, cap)
    return cap * min(1.0, max_w / w) if w > 0 else cap


def name_geom(name=NAME):
    s = name.strip().upper()
    c = fit_cap(s)
    if c < MIN_CAP - 1e-6:
        raise ValueError(f"name '{s}' too long: letters would be {c:.1f} mm (< {MIN_CAP} mm)")
    cx = (BAND[0] + BAND[2]) / 2
    g0 = G.text(s, FONT, c, x=cx, y=TEXT_CY - c / 2, align="center")
    for b in BOLDS:
        g = g0.buffer(b, join_style=1)
        if min_stroke(g) >= MIN_STROKE + 0.03:
            return g, c
    raise ValueError(f"name '{s}': strokes stay under {MIN_STROKE} mm")


# ------------------------------------------------------------------ parts
def frame_shape():
    outer = G.rrect(BW, BH, 2.0)
    ch = stem([((BW - CH_L) / 2 + CH_W / 2, BH / 2), ((BW + CH_L) / 2 - CH_W / 2, BH / 2)], CH_W)
    return outer.difference(ch).buffer(0)


def build(name=NAME, check=True):
    front = front_shape()
    eng, cap = name_geom(name)
    band_solid = front.buffer(-1.2)
    if check and not band_solid.contains(eng):
        raise ValueError("engraving runs within 1.2 mm of an opening or the edge")
    plate = G.rrect(PW, PH, PR)
    body = frame_shape()
    # world placement: centred on x = 0; back of body3 on the door (y = 0), front toward -Y
    y3 = 0.0
    y6 = y3 - t3
    yp = y6 - t6
    yf = yp - tp
    zb = (PH - BH) / 2
    parts = [
        Part("front", MF, front, engrave=eng, poses=[upright(-FW / 2, yf, (PH - FH) / 2)],
             note="Birch 3 pierced front; family name engraved on the top face. Glue to the walnut plate."),
        Part("plate", MP, plate, poses=[upright(-PW / 2, yp, 0.0)],
             note="Walnut 3.2 backdrop plate (shows through the openings and as a 3 mm rim)."),
        Part("body6", M6, body, poses=[upright(-BW / 2, y6, zb)],
             note="Walnut 6.4 frame with the 125 x 17 mm scroll channel."),
        Part("body3", M3, body, poses=[upright(-BW / 2, y3, zb)],
             note="Walnut 3.2 frame, same channel (channel depth 9.6 mm, open to the door frame)."),
    ]
    return parts, cap


# ------------------------------------------------------------------ cost (costing.py method, Ponoko route + floor)
def cost_rows(parts):
    rows = []
    for p in parts:
        _, sqft, cut_rate = costing.RATES[p.material][:3]
        minx, miny, maxx, maxy = p.shape.bounds
        mat = (maxx - minx) / 25.4 * (maxy - miny) / 25.4 / 144 * costing.WASTE * sqft
        cut_in = (p.shape.boundary.length + sum(ln.length for ln in p.open_cuts)) / 25.4
        eng_sqin = costing.engrave_sqin(p.engrave)
        rows.append(dict(part=p.name, material=p.material, route="Ponoko", mat=mat, cut_in=cut_in,
                         cut=cut_in * cut_rate, eng_sqin=eng_sqin, eng=eng_sqin * costing.ENGRAVE_PER_SQIN,
                         sqin=(maxx - minx) * (maxy - miny) / 645.16))
    return rows


def unit_cost(parts, n, price=PRICE):
    v = sum(r["mat"] + r["cut"] + r["eng"] for r in cost_rows(parts))
    fab = max(v * n, PONOKO_MIN) / n
    fee = price * costing.PAYMENT_FEE[0] + costing.PAYMENT_FEE[1]
    return fab + EXTRAS[0] + fee, v


MEDIAN = 42.5            # niche median (build_priority_43: US$25-60 band midpoint)

NOTES = """Niche list: Jewish home, mezuzah cases (batch_14; build_priority_43 row 10). Comparables: ModernTribe personalised wood cases ~US$45, designer laser-cut plywood mezuzahs up to US$108, Jewish Museum build-your-own plywood kit. Typical US$25-60, median used **$42.50** (ceiling +25% = $53.13). Price ${price} (+{over:.0f}%), an estimate.

**Design.** Birch 3 front {fw:.0f} x {fh:.0f} mm with a pierced pomegranate-and-vine panel (one flowing vine rising from the lower-left corner to the upper-right corner, 2 round pomegranates each with a 4-sepal crown, 7 pointed almond leaves on stalks; the concept has ~14 leaves) and a vertical slot in each end band. Walnut 3.2 plate {pw:.0f} x {ph:.0f} mm behind it (seen through the openings and as a 3 mm rim). Two walnut frames (6.4 + 3.2) form a 125 x 17 x 9.6 mm scroll channel, open at the back. Overall {pw:.0f} x {ph:.0f} x {d:.1f} mm. Family name engraved on the solid birch band in Outfit SemiBold (geom.FONTS "clean_bold", OFL), caps {cap:.1f} mm, emboldened until every stroke is >= 2 mm. Measured narrowest engraved stroke: **{ms:.2f} mm**. No Hebrew letters, no shin. The scroll (klaf) is NOT included.

**Vendor split.** Ponoko only, one order (Pololu closed to new laser projects through the end of 2026). Birch, walnut and engraving are costed at costing.py's RATES (Pololu-route rates / walnut ESTIMATE) as a stand-in for Ponoko's own prices, which are not verified. Ponoko parts cost ${v:.2f} a unit, above the $5 at which the $50 floor binds at batch 10.
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Paid order -> family name -> `personalize.py --csv` writes the personalised birch front file + packing slip | Store automation (`personalize.py`) | Only the front changes per order. Long names shrink to fit; under 6 mm letters or a stroke under 2 mm goes to NEEDS_REVIEW.csv |
| Cut + engrave the birch front; cut the walnut plate and both walnut frames | Fabricator: Ponoko (one order, all 4 parts) | Off the laser finished; no stain or paint |
| Glue sachet, 2 foam mounting strips, kraft box + card | Hardware supplier, drop-shipped to the packer (or Ponoko packs) | Stock catalogue items |
| Glue the layers, insert the scroll, stick the case on the doorpost | Customer (~10 min + 1 h glue) | The scroll is bought separately from a certified scribe / Judaica shop |
| Remaining Andrew touch | None in the routine flow | Hardware must reach the packer: have Ponoko pack it, or ship hardware separately |

**Scroll not included.** The case holds a standard 10-12 cm mezuzah scroll (klaf), which is a religious item the customer sources separately. The card in the box says so.
"""


@product
def mezuzah_layered_kit():
    parts, cap = build()
    front = parts[0]
    ms = min_stroke(front.engrave)
    assert ms >= MIN_STROKE, f"engraved stroke {ms:.2f} mm < {MIN_STROKE} mm"
    depth = tf + tp + t6 + t3
    prod = Product(
        SLUG, "Layered Mezuzah Case Kit", PRICE, "home",
        f"Layered wooden mezuzah case, {PW:.0f} x {PH:.0f} x {depth:.1f} mm ({PW / 25.4:.1f} x {PH / 25.4:.1f} in): "
        f"walnut back with a birch front cut in a pomegranate-and-vine pattern, slotted ends, family name "
        f"\"{NAME}\" engraved on the front. Holds a standard 10-12 cm scroll (scroll NOT included).",
        parts, components=[
            Component("scroll_not_included", "cyl", (4.5, 118.0), "paper",
                      [Pose((-59.0, -(t3 + t6) / 2, PH / 2), (0, 90, 0))],
                      note="NOT included: the customer's own 10-12 cm mezuzah scroll (klaf), rolled in its sleeve"),
        ],
        camera="wall", stand="wall", priority=1,
        hardware=["Wood glue sachet (~3 ml)",
                  "2 double-sided foam mounting strips (~6 x 110 mm)",
                  "Kraft gift box ~150 x 50 x 30 mm + printed card (scroll not included)"],
        assembly=[
            "Lay the walnut plate face up. Spread a thin layer of glue on the back of the birch front, keeping "
            "clear of the openings, and centre it on the plate (3 mm walnut rim all round). Wipe off squeeze-out.",
            "Glue the thick walnut frame to the back of the plate, then the thin frame on top of it, ends flush "
            "and the frames centred top to bottom (2.5 mm walnut lip above and below). Weight with a book for 1 hour.",
            "Roll your scroll (sold separately; 10-12 cm klaf) in its protective sleeve and lay it in the channel "
            "on the back, with the top of the text toward the upper end of the case, as your rabbi or scribe advises.",
            "Peel one side of each foam strip and press them along the two long rails on the back.",
            "Peel the backing and press the case firmly onto the doorpost on the right as you enter, in the upper "
            "third, top end tilted toward the room (or upright, following your custom), and hold for 30 seconds.",
        ],
        sample_text=NAME,
        personalization="Family name only (e.g. THE COHENS), engraved on the front's name band. Up to 16 "
                        "characters; long names shrink to fit, never under 6 mm letters. No Hebrew lettering "
                        "(optional upgrade after cultural review).",
    )
    prod._hw_cost = HW_COST
    c10, v = unit_cost(parts, 10)
    c1, _ = unit_cost(parts, 1)
    rows = cost_rows(parts)
    tbl = "| Part | Material | Cut (in) | Engrave (sq in) | $ |\n|---|---|---|---|---|\n" + "".join(
        f"| {r['part']} | {r['material']} | {r['cut_in']:.1f} | {r['eng_sqin']:.2f} | "
        f"{r['mat'] + r['cut'] + r['eng']:.2f} |\n" for r in rows)
    prod.process_notes = (
        NOTES.format(price=PRICE, over=(PRICE / MEDIAN - 1) * 100, fw=FW, fh=FH, pw=PW, ph=PH, d=depth, cap=cap,
                     ms=ms, v=v)
        + f"\n## Cost (costing.py rates, Ponoko route + $50 floor)\n\n{tbl}\nUnit cost batch 10 ${c10:.2f}, margin "
          f"**{(PRICE - c10) / PRICE * 100:.1f}%** at ${PRICE}; single unit ${c1:.2f} (the $50 floor). "
          f"EXTRAS = {EXTRAS}.\n\n" + TOUCH)
    return prod
