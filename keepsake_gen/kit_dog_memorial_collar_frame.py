"""Niche kit (2026-12, niche list #2 dog memorial): dog memorial collar frame.

Concept: 09_Ideabook/image_queue/out/concept/dog-memorial-collar-frame/main.png (+ in-use.png).

TWO laser layers, glued by the customer, plus one bought birch dowel peg:
  front  Walnut 3.2 mm (Ponoko): frame with one big window. Inside the window a walnut heart OUTLINE (merged into
         the frame at the left lobe, the top of both lobes and the tip) and a walnut paw print (pad + 4 toes) that
         are cut free in the same file: they drop out as 5 loose pieces that the customer glues onto the birch
         inside the heart. The heart-shaped drop with 5 paw-shaped holes is kept as the placing jig.
  back   Birch 3 mm (Pololu): full panel, "Biscuit" / "2012 - 2026" engraved where the window shows it, and the
         peg hole. Hangs on 2 pairs of picture-hanging strips (no screws, no keyholes).
  peg    5/8 in birch dowel, 45 mm, glued through both layers. The collar is the customer's own (not in the BOM).

World: back of the birch on the wall plane y = 0, front toward -Y, bottom edge at z = 0, mm.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, MultiPoint, Polygon
from shapely.ops import unary_union

import geom as G
import r13_home as H
from builders import T, upright
from model import Component, Part, Pose, Product
from products import product

SLUG = "dog-memorial-collar-frame"
NAME, YEARS = "Biscuit", "2012 - 2026"
FRONT, BACK = "walnut_3", "birch_3"
W, HT, R_OUT = 250.0, 150.0, 9.0                 # overall (9.8 x 5.9 in)
B_L, B_R, B_T, B_B, R_WIN = 16.0, 16.0, 14.0, 26.0, 11.0   # frame borders
SIDE_K = 0.62                                    # side bulge (0 = straight V)
RING = 5.0                                       # heart outline band width
PEG_D, PEG_L = 15.9, 45.0                        # 5/8 in dowel
PEG_X, PEG_Y = 146.0, 13.0                       # peg centre (part coords)
HOLE_D = 16.3
PRICE = 79
HW_COST = 0.35 + 0.70 + 0.40                     # ESTIMATE: dowel peg, 2 pairs picture-hanging strips, glue sachet
BOX = 4.0


# ------------------------------------------------------------------ art (hand-built from the concept)
def heart_outer():
    """Concept heart: two round lobes with a shallow cusp, near-straight sides to a pointed tip; taller than wide.
    The left lobe merges into the left border, both lobe tops into the top border and the tip into the bottom
    border (each overlapping by 2-4 mm so the cuts cross cleanly instead of running tangent)."""
    r, d = 26.0, 22.0
    tip = B_B - 3.0
    cx, cy = (B_L - 4.0) + d + r, (HT - B_T + 2.0) - r
    lobes = unary_union([G.circle(cx - d, cy, r, 160), G.circle(cx + d, cy, r, 160)])
    # gently convex sides: quadratic curves leaving each lobe's widest point vertically and meeting at the tip
    def side(x_edge):
        p0, c, p1 = (x_edge, cy), (x_edge, cy - SIDE_K * (cy - tip)), (cx, tip)
        return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
                 (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]) for t in [k / 60 for k in range(61)]]
    left, right = side(cx - d - r), side(cx + d + r)
    body = Polygon(left + right[::-1])
    return unary_union([lobes, body])


def paw(cx, cy, s):
    """Paw print as in the concept: a wide pad with a three-lobed lower edge and four oval toes, outer toes lower
    and tilted out. `s` = overall width in mm. Every gap >= 4 mm (separate walnut pieces)."""
    k = s / 100.0
    pad = unary_union([G.ellipse(50, 41, 17, 13, 64), G.circle(28, 22, 13.5, 64), G.circle(72, 22, 13.5, 64),
                       G.circle(50, 17.5, 15, 64)]).convex_hull
    pad = pad.difference(unary_union([G.ellipse(39, 1.5, 4.5, 4.0, 32), G.ellipse(61, 1.5, 4.5, 4.0, 32)]))
    pad = pad.buffer(-2.5).buffer(2.5).buffer(2.0).buffer(-2.0)   # soft, shallow dips between the lower lobes
    toes = [G.ellipse(13, 59, 9.5, 12.5, angle=28), G.ellipse(35.5, 78, 10, 13.5, angle=10),
            G.ellipse(64.5, 78, 10, 13.5, angle=-10), G.ellipse(87, 59, 9.5, 12.5, angle=-28)]
    pieces = [pad] + toes
    for i, a in enumerate(pieces):
        for b in pieces[i + 1:]:
            if a.distance(b) * k < 4.0:
                raise ValueError("paw pieces closer than 4 mm")
    g = affinity.scale(unary_union(pieces), k, k, origin=(0, 0))
    x0, y0, x1, y1 = g.bounds
    return affinity.translate(g, cx - (x0 + x1) / 2, cy - (y0 + y1) / 2)


def heart_inner():
    return heart_outer().buffer(-RING, join_style="round")


def paw_geom():
    """Largest paw (<= 66 mm) that keeps a 3.5 mm gap to the heart outline, centred a little above the middle."""
    hi = heart_inner()
    x0, y0, x1, y1 = hi.bounds
    cx = (x0 + x1) / 2
    for size in [66.0 - 1.0 * i for i in range(30)]:
        for cy in [y0 + (y1 - y0) * f for f in (0.66, 0.63, 0.60, 0.57, 0.54)]:
            try:
                g = paw(cx, cy, size)
            except ValueError:
                raise ValueError("paw does not fit the heart with 4 mm gaps")
            if g.buffer(3.5).within(hi):
                return g
    raise ValueError("paw does not fit the heart")


# ------------------------------------------------------------------ parts
def outer():
    return G.rrect(W, HT, R_OUT)


def window():
    return G.rrect(W - B_L - B_R, HT - B_T - B_B, R_WIN, B_L, B_B)


def peg_hole():
    return G.circle(PEG_X, PEG_Y, HOLE_D / 2, 64)


def front_shape():
    ho = heart_outer()
    frame = outer().difference(window())
    ring = ho.difference(heart_inner()).intersection(outer())
    walnut = unary_union([frame, ring, paw_geom()])
    # fill tiny voids left where the heart meets the window corners (they would only char)
    voids = [p for p in G.polys(outer().difference(walnut)) if p.area < 25.0]
    walnut = unary_union([walnut] + voids)
    return walnut.difference(peg_hole()).buffer(0)


def back_shape():
    return outer().difference(peg_hole())


def text_area():
    """Visible birch to the right of the heart."""
    x0 = heart_outer().bounds[2]
    return x0, W - B_R


def engraving(name=NAME, years=YEARS):
    x0, x1 = text_area()
    cx = (x0 + x1) / 2 + 1.0
    maxw = x1 - x0 - 16.0
    n, _ = H.bold_text(name, "display", 19.0, cx, 84.0, max_w=maxw, min_stroke=4.2)
    y, _ = H.bold_text(years, "display", 12.5, cx, 52.0, max_w=maxw - 4, min_stroke=3.0)
    return unary_union([n, y])


# ------------------------------------------------------------------ customer's collar (render only)
def collar(xc, y_front, peg_top_z):
    """Worn red leather collar hanging on the peg: a strap loop in the wall plane (strap width along the peg),
    built from short boxes laid along an ellipse, plus a steel buckle at the bottom. Customer's own."""
    sw, st = 20.0, 4.5                 # strap width, thickness
    a, b = 24.0, 50.0                  # centre-line semi-axes
    zc = peg_top_z + st / 2 - b
    n = 600
    pts = [(xc + a * math.sin(2 * math.pi * i / n), zc + b * math.cos(2 * math.pi * i / n)) for i in range(n + 1)]
    line = LineString(pts)
    segs = 96
    L = line.length / segs
    poses = []
    for i in range(segs):
        p0 = line.interpolate(i * L)
        p1 = line.interpolate((i + 1) * L)
        tx, tz = (p1.x - p0.x) / L, (p1.y - p0.y) / L
        th = math.atan2(-tz, tx)
        mx, mz = (p0.x + p1.x) / 2, (p0.y + p1.y) / 2
        ll = L * 1.03
        # box origin is a corner: place it so the rotated box centre lands on the segment midpoint
        cxl, czl = ll / 2, st / 2
        rx = cxl * math.cos(th) + czl * math.sin(th)
        rz = -cxl * math.sin(th) + czl * math.cos(th)
        poses.append(Pose((mx - rx, y_front - sw, mz - rz), (0, math.degrees(th), 0)))
    comps = [Component("collar_strap_customers_own_not_included", "box", (L * 1.03, sw, st), "burgundy_photo", poses)]
    # buckle on the outer face at the bottom of the loop, keeper beside it, D-ring hanging from the strap
    bz = zc - b - st / 2 - 1.3            # wire centre, touching the strap's outer face
    bx = xc + 3.0
    ym = y_front - sw / 2
    steel = "brushed_alu"
    yb0, yb1 = y_front + 2.5, y_front - sw - 2.5           # buckle frame spans past the strap edges
    comps += [
        Component("collar_buckle_bar_a", "cyl", (1.6, sw + 5.0), steel, [Pose((bx - 9.0, yb0, bz), (90, 0, 0))]),
        Component("collar_buckle_bar_b", "cyl", (1.6, sw + 5.0), steel, [Pose((bx + 9.0, yb0, bz), (90, 0, 0))]),
        Component("collar_buckle_side_a", "cyl", (1.6, 18.0), steel, [Pose((bx - 9.0, yb0, bz), (0, 90, 0))]),
        Component("collar_buckle_side_b", "cyl", (1.6, 18.0), steel, [Pose((bx - 9.0, yb1, bz), (0, 90, 0))]),
        Component("collar_buckle_tongue", "cyl", (0.9, 13.0), steel, [Pose((bx - 9.0, ym, bz - 0.3), (0, 90, 0))]),
        Component("collar_keeper_customers_own", "box", (7.0, sw + 1.6, st + 2.0), "burgundy_photo",
                  [Pose((bx + 13.0, y_front - sw - 0.8, zc - b - st / 2 - 2.0), (0, 0, 0))]),
        Component("collar_d_ring", "torus", (6.0, 1.4), steel,
                  [Pose((bx - 19.0, ym, zc - b - st / 2 - 6.0 + 1.4), (90, 0, 0))]),
    ]
    return comps


# ------------------------------------------------------------------ notes
NOTES_HEAD = """Niche-list kit (#2 dog memorial, collar-holder frame). Two laser layers and one bought peg; the collar is
the customer's own and is not in the BOM (shown in the 3D model as "customer's own, not included").

**Art:** the heart and paw are drawn by hand in this module from a close study of the concept (a heart stretched
1.28x taller than the classic shape; a pad with a three-lobed lower edge; four oval toes, outer ones lower and
tilted). They are simple, canonical shapes, so no Codex trace was needed.

**The paw is cut in the walnut file.** The 5 paw pieces are islands inside the heart outline; they fall out of the
sheet on their own and the customer glues them onto the birch. The heart-shaped walnut drop around them (with 5
paw-shaped holes) is the placing jig: **the fabricator must keep and pack it, plus the 5 paw pieces**; only the
big window drop is waste.

**Hanging:** 2 pairs of medium picture-hanging strips (removable, ~1.8 kg per pair) on the back, one at each top
corner. The whole frame with a collar weighs about 0.3 kg. Keyholes were dropped: with two flush-glued layers there
is no pocket for a screw head, and a third layer would cost more than the strips.

**Peg:** 5/8 in (15.9 mm) birch dowel, 45 mm, chamfered ends (a catalog "craft peg / dowel"), glued into a 16.3 mm
hole through both layers, about 39 mm proud. Holds a collar (50-150 g) easily.

**Vendor split:** the walnut front goes to **Ponoko** (solid walnut 3.2 mm, cut only, no engraving); the birch back
goes to **Pololu** (birch 3 mm, cut + engrave the two text lines). Pololu packs both with the hardware bag. Costing
below uses `costing.py` rates (which price walnut at the Pololu hardwood estimate).

**Differences from the concept / decisions:** the birch back is 3 mm, not 6 mm (cost; it is hidden except at the
edge, which is 6.2 mm thick overall instead of ~10 mm). Size 250 x 150 mm, not 250 x 180: the concept frame is about 1.8:1,
and at 180 mm tall the heart would have to be either squat or so tall that the window gets a wide empty band. The
front is 3.2 mm walnut (not 6.4 mm) to hold the margin: the reveal is 3.2 mm deep instead of ~6 mm. No stain or
finish (raw walnut + raw birch, as the concept).
"""

TOUCH = """## Fulfilment / touch points

| Step | Who | Notes |
|---|---|---|
| Cut the walnut front (one file: frame + heart outline + 5 paw pieces). Keep the heart drop (jig) and the paw pieces | Ponoko | Solid walnut 3.2 mm, cut only; ship to Pololu or the packer |
| Cut + engrave the birch back (name + years) | Pololu | Birch 3 mm; one engrave job |
| Peg, 2 pairs hanging strips, glue sachet | Hardware supplier, drop-shipped to the packer | All catalog items |
| Pack walnut + birch + jig + paw pieces + hardware bag + instruction card | Pololu (packer) | |
| Name / years per order | Andrew (today) | A web form that writes NAME / YEARS and re-runs `python run_kits.py dog-memorial-collar-frame` removes it |
| Glue the frame, place the paw with the jig, glue the peg, hang | Customer (15 min + glue time) | |

Andrew's hands: only the per-order text; nothing physical.
"""


@product
def dog_memorial_collar_frame(name=NAME, years=YEARS):
    tb, tf = T(BACK), T(FRONT)
    back = Part("back_panel", BACK, back_shape(), engrave=engraving(name, years), poses=[upright(-W / 2, 0.0, 0.0)],
                note=f"Birch 3 mm: \"{name}\" / \"{years}\" engraved on the front face, peg hole (16.3 mm).")
    front = Part("front_frame", FRONT, front_shape(), poses=[upright(-W / 2, -tb, 0.0)],
                 note="Walnut 3.2 mm, cut only: frame + heart outline in one piece; the 5 paw pieces (pad + 4 toes) "
                      "drop out of the heart and are glued onto the birch. KEEP the heart-shaped drop: it is the "
                      "customer's placing jig.")
    y_face = -(tb + tf)
    peg = Component("peg_birch_dowel", "cyl", (PEG_D / 2, PEG_L), "birch",
                    [Pose((PEG_X - W / 2, 0.0, PEG_Y), (90, 0, 0))])
    comps = [peg] + collar(PEG_X - W / 2, y_face - 8.0, PEG_Y + PEG_D / 2)
    summary = (f"Dog memorial collar frame, {W:.0f} x {HT:.0f} x {tb + tf:.1f} mm ({W / 25.4:.1f} x {HT / 25.4:.1f} in), "
               f"peg 39 mm proud: a walnut frame with a heart-and-paw cut-out over a birch panel engraved \"{name}\" / "
               f"\"{years}\", and a birch peg for the dog's own collar (collar not included).")
    prod = Product(
        SLUG, "Dog Memorial Collar Frame", PRICE, "memorial", summary, [back, front], components=comps,
        camera="wall", stand="wall", priority=1,
        hardware=["1 x birch dowel peg 5/8 in (15.9 mm) x 1-3/4 in (45 mm), chamfered ends",
                  "2 pairs of medium removable picture-hanging strips (hook-and-loop type)",
                  "1 x wood glue sachet (5 ml)",
                  "NOT included: the dog's collar (customer's own)"],
        assembly=[
            "Lay the birch panel face up. Spread a thin layer of wood glue on the back of the walnut frame (frame, "
            "heart outline and border only), line its edges up with the birch and press. Wipe any squeeze-out.",
            "Drop the heart-shaped walnut jig into the heart opening. Put a few dots of glue on the back of each of "
            "the 5 paw pieces and press them into the paw-shaped holes of the jig.",
            "After 2 minutes lift the jig straight out, leaving the paw on the birch. Lay a book on top for an hour.",
            "Put glue in the round hole at the bottom and push the birch peg in until it is flush with the back.",
            "Hang it: press the hanging strips onto the back at the two top corners, peel the liners, level the frame "
            "on a clean, dry wall and press each corner firmly for 30 seconds. Wait an hour before adding the collar.",
            "Slip your dog's collar over the peg.",
        ],
        sample_text=f"{name} / {years}",
        personalization="NAME (up to ~10 characters) and YEARS (e.g. 2012 - 2026).",
    )
    prod._hw_cost = HW_COST
    prod._max_mm = W
    notes, _, _ = H.profit_notes(prod, PRICE, "niche list: dog memorial pieces US$20-80; walnut collar-holder "
                                 "memorial frames sit at the top of that range", box=BOX,
                                 hw_note="(peg, hanging strips, glue) ")
    prod.process_notes = NOTES_HEAD + "\n" + notes + "\n" + TOUCH
    return prod
