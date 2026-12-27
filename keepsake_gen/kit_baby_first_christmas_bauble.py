"""Niche-list kit (2026-12): baby's first Christmas bauble, "Baby's First Christmas" / "Leo" / "2026".

Concept: 09_Ideabook/image_queue/out/concept/baby-first-christmas-bauble/main.png - a round two-layer ornament,
90 mm across: a walnut ring frame whose inner edge carries a wreath of snowflakes, over a birch disc engraved
"Baby's First" / "Christmas" / "Leo" (script) / "2026"; a round walnut hanging tab with a red ribbon.
Niche: baby's-first-Christmas ornaments, typically US$15-30.

TWO laser parts (2 layers), glued by the customer:
  frame  Walnut 3.2 mm (Ponoko), 90 x ~102 mm: 4.5 mm ring band + 8 six-arm snowflakes (2.2 mm arms) fused to
         its inner edge + the round hanging tab with an 11 x 5 mm ribbon slot. Cut only (walnut is the colour).
  disc   Baltic birch 3 mm (Pololu), 90 mm round: engraved text (top face). Only the centre is engraved;
         the walnut frame covers the rim.
  ribbon bought red cotton ribbon 3/8 in (10 mm), 30 cm, pre-cut.

Snowflakes are exact six-fold geometry (drawn here, not traced): each arm a 2.2 mm stroke with one pair of
45-degree side branches, so every stroke and every gap is >= 2 mm.
World: the ornament standing on a shelf, front toward -Y, mm (the concept's pose).
"""
import math

from shapely import affinity
from shapely.geometry import LineString
from shapely.ops import unary_union

import geom as G
import r13_xmas_a as XA
import r14_xmas as X
from builders import T
from model import Component, Part, Pose, Product
from products import product

SLUG = "baby-first-christmas-bauble"
LINE1, LINE2, NAME, YEAR = "Baby’s First", "Christmas", "Leo", "2026"
PRICE = 32.0
FONT = "clean_bold"           # Outfit SemiBold: the concept's rounded geometric sans
FONT_NAME = "script_bold"     # monoline italic script like the concept's "Leo"
FRAME, DISC = "walnut_3", "birch_3"
tf, td = T(FRAME), T(DISC)

R_OUT = 45.0                  # 90 mm across
BAND = 4.5                    # ring band width
R_IN = R_OUT - BAND
CY = R_OUT                    # disc centre height (bottom of the disc on the shelf, z = 0)
ARM_W = 2.2                   # snowflake stroke width (>= 2 mm rule)
TAB_R, TAB_DY = 9.5, 3.5      # hanging tab: radius, centre above the disc top
SLOT_W, SLOT_H = 11.0, 5.0    # ribbon slot (3/8 in ribbon)

# snowflakes: (angle deg from +x, centre radius, flake radius, rotation deg, branch spots [(at, length)])
BIG = [(0.52, 0.34)]
SMALL = [(0.58, 0.36)]
FLAKES = [
    (90, 34.5, 10.5, 0, BIG),
    (58, 37.0, 8.0, 0, SMALL),
    (-4, 35.0, 11.0, 0, BIG),
    (-46, 35.0, 11.0, 0, BIG),
    (-90, 37.0, 10.5, 0, BIG),
    (-134, 35.0, 11.0, 0, BIG),
    (-176, 35.0, 11.0, 0, BIG),
    (122, 37.0, 8.0, 0, SMALL),
]

RIBBON_COST = 0.12            # ESTIMATE: 30 cm of 3/8 in cotton ribbon from a 50 yd roll (~$6)
GLUE_COST = 0.15              # ESTIMATE: wood-glue sachet (2 ml)
PACK = 0.95                   # ESTIMATE: kraft ornament box 4 x 4.5 x 1 in + printed card
EXTRAS = (round(RIBBON_COST + GLUE_COST + PACK, 2), "red cotton ribbon 30 cm, wood-glue sachet, kraft ornament box + card")


def _stroke(p0, p1, w=ARM_W):
    return LineString([p0, p1]).buffer(w / 2, cap_style="round", join_style="round", quad_segs=6)


def snowflake(cx, cy, r, rot=0.0, spots=BIG):
    """Six-arm snowflake, centre (cx, cy), tip radius r; each arm has V-branch pairs at 45 deg at the given
    spots (fraction of r along the arm, branch length as a fraction of r). Gaps between strokes stay >= 2 mm."""
    g = []
    for k in range(6):
        a = math.radians(rot + 60 * k)
        ux, uy = math.cos(a), math.sin(a)
        g.append(_stroke((0, 0), (ux * (r - ARM_W / 2), uy * (r - ARM_W / 2))))
        for at, ln in spots:
            bx, by = ux * r * at, uy * r * at
            for s in (-1, 1):
                b = a + s * math.radians(45)
                g.append(_stroke((bx, by), (bx + math.cos(b) * r * ln, by + math.sin(b) * r * ln)))
    g = unary_union(g + [G.circle(0, 0, 2.4, 24)])
    return affinity.translate(g, cx, cy)


def frame_shape():
    ring = G.circle(0, CY, R_OUT, 180).difference(G.circle(0, CY, R_IN, 180))
    flakes = []
    for ang, cr, r, rot, spots in FLAKES:
        a = math.radians(ang)
        flakes.append(snowflake(math.cos(a) * cr, CY + math.sin(a) * cr, r, ang + rot, spots))
    inner = unary_union(flakes).intersection(G.circle(0, CY, R_IN + 0.5, 180))
    tab_y = CY + R_OUT + TAB_DY
    tab = unary_union([G.circle(0, tab_y, TAB_R, 72), G.rect(TAB_R * 1.4, 8.0, -TAB_R * 0.7, CY + R_OUT - 6.0)])
    g = unary_union([ring, inner, tab])
    g = g.buffer(0.6, quad_segs=6).buffer(-0.6, quad_segs=6)        # soften inside corners
    g = XA.opening(g, 2.05)                                          # nothing thinner than 2.05 mm
    slot = G.rrect(SLOT_W, SLOT_H, SLOT_H / 2 - 0.01, -SLOT_W / 2, tab_y + 0.5 - SLOT_H / 2)
    g = G.drop_small_holes(g, 4.0).difference(slot).simplify(0.02).buffer(0)
    return g, (0.0, tab_y + 0.5)


def engraving(line1=LINE1, line2=LINE2, name=NAME, year=YEAR):
    fits = []

    def line(s, font, cap, base, max_w, tr=0.0, stroke=2.0):
        g = XA.bold_text(s, font, cap, 0.0, CY + base, "center", tr, max_w=max_w, stroke=stroke)
        w = G.text_width(s, font, cap) + (tr + 0.6) * max(len(s) - 1, 0)
        fits.append(min(1.0, max_w / w) if w else 1.0)
        return g
    # three engraving boxes (gaps > 4 mm between them, so each is billed on its own): the two fixed lines,
    # the name, the year
    g = [line(line1, FONT, 6.0, 15.5, 52.0), line(line2, FONT, 6.0, 6.0, 48.0),
         line(name, FONT_NAME, 12.0, -11.5, 40.0, stroke=3.0), line(year, FONT, 6.0, -24.0, 28.0)]
    return unary_union(g), min(fits)


def parts(line1=LINE1, line2=LINE2, name=NAME, year=YEAR):
    eng, fit = engraving(line1, line2, name, year)
    up = (90, 0, 0)
    shape, _ = frame_shape()
    frame = Part("frame", FRAME, shape, poses=[Pose((0.0, 0.0, 0.0), up)],
                 note="Walnut 3.2 mm ring frame: ring band, 8 snowflakes fused to its inner edge, hanging tab with "
                      "an 11 x 5 mm ribbon slot. Cut only.")
    disc = Part("disc", DISC, G.circle(0, CY, R_OUT, 180), engrave=eng, poses=[Pose((0.0, td, 0.0), up)],
                note="Birch 3 mm disc, 90 mm round: text engraved (top face); glued behind the walnut frame.")
    return [frame, disc], fit


def ribbon():
    """3/8 in ribbon: both legs rise from the slot (one in front of the tab, one behind) and lean together."""
    _, (hx, hy) = frame_shape()
    top = hy + SLOT_H / 2 - 0.6
    zt = top + 26.0
    mat = "velvet"
    return [
        X.stick("ribbon_front", (hx, -tf - 0.5, top), (hx - 1.5, -0.9, zt), 9.5, 0.6, mat),
        X.stick("ribbon_back", (hx, 0.5, top), (hx - 1.5, 0.2, zt), 9.5, 0.6, mat),
        Component("ribbon_thru", "box", (9.5, tf + 1.6, 0.8), mat, [Pose((hx - 4.75, -tf - 0.8, top - 0.4))]),
    ]


HEAD = """Niche-list kit (2026-12): baby's first Christmas ornament (niche list: baby's-first-Christmas ornaments, typically $15-30). Concept: `09_Ideabook/image_queue/out/concept/baby-first-christmas-bauble/main.png`.

Design: two layers only. The walnut frame is cut only: a 4.5 mm ring band with a wreath of 8 six-arm snowflakes fused to its inner edge (large flakes at 12, 3, 4-5, 6, 7-8 and 9 o'clock, two smaller ones either side of the top one), plus the round hanging tab with an 11 x 5 mm slot for a 3/8 in ribbon. The birch disc behind it carries all the engraving; the four lines sit in the clear centre, so the walnut never covers text. Snowflake strokes are 2.2 mm with >= 2 mm gaps, and the frame is opened at 2.05 mm, so no web is under 2 mm. The disc and the frame are both 90 mm round, so the birch shows as a light edge from the side, as in the concept.

Snowflakes are exact six-fold geometry drawn in the module (no traced art needed for a geometric shape).

**Vendor split.** Disc: Baltic birch 3 mm at **Pololu** (cut + engrave). Frame: walnut 3.2 mm at **Ponoko** (cut only; Pololu has no walnut). Ponoko ships the frames to Pololu (or a pack-out partner), which packs each kit; ribbon and glue sachets are drop-shipped to the packer. In `costing.py` both parts are on the Pololu route (walnut at the hardwood ESTIMATE rate), the conservative case.

Personalisation: NAME (script line, up to ~6 letters at full 13 mm size; longer names shrink to the 44 mm line) and YEAR. The first two lines are fixed.

Cost note: the snowflake wreath is the hero, and its cut length is most of the walnut part's cost; 8 flakes (the concept shows ~11) is the cut-length budget: 1.25 m of walnut cut at the $0.15/in estimate. The engraving is laid out as three boxes (fixed lines / name / year, > 4 mm apart) so it bills ~3.2 sq in instead of one ~4 sq in block. At $28 the kit made only 44%; $32 (about 7% over the niche's $30 top) gives 50.5% at batch 10."""

TOUCH = [
    ("Cut + engrave the birch discs (nested sheet)", "Fabricator (Pololu)", "Comes off the laser finished; no sanding or finish"),
    ("Cut the walnut snowflake frames", "Ponoko", "Cut only; shipped to Pololu (or the packer) in bulk"),
    ("Pack: frame + disc + ribbon + glue sachet + card in a kraft box", "Pololu (or a pack-out service)", "One kit per box"),
    ("Ribbon (pre-cut 30 cm) and glue sachets", "Hardware supplier, drop-shipped to the packer", "Stock items"),
    ("Per-order name / year -> disc file", "Andrew", "Edit NAME/YEAR and run `run_kits.py`; an order form that writes the text removes this"),
    ("Glue the frame onto the disc, thread the ribbon, hang", "Customer", "5 minutes + 30 minutes under a book"),
]


@product
def baby_first_christmas_bauble():
    ps, fit = parts()
    shape = ps[0].shape
    b = shape.bounds
    H = b[3] - b[1]
    prod = Product(
        SLUG, "Baby's First Christmas Bauble", PRICE, "christmas",
        f"Ornament, 90 x {H:.0f} x {tf + td:.1f} mm (3.5 x {H / 25.4:.1f} in): a walnut ring frame with a wreath of "
        f"cut snowflakes over a birch disc engraved \"Baby's First Christmas\" / \"{NAME}\" / \"{YEAR}\", on a red "
        f"cotton ribbon. 2 laser parts, glued by the customer.",
        ps, components=ribbon(), camera="front_3q", stand="table", priority=1,
        hardware=["1 x 30 cm red cotton ribbon 3/8 in (10 mm), pre-cut (bought by the roll), per ornament",
                  "1 x wood-glue sachet, ~2 ml (Titebond II or similar)"],
        assembly=[
            "Lay the birch disc face up. Spread a thin line of glue on the back of the walnut frame's ring band only "
            "(not on the snowflakes, so no glue squeezes onto the engraving).",
            "Place the frame on the disc so the edges line up all round and the hanging tab is above the "
            "\"Baby's First\" line. Press for a minute, wipe any squeeze-out with a damp cloth, and leave it flat under "
            "a book for 30 minutes.",
            "Fold the ribbon in half, push the fold through the slot in the walnut tab from the front, pass the ends "
            "through the fold and pull snug. Tie the ends together in a knot or a bow about 8 cm up.",
            "Hang it on the tree, or stand it on a shelf.",
        ],
        sample_text=f"Baby's First Christmas / {NAME} / {YEAR}",
        personalization="NAME (script line, up to ~6 letters at full size; longer names shrink to fit) and YEAR.",
    )
    prod._hw_cost = RIBBON_COST + GLUE_COST
    prod._text_fit = fit
    return XA.finish(prod, PRICE, HEAD, TOUCH, box=PACK,
                     market="the niche list gives US$15-30 for baby's-first-Christmas ornaments; Etsy layered "
                            "wood baby ornaments ~$18-30",
                     hw_note="(ribbon + glue sachet) ")
